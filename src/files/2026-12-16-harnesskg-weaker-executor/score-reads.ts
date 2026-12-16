// Scores plugin_arms.py read output with the package's own answer parser and exact-label scorer,
// and writes it in the gate's shape so test-stats.py and the figure script read it like any other arm.
//   bun score-reads.ts <reads.json> <out.json>
import { exactLabelScorer, parseExecutorOutput } from "/home/user/Desktop/gavmor/pi-hypergraph-memory/src/core/executor.ts";

const MODEL = "ollama/hf.co/ornith-ai/Ornith-1.5-9B-GGUF:Q8_0";
type Read = { index: number; gold: string; raw: string; ms: number; tools: string[]; memory_calls: number; input_tokens: number; output_tokens: number; error?: string };

const [inPath, outPath] = process.argv.slice(2) as [string, string];
const reads = (await Bun.file(inPath).json()) as Record<string, Read[]>;
const arms = Object.entries(reads).map(([mode, list]) => {
  const rows = list
    .toSorted((a, b) => a.index - b.index)
    .map((r) => {
      // A run that errors or is cut off has no answer and scores 0, as in every other arm.
      const p = r.error || !r.raw ? { finalAnswer: "", parseOk: false, repaired: false } : parseExecutorOutput(r.raw);
      return {
        index: r.index,
        gold: r.gold,
        predicted: p.finalAnswer.slice(0, 120),
        score: exactLabelScorer(p.finalAnswer, r.gold),
        parseOk: p.parseOk,
        repaired: p.repaired,
        ms: r.ms,
        memoryCalls: r.memory_calls,
        inputTokens: r.input_tokens,
        outputTokens: r.output_tokens,
        ...(r.error ? { error: r.error } : {}),
      };
    });
  const n = rows.length;
  const ms = rows.map((r) => r.ms).sort((a, b) => a - b);
  const summary = {
    model: MODEL,
    mode,
    n,
    accuracy: rows.reduce((s, r) => s + r.score, 0) / n,
    parseOk: rows.filter((r) => r.parseOk).length / n,
    errors: rows.filter((r) => "error" in r).length,
    withMemoryCall: rows.filter((r) => r.memoryCalls > 0).length,
    meanInputTokens: Math.round(rows.reduce((s, r) => s + r.inputTokens, 0) / n),
    p50ms: ms[Math.floor(n / 2)],
    wallS: Math.round(rows.reduce((s, r) => s + r.ms, 0) / 1000),
  };
  console.log(JSON.stringify(summary));
  return { ...summary, rows };
});
await Bun.write(outPath, JSON.stringify(arms, null, 2));
