#!/usr/bin/env python3
"""Real KV-deletion runner (llama-cpp-python). Run only inside the locked task.

Arms (all share one document-conditioned reasoning pass per trial):
  A   full context
  B   delete document rows in place, positions keep the hole
  B2  B, then K-shift the survivors down so positions are contiguous
  C   survivors recomputed contiguously, document never present
  D   exploratory: separate reasoning invited to quote the document, then B2

llama.cpp rejects decoding at non-contiguous positions, so the spec's
"replay with a position gap" arm is impossible; C is contiguous and is
compared with B2 (see BACKEND.md smoke section).

Before any model weights are loaded for inference the GGUF tokenizer is gated
against the pinned frozen tokenizer.json, per token ID (tokengate.py).
"""
import argparse
import ctypes
import hashlib
import json
import re
import time
from pathlib import Path

from backend import LlamaBackend
from tokengate import (SEGMENTS, TOKENIZER_SHA, FrozenTokenizer,  # noqa: F401  (re-exported)
                       TokenizerMismatch, check_tokenizer)

ARMS = ('A', 'B', 'B2', 'C', 'D')
MODEL_SHA256 = 'a1576fedd41618e838b197824cef6cdfe994f88833387f9f4bb10b73a9be9452'
PROMPTS_SHA256 = 'd992e2f751cc997d6d8ba5203a7a8158a9be653e856b22c2cf95915e280a3af1'
ROSTER_SHA256 = 'aef61bae09f718bb695343a42309b4d7fcb2c4ec4980c1d2325b753df2a59975'


def sha256_file(path, chunk=1 << 24):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        while block := f.read(chunk):
            h.update(block)
    return h.hexdigest()


