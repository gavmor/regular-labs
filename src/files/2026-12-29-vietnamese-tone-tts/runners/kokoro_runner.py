#!/usr/bin/env python3
"""Kokoro-82M CPU experiment runner. Synthesis requires an approved Concourse task."""
import argparse
import json
import os
from pathlib import Path
import platform
import resource
import signal
import struct
import subprocess
import sys
import time
import wave
import zlib
from urllib.request import Request, urlopen

from kanti_runner import read_protocol, require_concourse
import kokoro_pins as pins

HERE = Path(__file__).resolve().parent
REVISION = pins.MODEL_REVISION
FILES = pins.MODEL_FILES
BASE = pins.MODEL_BASE
LIMIT = pins.LIMIT
IPA_PROBE = 'ŋɔːj˨˩'

# Convenience aliases kept module-level for callers/tests of this runner.
head_size = pins.head_size
sha256 = pins.sha256
preflight = pins.preflight


def generate(pipeline, mode, text, voice):
    """Consume upstream's lazy generator so elapsed time includes inference."""
    if mode == 'text':
        return list(pipeline(text, voice=voice, speed=1))
    if mode == 'ipa':
        return list(pipeline.generate_from_tokens(text, voice=voice, speed=1))
    raise ValueError('invalid mode: ' + mode)


def phoneme_probe(vocab):
    text = IPA_PROBE
    return {'input': text, 'mapping': {c: vocab[c] for c in text if c in vocab},
            'ids': [vocab[c] for c in text if c in vocab],
            'unsupported': list(dict.fromkeys(c for c in text if c not in vocab)),
            'note': 'An accepted call is not evidence of faithful tone realization.'}


def download(url, path, size):
    path.parent.mkdir(parents=True, exist_ok=True)
    with urlopen(Request(url, headers={'Accept-Encoding': 'identity'}), timeout=120) as response, path.open('wb') as stream:
        remaining = size
        while remaining:
            chunk = response.read(min(1048576, remaining))
            if not chunk:
                raise ValueError('short download: ' + url)
            stream.write(chunk)
            remaining -= len(chunk)
        if response.read(1):
            raise ValueError('download exceeded HEAD size: ' + url)


def make_tasks(protocol):
    """Keep the Kanti-arm task shape: 12 stimuli x 3 seeds."""
    return [(i, text, seed) for i, text in enumerate(protocol['stimuli']) for seed in protocol['seed']]


def read_phoneme_map(path, protocol):
    """Load a JSON object mapping each protocol stimulus to a phoneme/IPA string."""
    data = json.loads(Path(path).read_text(encoding='utf-8'))
    if not isinstance(data, dict):
        raise ValueError('phoneme map must be a JSON object keyed by stimulus')
    stimuli = protocol['stimuli']
    if set(data) != set(stimuli):
        missing = sorted(set(stimuli) - set(data))
        extra = sorted(set(data) - set(stimuli))
        raise ValueError(f'phoneme map must cover exactly the 12 stimuli; missing={missing} extra={extra}')
    result = {}
    for stimulus in stimuli:
        value = data[stimulus]
        if not isinstance(value, str) or not value.strip() or '\n' in value or '\r' in value:
            raise ValueError('invalid phoneme string for stimulus: ' + stimulus)
        result[stimulus] = value
    return result


def make_task_plan(protocol, phoneme_map=None):
    """Build per-seed tasks; an optional phoneme map switches all stimuli to IPA input."""
    tasks = []
    for i, stimulus in enumerate(protocol['stimuli']):
        for seed in protocol['seed']:
            if phoneme_map is None:
                tasks.append({'index': i, 'mode': 'text', 'stimulus': stimulus,
                              'text': stimulus, 'seed': seed, 'name': f'{i:02d}-{seed}.wav'})
            else:
                tasks.append({'index': i, 'mode': 'ipa', 'stimulus': stimulus,
                              'text': phoneme_map[stimulus], 'seed': seed, 'name': f'{i:02d}-{seed}.wav'})
    # Probe extra: same IPA string Kanti probed; kept in both modes for comparability.
    tasks.append({'index': None, 'mode': 'ipa', 'stimulus': None, 'text': IPA_PROBE,
                  'seed': protocol['seed'][0], 'name': 'ipa-probe.wav'})
    return tasks


