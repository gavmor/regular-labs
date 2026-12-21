# chonk.cpp 95B MoE smoke load — resource log and tier verdict (t_997819b9)

- chonk.cpp build: `version: 1.2.0-dev (build 1, commit 80ca635)` (pinned V3sr/chonk.cpp 9166d3c, 3 patches; llama.cpp 80ca635e)
- stock build: `version: 1.2.0-dev (build 1, commit 80ca635)` (llama.cpp 80ca635e unpatched)
- weight files verified: target sha256 `e79d2191f53f239f8e136d73a755d0cec24f28c12bf636005b4f5465d9cd474a` (53382838528 bytes), draft sha256 `62d56f8c3599cdc8299c33f05ce162053ca425027100b1edefb8ef8080f9069e` (1928586464 bytes)
- 32K fit (chonk.cpp, MTP-2, prompt cache off): **no**
- chosen tier: **16384**
- stock llama.cpp at chosen tier (16K default when no tier fits): **loads + generates**
- benchmark go/no-go: **GO**
- reason: chosen tier 16384 loaded and generated tokens with chonk.cpp; pinned stock llama.cpp 80ca635e also loads the same weight files at 16384

## Abort thresholds (watchdog sampled every 0.5s)

| guard | limit |
| --- | --- |
| MemAvailable floor | 6.0 GiB |
| SwapFree floor | 4.0 GiB |
| swap-out/swap-in rate (window up to 10s) | 64 MiB/s |
| swap-out delta per attempt | 4.0 GiB |
| swap-in delta per attempt | 2.0 GiB |
| memory PSI some avg10 | 70.0 for 3 samples |
| load timeout | 900 s |
| request timeout | 600 s |
| free VRAM floor at task start | 20000 MiB |

## Attempts

| # | engine | ctx | status | load s | peak RSS GiB | peak VRAM MiB | min MemAvail GiB | swap-out load MiB | swap-in load MiB | swap-out gen MiB | swap-in gen MiB | decode tok/s | tokens |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| chonk-32k | chonk.cpp | 32768 | aborted_watchdog (swap-out rate 67271340 B/s > limit 67108864) | n/a | 43.47 | 6091 | 8.79 | 989.6 | 25.2 | n/a | n/a | n/a | n/a |
| chonk-16k | chonk.cpp | 16384 | ok | 109.67 | 45.86 | 21567 | 9.03 | 2005.0 | 652.1 | 0.0 | 24.3 | 42.447 | 128 |
| stock-16k | stock llama.cpp 80ca635e | 16384 | ok | 119.26 | 46.61 | 21535 | 10.40 | 627.6 | 549.1 | 0.8 | 16.1 | 30.423 | 128 |

## Baseline vs peaks (task-wide)

- baseline MemAvailable: 54.76 GiB; MemTotal: 62.72 GiB; SwapFree: 22.78 GiB; VRAM used: 1359 MiB

### Attempt chonk-32k — chonk.cpp ctx=32768 — aborted_watchdog

- documented launcher preflight: `{"skipped": "estimated host RAM would pass the documented launcher check", "available_bytes": 58787848192, "required_bytes": 56385166816}`
- watchdog abort reason: `swap-out rate 67271340 B/s > limit 67108864`
- command: `/usr/bin/python3 /opt/chonk/chonk_launch.py --bin-dir /opt/chonk/bin --model /blob/NemoChonk-Nano-95B-A7B-Preview-Q8_0-MXFP4.gguf --draft /blob/mtp-NemoChonk-Nano-Q3Kout-Q2Kexp.gguf --backend cuda --os linux --model-family auto --vram-tier auto --host 127.0.0.1 --port 18091 --cache-ram 0 --temp 0.0 -c 32768`
- load phase: {"n_samples": 97, "t0": 1797840934.5052288, "t1": 1797840991.3229373, "duration_s": 56.82, "peak_rss_bytes": 46672490496, "peak_vmhwm_bytes": 47007166464, "min_mem_available_bytes": 9439911936, "min_swap_free_bytes": 23861518336, "peak_vram_used_bytes": 6386548736, "min_vram_free_bytes": 19383255040, "swap_out_delta_bytes": 1037688832, "swap_in_delta_bytes": 26398720, "max_swap_out_rate_bps": 204971718.3, "max_swap_in_rate_bps": 7629101.9, "max_psi_some_avg10": 51.99}

### Attempt chonk-16k — chonk.cpp ctx=16384 — ok

