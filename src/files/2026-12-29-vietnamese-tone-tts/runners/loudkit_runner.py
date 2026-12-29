#!/usr/bin/env python3
"""Pinned loudkit/LoudR (loudreader/loudr-1) CPU arm. Generation requires an approved Concourse task.

Subcommands:
  run     download the pinned model, synthesize stimulus x seed on CPU, write WAVs + manifest.json
  egress  upload the raw WAV set to lab S3/MinIO and verify by read-back (sha256), update manifest
  clips   pick one seed per arm per stimulus (<= 25 MB total) and copy beside the report

Shape mirrors kanti_runner.py (same protocol reader, same HEAD-length budget gate, same wav
naming and manifest `results[]` rows). Stimuli, seeds and the prompt hash come ONLY from
protocol.yml via kanti_runner.read_protocol; nothing is duplicated here.

DECISION (Vietnamese input). loudr-1 covers ten European languages (en es de pt fr it pl nl sv da)
and has no Vietnamese. The arm is a NEGATIVE comparison for tone, so the text is fed as raw
Vietnamese NFC orthography, with tone diacritics intact and nothing transliterated, stripped or
respelled (that would remove the property under test). The only knob is the `language` id, which
selects loudkit's text funnel; 'vi' does not exist, so one fallback id is applied uniformly to every
stimulus: DEFAULT_LANGUAGE = 'pt'. Reason: Portuguese is the covered language whose orthography
shares the most Vietnamese-looking vowel+diacritic forms (a, á, à, ã) in a Latin-script syllable
reading. It is a pre-registered convention, not tuned per stimulus, and it is recorded in the
manifest. It is NOT a claim that Portuguese rules model Vietnamese tones; ả and ạ have no
counterpart in any covered language and ma/ba are read by the model's tokenizer as it sees fit.
Any tone separation in the output is therefore incidental, and the arm is reported as such.
"""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import platform
import shutil
import sys
import tempfile
import time
import unicodedata
from urllib.request import Request, urlopen

HERE = Path(__file__).resolve().parent
ARM = 'loudkit/LoudR'
SCHEMA = 'loudkit-runner/1'
PREFLIGHT_PATH = HERE / 'loudkit' / 'preflight.json'
DEVICE = 'cpu'
VOICE = 'joe'
LOUDR_LANGUAGES = ('en', 'es', 'de', 'pt', 'fr', 'it', 'pl', 'nl', 'sv', 'da')
DEFAULT_LANGUAGE = 'pt'
LANGUAGE_DECISION = ('Vietnamese is not covered. Raw NFC Vietnamese orthography is fed unchanged; the single '
                     'fallback language id applies to every stimulus. Negative comparison for tone.')
CLIP_CAP_BYTES = 25_000_000
AUDIO_SUFFIXES = frozenset({'.wav', '.mp3', '.flac', '.ogg', '.opus', '.m4a', '.aac', '.aiff'})
IMMICH_SUFFIXES = frozenset({'.png'})
RSS_METHOD = ('Linux /proc/self/status VmHWM (peak resident set) after resetting the high-water mark via '
              '/proc/self/clear_refs (5) before each sample; single process, torch threads in-process; '
              'includes activation memory, excludes nothing else; model weights resident from load')
RTF_METHOD = ('perf_counter around engine.synthesize() only (text funnel through vocoder, result in memory), '
              'divided by output audio seconds; model load, warm-up and WAV writing excluded')


class Dropped(ValueError):
    """The arm is dropped (preflight not PASS, budget, missing sizes)."""


