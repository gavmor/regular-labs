"""Deterministic addition splits, training reward, and independent evaluator."""
import hashlib
import json
import re

ASCII_SPACE = ' \t\n\r\v\f'
PATTERN = re.compile(r'(?:0|[1-9][0-9]{0,2})\Z', re.ASCII)


def prompt(a, b):
    return f'Compute {a} + {b}. Reply with only the integer.'


def make_splits():
    pairs = [(a, b) for a in range(10, 100) for b in range(a, 100)]
    pairs.sort(key=lambda p: (hashlib.sha256(f'rlvr-add-v1:{p[0]}:{p[1]}'.encode('ascii')).digest(), *p))
    records = [{'a': a, 'b': b, 'prompt': prompt(a, b)} for a, b in pairs[:320]]
    return records[:256], records[256:]


def validate_splits(train, heldout):
    seen_pairs, seen_prompts = set(), set()
    for row in [*train, *heldout]:
        a, b = row['a'], row['b']
        if type(a) is not int or type(b) is not int or not 10 <= a <= b <= 99:
            raise ValueError('invalid pair')
        if row['prompt'] != prompt(a, b):
            raise ValueError('invalid or answer-leaking prompt')
        key = (min(a, b), max(a, b))
        digest = hashlib.sha256(row['prompt'].encode('ascii')).digest()
        if key in seen_pairs or digest in seen_prompts:
            raise ValueError('duplicate or overlapping pair/prompt')
        seen_pairs.add(key)
        seen_prompts.add(digest)


def reward(a, b, completion, *, truncated=False):
    if truncated or not isinstance(completion, str):
        return 0.0
    s = completion.strip(ASCII_SPACE)
    return float(bool(PATTERN.fullmatch(s)) and int(s) == a + b)


class TrainingReward:
    """Fail closed on anything except a member of the validated training split."""
    def __init__(self, train, heldout):
        validate_splits(train, heldout)
        expected_train, expected_heldout = make_splits()
        if train != expected_train or heldout != expected_heldout:
            raise ValueError('noncanonical split')
        self.allowed = {(r['a'], r['b']) for r in train}

    def __call__(self, a, b, completion, *, truncated=False):
        if (a, b) not in self.allowed:
            raise ValueError('reward optimization attempted on non-training pair')
        return reward(a, b, completion, truncated=truncated)


def valid_format(completion):
    if not isinstance(completion, str):
        return False
    text = completion.strip(' \t\r\n\v\f')
    return (1 <= len(text) <= 3 and all('0' <= c <= '9' for c in text)
            and not (len(text) > 1 and text[0] == '0'))


def evaluate(a, b, completion, *, truncated=False):
    # Independent format and grade-school arithmetic, no reward/parser reuse.
    if truncated or not valid_format(completion):
        return False
    text = completion.strip(' \t\r\n\v\f')
    x, y = str(a), str(b)
    carry, digits = 0, []
    for i in range(1, max(len(x), len(y)) + 1):
        v = (ord(x[-i]) - 48 if i <= len(x) else 0) + (ord(y[-i]) - 48 if i <= len(y) else 0) + carry
        digits.append(chr(48 + v % 10))
        carry = v // 10
    if carry:
        digits.append(chr(48 + carry))
    return text == ''.join(reversed(digits))


def evaluate_outputs(heldout, outputs):
    """Evaluate exactly one output per canonical held-out example, preserving verdicts."""
    train, expected = make_splits()
    validate_splits(train, heldout)
    if heldout != expected or len(outputs) != len(heldout):
        raise ValueError('expected canonical held-out split and one output per example')
    results = []
    for row, output in zip(heldout, outputs):
        if set(output) != {'a', 'b', 'completion', 'truncated'} or type(output['a']) is not int or type(output['b']) is not int or (output['a'], output['b']) != (row['a'], row['b']) or type(output['truncated']) is not bool or not isinstance(output['completion'], str):
            raise ValueError('invalid or misaligned completion record')
        results.append({**row, **output, 'malformed': not valid_format(output['completion']), 'correct': evaluate(row['a'], row['b'], output['completion'], truncated=output['truncated'])})
    return {'correct': sum(r['correct'] for r in results), 'total': len(results), 'malformed': sum(r['malformed'] for r in results), 'truncated': sum(r['truncated'] for r in results), 'verifier_errors': 0, 'results': results}