- documented launcher preflight: `{"skipped": "estimated host RAM would pass the documented launcher check", "available_bytes": 60045541376, "required_bytes": 56385166816}`
- tokens: {"predicted_n": 128, "prompt_n": 118, "prompt_ms": 3035.325, "prompt_per_second": 38.875573455890226, "predicted_ms": 3015.509, "predicted_per_second": 42.11560966987663, "decode_tok_s_recomputed": 42.447, "tokens_evaluated": 118, "tokens_cached": 245, "content_chars": 624, "reasoning_chars": 0, "content_nonempty": true, "stop_type": "limit"}
- command: `/usr/bin/python3 /opt/chonk/chonk_launch.py --bin-dir /opt/chonk/bin --model /blob/NemoChonk-Nano-95B-A7B-Preview-Q8_0-MXFP4.gguf --draft /blob/mtp-NemoChonk-Nano-Q3Kout-Q2Kexp.gguf --backend cuda --os linux --model-family auto --vram-tier auto --host 127.0.0.1 --port 18092 --cache-ram 0 --temp 0.0 -c 16384`
- load phase: {"n_samples": 218, "t0": 1797841005.598221, "t1": 1797841115.2665825, "duration_s": 109.67, "peak_rss_bytes": 49244942336, "peak_vmhwm_bytes": 49244942336, "min_mem_available_bytes": 9692610560, "min_swap_free_bytes": 22584799232, "peak_vram_used_bytes": 22614310912, "min_vram_free_bytes": 3155492864, "swap_out_delta_bytes": 2102362112, "swap_in_delta_bytes": 683732992, "max_swap_out_rate_bps": 171557837.2, "max_swap_in_rate_bps": 93145179.1, "max_psi_some_avg10": 53.01}
- generation phase: {"n_samples": 13, "t0": 1797841115.2665825, "t1": 1797841121.3562143, "duration_s": 6.09, "peak_rss_bytes": 47387045888, "peak_vmhwm_bytes": 49244049408, "min_mem_available_bytes": 10341588992, "min_swap_free_bytes": 22600605696, "peak_vram_used_bytes": 22689808384, "min_vram_free_bytes": 3079995392, "swap_out_delta_bytes": 0, "swap_in_delta_bytes": 25509888, "max_swap_out_rate_bps": 0.0, "max_swap_in_rate_bps": 20995068.9, "max_psi_some_avg10": 26.19}
- generated text (first 800 chars):
```
I need craft response. Should deeply analyze requirements. Should write Python function normalize_phone(raw: str) -> str | None accepts messy international phone numbers such as examples and returns E.164 string like '+442079460958' only when 8 to 15 digits remain after stripping punctuation, spaces and any extension marker; otherwise return None. Explain extension-handling rule in two sentences and show two example calls with expected results.

Should decide implementation details. Should handle examples:
' +44 (0)20 7946-0958 ' -> expected '+442079460958'. Should strip punctuation spaces and extension marker. But (
```

### Attempt stock-16k — stock llama.cpp 80ca635e ctx=16384 — ok

- tokens: {"predicted_n": 128, "prompt_n": 118, "prompt_ms": 2704.669, "prompt_per_second": 43.62825913263323, "predicted_ms": 4207.407, "predicted_per_second": 30.184862077759533, "decode_tok_s_recomputed": 30.423, "tokens_evaluated": 118, "tokens_cached": 245, "content_chars": 557, "reasoning_chars": 0, "content_nonempty": true, "stop_type": "limit"}
- command: `/opt/stock/bin/llama-server -m /blob/NemoChonk-Nano-95B-A7B-Preview-Q8_0-MXFP4.gguf --host 127.0.0.1 --port 18093 -ngl all -fit off -fa on -ctk q8_0 -ctv q8_0 -c 16384 -b 4096 -ub 4096 -np 1 -t 8 -tb 8 --cache-ram 0 --no-warmup --temp 0 --seed 35028 -cmoe -lm none --moe-cache-fit -fitt 3072 --spec-type draft-mtp --spec-draft-model /blob/mtp-NemoChonk-Nano-Q3Kout-Q2Kexp.gguf --spec-draft-n-max 2 --spec-draft-sampling greedy --spec-draft-ngl all --spec-draft-n-ubatch 256`
- load phase: {"n_samples": 177, "t0": 1797841135.517261, "t1": 1797841254.7810898, "duration_s": 119.26, "peak_rss_bytes": 50045833216, "peak_vmhwm_bytes": 50045833216, "min_mem_available_bytes": 11164557312, "min_swap_free_bytes": 22532050944, "peak_vram_used_bytes": 22580756480, "min_vram_free_bytes": 3189047296, "swap_out_delta_bytes": 658083840, "swap_in_delta_bytes": 575729664, "max_swap_out_rate_bps": 176882781.4, "max_swap_in_rate_bps": 140146990.3, "max_psi_some_avg10": 35.76}
- generation phase: {"n_samples": 14, "t0": 1797841254.7810898, "t1": 1797841261.7282202, "duration_s": 6.95, "peak_rss_bytes": 50437783552, "peak_vmhwm_bytes": 50437783552, "min_mem_available_bytes": 10381373440, "min_swap_free_bytes": 22537027584, "peak_vram_used_bytes": 22727557120, "min_vram_free_bytes": 3042246656, "swap_out_delta_bytes": 798720, "swap_in_delta_bytes": 16916480, "max_swap_out_rate_bps": 1594251.7, "max_swap_in_rate_bps": 11560368.9, "max_psi_some_avg10": 14.99}
- generated text (first 800 chars):
```
The user wants a Python function `normalize_phone(raw: str) -> str | None` that:
1. Accepts messy international phone numbers
2. Returns E.164 format (like '+442079460958') only when 8-15 digits remain after stripping punctuation, spaces, and extension markers
3. Otherwise returns None

Requirements:
- Strip punctuation, spaces, and extension markers
- Check if 8-15 digits remain
- Return E.164 string with '+' prefix
- Explain extension-handling rule in two sentences
- Show two example calls with expected results

Let me think about the implementation
```

