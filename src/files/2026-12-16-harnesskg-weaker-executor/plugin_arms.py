#!/usr/bin/env python3
"""Symptom2Disease through Pi's memory extensions, following the lab's LongMemEval pilot protocol.

A fixed writer model saves the 120 labelled training cases with each extension's native memory tools
(ingest); the snapshot is frozen; then the 9B executor answers each item in one Pi print-mode
conversation that has only that extension's memory tools (read). `pi-none` is the same conversation
with no tools: the null for this prompt frame.

    plugin_arms.py ingest [arm ...]
    plugin_arms.py read <items.jsonl> <out.json> [arm ...]     # resumes; arms default to all four
    plugin_arms.py stream <items.jsonl> <out.json> <arm>       # resumes; one arm per process

`stream` is the prequential variant. The memory starts empty and nothing but the stream is read. Each
item is answered by the 9B executor over a copy of the memory as it stands; then its label is revealed
and the fixed writer saves that one case, with the executor's answer, in a conversation of its own.
Whatever the reader itself wrote is discarded, so only the writer's saves carry forward.

Uses the Pi 1.6.0 runtime and the extensions installed in the pilot workspace, read-only.
"""
import asyncio
import json
import os
import shutil
import sqlite3
import subprocess
import sys
import time
from pathlib import Path

WS = Path(__file__).resolve().parent
DATA = WS.parent
PILOT = Path("/home/user/Desktop/inkling-test/variants/pi-memory-evals")
PI = PILOT / ".pi-runtime/node_modules/.bin/pi"
PLUGINS = PILOT / ".plugins/node_modules"
ARMS = {
    "pi-memory": PLUGINS / "pi-memory/index.ts",
    "pi-mem": PLUGINS / "pi-mem/index.ts",
    "pi-mem0": PLUGINS / "@lincolness/pi-mem0/src/index.ts",
}
MEMORY_TOOLS = {
    "pi-memory": {"memory_write", "memory_read", "memory_forget", "memory_restore", "memory_search", "memory_status", "scratchpad"},
    "pi-mem": {"search", "timeline", "get_observations", "save_memory"},
    "pi-mem0": {"mem0_memory"},
}
WRITER = "anthropic/claude-sonnet-4-6"  # the model that builds the HarnessKG graphs
READER = "hf.co/ornith-ai/Ornith-1.5-9B-GGUF:Q8_0"
EMBED_URL = "http://127.0.0.1:11435/v1"
EMBED_MODEL = "nomic-embed-text"
QMD_MODELS = Path.home() / ".cache/qmd/models"
BATCH = 10  # training cases per writer conversation
READ_CAP_S = 180

