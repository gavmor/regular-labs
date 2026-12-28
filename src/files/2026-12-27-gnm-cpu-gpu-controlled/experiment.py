"""Preregistered fixed-ROI GNM CPU versus RTX 3090 experiment.

Hypothesis: warmed GPU predict_from_image latency is at least 20% below CPU
on this image and fixed ROI. Independent variable: LiteRT CPU vs GPU WebGPU;
GNM v4 head EDGE_XXS, input pixels, detected ROI, runtime, worker and process
are matched. The null is library ROI extraction plus stacking (the common
pre-inference stage); its 95th minus 5th percentile latency is the instrument
repeatability floor, not an estimate of full-pipeline noise. Detection and
model loading are excluded from primary latency, but measured separately.

Each independent campaign loads both arms, discards three warmups per arm and
three null warmups, then collects 30 paired iterations, alternating CPU/GPU
order; a null measurement precedes each pair. Capture every value, model/input
hashes, delegation, finite outputs, CPU/GPU landmark differences, peak process
RSS and before/after total device VRAM. GPU delegation must be complete. The
comparison is invalid if either arm fails, inputs differ, outputs are nonfinite,
shape differs from 729x2, or maximum coordinate difference exceeds 2 pixels.
This numerical tolerance is a pragmatic equivalence gate, not ground truth.

Decision after two independent end-to-end campaigns: support only if both are
valid and each median paired saving is >=20% of its CPU median AND exceeds
its null repeatability floor; falsified if both are valid and each median
paired saving is <=0; otherwise indeterminate. Paired calls on one image and
one host are not independent images or hardware replicates. No accuracy,
full-video render or population-wide performance inference is implied.
Print JSON records as they are acquired so Concourse logs preserve partial runs.
Run only inside a Concourse task holding the shared gpu-lock.
"""
import hashlib
import json
import os
import platform
import resource
import statistics
import subprocess
import time
import traceback

import numpy as np
from gnm.prediction.fitter import sample_data_loader
from gnm.prediction.models import catalog
from gnm.prediction.predictors import landmarks
from gnm.prediction.predictors.detectors import iterative_detector
from gnm.shape import gnm_numpy

MODEL = '/models/gnm-smoke/v4_0/landmarks/head/edge_xxs/model.tflite'
N = 30


def emit(kind, **data):
    print(json.dumps({'kind': kind, **data}, sort_keys=True, allow_nan=False), flush=True)


def measured(fn):
    start = time.perf_counter_ns()
    result = fn()
    return (time.perf_counter_ns() - start) / 1e9, result


def gpu_memory():
    try:
        return subprocess.check_output(['nvidia-smi', '--query-gpu=memory.used,memory.total',
                                        '--format=csv,noheader,nounits'], text=True).strip()
    except (OSError, subprocess.CalledProcessError) as exc:
        return 'unavailable: ' + str(exc)


def percentile(values, q):
    return float(np.percentile(values, q))


def main():
    image = np.asarray(sample_data_loader.load_sample('single_image/image_01.jpg').images, dtype=np.uint8)
    with open(MODEL, 'rb') as f:
        model_sha = hashlib.file_digest(f, 'sha256').hexdigest()
    emit('environment', campaign=os.environ.get('CAMPAIGN', 'unspecified'),
         python=platform.python_version(), platform=platform.platform(),
         image_shape=list(image.shape), image_sha256=hashlib.sha256(image.tobytes()).hexdigest(),
         model_sha256=model_sha, gpu_memory_mib_before=gpu_memory())
    kw = dict(version=gnm_numpy.GNMMajorVersion.V4, variant=gnm_numpy.GNMVariant.HEAD,
              preset=catalog.LandmarkModelPreset.EDGE_XXS)
    models = {}
    for arm in ('cpu', 'gpu'):
        elapsed, model = measured(lambda: landmarks.LandmarkModel.from_remote(**kw, accelerator=arm))
        models[arm] = model
        cm = model.backend._compiled_model
        fully = bool(cm.is_non_cpu_fully_accelerated())
        emit('load', arm=arm, seconds=elapsed, fully_non_cpu=fully,
             delegation=str(cm.get_delegation_metrics()))
        if arm == 'gpu' and not fully:
            raise RuntimeError('GPU was not fully delegated')
    cpu = models['cpu']
    elapsed, boxes = measured(lambda: iterative_detector.IterativeDetector(model=cpu).predict_from_image(image))
    if not boxes:
        raise RuntimeError('no ROI detected')
    roi = cpu.roi_from_box(boxes[0])
    emit('detection', seconds=elapsed, box=str(boxes[0]), roi=str(roi))
    null = lambda: np.stack([roi.extract_image(image, border_mode=cpu.border_mode)], axis=0)
    for _ in range(3):
        null()
        for model in models.values():
            model.predict_from_image(image, roi=roi)
    records = []
    for i in range(N):
        null_s, _ = measured(null)
        results = {}
        for arm in (('cpu', 'gpu') if i % 2 == 0 else ('gpu', 'cpu')):
            cpu_start = time.process_time_ns()
            elapsed, pred = measured(lambda: models[arm].predict_from_image(image, roi=roi))
            process_cpu_seconds = (time.process_time_ns() - cpu_start) / 1e9
            emit('arm_resource', pair=i, arm=arm, process_cpu_seconds=process_cpu_seconds,
                 process_peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
            coords = np.asarray(pred.image_coordinates[0])
            if coords.shape != (729, 2) or not np.isfinite(coords).all():
                raise RuntimeError(f'{arm} returned nonfinite or wrong shape at pair {i}')
            results[arm] = (elapsed, coords)
        diff = float(np.max(np.abs(results['cpu'][1] - results['gpu'][1])))
        row = dict(pair=i, null_seconds=null_s, cpu_seconds=results['cpu'][0],
                   gpu_seconds=results['gpu'][0], max_abs_difference_pixels=diff)
        records.append(row)
        emit('pair', **row)
    floor = percentile([r['null_seconds'] for r in records], 95) - percentile([r['null_seconds'] for r in records], 5)
    cpu_median = statistics.median(r['cpu_seconds'] for r in records)
    saving = statistics.median(r['cpu_seconds'] - r['gpu_seconds'] for r in records)
    max_diff = max(r['max_abs_difference_pixels'] for r in records)
    emit('summary', n=N, cpu_median_seconds=cpu_median,
         gpu_median_seconds=statistics.median(r['gpu_seconds'] for r in records),
         paired_saving_median_seconds=saving, null_floor_seconds=floor,
         max_abs_difference_pixels=max_diff, valid=max_diff <= 2.0,
         supports=saving >= .2 * cpu_median and saving > floor and max_diff <= 2.0,
         falsifies=saving <= 0 and max_diff <= 2.0,
         peak_process_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
         gpu_memory_mib_after=gpu_memory())
    if max_diff > 2:
        raise RuntimeError('numerical equivalence gate failed')


if __name__ == '__main__':
    try:
        main()
    except BaseException as exc:
        emit('failure', error=repr(exc), traceback=traceback.format_exc())
        raise
