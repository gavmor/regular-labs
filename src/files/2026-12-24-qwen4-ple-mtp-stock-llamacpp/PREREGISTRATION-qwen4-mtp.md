# Pre-registration: Qwen4-35B-A3B with per-layer embeddings in host RAM, and with built-in MTP

Written before any result of this run exists. Same harness, prompts, guards and floors as the Qwen3-Next and Qwen4 runs in this directory.

## Question

A Hacker News commenter reports 160 tok/s on Qwen4-35B-A3B on a 24 GB RX 7900 XTX with stock llama.cpp, using `-ot per_layer_token_embd=CPU` and `--spec-type draft-mtp --spec-draft-n-max 2`. Our earlier run on this RTX 3090 measured 108–115 tok/s (stock, no draft, no tensor override). Do those two flags raise decode speed here, and by how much?

## Arms (one GGUF, stock llama.cpp `80ca635e`, 32,768 context, temperature 0)

- `stock`: the launcher's stock command line, as in the earlier run (control).
- `stock-ple`: `stock` plus `-ot per_layer_token_embd=CPU`, which keeps the ~20 GB n-gram embedding table in host RAM so the rest can sit in VRAM.
- `stock-ple-mtp`: `stock-ple` plus `--spec-type draft-mtp --spec-draft-n-max 2`, using the MTP layer built into the file (the file carries `nextn.*` tensors and `nextn_predict_layers`; no separate draft file).

Schedule `stock, stock-ple, stock-ple-mtp, stock-ple-mtp, stock-ple, stock`, so each arm loads twice. Five prompts, three requests each, 128 output tokens, as before.

Model: `qwen4:latest` from the Ollama store (Q4_K_M, 36,078,191,648 B, sha256 `daea797e…af1f5`), read in place. The commenter used Unsloth UD-IQ4_XS (about 30 GiB); that file is not in the store and is not downloaded, so quantization differs.

## Decision rules

- A floor is the gap between an arm's two loads. A ratio inside the floor is a null.
- A decode ratio of at least 1.10 against the previous arm in the chain (`stock` → `stock-ple` → `stock-ple-mtp`) is a real effect; a smaller one that clears the floor is reported as small.
- Speculation changes outputs only if acceptance is imperfect at temperature 0; identical-text counts are reported per prompt, and draft acceptance is read from the server logs.
- The 160 tok/s figure is not a target. It comes from different hardware, an unstated prompt and unstated sampling (temperature 1.0 in his flags), so reaching or missing it settles nothing about his setup.

## Known limits

Temperature 0 makes draft acceptance friendlier than his sampled setting. The repeated-structure prompts are copy-friendly, which flatters speculation; the diverse prompts do not. Both are reported separately. The Ollama arm is not rerun; the earlier measurement used the same blob and prompts.
