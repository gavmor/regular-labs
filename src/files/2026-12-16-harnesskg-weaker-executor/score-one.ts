// Scores one reply with the package's own answer parser and exact-label scorer.
//   echo '{"raw": "...", "gold": "..."}' | bun score-one.ts   ->   {"predicted", "score", "parseOk"}
import { exactLabelScorer, parseExecutorOutput } from "/home/user/Desktop/gavmor/pi-hypergraph-memory/src/core/executor.ts";

const { raw, gold } = (await Bun.stdin.json()) as { raw: string; gold: string | string[] };
const p = parseExecutorOutput(raw);
console.log(JSON.stringify({ predicted: p.finalAnswer.slice(0, 120), score: exactLabelScorer(p.finalAnswer, gold), parseOk: p.parseOk }));