WRITER_PROMPT = (
    "You maintain the long-term memory of a classifier that assigns exactly one diagnosis to a patient description. "
    "Each message you receive is a batch of labelled training cases. Save everything from it that could help classify "
    "a new patient description in a future conversation, using your memory tools: every case with its diagnosis, and "
    "any pattern that tells one diagnosis from another. Do not reply to the cases themselves."
)
READER_HEAD = "You classify a patient description into exactly one diagnosis. "
READER_MEMORY = (
    "Your memory holds labelled training cases and notes about them. Use your memory tools to look up cases similar "
    "to the description before answering. "
)
READER_TAIL = "\n\nValid diagnoses (answer with exactly one, copied verbatim):\n{labels}"
STREAM_WRITER_PROMPT = (
    "You maintain the long-term memory of a classifier that assigns exactly one diagnosis to a patient description. "
    "Each message you receive is one case the classifier has just answered, with its correct diagnosis and the "
    "classifier's own answer. Save what could help classify a new patient description in a future conversation, using "
    "your memory tools: the case with its diagnosis, and any pattern that tells one diagnosis from another. Do not reply "
    "to the case itself."
)
STREAM_READER_MEMORY = (
    "Your memory holds the cases you have answered before, each with its correct diagnosis, and notes about them; it "
    "starts empty. Use your memory tools to look up cases similar to the description before answering. "
)
SCORE_ONE = WS / "score-one.ts"
# The package's executor prompt ends with the reply format after the problem; the user message does the same here.
ANSWER_FORMAT = '- Respond in JSON format.\n\n{"reasoning": "[your reasoning]", "final_answer": "[your answer]"}'


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def configure(home: Path, phase: str, reader_max_tokens: int = 16384) -> dict[str, str]:
    """Write the per-phase Pi config inside an isolated HOME and return its environment."""
    agent = home / ".pi/agent"
    agent.mkdir(parents=True, exist_ok=True)
    (home / "project").mkdir(exist_ok=True)
    models = home / ".cache/qmd/models"
    if not models.is_symlink():
        models.parent.mkdir(parents=True, exist_ok=True)
        models.symlink_to(QMD_MODELS, target_is_directory=True)
    providers = {
        "embed": {"baseUrl": EMBED_URL, "apiKey": "ollama", "api": "openai-completions", "models": [{"id": EMBED_MODEL}]},
        "ollama": {
            "baseUrl": "http://127.0.0.1:11434/v1", "apiKey": "ollama", "api": "openai-completions",
            "compat": {"maxTokensField": "max_tokens", "supportsDeveloperRole": False},
            # Thinking off and temperature 0, as in every other arm of the report.
            "models": [{"id": READER, "contextWindow": 65536, "maxTokens": reader_max_tokens, "reasoning": False,
                        "samplingParams": {"reasoning_effort": "none", "temperature": 0}}],
        },
    }
    (agent / "models.json").write_text(json.dumps({"providers": providers}, indent=1))
    (agent / "settings.json").write_text(json.dumps({"mem0": {
        "extractionModel": WRITER,
        "embedder": {"provider": "openai", "config": {"model": EMBED_MODEL, "baseURL": EMBED_URL, "apiKey": "ollama"}},
        "userId": "s2d-classifier",
        "telemetry": False,
        "capture": {"enabled": phase == "ingest"},
    }}, indent=1))
    # Prompt capture off, as in the pilot: with it on pi-mem stores each prompt (here, each raw batch) verbatim.
    (agent / "pi-mem.json").write_text(json.dumps({"summaryModel": WRITER, "observerModel": WRITER, "embeddingProvider": "embed",
                                                   "embeddingModel": EMBED_MODEL, "embeddingDims": 768, "capturePrompts": False}, indent=1))
    return {
        **os.environ,
        "PATH": f"{PI.parent}:{os.environ['PATH']}",  # pi-mem spawns `pi` sub-agents by name
        "HOME": str(home),
        "PI_CODING_AGENT_DIR": str(agent),
        "XDG_CACHE_HOME": str(home / ".cache"),
        "XDG_CONFIG_HOME": str(home / ".config"),
        "PI_MEMORY_QMD_UPDATE": "manual" if phase == "ingest" else "off",
        "PI_MEMORY_EXIT_SUMMARY": "off",
        "QMD_FORCE_CPU": "1",
        "PI_TELEMETRY": "0",
    }


def batches() -> list[str]:
    train = read_jsonl(DATA / "train.jsonl")
    prefix = os.path.commonprefix([r["text"] for r in train])
    cases = [f"Case {i + 1}: {r['text'][len(prefix):].strip()}\nDiagnosis: {r['label']}" for i, r in enumerate(train)]
    groups = [cases[i:i + BATCH] for i in range(0, len(cases), BATCH)]
    return [f'<training-cases batch="{k + 1} of {len(groups)}">\n' + "\n\n".join(g) + "\n</training-cases>" for k, g in enumerate(groups)]


class Rpc:
    def __init__(self, proc):
        self.proc, self.counter = proc, 0

    async def command(self, payload: dict, until: str | None = None) -> list[dict]:
        """Send one command and collect events until its response (or the named terminal event)."""
        self.counter += 1
        rid = f"c{self.counter}"
        self.proc.stdin.write((json.dumps({**payload, "id": rid}) + "\n").encode())
        await self.proc.stdin.drain()
        events, answered = [], False
        while True:
            line = await asyncio.wait_for(self.proc.stdout.readline(), timeout=900)
            if not line:
                raise RuntimeError(f"Pi exited during {payload['type']}")
            try:
                event = json.loads(line)
            except ValueError:
                continue
            events.append(event)
            if event.get("type") == "response" and event.get("id") == rid:
                if not event.get("success"):
                    raise RuntimeError(f"{payload['type']} failed: {event.get('error')}")
                if until is None or (event.get("data") or {}).get("disposition") == "handled":
                    return events
                answered = True
            elif answered and event.get("type") == until:
                return events


