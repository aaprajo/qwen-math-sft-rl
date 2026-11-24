# Results: SFT vs RL vs SFT → RL on Qwen3 0.6B (MATH-500)

Design: `../RUN_PLAN.md`. Specs: `specs/`. Large outputs (`*.jsonl`, `*.pth`, `*.csv`) are git-ignored;
paths below point to them on this machine.

## Results

| Arm | MATH-500 acc | Author's ref | Avg answer length | Train time | Peak memory |
|---|---|---|---|---|---|
| 0. Base | | 15.2% | | – | |
| A. SFT | | 45.0% | | | |
| B. RL only | | – | | | |
| C. SFT → RL | | – | | | |

## How numbers are measured

- Accuracy, average answer length and cut-off rate: `uv run experiment/summarize_eval.py <jsonl> --which_model <base|reasoning> --max_new_tokens <N> --log <log>`.
- Every run: `/usr/bin/time -l uv run <script> ... > experiment/<evals|train>/<name>.log 2>&1`.
- Eval time: the script's `Total time` (excludes downloads). Train time: `real` from `/usr/bin/time`.
- Peak memory: **peak tensor memory** printed by `experiment/run_mps.py` (samples
  `torch.mps.current_allocated_memory()` every 0.25 s). Max RSS from `/usr/bin/time -l` is useless on MPS
  (3.4 GB while MPS held 23 GB); `torch.mps.driver_allocated_memory()` overstates it (includes allocator reservations).
- Training runs go through `uv run ../../experiment/run_mps.py <script> ...` from the script's directory, with
  `RUN_MPS_GRAD_CKPT=1 RUN_MPS_PAD_TO=128` (see `specs/tech-stack.md`, Gaps).
- The ch06 script appends to tracked author logs in `ch06/02_rlvr_grpo_scripts_intro/logs/`: move ours to
  `experiment/train/` after each run and `git checkout --` that folder.

## Environment

| Item | Value |
|---|---|
| Machine | Mac16,11, Apple M4 Pro, 24 GB unified memory |
| macOS | 26.6.2 |
| Python | 3.13.13 (`.python-version`, via uv) |
| PyTorch | 2.10.0, `mps` available |
| Repo commit | `9e7d92b` (book code unchanged) |
| Dependencies | `uv sync --group dev` from `uv.lock` (lock unchanged) |

## Run log

| Date | Phase / Arm | Command | Settings | Outputs | Notes |
|---|---|---|---|---|---|
| 2026-11-24 | 1 / setup | `uv sync --group dev` | Python 3.13 | `.venv/` | OK; `uv.lock` unchanged |
| 2026-11-24 | 1 / setup | `uv run python -c "import torch; print(torch.backends.mps.is_available())"` | – | – | `True`; `get_device()` → `mps` |
| 2026-11-24 | 1 / setup | `SKIP_EXPENSIVE=1 RUN_REAL_DOWNLOAD_TESTS=0 uv run pytest tests/test_ch03.py` | – | – | 15 passed, 3 skipped, 8.0 s |
| 2026-11-24 | 2 / Arm 0 | `cd ch03/02_math500-verifier-scripts && /usr/bin/time -l uv run evaluate_math500.py --dataset_size 100 --which_model base` | 100 problems, `max_new_tokens` 2048 | `experiment/evals/arm0-base-100.{jsonl,log}` | 18.0% (18/100), avg 87.1 tokens, 1% cut off; eval 3.7 min (7.0 min incl. 1.4 GB weight download); max RSS 3.10 GB |
| 2026-11-24 | 4 / Arm B | `rlvr_grpo_original_no_kl.py --steps 10 --num_rollouts 4 --max_new_tokens 512 --show_eta` | plain | `experiment/train/armB-smoke10-oom.*` | **MPS OOM at step 9** (23.2 GiB allocated); 8 steps done |
| 2026-11-24 | 4 / Arm B | same, via `experiment/run_mps.py` (empty_cache after each step) | 4×512 | `experiment/train/armB-smoke10-oom2.*` | **OOM again at step 9**; peak tensor 22.8 GB, so real demand, not fragmentation |
| 2026-11-24 | 4 / Arm B | `run_mps.py rlvr_grpo_original_no_kl.py --steps 10 --num_rollouts 4 --max_new_tokens 256 --show_eta` | 4×256 (**deviation** from RUN_PLAN's 4×512) | `experiment/train/armB-smoke10{.log,-metrics.csv,.pth}` | OK: 57.7 s total (≈4–6 s/step), peak tensor 12.45 GB, 0 swaps; projected 50 steps ≈ 5 min |
| 2026-11-24 | 5 / Arm A | `run_mps.py distill.py --data_path qwen3-235b-a22b-math-train.json --dataset_size 100 --validation_size 25 --epochs 1 --lr 1e-5 --max_seq_len 2048 --use_think_tokens --grad_clip 1.0 --log_every 25` | timing run, 100 rows | `experiment/train/armA-timing100{.log,-metrics.csv,.pth}` | OK: 25 of 100 filtered (>2048 tokens); 50 steps + 2 val passes in 1.77 min; peak tensor 15.76 GB; 0 swaps; val loss 0.416 → 0.383. Projects ≈9,000 steps, ≈4.5–5 h for the full epoch |
| 2026-11-24 | 5 / Arm A | full run, same flags without `--dataset_size`, `--log_every 50` | full epoch | `experiment/train/armA-sft-oom{.log,-metrics.csv}` | **MPS OOM after ~2 min** (≈step 60–100): tensors 14.5 GiB but "other allocations" 15.6 GiB (allocator cache across varying sequence lengths) |
| 2026-11-24 | 5 / Arm A | `PYTORCH_MPS_LOW_WATERMARK_RATIO=1.0 caffeinate -i ... run_mps.py distill.py` (same flags) | full epoch; allocator frees cache earlier | `experiment/train/armA-sft-oom2{.log,-metrics.csv}` | **Same OOM, same 560 MiB request**: the watermark did not help. Cause: un-fused attention keeps 28 layers of T×T scores for backward; the fixed shuffle (seed 42) hits a ~1,930-token example early. 5,758 of 12,000 rows survive `--max_seq_len 2048` (5,733 train / 25 val) |
| 2026-11-24 | 5 / Arm A | `RUN_MPS_GRAD_CKPT=1 caffeinate -i ... run_mps.py distill.py` (same flags) | gradient checkpointing per block (identical gradients: `experiment/test_run_mps.py`) | `experiment/train/armA-sft-oom3{.log,-metrics.csv}` | **OOM again between steps 50 and 100**: tensors only 7.15 GiB, other allocations 22.9 GiB |
| 2026-11-24 | 5 / Arm A | same + `RUN_MPS_MEMLOG` trace | diagnosis | `experiment/train/armA-sft-oom4-memtrace.{csv,log}` | **MPS per-shape leak**: driver memory +0.3 GB/step (7.2 → 29.8 GB by step 75) while tensors stay ≈6 GB; `empty_cache()` frees nothing. Repro (4-layer model, 40 steps): fixed length 6.1 GB flat, varying length 7.9 → 21.1 GB |
| 2026-11-24 | 5 / Arm A | `RUN_MPS_GRAD_CKPT=1 RUN_MPS_PAD_TO=128 RUN_MPS_MEMLOG=... caffeinate -i ... run_mps.py distill.py` (same flags) | checkpointing + length bucketing to multiples of 128 (same logits/gradients: `experiment/test_run_mps.py`) | `experiment/train/armA-sft{.log,-memtrace.csv}` | running |
