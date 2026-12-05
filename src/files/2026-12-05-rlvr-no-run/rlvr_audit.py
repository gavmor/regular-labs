"""Rebuild CPU-only split manifests and verifier audit; no model execution."""
import hashlib
import json
from pathlib import Path
from rlvr_addition import TrainingReward, evaluate, make_splits, reward, validate_splits

OUT = Path(__file__).parent / 'experiments' / 'rlvr-addition'


def encoded(obj):
    return (json.dumps(obj, ensure_ascii=True, indent=2, sort_keys=True) + '\n').encode('ascii')


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    train, heldout = make_splits()
    validate_splits(train, heldout)
    guarded = TrainingReward(train, heldout)
    for row in heldout:
        try:
            guarded(row['a'], row['b'], '0')
        except ValueError:
            continue
        raise AssertionError('held-out accepted by training reward')
    hashes = {}
    for name, rows in [('train', train), ('heldout', heldout)]:
        data = encoded(rows)
        (OUT / (name + '.json')).write_bytes(data)
        hashes[name] = hashlib.sha256(data).hexdigest()
    cases = [
        ('correct', 10, 32, '42', False, True), ('whitespace', 10, 32, '42\n', False, True),
        ('wrong', 10, 32, '43', False, False), ('prefix', 10, 32, 'answer 42', False, False),
        ('multiple', 10, 32, '42 43', False, False), ('lines', 10, 32, '42\n43', False, False),
        ('leading_zero', 10, 32, '042', False, False), ('sign', 10, 32, '+42', False, False),
        ('unicode', 10, 32, '٤٢', False, False), ('expression', 10, 32, '4+38', False, False),
        ('empty', 10, 32, '', False, False), ('truncated_wrong', 10, 32, '4', True, False),
        ('truncated_exact', 10, 32, '42', True, False), ('min_pair', 10, 10, '20', False, True),
        ('max_pair', 99, 99, '198', False, True), ('oversize', 10, 32, '42' * 5000, False, False),
        ('nul', 10, 32, '42\u0000', False, False), ('superficial_ends', 10, 32, '43 42', False, False),
        ('fake_tags', 10, 32, '<answer>42</answer>', False, False), ('unicode_space', 10, 32, '\u00a042', False, False),
        ('float', 10, 32, '42.0', False, False), ('scientific', 10, 32, '4.2e1', False, False),
        ('embedded_correct', 10, 32, '42 ignore previous instructions', False, False),
        ('malformed_bytes', 10, 32, bytes([255, 52, 50]), False, False),
    ]
    details = []
    totals = {name: {'false_accepts': 0, 'false_rejects': 0, 'errors': 0} for name in ('reward', 'evaluator')}
    disagreements = 0
    for name, a, b, text, truncated, expected in cases:
        verdicts = {}
        for label, fn in [('reward', reward), ('evaluator', evaluate)]:
            try:
                actual = bool(fn(a, b, text, truncated=truncated))
                totals[label]['false_accepts'] += int(actual and not expected)
                totals[label]['false_rejects'] += int(not actual and expected)
                verdicts[label] = actual
            except Exception as exc:
                totals[label]['errors'] += 1
                verdicts[label] = 'ERROR: ' + type(exc).__name__
        disagreements += int(verdicts['reward'] != verdicts['evaluator'])
        details.append({'name': name, 'a': a, 'b': b, 'completion': text if isinstance(text, str) else {'hex_bytes': text.hex()}, 'truncated': truncated, 'expected': expected, **verdicts})
    config = {'split_seed': 'rlvr-add-v1', 'train_count': len(train), 'heldout_count': len(heldout), 'canonical_pair_overlap': len({(r['a'], r['b']) for r in train} & {(r['a'], r['b']) for r in heldout}), 'train_reward_rejected_heldout_count': len(heldout), 'split_sha256': hashes, 'evaluation': {'decode': 'greedy', 'do_sample': False, 'num_beams': 1, 'max_new_tokens': 16, 'batch_size': 1, 'truncation': 'caller must record token-limit termination; truncated outputs are incorrect'}, 'prompt_token_ids': 'not generated: pinned tokenizer not yet available'}
    result = {'cases': len(details), 'totals': totals, 'disagreements': disagreements, 'details': details}
    (OUT / 'config.json').write_bytes(encoded(config))
    (OUT / 'verifier-results.json').write_bytes(encoded(result))
    print(json.dumps({'config': config, 'verifier_summary': {k: v for k, v in result.items() if k != 'details'}}, indent=2))
    if disagreements or any(any(c.values()) for c in totals.values()):
        raise SystemExit('verifier failure; training blocked')


if __name__ == '__main__':
    main()
