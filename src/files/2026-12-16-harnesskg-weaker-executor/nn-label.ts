// Scores the nearest-neighbour's-label baseline (no executor) in the gate's output shape.
//   bun nn-label.ts <train.jsonl> <items.jsonl> <labels.txt> <out.json>
import { exactLabelScorer } from "/home/user/Desktop/gavmor/pi-hypergraph-memory/src/core/executor.ts";
import { readJsonl, readLabels } from "/home/user/Desktop/gavmor/pi-hypergraph-memory/src/core/io.ts";
import { createBaselines } from "./baselines.ts";

const [trainPath, itemsPath, labelsPath, out] = process.argv.slice(2) as [string, string, string, string];
const b = createBaselines(await readJsonl(trainPath), (await readLabels(labelsPath)).join("\n"));
const rows = (await readJsonl(itemsPath)).map((item) => {
  const predicted = b.nnLabel(item.text);
  return { index: item.index, gold: item.label, predicted, score: exactLabelScorer(predicted, item.label), parseOk: true, repaired: false, ms: 0 };
});
const accuracy = rows.reduce((s, r) => s + r.score, 0) / rows.length;
await Bun.write(out, JSON.stringify([{ model: "none", mode: "nn-label", n: rows.length, accuracy, parseOk: 1, errors: 0, wallS: 0, rows }], null, 2));
console.log(`nn-label ${rows.length} items -> ${out}`);
