#!/usr/bin/env python3
"""SanoTTS CPU experiment; generation is restricted to an approved Concourse task.

The pipeline must supply a full-budget approval JSON: verdict=pass, scope=full,
build_id matching BUILD_ID, and files containing unique URL, nonnegative
size_bytes, head_status=200 and category (voice, runtime, or scoring). The
pipeline is responsible for HEAD checks and completeness of that inventory.
The runner does not install runtime or scoring dependencies.
"""
import argparse
import hmac
import json
import os
from pathlib import Path
import platform
import re
import resource
import sys
import time
import threading
from urllib.request import Request, urlopen
import wave

from kanti_runner import digest, read_protocol, require_concourse

HERE = Path(__file__).resolve().parent
CLIP_LIMIT = 25_000_000


def verify_file(path, expected):
    if not hmac.compare_digest(digest(path), expected):
        raise ValueError(f'SHA-256 mismatch: {path}')


def require_passing_pins(pins):
    if not isinstance(pins, dict) or pins.get('preflight', {}).get('verdict') != 'pass':
        raise ValueError('voice preflight did not pass')


def validate_approval(approval, pins, limit):
    if not isinstance(approval, dict) or approval.get('verdict') != 'pass' or approval.get('scope') != 'full':
        raise ValueError('explicit full-budget pipeline approval required')
    if not os.environ.get('BUILD_ID') or approval.get('build_id') != os.environ['BUILD_ID']:
        raise ValueError('budget approval must match current Concourse build')
    files = approval.get('files')
    if not isinstance(files, list) or not files:
        raise ValueError('full-budget file inventory required')
    seen = {}
    categories = set()
    for item in files:
        if not isinstance(item, dict):
            raise ValueError('invalid budget entry')
        url, size, category = item.get('url'), item.get('size_bytes'), item.get('category')
        if not isinstance(url, str) or not url.startswith('https://') or url in seen or type(size) is not int or size < 0 or item.get('head_status') != 200 or category not in ('voice', 'runtime', 'scoring'):
            raise ValueError('invalid budget entry')
        seen[url] = size
        categories.add(category)
    if not {'voice', 'runtime', 'scoring'} <= categories:
        raise ValueError('budget must include voice, runtime and scoring files')
    if not pins.get('files') or any(seen.get(f['url']) != f['size_bytes'] for f in pins['files']):
        raise ValueError('budget does not cover pinned voice files and sizes')
    if sum(seen.values()) >= limit:
        raise ValueError('full budget reaches exclusive limit')
    return sum(seen.values())


def select_clips(rows, existing_bytes, limit=CLIP_LIMIT):
    if type(existing_bytes) is not int or existing_bytes < 0:
        raise ValueError('explicit cross-arm existing clip bytes required')
    if any(row.get('status') != 'ok' or type(row.get('bytes')) is not int or row['bytes'] < 0 for row in rows):
        raise ValueError('cannot select failed or invalid samples')
    if existing_bytes + sum(row['bytes'] for row in rows) > limit:
        raise ValueError('cross-arm clip budget exceeded; no clips selected')
    return list(rows)


def download_voice(pins, voice_dir):
    files = pins.get('files')
    if not isinstance(files, list) or not files:
        raise ValueError('no pinned voice files')
    voice_dir.mkdir()
    names = set()
    for entry in files:
        name, url, size, sha = entry['path'], entry['url'], entry['size_bytes'], entry['sha256']
        if not isinstance(name, str) or Path(name).name != name or name in ('.', '..') or name in names or not isinstance(url, str) or not url.startswith('https://') or type(size) is not int or size < 0 or not isinstance(sha, str) or not re.fullmatch('[0-9a-f]{64}', sha):
            raise ValueError('invalid pinned file')
        names.add(name)
        path = voice_dir / name
        try:
            with urlopen(Request(url, headers={'Accept-Encoding': 'identity'}), timeout=120) as response, path.open('wb') as out:
                remaining = size
                while remaining:
                    block = response.read(min(1024 * 1024, remaining))
                    if not block:
                        raise ValueError('short download: ' + name)
                    out.write(block)
                    remaining -= len(block)
                if response.read(1):
                    raise ValueError('download exceeds pinned size: ' + name)
            verify_file(path, sha)
        except Exception:
            path.unlink(missing_ok=True)
            raise


def write_wav(path, audio, sample_rate):
    import numpy as np
    data = np.asarray(audio)
    if data.ndim != 1 or data.size == 0 or not np.isfinite(data).all() or type(sample_rate) is not int or sample_rate <= 0:
        raise ValueError('invalid mono waveform or sample rate')
    pcm = (np.clip(data, -1, 1) * 32767).astype('<i2')
    with wave.open(str(path), 'wb') as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(sample_rate)
        wav.writeframes(pcm.tobytes())
    return int(data.size)


