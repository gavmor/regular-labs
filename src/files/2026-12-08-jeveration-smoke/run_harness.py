#!/usr/bin/env python3
"""Jeveration smoke harness. Run generation only inside a locked Concourse task."""
import argparse
import hashlib
import json
import statistics
import subprocess
import sys
import time
import traceback
from pathlib import Path


def digest(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        for chunk in iter(lambda: f.read(8 * 1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def load_protocol(path):
    import yaml
    path = Path(path)
    protocol = yaml.safe_load(path.read_text())
    prompts_path = path.parent / 'prompts.json'
    actual = 'sha256:' + digest(prompts_path)
    if actual != protocol['prompt_hash']:
        raise ValueError(f'prompt hash mismatch: {actual}')
    prompts = json.loads(prompts_path.read_text())
    if not isinstance(prompts, list) or not all(isinstance(p, str) for p in prompts) or prompts != protocol['arms'][0]['prompts']:
        raise ValueError('prompts differ from registered protocol')
    return protocol, prompts


def image_stats(image):
    import numpy as np
    a = np.asarray(image)
    dimensions_ok = a.shape == (512, 512, 3) and a.dtype == np.uint8
    f = a.astype(np.float32)
    variance = float(f.var())
    # A signal, not a classifier: white noise tends to have neighboring pixels uncorrelated.
    x, y = f[:, :-1, :].ravel(), f[:, 1:, :].ravel()
    corr = float(np.corrcoef(x, y)[0, 1]) if x.std() and y.std() else None
    return {'dimensions_rgb_uint8_ok': dimensions_ok, 'pixel_variance': variance,
            'nonconstant': variance > 0, 'horizontal_neighbor_correlation': corr,
            'noise_assessment': 'visual review required', 'eyeball_grade': None,
            'eyeball_observation': None}


def write_results(path, result):
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(result, indent=2, allow_nan=False) + '\n')
    tmp.replace(path)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--repo', required=True)
    ap.add_argument('--weights', required=True)
    ap.add_argument('--decoder', required=True)
    ap.add_argument('--source-decoder')
    ap.add_argument('--protocol', default=str(Path(__file__).with_name('protocol.yml')))
    ap.add_argument('--output', required=True)
    ap.add_argument('--backbone'); ap.add_argument('--tatitok'); ap.add_argument('--clip')
    ap.add_argument('--checkpoint-revision', default=None)
    ap.add_argument('--image-to-image', action='store_true')
    args = ap.parse_args()
    out = Path(args.output); out.mkdir(parents=True, exist_ok=True)
    result_path = out / 'results.json'
    result = {'status': 'incomplete', 'overall': None, 'prompts': [], 'error': None,
              'optional_image_to_image': None, 'optional_janus_pro_7b': None,
              'unverified': ['All separately loaded backbone, tokenizer and CLIP file digests and runtime image digest require independent capture.', 'Visual review not performed.']}
    write_results(result_path, result)
    try:
        protocol, prompts = load_protocol(args.protocol)
        import torch
        from PIL import Image
        repo = Path(args.repo).resolve()
        commit = subprocess.check_output(['git', '-C', str(repo), 'rev-parse', 'HEAD'], text=True).strip()
        if commit != 'cf74be36efe522bdf49adc3326fe233190731812':
            raise ValueError(f'unexpected Jeveration repo commit: {commit}')
        if subprocess.check_output(['git', '-C', str(repo), 'status', '--porcelain', '--untracked-files=no'], text=True).strip():
            raise ValueError('Jeveration tracked source has uncommitted changes')
        result['provenance'] = {'repo_commit': commit, 'checkpoint_revision_claimed': args.checkpoint_revision,
            'checkpoint_revision_verified': None,
            'checkpoint_sha256': digest(args.weights), 'decoder_sha256': digest(args.decoder),
            'prompt_hash': protocol['prompt_hash'], 'torch_version': str(torch.__version__),
            'backbone': args.backbone, 'tatitok': args.tatitok, 'clip': args.clip,
            'additional_weight_digests': None, 'runtime_image_digest': None}
        write_results(result_path, result)
        if not torch.cuda.is_available():
            raise RuntimeError('CUDA unavailable; generation must run in Concourse with gpu-lock')
        device = torch.device('cuda:0')
        result['gpu'] = {'name': torch.cuda.get_device_name(device),
                         'capacity_bytes': torch.cuda.get_device_properties(device).total_memory}
        torch.cuda.reset_peak_memory_stats(device)
        sys.path.insert(0, str(repo))
        from jeveration import JeverationPipeline
        import jeveration.model as model_module
        pipe = JeverationPipeline(args.weights, decoder=args.decoder, source_decoder=args.source_decoder if args.image_to_image else None,
                                  backbone=args.backbone, tatitok=args.tatitok, clip=args.clip, device=str(device))
        original = model_module.backbone_forward
        counter = [0]
        def counted(*a, **kw):
            counter[0] += 1
            return original(*a, **kw)
        model_module.backbone_forward = counted
        result['forward_evidence'] = {'counter_target': 'jeveration.model.backbone_forward',
            'static': 'pipeline.py:text_to_image -> model.py:sample_codes -> code_logits -> decide -> backbone.py:backbone_forward; backbone_forward iterates each LM layer once without calling lm.forward.',
            'scope': 'backbone traversal only; excludes decoder and text tower'}
        warmups = protocol['metrics']['latency']['warmup_runs_per_prompt']
        repeats = protocol['metrics']['latency']['measured_runs_per_prompt']
        for index, prompt in enumerate(prompts):
            row = {'index': index, 'prompt': prompt, 'warmup_ms': [], 'measured_ms': [],
                   'warmup_backbone_calls': [], 'measured_backbone_calls': [], 'median_ms': None, 'image': None}
            result['prompts'].append(row)
            for i in range(warmups + repeats):
                generator = pipe.generator(protocol['seed'])
                counter[0] = 0
                torch.cuda.synchronize(device); start = time.perf_counter()
                images = pipe.text_to_image([prompt], generator)
                torch.cuda.synchronize(device); elapsed = (time.perf_counter() - start) * 1000
                stage = 'warmup' if i < warmups else 'measured'
                row[stage + '_ms'].append(elapsed)
                row[stage + '_backbone_calls'].append(counter[0])
                if i == warmups:
                    image = images[0]
                    row['validity'] = image_stats(image)
                    name = f'{index:02d}.png'
                    Image.fromarray(image).save(out / name)
                    row['image'] = name
                write_results(result_path, result)
            row['median_ms'] = statistics.median(row['measured_ms'])
            write_results(result_path, result)
        result['primary_latency_ms'] = max(row['median_ms'] for row in result['prompts'])
        result['peak_allocated_bytes'] = torch.cuda.max_memory_allocated(device)
        result['peak_reserved_bytes'] = torch.cuda.max_memory_reserved(device)
        result['status'] = 'completed_measurements'
        if args.image_to_image:
            if not args.source_decoder:
                result['optional_image_to_image'] = {'error': '--source-decoder required'}
            else:
                try:
                    from jeveration.images import load_square, to_gray
                    src = repo / 'examples/gray_pancakes.jpg'
                    img = pipe.image_to_image(to_gray(load_square(str(src)))[None], 'colorize', generator=pipe.generator(protocol['seed']))[0]
                    Image.fromarray(img).save(out / 'colorize.png')
                    result['optional_image_to_image'] = {'image': 'colorize.png', 'input_sha256': digest(src), 'source_decoder_sha256': digest(args.source_decoder), 'validity': image_stats(img)}
                except Exception as exc:
                    result['optional_image_to_image'] = {'error': f'{type(exc).__name__}: {exc}'}
        fail = result['primary_latency_ms'] > 780 or any(not r['validity']['dimensions_rgb_uint8_ok'] or not r['validity']['nonconstant'] or any(n != 1 for n in r['warmup_backbone_calls'] + r['measured_backbone_calls']) for r in result['prompts'])
        result['overall'] = 'fail' if fail else None
        result['overall_reason'] = 'Observed metric failure' if fail else 'Visual grading and required provenance not yet complete'
    except Exception as exc:
        result['status'] = 'failed'; result['overall'] = 'fail'
        result['error'] = {'type': type(exc).__name__, 'message': str(exc), 'traceback': traceback.format_exc()}
        print(traceback.format_exc(), file=sys.stderr)
    finally:
        if 'torch' in locals() and torch.cuda.is_available():
            result['peak_allocated_bytes'] = torch.cuda.max_memory_allocated()
            result['peak_reserved_bytes'] = torch.cuda.max_memory_reserved()
        write_results(result_path, result)
    return 1 if result['status'] == 'failed' else 0


if __name__ == '__main__':
    sys.exit(main())
