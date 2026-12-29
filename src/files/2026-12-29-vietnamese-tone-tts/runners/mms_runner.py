#!/usr/bin/env python3
"""MMS-vie CPU experiment runner. Generation requires an approved Concourse task.

Primary path: coqui-tts VITS inference directly on the pinned
JustinJoshi/mms-tts-vie checkpoint (Coqui's load_fairseq_checkpoint handles the
fairseq VITS key mapping and character vocabulary; no Transformers conversion).
If that attempt fails, the runner substitutes facebook/mms-tts-vie (official
Transformers VITS checkpoint, same CC-BY-NC-4.0 licence), records the
substitution, and continues.
"""
import argparse
from array import array
import hashlib
import json
import math
import os
from pathlib import Path
import platform
import re
import resource
import shutil
import sys
import threading
import time
import unicodedata
import wave
from urllib.request import Request, urlopen

import kanti_runner
import mms_preflight

HERE = Path(__file__).resolve().parent
REPOSITORY = 'JustinJoshi/mms-tts-vie'
REVISION = '9281d03e9a26a9b5eaef1b2c926dbf595815c9f9'
LICENSE = 'CC-BY-NC-4.0'
FALLBACK_REPOSITORY = 'facebook/mms-tts-vie'
FALLBACK_REVISION = 'b58928d033932a49aa8e3d6cf11625b25fe928d2'
FALLBACK_LICENSE = 'CC-BY-NC-4.0'
PRIMARY_FILES = ('model.pth', 'config.json', 'vocab.txt')
CLIP_LIMIT = 25_000_000
DEFAULT_RUNTIME_BUDGET = HERE / 'arms/mms/runtime-budget.json'
DEFAULT_FALLBACK_BUDGET = HERE / 'arms/mms/fallback-budget.json'


def normalize_text(text):
    """NFC-normalize Vietnamese text; tone marks/diacritics are preserved."""
    if not isinstance(text, str) or not text:
        raise ValueError('text must be a non-empty string')
    return unicodedata.normalize('NFC', text)


def sample_tasks(protocol):
    """Build the same protocol-driven (stimulus, seed) matrix as the Kanti arm."""
    tasks = []
    for i, text in enumerate(protocol['stimuli']):
        normalized = normalize_text(text)
        for seed in protocol['seed']:
            tasks.append({'stimulus_index': i, 'text': text, 'stimulus': text,
                          'normalized_text': normalized, 'seed': seed})
    return tasks


def upload_verified(client, source, bucket, key, readback):
    """Upload an existing archive and verify bytes obtained from object storage."""
    if source.resolve() == readback.resolve():
        raise ValueError('read-back path must differ from source')
    expected = kanti_runner.digest(source)
    try:
        client.upload_file(str(source), bucket, key)
        client.download_file(bucket, key, str(readback))
        if kanti_runner.digest(readback) != expected:
            raise ValueError('S3 read-back hash mismatch')
    finally:
        readback.unlink(missing_ok=True)
    return expected


def select_clips(rows, seed=11, limit=CLIP_LIMIT, existing_bytes=0):
    """Select one seed for each supplied arm/stimulus under a cross-arm budget."""
    if type(limit) is not int or limit < 0 or type(existing_bytes) is not int or existing_bytes < 0:
        raise ValueError('invalid clip budget')
    selected = []
    seen = set()
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError('invalid clip row')
        if row.get('seed') != seed:
            continue
        if row.get('status', 'ok') != 'ok':
            raise ValueError('cannot select failed sample')
        arm = row.get('arm')
        stimulus = row.get('stimulus', row.get('text'))
        if not isinstance(arm, str) or not arm or not isinstance(stimulus, str) or not stimulus:
            raise ValueError('clip row requires arm and stimulus')
        key = (arm, stimulus)
        if key in seen:
            raise ValueError('duplicate arm/stimulus clip')
        if type(row.get('bytes')) is not int or row['bytes'] < 0:
            raise ValueError('invalid clip size')
        seen.add(key)
        selected.append(row)
    if existing_bytes + sum(row['bytes'] for row in selected) > limit:
        raise ValueError('cross-arm clip budget exceeded')
    return selected