async def settle(arm: str, home: Path, quiet_s: int = 30) -> None:
    """Wait for each extension's background writes to finish before freezing.

    quiet_s is how long the pi-mem store must have gone unwritten; a one-case conversation triggers no
    background summary there, so the stream uses a short window.
    """
    deadline = time.monotonic() + 900
    if arm == "pi-mem0":
        data, quiet = home / ".pi/agent/mem0", 0
        while quiet < 5:
            pending = [p for p in (data / "outbox").glob("*") if not p.name.startswith(".")]
            quiet = 0 if pending else quiet + 1
            if time.monotonic() > deadline:
                raise RuntimeError(f"mem0 outbox still has {len(pending)} items")
            await asyncio.sleep(1)
        if failed := list((data / "outbox-failed").glob("*.json")):
            raise RuntimeError(f"mem0 gave up on {len(failed)} extraction items")
    elif arm == "pi-mem":
        lance = home / ".pi-mem/lancedb"
        while True:
            newest = max((p.stat().st_mtime for p in lance.rglob("*") if p.is_file()), default=0)
            if newest and time.time() - newest > quiet_s:
                return
            if time.monotonic() > deadline:
                raise RuntimeError("pi-mem store never went quiet")
            await asyncio.sleep(5)


async def ingest(arm: str) -> None:
    root = WS / "live" / arm
    shutil.rmtree(root, ignore_errors=True)
    home = root / "home"
    env = configure(home, "ingest")
    log = (root / "pi.stderr").open("wb")
    args = [str(PI), "--mode", "rpc", "--offline", "--no-extensions", "-e", str(ARMS[arm]), "--no-skills", "--no-context-files",
            "--no-prompt-templates", "--no-builtin-tools", "--model", WRITER, "--thinking", "low",
            "--session-dir", str(root / "sessions"), "--append-system-prompt", WRITER_PROMPT]
    proc = await asyncio.create_subprocess_exec(*args, cwd=home / "project", env=env, stdin=asyncio.subprocess.PIPE,
                                                stdout=asyncio.subprocess.PIPE, stderr=log, limit=64 * 1024 * 1024)
    rpc, start = Rpc(proc), time.monotonic()
    usage = {"input": 0, "output": 0, "cacheRead": 0, "turns": 0}
    sessions = []
    try:
        for index, message in enumerate(batches()):
            if index:
                await rpc.command({"type": "new_session"})
            events = await rpc.command({"type": "prompt", "message": message}, until="agent_settled")
            ended = [e["message"] for e in events if e.get("type") == "message_end" and (e.get("message") or {}).get("role") == "assistant"]
            for msg in ended:
                for key in ("input", "output", "cacheRead"):
                    usage[key] += msg.get("usage", {}).get(key, 0)
                usage["turns"] += 1
            if not ended or ended[-1].get("stopReason") in ("error", "aborted"):
                raise RuntimeError(f"{arm}: writer failed on batch {index}: {ended[-1].get('errorMessage') if ended else 'no reply'}")
            calls = [e["toolName"] for e in events if e.get("type") == "tool_execution_start"]
            sessions.append(sum(c in MEMORY_TOOLS[arm] for c in calls))
            print(f"[ingest] {arm} batch {index + 1}: {sessions[-1]} memory calls", flush=True)
        await rpc.command({"type": "new_session"})  # finalize the last session's capture and drain queues
        await settle(arm, home)
    finally:
        proc.stdin.close()
        try:
            await asyncio.wait_for(proc.wait(), timeout=120)
        except TimeoutError:
            proc.kill()
            await proc.wait()
        log.close()
    if arm == "pi-memory":
        for step in (["qmd", "update"], ["qmd", "embed"]):
            done = subprocess.run(step, cwd=home / "project", env=env, capture_output=True, text=True, timeout=1800)
            if done.returncode:
                raise RuntimeError(f"{' '.join(step)} failed: {done.stderr[-500:]}")
    if not sum(sessions):
        raise RuntimeError(f"{arm}: writer never called a memory tool")
    snap = WS / "snapshots" / arm
    shutil.rmtree(snap, ignore_errors=True)
    snap.mkdir(parents=True)
    subprocess.run(["rsync", "-a", f"{home}/", f"{snap / 'home'}/"], check=True)
    record = {"arm": arm, "writer": WRITER, "batches": len(sessions), "memory_calls": sum(sessions),
              "batches_without_writes": sum(not s for s in sessions), "writer_usage": usage, "seconds": round(time.monotonic() - start, 1)}
    (snap / "manifest.json").write_text(json.dumps(record, indent=1))
    print(f"[ingest] {arm} frozen: {json.dumps(record)}", flush=True)


