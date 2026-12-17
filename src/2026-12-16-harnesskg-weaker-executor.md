# Three general Pi memory extensions match a HarnessKG memory on a 9B executor, plain few-shot does too, and seven builder turns of evolution do not beat a seed build

*Status: complete, three search seeds on one dataset. Ingestion is out of scope: every arm starts from the same 120 curated, labelled cases. A builder-authored hypergraph memory is compared with no memory on three executors, and each search's winner with its own generation-0 build on 240 held-out items: the memory adds 20 to 22 points for every executor (p < 10⁻⁷), and the winners differ from the better seed build of their run by −1, +5 and −2 items (p ≥ 0.23). On the 9B executor the same 120 training items as plain few-shot or nearest-neighbour examples score 80.8% and 79.2%, and no winner is distinguishable from either (p ≥ 0.13). Three general Pi memory extensions given the same training items score 84.2% to 85.0% there, each above Pi with no tools (p < 10⁻¹²); the winners trail them by 2 to 12 items and the pre-set rule returns indeterminate for all three. By cost, few-shot, one seed build and `pi-mem0` are on the Pareto frontier for both seconds per query and time to build; the three search winners are on neither.*

## The question

[HarnessKG](https://arxiv.org/abs/2612.19018) (Vieira, Carvalho and Aguiar, 2026) builds a hypergraph memory for a frozen classifier: a builder model writes a specification of cues, confusable-label notes, exemplar pointers and rules; a deterministic compiler turns it into a hypergraph; and at query time a retriever renders at most 9,000 characters of it into the executor's prompt. An evolutionary search then mutates the specification, screening each variant on a small feedback fold and promoting it only if it holds up on a hidden selection fold. The paper reports that the selected memory improves accuracy over prompting the frozen model with no memory, and that it also improves a second frozen model when transferred unchanged.

Two things in the paper bear on what follows. Its main experiments are offline: the builder reads a fixed, labelled training split, and the selected graph is frozen before test. It also reports a streaming variant, in which the memory starts empty, each test item's label is revealed after it is answered, and the builder revises the graph every ten items. And on Symptom2Disease, the dataset used here, its own baselines sit close to its graph: 87.3% for dense retrieval and 85.8% for BM25 over the training items, against 88.7% for the selected graph and 84.9% for its generation 0, with few-shot over the whole training split at 78.8% (its Table 2, one seed). The paper calls that task near ceiling, where similarity retrieval already finds the signal and the graph only matches it; its margins over retrieval are on USPTO-50k and LawBench.

[`pi-hypergraph-memory`](https://github.com/gavmor/pi-hypergraph-memory) is an independent TypeScript implementation of the method, packaged for [Pi](https://pi.dev). Its first live search, with Claude Haiku 4.5 as executor on a 24-class slice of Symptom2Disease, promotes two mutations and then returns a generation-0 seed as the winner:

| Candidate | Feedback fold F₀ (24 items) | Selection fold V_sel (24 items) |
|---|---|---|
| seed | 91.7% | 87.5% |
| generation 1 | 95.8% | 87.5% |
| generation 2 | 100.0% | 83.3% |

The second promotion gains one item on the fold the builder can see and loses one on the fold it cannot. That looks like overfitting to the feedback fold, and it suggests an opt-in controller rule: refuse a promotion whose V_sel delta against its parent is negative. With 24 selection items one item is 4.2 points, and seeds that start at 87.5% leave little room above them, so that run cannot say whether such a rule helps. The question as it was put:

> Run v0.1.1 on a regime where generation 0 lands well below ceiling […] so mutations and crossover have real headroom to beat the seeds and tell you whether gating on non-negative V_sel delta prevents wasted turns or prunes useful stepping stones.

That gives three things to measure on a weaker executor with a selection fold four times larger:

1. **Transfer.** Does the memory selected under Haiku 4.5 help a different executor, served unmodified?
2. **Evolution against generation 0.** When seeds land below ceiling, does the search's winner beat its own generation-0 builds on items neither the builder nor the search has touched?
3. **The gate.** Do promotions that lower V_sel lead to winners, and what do the generations spent under them cost?

A fourth is added once those three are answered:

4. **Memory against the training items alone.** Does the graph beat the same 120 training items placed in the prompt as plain examples?

And a fifth after that:

5. **Memory against Pi's general memory extensions.** Given the same training items, do the three extensions of the lab's [LongMemEval pilot](2026-11-23-pi-memory-plugins-longmemeval-pilot.html) serve the executor as well?

And a sixth, once the scope of the first five is spelled out:

6. **Streaming.** When memory starts empty and cases arrive one at a time with their labels, does HarnessKG's streaming variant keep up with few-shot and with the extensions?

## Method

**Data.** [Symptom2Disease](https://www.kaggle.com/datasets/niyarrbarman/symptom2disease) (Niyar R. Barman, 2023; read from the [`NeuronZero/Symptom2Disease`](https://huggingface.co/datasets/NeuronZero/Symptom2Disease) mirror) holds 1,200 patient descriptions across 24 diagnoses, 47 of them exact duplicates of another row. Kaggle lists it as CC0. Three disjoint splits are drawn from it, with duplicates removed before sampling:

| Split | Items | Per class | Seen by |
|---|---|---|---|
| train | 120 | 5 | builder and compiler |
| validation V | 125 | 5, and 6 for five classes | the search only |
| test | 240 | 10 | nothing until the final pass |

The train split is the one used by the Haiku search, byte for byte. V and test also exclude the 48 items that search validated on, so the Haiku-selected graph has seen none of them. Every text carries the same one-sentence instruction prefix.

**Scope: ingestion.** How cases come to be in a memory is outside this experiment. Every arm starts from the same 120 training cases, already chosen, cleaned and labelled, so the source data is held constant across arms. That is the paper's offline setting, and an idealised one: the best case for every arm. Acquisition is not tested, in either of two senses. One is taking in cases as they arrive. The paper's streaming variant covers that, with a label revealed after each answer; the package's kernel carries it (`runOnlineStream`), but v0.1.1 has no command for it and it is not run here. The other is deciding what is worth storing from raw or unlabelled interaction, which neither the paper nor this experiment addresses, and which is what the LongMemEval pilot tests: there the memory is written from raw conversation sessions. The write step is not held constant. It is part of each arm:

| Arm | How the 120 cases get in | Adding one more case | Labelled items used |
|---|---|---|---|
| graph | the builder reads the whole split and writes a specification in one turn | a builder turn or a new search; v0.1.1 has no command that adds a case to a frozen graph. In the paper's streaming variant the case is inserted at once and the builder revises every ten | 120 train, and 125 validation when a search selects it |
| Pi memory extension | a writer model saves them through the extension's tools | one tool call | 120 train |
| few-shot, nearest-neighbour | the rows are used as they are | append a row | 120 train |

**System.** `pi-hypergraph-memory` v0.1.1, unmodified, under Pi 1.10.0. The builder is Claude Sonnet 4.6 at low thinking. The search partitions V with a seeded shuffle into a 25-item feedback fold F₀, whose failures the builder is shown, and four 25-item folds that make up V_sel, which the builder never sees. Each run starts from two independent seed builds. Each later generation asks the builder for three mutations of a parent (or three compressions, when the parent has no F₀ failures), screens each on a 10-item minibatch of F₀, and sends the best survivor up the folds one at a time, F₀ first. The parent is the previous generation's promotion, or a sample from the archive of fully evaluated candidates when there was none. After a generation with no promotion, the next one can also screen a mechanical crossover of two archive members (probability 0.6, no builder call) and a fresh restart build (one builder call). A candidate is promoted only if its cumulative paired delta against its parent is non-negative after every fold. A promotion can therefore lower V_sel, but only by as many items as it gains on F₀. When the builder calls run out, leftover budget completes the evaluation of the best screening survivor that was never sent up the folds. The winner is the fully evaluated candidate with the best shrunk mean on V_sel.

**Executor.** [Ornith 1.5 9B](https://huggingface.co/ornith-ai/Ornith-1.5-9B-GGUF) at Q8, served by Ollama 0.40.21 on one RTX 3090 with thinking disabled, temperature 0, a 65,536-token context and one request slot. It is chosen by a gate applied before any builder turn is spent: at least 95% of replies must parse into the executor's JSON answer format, and zero-shot accuracy on V must fall between 30% and 55%. Two other candidates fail it. A 1.2B Llama answers two of three probes wrongly and runs the third to a 100 s timeout. `gpt-oss-20b` on Groq holds the format but scores as high as Haiku 4.5 with the frozen graph, so it is not a weaker executor; it stays in the experiment as a third transfer target.

**Arms.** All arms use the package's own executor prompt and answer parser and are scored by exact label match.

- *Zero-shot*: the prompt's context slot holds only the list of 24 valid diagnoses.
- *Haiku-selected graph*: context rendered from the graph returned by the Haiku 4.5 search. That winner is a generation-0 seed, so this graph is a Sonnet-authored memory selected under Haiku, not a mutated one.
- *Generation-0 builds*: the two seed graphs of each search run, six in all.
- *Winners*: the graph each of the three search runs returns.
- *Reverse transfer*: the winner with the highest selection score of the three, served unmodified to Haiku 4.5.
- *Few-shot*: the list of 24 valid diagnoses, then all 120 training items as case-and-diagnosis blocks in file order, the same context for every query. It is 24,713 characters, against the 9,000-character budget of a memory context.
- *Nearest-neighbour examples*: the list of valid diagnoses, then the training items nearest the query, closest first, for as long as the context stays inside the memory's 9,000-character budget. That admits 38 to 43 of the 120 on the validation items. The ranker is the package's default, the one the memory uses to pick its own example cases.
- *Nearest neighbour's label*: the label of the single nearest training item under that ranker, with no executor call.
- *Pi memory extensions*: `pi-memory` 0.4.2, `pi-mem` 0.1.0 with prompt capture off, and `@lincolness/pi-mem0` 0.2.0, on Pi 1.6.0, under the LongMemEval pilot's protocol. A fixed writer, Claude Sonnet 4.6 at low thinking, the model that builds the graphs, receives the 120 training cases as twelve messages of ten, each in a fresh conversation. Its standing instruction is to save every case with its diagnosis, and any pattern that tells one diagnosis from another, with the extension's memory tools. The snapshot is then frozen. For each test item the 9B executor runs one Pi conversation that has only that extension's memory tools over a fresh copy of the snapshot, is told to look up similar cases first, and answers in the executor's JSON format, parsed and scored like every other arm. A conversation that runs past 180 s scores as wrong.
- *Pi with no tools*: the same conversation with no memory tools and no instruction to look anything up. It is the null for the extension arms, whose prompt frame is Pi's own and not the package's executor prompt.

**Stream arms.** Question 6 uses the paper's prequential protocol on the 9B executor. The stream is the 240 test items in one fixed shuffled order. Memory starts empty for every arm, and nothing but the stream is read: no training or validation split, and no list of valid diagnoses. Each item is answered and scored before its label is revealed, and a revealed case is available to the next item. A diagnosis can therefore be answered correctly only after the stream has revealed it, or when the executor happens on the dataset's exact name; the last of the 24 diagnoses first appears at position 83.

- *HarnessKG online*: `/hkg-online` from `pi-hypergraph-memory` at commit `0f7550e`, which is v0.1.1 plus that command, running the package's implementation of the paper's streaming variant. Each revealed case enters the graph at once as an example. After every ten items the builder, Sonnet 4.6 at low thinking, revises the specification from the revealed cases and the executor's failures on them, one specification per turn and 23 turns in all. There is no population, archive or validation selection. The paper's builder also carries a methodology note from one revision to the next; the package does not implement it.
- *Empty context*: the executor with no memory, the null for the arms that use the package's prompt.
- *Few-shot, streaming*: every revealed case, in arrival order.
- *Nearest-neighbour examples, streaming*: the nearest revealed cases inside the memory's 9,000-character budget.
- *Nearest neighbour's label, streaming*: the label of the nearest revealed case, with no executor call.
- *Pi memory extensions, streaming*: the same three extensions and versions. For each item the 9B executor answers in one Pi conversation over a copy of the memory as it stands, and anything the reader itself writes is discarded. Then the fixed writer, Sonnet 4.6 at low thinking, receives that one case with its correct diagnosis and the executor's answer, in a conversation of its own, and saves it with the extension's tools. A writer conversation that fails twice loses the case.
- *Pi with no tools, streaming*: the same reader conversation with no memory tools, the null for the extension arms.

Every stream arm runs once, at temperature 0, where the paper's panel uses temperature 1. A call that fails three times, or a reader conversation that runs past 180 s, scores as wrong. Each executor reply is capped at 2,048 output tokens, where the offline arms allow 16,384; the longest reply a single-call offline arm gives is about 420 tokens. The cap is added after a first attempt at the stream is stopped 47 minutes in: the arms share the server's one request slot, one arm's runaway generation held it for twelve minutes, and reader conversations queued behind it in the other arms ran out of time. No score from that attempt is read, and the stream starts again from an empty memory. The arms and their rule are fixed with every offline result known and before any stream item is scored; the harness is smoke-tested on validation items only, 22 for HarnessKG online and 6 for each other arm.

The three baseline arms use the memory's own example format, section header and instruction-prefix stripping, and they run on the 9B executor only. They are added after the memory arms' test results are known; their definitions and decision rule are committed before they are run on the test items. The extension arms are added later again, with the baseline results also known, under the same condition.

The search runs three times, with seeds 0, 1 and 2, a budget of 9 × 125 = 1,125 executor calls and at most 9 builder turns each. The seed also sets the fold shuffle, so each run has its own F₀ and V_sel partition of the same 125 items.

**Cost.** Each arm on the 9B executor has two costs. *Seconds per query* is the median over the same 48 test items, the two lowest-index items of each class, with the card to itself. The single-call arms are timed again in a separate pass for this, because the main test pass shares the server's one request slot between jobs; the Pi conversation arms are timed in their own test pass, which runs alone. *Time to build* is the builder's or writer's time, plus the executor calls a search spends selecting its winner, priced at the median call time. That is zero for the arms with no memory and for the training-item arms, one builder turn for a seed build, the whole run for a search winner, and the writer's twelve conversations for an extension. An arm is on the Pareto frontier of a cost if no arm of equal or lower cost matches or beats its accuracy on the 240 test items. The frontier is drawn through point estimates, and the costs are measured with every accuracy result already known.

**Nulls.** For transfer, the null is the zero-shot arm: the same executor, prompt frame and items with no memory. For evolution against generation 0, the null is the spread between the two seed builds of the same run on the test split: what a different graph reads with no evolution at all. Binomial standard error at 80% on 240 items is 2.6 points.

**Decision rules.**

- *Transfer*, per executor: the Haiku-selected graph transfers if it beats zero-shot on the same items with p < 0.05 on an exact two-sided sign test over discordant pairs.
- *Evolution against generation 0*, per run, on the 240 test items: the comparison is the winner against the better of the run's two seed builds by selection score, which is what the search returns if no generation is ever promoted. Evolution **beats** generation 0 if the winner is not a seed build and wins the paired sign test at p < 0.05. It **returns generation 0** if the winner is a seed build. Anything else is **indeterminate**.
- *Memory against a baseline*, per baseline, on the 240 test items with the 9B executor: each of the three search winners is compared with the baseline by the same paired sign test. Memory **beats** the baseline if all three winners win at p < 0.05. The baseline **beats** memory if it wins against all three at p < 0.05. Anything else is **indeterminate**. The same rule applies to each Pi memory extension, and an extension **helps** if it beats Pi with no tools at p < 0.05.
- *Streaming*, on the 240 stream items, by the same paired sign test: an arm **helps** if it beats its empty arm at p < 0.05. HarnessKG online **beats** another arm if it wins at p < 0.05, that arm **beats** it if it wins at p < 0.05, and anything else is **indeterminate**. Accuracy by quarter of the stream and over its second half is reported as description.
- *The gate*: each promotion with a negative V_sel delta against its parent is a **stepping stone** if the run's winner is that candidate or descends from it, **recovered** if a promoted descendant reaches the V_sel of the candidate it replaced without winning, and a **dead end** otherwise. A non-negative-V_sel gate **prunes a stepping stone** if any winner descends from such a promotion. It **saves turns** if none does and at least one builder turn is spent under such a lineage. If no promotion lowers V_sel in three runs, the gate never fires and the question is **indeterminate**.

## Results

### Transfer

Accuracy with no memory against accuracy with the Haiku-selected graph, on the 125 validation items and the 240 test items. Neither set overlaps the data that graph was built or selected on.

| Executor | Split | Zero-shot | Haiku-selected graph | Gained / lost | p |
|---|---|---|---|---|---|
| Claude Haiku 4.5 | V (125) | 51.2% | 83.2% | 43 / 3 | 5 × 10⁻¹⁰ |
| `gpt-oss-20b` | V (125) | 56.0% | 84.8% | 39 / 3 | 6 × 10⁻⁹ |
| Ornith 1.5 9B | V (125) | 53.6% | 78.4% | 42 / 11 | 2 × 10⁻⁵ |
| Claude Haiku 4.5 | test (240) | 60.8% | 82.9% | 67 / 14 | 2 × 10⁻⁹ |
| `gpt-oss-20b` | test (240) | 58.8% | 80.8% | 63 / 10 | 2 × 10⁻¹⁰ |
| Ornith 1.5 9B | test (240) | 57.5% | 77.9% | 66 / 17 | 6 × 10⁻⁸ |

The graph transfers to all three executors on both item sets.

### Generation 0 on the 9B executor

| Run | Seed build 1: F₀ / V_sel | Seed build 2: F₀ / V_sel |
|---|---|---|
| seed 0 | 96% / 75% | 92% / 79% |
| seed 1 | 88% / 77% | 80% / 82% |
| seed 2 | 88% / 75% | 84% / 80% |

### Search

Each run spends all 9 builder turns and returns 20 specifications. Every executor reply parses: 2,780 calls across the three runs, 24 of them after JSON repair.

| Run | Executor calls | Better seed, V_sel | Winner | Winner's origin | Winner, V_sel |
|---|---|---|---|---|---|
| seed 0 | 970 / 1,125 | 79% | `bc23ff5e` | generation 1, mutation of the better seed | 81% |
| seed 1 | 840 / 1,125 | 82% | `95c6c8a9` | generation 1, mutation of the better seed | 82% |
| seed 2 | 970 / 1,125 | 80% | `4f947afa` | generation 5, crossover of the two seeds | 83% |

No run returns a seed build. On the fold that selects them, the winners sit 2, 0 and 3 items above the better seed of their run.

The eight promotions, each against the candidate it is climbed against (its parent, or for the crossover the stronger of its two parents), in items:

| Run | Generation | Promoted | Against | Δ F₀ (of 25) | Δ V_sel (of 100) |
|---|---|---|---|---|---|
| seed 0 | 1 | `bc23ff5e` | seed `5c0cec00` | +1 | +2 |
| seed 0 | 2 | `8c7d05d8` | `bc23ff5e` | +1 | 0 |
| seed 0 | 5 | `bf769a5b` | seed `87db765e` | +1 | +2 |
| seed 1 | 1 | `db185c28` | seed `87fa92c9` | +2 | **−2** |
| seed 1 | 4 | `5a78a4e0` | seed `49970dc0` | +2 | +4 |
| seed 2 | 2 | `c40c3dd6` | seed `68620465` | +2 | +3 |
| seed 2 | 3 | `575ccd7b` | `c40c3dd6` | +1 | +2 |
| seed 2 | 5 | `4f947afa` | seed `b6d2ed0b` | +1 | +3 |

One promotion of eight lowers V_sel. The generation that follows it mutates `db185c28`, screens three variants and promotes none: one builder turn of 550 s and 30 executor calls, out of 21 builder turns and 2,030 executor calls spent after generation 0 across the three runs (1,685 inside generations and 345 in the three end-of-search top-ups). `db185c28` has no promoted descendant, and seed 1's winner is its sibling `95c6c8a9`, a variant from the same builder turn that ties it on the screening minibatch, loses the climb slot to it on the tie-break (shorter rendered context), and is fully evaluated only by the end-of-search top-up.

Where the other builder turns go:

| Kind of turn | Turns | Candidates | Promoted |
|---|---|---|---|
| mutate | 12 | 36 | 7 |
| compress | 3 | 9 | 0 |
| restart build | 6 | 6 | 0 |
| crossover (no builder turn) | — | 3 | 1 |

The three compress turns are the slowest in the experiment, at 667 s, 787 s and 1,048 s against 503–613 s for a mutate turn, and the two compress variants that are sent up the folds are both rejected after the first V_sel fold.

### Held-out test

The 9B executor on the 240 test items. Zero-shot is 138/240 (57.5%). The seed-to-seed column is the null: the better seed of a run against its other seed, two graphs that differ by nothing but an independent builder call.

| Run | Other seed | Better seed (by V_sel) | Winner | Winner against better seed: gained / lost | p | Better seed against other seed: gained / lost | p |
|---|---|---|---|---|---|---|---|
| seed 0 | 194 (80.8%) | 201 (83.8%) | 200 (83.3%) | 2 / 3 | 1.00 | 14 / 7 | 0.19 |
| seed 1 | 188 (78.3%) | 190 (79.2%) | 195 (81.3%) | 8 / 3 | 0.23 | 11 / 9 | 0.82 |
| seed 2 | 188 (78.3%) | 194 (80.8%) | 192 (80.0%) | 6 / 8 | 0.79 | 12 / 6 | 0.24 |
| all three | 570 / 720 (79.2%) | 585 / 720 (81.3%) | 587 / 720 (81.5%) | | | | |

By the decision rule all three runs are **indeterminate**: every winner is an evolved candidate, and none wins its paired test. The winners net −1, +5 and −2 items against the better seed; two seed builds of the same run differ by 7, 2 and 6.

Two of the 2,640 test calls on the 9B executor run past the 180 s limit, do so again on a repeat, and score as wrong: one in the Haiku-selected-graph arm and one in seed 2's better seed.

Reverse transfer, on the same 240 items with Haiku 4.5 as executor. The 9B-selected graph is seed 2's winner, the one with the highest selection score (0.827):

| Context | Correct | Against zero-shot: gained / lost | p | Against Haiku-selected graph: gained / lost | p |
|---|---|---|---|---|---|
| zero-shot | 146 (60.8%) | | | | |
| Haiku-selected graph | 199 (82.9%) | 67 / 14 | 2 × 10⁻⁹ | | |
| 9B-selected graph | 208 (86.7%) | 69 / 7 | 6 × 10⁻¹⁴ | 20 / 11 | 0.15 |

<figure>
  <img src="images/2026-12-16-harnesskg-weaker-executor/search-and-test.svg" alt="Two dot plots of accuracy for search runs seed 0, seed 1 and seed 2 with a 9B executor. Left, selection fold of 100 items: seed builds at 75 and 79, 77 and 82, 75 and 80 percent; evolved candidates between 76 and 83 percent; winners ringed at 81, 82 and 83 percent. Right, 240 held-out test items: seed builds at 80.8 and 83.8, 78.3 and 79.2, 78.3 and 80.8 percent; winners ringed at 83.3, 81.3 and 80.0 percent; a dashed zero-shot line at 57.5 percent and a dotted line for the Haiku-selected graph at 77.9 percent.">
  <figcaption>Left: every fully evaluated candidate of each run on that run's selection fold. Right: the two seed builds and the winner of each run on the held-out test items, against the same executor with no memory and with the graph selected under Haiku 4.5. All ten graph arms sit within six points of one another and at least 20 points above zero-shot.</figcaption>
</figure>

### Memory, no memory and the training items alone on the 9B executor

The 9B executor on the same 240 test items under thirteen contexts: none, two that hold training items with no graph, the graph selected under Haiku 4.5, and the two seed builds and the winner of each search run. A fourteenth arm, the nearest training item's label, makes no executor call. The four Pi conversation arms follow in the next subsection, and the figure after it shows all eighteen.

With no memory it answers 138 of 240 (57.5%, 95% interval 51.2–63.6). With any of the ten graphs it answers 187 to 201 (77.9% to 83.8%), and the lowest of those intervals starts at 72.3%. Item by item, each graph gains 61 to 72 items the executor misses on its own and loses 7 to 17 it gets right on its own; every sign test is at p < 10⁻⁷. The smallest net gain, 49 items, is seven times the largest difference between two seed builds of one run.

The training items with no graph, each against no memory and against the three search winners. In the winner columns the count is items the winner gains and loses against the baseline:

| Context | Correct | 95% interval | Against no memory: gained / lost | p | Seed 0 winner against it (p) | Seed 1 winner (p) | Seed 2 winner (p) |
|---|---|---|---|---|---|---|---|
| few-shot, all 120 training items | 194 (80.8%) | 75.4–85.3 | 67 / 11 | 6 × 10⁻¹¹ | 19 / 13 (0.38) | 15 / 14 (1.00) | 17 / 19 (0.87) |
| nearest-neighbour examples, 9,000 characters | 190 (79.2%) | 73.6–83.8 | 65 / 13 | 2 × 10⁻⁹ | 23 / 13 (0.13) | 17 / 12 (0.46) | 19 / 17 (0.87) |
| nearest neighbour's label, no executor | 181 (75.4%) | 69.6–80.4 | 69 / 26 | 1 × 10⁻⁵ | 34 / 15 (0.009) | 30 / 16 (0.054) | 32 / 21 (0.17) |

By the decision rule memory is **indeterminate** against all three baselines: none loses to every winner. The winners net +6, +1 and −2 items against few-shot and +10, +5 and +2 against nearest-neighbour examples, the size of the 2 to 7 items between two seed builds of one run. Across all ten graphs the net against few-shot runs from −7 to +7. Few-shot and nearest-neighbour examples do not differ from each other (9 gained, 5 lost, p = 0.42). The nearest neighbour's label, with no model reading the query, is 18 points above the executor with no memory, and one winner of three beats it at p < 0.05.

One few-shot call runs past the 180 s limit on all three attempts and one nearest-neighbour reply is cut off before its JSON closes; both count as wrong.

### Pi's memory extensions on the 9B executor

The same 240 test items, with the 9B executor running one Pi conversation per item. The writer leaves each extension a different store, and the reader uses each differently. Input tokens are summed over the turns of a conversation:

| Arm | Stored by the writer | Items with a memory call | Memory calls per item | Median time per item | Input tokens per item |
|---|---|---|---|---|---|
| Pi, no tools | — | 0 | 0 | 1.7 s | 113 |
| `pi-memory` | one markdown file, 31 KB | 240 | 3.05 | 8.3 s | 8,770 |
| `pi-mem` | 13 observations, 36 KB as exported | 229 | 3.33 | 7.1 s | 5,037 |
| `pi-mem0` | 116 memories, 21 KB | 239 | 2.21 | 4.9 s | 1,239 |

In all three stores the writer paraphrases each case into a symptom list with its diagnosis and adds notes on what tells diagnoses apart; none of the 120 training texts appears verbatim in the `pi-memory` file. The reader also makes 16 write calls, 6 under `pi-memory` and 10 under `pi-mem`. Each conversation starts from a fresh copy of the snapshot, so nothing it writes reaches another item.

Each arm against Pi with no tools and against the three search winners. In the winner columns the count is items the winner gains and loses against the arm:

| Arm | Correct | 95% interval | Against Pi with no tools: gained / lost | p | Seed 0 winner against it (p) | Seed 1 winner (p) | Seed 2 winner (p) |
|---|---|---|---|---|---|---|---|
| Pi, no tools | 142 (59.2%) | 52.9–65.2 | | | 70 / 12 (4 × 10⁻¹¹) | 65 / 12 (6 × 10⁻¹⁰) | 62 / 12 (3 × 10⁻⁹) |
| `pi-memory` | 202 (84.2%) | 79.0–88.2 | 66 / 6 | 7 × 10⁻¹⁴ | 12 / 14 (0.85) | 10 / 17 (0.25) | 8 / 18 (0.076) |
| `pi-mem` | 202 (84.2%) | 79.0–88.2 | 68 / 8 | 6 × 10⁻¹³ | 16 / 18 (0.86) | 15 / 22 (0.32) | 12 / 22 (0.12) |
| `pi-mem0` | 204 (85.0%) | 79.9–89.0 | 69 / 7 | 6 × 10⁻¹⁴ | 11 / 15 (0.56) | 9 / 18 (0.12) | 9 / 21 (0.043) |

Pi with no tools does not differ from the package's zero-shot prompt (18 gained, 14 lost, p = 0.60), so the two prompt frames start from the same place. By the decision rule every extension **helps**, and memory is **indeterminate** against all three: no extension beats every winner. The winners net −2, −7 and −10 items against `pi-memory` and against `pi-mem`, and −4, −9 and −12 against `pi-mem0`. One of the nine comparisons, the seed 2 winner against `pi-mem0`, is at p < 0.05, with no correction for nine tests.

Against the baselines, `pi-memory` and `pi-mem0` beat nearest-neighbour examples (17 gained and 5 lost, p = 0.017; 18 and 4, p = 0.004) and `pi-mem` sits on the line (22 and 10, p = 0.050). None beats few-shot (p ≥ 0.064).

Two `pi-memory` replies and one `pi-mem` reply do not parse, and one `pi-mem0` conversation runs past the 180 s limit; all four count as wrong.

<figure>
  <img src="images/2026-12-16-harnesskg-weaker-executor/memory-lift.svg" alt="Horizontal bar chart of accuracy on 240 held-out test items for the Ornith 1.5 9B executor, with 95 percent intervals. No memory: 138 of 240, 57.5 percent. Nearest neighbour's label with no executor: 181, 75.4 percent. Nearest-neighbour examples in the memory's budget: 190, 79.2 percent. Few-shot with all 120 training items: 194, 80.8 percent. Graph selected under Haiku 4.5: 187, 77.9 percent. Seed 0 run: builds at 194 and 201, winner at 200. Seed 1 run: builds at 188 and 190, winner at 195. Seed 2 run: builds at 188 and 194, winner at 192. Pi agent with no tools: 142, 59.2 percent. Pi agent with pi-memory: 202, 84.2 percent. With pi-mem: 202, 84.2 percent. With pi-mem0: 204, 85.0 percent. Every bar but the two with no memory lies between 75.4 and 85.0 percent, and the intervals of the baselines, the extensions and the graphs overlap one another.">
  <figcaption>Bars are accuracy on the 240 held-out test items, whiskers are 95% Wilson intervals, and the dashed line is the no-memory score. The right-hand column gives items correct, then items gained and lost against no memory on the same items. Orange bars have no memory: the package's zero-shot prompt and a Pi conversation with no tools. Green bars hold training items with no graph; the hatched one makes no executor call. Purple bars are Pi conversations with one memory extension's tools. Grey bars are generation-0 builds, blue bars are search winners. Calls that run past the time limit count as wrong: one each under few-shot, <code>pi-mem0</code>, the Haiku-selected graph and build <code>b6d2ed0b</code>.</figcaption>
</figure>

### Accuracy against cost on the 9B executor

The eighteen arms by their two costs. Accuracy is the 240-item test score above; the timing pass changes no score, and all 624 of its calls score as they do in the test pass. The ten graphs share one time per query, the median over all their calls, because their own medians run from 2.79 to 2.90 s. That choice is made on seeing the timings: with each graph at its own median, two search winners sit on the per-query frontier, ahead of seed build `5c0cec00` by 0.02 and 0.06 s.

| Arm | Correct | Seconds per query | Time to build | On the frontier: per query | To build |
|---|---|---|---|---|---|
| nearest neighbour's label, no executor | 75.4% | under 0.001 | 0 | yes | no |
| few-shot, all 120 training items | 80.8% | 1.63 | 0 | yes | yes |
| Pi, no tools | 59.2% | 1.71 | 0 | no | no |
| zero-shot | 57.5% | 1.75 | 0 | no | no |
| nearest-neighbour examples | 79.2% | 2.21 | 0 | no | no |
| seed build `5c0cec00` | 83.8% | 2.85 | 200 s | yes | yes |
| the other five seed builds | 78.3–80.8% | 2.85 | 184–227 s | no | no |
| graph selected under Haiku 4.5 | 77.9% | 2.85 | 49 min | no | no |
| the three search winners | 80.0–83.3% | 2.85 | 97–115 min | no | no |
| `pi-mem0` | 85.0% | 5.00 | 294 s | yes | yes |
| `pi-memory` | 84.2% | 7.65 | 289 s | no | yes |
| `pi-mem` | 84.2% | 8.00 | 328 s | no | no |

Per query the frontier runs from the nearest neighbour's label through few-shot and seed build `5c0cec00` to `pi-mem0`. To build, it runs from few-shot through the same seed build and `pi-memory` to `pi-mem0`. The three search winners are on neither frontier: each costs 97 to 115 minutes to build, 57 to 69 of them builder time and the rest 840 to 970 selection calls, and each is matched or beaten by a seed build that takes about three minutes.

The frontiers join point estimates, and above few-shot the steps are not resolved. Seed build `5c0cec00` is the best of ten graphs, picked here by its test score; against few-shot it gains 19 items and loses 12 (p = 0.28), and the other five seed builds score at or below few-shot. `pi-mem0` against that seed build is 15 and 12 (p = 0.70), and against few-shot 17 and 7 (p = 0.064). No arm that costs more than few-shot, on either axis, beats it at p < 0.05.

Few-shot is the fastest executor arm with the longest prompt, 25,328 characters, because the 120 examples are the same prefix for every query and the server reuses it. The item that runs past 180 s under few-shot in the test pass answers in 1.7 s in the timing pass, and wrongly, so the score of 194 stands. The extension medians move with the sample: over all 240 items they are 4.9 s for `pi-mem0`, 8.3 s for `pi-memory` and 7.1 s for `pi-mem`, so the order of the last two is not settled.

<figure>
  <img src="images/2026-12-16-harnesskg-weaker-executor/cost-frontier.svg" alt="Two scatter plots of accuracy on 240 held-out test items for the Ornith 1.5 9B executor against cost, each with a stepped Pareto frontier. Left panel, median seconds per query: nearest neighbour's label at 0 seconds and 75.4 percent, few-shot at 1.63 seconds and 80.8 percent, seed build 5c0cec00 at 2.85 seconds and 83.8 percent, and pi-mem0 at 5.00 seconds and 85.0 percent are on the frontier. The two no-memory arms sit near 1.7 seconds and 58 percent, nearest-neighbour examples at 2.21 seconds and 79.2 percent, the other nine graphs at 2.85 seconds between 77.9 and 83.3 percent, and pi-memory and pi-mem at 7.65 and 8.00 seconds and 84.2 percent. Right panel, time to build the memory: few-shot at zero and 80.8 percent, seed build 5c0cec00 at 200 seconds and 83.8 percent, pi-memory at 289 seconds and 84.2 percent, and pi-mem0 at 294 seconds and 85.0 percent are on the frontier. The other seed builds sit at 184 to 227 seconds, the graph selected under Haiku 4.5 at 49 minutes and 77.9 percent, and the three search winners at 97 to 115 minutes between 80.0 and 83.3 percent, all below the frontier.">
  <figcaption>Accuracy on the 240 held-out test items against two costs, with 95% Wilson intervals. Left: median seconds per query over the same 48 test items with the card to itself. Right: time to build the memory, on an axis that is linear to one minute and logarithmic beyond. The black line is the Pareto frontier, and outlined markers are the arms on it. The ten graphs share one time per query. The frontier joins point estimates; the intervals of every arm from 77.9% to 85.0% overlap.</figcaption>
</figure>

## The training items carry the gain

**The graph does not show a gain over the training items it is built from.** On the 9B executor, the 120 training items placed in the prompt as plain examples score 80.8%, and the nearest of them inside the memory's own 9,000-character budget score 79.2%. The ten graphs score 77.9% to 83.8%, and no winner is distinguishable from either baseline. Returning the label of the nearest training item, with no model call, scores 75.4%. Most of the 20-point lift over no memory is therefore available from the training items by retrieval alone. What the builder's cues, confusable-label notes and rules add on top of the example cases is at most a few items here, and 240 items cannot resolve it. This agrees with the paper's own account of the dataset, where retrieval over the training items comes within 1.4 to 2.9 points of the selected graph; it is not evidence about the two tasks on which the paper reports its margins.

**General memory extensions do as well with the same items.** Three Pi memory extensions with no structure specific to classification, each filled in one five-minute pass by the model that builds the graphs, score 84.2% to 85.0% with the 9B model retrieving through their tools. The best of the ten graphs scores 83.8%, and the three winners trail the extensions by 2 to 12 items of 240. That is not a demonstrated loss: one of nine comparisons reaches p < 0.05, uncorrected. It is also a comparison of whole systems, not of stored content. An extension reader makes two to three tool calls and chooses its own queries, where a graph is one fixed context and one call. What the result does show is that on this task neither the hypergraph structure nor the search earns a measurable edge over a general-purpose memory given the same 120 cases.

**On cost the search is dominated, and few-shot is the point to beat.** A search winner costs 97 to 115 minutes to build and reads no better than a seed build that costs three, so the seven turns of evolution sit below the frontier on build cost and add nothing on query cost. Few-shot costs nothing to build and 1.6 s a query, and no arm that costs more beats it at p < 0.05. What sits above it on the frontier, one seed build and `pi-mem0`, is 3 and 4 points higher in point estimate, for 1.2 and 3.4 more seconds a query and three to five minutes of a strong model's time. Whether that is a real trade is not resolved at 240 items.

**Transfer holds, in both directions.** A memory written by Sonnet 4.6 and selected with Haiku 4.5 as executor adds 20 to 22 points on held-out items for Haiku 4.5, for `gpt-oss-20b` and for a local 9B model, with no change to the graph. A memory selected with the 9B model as executor does the same for Haiku 4.5, and is not distinguishable from the one selected under Haiku itself (+9 items, p = 0.15). The paper's portability claim reproduces in this implementation. The baselines run on the 9B executor only, so for the other two executors this experiment does not separate what the example cases carry from what the builder's guidance carries.

**Evolution does not show a gain over generation 0.** The winners look better than their seeds on the fold that selects them, by 2, 0 and 3 items of 100. On items nothing has touched the difference is −1, +5 and −2 of 240, two items of 720 in total, and smaller than the difference between two independent seed builds in two of three runs. The selection fold picks the better of two seeds correctly in all three runs, so it is a usable ranking signal at a spread of several items; what it cannot do is confirm a 2-to-3-item edge found by taking the best of five or six candidates on those same 100 items.

**There is headroom, and the search does not reach it.** Seed builds land at 75–82% on V_sel and 78–84% on test. That is above the 60–75% the design aimed for, but it still leaves at least 16 points below ceiling, and the lift from zero-shot to a seed build (50 to 63 items of 240) is at least ten times any winner's edge over its seed.

**The V_sel gate is a small lever.** By the rule above it **saves turns**: the one promotion that lowers V_sel is a dead end, and one builder turn is spent under it. That is one turn of 21, from a single event in eight promotions, and no winner depends on it either way. Nine of the 21 turns go to compress turns and restart builds, which promote nothing in this experiment. The winner of seed 1 points at a different gap: it is a screening survivor that the climb passes over in favour of its sibling, the sibling loses two items on V_sel, and the passed-over variant is evaluated only because budget is left at the end.

## What this does not settle

- **One task, one weak executor, three seeds.** Symptom2Disease has 24 classes of templated patient descriptions, and only exact duplicates are removed, so train and test share phrasing. Nothing here says how the search behaves on a task where a seed build lands near 50%.
- **Ingestion is assumed, not tested.** Every arm is handed 120 clean, labelled cases. Nothing here measures a memory that has to decide what to store from raw interaction, that receives cases one at a time, or whose labels are missing or wrong, and the arms differ most there. The paper's streaming variant, which takes labelled cases one at a time, is not run. In the offline method a graph is frozen when its search returns, and a search needs a second labelled set, the 125 validation items that no other arm uses; few-shot over all 245 labelled items is not run. An extension or a list of examples takes one more case at any time. The extensions' write step is also this experiment's own design, twelve messages of ten labelled cases with an instruction to save them all, not how the extensions are used in practice.
- **Baselines on one executor, specified late.** The few-shot and nearest-neighbour arms run on the 9B executor only. Their definitions are fixed before any of them is scored on the test items, but with the memory arms' test scores already known. Haiku 4.5 or `gpt-oss-20b` may use the builder's guidance better than a 9B model does.
- **Extension arms: one write, one read, another protocol.** Each snapshot is written once and each test item is read once; the reader is not deterministic and nothing is repeated, so the 2-item spread among the extensions says nothing about their order. The reader runs a multi-turn conversation in Pi's prompt frame, so the arms differ from the graphs in more than what is stored. The arms are specified with every other test result already known. Why two extensions beat nearest-neighbour examples is not tested: the writer's notes on telling diagnoses apart and the reader's repeated queries are both candidates.
- **Cost is wall-clock time on one machine.** Seconds per query are medians over 48 items on one 3090 behind a server with one request slot, and they cover the executor call or the Pi conversation, not the few milliseconds of retrieval before it. Few-shot's time depends on the server reusing a shared prefix between consecutive calls. Time to build mixes hosted-model seconds with local executor seconds, prices selection calls serially at a median, and is not money: API spend is not metered. The seed build on the frontier is chosen by its test score, which a user building one graph cannot do.
- **A task that suits the baselines.** All 120 training items fit in a 25,000-character prompt, and the shared phrasing between train and test is what lets the nearest item's label reach 75%. With thousands of training items the few-shot arm is not available, and where labels turn on rules more than on resemblance, raw nearest cases may do worse. Neither is tested.
- **Small differences.** With 240 test items, a paired difference of a few points between two graphs is not resolvable; the indeterminate verdicts do not show that evolution has no effect, only that any effect is smaller than the seed-to-seed spread.
- **The gate itself is not run.** v0.1.1 has no such option. The verdict comes from reading one negative promotion in an ungated search, and rejecting that promotion would have changed which parents the later generations drew.
- **No paired test on the selection fold.** The search saves per-candidate scores on V, not per-item results, so promotions are compared in net items only.
- **V_sel is not comparable across runs.** Each seed shuffles its own partition of the same 125 items.
- **The transfer result is about a builder-authored memory.** The Haiku-selected graph is a generation-0 build, and the reverse-transfer graph is a single crossover; neither tests whether a many-generation lineage transfers.
- **One builder, one setting.** Sonnet 4.6 at low thinking with three variants per mutate turn. A stronger or more deliberate builder may mutate better.
- **Thinking is off on the 9B executor.** With it on, calls take 10 to 100 s or more and the experiment does not fit in a day on one card.

The obvious next experiment is the same design on a task with a partial-credit metric and a seed score near 50%, such as multi-label charge prediction scored by F1, with per-item validation results saved so that promotions can be tested rather than counted.

## Cost

- **Compute against output.** The three searches run side by side in 3 h 04 min: 27 builder turns totalling 11,629 s of Sonnet 4.6 time, and 2,780 executor calls on the 9B model. The part that carries the gain is one seed build, about 200 s of builder time, plus 125 validation calls. The other eight builder turns of a run, a second seed build and seven turns of evolution, cost about an hour of builder time and return a graph that the held-out items cannot tell from that seed. The few-shot baseline lands in the same range with no builder call at all.
- **Executor rate.** About 3 s per call with the card to itself, and a median of 8.3 s when three jobs share the server's one request slot. The held-out pass is 2,640 calls in 3 h 01 min, the first 46 minutes of it shared with the searches.
- **Peak memory.** 12,055 MiB of 24,576 MiB (49% of the 3090) with the model loaded at a 65,536-token context, sampled during the runs; the model accounts for 9.6 GiB of it.
- **Baselines.** A later addition: 480 executor calls in 28 minutes on the 9B model and no builder call. A few-shot call takes a median of 1.7 s, because the 120 examples are the same prefix for every query and the server reuses it; a nearest-neighbour call takes 2.2 s.
- **Extension arms.** A later addition again. Writing the three snapshots takes 289 to 328 s of Sonnet 4.6 each, side by side, at 14,409 to 17,876 output tokens. Reading is 960 Pi conversations on the 9B model in 1 h 37 min. Per item an extension costs 4.9 to 8.3 s and 1,239 to 8,770 input tokens. A graph costs one prompt of about 9,400 characters, and about 3 s with the card to itself.
- **Timing pass.** 624 executor calls on the 9B model in 28 minutes, thirteen arms on 48 test items, with nothing else on the card.
- **Calendar time.** 5 h 59 min from the ask (2026-12-16 04:58 UTC) to the last test arm (10:57 UTC): 40 minutes to gate executors and build splits, then the searches and the test pass overlapping.

Failed and wasted runs:

- OpenRouter, Google and Hugging Face inference return 402 for depleted credits and the OpenAI key returns 401, so no small hosted model is reachable apart from `gpt-oss-20b` on Groq.
- The first gate of the 9B model runs with thinking enabled; every call reaches the 180 s limit and the gate is stopped. Sending `reasoning_effort: "none"` brings a call to 2–4 s.
- Groq's tokens-per-minute limit drops 14 of 125 calls in the first `gpt-oss-20b` graph arm on V; that arm is re-run and the re-run is the one reported.
- Repeating the two test calls that exceed 180 s holds the server's single slot for about three minutes each and stalls the arm running beside them.
- One few-shot test item runs to the 180 s limit on all three attempts and holds the slot for 12 minutes.
- The LongMemEval pilot's writer, Gemini 3.5 Flash-Lite, returns 402 on both routes, so Sonnet 4.6 writes the extension snapshots.
- The first smoke of `pi-mem0`, on three validation items, reads from a different directory than the one the snapshot is written in, and the reader sees an empty memory: the extension keys memories by project path. Reads now restore the snapshot to its original path.
- In the same smoke the reader answers in prose after its tool calls, and the replies do not parse. The JSON format instruction is moved to follow the patient description, as in the package's executor prompt.

API spend is not metered.

## Files

Everything is in [`files/2026-12-16-harnesskg-weaker-executor/`](files/2026-12-16-harnesskg-weaker-executor/). The search is `/hkg-evolve` from `pi-hypergraph-memory` v0.1.1; the scripts below are the experiment's own and name local paths.

- [`splits.json`](files/2026-12-16-harnesskg-weaker-executor/splits.json) — source row ids of the train, validation and test splits
- [`search-seed0.json`](files/2026-12-16-harnesskg-weaker-executor/search-seed0.json), [`search-seed1.json`](files/2026-12-16-harnesskg-weaker-executor/search-seed1.json), [`search-seed2.json`](files/2026-12-16-harnesskg-weaker-executor/search-seed2.json) — the three search configurations
- [`ollama-provider.ts`](files/2026-12-16-harnesskg-weaker-executor/ollama-provider.ts) — the Pi extension that registers the local model with thinking disabled
- `seedN-search_result.json` and `seedN-progress.jsonl` for N = [0](files/2026-12-16-harnesskg-weaker-executor/seed0-search_result.json), [1](files/2026-12-16-harnesskg-weaker-executor/seed1-search_result.json), [2](files/2026-12-16-harnesskg-weaker-executor/seed2-search_result.json) — per-candidate F₀ and V_sel scores, builder turn timings and the event log of each run ([0](files/2026-12-16-harnesskg-weaker-executor/seed0-progress.jsonl), [1](files/2026-12-16-harnesskg-weaker-executor/seed1-progress.jsonl), [2](files/2026-12-16-harnesskg-weaker-executor/seed2-progress.jsonl))
- `seedN-build1-kg_spec.json`, `seedN-build2-kg_spec.json`, `seedN-winner-kg_spec.json` and `seedN-winner-graph.json` — the two seed specifications, the winning specification and its compiled graph for each run, for example [`seed2-winner-kg_spec.json`](files/2026-12-16-harnesskg-weaker-executor/seed2-winner-kg_spec.json) and [`seed2-winner-graph.json`](files/2026-12-16-harnesskg-weaker-executor/seed2-winner-graph.json)
- [`analyze.py`](files/2026-12-16-harnesskg-weaker-executor/analyze.py) and [`analyze-output.txt`](files/2026-12-16-harnesskg-weaker-executor/analyze-output.txt) — promotions, their deltas, and the spend under negative-V_sel lineages
- [`baselines.ts`](files/2026-12-16-harnesskg-weaker-executor/baselines.ts) and [`nn-label.ts`](files/2026-12-16-harnesskg-weaker-executor/nn-label.ts) — the few-shot and nearest-neighbour contexts, and the scorer for the nearest neighbour's label
- [`plugin_arms.py`](files/2026-12-16-harnesskg-weaker-executor/plugin_arms.py) and [`score-reads.ts`](files/2026-12-16-harnesskg-weaker-executor/score-reads.ts) — the writer and reader harness for the three Pi memory extensions, and the scorer for its replies
- [`pi-memory-MEMORY.md`](files/2026-12-16-harnesskg-weaker-executor/pi-memory-MEMORY.md), [`pi-mem-observations.json`](files/2026-12-16-harnesskg-weaker-executor/pi-mem-observations.json) and [`pi-mem0-memories.json`](files/2026-12-16-harnesskg-weaker-executor/pi-mem0-memories.json) — what the writer stores in each extension
- [`gate.ts`](files/2026-12-16-harnesskg-weaker-executor/gate.ts) and [`compile-seeds.ts`](files/2026-12-16-harnesskg-weaker-executor/compile-seeds.ts) — the Pi command that scores a model on a split with or without a graph, and the script that compiles the seed specifications for the test pass
- [`validation-items.json`](files/2026-12-16-harnesskg-weaker-executor/validation-items.json) and [`test-items.json`](files/2026-12-16-harnesskg-weaker-executor/test-items.json) — per-item gold label, prediction and score for every arm
- [`test-stats.py`](files/2026-12-16-harnesskg-weaker-executor/test-stats.py) and [`test-summary.json`](files/2026-12-16-harnesskg-weaker-executor/test-summary.json) — the paired sign tests
- [`cost-table.py`](files/2026-12-16-harnesskg-weaker-executor/cost-table.py), [`costs.json`](files/2026-12-16-harnesskg-weaker-executor/costs.json) and [`timing-items.json`](files/2026-12-16-harnesskg-weaker-executor/timing-items.json) — seconds per query and time to build for each arm, and the per-call timings behind them
- `scripts/make_harnesskg_weaker_executor_figure.py`, `scripts/make_harnesskg_memory_lift_figure.py` and `scripts/make_harnesskg_cost_frontier_figure.py` in the site repository — the figure scripts