def worker(model_dir, wav, mode, text, seed, result_path):
    """Run one isolated CPU sample; called only after the parent's preflight."""
    require_concourse()
    import torch
    from kokoro import KModel, KPipeline
    started = time.monotonic()
    torch.set_num_threads(1)
    torch.manual_seed(seed)
    model = KModel(config=str(model_dir / FILES[0]), model=str(model_dir / FILES[1])).to('cpu').eval()
    pipeline = KPipeline(lang_code='z', model=model, device='cpu')
    voice = str(model_dir / FILES[2])
    pipeline.load_voice(voice)
    setup_seconds = time.monotonic() - started
    started = time.monotonic()
    # Keep autograd from inflating peak RAM; tiny shim for unit-test fake torch.
    no_grad = torch.no_grad() if hasattr(torch, 'no_grad') else _NullContext()
    with no_grad:
        chunks = generate(pipeline, mode, text, voice)
    synthesis_seconds = time.monotonic() - started
    samples = []
    for chunk in chunks:
        if chunk.audio is None:
            raise ValueError('empty audio chunk')
        samples.extend(float(x) for x in chunk.audio)
    if not samples:
        raise ValueError('empty audio')
    with wave.open(str(wav), 'wb') as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(24000)
        f.writeframes(b''.join(struct.pack('<h', max(-32768, min(32767, round(x * 32767)))) for x in samples))
    result = {'samples': len(samples), 'sample_rate': 24000, 'setup_seconds': setup_seconds,
              'synthesis_seconds': synthesis_seconds, 'rtf': synthesis_seconds / (len(samples) / 24000),
              'phonemes': [x.phonemes for x in chunks], 'probe': phoneme_probe(model.vocab),
              'self_peak_rss_bytes': resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024}
    result_path.write_text(json.dumps(result, ensure_ascii=False), encoding='utf-8')


class _NullContext:
    def __enter__(self):
        return None

    def __exit__(self, *args):
        return False


def _png_chunk(kind, payload):
    return (struct.pack('>I', len(payload)) + kind + payload
            + struct.pack('>I', zlib.crc32(kind + payload) & 0xffffffff))


def encode_png(pixels):
    """Encode an (h, w, 3) uint8 RGB array as PNG using only numpy + stdlib."""
    height, width, channels = pixels.shape
    if channels != 3:
        raise ValueError('PNG encoder expects RGB pixels')
    raw = b''.join(b'\x00' + pixels[row].tobytes() for row in range(height))
    return (b'\x89PNG\r\n\x1a\n'
            + _png_chunk(b'IHDR', struct.pack('>IIBBBBB', width, height, 8, 2, 0, 0, 0))
            + _png_chunk(b'IDAT', zlib.compress(raw, 9))
            + _png_chunk(b'IEND', b''))