def copy_report_clips(rows, source_wav_dir, dest_dir, seed=11, limit=CLIP_LIMIT,
                      existing_bytes=0, path_prefix='mms/', expected_stimuli=None):
    """Copy selected report clips beside the report, verifying size and SHA-256."""
    selected = select_clips(rows, seed=seed, limit=limit, existing_bytes=existing_bytes)
    if expected_stimuli is not None:
        got = sorted(row.get('stimulus', row.get('text')) for row in selected)
        if got != sorted(expected_stimuli):
            raise ValueError('clip selection coverage mismatch')
    source_root = Path(source_wav_dir)
    dest = Path(dest_dir)
    dest.mkdir(parents=True, exist_ok=True)
    clips = []
    for row in selected:
        src = source_root / Path(row['wav']).name
        if not src.is_file() or src.stat().st_size != row['bytes']:
            raise ValueError('missing or size-mismatched wav: ' + str(src))
        dst = dest / src.name
        shutil.copyfile(src, dst)
        digest = kanti_runner.digest(dst)
        if 'sha256' in row and digest != row['sha256']:
            raise ValueError('wav hash mismatch: ' + str(src))
        clips.append({'stimulus': row.get('stimulus', row.get('text')), 'seed': seed,
                      'path': path_prefix + dst.name, 'sha256': digest,
                      'bytes': dst.stat().st_size})
    return clips


def copy_manifest_only(source_dir, dest_dir):
    """Copy only manifest.json into a destination guaranteed to contain no raw WAVs."""
    source = Path(source_dir) / 'manifest.json'
    if not source.is_file():
        raise FileNotFoundError(str(source))
    dest = Path(dest_dir)
    dest.mkdir(parents=True, exist_ok=True)
    target = dest / 'manifest.json'
    shutil.copyfile(source, target)
    if any(p.is_file() and p.suffix.lower() == '.wav' for p in dest.rglob('*')):
        raise ValueError('raw WAV file present in manifest-only output')
    return target


def _load_json_budget(path, schema):
    data = json.loads(Path(path).read_text(encoding='utf-8'))
    if not isinstance(data, dict) or data.get('schema') != schema:
        raise ValueError('invalid budget schema: ' + str(schema))
    return data


def load_runtime_budget(path):
    data = _load_json_budget(path, 'mms-runtime-budget/v1')
    packages = data.get('packages')
    if not isinstance(packages, list) or not packages:
        raise ValueError('runtime budget has no packages')
    rows = []
    seen = set()
    for item in packages:
        if not isinstance(item, dict):
            raise ValueError('invalid runtime budget entry')
        name, version, url = item.get('name'), item.get('version'), item.get('url')
        size, sha = item.get('size_bytes'), item.get('sha256')
        if (not isinstance(name, str) or not name or not isinstance(version, str) or not version
                or not isinstance(url, str) or not url.startswith('https://') or url in seen
                or type(size) is not int or size < 0
                or not isinstance(sha, str) or not re.fullmatch(r'[0-9a-f]{64}', sha)):
            raise ValueError('invalid runtime budget package')
        seen.add(url)
        rows.append({'name': name, 'version': version, 'kind': item.get('kind'),
                     'url': url, 'size_bytes': size, 'sha256': sha})
    total = sum(row['size_bytes'] for row in rows)
    if data.get('total_bytes') != total:
        raise ValueError('runtime budget total mismatch')
    return {'schema': data['schema'], 'python': data.get('python'),
            'platform': data.get('platform'), 'source': data.get('source'),
            'packages': rows, 'total_bytes': total}


def load_fallback_budget(path):
    data = _load_json_budget(path, 'mms-fallback-budget/v1')
    if data.get('repository') != FALLBACK_REPOSITORY or data.get('revision') != FALLBACK_REVISION:
        raise ValueError('fallback repository or revision mismatch')
    if data.get('license') != FALLBACK_LICENSE:
        raise ValueError('fallback licence mismatch')
    files = data.get('files')
    if not isinstance(files, list) or not files:
        raise ValueError('fallback budget has no files')
    prefix = f'https://huggingface.co/{FALLBACK_REPOSITORY}/resolve/{FALLBACK_REVISION}/'
    rows = []
    seen_paths, seen_urls = set(), set()
    for item in files:
        if not isinstance(item, dict):
            raise ValueError('invalid fallback budget entry')
        name, url = item.get('path'), item.get('url')
        size, sha = item.get('size_bytes'), item.get('sha256')
        if (not isinstance(name, str) or not name or Path(name).name != name or name in ('.', '..')
                or name in seen_paths or not isinstance(url, str) or not url.startswith(prefix)
                or url in seen_urls or type(size) is not int or size < 0
                or not isinstance(sha, str) or not re.fullmatch(r'[0-9a-f]{64}', sha)):
            raise ValueError('invalid fallback budget file')
        seen_paths.add(name)
        seen_urls.add(url)
        rows.append({'path': name, 'url': url, 'size_bytes': size, 'sha256': sha})
    total = sum(row['size_bytes'] for row in rows)
    if data.get('total_bytes') != total:
        raise ValueError('fallback budget total mismatch')
    return {'schema': data['schema'], 'repository': data['repository'],
            'revision': data['revision'], 'license': data['license'],
            'files': rows, 'total_bytes': total}


