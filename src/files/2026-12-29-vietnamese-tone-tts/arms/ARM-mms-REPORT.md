# MMS-vie (JustinJoshi/mms-tts-vie) — CPU smoke test

**Status: complete — primary path used, no substitution.** Concourse build `vietnamese-tone-tts/mms/4` ([build link](https://tower-1.tail4e3622.ts.net:8443/teams/main/pipelines/vietnamese-tone-tts/jobs/mms/builds/4), build id 7420091) succeeded on 2026-12-29 (13:58:57–14:01:22 PST, 2m25s) on a CPU worker (no gpu-lock, `[cpu]` tags). The workflow-repo commit at build start was `80d734a5394afcef6d1041a91bd8a8667f2587f8` (committed 13:58:27 PST); the arm outputs were published on top of it in `c76a941bc495b49dda9117d7829c882ccfb73baf` (14:03:34 PST). This is a smoke test, not a tone-accuracy result.

## What ran

- Arm: `MMS-vie` (`JustinJoshi/mms-tts-vie`), pinned at revision `9281d03e9a26a9b5eaef1b2c926dbf595815c9f9`, CPU only, 1 thread.
- Backend: `coqui-tts==0.29.0`, `TTS.tts.models.vits.Vits.load_fairseq_checkpoint` reading the pinned `model.pth`, `config.json` and `vocab.txt` directly (no conversion to Transformers). `FairseqVocab` uses the first vocab entry (`ụ`, index 0) as blank and space (index 84) as pad. Inference settings: `inference_noise_scale` 0.667, `inference_noise_scale_dp` 0.8, `length_scale` 1.0. `primary_path_used: true`.
- Output: 16 kHz mono 16-bit WAV.
- Licence: **CC-BY-NC-4.0**, non-commercial (recorded in `mms-raw-manifest.json` as `license` / `license_noncommercial: true`; protocol roster records the same licence and the non-commercial role). Recorded, not a blocker.
- Model files (5 files HEAD-checked in the gate; the runner downloaded the three inference files, checked each against the gate size, and recorded its SHA-256 in the manifest):

| File | Bytes | SHA-256 |
|---|---:|---|
| `.gitattributes` | 1,519 | not downloaded (HEAD size only) |
| `README.md` | 610 | not downloaded (HEAD size only) |
| `config.json` | 1,887 | `ec453d50be1976ddb3b501c7dc09128cdf360b83e5b0cf7dec68dc5caa460f49` |
| `model.pth` | 145,528,297 | `86da8a73c02690dfeec18b6e9f766f710a755b27d78e20a9bfac871018f94526` |
| `vocab.txt` | 304 | `03c19c2f46cfb0a5530f2aea8a5c02d3e477e3aeb58d285b38c9f7067f027c93` |

- Dependencies: 103 locked CPU Python distributions (`arms/mms/requirements-mms.lock`, SHA-256 `465d0a904cb189acab60395ada4c68f194f90ca95425becf3ff5551c5ae4e4a0`; runtime budget `arms/mms/runtime-budget.json`, SHA-256 `961f136d354e7b706a42ee9e9f6d6f48c35801db957a6a07526e0634e7984fb6`), including `torch==2.9.1+cpu`, `torchaudio==2.9.1+cpu`, `torchcodec==0.9.1`, `transformers==5.27.1`, `coqui-tts==0.29.0`. Every pinned URL, version, size and SHA-256 is in `mms-raw-manifest.json` (`preflight.components.runtime.files`).
- Environment (manifest `environment`): Linux 6.17.0-42-generic x86_64 glibc 2.36, Python 3.12.16 (GCC 12.2.0), pipeline `vietnamese-tone-tts`, build `b4-7420091`, device CPU.
- Protocol prompt hash: `sha256:b7328c66203b680e2ab7e820558667893603bcc76d437958e8712840bc1def57` (matches the committed protocol; the preflight task runs `verify_protocol.py`, then `python3 -m unittest discover -s $E -p 'test_mms*.py' -v` — 21 tests run, OK — before the size gate; re-run in this card: `verify_protocol.py` exit 0 and 21 tests OK).
- Scoring: `"Not performed; scoring models excluded from this arm runner."` (manifest `scoring`).

### Input and normalization

- Input is Vietnamese text with tone marks. The runner normalizes every stimulus to Unicode **NFC** before synthesis and records the normalized string; tone marks/diacritics are never stripped. Coqui's `basic_cleaners` also NFC-normalizes and lowercases without stripping diacritics. Coqui's tokenizer `not_found_characters` is checked per sample and an OOV character fails that sample; no OOV characters were recorded.
- IPA probe: `status: not_supported` — `"character-input VITS model; no documented IPA/phoneme-ID API exposed by this arm"`. No IPA probe sample was run.

### Stimuli and seeds

- The 12 protocol stimuli (`ma`, `má`, `mà`, `mả`, `mã`, `mạ`, `ba`, `bá`, `bà`, `bả`, `bã`, `bạ`) × seeds 11, 23, 47 = 36 samples, the same stimuli and seeds as the Kanti arm. All 36 have `status: ok`.
- Seed policy: `torch.manual_seed(seed)` before each synthesis; the three seeds produced three distinct WAV SHA-256 values for every stimulus. Seed effect is assumed through VITS stochastic sampling, recorded as seeded, not proven.
- Output lengths: 8,960–12,544 samples at 16 kHz (0.56–0.784 s per clip).

## Size preflight

Gate **PASS**: **695,256,937 bytes across 113 files**, below the exclusive 3,000,000,000-byte limit. Every pinned URL was HEAD-checked by the gate; any HEAD failure or size mismatch would have made the verdict DROPPED. No DROPPED verdict: the arm passed the gate and ran.

| Category | Files | Bytes |
|---|---:|---:|
| Primary repository (`JustinJoshi/mms-tts-vie` revision `9281d03e…`) | 5 | 145,532,617 |
| Locked Python runtime packages (`requirements-mms.lock`) | 103 | 404,449,901 |
| Fallback repository (`facebook/mms-tts-vie` revision `b58928d0…`, counted, not downloaded in build 4) | 5 | 145,274,419 |
| **Total** | **113** | **695,256,937** |

The gate is recorded in `mms-raw-manifest.json` (`preflight`, verdict PASS) and in the committed snapshots `arms/mms/preflight.json` (SHA-256 `1132c875182a532be618babf95caa906c769231e80a2866ae5556169a0d2189f`, primary repo 145,532,617 bytes), `arms/mms/runtime-budget.json` (404,449,901 bytes) and `arms/mms/fallback-budget.json` (SHA-256 `90780a0d550be005b67cd57b0b22c966c48f3d0d30d90487f6b6b25d0605992d`, 145,274,419 bytes). The live gate re-HEADed every URL on the build. The fallback files were counted in this arm's gate to bound the worst case even though the primary path succeeded; the fallback was not downloaded in build 4. Scoring models are excluded from this arm's gate and are counted in the scoring card.

### Primary repository files

(see table above under "What ran")

### Fallback repository files (counted in gate, not downloaded in build 4)

| File | Bytes | SHA-256 |
|---|---:|---|
| `config.json` | 1,641 | `70dcc60b59337b43d58c865735846a2bc5a604d2698d7dfca713904da997ca8d` |
| `model.safetensors` | 145,271,288 | `55ded90c3e57dc2814fa2cdfe3f9e7a5c28e1223b06c0a260a4495b080762ffd` |
| `special_tokens_map.json` | 49 | `90b6165eb6c3fe8041fb7a46fb1b7c50220b2d2cbe232d2c1dca2b3f6900f721` |
| `tokenizer_config.json` | 289 | `d2272a1d3a7b5330d28dd9daa6fdd549c8bedc723764a072c5c67cc66de08f52` |
| `vocab.json` | 1,152 | `15972d5661d06687659208574acea6b7415f70456c3b291246971c003e755bb7` |

### Runtime packages (103)

| # | Package | Version | Bytes | SHA-256 |
|---:|---|---|---:|---|
| 1 | `absl-py` | 2.5.1 | 137,673 | `721200f2f0e9960f2ca9dc3a2a706b201f5f75d812c158f059cbbe29eeafbdb8` |
| 2 | `aiohappyeyeballs` | 2.7.1 | 15,038 | `9243213661e29250eb41368e5daa826fc017156c3b8a11440826b2e3ed376472` |
| 3 | `aiohttp` | 3.14.5 | 1,919,630 | `20f085697d7e911f1f73c43ed03fafbed1e7121797e2eb5428efa80398060584` |
| 4 | `aiosignal` | 1.4.0 | 7,490 | `053243f8b92b990551949e63930a839ff0cf0b0ebbe0597b0f3fb19e1a0fe82e` |
| 5 | `annotated-doc` | 0.0.7 | 5,286 | `6bc31bbbec6dfaaedc1676dbc11dbda96fe22a2b5c400e9ebad113fec44a9dc6` |
| 6 | `annotated-types` | 0.9.0 | 13,501 | `aaec44242fa1ca64010f6ee8b9f5c19108ad9d0ffed1bdf51a6676c639261ed0` |
| 7 | `anyascii` | 0.3.3 | 345,090 | `f5ab5e53c8781a36b5a40e1296a0eeda2f48c649ef10c3921c1381b1d00dee7a` |
| 8 | `anyio` | 4.16.0 | 134,521 | `c66ae634e0b8228396b801741beb3294326d4b6102f7bba4041c0dfb58c29026` |
| 9 | `attrs` | 26.1.0 | 67,548 | `c647aa4a12dfbad9333ca4e71fe62ddc36f4e63b2d260a37a8b83d2f043ac309` |
| 10 | `certifi` | 2026.11.20 | 127,913 | `7422df25243767b9877031a2248cb14d09ddac9beee846f4cef3d5c9191d488f` |
| 11 | `cffi` | 2.1.1 | 221,822 | `c1453022f490d2459a11819d83ad1d586e9ff65a12ac3e705ffebd46d3685dcf` |
| 12 | `charset-normalizer` | 3.5.3 | 257,134 | `e5e4785d8a0adeadfbdf75f4efc357911842674651cbafd7e97f69b11ec3cbc6` |
| 13 | `click` | 8.5.1 | 126,163 | `8bb5376d2006950386f8c6427613334a2acadc5f559cb80e638d00b4df957e37` |
| 14 | `cloudpickle` | 3.1.3 | 22,399 | `1654f4f18e416447210a63c5c25a135d65a292156aa5fa519dfa4baf7726dddb` |
| 15 | `contourpy` | 1.4.0 | 383,243 | `875f42444c9cf48d56f724f2637e60d0f73b3b12c9041e1484580a233edf9591` |
| 16 | `coqpit-config` | 0.2.6 | 15,531 | `c1c465f75bd728b0e4c454841bacef38943e4692c2bb9f479220fecc6e057551` |
| 17 | `coqui-tts` | 0.29.0 | 841,352 | `cfd941c5b4e8080d4bb3ef2cfc56479797750e9f1443993ddc11a7ffb715155c` |
| 18 | `coqui-tts-trainer` | 0.5.0 | 56,259 | `4b4b434d09efa3ed0014e41c9200f87c70d66a9c2325039114badcf6af53c84c` |
| 19 | `cycler` | 0.12.1 | 8,321 | `85cef7cff222d8644161529808465972e51340599459b8ac3ccbac5a854e0d30` |
| 20 | `decorator` | 5.3.2 | 11,830 | `d3fb2a434ac31e231d14175ecbda823d83f26b7e45270cd7cd4d0350264b79e2` |
| 21 | `docopt` | 0.6.2 | 25,901 | `49b3a825280bd66b3aa83585ef59c4a8c82f2c8a522dbe754a8bc8d08c85c491` |
| 22 | `einops` | 0.8.2 | 65,638 | `54058201ac7087911181bfec4af6091bb59380360f069276601256a76af08193` |
| 23 | `filelock` | 4.7.0 | 250,968 | `4683ff145006a0a568ae9ebcacedab5b7c36974ff1852beb8d24eb543b68769b` |
| 24 | `fonttools` | 4.69.1 | 6,740,113 | `b5d90b9fac1989a85661c3e4b2a9d482f98b62b7fdc817178f117a26e7329118` |
| 25 | `frozenlist` | 1.8.0 | 242,411 | `494a5952b1c597ba44e0e78113a7266e656b9794eec897b19ead706bd7074383` |
| 26 | `fsspec` | 2026.9.0 | 221,738 | `8dd6e646e99ea382bd85f97a45e6b526a442d79423a7dc673f1e2756d05fcb5f` |
| 27 | `grpcio` | 1.86.1 | 7,389,901 | `9c0c24336610a4a02607336b73ddd12d8751cbff6fb1d6e3ba937ef30a3bffb5` |
| 28 | `h11` | 0.16.0 | 37,515 | `63cf8bbe7522de3bf65932fda1d9c2772064ffb3dae62d55932da54b31cb6c86` |
| 29 | `hf-xet` | 1.8.2 | 4,416,444 | `37ca99065226ae1795d51108603d3b7822e2f95b6e643aa10a10ab59d0704802` |
| 30 | `httpcore2` | 2.18.4 | 88,157 | `e9f94085143ae194800c2bc0278a4be9e313cab3924ee456471f3fd05145cc4e` |
| 31 | `httpx2` | 2.18.4 | 100,778 | `4927c24567c854a0dc8b36fdfad0c112145d201b6471da55e033bb12a1a7f689` |
| 32 | `huggingface-hub` | 2.8.0 | 874,943 | `e70940e7dda7b2c49d5bfe521d380501322ba9b96c33745318ffd902793c5ad6` |
| 33 | `idna` | 3.22 | 70,668 | `31a31af1332d71003834bba75d6ace36b5c68932a27e803d745d3fb0e78988e4` |
| 34 | `inflect` | 7.6.0 | 37,777 | `9fefad5c0c174d8a38f8c33d3033817e38fca8475f7f226c62efc39d46c83e8a` |
| 35 | `jaraco-functools` | 4.6.0 | 11,677 | `99e3dc0060c5cbe8fcd1cdb36258e2a65ca40f1566b2033b12abb1bb44dd3c30` |
| 36 | `jinja2` | 3.1.6 | 134,899 | `85ece4451f492d0c13c5dd7c13a64681a86afae63a5f347908daf103ce6d2f67` |
| 37 | `joblib` | 1.6.0 | 306,115 | `3dbbf9f6e4b592a2357b854608e980fe6390d131d7a82f011a377ef2ebef7aba` |
| 38 | `kernels` | 0.19.3 | 2,672,287 | `93e947f89d41afb366e51578def8bc992ee8acb053e47ca4dd7199656037b40e` |
| 39 | `kiwisolver` | 1.5.1 | 1,477,929 | `34633ecf50d16187ab8e5528b7a2530f2feb4e23f300db4672538b51cfc5cd38` |
| 40 | `ko-speech-tools` | 0.1.1 | 997,658 | `7e3d420949afcac20c036389d2572e4c6c0200ba6a8ef0e178627bd98b35600e` |
| 41 | `lazy-loader` | 0.6 | 8,791 | `77253be3391b06124a0e16105bd663b6c54470af1a9ca8e1cf026f38d58ed056` |
| 42 | `librosa` | 1.0.1 | 301,475 | `bc26f947ca08307c5ff116b219560372aa340213d7f3cc2cf1f3f02b4e251147` |
| 43 | `llvmlite` | 0.50.0 | 59,696,588 | `d501e5103076b9a14be885d2574dc2f6793171aa54a853d1244e011d476f1399` |
| 44 | `markdown` | 3.11.5 | 123,864 | `4bf779938bcae68e41a4dafe94d1162e15ceb29ef2812d2507642c82bc608151` |
| 45 | `markdown-it-py` | 4.4.0 | 100,181 | `54aabf22be5c222fb6267aa11bed4c616658c7cee1ba0dc9bd87a1e3258395ad` |
| 46 | `markupsafe` | 3.0.4 | 22,985 | `8e124f974786f831d6043728e38296969d3579db8896fe004682f5758e613581` |
| 47 | `matplotlib` | 3.11.2 | 9,860,353 | `df4f7784aca81a94f254c0a2767d592ee25f407e488f5fa7203e51093fb6ca27` |
| 48 | `mdurl` | 0.1.2 | 9,979 | `84008a41e51615a49fc9966191ff91509e3c40b939176e643fd50a5c2196b8f8` |
| 49 | `monotonic-alignment-search` | 0.2.2 | 694,490 | `f7121bde62bbecfab56563bf4d650ef38ff0fe5436129e4569a9c44aaa2ef5c3` |
| 50 | `more-itertools` | 11.2.1 | 74,405 | `35a7377edd1dd6608dcb2cdf534ded55ea32d49448875ad042cd3f879fb1ded0` |
| 51 | `mpmath` | 1.3.0 | 536,198 | `a0b2b9fe80bbcd81a6647ff13108738cfb482d481d826cc0e02f5b35e5c88d2c` |
| 52 | `msgpack` | 1.2.4 | 475,652 | `c4d5bbdbea8f5669b3a734d6c226772804fb120848f99cbe63a0ddee63b049c9` |
| 53 | `multidict` | 7.3.0 | 548,990 | `74345602d05f983cf0aace8a92f5bb47a33c4f3a7a5db57dbfe46850ec75b5b5` |
| 54 | `narwhals` | 2.31.0 | 510,583 | `0c24d825592f8dee23e9fc869d7a129456481f6e7708def3091d04f68efafde6` |
| 55 | `networkx` | 3.7 | 2,142,205 | `e3fd2c13a7814cee3746340d8d7f8598a67f16a58bf47fb7f8793fab6efca1b0` |
| 56 | `num2words` | 0.5.14 | 163,525 | `1c8e5b00142fc2966fd8d685001e36c4a9911e070d1b120e1beb721fa1edb33d` |
| 57 | `numba` | 0.68.1 | 3,890,001 | `8b33fee239194b9b6cb9b176f3c2563b94e5882fd846748ad0cf960daeee5406` |
| 58 | `numpy` | 2.5.5 | 15,720,599 | `704d819265e5d1064d932968e9ee85fff2103ccc78c05b878c06943ba27b8507` |
| 59 | `packaging` | 26.4 | 140,049 | `81383611a09c1bc0b08b76e0fd5829d7c6824c65b27a6aee339da133f4233ea2` |
| 60 | `pillow` | 13.0.0 | 7,144,542 | `42d63be3af4f9b951b199b0a9d23365d37ab14687e6d77b74940432c8515c4ca` |
| 61 | `platformdirs` | 4.16.0 | 95,660 | `b1e850499b77dd0c1d949a34c72f54efa964c59e66eb94bcc9ea05ceeb33dc18` |
| 62 | `pooch` | 1.9.0 | 67,175 | `f265597baa9f760d25ceb29d0beb8186c243d6607b0f60b83ecf14078dbc703b` |
| 63 | `propcache` | 0.5.4 | 250,424 | `2814ecd8e818f487bee4b0f921bc4d1c176cc5fc71ac0f072d0fa67eda4ac14b` |
| 64 | `protobuf` | 7.37.1 | 181,457 | `4bd055200f6efc2ce1a7bdfc73c9849092b2c12b3a3f6be4d39cc1d1c4a7331d` |
| 65 | `psutil` | 7.2.2 | 155,560 | `076a2d2f923fd4821644f5ba89f059523da90dc9014e85f8e45a5774ca5bc6f9` |
| 66 | `pycparser` | 3.12 | 62,600 | `a076f3f489b39b43ed13563a1dafe42447445bec2e294154ec5c57fcdda4c85e` |
| 67 | `pydantic` | 2.14.4 | 494,865 | `653a2ad9f6d8858529c77c72717d0ea991d6c6837fe683246b2f4b2bbfc3fadc` |
| 68 | `pydantic-core` | 2.50.5 | 2,264,846 | `470bbc2495367f60d3ca849a8039e4c164701d10637e7743f4427d92651bdb6d` |
| 69 | `pygments` | 2.21.1 | 1,256,096 | `25abec17e464ad42ce80606a0f2f9d9097c59868e168ec41f28620c1d74f15e6` |
| 70 | `pyparsing` | 3.3.4 | 124,815 | `908d480b884e4c8418067f47abf4c4a90ac920b2b4e9436d6ca18080337b2dac` |
| 71 | `pysbd` | 0.3.4 | 71,082 | `cd838939b7b0b185fcf86b0baf6636667dfb6e474743beeff878e9f42e022953` |
| 72 | `python-dateutil` | 4.0.0 | 92,853 | `a5e246f79eb80475e691bf93862cead98decd8a498cf53ba0516fcdc0f50dc1c` |
| 73 | `pyyaml` | 6.0.5 | 848,765 | `16aa9de7f6e3f71936a4bd131b00fe968a35c5964ae7a2af6395c69686860426` |
| 74 | `regex` | 2026.12.32 | 977,969 | `f4db3658418f57d400773c31d46668ceff2386bab083837f73ea79ec542f4f11` |
| 75 | `requests` | 2.34.2 | 73,075 | `2a0d60c172f83ac6ab31e4554906c0f3b3588d37b5cb939b1c061f4907e278e0` |
| 76 | `rich` | 15.0.0 | 310,654 | `33bd4ef74232fb73fe9279a257718407f169c09b78a87ad3d296f548e27de0bb` |
| 77 | `safetensors` | 0.8.0 | 516,040 | `fd6f3f93c9a0a7cc2788ee63fb763353d4bd2e89b0751bc78fcf7dda00bea774` |
| 78 | `scikit-learn` | 1.10.0 | 9,569,635 | `56f4186829649828fcad7860ffcb311ec33d3d015943af5ec1909233fd374098` |
| 79 | `scipy` | 1.18.1 | 35,344,199 | `f55fa87b6c612ecd6b058f167c53231b1d14e412efe361d3d6e38b3631c73218` |
| 80 | `setuptools` | 84.2.1 | 876,263 | `ca140b45d5325a9478f880e351484f62fef15f336462e449ca0c03c873d589c2` |
| 81 | `shellingham` | 1.5.4 | 9,755 | `7ecfff8f2fd72616f7481040475a65b2bf8af90a56c89140852d1120324e8686` |
| 82 | `soundfile` | 0.14.0 | 26,799 | `8ba81ae3a89fd5ab3bef8a8eb481fbbe794e806309675a89b4df48b8d31908a8` |
| 83 | `soxr` | 1.2.0 | 254,541 | `51ac141ec3da8a540d6c2117d35e64f17d42f16f97961b7e82334504dbfaf2fb` |
| 84 | `sympy` | 1.14.0 | 6,299,353 | `e091cc3e99d2141a0ba2847328f5479b05d94a6635cb96148ccb3f34671bd8f5` |
| 85 | `tensorboard` | 2.22.0 | 5,557,096 | `ae3fd7746625789a96376b9b64118d2746f5fefe608d09b87f1f0df9a0886f34` |
| 86 | `tensorboard-data-server` | 0.7.2 | 2,356 | `7e0610d205889588983836ec05dc098e80f97b7e7bbff7e994ebb78f578d0ddb` |
| 87 | `threadpoolctl` | 3.8.0 | 32,091 | `f1b49c82704d50f13ffae019c727b0fa4f6791a58f48f06a09c45face1be66da` |
| 88 | `tokenizers` | 0.23.3 | 3,396,193 | `376851d22bcf9d650a5c3090bb83e6cf9e895fbf0595369fa4cd43c1f69b5f87` |
| 89 | `tomlkit` | 0.15.3 | 55,467 | `a83ce6de3b648e68dd9b50aabadad749ba823eb58b1d026f3c0a283c4767a9c1` |
| 90 | `torch` | 2.9.1+cpu | 184,378,187 | `7417d8c565f219d3455654cb431c6d892a3eb40246055e14d645422de13b9ea1` |
| 91 | `torchaudio` | 2.9.1+cpu | 495,619 | `43cf20a2965cf081945c91d2dc8844377e5e3f1b172c0d0c18399ca3ecf1f899` |
| 92 | `torchcodec` | 0.9.1 | 2,061,978 | `a50568ce73b70395d113833fb07394c223f5546ef5d4fafe0fdcd91627fca270` |
| 93 | `tqdm` | 4.70.2 | 80,326 | `5420da0446299e28e4ffacbf567e78f76c304202c830ce2d8333284137ec592e` |
| 94 | `transformers` | 5.27.1 | 14,024,846 | `fa82934c056b7cbec8f5db14b2a9ed6ea80ca9e61594f35e434ce208ed5f3ca8` |
| 95 | `truststore` | 0.10.5 | 19,017 | `9aaaedaefaf06d8b206278cf8b5012bc897f485a874503501e12d776df78951c` |
| 96 | `typeguard` | 4.8.0 | 58,999 | `a3303c48f35c0b53724ecff4135462c44f752500149b98b10a6ae20bfe0369a1` |
| 97 | `typer` | 0.31.0 | 124,762 | `682aa9814dfd4ded6cea33343fcdf0a590bcd8936b7d8b2f3f84a1ce07021a8c` |
| 98 | `typing-extensions` | 4.16.0 | 45,571 | `481caa481374e813c1b176ada14e97f1f67a4539ce9cfeb3f350d78d6370c2e8` |
| 99 | `typing-inspection` | 0.4.5 | 14,874 | `bc210535442b39e1bf2805e0c7a17dfd6a4ace760c84c7f7d16245d23a6b1c39` |
| 100 | `tzdata` | 2026.6 | 348,210 | `0a10eec6e13ef16b627fabed9a5f2ba61a62b1c67f327305f4e7e412a70b4aec` |
| 101 | `urllib3` | 2.8.1 | 137,362 | `12e17a1ecf5a4b92c85b50e43c624b039033bf0ffadb98f77cd8e53fa57b0435` |
| 102 | `werkzeug` | 3.1.9 | 228,700 | `6392e50c78460ba618e5b21f08a71f59c99ce99cdc6cf6e3dd7e6ccca8754fab` |
| 103 | `yarl` | 1.25.1 | 117,050 | `c6f117789d22dce188e5754e8bc65b7e6ebf8cb73963b9fa761f672a5883769d` |

## Performance

Summary (36 stimulus samples; exact values in `mms-run-metrics.json`): median RTF **0.5115** (0.511500), mean 0.516084, min 0.484904, max 0.563876. Per-sample process-tree peak RSS 634,163,200–640,118,784 bytes (median 638,957,568; maximum 640,118,784). Top-level `RUSAGE_SELF` lifetime high-water 654,655,488 bytes (includes model loading). Model load 2.737404 s (setup, excluded from RTF). Total synthesis 12.467215 s; total output audio 24.176 s.

RTF is monotonic wall time around `backend.synthesize` only, divided by output audio seconds; model loading and WAV writing are excluded. Peak RSS is Linux procfs process-tree resident bytes summed and sampled every 10 ms during synthesis, with the loaded model resident in the single worker process; the top-level high-water is `ru_maxrss` over the whole process lifetime. The per-sample table below is transcribed from `mms-run-metrics.json` (`samples` 0–35), which matches `mms-raw-manifest.json` (`results`) sample for sample. All WAVs are 16 kHz (`samples` 8,960–12,544, i.e. 0.56–0.784 s).

| Stimulus | Seed | RTF | Synthesis s | Audio s | Samples | Peak RSS bytes |
|---|---:|---:|---:|---:|---:|---:|
| 0 ma | 11 | 0.550567 | 0.396408 | 0.720 | 11520 | 634163200 |
| 0 ma | 23 | 0.551576 | 0.353009 | 0.640 | 10240 | 634703872 |
| 0 ma | 47 | 0.563876 | 0.351859 | 0.624 | 9984 | 635060224 |
| 1 má | 11 | 0.522906 | 0.359759 | 0.688 | 11008 | 635502592 |
| 1 má | 23 | 0.508404 | 0.325378 | 0.640 | 10240 | 635506688 |
| 1 má | 47 | 0.546653 | 0.332365 | 0.608 | 9728 | 635904000 |
| 2 mà | 11 | 0.530224 | 0.373278 | 0.704 | 11264 | 636350464 |
| 2 mà | 23 | 0.521081 | 0.341829 | 0.656 | 10496 | 636801024 |
| 2 mà | 47 | 0.503198 | 0.322047 | 0.640 | 10240 | 636805120 |
| 3 mả | 11 | 0.517202 | 0.397211 | 0.768 | 12288 | 637210624 |
| 3 mả | 23 | 0.521040 | 0.383485 | 0.736 | 11776 | 637661184 |
| 3 mả | 47 | 0.504906 | 0.355454 | 0.704 | 11264 | 637665280 |
| 4 mã | 11 | 0.528963 | 0.414707 | 0.784 | 12544 | 638095360 |
| 4 mã | 23 | 0.534858 | 0.402213 | 0.752 | 12032 | 638545920 |
| 4 mã | 47 | 0.514658 | 0.370554 | 0.720 | 11520 | 638550016 |
| 5 mạ | 11 | 0.497752 | 0.350417 | 0.704 | 11264 | 638550016 |
| 5 mạ | 23 | 0.498727 | 0.327165 | 0.656 | 10496 | 638550016 |
| 5 mạ | 47 | 0.519590 | 0.349165 | 0.672 | 10752 | 638955520 |
| 6 ba | 11 | 0.498664 | 0.374996 | 0.752 | 12032 | 638959616 |
| 6 ba | 23 | 0.503648 | 0.346510 | 0.688 | 11008 | 638959616 |
| 6 ba | 47 | 0.510200 | 0.359181 | 0.704 | 11264 | 638959616 |
| 7 bá | 11 | 0.503155 | 0.322019 | 0.640 | 10240 | 638959616 |
| 7 bá | 23 | 0.509025 | 0.309487 | 0.608 | 9728 | 638959616 |
| 7 bá | 47 | 0.508579 | 0.309216 | 0.608 | 9728 | 638959616 |
| 8 bà | 11 | 0.497237 | 0.334143 | 0.672 | 10752 | 638959616 |
| 8 bà | 23 | 0.498885 | 0.319286 | 0.640 | 10240 | 638959616 |
| 8 bà | 47 | 0.506821 | 0.308147 | 0.608 | 9728 | 638959616 |
| 9 bả | 11 | 0.499375 | 0.335580 | 0.672 | 10752 | 638959616 |
| 9 bả | 23 | 0.512799 | 0.311782 | 0.608 | 9728 | 638959616 |
| 9 bả | 47 | 0.537285 | 0.300879 | 0.560 | 8960 | 639361024 |
| 10 bã | 11 | 0.484904 | 0.380165 | 0.784 | 12544 | 639365120 |
| 10 bã | 23 | 0.495806 | 0.364914 | 0.736 | 11776 | 639365120 |
| 10 bã | 47 | 0.492886 | 0.339106 | 0.688 | 11008 | 639365120 |
| 11 bạ | 11 | 0.517601 | 0.322983 | 0.624 | 9984 | 639365120 |
| 11 bạ | 23 | 0.534221 | 0.307711 | 0.576 | 9216 | 639721472 |
| 11 bạ | 47 | 0.531767 | 0.314806 | 0.592 | 9472 | 640118784 |

## Egress and read-back

- Raw archive: `s3://blades68-3d/vietnamese-tone-tts/mms-raw-b4-7420091.tar.gz`, 620,845 bytes, SHA-256 `135d2ac1506c3b60b29d1f36432cebd07e223e153de21dc8efe7710b6c7931c9`.
- Clips archive: `s3://blades68-3d/vietnamese-tone-tts/mms-clips-b4-7420091.tar.gz`, 213,466 bytes, SHA-256 `4b966fb5a1c265914a1f4f927769754623149d30697d26dd509527e1dc5bf0cf`.
- The pipeline's `verify-readback` task in build 7420091 reported `verified 36 WAV hashes against manifest; archive SHA-256 135d2ac1506c3b60b29d1f36432cebd07e223e153de21dc8efe7710b6c7931c9 matched pre-upload digest` (`mms-report-manifest.json` `read_back`, `verified: true`, `wav_hashes_verified: 36`).
- Independent check in this card (2026-12-29): re-downloaded both archives from `s3://blades68-3d` via `mc`, matched the SHA-256 and byte sizes of both archives, and unpacked them — all **36/36** raw WAV SHA-256 values and sizes match `mms-raw-manifest.json`, and all **12/12** clip SHA-256 values match `mms-report-manifest.json`.
- Manifests: `mms-raw-manifest.json` (pins, environment, per-sample sha256/RTF/peak RSS/sizes, preflight; SHA-256 `675138bd431f9268855415443789e10e8177758ddeb7f4522e14609c69645568`), `mms-run-metrics.json` (per-sample RTF and peak RAM table plus summary; SHA-256 `257d6b084c80ce8d2cebad1c11e082a5ab67d97b22a44b53ad8f2a6b27fe8b0c`), `mms-report-manifest.json` (build/S3 keys, read-back, clip budget, prior attempt; SHA-256 `c67c25e65276e0858806cbb53ed82d753551ee10278f9e38d93d9be1afef8caa`).
- Report clips: seed 11, 12 files committed under `experiments/vietnamese-tone-tts/report-clips/mms/` (`00-11.wav` … `11-11.wav`), **272,912 bytes**. With the other committed arms (Kanti 294,672 + Sano 108,560 + Kokoro 942,528 bytes = 1,345,760) the committed report clips total **1,618,672 bytes**, under the 25,000,000-byte budget. Each committed file's SHA-256 and size match `mms-report-manifest.json` and both S3 archives.
- Spectrograms: **none produced for this arm** (the `mms` Concourse job does not pass `--spectrograms`; the manifest has no `spectrograms` list). Immich was not used; no audio was uploaded to Immich.

### Seed 11 report clips

| # | Stimulus | Clip | Bytes | SHA-256 |
|---:|---|---|---:|---|
| 0 | ma | `report-clips/mms/00-11.wav` | 23,084 | `6c81e3d1c2c184623c7e1cfb8f62305be94b846ac8b42020df00e9edffaac3f3` |
| 1 | má | `report-clips/mms/01-11.wav` | 22,060 | `652ea1a9372aab00004ead70ed65fb729ab3eccc8ead54a94553f320d863e93d` |
| 2 | mà | `report-clips/mms/02-11.wav` | 22,572 | `87295212131848e9eda8057c0b19f77e8dfe2ab16c03d38b448575be89a26ba6` |
| 3 | mả | `report-clips/mms/03-11.wav` | 24,620 | `8f33ec7b296f846b5b2621ee65c1de55546655276e47cf5d75801bfaacdbac20` |
| 4 | mã | `report-clips/mms/04-11.wav` | 25,132 | `14cecd554a0cdff1f098fce3d364a32f4ccb0dc22dd9d913b84fb9916ce28102` |
| 5 | mạ | `report-clips/mms/05-11.wav` | 22,572 | `c06d1867ac47a19b1d369dbb78a73e8bff6f540bf50ec73dff1e0c94abd4f957` |
| 6 | ba | `report-clips/mms/06-11.wav` | 24,108 | `a7bf6c7a8bd2d624da039e0d6230ceb8de16ee91a75f1b857e8f31ceb2ea1685` |
| 7 | bá | `report-clips/mms/07-11.wav` | 20,524 | `4745c40d1e93d7c5a779933bfa26272b61ce782bd626164214b0692dc5f1fec9` |
| 8 | bà | `report-clips/mms/08-11.wav` | 21,548 | `f8472affbc66ecc94dfe5258be6c93b45d9cd0a75bc081f232c5ce4ea1bcee8f` |
| 9 | bả | `report-clips/mms/09-11.wav` | 21,548 | `215fbc50f3266916af41e3cf43e0e3d28774298c14e07a49abe8c5d8eac4f81f` |
| 10 | bã | `report-clips/mms/10-11.wav` | 25,132 | `59d80c8cf7a33d0cafdd17b3763ecd940dcedd69772c2f0403622c783a86ee42` |
| 11 | bạ | `report-clips/mms/11-11.wav` | 20,012 | `3c27f585f23a8f865c9342eb2912264b1c2fb50103ff11694505f09c5a1ac1cb` |
| | **Total** | 12 files | **272,912** | |

**ma**
<audio controls src="report-clips/mms/00-11.wav"></audio>

**má**
<audio controls src="report-clips/mms/01-11.wav"></audio>

**mà**
<audio controls src="report-clips/mms/02-11.wav"></audio>

**mả**
<audio controls src="report-clips/mms/03-11.wav"></audio>

**mã**
<audio controls src="report-clips/mms/04-11.wav"></audio>

**mạ**
<audio controls src="report-clips/mms/05-11.wav"></audio>

**ba**
<audio controls src="report-clips/mms/06-11.wav"></audio>

**bá**
<audio controls src="report-clips/mms/07-11.wav"></audio>

**bà**
<audio controls src="report-clips/mms/08-11.wav"></audio>

**bả**
<audio controls src="report-clips/mms/09-11.wav"></audio>

**bã**
<audio controls src="report-clips/mms/10-11.wav"></audio>

**bạ**
<audio controls src="report-clips/mms/11-11.wav"></audio>

## What failed

- **Build 1 (7419501) stuck pending forever.** The `mms` job had `try: get` on the `audio8` and `loudkit` report-clip S3 resources; neither has a version (audio8 is dropped; loudkit has no clip archive), and Concourse 8.3 cannot determine a job's inputs from a zero-version resource, so the build sat pending with `last_scheduled` never advancing. Aborted. Fixed in `fb4b4a2`: removed both clip-resource gets from the job inputs; existing clip bytes are counted from the committed `report-clips` directory instead (same workaround as the sano job), leaving the 25 MB budget guard and the `mms-report-clips` put unchanged.
- **Intermediate pipeline set without vars.** A `set-pipeline` was applied without the var file, leaving `((...))` placeholders unresolved; re-set with the vars file (`workflow_repo_branch=wt/t_da8a115c` plus secrets from the previous dump). Build 3 (7419953) appears in the job's build list as aborted with **no start time** — it never ran and produced no outputs; it is recorded here only so the build numbering is accounted for.
- **Build 2 (7419808) completed via the recorded fallback substitution, not the primary checkpoint.** `coqui-tts 0.29.0` raised `ImportError: "From Pytorch 2.9, the torchcodec library is required for audio IO"` at `import TTS` because the pinned runtime omitted `torchcodec`; the runner therefore loaded the official `facebook/mms-tts-vie` Transformers checkpoint at revision `b58928d033932a49aa8e3d6cf11625b25fe928d2` (CC-BY-NC-4.0) and ran all 36 samples on it. Superseded: `torchcodec==0.9.1` was added to `arms/mms/requirements-mms.in` / `.lock` and `arms/mms/runtime-budget.json` in commit `80d734a` (only `torchcodec` added; gate 695,256,937 bytes, still well under 3 GB), and **build 4 (7420091) is the published run**, which used the primary `JustinJoshi/mms-tts-vie` checkpoint (`primary_path_used: true`, no substitution).
  - The superseded build 2 artifacts are recorded in `mms-report-manifest.json` (`prior_attempt`): S3 `s3://blades68-3d/vietnamese-tone-tts/mms-raw-b2-7419808.tar.gz`, SHA-256 `e727c9fe4d2c22017288cb466752ce08316fbbb5e3a9cee9a1f1d35aa8a626d5`, RTF median 0.5687, peak RSS median 674,363,392 bytes. Different checkpoint and sampler, so its WAV hashes differ from build 4 and those numbers are **not** the arm result.
- **No synthesis failures in the published run:** 36/36 results `status: ok`, no OOV characters, no errors in the manifest.

## Honest limits

- **No tone scoring in this card.** No tone classifier, ASR round-trip or listening judgment was made; the manifest `scoring` field says scoring was not performed and scoring models were excluded from this arm's gate. Scoring is done in the separate scoring card.
- **Small stimulus set.** 12 single-syllable stimuli (`ma`/`ba` × six tones) × 3 seeds = 36 clips, 0.56–0.784 s each at 16 kHz. This is not connected speech, not a vocabulary test, and not a tone-perception test.
- **CPU only, one thread.** No GPU was used. RTF excludes model loading (2.737 s) and WAV writing. RTF ~0.51 means synthesis runs about twice as fast as real time on one CPU thread for these short syllables.
- **Peak RAM is sampled.** Per-sample peak RSS is Linux procfs process-tree resident bytes sampled every 10 ms during synthesis with the loaded model resident in the single worker process; short peaks can be missed. The top-level `RUSAGE_SELF` high-water (654,655,488 bytes) includes loading. The per-sample figures drift up ~6 MB across the run (allocator growth observed, not corrected).
- **Licence is non-commercial.** CC-BY-NC-4.0; recorded, not a blocker, and it prevents assuming commercial deployability of this checkpoint or its outputs.
- **Fallback counted in the gate, not downloaded in build 4.** The 3 GB gate includes the 5 `facebook/mms-tts-vie` files (145,274,419 bytes) to bound the worst case, and the 103-package CPU runtime. It is a pre-run HEAD size check, not a network-byte meter. Scoring models are counted in the scoring card, not here.
- **Output rate differs from the other arms.** MMS-vie writes 16 kHz WAVs; Kanti and Kokoro write 24 kHz and Sano 24 kHz. Durations and RTF are internally consistent but cross-arm duration comparisons need that caveat.
- **No IPA probe.** The manifest records `ipa_probe.status: not_supported` (character-input VITS model, no documented IPA/phoneme-ID API); none was attempted.
- **Seeds recorded, not proven independent.** `torch.manual_seed(seed)` is applied before each synthesis and the three seeds produced three distinct WAV SHA-256 values per stimulus; the seed effect is assumed through VITS stochastic duration/noise sampling, not demonstrated.
- **Report clips are seed 11 only.** All three seeds are in the S3 raw archive (36 WAVs). No spectrogram PNGs were generated for this arm and Immich was not used; no audio goes to Immich.
- **Small decisions made.** Primary path calls coqui-tts `Vits.load_fairseq_checkpoint` directly on the pinned checkpoint directory (no Transformers conversion), with `FairseqVocab` using the first vocab entry (`ụ`, index 0) as blank and space (index 84) as pad; every stimulus is NFC-normalized and diacritics are preserved; `not_found_characters` is checked per sample so an OOV character would fail rather than be dropped (none did); a documented fallback to `facebook/mms-tts-vie` exists in the runner and is included in the gate, but it was **not** used in the published run.
