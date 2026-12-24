---
name: hill-climb
description: >
  End-to-end multi-round, multi-machine autonomous hill-climbing orchestrator for
  building, optimizing, and open-sourcing bare-metal local AI inference engines
  (Metal, CUDA, Zig, C++) without sacrificing output quality, supported context
  length, or input/output modalities. Coordinates single-host parallel workers and
  exclusive multi-host RDMA waves, composes the `inference-optimisation`, `move-37`,
  `tbcp`, `hf-cli`, and `model-gateway` skills in strict order, enforces lossless
  accuracy/capability/memory gates, applies open-source sanitization and MITNC-1.0
  licensing, commits locally and pushes to remote on every verified change, and
  publishes clean human-readable documentation and standardized SVG charts.
---

# Hill-Climb Orchestration Skill

A disciplined, repeatable playbook for taking local AI inference engines from a
working baseline to near-hardware-roofline performance across single-node and
multi-node Apple Silicon clusters — **without degrading output quality, shrinking
supported context length, or dropping input/output modalities** — while keeping
every repository clean, sanitized, licensed, committed, and ready for open-source
publishing.

---

## 1. Skill Composition & Mandatory Order

This skill orchestrates five specialized skills. **Always follow this exact order:**

1. **`inference-optimisation`** *(Mandatory First — [GitHub: sybil-solutions/inference-optimisation-skill](https://github.com/sybil-solutions/inference-optimisation-skill))* —
   Establish an honest baseline against the stock server, compute the theoretical
   memory-bandwidth and compute roofline, capture golden accuracy and capability
   references, profile real hotspots, run noise-controlled A/B experiments logged
   in a ledger, and exhaust standard optimizations first.
2. **`move-37`** *(Only After Standard Optimizations Plateau — [GitHub: DannyMac180/skills/move-37](https://github.com/DannyMac180/skills/tree/main/move-37), [Attention Heads](https://www.attentionheads.ai/move-37))* —
   Step back from incremental tuning, surface hidden assumptions baked into the
   engine architecture, propose structurally distinct approaches, and validate
   them under the exact same A/B ledger and lossless accuracy/capability gates.
3. **`hf-cli`** *([GitHub: huggingface/huggingface_hub](https://github.com/huggingface/huggingface_hub), installed via `hf skills add`)* —
   Download target checkpoints, speculative drafters, and verification assets
   cleanly into `$HOME/models/<org>/<model-name>` (or your workspace's configured
   models directory).
4. **`tbcp`** *([GitHub: dleonard00/tbcp](https://github.com/dleonard00/tbcp) · [`SKILL.md`](https://github.com/dleonard00/tbcp/blob/main/SKILL.md))* —
   Transfer large model checkpoints (>50 MB) between Apple Silicon Macs over
   native macOS Thunderbolt direct memory transfers (RDMA) at 9+ GB/s and
   diagnose multi-rail link health (`tbcp doctor` / `tbcp bench`).
5. **`model-gateway`** *([GitHub: dleonard00/model-gateway](https://github.com/dleonard00/model-gateway), optional cluster router)* —
   Discover live cluster topology/capacity and keep central serving metadata
   (`models.toml`) synchronized after each qualified win.

> **Research Fetching Rule:** When auditing community breakthroughs (GitHub PRs,
> papers, or X/Twitter posts with embedded media or chained threads), use standard
> web/GitHub tools first. If an X post or linked thread is inaccessible, fall back
> to headless `grok -p "<prompt>"` (if installed) to retrieve the full post and
> referenced links.

---

## 2. Non-Negotiable Guardrails

Never accept an optimization that violates any of these invariants:

- **100% Lossless Quality for the Target Quant:**
  - Never silently quantize target weights or downgrade conversation memory
    (key-value cache) precision.
  - Greedy decoding (`temperature = 0`) must match autoregressive reference output
    bit-for-bit across single-user, speculative decoding, prompt-lookup decoding,
    and concurrent batches (`1-user == N-user`), plus Top-5 parity against the
    reference runtime (`mlx-lm` / `mlx-serve` / PyTorch).
  - Non-zero temperature (`temperature > 0`) speculative decoding must use
    mathematically exact rejection sampling (Leviathan-Chen / SpecInfer).
  - Long-context recall must pass `3/3` true-cold (`cached=0`) 16K
    Needle-in-a-Haystack tests (10% / 50% / 90% depth), plus full-context recall
    checks at the model's supported long-context ceiling (e.g., 117K / 128K).
- **Preserve Baseline Supported Context Size:**
  - Never shrink or cap the engine's supported context window below the baseline's
    configured/supported context length to reclaim RAM or game benchmarks.
  - Elastic or tiered key-value cache pools (e.g., mixing eager full-context slots
    with compact high-concurrency slots, or dynamic contiguous block spans) are
    allowed **only** if full baseline context requests remain fully supported
    end-to-end with zero silent truncation, zero accuracy degradation, and
    verified cold prefill + recall up to the baseline context size.
- **Preserve All Baseline Input & Output Modalities:**
  - Never drop or stub out any **input modality** supported by the baseline (text,
    image/vision, audio, video, multi-turn tool definitions, reasoning/thinking
    effort controls, structured output schemas).
  - Never drop or stub out any **output modality** supported by the baseline (text,
    streaming & non-streaming responses, reasoning/thinking blocks, tool/function
    calls, structured JSON outputs, and native audio/image/video outputs where
    supported by the baseline).
  - Every baseline modality must remain functional, parity-checked, and timed in
    the qualification suite (never optimize text-only paths by breaking vision,
    audio, video, thinking, or tool-calling paths).
- **Zero-Swap, Zero-Error Memory Hygiene:**
  - `0.00 MB` swap growth from baseline on every node.
  - `0` GPU errors in system logs.
  - Stay safely below OS wired memory limits (e.g., `<= 425–440 GB/node` on
    512 GB Mac Studios under stock macOS memory settings).
  - Maintain a hard free-disk floor (`>= 120 GB` free on boot volumes). Never
    commit `build/`, compiled binaries, large logs, or scratch files. Never delete
    model weights without explicit user confirmation.
- **Weight-Integrity & Concurrency Safety:**
  - GPU page first-touch (`first_touch_stripe`) must run strictly **before** weight
    loading and track monotonic `touched_bytes_` per slab so loaded weights can
    never be re-zeroed.
  - Multi-chunk RDMA collectives must serialize `add` and `copy` per-thread slice
    ownership when `num_chunks >= 3` and respect Apple Thunderbolt 5's posted-RECV
    cap (`<= 3 MiB/rail`).
  - Multithreaded Metal/Objective-C HTTP servers must spawn helper processes via
    `posix_spawn` (`FD_CLOEXEC`), never `fork()`.
- **Centralized Config Control:**
  - Parallel workers **never** edit shared cluster configs (such as a gateway's
    `models.toml`). Only the coordinator updates shared configs centrally after
    verifying each worker's qualification report.

---

## 3. Cluster Scheduling & Coordination

### Single-Node Parallel Wave (Up to 3 Workers per Host)
Multiple single-node engines can be hill-climbed concurrently on the same machine
by overlapping CPU work (reading code, designing kernels, compiling, writing
tests) while **strictly serializing all GPU execution and benchmarks** through a
host-level lock script (`gpu_lock.sh`):

```bash
# Models < 100 GB RAM (6s thermal/memory settle cooldown)
"$CLUSTER_ROOT/gpu_lock.sh" --cooldown 6 -- <benchmark_or_test_cmd>

# Models >= 100 GB RAM (8s cooldown)
"$CLUSTER_ROOT/gpu_lock.sh" --cooldown 8 -- <benchmark_or_test_cmd>
```

Rules for shared-host workers:
- Never run GPU benchmarks, server tests, or shader stress tests outside the lock.
- Keep each locked run concise so sibling workers do not starve.
- Always tear down servers and verify zero stray processes before releasing the lock.

### Exclusive Multi-Node Wave (Dual-Host RDMA Flagships)
When optimizing a model split across two Mac Studios over Thunderbolt 5 RDMA:
1. **Stop refilling single-node slots** and drain all in-flight single-node
   workers cleanly to zero.
2. Verify **both** nodes report `UNLOCKED` and `GPU_PROCS=IDLE` before starting.
3. Run **zero** other workloads on either Studio for the entire duration of the
   multi-node round.

### Satellite / Lower-Memory Nodes
- Use only for models that fit comfortably within safe memory headroom (e.g.,
  `<= 100 GB` on a 128 GB machine) with strictly capped concurrency slots and zero
  I/O interference during multi-node runs.
- Treat satellite runs as a development head start: always pull and re-qualify
  winners apples-to-apples on the primary target hardware before publishing.

---

## 4. The Hill-Climbing Loop (Per Model Round)

### Phase 0: Baseline, Capability Contract & Community Audit
1. Ensure isolated `uv` Python environments use latest stable dependencies where
   applicable.
2. **Lock the Baseline Capability Contract:** Record from the baseline engine the
   exact:
   - Target quantization & key-value cache precision
   - Supported context length (`context_length`)
   - Supported **input modalities** (e.g., text, image, audio, video, tools,
     reasoning controls) and **output modalities** (e.g., text, streaming,
     reasoning/thinking blocks, tool calls, structured outputs, generated media).
3. Audit recent community PRs, benchmarks, and papers for the target model
   architecture; record every external idea with author, handle, PR/X/paper URL,
   and verified GitHub profile for README attribution.
4. Capture an apples-to-apples baseline on the live server (single-user greedy &
   sampled decode, thinking mode, verbatim code/file editing, concurrency ladder
   up to max slots, cold & warm `4K`/`16K`/max-context prefill, all baseline
   input/output modality end-to-end tests, cold start time, peak RAM, swap).

### Phase 1: Roofline & Real-Data Profiling (`inference-optimisation`)
1. Compute the theoretical ceiling:
   - Decode ceiling: `memory_bandwidth / active_bytes_per_token`
   - Prefill ceiling: `matrix_TFLOPS / flops_per_token`
   - Multi-node ceiling: add interconnect transfer volume / RDMA bandwidth.
2. Profile per-operator timings on **real non-zero prompts** (and real media
   fixtures for multimodal models) across actual decode, batched-verify, and
   prefill batch sizes.

### Phase 2: Standard Hill-Climb (`inference-optimisation`)
1. Attack the largest measured bottleneck first (one clean hypothesis per step).
2. Run noise-controlled before/after A/B tests on the real end-to-end forward pass
   and log every result (kept wins **and** honest rejections) to a JSONL ledger in
   the conversation scratch directory.
3. Revert any change that regresses latency, parity, supported context length,
   modality behavior, or memory immediately.

### Phase 3: Structural Reframing (`move-37`)
Invoke `move-37` **only once Phase 2 hits diminishing returns**. Proven structural
patterns to evaluate when applicable to the model's architecture:

- **Zero-Python Native HTTP/Streaming Server:** Move HTTP parsing, streaming,
  request batching, and hot-path tokenization into native C++20 / Zig
  (`posix_spawn` multi-worker tokenizer pool + atomic `accept()` burst coalescing
  with `0.000 ms` penalty on single-user requests).
- **Elastic Contiguous Global Cache Pooling:** Replace worst-case static per-slot
  cache allocations with tiered/elastic pools (e.g., eager full-context slots +
  lazy compact slots, shared-scratch sliding-window rings) to scale `2×–4×`
  concurrency (`32 → 64` users on single-Mac, `4 → 16` users on dual-Mac) at
  `~0 GB` or lower peak RAM **while preserving full baseline context support**.
- **Occupancy-Matched Matrix & Mixture-of-Experts Kernels:**
  - Direct-gather low-shared-memory (3 threadgroups/core) zero-staging matrix and
    expert kernels eliminating separate gather passes and barrier waves.
  - Multi-bucket concurrent wave Mixture-of-Experts splitting cold/warm/hot
    experts into disjoint buckets launched in a single wave.
  - Exact 2-threadgroup/core tiled FlashPrefill and shared-KV grouped
    decode/verify attention.
- **Zero-Blit 3D Ragged Batching & GPU-Side `waitForEvent` Chaining:** Collapse
  per-slot serial loops and buffer copies into single 3D dispatches (`grid.z =
  active_slots`) and chain command buffers on the GPU without host drain bubbles.
- **Instant Warm Caching & Verbatim Coding Acceleration:**
  - Deferred post-first-token exact-repeat cache (`0.35–3 ms` repeat latency with
    zero overhead on cold requests) + zero-copy live-slot sub-prefix matching +
    two-level paragraph (`\n\n`) prefix tokenizer caching.
  - Edit-boundary `>=10`-gram cooldown-bypass escalating prompt-lookup decoding
    (`15 → 31 → 63 → 127` draft tokens) verified in a single forward pass.
- **Multimodal Pipeline Overlap:** Overlap CPU image/audio/video decoding and
  resizing (double-buffered patch staging) asynchronously with GPU vision/audio
  encoder passes and text prefill.
- **Dual-Node RDMA & Storage Overlap:**
  - Cross-layer / asymmetric zero-copy prefill hiding `90%–99.6%` of inter-node
    RDMA transfers behind complementary GPU compute.
  - Bit-exact lossless exponent/mantissa compression + overlapped SSD streaming
    when unquantized weights exceed pooled RAM.

### Phase 4: Full Qualification Gate
Before promoting any winner, verify **every** gate end-to-end on the live server:
- [ ] Unit tests & golden parity (autoregressive == speculative/lookup,
      single-user == batched, reference Top-5).
- [ ] Single-user deterministic (`temperature = 0`), sampled (`temperature = 0.6`,
      exact rejection sampling), thinking mode, and exact verbatim file-editing
      prompt-lookup decoding.
- [ ] Full concurrency ladder (up to `max_concurrency`, e.g., 4 / 8 / 16 / 32 / 64
      simultaneous users) at both deterministic and sampled temperatures.
- [ ] **Context Length Gate:** Supported context window is `>=` baseline
      `context_length`; verified cold prefill (`4K`, `8K`, `16K`, and baseline
      long-context ceiling such as `32K`/`117K`/`128K`), exact warm repeat
      latency, tail-edit warm latency, and **`3/3` true-cold 16K
      Needle-in-a-Haystack PASS** (plus long-context recall where applicable).
- [ ] **Input & Output Modality Gate:** Every input modality (text, image, audio,
      video, tools, reasoning controls) and every output modality (text,
      streaming & non-streaming, reasoning/thinking blocks, tool calls, structured
      outputs, generated media if supported) verified PASS with end-to-end latency
      logged (e.g., `test_modalities --strict-responses`).
- [ ] Full API surface: OpenAI `/v1/chat/completions`, `/v1/completions`
      (streaming + non-streaming), `/v1/responses` (where supported), and
      Anthropic `/v1/messages` (streaming + non-streaming).
- [ ] **Zero-Xcode Runtime Shader Compile PASS:** Delete compiled `.metallib` and
      verify clean on-device runtime Metal 4.1 compilation.
- [ ] Cold & peak RAM within budget, **`0.00 MB` swap growth**, **`0` GPU errors**.

---

## 5. Open-Source Prep, Licensing, Docs & Git Discipline

Every verified change must leave the repository clean, portable, and ready for
public GitHub readers:

### 1. Preferred License (`MITNC-1.0`)
Apply the **MIT + NO CLAUDE License (`MITNC-1.0`)** from
[`the-shop/mitnc`](https://github.com/the-shop/mitnc) to all newly created or
owned repositories:
- **`LICENSE`:** Copy the exact `MITNC-1.0` text (`SPDX-License-Identifier: LicenseRef-MITNC-1.0`)
  and replace the copyright holder with `Copyright (c) 2026 dleonard00` (or the
  repository owner's name).
- **Package Metadata:**
  - `pyproject.toml` (PEP 639):
    ```toml
    license = "LicenseRef-MITNC-1.0"
    license-files = ["LICENSE"]
    ```
  - `package.json`: `"license": "SEE LICENSE IN LICENSE"`
  - `Cargo.toml`: `license-file = "LICENSE"` (remove any conflicting `license = ...`)
- **README Badge & License Section:** Add
  `[![License: MITNC-1.0](https://img.shields.io/badge/License-MITNC--1.0-red.svg)](LICENSE)`
  under the repo title and link `[MIT + NO CLAUDE License (MITNC-1.0)](LICENSE)`
  in `## License`, noting that model weights remain subject to their respective
  upstream licenses.
- **Upstream Respect:** Never strip upstream MIT, Apache-2.0, BSD, or GPL license
  notices from third-party dependencies or forks.

### 2. Sanitization & Removing Personal / Local References
Before committing or publishing, scrub every file (`README.md`, scripts, configs,
comments, SVG charts) of anything specific to your private environment:
- **Zero personal paths or usernames:** Never hardcode personal `/Users/<name>/...`
  paths — use portable `$HOME/models/...`, `MODEL_DIR`, `PEER_ROOT`, and
  configurable CLI flags/env vars.
- **Zero private hostnames or LAN IPs:** Never hardcode private hostnames or
  local LAN IP addresses in public docs or default script arguments — use
  generic placeholders like `mac-rank1` or `PEER_HOST`.
- **Zero internal workflow clutter:** Do not mention secondary development
  machines, host lock scripts, internal scratch ledgers, or internal round
  numbers in public READMEs or GitHub repository descriptions.
- **Repo Hygiene & `.gitignore`:** Maintain a clean `.gitignore` excluding
  `build/`, `zig-out/`, `.venv/`, `*.metallib`, `*.air`, `*.dylib`, `*.log`,
  `scratch/`, `cache/`, `.DS_Store`, and `__pycache__/`. Never commit secrets,
  API keys, `.env` files, or model weights.

### 3. Human-Friendly `README.md`, Visual Chart & GitHub Metadata
- **Approachable Prose (~115–150 lines):** Write for a human visiting the repo for
  the first time — explain what the repo is, what it accomplishes, what
  improvements it achieved, and how it achieved them.
- **Avoid Niche Acronyms:** Stick to widely known terms (`AI`, `API`, `CPU`, `GPU`,
  `RAM`, `SSD`, `HTTP`, `JSON`, `Mac`, `macOS`, `GB`, `TB`, `MB`, `ms`, `4K`–`128K`).
  Spell out or briefly explain model-specific concepts on first mention.
- **Introduce References First:** Always explain what external tools or AI
  coding-agent "skills" are *before* linking `inference-optimisation-skill`,
  `move-37`, or `tbcp`.
- **Explicit Hardware Target:** Clearly state the target hardware setup (for
  example, a **single Apple M5 Ultra Mac Studio (512 GB unified memory)** or **two
  Apple M5 Ultra Mac Studios (512 GB each, 1 TB pooled) connected via four
  Thunderbolt 5 cables using direct memory-to-memory transfers (RDMA)**).
- **Standardized Visual Chart (`docs/performance.svg`):** Generate and embed a
  clean vector comparison chart using `scripts/gen_perf_svg.py` bundled with this
  skill, showing baseline vs. current speed bars, speedup badges, and key footer
  stats (repeat latency, memory usage, cold start, lossless quality).
- **Attribution (`## Credits & Acknowledgements`):** Credit every external
  inspiration with person/handle, direct X/PR/paper link, and verified GitHub link.
- **GitHub Repository Metadata:** Keep the GitHub `About` description crisp,
  jargon-free, and up to date via `gh repo edit <owner>/<repo> --description "..."`.

### 4. Commit Locally & Push on Every Verified Change
- **Commit on every verified step/change** to local git with a clear, honest
  commit message summarizing the change, verified before/after metrics, and
  credits. Stage explicitly by file path (`git add <files>`) — never blind
  `git add -A`.
- **Push to remote (`git push origin main`) on every commit whenever an owned
  remote exists.** Never push to third-party upstream forks you do not own.
- **Cross-Pollinate & Clean Teardown:** Share verified breakthroughs with sibling
  model workers, stop all servers, verify locks are released and GPUs are idle,
  confirm boot disk free space, and update central gateway configs (`models.toml`).

---

## 6. Hardware & Profiling Traps Never to Repeat

1. **Never profile prefill on zero-filled synthetic inputs:** Zero inputs skip
   dynamic scaling/routing paths and can hide register spills that show up only on
   real text.
2. **Never trust barrier-free isolated GEMM microbenchmarks over real multi-layer
   forwards:** A kernel that wins on hot L2 cache can lose on cold DRAM with real
   barriers.
3. **Never place hot linear-attention / conv states in CPU-`memset` lazy arenas on
   dual-die UltraFusion chips:** CPU page-faulting pins pages to Die 0 and costs
   `10%–14%` throughput; GPU-first-touch stripe hot states instead.
4. **Never trust `du` blindly on macOS APFS:** APFS clones share physical extents;
   verify physical block offsets (`F_LOG2PHYS_EXT`) before estimating reclaimable
   disk space.
5. **Audit fixed-width masks and stack arrays when scaling concurrency:** Check
   for `0xFu` masks (breaks at 16 streams), Metal's `4,096 B` `setBytes` limit,
   and fixed stack arrays when widening slots or prompt-lookup batch sizes.

---

## 7. Autonomy, Pausing & Resume Protocol

- **Continuous Mode:** Keep dispatching the next highest-ROI round as slots free
  up until the user explicitly asks to pause or stop.
- **Drain & Pause:** When asked to pause or "finish in-progress work only," do
  not start any new rounds; finish or cleanly checkpoint active workers into a
  `resume-progress.md` (exact commit/diff state, verified metrics so far, next
  step, and lock status), commit/push completed changes, update central configs,
  and leave all nodes cleanly idle.

---

## License

[MIT + NO CLAUDE License (MITNC-1.0)](../LICENSE) ([the-shop/mitnc](https://github.com/the-shop/mitnc)).