def read_one(arm: str, item: dict, prompt: str, home: Path, source: Path, max_tokens: int = 16384) -> dict:
    """One Pi print-mode conversation over a fresh copy of the memory at `source`.

    The copy goes to `home`, the path the memory was written at: pi-mem0 and pi-mem key memories by
    the project they derive from the working directory.
    """
    home.mkdir(parents=True, exist_ok=True)
    if arm == "pi-none":
        plugin = ["--no-tools"]
    else:
        subprocess.run(["rsync", "-a", "--delete", f"{source}/", f"{home}/"], check=True)
        plugin = ["-e", str(ARMS[arm]), "--no-builtin-tools"]
    env = configure(home, "read", max_tokens)
    lookup = "" if arm == "pi-none" else "- Look up similar cases with your memory tools first.\n"
    message = f"{item['text']}\n\n**Instructions:**\n{lookup}{ANSWER_FORMAT}"
    args = [str(PI), "--mode", "json", "--print", "--offline", "--no-session", "--no-skills", "--no-context-files",
            "--no-prompt-templates", "--no-extensions", *plugin, "--model", f"ollama/{READER}", "--thinking", "off",
            "--append-system-prompt", prompt, message]
    row = {"index": item["index"], "gold": item["label"], "raw": "", "tools": [], "memory_calls": 0, "input_tokens": 0, "output_tokens": 0}
    start = time.monotonic()
    try:
        done = subprocess.run(args, cwd=home / "project", env=env, capture_output=True, text=True, timeout=READ_CAP_S)
    except subprocess.TimeoutExpired:
        return {**row, "ms": round(1000 * (time.monotonic() - start)), "error": f"Pi run exceeded {READ_CAP_S}s"}
    row["ms"] = round(1000 * (time.monotonic() - start))
    events = []
    for line in done.stdout.splitlines():
        if line.startswith("{"):
            try:
                events.append(json.loads(line))
            except ValueError:
                pass
    assistant = [e["message"] for e in events if e.get("type") == "message_end" and (e.get("message") or {}).get("role") == "assistant"]
    row["tools"] = [e["toolName"] for e in events if e.get("type") == "tool_execution_start"]
    row["memory_calls"] = sum(name in MEMORY_TOOLS.get(arm, ()) for name in row["tools"])
    row["input_tokens"] = sum(m.get("usage", {}).get("input", 0) for m in assistant)
    row["output_tokens"] = sum(m.get("usage", {}).get("output", 0) for m in assistant)
    if done.returncode or not assistant or assistant[-1].get("stopReason") in ("error", "aborted"):
        detail = (assistant[-1].get("errorMessage") if assistant else None) or done.stderr.strip()[-300:] or f"exit {done.returncode}"
        return {**row, "error": str(detail)[:300]}
    row["raw"] = "".join(block["text"] for block in assistant[-1]["content"] if block["type"] == "text").strip()
    return row


def read(items_path: Path, out: Path, arms: list[str]) -> None:
    items = read_jsonl(items_path)
    labels = [l for l in (DATA / "labels.txt").read_text().splitlines() if l.strip()]
    results = json.loads(out.read_text()) if out.exists() else {}
    for arm in arms:
        rows = {r["index"]: r for r in results.get(arm, [])}
        for n, item in enumerate(items):
            if item["index"] in rows:
                continue
            prompt = READER_HEAD + ("" if arm == "pi-none" else READER_MEMORY) + READER_TAIL.format(labels="\n".join(f"- {l}" for l in labels))
            rows[item["index"]] = read_one(arm, item, prompt, WS / "live" / arm / "home", WS / "snapshots" / arm / "home")
            results[arm] = list(rows.values())
            tmp = out.with_suffix(".tmp")
            tmp.write_text(json.dumps(results))
            tmp.rename(out)
            if (n + 1) % 20 == 0 or n + 1 == len(items):
                done = list(rows.values())
                print(f"[read] {arm} {len(done)}/{len(items)}  errors {sum('error' in r for r in done)}  "
                      f"with memory call {sum(r['memory_calls'] > 0 for r in done)}  median {sorted(r['ms'] for r in done)[len(done) // 2]} ms", flush=True)