def _load_kanti():
    spec = importlib.util.spec_from_file_location('kanti_runner', HERE / 'kanti_runner.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


kanti = _load_kanti()
read_protocol = kanti.read_protocol
require_concourse = kanti.require_concourse
digest = kanti.digest
head_size = kanti.head_size


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


# --- protocol / preflight -------------------------------------------------------------------

def stimulus_id(index):
    return f'{index:02d}'


def build_tasks(protocol):
    """Same ordering and wav names as the Kanti arm: stimulus-major, seed-minor, `NN-seed.wav`."""
    return [{'mode': 'text', 'stimulus_id': stimulus_id(i), 'text': text, 'seed': seed, 'name': f'{i:02d}-{seed}.wav'}
            for i, text in enumerate(protocol['stimuli']) for seed in protocol['seed']]


def load_preflight(path=PREFLIGHT_PATH):
    pre = json.loads(Path(path).read_text(encoding='utf-8'))
    if pre.get('verdict') != 'PASS':
        raise Dropped('preflight verdict is %r, arm dropped' % pre.get('verdict'))
    revision = pre.get('revision')
    if not isinstance(revision, str) or len(revision) != 40 or any(c not in '0123456789abcdef' for c in revision):
        raise ValueError('preflight revision is not a 40-hex commit')
    if not pre.get('files'):
        raise ValueError('preflight lists no files')
    for f in pre['files']:
        if '/' + revision + '/' not in f['url'] or f['status'] != 200 or not isinstance(f['bytes'], int):
            raise ValueError('preflight file not pinned to revision or not HTTP 200: ' + f['path'])
    return pre


def parse_sha256sums(text):
    sums = {}
    for line in text.splitlines():
        if not line.strip():
            continue
        h, _, name = line.strip().partition('  ')
        if len(h) != 64 or not name:
            h, _, name = line.strip().partition(' *')
        if len(h) != 64 or not name:
            raise ValueError('malformed SHA256SUMS line: ' + line)
        sums[name.strip()] = h.lower()
    return sums


def budget(pre, protocol, head=head_size):
    """HEAD every pinned file; drop on a missing length or a sum at/over the exclusive limit."""
    limit = min(kanti.LIMIT, protocol['execution']['download_limit_bytes_exclusive'], pre['limit_bytes_exclusive'])
    sizes = {}
    for f in pre['files']:
        size = head(f['url'])
        if not isinstance(size, int) or isinstance(size, bool) or size < 0:
            raise Dropped('missing or invalid Content-Length: ' + f['path'])
        if size != f['bytes']:
            raise Dropped('HEAD length %d != preflight %d: %s' % (size, f['bytes'], f['path']))
        sizes[f['path']] = size
    if sum(sizes.values()) >= limit:
        raise Dropped('HEAD Content-Length sum reaches exclusive limit')
    return sizes


def download(pre, sizes, dest, opener=urlopen):
    """Length-checked GET of each pinned file into dest; returns {path: {bytes, sha256, sha256sums_match}}."""
    dest = Path(dest)
    hashes = {}
    for f in pre['files']:
        path = dest / f['path']
        path.parent.mkdir(parents=True, exist_ok=True)
        remaining = sizes[f['path']]
        h = hashlib.sha256()
        with opener(Request(f['url'], headers={'Accept-Encoding': 'identity'}), timeout=300) as response, path.open('wb') as out:
            while remaining:
                block = response.read(min(1024 * 1024, remaining))
                if not block:
                    raise ValueError('short download: ' + f['path'])
                out.write(block); h.update(block); remaining -= len(block)
            if response.read(1):
                raise ValueError('download exceeds HEAD size: ' + f['path'])
        hashes[f['path']] = {'bytes': sizes[f['path']], 'sha256': h.hexdigest(), 'sha256sums_match': None}
    sums_path = dest / 'SHA256SUMS'
    if sums_path.exists():
        sums = parse_sha256sums(sums_path.read_text(encoding='utf-8'))
        for name, rec in hashes.items():
            if name in sums:
                rec['sha256sums_match'] = sums[name] == rec['sha256']
        bad = [n for n, r in hashes.items() if r['sha256sums_match'] is False]
        if bad:
            raise ValueError('SHA256SUMS mismatch: ' + ', '.join(bad))
    return hashes


# --- bookkeeping ----------------------------------------------------------------------------

def rtf(synthesis_seconds, audio_seconds):
    if not audio_seconds or audio_seconds <= 0:
        raise ValueError('non-positive audio duration')
    return synthesis_seconds / audio_seconds


class PeakRam:
    """Per-sample peak RSS from /proc: reset VmHWM, run, read VmHWM. Paths injectable for tests."""

    def __init__(self, status='/proc/self/status', clear_refs='/proc/self/clear_refs'):
        self.status, self.clear_refs = status, clear_refs

    def reset(self):
        with open(self.clear_refs, 'w') as f:
            f.write('5')

    def peak_bytes(self):
        with open(self.status) as f:
            for line in f:
                if line.startswith('VmHWM:'):
                    parts = line.split()
                    if len(parts) != 3 or parts[2] != 'kB':
                        raise ValueError('unexpected VmHWM line: ' + line)
                    return int(parts[1]) * 1024
        raise ValueError('VmHWM not found')


def write_wav_checked(result, path):
    path = Path(path)
    result.save(path, include_provenance=True)
    size = path.stat().st_size
    if size <= 44:
        raise ValueError('empty wav')
    return size


def synthesize_one(engine, voice, task, language, wav_dir, commit, ram, clock=time.perf_counter):
    """Synthesize one stimulus x seed. Never raises for a per-sample failure; returns a results[] row."""
    path = Path(wav_dir) / task['name']
    row = {'mode': task['mode'], 'stimulus_id': task['stimulus_id'], 'text': task['text'], 'seed': task['seed'],
           'language': language, 'wav': 'wav/' + task['name'], 'model_commit': commit}
    try:
        ram.reset()
        t0 = clock()
        result = engine.synthesize(unicodedata.normalize('NFC', task['text']), voice, seed=task['seed'], language=language)
        elapsed = clock() - t0
        peak = ram.peak_bytes()
        audio_seconds = len(result.audio) / result.sample_rate
        write_wav_checked(result, path)
        row.update(status='ok', synthesis_seconds=elapsed, audio_seconds=audio_seconds, rtf=rtf(elapsed, audio_seconds),
                   peak_ram_bytes=peak, sample_rate=result.sample_rate, hit_token_cap=bool(getattr(result, 'hit_token_cap', False)),
                   sha256=digest(path), bytes=path.stat().st_size)
    except Exception as e:  # per-sample isolation, like Kanti: record and continue
        path.unlink(missing_ok=True)
        row.update(status='failed', reason='%s: %s' % (type(e).__name__, e))
    return row


# --- manifest -------------------------------------------------------------------------------

ROW_OK_KEYS = ('mode', 'stimulus_id', 'text', 'seed', 'wav', 'sha256', 'bytes', 'rtf', 'peak_ram_bytes', 'model_commit', 'status')
TOP_KEYS = ('schema', 'arm', 'status', 'prompt_hash', 'model', 'file_hashes', 'results', 'rss_method', 'rtf_method', 'environment')


def validate_manifest(m):
    """Raise ValueError on any schema violation. Used before upload and in tests."""
    for k in TOP_KEYS:
        if k not in m:
            raise ValueError('manifest missing ' + k)
    if m['schema'] != SCHEMA or m['arm'] != ARM:
        raise ValueError('wrong schema or arm')
    if m['status'] not in ('complete', 'partial_failure', 'dropped'):
        raise ValueError('bad status')
    for k in ('repo', 'commit', 'voice', 'device', 'language', 'language_decision'):
        if k not in m['model']:
            raise ValueError('model missing ' + k)
    if m['model']['device'] != DEVICE:
        raise ValueError('non-CPU device recorded')
    for name, rec in m['file_hashes'].items():
        if len(rec.get('sha256', '')) != 64 or not isinstance(rec.get('bytes'), int):
            raise ValueError('bad file hash record: ' + name)
    for row in m['results']:
        if row['status'] == 'ok':
            for k in ROW_OK_KEYS:
                if k not in row:
                    raise ValueError('ok row missing ' + k)
            if row['model_commit'] != m['model']['commit'] or len(row['sha256']) != 64 or row['peak_ram_bytes'] <= 0 or row['rtf'] <= 0:
                raise ValueError('inconsistent ok row ' + row['wav'])
        elif row['status'] != 'failed' or 'reason' not in row:
            raise ValueError('bad failed row')
    if m['status'] == 'complete' and not (m['results'] and all(r['status'] == 'ok' for r in m['results'])):
        raise ValueError('complete manifest has non-ok rows')
    return True


def new_manifest(protocol, pre, language, environment):
    return {'schema': SCHEMA, 'arm': ARM, 'status': 'dropped', 'prompt_hash': protocol['prompt_hash'],
            'model': {'repo': pre['repo'], 'commit': pre['revision'], 'toolkit_revision': pre['toolkit_revision'],
                      'toolkit_version': pre['toolkit_version'], 'voice': VOICE, 'device': DEVICE, 'backend': pre['backend'],
                      'language': language, 'language_decision': LANGUAGE_DECISION, 'covered_languages': list(LOUDR_LANGUAGES)},
            'file_hashes': {}, 'results': [], 'rss_method': RSS_METHOD, 'rtf_method': RTF_METHOD,
            'seed_policy': 'engine.synthesize(seed=) is deterministic on one build/device; three seeds are not assumed to be independent samples',
            'scoring': 'Not performed by this runner.', 'environment': environment}


def finish_status(manifest):
    manifest['status'] = 'complete' if manifest['results'] and all(r['status'] == 'ok' for r in manifest['results']) else 'partial_failure'
    return manifest['status']


def write_manifest(output, manifest):
    path = Path(output) / 'manifest.json'
    path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    return path


# --- egress ---------------------------------------------------------------------------------

def object_key(prefix, run_id, name):
    return '/'.join(x.strip('/') for x in (prefix, run_id, 'wav', name) if x)


def upload_and_verify(client, bucket, prefix, run_id, run_dir, manifest, scratch):
    """Upload every ok WAV, download each back and compare sha256+size to the manifest.

    `client` needs boto3-style upload_file(Filename, Bucket, Key) and download_file(Bucket, Key, Filename).
    Returns an egress record; `verified` is True only if every ok row read back identical.
    """
    scratch = Path(scratch); scratch.mkdir(parents=True, exist_ok=True)
    objects = []
    for row in manifest['results']:
        if row['status'] != 'ok':
            continue
        name = Path(row['wav']).name
        key = object_key(prefix, run_id, name)
        rec = {'key': key, 'wav': row['wav'], 'expected_sha256': row['sha256'], 'expected_bytes': row['bytes'], 'verified': False}
        back = scratch / name
        try:
            client.upload_file(str(Path(run_dir) / row['wav']), bucket, key)
            client.download_file(bucket, key, str(back))
            rec['actual_sha256'] = digest(back)
            rec['actual_bytes'] = back.stat().st_size
            rec['verified'] = rec['actual_sha256'] == row['sha256'] and rec['actual_bytes'] == row['bytes']
        except Exception as e:
            rec['error'] = '%s: %s' % (type(e).__name__, e)
        finally:
            back.unlink(missing_ok=True)
        objects.append(rec)
    expected = sum(1 for r in manifest['results'] if r['status'] == 'ok')
    verified = bool(objects) and len(objects) == expected and all(o['verified'] for o in objects)
    return {'bucket': bucket, 'prefix': prefix, 'run_id': run_id, 'objects': objects, 'count': len(objects), 'verified': verified}


def committable_manifest(manifest):
    """The manifest that may be committed: schema-valid, complete, and egress read-back verified."""
    validate_manifest(manifest)
    egress = manifest.get('egress')
    if manifest['status'] != 'complete' or not egress or egress.get('verified') is not True:
        raise ValueError('manifest not committable: run incomplete or S3 read-back not verified')
    return manifest


def make_s3_client(env=os.environ):
    import boto3  # lazy: only egress needs it
    return boto3.client('s3', endpoint_url=env['MINIO_ENDPOINT'], aws_access_key_id=env['MINIO_ACCESS_KEY'],
                        aws_secret_access_key=env['MINIO_SECRET_KEY'], region_name='us-east-1')


# --- report clips ---------------------------------------------------------------------------

def audio_forbidden_for_immich(path):
    return Path(path).suffix.lower() in AUDIO_SUFFIXES


def immich_uploads(paths):
    """Only spectrogram PNGs may go to Immich; it rejects audio, so refuse rather than skip silently."""
    paths = [Path(p) for p in paths]
    bad = [str(p) for p in paths if audio_forbidden_for_immich(p) or p.suffix.lower() not in IMMICH_SUFFIXES]
    if bad:
        raise ValueError('not Immich-eligible (audio or non-PNG): ' + ', '.join(bad))
    return paths


def select_report_clips(arms, protocol, dest, cap=CLIP_CAP_BYTES):
    """One seed per arm per stimulus, lowest protocol seed with an ok, hash-verified WAV.

    `arms` is [(arm_name, run_dir)] where run_dir holds manifest.json and wav/. Copies to dest/<slug>/
    and returns the report-clip manifest. Raises (never silently drops) if a stimulus has no ok clip,
    a source hash mismatches, or the total exceeds `cap`.
    """
    dest = Path(dest)
    clips = []
    for arm, run_dir in arms:
        run_dir = Path(run_dir)
        rows = json.loads((run_dir / 'manifest.json').read_text(encoding='utf-8'))['results']
        out = dest / arm.lower().replace('/', '-').replace(' ', '-')
        for i, text in enumerate(protocol['stimuli']):
            ok = {r['seed']: r for r in rows if r.get('mode') == 'text' and r['text'] == text and r['status'] == 'ok'}
            seed = next((s for s in protocol['seed'] if s in ok), None)
            if seed is None:
                raise ValueError('no ok clip for %s / %r' % (arm, text))
            row = ok[seed]
            src = run_dir / 'wav' / Path(row['wav']).name
            if digest(src) != row['sha256']:
                raise ValueError('source hash mismatch: ' + str(src))
            clips.append({'arm': arm, 'stimulus_id': stimulus_id(i), 'stimulus': text, 'seed': seed, 'src': src,
                          'out': out / src.name, 'sha256': row['sha256'], 'bytes': src.stat().st_size})
    total = sum(c['bytes'] for c in clips)
    if total > cap:
        raise ValueError('clips total %d bytes exceeds cap %d' % (total, cap))
    for c in clips:
        c['out'].parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(c['src'], c['out'])
        if digest(c['out']) != c['sha256']:
            raise ValueError('copy hash mismatch: ' + str(c['out']))
    return {'cap_bytes': cap, 'total_bytes': total,
            'clips': [{'arm': c['arm'], 'stimulus_id': c['stimulus_id'], 'stimulus': c['stimulus'], 'seed': c['seed'],
                       'path': str(c['out'].relative_to(dest)), 'sha256': c['sha256'], 'bytes': c['bytes']} for c in clips]}


# --- model / run ----------------------------------------------------------------------------

def _environment():
    return {'platform': platform.platform(), 'python': sys.version, 'build_id': os.environ.get('BUILD_ID'),
            'pipeline': os.environ.get('BUILD_PIPELINE_NAME'), 'cpu_only': True}


def load_engine(snapshot):
    """Load the pinned snapshot directory on CPU. Imports torch/loudkit lazily; CUDA hidden first."""
    os.environ['CUDA_VISIBLE_DEVICES'] = ''
    os.environ['NVIDIA_VISIBLE_DEVICES'] = 'none'
    import loudkit as lk
    import torch
    if getattr(lk, '__file__', None) is None:  # ./loudkit/ here is a namespace dir, not the toolkit
        raise ImportError('real loudkit package not installed (pip install loudkit[torch,audio,hub] at the pinned toolkit revision)')
    if torch.cuda.is_available():
        raise RuntimeError('CUDA visible; this arm is CPU only')
    engine = lk.load(str(snapshot), device=DEVICE)
    return lk, torch, engine


def run(output, protocol_path, preflight_path, language):
    if language not in LOUDR_LANGUAGES:
        raise ValueError('language %r is not one of the ten LoudR languages' % language)
    protocol = read_protocol(protocol_path)
    manifest = None
    try:
        pre = load_preflight(preflight_path)
        manifest = new_manifest(protocol, pre, language, _environment())
        t = time.monotonic(); sizes = budget(pre, protocol)
        manifest['preflight'] = {'bytes': sum(sizes.values()), 'sizes': sizes, 'seconds': time.monotonic() - t}
        snapshot = output / 'model'
        t = time.monotonic(); manifest['file_hashes'] = download(pre, sizes, snapshot)
        manifest['setup'] = {'download_seconds': time.monotonic() - t}
        t = time.monotonic(); lk, torch, engine = load_engine(snapshot)
        manifest['setup']['load_seconds'] = time.monotonic() - t
        manifest['environment'].update(loudkit=getattr(lk, '__version__', None), torch=torch.__version__, torch_threads=torch.get_num_threads())
        voice = engine.voice(VOICE)
        engine.synthesize('Ready.', voice, seed=0, language='en')  # untimed warm-up; not a stimulus
        wav_dir = output / 'wav'; wav_dir.mkdir()
        ram = PeakRam()
        for task in build_tasks(protocol):
            manifest['results'].append(synthesize_one(engine, voice, task, language, wav_dir, pre['revision'], ram))
        finish_status(manifest)
    except Dropped as e:
        if manifest is None:
            manifest = {'schema': SCHEMA, 'arm': ARM, 'prompt_hash': protocol['prompt_hash']}
        manifest.update(status='dropped', reason=str(e))
    except (OSError, ValueError, KeyError, TypeError, RuntimeError, ImportError) as e:
        if manifest is None:
            manifest = {'schema': SCHEMA, 'arm': ARM, 'prompt_hash': protocol['prompt_hash']}
        manifest.update(status='dropped', reason='%s: %s' % (type(e).__name__, e))
    return manifest


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest='cmd', required=True)
    r = sub.add_parser('run'); r.add_argument('--output', required=True, type=Path, help='new directory within $TMPDIR')
    r.add_argument('--protocol', type=Path, default=HERE / 'protocol.yml')
    r.add_argument('--preflight', type=Path, default=PREFLIGHT_PATH)
    r.add_argument('--language', default=DEFAULT_LANGUAGE, choices=LOUDR_LANGUAGES)
    e = sub.add_parser('egress'); e.add_argument('--run', required=True, type=Path)
    e.add_argument('--bucket', required=True); e.add_argument('--prefix', default='vietnamese-tone-tts/loudkit')
    e.add_argument('--run-id', required=True, help='Concourse stamp; becomes part of the object key')
    c = sub.add_parser('clips'); c.add_argument('--arm', action='append', required=True, metavar='NAME=RUN_DIR')
    c.add_argument('--dest', required=True, type=Path); c.add_argument('--protocol', type=Path, default=HERE / 'protocol.yml')
    c.add_argument('--out-manifest', type=Path)
    args = parser.parse_args(argv)

    if args.cmd == 'run':
        try:
            require_concourse()
            if platform.system() != 'Linux':
                raise ValueError('peak RAM via /proc requires Linux')
            root = Path(os.environ['TMPDIR']).resolve(strict=True)
            output = args.output.resolve()
            if output == root or not output.is_relative_to(root):
                raise ValueError('output must be a new directory inside TMPDIR')
            output.mkdir(parents=True, exist_ok=False)
        except (ValueError, OSError, KeyError) as err:
            print(str(err), file=sys.stderr); return 2
        manifest = run(output, args.protocol, args.preflight, args.language)
        print(write_manifest(output, manifest))
        return 0 if manifest['status'] == 'complete' else 1

    if args.cmd == 'egress':
        path = args.run / 'manifest.json'
        manifest = json.loads(path.read_text(encoding='utf-8'))
        validate_manifest(manifest)
        with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR')) as scratch:
            manifest['egress'] = upload_and_verify(make_s3_client(), args.bucket, args.prefix, args.run_id, args.run, manifest, scratch)
        write_manifest(args.run, manifest)
        print(path, 'verified' if manifest['egress']['verified'] else 'NOT VERIFIED')
        return 0 if manifest['egress']['verified'] else 1

    arms = []
    for spec in args.arm:
        name, _, directory = spec.partition('=')
        if not name or not directory:
            parser.error('--arm needs NAME=RUN_DIR')
        arms.append((name, directory))
    report = select_report_clips(arms, read_protocol(args.protocol), args.dest)
    out = args.out_manifest or args.dest / 'report-clips-manifest.json'
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(out, len(report['clips']), 'clips', report['total_bytes'], 'bytes')
    return 0


if __name__ == '__main__':
    sys.exit(main())