def process_tree_rss(pid):
    """Approximate simultaneous resident bytes via Linux procfs."""
    pending, seen, total = [pid], set(), 0
    while pending:
        current = pending.pop()
        if current in seen:
            continue
        seen.add(current)
        try:
            proc = Path('/proc') / str(current)
            statm = (proc / 'statm').read_text().split()
            total += int(statm[1]) * os.sysconf('SC_PAGE_SIZE')
            for task in (proc / 'task').iterdir():
                try:
                    pending.extend(int(x) for x in (task / 'children').read_text().split())
                except FileNotFoundError:
                    pass
        except (FileNotFoundError, ProcessLookupError):
            continue
    return total


class PeakRSS:
    def __init__(self):
        self.peak = 0
        self.stop = threading.Event()
        self.thread = threading.Thread(target=self.sample, daemon=True)

    def sample(self):
        while not self.stop.is_set():
            self.peak = max(self.peak, process_tree_rss(os.getpid()))
            self.stop.wait(0.01)

    def __enter__(self):
        self.peak = process_tree_rss(os.getpid())
        self.thread.start()
        return self

    def __exit__(self, *args):
        self.stop.set()
        self.thread.join()
        self.peak = max(self.peak, process_tree_rss(os.getpid()))


def warm_seeds(synth, seeds):
    """Build per-seed caches and phonemizer state before timing (setup, not synthesis)."""
    from sanotts import nano_dsp, nano_rng
    meta = synth.pack.offsets
    channels = int(meta['NANO_NOISE_CH'])
    max_tokens = getattr(synth, '_max_tokens', int(meta['NANO_DUR_MAX_TOKENS']))
    frames = max_tokens * int(meta['NANO_DUR_MAX_DURATION'])
    start = time.monotonic()
    nano_weights = getattr(synth, '_nano_weights', None)
    if callable(nano_weights):
        nano_weights()
    dsp_weights = getattr(synth, '_dsp_weights', None)
    dsp = dsp_weights() if callable(dsp_weights) else None
    front = getattr(synth, '_piper_front', None)
    if front is not None:
        front.sentences('ma')
    for seed in seeds:
        nano_rng.warm_noise(seed, channels, frames)
        if dsp is not None:
            nano_dsp.DspStream(dsp, seed=seed)
    return time.monotonic() - start


def render_sample(synth, text, seed):
    """Render one sample with an explicit nano seed through the Piper text path.

    Synthesizer.synthesize(text) has no seed argument; synthesize_ids(ids, seed=...)
    does, and the voice's PiperFront produces the same per-sentence ids that
    synthesize(text) uses internally.
    """
    import numpy as np
    front = getattr(synth, '_piper_front', None)
    if front is None:
        raise ValueError('voice has no piper-espeak front end; cannot pass seed')
    pieces, sample_rate = [], None
    for ids in front.sentences(text):
        result = synth.synthesize_ids(ids, seed=seed)
        pieces.append(np.asarray(result.audio))
        sample_rate = result.sample_rate
    if not pieces:
        raise ValueError('no phoneme sentences for stimulus')
    return np.concatenate(pieces), sample_rate