class WriterUnavailable(BaseException):
    """The writer cannot authenticate or has no credit. Not an Exception: a stream must stop here, not score a case as lost."""


OMP_AUTH_DB = Path.home() / ".omp/agent/agent.db"


def writer_env(env: dict[str, str]) -> dict[str, str]:
    """Authenticate the writer with the Anthropic OAuth access token omp holds, in place of ANTHROPIC_API_KEY.

    Read fresh from omp's credential store on each call, read-only, so omp's own refresh is what keeps it valid. Only the
    access token is passed on: the refresh token stays with omp, since a second refresher would rotate it out from under omp.
    """
    with sqlite3.connect(f"file:{OMP_AUTH_DB}?mode=ro", uri=True) as db:
        row = db.execute("select data from auth_credentials where provider = 'anthropic' and credential_type = 'oauth' "
                         "and disabled_cause is null order by updated_at desc limit 1").fetchone()
    if row is None:
        raise WriterUnavailable("omp holds no enabled Anthropic OAuth credential")
    credential = json.loads(row[0])
    if credential["expires"] / 1000 < time.time() + 120:
        raise WriterUnavailable("omp's Anthropic OAuth access token has expired or is about to; use omp so that it refreshes")
    return {**{k: v for k, v in env.items() if k != "ANTHROPIC_API_KEY"}, "ANTHROPIC_OAUTH_TOKEN": credential["access"]}


async def write_case(arm: str, root: Path, home: Path, message: str) -> dict:
    """One writer conversation that saves a single revealed case, then waits for the store to settle."""
    env = writer_env(configure(home, "ingest"))
    log = (root / "writer.stderr").open("ab")
    args = [str(PI), "--mode", "rpc", "--offline", "--no-extensions", "-e", str(ARMS[arm]), "--no-skills", "--no-context-files",
            "--no-prompt-templates", "--no-builtin-tools", "--model", WRITER, "--thinking", "low",
            "--session-dir", str(root / "sessions"), "--append-system-prompt", STREAM_WRITER_PROMPT]
    proc = await asyncio.create_subprocess_exec(*args, cwd=home / "project", env=env, stdin=asyncio.subprocess.PIPE,
                                                stdout=asyncio.subprocess.PIPE, stderr=log, limit=64 * 1024 * 1024)
    rpc, start = Rpc(proc), time.monotonic()
    try:
        events = await rpc.command({"type": "prompt", "message": message}, until="agent_settled")
        ended = [e["message"] for e in events if e.get("type") == "message_end" and (e.get("message") or {}).get("role") == "assistant"]
        if not ended or ended[-1].get("stopReason") in ("error", "aborted"):
            reason = str(ended[-1].get("errorMessage") if ended else "no reply")
            if any(t in reason for t in ("credit balance", "authentication_error", "invalid x-api-key", "401", "403")):
                raise WriterUnavailable(f"writer cannot authenticate or has no credit: {reason[:300]}")
            raise RuntimeError(f"writer failed: {reason}")
        calls = [e["toolName"] for e in events if e.get("type") == "tool_execution_start"]
        await rpc.command({"type": "new_session"})  # finalize the session's capture and drain queues
        # pi-mem's store does not exist until something is saved, and settle would wait for it.
        if arm != "pi-mem" or any(c in MEMORY_TOOLS[arm] for c in calls):
            await settle(arm, home, quiet_s=5)
    finally:
        proc.stdin.close()
        try:
            await asyncio.wait_for(proc.wait(), timeout=120)
        except TimeoutError:
            proc.kill()
            await proc.wait()
        log.close()
    if arm == "pi-memory":
        for step in (["qmd", "update"], ["qmd", "embed"]):
            done = subprocess.run(step, cwd=home / "project", env=env, capture_output=True, text=True, timeout=1800)
            if done.returncode:
                raise RuntimeError(f"{' '.join(step)} failed: {done.stderr[-500:]}")
    return {"memory_calls": sum(c in MEMORY_TOOLS[arm] for c in calls), "seconds": round(time.monotonic() - start, 1),
            "output_tokens": sum(m.get("usage", {}).get("output", 0) for m in ended)}