def run_size_preflight(protocol, runtime_budget_path=None, fallback_budget_path=None):
    """HEAD every named model, runtime-dependency and fallback file before any download."""
    runtime_budget_path = Path(runtime_budget_path or DEFAULT_RUNTIME_BUDGET)
    fallback_budget_path = Path(fallback_budget_path or DEFAULT_FALLBACK_BUDGET)
    limit = min(kanti_runner.LIMIT, protocol['execution']['download_limit_bytes_exclusive'])
    result = {'arm': REPOSITORY, 'revision': REVISION, 'license': LICENSE,
              'limit_bytes_exclusive': limit, 'verdict': 'DROPPED',
              'total_bytes': None, 'components': {}}
    try:
        primary = mms_preflight.run_preflight()
        result['components']['primary_repository'] = primary
        if not isinstance(primary, dict) or primary.get('verdict') != 'PASS':
            reason = primary.get('reason') if isinstance(primary, dict) else 'invalid shared preflight result'
            raise ValueError('shared MMS repository preflight DROPPED: ' + str(reason))
        total = primary.get('total_bytes')
        if type(total) is not int or total < 0:
            raise ValueError('shared preflight total invalid')
        runtime = load_runtime_budget(runtime_budget_path)
        runtime_files = []
        for item in runtime['packages']:
            size = mms_preflight.head_size(item['url'])
            if type(size) is not int or size != item['size_bytes']:
                raise ValueError(f"runtime HEAD size mismatch for {item['name']}: {size} != {item['size_bytes']}")
            runtime_files.append(dict(item, head_bytes=size))
        runtime_total = sum(item['head_bytes'] for item in runtime_files)
        result['components']['runtime'] = {
            'schema': runtime['schema'], 'python': runtime.get('python'),
            'platform': runtime.get('platform'), 'source': runtime.get('source'),
            'package_count': len(runtime_files), 'total_bytes': runtime_total,
            'files': runtime_files}
        total += runtime_total
        fallback = load_fallback_budget(fallback_budget_path)
        fallback_files = []
        for item in fallback['files']:
            size = mms_preflight.head_size(item['url'])
            if type(size) is not int or size != item['size_bytes']:
                raise ValueError(f"fallback HEAD size mismatch for {item['path']}: {size} != {item['size_bytes']}")
            fallback_files.append(dict(item, head_bytes=size))
        fallback_total = sum(item['head_bytes'] for item in fallback_files)
        result['components']['fallback'] = {
            'repository': fallback['repository'], 'revision': fallback['revision'],
            'license': fallback['license'], 'file_count': len(fallback_files),
            'total_bytes': fallback_total, 'files': fallback_files}
        total += fallback_total
        result['total_bytes'] = total
        if total >= limit:
            result['reason'] = f'combined HEAD Content-Length {total} reaches or exceeds exclusive limit {limit}'
        else:
            result['verdict'] = 'PASS'
    except (OSError, ValueError, KeyError, TypeError) as exc:
        result['reason'] = str(exc)
    return result


