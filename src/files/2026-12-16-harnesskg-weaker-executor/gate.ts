/**
 * Throwaway executor-selection gate (not part of the package). Calls candidate executors through the
 * package's own createExecutor + kernel prompt/parser, so parseOk here means what it means in /hkg-evolve.
 *   /hkg-gate <gate.json>   {models, valPath, labelsPath, graphPath?, modes, concurrency, out}
 * Modes: "zeroshot" (label list only), "frozen" (context rendered from an existing graph.json), and
 * "fewshot" / "knn" (training items with no graph; need trainPath, see baselines.ts).
 */
import { readFileSync, writeFileSync } from "node:fs";
import { resolve } from "node:path";
import type { ExtensionAPI } from "@earendil-works/pi-coding-agent";
import { createBaselines } from "./baselines.ts";
import { createExecutor } from "/home/user/Desktop/gavmor/pi-hypergraph-memory/extensions/pi-bridge.ts";
import {
  callExecutorWithRetry,
  exactLabelScorer,
  formatExecutorPrompt,
  parseExecutorOutput,
} from "/home/user/Desktop/gavmor/pi-hypergraph-memory/src/core/executor.ts";
import {
  readJsonl,
  readLabels,
  renderFrozen,
} from "/home/user/Desktop/gavmor/pi-hypergraph-memory/src/core/io.ts";

interface GateConfig {
  models: string[];
  valPath: string;
  labelsPath: string;
  trainPath?: string;
  graphPath?: string;
  /** Named graphs; a mode equal to a key here renders context from that graph. */
  graphs?: Record<string, string>;
  modes: string[];
  /** Score only the items with these indices; all items when omitted. */
  indices?: number[];
  concurrency: number;
  out: string;
}

async function pool<T, R>(items: readonly T[], n: number, f: (t: T) => Promise<R>): Promise<R[]> {
  const out: R[] = new Array(items.length);
  let next = 0;
  await Promise.all(
    Array.from({ length: n }, async () => {
      while (next < items.length) {
        const k = next++;
        out[k] = await f(items[k] as T);
      }
    }),
  );
  return out;
}

export default function gate(pi: ExtensionAPI) {
  pi.registerCommand("hkg-gate", {
    description: "Executor selection gate",
    handler: async (args, ctx) => {
      const cfgPath = resolve(ctx.cwd, args.trim());
      const cfg = JSON.parse(readFileSync(cfgPath, "utf8")) as GateConfig;
      const abs = (p: string) => resolve(cfgPath, "..", p);
      const keep = cfg.indices ? new Set(cfg.indices) : null;
      const val = (await readJsonl(abs(cfg.valPath))).filter((item) => !keep || keep.has(item.index));
      const labels = await readLabels(abs(cfg.labelsPath));
      const zsContext = `**Valid diagnoses** (answer with exactly one, copied verbatim):\n${labels.map((l) => `- ${l}`).join("\n")}`;
      const baselines = cfg.trainPath
        ? createBaselines(await readJsonl(abs(cfg.trainPath)), zsContext)
        : null;
      const results: unknown[] = [];

      await Promise.all(
        cfg.models.map(async (modelRef) => {
          let executor;
          try {
            executor = createExecutor(ctx, modelRef);
          } catch (e) {
            results.push({ model: modelRef, error: String(e) });
            return;
          }
          for (const mode of cfg.modes) {
            const t0 = Date.now();
            const rows = await pool(val, cfg.concurrency, async (item) => {
              const graphPath = cfg.graphs?.[mode] ?? (mode === "frozen" ? cfg.graphPath : undefined);
              const baseline =
                mode === "fewshot" ? baselines?.fewshot() : mode === "knn" ? baselines?.knn(item.text) : undefined;
              if (mode !== "zeroshot" && !graphPath && !baseline) throw new Error(`no context for mode "${mode}"`);
              const rendered = graphPath ? await renderFrozen(abs(graphPath), item.text) : null;
              const prompt = formatExecutorPrompt(baseline ?? rendered?.context ?? zsContext, item.text);
              const started = Date.now();
              try {
                // Same temperature/maxTokens defaults as the search; fewer retries so a broken model fails fast.
                const raw = await callExecutorWithRetry(executor, prompt, {
                  maxRetries: 2,
                  timeoutMs: 180_000,
                });
                const p = parseExecutorOutput(raw);
                return {
                  index: item.index,
                  gold: item.label,
                  predicted: p.finalAnswer.slice(0, 120),
                  score: exactLabelScorer(p.finalAnswer, item.label),
                  parseOk: p.parseOk,
                  repaired: p.repaired,
                  promptChars: prompt.length,
                  replyChars: raw.length,
                  ms: Date.now() - started,
                  rawSample: p.parseOk ? undefined : raw.slice(0, 300),
                };
              } catch (e) {
                return {
                  index: item.index,
                  gold: item.label,
                  predicted: "",
                  score: 0,
                  parseOk: false,
                  repaired: false,
                  promptChars: prompt.length,
                  replyChars: 0,
                  ms: Date.now() - started,
                  error: String(e instanceof Error ? e.message : e).slice(0, 300),
                };
              }
            });
            const n = rows.length;
            const errors = rows.filter((r) => "error" in r && r.error).length;
            const inLabelSet = rows.filter((r) =>
              labels.some((l) => l.toLowerCase() === r.predicted.toLowerCase()),
            ).length;
            const ms = rows.map((r) => r.ms).sort((a, b) => a - b);
            const summary = {
              model: modelRef,
              mode,
              n,
              accuracy: rows.reduce((s, r) => s + r.score, 0) / n,
              parseOk: rows.filter((r) => r.parseOk).length / n,
              repaired: rows.filter((r) => r.repaired).length / n,
              errors,
              answerInLabelSet: inLabelSet / n,
              meanPromptChars: Math.round(rows.reduce((s, r) => s + r.promptChars, 0) / n),
              p50ms: ms[Math.floor(n / 2)],
              p95ms: ms[Math.floor(n * 0.95)],
              wallS: Math.round((Date.now() - t0) / 1000),
            };
            process.stderr.write(`[gate] ${JSON.stringify(summary)}\n`);
            results.push({ ...summary, rows });
            writeFileSync(abs(cfg.out), JSON.stringify(results, null, 2));
          }
        }),
      );
      writeFileSync(abs(cfg.out), JSON.stringify(results, null, 2));
      process.stderr.write(`[gate] done -> ${abs(cfg.out)}\n`);
    },
  });
}
