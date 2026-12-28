import json, re, statistics, sys
from pathlib import Path

for filename in sys.argv[1:]:
    campaigns = []
    current = None
    for line in Path(filename).read_text().splitlines():
        line = re.sub(r'\x1b\[[0-9;]*m', '', line).strip()
        if line.startswith('CAMPAIGN_START '):
            current = {'records': []}
            campaigns.append(current)
        elif line.startswith('{') and current is not None:
            try:
                item = json.loads(line)
            except json.JSONDecodeError:
                continue
            current['records'].append(item)
    assert len(campaigns) == 2, (filename, len(campaigns))
    for i, campaign in enumerate(campaigns, 1):
        records = campaign['records']
        pairs = [r for r in records if r['kind'] == 'pair']
        summaries = [r for r in records if r['kind'] == 'summary']
        env = [r for r in records if r['kind'] == 'environment']
        loads = [r for r in records if r['kind'] == 'load']
        arms = [r for r in records if r['kind'] == 'arm_resource']
        assert len(pairs) == 30 and [r['pair'] for r in pairs] == list(range(30))
        assert len(summaries) == 1 and len(env) == 1 and len(loads) == 2
        assert any(r['arm'] == 'gpu' and r['fully_non_cpu'] and "'delegated_node_count': 577" in r['delegation'] for r in loads)
        def percentile(values, q):
            v = sorted(values); x = (len(v) - 1) * q; lo = int(x); hi = min(lo + 1, len(v) - 1)
            return v[lo] + (x - lo) * (v[hi] - v[lo])
        cpu = statistics.median(r['cpu_seconds'] for r in pairs)
        gpu = statistics.median(r['gpu_seconds'] for r in pairs)
        saving = statistics.median(r['cpu_seconds'] - r['gpu_seconds'] for r in pairs)
        null = [r['null_seconds'] for r in pairs]
        floor = percentile(null, .95) - percentile(null, .05)
        difference = max(r['max_abs_difference_pixels'] for r in pairs)
        summary = summaries[0]
        for key, val in [('cpu_median_seconds',cpu),('gpu_median_seconds',gpu),('paired_saving_median_seconds',saving),('null_floor_seconds',floor),('max_abs_difference_pixels',difference)]:
            assert abs(summary[key] - val) < 1e-12, (key, summary[key], val)
        assert summary['valid'] == (difference <= 2)
        assert summary['supports'] == (saving >= .2 * cpu and saving > floor and difference <= 2)
        assert summary['falsifies'] == (saving <= 0 and difference <= 2)
        if arms:
            assert len(arms) == 60
            assert all(len([r for r in arms if r['arm'] == arm]) == 30 for arm in ('cpu','gpu'))
        print(json.dumps({'file':filename, 'campaign':i, 'summary':summary, 'paired_saving_percent':100*saving/cpu, 'arm_process_cpu_seconds':{arm:sum(r['process_cpu_seconds'] for r in arms if r['arm']==arm) for arm in ('cpu','gpu')} if arms else None}, sort_keys=True))
    assert all(next(r for r in c['records'] if r['kind']=='environment')['image_sha256'] == next(r for r in campaigns[0]['records'] if r['kind']=='environment')['image_sha256'] for c in campaigns)
    print('decision:', 'support' if all(next(r for r in c['records'] if r['kind']=='summary')['supports'] for c in campaigns) else 'falsified' if all(next(r for r in c['records'] if r['kind']=='summary')['falsifies'] for c in campaigns) else 'indeterminate')