def validate_preflight(preflight, protocol):
    if not isinstance(preflight, dict):
        raise ValueError('preflight must be an object')
    limit = min(kanti_runner.LIMIT, protocol['execution']['download_limit_bytes_exclusive'])
    if preflight.get('arm') != REPOSITORY or preflight.get('revision') != REVISION:
        raise ValueError('preflight arm or revision mismatch')
    if preflight.get('limit_bytes_exclusive') != limit:
        raise ValueError('preflight limit mismatch')
    if preflight.get('verdict') not in ('PASS', 'DROPPED'):
        raise ValueError('unknown preflight verdict')
    if preflight['verdict'] == 'PASS':
        total = preflight.get('total_bytes')
        if type(total) is not int or total < 0 or total >= limit:
            raise ValueError('PASS preflight has invalid total')
        components = preflight.get('components')
        if not isinstance(components, dict) or not {'primary_repository', 'runtime', 'fallback'} <= set(components):
            raise ValueError('PASS preflight missing budget components')
        primary = components['primary_repository']
        runtime = components['runtime']
        fallback = components['fallback']
        if not isinstance(runtime, dict) or not isinstance(fallback, dict):
            raise ValueError('PASS preflight has invalid components')
        if (not isinstance(primary, dict) or primary.get('verdict') != 'PASS'
                or primary.get('revision') != REVISION or not isinstance(primary.get('files'), dict)
                or not all(name in primary['files'] for name in PRIMARY_FILES)):
            raise ValueError('PASS preflight has invalid primary component')
        totals = [primary.get('total_bytes'), runtime.get('total_bytes'), fallback.get('total_bytes')]
        if any(type(value) is not int or value < 0 for value in totals):
            raise ValueError('PASS preflight has invalid component totals')
        if sum(totals) != total:
            raise ValueError('PASS preflight total inconsistent with components')
        if (fallback.get('repository') != FALLBACK_REPOSITORY
                or fallback.get('revision') != FALLBACK_REVISION
                or fallback.get('license') != FALLBACK_LICENSE):
            raise ValueError('PASS preflight has invalid fallback component')
    return preflight


def download_file(url, size, path):
    """Download exactly the HEAD-established byte count and return its SHA-256."""
    if type(size) is not int or size < 0:
        raise ValueError('invalid download size')
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    h = hashlib.sha256()
    try:
        with urlopen(Request(url, headers={'Accept-Encoding': 'identity'}), timeout=600) as response, path.open('wb') as out:
            remaining = size
            while remaining:
                block = response.read(min(1024 * 1024, remaining))
                if not block:
                    raise ValueError('short download: ' + url)
                out.write(block)
                h.update(block)
                remaining -= len(block)
            if response.read(1):
                raise ValueError('download exceeds HEAD size: ' + url)
        if path.stat().st_size != size:
            raise ValueError('downloaded size mismatch: ' + url)
        return h.hexdigest()
    except Exception:
        path.unlink(missing_ok=True)
        raise


def download_primary(preflight, model_dir):
    files = (preflight.get('components', {}).get('primary_repository', {}) or {}).get('files')
    if not isinstance(files, dict):
        raise ValueError('preflight primary files missing')
    model_dir = Path(model_dir)
    model_dir.mkdir(parents=True, exist_ok=True)
    downloads = []
    for name in PRIMARY_FILES:
        item = files.get(name)
        if not isinstance(item, dict) or not isinstance(item.get('url'), str) or type(item.get('bytes')) is not int:
            raise ValueError('preflight primary file missing: ' + name)
        path = model_dir / name
        sha = download_file(item['url'], item['bytes'], path)
        downloads.append({'role': 'primary', 'repository': REPOSITORY, 'revision': REVISION,
                          'path': name, 'url': item['url'], 'bytes': item['bytes'], 'sha256': sha})
    return downloads


def download_fallback(preflight, model_dir, fallback_budget_path=None):
    fallback = (preflight.get('components', {}) or {}).get('fallback')
    if not isinstance(fallback, dict):
        raise ValueError('preflight fallback component missing')
    expected = {item['path']: item for item in load_fallback_budget(fallback_budget_path or DEFAULT_FALLBACK_BUDGET)['files']}
    files = fallback.get('files')
    if not isinstance(files, list) or len(files) != len(expected):
        raise ValueError('preflight fallback files incomplete')
    model_dir = Path(model_dir)
    model_dir.mkdir(parents=True, exist_ok=True)
    downloads = []
    for item in files:
        if not isinstance(item, dict) or item.get('path') not in expected:
            raise ValueError('invalid fallback file entry')
        exp = expected[item['path']]
        if item.get('url') != exp['url'] or item.get('size_bytes') != exp['size_bytes'] or item.get('head_bytes') != exp['size_bytes']:
            raise ValueError('fallback preflight entry mismatch: ' + str(item.get('path')))
        path = model_dir / exp['path']
        sha = download_file(exp['url'], exp['size_bytes'], path)
        if sha != exp['sha256']:
            raise ValueError('fallback sha256 mismatch: ' + exp['path'])
        downloads.append({'role': 'fallback', 'repository': FALLBACK_REPOSITORY,
                          'revision': FALLBACK_REVISION, 'path': exp['path'],
                          'url': exp['url'], 'bytes': exp['size_bytes'], 'sha256': sha})
    return downloads


