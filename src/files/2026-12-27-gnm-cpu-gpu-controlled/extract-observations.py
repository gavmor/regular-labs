"""Rebuild observations.json from the two neighboring raw Concourse logs."""
from pathlib import Path
import json
import re

base = Path(__file__).resolve().parent
rows = []
for build in (1, 2):
    campaign = 0
    for line in (base / f'controlled-build-{build}.log').read_text().splitlines():
        line = re.sub(r'\x1b\[[0-9;]*m', '', line).strip()
        if line.startswith('CAMPAIGN_START '):
            campaign += 1
        if not line.startswith('{') or not campaign:
            continue
        try:
            record = json.loads(line)
        except json.JSONDecodeError:
            continue
        if record.get('kind') == 'pair':
            for arm in ('cpu', 'gpu', 'null'):
                rows.append({'build': build, 'campaign': campaign, 'pair': record['pair'],
                             'arm': arm.upper(), 'latency_ms': record[arm + '_seconds'] * 1000})
assert len(rows) == 360
(base / 'observations.json').write_text(json.dumps(rows, indent=2) + '\n')