def score_one(raw: str, gold) -> dict:
    """The package's own answer parser and exact-label scorer, so the writer is told what the report will score."""
    done = subprocess.run(["bun", str(SCORE_ONE)], input=json.dumps({"raw": raw, "gold": gold}), capture_output=True, text=True, timeout=60)
    if done.returncode:
        raise RuntimeError(f"score-one failed: {done.stderr[-300:]}")
    return json.loads(done.stdout)


def stream(items_path: Path, out: Path, arm: str) -> None:
    items = read_jsonl(items_path)
    root = WS / "stream" / arm
    state, home = root / "state", root / "home"
    rows = json.loads(out.read_text()) if out.exists() else []
    if not rows:
        shutil.rmtree(root, ignore_errors=True)
    state.mkdir(parents=True, exist_ok=True)
    done = {r["index"] for r in rows}
    prompt = READER_HEAD + ("" if arm == "pi-none" else STREAM_READER_MEMORY)
    for position, item in enumerate(items):
        if item["index"] in done:
            continue
        # 2,048 output tokens a turn, as in every stream arm: a runaway turn must not hold the server's one slot.
        row = {"position": position, **read_one(arm, item, prompt, home, state, max_tokens=2048)}
        scored = score_one(row["raw"], item["label"]) if row["raw"] else {"predicted": "", "score": 0, "parseOk": False}
        row.update(scored)
        if arm != "pi-none":
            description = item["text"].split("\n\n", 1)[1].strip()  # drop the task instruction every text carries
            message = (f'<case number="{position + 1}">\n{description}\nDiagnosis: {item["label"]}\n'
                       f'Classifier\'s answer: {scored["predicted"] or "(no answer)"} ({"correct" if scored["score"] else "wrong"})\n</case>')
            for attempt in (1, 2):
                # Start from the stored memory each time: this drops the reader's own writes and any half-finished attempt.
                subprocess.run(["rsync", "-a", "--delete", f"{state}/", f"{home}/"], check=True)
                try:
                    row["write"] = asyncio.run(write_case(arm, root, home, message))
                    subprocess.run(["rsync", "-a", "--delete", f"{home}/", f"{state}/"], check=True)
                    break
                except Exception as error:  # a case that cannot be written is lost, like a failed builder turn
                    row["write"] = {"memory_calls": 0, "error": str(error)[:300], "attempts": attempt}
        rows.append(row)
        tmp = out.with_suffix(".tmp")
        tmp.write_text(json.dumps(rows))
        tmp.rename(out)
        if len(rows) % 10 == 0 or len(rows) == len(items):
            writes = [r["write"] for r in rows if "write" in r]
            print(f"[stream] {arm} {len(rows)}/{len(items)}  correct {sum(r['score'] for r in rows)}  errors {sum('error' in r for r in rows)}  "
                  f"with memory call {sum(r['memory_calls'] > 0 for r in rows)}  writes stored {sum(w['memory_calls'] > 0 for w in writes)}  "
                  f"write failures {sum('error' in w for w in writes)}", flush=True)


async def ingest_all(arms: list[str]) -> None:
    results = await asyncio.gather(*(ingest(arm) for arm in arms), return_exceptions=True)
    for arm, result in zip(arms, results):
        if isinstance(result, Exception):
            print(f"[ingest] {arm} FAILED: {result}", flush=True)
    if any(isinstance(r, Exception) for r in results):
        raise SystemExit(1)


if __name__ == "__main__":
    if sys.argv[1] == "ingest":
        asyncio.run(ingest_all(sys.argv[2:] or list(ARMS)))
    elif sys.argv[1] == "read":
        read(Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4:] or ["pi-none", *ARMS])
    elif sys.argv[1] == "stream":
        stream(Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4])
    else:
        raise SystemExit(__doc__)