class CoquiVitsBackend:
    """VITS via coqui-tts load_fairseq_checkpoint (pinned JustinJoshi checkpoint)."""
    def __init__(self, model_dir, threads=1):
        import torch
        from TTS.tts.configs.vits_config import VitsConfig
        from TTS.tts.models.vits import Vits
        self.torch = torch
        torch.set_num_threads(int(threads))
        config = VitsConfig()
        config.model_args.inference_noise_scale = 0.667
        config.model_args.inference_noise_scale_dp = 0.8
        config.model_args.length_scale = 1.0
        self.model = Vits(config)
        self.model.load_fairseq_checkpoint(config, Path(model_dir) / 'model.pth', eval=True)
        self.config = config
        self.sample_rate = int(config.audio.sample_rate)

    def synthesize(self, text, seed):
        self.torch.manual_seed(int(seed))
        tokenizer = self.model.tokenizer
        tokenizer.not_found_characters = []
        ids = tokenizer.text_to_ids(text)
        if tokenizer.not_found_characters:
            raise ValueError('characters missing from MMS vocabulary: ' + repr(sorted(set(tokenizer.not_found_characters))))
        if not ids:
            raise ValueError('empty token sequence')
        x = self.torch.as_tensor(ids, dtype=self.torch.long).unsqueeze(0)
        with self.torch.inference_mode():
            outputs = self.model.inference(x, aux_input={
                'x_lengths': self.torch.tensor([len(ids)]), 'd_vectors': None,
                'speaker_ids': None, 'language_ids': None, 'durations': None})
        wav = outputs['model_outputs'][0].detach().cpu().numpy().squeeze()
        return wav, self.sample_rate


class TransformersVitsBackend:
    """Substitute official facebook/mms-tts-vie Transformers VITS checkpoint."""
    def __init__(self, model_dir, threads=1):
        import torch
        from transformers import AutoTokenizer, VitsModel
        self.torch = torch
        torch.set_num_threads(int(threads))
        self.model = VitsModel.from_pretrained(str(model_dir), local_files_only=True)
        self.model.eval()
        self.tokenizer = AutoTokenizer.from_pretrained(str(model_dir), local_files_only=True)
        self.sample_rate = int(self.model.config.sampling_rate)

    def synthesize(self, text, seed):
        self.torch.manual_seed(int(seed))
        inputs = self.tokenizer(text, return_tensors='pt')
        with self.torch.no_grad():
            output = self.model(**inputs).waveform
        wav = output[0].detach().cpu().numpy()
        return wav, self.sample_rate


def write_wav(path, audio, sample_rate):
    if type(sample_rate) is not int or sample_rate <= 0:
        raise ValueError('invalid sample rate')
    try:
        import numpy as np
    except ImportError:
        np = None
    if np is not None:
        data = np.asarray(audio)
        if data.ndim != 1 or data.size == 0 or not np.isfinite(data).all():
            raise ValueError('invalid mono waveform')
        samples = int(data.size)
        pcm = (np.clip(data, -1, 1) * 32767).astype('<i2').tobytes()
    else:
        seq = [float(x) for x in audio]
        if not seq or not all(math.isfinite(x) for x in seq):
            raise ValueError('invalid mono waveform')
        samples = len(seq)
        pcm = array('h', (int(round(max(-1.0, min(1.0, x)) * 32767)) for x in seq)).tobytes()
    with wave.open(str(path), 'wb') as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(sample_rate)
        wav.writeframes(pcm)
    return samples


def process_tree_rss(pid):
    """Approximate simultaneous resident bytes via Linux procfs."""
    pending, seen, total = [pid], set(), 0
    page_size = os.sysconf('SC_PAGE_SIZE')
    while pending:
        current = pending.pop()
        if current in seen:
            continue
        seen.add(current)
        try:
            proc = Path('/proc') / str(current)
            statm = (proc / 'statm').read_text().split()
            total += int(statm[1]) * page_size
            for task in (proc / 'task').iterdir():
                try:
                    pending.extend(int(x) for x in (task / 'children').read_text().split())
                except (FileNotFoundError, ProcessLookupError):
                    pass
        except (FileNotFoundError, ProcessLookupError, PermissionError):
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