def render_spectrogram_png(wav_path, png_path, width=640, height=256):
    """Render a log-magnitude STFT spectrogram PNG with numpy only (no matplotlib)."""
    import numpy as np
    with wave.open(str(wav_path), 'rb') as wav:
        if wav.getnchannels() != 1 or wav.getsampwidth() != 2:
            raise ValueError('spectrogram requires 16-bit mono WAV')
        sample_rate = wav.getframerate()
        samples = np.frombuffer(wav.readframes(wav.getnframes()), dtype='<i2').astype(np.float32) / 32768.0
    if samples.size < 16:
        raise ValueError('audio too short for spectrogram')
    nfft = min(512, max(32, 1 << int(np.ceil(np.log2(samples.size)))))
    if samples.size < nfft:
        samples = np.pad(samples, (0, nfft - samples.size))
    hop = max(1, (samples.size - nfft) // max(1, width - 1))
    window = np.hanning(nfft).astype(np.float32)
    frames = [np.abs(np.fft.rfft(samples[start:start + nfft] * window))
              for start in range(0, samples.size - nfft + 1, hop)]
    spec = np.stack(frames, axis=1)  # freq x time
    db = 20.0 * np.log10(spec + 1e-6)
    top = float(db.max())
    norm = np.clip((db - (top - 80.0)) / 80.0, 0.0, 1.0)
    cols = np.linspace(0, norm.shape[1] - 1, width).astype(int)
    rows = np.linspace(norm.shape[0] - 1, 0, height).astype(int)  # low freq at bottom
    img = norm[rows][:, cols]
    red = np.clip(img * 2.0, 0.0, 1.0)
    green = np.clip(img * 2.0 - 0.6, 0.0, 1.0)
    blue = np.clip(0.5 * np.sin(img * np.pi), 0.0, 1.0)
    rgb = np.stack([red, green, blue], axis=-1)
    png_path = Path(png_path)
    png_path.parent.mkdir(parents=True, exist_ok=True)
    png_path.write_bytes(encode_png((rgb * 255).astype('uint8')))
    return png_path


def generate_spectrograms(rows, outdir, seed=None, renderer=None):
    """Render one spectrogram per ok stimulus row for the chosen seed."""
    renderer = renderer or render_spectrogram_png
    outdir = Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    records = []
    for row in rows:
        if row.get('status') != 'ok' or row.get('stimulus') is None:
            continue
        if seed is not None and row.get('seed') != seed:
            continue
        png = outdir / (Path(row['wav']).stem + '.png')
        record = {'stimulus': row.get('stimulus'), 'seed': row.get('seed'),
                  'mode': row.get('mode'), 'wav': row['wav'], 'png': str(png)}
        try:
            renderer(Path(row['wav']), png)
            if not png.is_file() or png.stat().st_size == 0:
                raise ValueError('empty spectrogram')
            record.update(status='ok', bytes=png.stat().st_size, sha256=sha256(png))
        except Exception as exc:
            record.update(status='failed', reason=f'{type(exc).__name__}: {exc}')
        records.append(record)
    return records


def tree_rss(pid):
    """Sample simultaneous Linux process-tree RSS; short-lived children may be missed."""
    processes = {}
    for p in Path('/proc').iterdir():
        if not p.name.isdigit():
            continue
        try:
            stat = (p / 'stat').read_text().rsplit(')', 1)[1].split()
            processes[int(p.name)] = (int(stat[1]), int((p / 'statm').read_text().split()[1]) * os.sysconf('SC_PAGE_SIZE'))
        except (OSError, ValueError, IndexError):
            continue
    descendants = {pid}
    while True:
        expanded = descendants | {p for p, (parent, _) in processes.items() if parent in descendants}
        if expanded == descendants:
            break
        descendants = expanded
    return sum(processes[p][1] for p in descendants if p in processes)


def run_sample(model_dir, wav, mode, text, seed, timeout=300):
    result_path = wav.with_suffix('.json')
    args = [sys.executable, '-c',
            'import sys; from pathlib import Path; from kokoro_runner import worker; worker(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], sys.argv[4], int(sys.argv[5]), Path(sys.argv[6]))',
            str(model_dir), str(wav), mode, text, str(seed), str(result_path)]
    env = os.environ.copy()
    env.update(HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1', CUDA_VISIBLE_DEVICES='')
    env['PYTHONPATH'] = str(HERE) + os.pathsep + env.get('PYTHONPATH', '')
    import tempfile
    peak = 0
    try:
        with tempfile.TemporaryFile(mode='w+t') as log:
            proc = subprocess.Popen(args, stdout=log, stderr=subprocess.STDOUT, env=env, start_new_session=True)
            deadline = time.monotonic() + timeout
            while proc.poll() is None:
                peak = max(peak, tree_rss(proc.pid))
                if time.monotonic() >= deadline:
                    os.killpg(proc.pid, signal.SIGKILL); proc.wait()
                    raise subprocess.TimeoutExpired(args, timeout)
                time.sleep(0.01)
            log.seek(0)
            output = log.read()[-10000:]
            if proc.returncode:
                raise ValueError('worker failed: ' + output)
        data = json.loads(result_path.read_text(encoding='utf-8'))
        with wave.open(str(wav), 'rb') as f:
            if f.getnchannels() != 1 or f.getsampwidth() != 2 or f.getframerate() != data['sample_rate'] or f.getnframes() != data['samples']:
                raise ValueError('invalid output WAV')
        data.update(peak_rss_bytes=max(peak, data.pop('self_peak_rss_bytes')),
                    wav=str(wav), sha256=sha256(wav), bytes=wav.stat().st_size, call=args, status='ok')
        return data
    except Exception:
        wav.unlink(missing_ok=True)
        raise
    finally:
        result_path.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--protocol', type=Path, default=HERE / 'protocol.yml')
    parser.add_argument('--phoneme-map', type=Path, default=None,
                        help='optional JSON object mapping each of the 12 stimuli to a phoneme/IPA string')
    parser.add_argument('--spectrograms', action='store_true',
                        help='render one PNG spectrogram per stimulus for the first protocol seed')
    args = parser.parse_args()
    try:
        require_concourse()
        if platform.system() != 'Linux':
            raise ValueError('process-tree RSS requires Linux')
        root = Path(os.environ['TMPDIR']).resolve(strict=True)
        output = args.output.resolve()
        if output == root or not output.is_relative_to(root):
            raise ValueError('output must be a new directory inside TMPDIR')
        output.mkdir(parents=True, exist_ok=False)
    except (ValueError, OSError, KeyError) as exc:
        print(str(exc), file=sys.stderr)
        return 2
    report = {'arm': 'Kokoro-82M', 'revision': REVISION, 'status': 'dropped',
              'results': [], 'pinned_files': [], 'model_sha256': {},
              'environment': {'platform': platform.platform(), 'python': sys.version,
                              'build_id': os.environ['BUILD_ID'], 'pipeline': os.environ['BUILD_PIPELINE_NAME']}}
    try:
        protocol = read_protocol(args.protocol)
        report['prompt_hash'] = protocol['prompt_hash']
        phoneme_map = None
        if args.phoneme_map is not None:
            phoneme_map = read_phoneme_map(args.phoneme_map, protocol)
            report['phoneme_map'] = phoneme_map
        deps = pins.load_dependency_pins()
        models = pins.model_pins()
        report['dependency_lock_sha256'] = pins.sha256(pins.LOCKFILE)
        report['pinned_files'].extend([
            {'kind': 'dependency', 'name': item['name'], 'version': item['version'],
             'filename': item['filename'], 'url': item['url'], 'sha256': item['sha256'],
             'size': item['size']} for item in deps
        ])
        urls = {name: BASE + name for name in FILES}
        start = time.monotonic()
        sizes = preflight(models + deps, protocol['execution']['download_limit_bytes_exclusive'])
        report['preflight'] = {'sizes': sizes, 'bytes': sum(sizes.values()), 'seconds': time.monotonic() - start,
                               'model_bytes': sum(sizes[name] for name in FILES),
                               'dependency_bytes': sum(sizes[item['name']] for item in deps),
                               'files': len(models) + len(deps)}
        model_dir = output / 'model'
        for name, url in urls.items():
            path = model_dir / name
            download(url, path, sizes[name])
            digest = sha256(path)
            report['model_sha256'][name] = digest
            report['pinned_files'].append({'kind': 'model', 'name': name, 'revision': REVISION,
                                           'url': url, 'sha256': digest, 'size': path.stat().st_size})
        report['rss_method'] = 'Linux sampled simultaneous process-tree RSS at 10ms plus worker ru_maxrss; includes loading; short-lived children may be missed'
        report['rtf_method'] = 'monotonic wall time consuming pipeline generator / audio duration; model and voice loading excluded'
        report['seed_policy'] = 'torch.manual_seed per sample; seed effect not assumed'
        report['scoring'] = 'Not performed; scoring dependencies are not downloaded by this runner.'
        wavdir = output / 'wav'; wavdir.mkdir()
        for task in make_task_plan(protocol, phoneme_map):
            item = {'mode': task['mode'], 'text': task['text'], 'stimulus': task['stimulus'], 'seed': task['seed']}
            try:
                item.update(run_sample(model_dir, wavdir / task['name'], task['mode'], task['text'], task['seed']))
            except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as exc:
                item.update(status='failed', reason=str(exc))
            report['results'].append(item)
        if args.spectrograms:
            report['spectrograms'] = generate_spectrograms(
                report['results'], output / 'spectrograms', seed=protocol['seed'][0],
                renderer=render_spectrogram_png)
        report['status'] = 'complete' if all(x['status'] == 'ok' for x in report['results']) else 'partial_failure'
    except (ValueError, OSError, KeyError, TypeError, subprocess.SubprocessError) as exc:
        report['reason'] = str(exc)
    (output / 'manifest.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(output / 'manifest.json')
    if report['status'] not in ('complete', 'partial_failure'):
        print('status:', report['status'], report.get('reason', ''), file=sys.stderr)
    return 0 if report['status'] in ('complete', 'partial_failure') else 1


if __name__ == '__main__':
    sys.exit(main())
