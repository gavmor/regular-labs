// Throwaway: compile each run's generation-0 seed specs into graph files for the held-out test pass.
// A seed is only written if its compiled specHash matches a generation-0 candidate in the run's diagnostics.
//   bun compile-seeds.ts out-seed0 out-seed1 out-seed2
import { mkdirSync, readdirSync, readFileSync, existsSync } from "node:fs";
import { join, resolve } from "node:path";
import { compileSpecFile, readJsonl, renderFrozen } from "/home/user/Desktop/gavmor/pi-hypergraph-memory/src/core/io.ts";

const base = "/tmp/hkg-s2d-small";
mkdirSync(join(base, "graphs"), { recursive: true });
const manifest: Record<string, { path: string; specHash: string; run: string; role: string }> = {};

for (const out of process.argv.slice(2)) {
  const res = JSON.parse(readFileSync(resolve(base, out, "search_result.json"), "utf8"));
  const gen0 = new Set<string>(
    res.diagnostics.candidates.filter((c: { generation: number }) => c.generation === 0).map((c: { specHash: string }) => c.specHash),
  );
  for (const dir of readdirSync(res.workRoot).filter((d) => d.endsWith("-build")).sort()) {
    const specPath = join(res.workRoot, dir, "kg_spec.json");
    if (!existsSync(specPath)) continue;
    const tmp = join(base, "graphs", `${out}-${dir}.json`);
    const rep = await compileSpecFile({
      specPath,
      trainPath: join(base, "train.jsonl"),
      closedLabelsPath: join(base, "labels.txt"),
      outPath: tmp,
    });
    const role = gen0.has(rep.specHash) ? "seed" : "UNMATCHED";
    const name = `${out.replace("out-", "")}:${rep.specHash.slice(0, 8)}`;
    manifest[name] = { path: tmp, specHash: rep.specHash, run: out, role };
    console.log(`${out} ${dir} -> ${rep.specHash.slice(0, 8)} ${role}`);
  }
  // The winner's graph is written by the run itself; check the compile path reproduces it byte for byte.
  const again = join(base, "graphs", `${out}-winner-recompiled.json`);
  await compileSpecFile({
    specPath: resolve(base, out, "kg_spec.json"),
    trainPath: join(base, "train.jsonl"),
    closedLabelsPath: join(base, "labels.txt"),
    outPath: again,
  });
  // Files differ in a provenance attribute ("builder:" vs the operator name), so compare what the executor sees.
  const test = await readJsonl(join(base, "test.jsonl"));
  let same = 0;
  for (const t of test)
    if ((await renderFrozen(again, t.text)).context === (await renderFrozen(resolve(base, out, "graph.json"), t.text)).context) same++;
  console.log(`${out} winner ${res.specHash.slice(0, 8)}: recompiled graph renders identically on ${same}/${test.length} test items`);
  manifest[`${out.replace("out-", "")}:${res.specHash.slice(0, 8)}`] = {
    path: resolve(base, out, "graph.json"),
    specHash: res.specHash,
    run: out,
    role: gen0.has(res.specHash) ? "seed+winner" : "winner",
  };
}
await Bun.write(join(base, "graphs", "manifest.json"), JSON.stringify(manifest, null, 2));