def sample_record(index, item, seed, wav, sha256, size_bytes, elapsed, samples, sample_rate, rss):
    if samples <= 0 or sample_rate <= 0 or elapsed < 0 or rss <= 0:
        raise ValueError('invalid measurement')
    duration = samples / sample_rate
    return {'mode': 'text', 'arm': 'MMS-vie', 'stimulus_index': index,
            'stimulus': item['text'], 'text': item['text'],
            'normalized_text': item['normalized_text'], 'seed': seed,
            'wav': str(wav), 'sha256': sha256, 'bytes': size_bytes,
            'samples': samples, 'sample_rate': sample_rate,
            'synthesis_seconds': elapsed, 'audio_seconds': duration,
            'rtf': elapsed / duration, 'peak_rss_bytes': rss, 'status': 'ok',
            'seed_status': 'seeded via torch.manual_seed before synthesis'}


def synthesize_samples(backend, protocol, wavdir):
    wavdir = Path(wavdir)
    wavdir.mkdir(parents=True, exist_ok=True)
    results = []
    for task in sample_tasks(protocol):
        index, text, seed = task['stimulus_index'], task['normalized_text'], task['seed']
        path = wavdir / f'{index:02d}-{seed}.wav'
        row = {'mode': 'text', 'arm': 'MMS-vie', 'stimulus_index': index,
               'stimulus': task['text'], 'text': task['text'],
               'normalized_text': text, 'seed': seed, 'wav': str(path)}
        try:
            with PeakRSS() as memory:
                start = time.monotonic()
                audio, sample_rate = backend.synthesize(text, seed)
                elapsed = time.monotonic() - start
            samples = write_wav(path, audio, sample_rate)
            row = sample_record(index, task, seed, path, kanti_runner.digest(path),
                                path.stat().st_size, elapsed, samples, sample_rate, memory.peak)
        except Exception as exc:
            path.unlink(missing_ok=True)
            row.update(status='failed', reason=f'{type(exc).__name__}: {exc}')
        results.append(row)
    return results


def render_spectrogram_png(wav_path, png_path):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import numpy as np
    with wave.open(str(wav_path), 'rb') as wav:
        if wav.getnchannels() != 1 or wav.getsampwidth() != 2:
            raise ValueError('spectrogram requires 16-bit mono WAV')
        sample_rate = wav.getframerate()
        samples = np.frombuffer(wav.readframes(wav.getnframes()), dtype='<i2').astype(np.float32) / 32768.0
    fig, ax = plt.subplots(figsize=(8, 2))
    ax.specgram(samples, Fs=sample_rate, cmap='magma')
    ax.set_title(Path(wav_path).name)
    fig.tight_layout()
    png_path = Path(png_path)
    png_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(png_path, dpi=100)
    plt.close(fig)
    return png_path


def generate_spectrograms(rows, outdir, seed=None, renderer=None):
    renderer = renderer or render_spectrogram_png
    outdir = Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    records = []
    for row in rows:
        if row.get('status') != 'ok':
            continue
        if seed is not None and row.get('seed') != seed:
            continue
        png = outdir / (Path(row['wav']).stem + '.png')
        record = {'stimulus': row.get('stimulus', row.get('text')), 'seed': row.get('seed'),
                  'wav': row['wav'], 'png': str(png)}
        try:
            renderer(Path(row['wav']), png)
            record.update(status='ok', bytes=png.stat().st_size,
                          sha256=kanti_runner.digest(png))
        except Exception as exc:
            record.update(status='failed', reason=f'{type(exc).__name__}: {exc}')
        records.append(record)
    return records


