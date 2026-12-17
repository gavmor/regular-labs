/**
 * Prequential stream arms that use the revealed items without a memory graph:
 *   /hkg-stream <config.json>   {model, streamPath, modes, out}
 *
 * Items are answered in file order. Each is scored before its label is revealed, and the revealed
 * item is available to the next one. Nothing but the stream is read: no train split, no label list.
 *
 *   none      empty context, as the memory renders before anything is revealed
 *   fewshot   every revealed item, in arrival order
 *   knn       the nearest revealed items inside the memory's 9,000-character budget
 *   nn-label  the label of the nearest revealed item; no executor call
 *
 * Contexts come from baselines.ts, so they use the memory's own example format, header, ranker and
 * prefix stripping. Modes run one after another, each over the whole stream.
 */
import { readFileSync, writeFileSync } from "node:fs";
import { resolve } from "node:path";
import type { ExtensionAPI, ExtensionCommandContext } from "@earendil-works/pi-coding-agent";
import { createExecutor } from "/home/user/Desktop/gavmor/pi-hypergraph-memory/extensions/pi-bridge.ts";
import {
  callExecutorWithRetry,
  exactLabelScorer,
  formatExecutorPrompt,
  parseExecutorOutput,
} from "/home/user/Desktop/gavmor/pi-hypergraph-memory/src/core/executor.ts";
import { readJsonl } from "/home/user/Desktop/gavmor/pi-hypergraph-memory/src/core/io.ts";
import { createBaselines } from "./baselines.ts";

interface StreamConfig {
  model: string;
  streamPath: string;
  modes: Array<"none" | "fewshot" | "knn" | "nn-label">;
  out: string;
}

export default function streamBaselines(pi: ExtensionAPI) {
  pi.registerCommand("hkg-stream", {
    description: "Prequential stream baselines: /hkg-stream <config.json>",
    handler: async (args: string, ctx: ExtensionCommandContext) => {
      const cfgPath = resolve(ctx.cwd, args.trim());
      const cfg = JSON.parse(readFileSync(cfgPath, "utf8")) as StreamConfig;
      const abs = (p: string) => resolve(cfgPath, "..", p);
      const stream = await readJsonl(abs(cfg.streamPath));
      const executor = createExecutor(ctx, cfg.model);
      const results: unknown[] = [];

      for (const mode of cfg.modes) {
        const t0 = Date.now();
        const rows = [];
        for (const [position, item] of stream.entries()) {
          const memory = createBaselines(stream.slice(0, position), "");
          const base = { position, index: item.index, gold: item.label };
          if (mode === "nn-label") {
            const predicted = memory.nnLabel(item.text);
            rows.push({
              ...base,
              predicted,
              score: exactLabelScorer(predicted, item.label),
              parseOk: true,
              repaired: false,
              promptChars: 0,
              ms: 0,
            });
            continue;
          }
          const context =
            mode === "fewshot" ? memory.fewshot() : mode === "knn" ? memory.knn(item.text) : "";
          const prompt = formatExecutorPrompt(context, item.text);
          const started = Date.now();
          try {
            // Same limits as the other stream arms: three attempts, 180 s each, 2,048 output tokens.
            // The cap is four times the longest reply any arm has given; without it a runaway
            // generation holds the server's one slot for the full 180 s, three times over.
            const raw = await callExecutorWithRetry(executor, prompt, {
              maxRetries: 2,
              timeoutMs: 180_000,
              maxTokens: 2048,
            });
            const p = parseExecutorOutput(raw);
            rows.push({
              ...base,
              predicted: p.finalAnswer.slice(0, 120),
              score: exactLabelScorer(p.finalAnswer, item.label),
              parseOk: p.parseOk,
              repaired: p.repaired,
              promptChars: prompt.length,
              ms: Date.now() - started,
            });
          } catch (e) {
            rows.push({
              ...base,
              predicted: "",
              score: 0,
              parseOk: false,
              repaired: false,
              promptChars: prompt.length,
              ms: Date.now() - started,
              error: String(e instanceof Error ? e.message : e).slice(0, 300),
            });
          }
        }
        const n = rows.length;
        const summary = {
          model: mode === "nn-label" ? "none" : cfg.model,
          mode: `stream-${mode}`,
          n,
          accuracy: rows.reduce((a, r) => a + r.score, 0) / n,
          parseOk: rows.filter((r) => r.parseOk).length / n,
          errors: rows.filter((r) => "error" in r).length,
          wallS: Math.round((Date.now() - t0) / 1000),
        };
        process.stderr.write(`[stream] ${JSON.stringify(summary)}\n`);
        results.push({ ...summary, rows });
        // Written after every mode, so a later failure keeps the finished ones.
        writeFileSync(abs(cfg.out), JSON.stringify(results, null, 1));
      }
      ctx.ui.notify(`stream baselines written to ${abs(cfg.out)}`, "info");
    },
  });
}