def synthesize_samples(synth, protocol, output):
    results = []
    tasks = [(i, text, seed, f'{i:02d}-{seed}.wav')
             for i, text in enumerate(protocol['stimuli']) for seed in protocol['seed']]
    for i, text, seed, name in tasks:
        path = output / name
        row = {'mode': 'text', 'stimulus_index': i, 'text': text, 'seed': seed, 'seed_status': 'supported',
               'call': 'synth.synthesize_ids(synth._piper_front.sentences(text)[...], seed=seed)'}
        try:
            with PeakRSS() as memory:
                start = time.monotonic()
                audio, sample_rate = render_sample(synth, text, seed)
                elapsed = time.monotonic() - start
            row['peak_rss_bytes'] = memory.peak
            samples = write_wav(path, audio, sample_rate)
            row.update(status='ok', wav=str(path), sha256=digest(path), bytes=path.stat().st_size,
                       samples=samples, sample_rate=sample_rate, synthesis_seconds=elapsed,
                       rtf=elapsed / (samples / sample_rate))
        except Exception as exc:
            path.unlink(missing_ok=True)
            row.update(status='failed', reason=f'{type(exc).__name__}: {exc}')
        results.append(row)
    return results


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--pins', required=True, type=Path, help='external pinned voice JSON/YAML file')
    parser.add_argument('--budget-approval', type=Path, help='full pipeline HEAD-budget approval JSON')
    parser.add_argument('--existing-clip-bytes', type=int, required=True, help='total report clip bytes from all other arms')
    parser.add_argument('--protocol', type=Path, default=HERE / 'protocol.yml')
    args = parser.parse_args(argv)
    try:
        require_concourse()
        if platform.system() != 'Linux':
            raise ValueError('RSS measurement requires Linux')
        root = Path(os.environ['TMPDIR']).resolve(strict=True)
        output = args.output.resolve()
        if output == root or not output.is_relative_to(root):
            raise ValueError('output must be a new directory inside TMPDIR')
        p = read_protocol(args.protocol)
        pins = json.loads(args.pins.read_text(encoding='utf-8'))
        require_passing_pins(pins)
        approval = json.loads(args.budget_approval.read_text(encoding='utf-8')) if args.budget_approval else None
        budget = validate_approval(approval, pins, p['execution']['download_limit_bytes_exclusive'])
        if args.existing_clip_bytes < 0:
            raise ValueError('existing clip bytes must be nonnegative')
        output.mkdir(parents=True, exist_ok=False)
    except (ValueError, OSError, KeyError, TypeError) as exc:
        print(str(exc), file=sys.stderr)
        return 2
    report = {'arm': 'SanoTTS', 'status': 'failed', 'results': [], 'prompt_hash': p['prompt_hash'],
              'protocol_seeds': p['seed'], 'seed_policy': 'all three protocol seeds rendered per stimulus through Synthesizer.synthesize_ids(ids, seed=seed); PiperFront supplies per-sentence ids',
              'pins_sha256': digest(args.pins), 'pins': pins, 'budget_approval': approval, 'budget_total_bytes': budget,
              'budget_limitations': 'Pipeline attests full inventory and HEAD sizes; runner cannot establish completeness or verify prior HEAD requests. Pins preflight covers voice only.',
              'runtime_limitations': 'Runtime dependencies and installed code revision are supplied by pipeline and not verified by this runner; scoring and IPA probe not performed.',
              'rtf_method': 'monotonic wall time for PiperFront.sentences(text) + synth.synthesize_ids(ids, seed=seed) / audio duration; model loading, per-seed cache/phonemizer warmup and WAV writing excluded',
              'rss_method': 'Per sample: sum Linux procfs resident pages over process and descendants, sampled every 10ms during synthesis; short peaks and short-lived children can be missed. Top-level peak_rss_bytes is RUSAGE_SELF high-water, not tree RSS.',
              'environment': {'platform': platform.platform(), 'python': sys.version, 'build_id': os.environ['BUILD_ID'], 'pipeline': os.environ['BUILD_PIPELINE_NAME']}}
    try:
        for key, value in {'CUDA_VISIBLE_DEVICES': '', 'OMP_NUM_THREADS': '1', 'OPENBLAS_NUM_THREADS': '1', 'MKL_NUM_THREADS': '1', 'XDG_CACHE_HOME': str(output / 'cache'), 'HOME': str(output / 'home')}.items():
            os.environ[key] = value
        voice = output / 'voice'
        download_voice(pins, voice)
        from sanotts import Synthesizer
        start = time.monotonic()
        synth = Synthesizer(voice_dir=str(voice))
        report['load_seconds'] = time.monotonic() - start
        report['seed_warmup_seconds'] = warm_seeds(synth, p['seed'])
        wavdir = output / 'wav'
        wavdir.mkdir()
        report['results'] = synthesize_samples(synth, p, wavdir)
        report['peak_rss_bytes'] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024
        if any(row['status'] != 'ok' for row in report['results']):
            report['status'] = 'partial_failure'
            report['reason'] = 'one or more samples failed; no report clips selected'
        else:
            try:
                clip_seed = p['seed'][0]
                selected = select_clips([r for r in report['results'] if r['seed'] == clip_seed], args.existing_clip_bytes)
                report['report_clips'] = [{'stimulus': r['text'], 'path': r['wav'], 'sha256': r['sha256'], 'bytes': r['bytes'], 'seed': r['seed']} for r in selected]
                report['clip_budget'] = {'existing_bytes': args.existing_clip_bytes, 'new_bytes': sum(r['bytes'] for r in selected), 'limit_bytes': CLIP_LIMIT}
                report['status'] = 'complete'
            except ValueError as exc:
                report['status'] = 'clip_budget_exceeded'
                report['reason'] = str(exc)
    except Exception as exc:
        report['reason'] = f'{type(exc).__name__}: {exc}'
        report['peak_rss_bytes'] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024
    (output / 'manifest.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(output / 'manifest.json')
    return 0 if report['status'] == 'complete' else 1


if __name__ == '__main__':
    sys.exit(main())