def base_manifest(protocol):
    return {
        'arm': 'MMS-vie', 'protocol_arm': 'JustinJoshi/mms-tts-vie',
        'model_repository': REPOSITORY, 'revision': REVISION,
        'effective_repository': REPOSITORY, 'effective_revision': REVISION,
        'license': LICENSE, 'license_noncommercial': True,
        'license_notes': 'licence recorded, not a blocker; non-commercial use only',
        'device': 'CPU',
        'input_normalization': 'Unicode NFC; tone marks/diacritics preserved; coqui basic_cleaners also NFC-normalizes and lowercases without stripping diacritics',
        'inference_settings': {'inference_noise_scale': 0.667,
                               'inference_noise_scale_dp': 0.8, 'length_scale': 1.0,
                               'threads_requested_default': 1,
                               'seed_control': 'torch.manual_seed(seed) before each sample'},
        'seeds': protocol['seed'], 'prompt_hash': protocol['prompt_hash'],
        'rtf_method': 'monotonic wall time around backend.synthesize only, divided by output audio seconds; model loading/WAV writing excluded',
        'rss_method': 'per sample: summed Linux procfs resident bytes over process tree sampled every 10ms during synthesis; top-level peak_rss_bytes is RUSAGE_SELF lifetime high-water',
        'scoring': 'Not performed; scoring models excluded from this arm runner.',
        'ipa_probe': {'status': 'not_supported',
                      'note': 'character-input VITS model; no documented IPA/phoneme-ID API exposed by this arm'},
        'status': 'failed', 'results': [],
        'environment': {'platform': platform.platform(), 'python': sys.version,
                        'build_id': os.environ.get('BUILD_ID', ''),
                        'pipeline': os.environ.get('BUILD_PIPELINE_NAME', '')},
    }


def write_json(path, data):
    path = Path(path)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    return path


def _write_dropped(output, report, preflight):
    report.update(status='dropped', verdict='DROPPED',
                  reason=preflight.get('reason', 'preflight DROPPED'),
                  preflight=preflight, results=[])
    path = write_json(output / 'manifest.json', report)
    print(path)
    return path


