#!/usr/bin/env python3
"""Pinned Kanti CPU experiment. Generation requires an approved Concourse task."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import time
import unicodedata
from urllib.request import Request, urlopen

HERE = Path(__file__).resolve().parent
REVISION = '755c14692c0626a7ea33e5f3aa7d002de5dc153e'
BASE = 'https://raw.githubusercontent.com/kantiai/kanti-tts/' + REVISION + '/'
FILES = ['Makefile', 'kanti.c', 'engine/kt.c', 'engine/g2p.c', 'engine/g2p.h', 'engine/g2p_ctx.h', 'engine/g2p_ctx_data.h', 'engine/g2p_norm.h', 'engine/g2p_words.h', 'engine/g2p_words_data.h', 'engine/kt.h', 'engine/kt_math.inc', 'engine/kt_p4.inc', 'engine/kt_weights.h', 'LICENSE', 'NOTICE', 'CMUDICT-LICENSE']
LIMIT = 3_000_000_000


def head_size(url):
    with urlopen(Request(url, method='HEAD', headers={'Accept-Encoding': 'identity'}), timeout=60) as response:
        values = response.headers.get_all('Content-Length')
        if not values or len(values) != 1 or not values[0].isascii() or not values[0].isdigit():
            return None
        return int(values[0])


def preflight(urls, limit):
    sizes = {}
    for url in urls:
        size = head_size(url)
        if not isinstance(size, int) or isinstance(size, bool) or size < 0:
            raise ValueError('missing or invalid Content-Length: ' + url)
        sizes[url] = size
    if sum(sizes.values()) >= limit:
        raise ValueError('HEAD Content-Length sum reaches exclusive limit')
    return sizes


def ipa_probe():
    return {'input': 'ŋɔːj˨˩', 'ids': [0, 31, 34, 50, 16, 0],
            'mapping': {'ŋ': 31, 'ɔ': 34, 'ː': 50, 'j': 16},
            'unsupported': ['˨', '˩'], 'note': 'Tone marks omitted; partial probe only, not faithful realization.'}


def require_concourse():
    if not os.environ.get('BUILD_ID') or not os.environ.get('BUILD_PIPELINE_NAME'):
        raise ValueError('generation requires the approved Concourse task (BUILD_ID and BUILD_PIPELINE_NAME)')


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def read_protocol(path):
    p = json.loads(path.read_text(encoding='utf-8'))
    lines = [a['name'] for a in p['arms']] + p['stimuli']
    if any(not isinstance(x, str) or not x or '\n' in x or '\r' in x for x in lines):
        raise ValueError('invalid protocol strings')
    actual = 'sha256:' + hashlib.sha256('\n'.join(unicodedata.normalize('NFC', x) for x in lines).encode()).hexdigest()
    if actual != p['prompt_hash'] or len(p['stimuli']) != 12 or p['seed'] != [11, 23, 47]:
        raise ValueError('protocol hash, stimuli count or seeds invalid')
    return p


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path, help='new output directory within $TMPDIR')
    parser.add_argument('--protocol', type=Path, default=HERE / 'protocol.yml')
    args = parser.parse_args()
    try:
        require_concourse()
        if platform.system() != 'Linux': raise ValueError('peak RSS units require Linux')
        root = Path(os.environ['TMPDIR']).resolve(strict=True)
        output = args.output.resolve()
        if output == root or not output.is_relative_to(root): raise ValueError('output must be a new directory inside TMPDIR')
        output.mkdir(parents=True, exist_ok=False)
    except (ValueError, OSError, KeyError) as e:
        print(str(e), file=sys.stderr); return 2
    report = {'arm': 'Kanti Tiny', 'revision': REVISION, 'status': 'dropped', 'results': [], 'probe': ipa_probe(), 'rss_method': 'Linux getrusage(RUSAGE_SELF).ru_maxrss * 1024; single-threaded harness process, includes loading', 'rtf_method': 'CLOCK_MONOTONIC around kt_say/kt_ids including sink writes, divided by PCM duration; kt_init excluded', 'seed_policy': 'kt_say supports seed; effect on audio not assumed', 'scoring': 'Not performed; scoring dependencies are not downloaded by this Kanti-only runner.', 'environment': {'platform': platform.platform(), 'python': sys.version, 'build_id': os.environ['BUILD_ID'], 'pipeline': os.environ['BUILD_PIPELINE_NAME']}}
    try:
        p = read_protocol(args.protocol)
        report['prompt_hash'] = p['prompt_hash']
        urls = [BASE + name for name in FILES]
        t = time.monotonic(); sizes = preflight(urls, min(LIMIT, p['execution']['download_limit_bytes_exclusive']))
        report['preflight'] = {'bytes': sum(sizes.values()), 'sizes': dict(zip(FILES, (sizes[u] for u in urls))), 'seconds': time.monotonic() - t}
        src = output / 'source'; src.mkdir()
        report['source_sha256'] = {}
        for name, url in zip(FILES, urls):
            path = src / name; path.parent.mkdir(parents=True, exist_ok=True)
            with urlopen(Request(url, headers={'Accept-Encoding': 'identity'}), timeout=120) as response, path.open('wb') as f:
                remaining = sizes[url]
                while remaining:
                    block = response.read(min(1024 * 1024, remaining))
                    if not block: raise ValueError('short download: ' + name)
                    f.write(block); remaining -= len(block)
                if response.read(1): raise ValueError('download exceeds HEAD size: ' + name)
            report['source_sha256'][name] = digest(path)
        exe = output / 'kanti-harness'
        cmd = ['cc', '-O3', '-std=c99', '-ffp-contract=off', '-I' + str(src / 'engine'), '-DKT_WEIGHTS="kt_weights.h"', str(HERE / 'kanti_harness.c'), str(src / 'engine/kt.c'), str(src / 'engine/g2p.c'), '-o', str(exe), '-lm']
        t = time.monotonic(); compilation = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        report['compile'] = {'command': cmd, 'returncode': compilation.returncode, 'stdout': compilation.stdout, 'stderr': compilation.stderr, 'seconds': time.monotonic()-t}
        if compilation.returncode: raise ValueError('compilation failed')
        report['harness_sha256'] = digest(HERE / 'kanti_harness.c')
        report['executable_sha256'] = digest(exe)
        wavdir = output / 'wav'; wavdir.mkdir()
        tasks = [('text', text, seed, f'{i:02d}-{seed}.wav') for i, text in enumerate(p['stimuli']) for seed in p['seed']]
        tasks.append(('ids', 'ŋɔːj˨˩', p['seed'][0], 'ipa-probe.wav'))
        for mode, text, seed, name in tasks:
            path = wavdir / name
            call = [str(exe), mode, str(seed), text, str(path)]
            item = {'mode': mode, 'text': text, 'seed': seed, 'call': call}
            try:
                r = subprocess.run(call, capture_output=True, text=True, timeout=300)
                item.update(returncode=r.returncode, stderr=r.stderr)
                if r.returncode: raise ValueError('harness failed')
                data = json.loads(r.stdout)
                if data['samples'] <= 0 or path.stat().st_size != 44 + 2 * data['samples']: raise ValueError('invalid output length')
                data['rtf'] = data['synthesis_seconds'] / (data['samples'] / data['sample_rate'])
                item.update(data, wav=str(path), sha256=digest(path), bytes=path.stat().st_size, status='ok')
            except (OSError, ValueError, KeyError, subprocess.TimeoutExpired) as e:
                path.unlink(missing_ok=True); item.update(status='failed', reason=str(e))
            report['results'].append(item)
        report['status'] = 'complete' if all(x['status'] == 'ok' for x in report['results']) else 'partial_failure'
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as e:
        report['reason'] = str(e)
    (output / 'manifest.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(output / 'manifest.json')
    return 0 if report['status'] == 'complete' else 1


if __name__ == '__main__':
    sys.exit(main())
