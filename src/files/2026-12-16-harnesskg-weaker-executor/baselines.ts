/**
 * Contexts that use the training items without a memory graph. Both reuse the package's own pieces
 * (shared-prefix stripping, the default idf-jaccard ranker, the exemplar block format and header,
 * the 9,000-char context budget), so they differ from a memory arm only in what fills the context.
 *
 *   fewshot   the label list, then all training items in file order (same context for every query)
 *   knn       the label list, then the nearest training items, closest first, for as long as the
 *             context stays inside the memory's budget; rendered farthest-first as the memory does
 *   nnLabel   the label of the single nearest training item; no executor call
 *
 * `labelBlock` may be empty, and `train` may be empty (a stream before its first reveal): the
 * context is then whatever is left, down to the empty string the memory itself renders when empty.
 */
import {
  computeSharedAffixes,
  createTextRanker,
  stripAffixes,
} from "/home/user/Desktop/gavmor/pi-hypergraph-memory/src/core/similarity.ts";
import { DEFAULTS, type LabeledRecord } from "/home/user/Desktop/gavmor/pi-hypergraph-memory/src/core/types.ts";

const HEADER = "Example cases from the training set:\n";

export function createBaselines(train: readonly LabeledRecord[], labelBlock: string) {
  const { prefix, suffix } = computeSharedAffixes(train.map((r) => r.text));
  const cases = train.map((r, i) => ({
    id: String(i),
    label: [r.label].flat().join(", "),
    block: `Case: ${stripAffixes(r.text, prefix, suffix)}\nDiagnosis: ${[r.label].flat().join(", ")}`,
    text: stripAffixes(r.text, prefix, suffix),
  }));
  const ranker = createTextRanker(cases.map(({ id, text }) => ({ id, text })));
  const rank = (query: string) =>
    ranker.rankAll(stripAffixes(query, prefix, suffix)).map((r) => cases[Number(r.id)]!);
  const head = labelBlock ? `${labelBlock}\n\n` : "";
  const withCases = (blocks: readonly string[]) =>
    blocks.length ? `${head}${HEADER}${blocks.join("\n\n")}` : labelBlock;
  const fewshot = withCases(cases.map((c) => c.block));

  return {
    fewshot: (): string => fewshot,
    knn(query: string): string {
      const admitted: string[] = [];
      let chars = head.length + HEADER.length;
      for (const c of rank(query)) {
        const add = c.block.length + (admitted.length ? 2 : 0);
        if (chars + add > DEFAULTS.contextBudgetChars) break;
        admitted.push(c.block);
        chars += add;
      }
      return withCases(admitted.reverse());
    },
    nnLabel: (query: string): string => rank(query)[0]?.label ?? "",
  };
}