def _failed_primary_summary(results):
    return [{'stimulus_index': row.get('stimulus_index'), 'stimulus': row.get('stimulus'),
             'seed': row.get('seed'), 'status': row.get('status'), 'reason': row.get('reason')}
            for row in results if row.get('status') != 'ok']


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--protocol', type=Path, default=HERE / 'protocol.yml')
    parser.add_argument('--threads', type=int, default=1)
    parser.add_argument('--spectrograms', action='store_true')
    parser.add_argument('--gate-only', action='store_true',
                        help='run the size preflight gate only; write preflight.json (and dropped manifest if DROPPED)')
    parser.add_argument('--preflight', type=Path,
                        help='reuse a PASS/DROPPED preflight JSON from the gate task')
    parser.add_argument('--runtime-budget', type=Path, default=DEFAULT_RUNTIME_BUDGET)
    parser.add_argument('--fallback-budget', type=Path, default=DEFAULT_FALLBACK_BUDGET)
    args = parser.parse_args(argv)
    try:
        kanti_runner.require_concourse()
        if platform.system() != 'Linux':
            raise ValueError('peak RSS measurement requires Linux')
        if args.threads < 1:
            raise ValueError('threads must be >= 1')
        root = Path(os.environ['TMPDIR']).resolve(strict=True)
        output = args.output.resolve()
        if output == root or not output.is_relative_to(root):
            raise ValueError('output must be a new directory inside TMPDIR')
        protocol = kanti_runner.read_protocol(args.protocol)
    except (ValueError, OSError, KeyError) as exc:
        print(str(exc), file=sys.stderr)
        return 2

    try:
        output.mkdir(parents=True, exist_ok=False)
    except OSError as exc:
        print(str(exc), file=sys.stderr)
        return 2

    report = base_manifest(protocol)
    for key, value in {'CUDA_VISIBLE_DEVICES': '', 'OMP_NUM_THREADS': str(args.threads),
                       'OPENBLAS_NUM_THREADS': str(args.threads), 'MKL_NUM_THREADS': str(args.threads),
                       'MPLBACKEND': 'Agg'}.items():
        os.environ[key] = value

    if args.gate_only:
        preflight = run_size_preflight(protocol, args.runtime_budget, args.fallback_budget)
        write_json(output / 'preflight.json', preflight)
        if preflight.get('verdict') != 'PASS':
            _write_dropped(output, report, preflight)
        else:
            print(output / 'preflight.json')
        return 0

    try:
        if args.preflight:
            preflight = validate_preflight(json.loads(args.preflight.read_text(encoding='utf-8')), protocol)
        else:
            preflight = run_size_preflight(protocol, args.runtime_budget, args.fallback_budget)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        report.update(status='failed', reason=f'preflight error: {type(exc).__name__}: {exc}')
        write_json(output / 'manifest.json', report)
        return 1

    report['preflight'] = preflight
    if preflight.get('verdict') != 'PASS':
        _write_dropped(output, report, preflight)
        return 0

    report['downloads'] = []
    report['peak_rss_bytes'] = None
    primary_error = None
    results = []
    wavdir = output / 'wav'
    try:
        report['downloads'].extend(download_primary(preflight, output / 'models' / 'primary'))
        wavdir.mkdir(parents=True, exist_ok=True)
        start = time.monotonic()
        backend = CoquiVitsBackend(output / 'models' / 'primary', threads=args.threads)
        report['load_seconds'] = time.monotonic() - start
        results = synthesize_samples(backend, protocol, wavdir)
        report['results'] = results
        if any(row['status'] != 'ok' for row in results):
            primary_error = 'one or more primary samples failed'
        else:
            report['status'] = 'complete'
            report['backend'] = 'coqui-tts Vits.load_fairseq_checkpoint (CPU)'
            report['backend_metadata'] = {
                'loader': 'TTS.tts.models.vits.Vits.load_fairseq_checkpoint',
                'vocab_source': 'pinned vocab.txt via FairseqVocab',
                'blank_symbol': 'first vocab entry (ụ, index 0)',
                'pad_symbol': 'space (index 84)',
                'inference_noise_scale': 0.667,
                'inference_noise_scale_dp': 0.8, 'length_scale': 1.0,
                'threads': args.threads}
    except Exception as exc:
        primary_error = f'{type(exc).__name__}: {exc}'

    if primary_error is not None:
        report['primary_attempt'] = {
            'status': 'failed', 'reason': primary_error,
            'sample_count': len(results), 'failed_samples': _failed_primary_summary(results)}
        report['results'] = []
        if wavdir.exists():
            shutil.rmtree(wavdir, ignore_errors=True)
        fallback_results = []
        try:
            report['downloads'].extend(download_fallback(preflight, output / 'models' / 'fallback', args.fallback_budget))
            wavdir.mkdir(parents=True, exist_ok=True)
            start = time.monotonic()
            fallback_backend = TransformersVitsBackend(output / 'models' / 'fallback', threads=args.threads)
            report['fallback_load_seconds'] = time.monotonic() - start
            fallback_results = synthesize_samples(fallback_backend, protocol, wavdir)
            report['results'] = fallback_results
            report['effective_repository'] = FALLBACK_REPOSITORY
            report['effective_revision'] = FALLBACK_REVISION
            report['backend'] = 'transformers VitsModel (CPU substitution)'
            report['backend_metadata'] = {
                'loader': 'transformers.VitsModel.from_pretrained(local_files_only=True)',
                'tokenizer': 'AutoTokenizer.from_pretrained(local_files_only=True)',
                'threads': args.threads}
            report['substitution'] = {
                'from_repository': REPOSITORY, 'from_revision': REVISION,
                'to_repository': FALLBACK_REPOSITORY, 'to_revision': FALLBACK_REVISION,
                'license': FALLBACK_LICENSE, 'primary_error': primary_error,
                'note': 'coqui-tts attempt failed after a real attempt; official Transformers MMS-vie checkpoint substituted'}
            if any(row['status'] != 'ok' for row in fallback_results):
                report.update(status='partial_failure',
                              reason='one or more fallback samples failed')
            else:
                report['status'] = 'complete'
        except Exception as exc:
            fallback_error = f'{type(exc).__name__}: {exc}'
            report['fallback_attempt'] = {'status': 'failed', 'reason': fallback_error}
            report['results'] = fallback_results
            report['status'] = 'partial_failure' if any(row.get('status') == 'ok' for row in fallback_results) else 'failed'
            report['reason'] = f'primary failed: {primary_error}; fallback failed: {fallback_error}'

    report['peak_rss_bytes'] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024
    if report['status'] == 'complete':
        chosen = [row for row in report['results']
                  if row.get('status') == 'ok' and row.get('seed') == protocol['seed'][0]]
        report['report_clip_selection'] = {
            'seed': protocol['seed'][0], 'candidate_count': len(chosen),
            'candidate_bytes': sum(row['bytes'] for row in chosen),
            'note': 'Cross-arm selection and the 25 MB total budget are enforced by select_clips/copy_report_clips at report assembly.'}
        if args.spectrograms:
            report['spectrograms'] = generate_spectrograms(
                report['results'], output / 'spectrograms', seed=protocol['seed'][0],
                renderer=render_spectrogram_png)
    path = write_json(output / 'manifest.json', report)
    print(path)
    return 0 if report['status'] == 'complete' else 1


if __name__ == '__main__':
    sys.exit(main())
