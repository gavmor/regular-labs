"""Prompt builders for the chonk-95b matched benchmark.

Pure functions: token counting is injected (the benchmark passes the server's
/tokenize endpoint), so tests can run without a model.
"""

REPEATED_PARAGRAPH = (
    "The ledger service reconciles incoming settlement files against open "
    "invoices every night. Any record whose amount differs from the invoice by "
    "more than one cent is flagged for manual review, and the reviewer notes are "
    "attached to the original record so that auditors can trace every decision."
)

REPEATED_FUNCTION = '''def reconcile_record_{n}(invoice, settlement):
    """Return the review flag for record {n}."""
    delta = abs(invoice.amount - settlement.amount)
    if delta > 0.01:
        return {{"record": {n}, "flag": "review", "delta": round(delta, 4)}}
    return {{"record": {n}, "flag": "ok", "delta": 0.0}}
'''


def _trim_to_tokens(text, count_tokens, target):
    """Longest prefix of ``text`` whose token count does not exceed ``target``."""
    if count_tokens(text) <= target:
        return text
    lo, hi = 0, len(text)
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if count_tokens(text[:mid]) <= target:
            lo = mid
        else:
            hi = mid - 1
    return text[:lo]


def build_diverse(documents, count_tokens, target, instruction, closing):
    """Non-repeating prose: concatenate distinct documents up to ``target`` tokens.

    ``instruction`` and ``closing`` frame the prose; the total (frame + prose)
    never exceeds ``target``.
    """
    frame = count_tokens(instruction + "\n\n") + count_tokens("\n\n" + closing)
    budget = target - frame
    if budget <= 0:
        raise ValueError("target too small for the instruction frame")
    body = "\n\n".join(d.strip() for d in documents if d.strip())
    body = _trim_to_tokens(body, count_tokens, budget)
    return instruction + "\n\n" + body + "\n\n" + closing


def build_repeated(count_tokens, target, instruction, closing):
    """The claim's prompt shape: one paragraph and one function, record number changing."""
    frame = count_tokens(instruction + "\n\n") + count_tokens("\n\n" + closing)
    budget = target - frame
    if budget <= 0:
        raise ValueError("target too small for the instruction frame")
    parts = []
    n = 1
    while True:
        block = f"Record {n}.\n{REPEATED_PARAGRAPH}\n\n{REPEATED_FUNCTION.format(n=n)}"
        candidate = "\n".join(parts + [block])
        if count_tokens(candidate) > budget:
            break
        parts.append(block)
        n += 1
    body = "\n".join(parts)
    return instruction + "\n\n" + body + "\n\n" + closing