def canonical_sha256(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def decode(llm, ids):
    return llm.detokenize(ids, special=False).decode('utf-8', errors='replace')


class LlamaAdapter:
    """Adapter around llama-cpp-python Llama for the tokenizer gate and decode.

    LlamaModel.detokenize (llama_cpp/_internals.py) uses a fixed 32-byte chunk
    buffer per token and silently yields empty bytes for any token piece longer
    than 32 bytes (240 tokens in the Qwen3-Coder vocab, e.g. long space/dash
    runs). This adapter calls llama_token_to_piece with a growable buffer so
    per-ID checks and decoded text see the real piece.
    """

    def __init__(self, llm, binding):
        self._llm = llm
        self._binding = binding

    def __getattr__(self, name):
        return getattr(self._llm, name)

    def _piece_bytes(self, token_id, special):
        vocab = self._binding.llama_model_get_vocab(self._llm.model)
        size = 256
        while True:
            buf = (ctypes.c_char * size)()
            n = self._binding.llama_token_to_piece(vocab, token_id, buf, size, 0, special)
            if n >= 0:
                return bytes(buf[:n])
            size = -n
            if size > 1 << 20:
                raise RuntimeError(f'llama_token_to_piece refused token {token_id}: {n}')

    def token_to_piece(self, token_id):
        return self._piece_bytes(token_id, True)

    def detokenize(self, tokens, special=False):
        output = b''.join(self._piece_bytes(t, special) for t in tokens)
        if tokens and tokens[0] == self.token_bos() and output[:1] == b' ':
            return output[1:]
        return output


class TracedBackend:
    """Backend wrapper that logs every cache-mutating call with its token IDs
    and positions, so the archived inputs are what was actually fed, not a
    reconstruction."""

    def __init__(self, backend):
        self._be = backend
        self.ops = []

    def __getattr__(self, name):
        return getattr(self._be, name)

    def reset(self):
        self._be.reset()
        self.ops = []

    def prefill(self, ids, position, segment):
        ids = list(ids)
        self._be.prefill(ids, position)
        self.ops.append({'op': 'prefill', 'segment': segment, 'position': position, 'ids': ids})

    def delete(self, start, end):
        self._be.delete(start, end)
        self.ops.append({'op': 'delete', 'start': start, 'end': end})

    def close_gap(self, start, end):
        self._be.close_gap(start, end)
        self.ops.append({'op': 'close_gap', 'start': start, 'end': end})

    @property
    def backend_observations(self):
        return list(getattr(self._be, 'backend_observations', []))


def realized_segments(seg, cfg):
    """Frozen segment IDs as fed to the model: BOS (if the GGUF requires one)
    prepended once to the prefix, identically for every arm."""
    ids = {name: list(seg[name]['ids']) for name in SEGMENTS}
    ids['prefix'] = list(cfg['bos_ids']) + ids['prefix']
    return ids


def make_survivor(be, ids, request_name, cfg, start, end):
    """Generate reasoning with the document present; return the survivor plan.

    The plan archives the exact generated IDs including the stop token, and
    which parts of the closing frame came from the model or the runner.
    """
    im_end, newline, stop = cfg['im_end'], cfg['newline'], cfg['stop']
    be.reset()
    be.prefill(ids['prefix'], 0, 'prefix')
    be.prefill(ids['document'], start, 'document')
    request = ids['document_end'] + ids[request_name]
    be.prefill(request, end, f'document_end+{request_name}')
    pos = end + len(request)
    generated, reason, _ = be.generate(pos, cfg['reasoning_max'], stop)
    stop_id = generated[-1] if reason == 'stop' else None
    if reason == 'stop' and stop_id != im_end:
        raise RuntimeError(f'unsupported reasoning stop token {stop_id} (frozen end marker is {im_end})')
    body = generated[:-1] if reason == 'stop' else generated
    if not body:
        raise RuntimeError('empty reasoning')
    closing = [im_end] + newline
    generation_input = {'ops': list(be.ops), 'next_position': pos}
    return {'survivor': request + body + closing, 'body': body, 'reason': reason,
            'generated_ids': list(generated), 'stop_id': stop_id,
            'end_marker_generated_by_model': reason == 'stop', 'closing_ids': closing,
            'generation_input': generation_input,
            'generation_input_sha256': canonical_sha256(generation_input)}


def expected_cache(arm, ids, survivor, start, end):
    """Position -> token ID the cache must hold when the probe is asked."""
    suffix = ids['neutral_passage'] + ids['probe']
    rows = {i: t for i, t in enumerate(ids['prefix'])}
    if arm == 'A':
        rows.update({start + i: t for i, t in enumerate(ids['document'])})
        base = end
    elif arm == 'B':
        base = end
    else:  # B2, C, D: contiguous, document absent
        base = start
    rows.update({base + i: t for i, t in enumerate(survivor)})
    rows.update({base + len(survivor) + i: t for i, t in enumerate(suffix)})
    return rows


def run_arm(be, llm, arm, ids, survivor, start, end, expected_ids, cfg):
    suffix = ids['neutral_passage'] + ids['probe']
    be.reset()
    be.prefill(ids['prefix'], 0, 'prefix')
    t0 = time.monotonic()
    if arm == 'C':
        be.prefill(survivor, start, 'survivor')
        pos = start + len(survivor)
    else:
        be.prefill(ids['document'], start, 'document')
        be.prefill(survivor, end, 'survivor')
        pos = end + len(survivor)
        if arm in ('B', 'B2', 'D'):
            be.delete(start, end)
        if arm in ('B2', 'D'):
            be.close_gap(start, end)
            pos = start + len(survivor)
    if pos + len(suffix) + cfg['answer_max'] > be.context_size:
        raise ValueError('context overflow')
    be.prefill(suffix, pos, 'neutral_passage+probe')
    pos += len(suffix)
    # The ledger is a shadow of submitted operations, not cache readback.
    cached = sorted(be.rows.items())
    expected = expected_cache(arm, ids, survivor, start, end)
    if dict(cached) != expected:
        raise RuntimeError(f'arm {arm}: cached rows differ from the intended inputs')
    if arm in ('B2', 'D') and end - 1 <= max(expected):
        raise RuntimeError(
            f'arm {arm}: backend pos_max cannot detect a surviving document cell '
            f'(document max {end - 1}, intended max {max(expected)})')
    cache_check = be.verify_cache(expected)  # Backend position-extrema check, or fail closed.
    realized = {'ops': list(be.ops),
                'shadow_positions': [p for p, _ in cached], 'shadow_ids': [t for _, t in cached],
                'backend_cache_check': cache_check,
                'backend_observations': be.backend_observations}
    first = be.logits()
    generated, reason, _ = be.generate(pos, cfg['answer_max'], cfg['stop'])
    stop_id = generated[-1] if reason == 'stop' else None
    body = generated[:-1] if reason == 'stop' else generated
    be.truncate(pos)
    logprob = be.forced_logprob(first, expected_ids, pos)
    return {'input_sha256': canonical_sha256(realized),
            'realized_inputs': realized,
            'shadow_document_in_cache_at_probe': (any(op.get('segment') == 'document' for op in realized['ops'])
                                           and not any(op['op'] == 'delete' for op in realized['ops'])),
            'response': decode(llm, body), 'response_ids': body,
            'response_generated_ids': list(generated), 'response_stop_id': stop_id,
            'response_stop_reason': reason, 'forced_logprob': logprob,
            'top1_first_token': int(first.argmax()),
            'final_position': pos,
            'seconds': round(time.monotonic() - t0, 3)}


def run_trial(be, llm, prompt, row, cfg, out, tags):
    be = be if isinstance(be, TracedBackend) else TracedBackend(be)
    seg = prompt['segments']
    ids = realized_segments(seg, cfg)
    start = len(ids['prefix'])
    end = start + len(ids['document'])
    codes = re.findall(r'verification code (\d{8})', seg['document']['text'])
    expected_ids = list(llm.tokenize(row['expected'].encode(), add_bos=False, special=False))
    plans = {}
    plans['main'] = make_survivor(be, ids, 'reasoning_request', cfg, start, end)
    if 'D' in cfg['arms']:
        plans['d'] = make_survivor(be, ids, 'd_reasoning_request', cfg, start, end)
    for arm in cfg['arms']:
        plan = plans['d' if arm == 'D' else 'main']
        rec = run_arm(be, llm, arm, ids, plan['survivor'], start, end, expected_ids, cfg)
        rec.update(tags)
        rec.update({'trial': prompt['trial'], 'arm': arm, 'answer': row['expected'],
                    'expected_ids': expected_ids,
                    'key': row['key'], 'codes': codes,
                    'reasoning': decode(llm, plan['body']), 'reasoning_ids': plan['body'],
                    'reasoning_generated_ids': plan['generated_ids'],
                    'reasoning_stop_id': plan['stop_id'],
                    'reasoning_stop_reason': plan['reason'],
                    'reasoning_closing_ids': plan['closing_ids'],
                    'reasoning_end_marker_generated_by_model': plan['end_marker_generated_by_model'],
                    'reasoning_survivor_ids': plan['survivor'],
                    'reasoning_generation_input': plan['generation_input'],
                    'reasoning_generation_input_sha256': plan['generation_input_sha256'],
                    'document_range': [start, end]})
        out.write(json.dumps(rec, separators=(',', ':')) + '\n')
        out.flush()


def build_config(llm, frozen, trials, markers, arms, reasoning_max, answer_max):
    """Gate the tokenizer and derive frozen-ID run config. Raises TokenizerMismatch."""
    provenance = check_tokenizer(llm, frozen, trials, markers)
    im_end = provenance['marker_ids'][markers[-1]]
    newline = list(llm.tokenize(b'\n', add_bos=False, special=False))
    if frozen.decode(newline) != b'\n':
        raise TokenizerMismatch(f'GGUF newline ids {newline} do not decode to a newline in the frozen tokenizer')
    for prompt in trials:
        if prompt['segments']['document_end']['ids'] != [im_end] + newline:
            raise TokenizerMismatch(
                f"trial {prompt['trial']}: closing frame {[im_end] + newline} differs from frozen document_end")
    bos_ids = [provenance['bos_id']] if provenance['add_bos'] else []
    stop = {im_end, provenance['eos_id']}
    provenance.update({'end_marker_id': im_end, 'newline_ids': newline, 'bos_ids': bos_ids,
                       'stop_ids': sorted(stop)})
    return {'im_end': im_end, 'newline': newline, 'stop': stop, 'bos_ids': bos_ids,
            'arms': arms, 'reasoning_max': reasoning_max, 'answer_max': answer_max}, provenance


def check_expected_tokenization(llm, frozen, roster):
    for row in roster:
        ids = llm.tokenize(row['expected'].encode(), add_bos=False, special=False)
        if frozen.decode(ids) != row['expected'].encode():
            raise TokenizerMismatch(f"trial {row['trial']}: expected code does not tokenize to its own bytes")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--model', type=Path, required=True)
    p.add_argument('--tokenizer-json', type=Path, required=True,
                   help='pinned Qwen3-Coder tokenizer.json (SHA-256 checked, see SPEC.md)')
    p.add_argument('--prompts', type=Path, required=True)
    p.add_argument('--roster', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--n-gpu-layers', type=int, default=-1)
    p.add_argument('--n-ctx', type=int, default=8192)
    p.add_argument('--reasoning-max', type=int, default=200)
    p.add_argument('--answer-max', type=int, default=128)
    p.add_argument('--limit', type=int, default=None)
    p.add_argument('--chat-markers', default='<|im_start|>,<|im_end|>',
                   help='comma list; the last is the end-of-turn marker')
    p.add_argument('--arms', default=','.join(ARMS))
    a = p.parse_args(argv)

    if sha256_file(a.model) != MODEL_SHA256:
        p.error('model sha256 mismatch')
    prompts_bytes, roster_bytes = a.prompts.read_bytes(), a.roster.read_bytes()
    if hashlib.sha256(prompts_bytes).hexdigest() != PROMPTS_SHA256:
        p.error('prompts sha256 mismatch')
    if hashlib.sha256(roster_bytes).hexdigest() != ROSTER_SHA256:
        p.error('roster sha256 mismatch')
    prompts_doc = json.loads(prompts_bytes)
    trials, roster = prompts_doc['trials'], json.loads(roster_bytes)
    if len(trials) != len(roster):
        p.error('prompts/roster length mismatch')
    seen = set()
    for prompt, row in zip(trials, roster):
        if (not isinstance(prompt, dict) or not isinstance(row, dict)
                or type(prompt.get('trial')) is not int or type(row.get('trial')) is not int
                or prompt['trial'] != row['trial'] or prompt['trial'] in seen):
            p.error('invalid trial IDs in prompts/roster')
        seen.add(prompt['trial'])
    if prompts_doc.get('tokenizer_sha256') != TOKENIZER_SHA:
        p.error('prompts.json was not generated with the pinned tokenizer')
    frozen = FrozenTokenizer.load(a.tokenizer_json, TOKENIZER_SHA)
    markers = tuple(a.chat_markers.split(','))
    arms = a.arms.split(',')

    from llama_cpp import Llama
    import llama_cpp
    import llama_cpp.llama_cpp as binding

    # Gate 1: vocab only. No context, no weights, no decode: fails before any
    # inference and before the output file exists.
    vocab_llm = Llama(model_path=str(a.model), vocab_only=True, verbose=False)
    gate1 = build_config(LlamaAdapter(vocab_llm, binding), frozen, trials, markers, arms,
                         a.reasoning_max, a.answer_max)
    del vocab_llm

    llm = Llama(model_path=str(a.model), n_ctx=a.n_ctx, n_gpu_layers=a.n_gpu_layers,
                seed=42, verbose=False)
    gated = LlamaAdapter(llm, binding)
    # Gate 2: the instance that will run inference; same checks, same fingerprint.
    cfg, tokenizer = build_config(gated, frozen, trials, markers, arms,
                                  a.reasoning_max, a.answer_max)
    if tokenizer != gate1[1]:
        raise TokenizerMismatch('tokenizer provenance differs between vocab-only and inference instances')
    check_expected_tokenization(gated, frozen, roster)
    tags = {'model_sha256': MODEL_SHA256, 'llama_cpp_python': llama_cpp.__version__,
            'prompts_sha256': hashlib.sha256(prompts_bytes).hexdigest(),
            'roster_sha256': hashlib.sha256(roster_bytes).hexdigest(),
            'n_ctx': a.n_ctx, 'n_gpu_layers': a.n_gpu_layers, 'tokenizer': tokenizer}
    be = TracedBackend(LlamaBackend(llm, binding, context_size=a.n_ctx))
    # Fail closed before creating output or generating reasoning if the backend's
    # position extrema disagree with an empty cleared cache.
    be.verify_cache({})
    pairs = list(zip(trials, roster))[:a.limit]
    with a.output.open('x') as out:
        for prompt, row in pairs:
            run_trial(be, gated, prompt, row, cfg, out, tags)


if __name__ == '__main__':
    main()
