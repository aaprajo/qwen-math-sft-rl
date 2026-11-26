# Results: SFT vs RL vs SFT → RL on Qwen3 0.6B (MATH-500)

Design: `../RUN_PLAN.md`. Specs: `specs/`. Large outputs (`*.jsonl`, `*.pth`, `*.csv`) are git-ignored;
paths below point to them on this machine.

## Results

| Arm | MATH-500 acc | Author's ref | Avg answer length | Train time | Peak memory |
|---|---|---|---|---|---|
| 0. Base | | 15.2% | | – | |
| A. SFT | 50.0% (first 100; 500 in Phase 9) | 45.0% | 2,008 tokens (34% cut off) | 208 min (1 epoch, 5,733 steps) | 7.33 GB |
| B. RL only | 46.0% (49.0% on first 100) | – | 610 tokens (8.4% cut off) | 25.3 min (50 steps, 4×512) | 8.30 GB |
| C. SFT → RL | 43.0% (53.0% on first 100) | – | 1,447 tokens (16.4% cut off) | 208 min SFT + 34.0 min RL (50 steps, 4×384) | 9.52 GB |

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
| 2026-11-24 | 5 / Arm A | `RUN_MPS_GRAD_CKPT=1 RUN_MPS_PAD_TO=128 RUN_MPS_MEMLOG=... caffeinate -i ... run_mps.py distill.py` (same flags) | checkpointing + length bucketing to multiples of 128 (same logits/gradients: `experiment/test_run_mps.py`) | `experiment/train/armA-sft{.log,-memtrace.csv,-metrics.csv}` | **Killed at step 2,500/5,733** with flat memory (driver ≈17 GB) and no error, most likely when its session closed; no checkpoint (`distill.py` saves only at the end). Val loss 0.451 → 0.334 by step 2,500 |
| 2026-11-24 | 5 / Arm A (**dev**) | `RUN_MPS_GRAD_CKPT=1 RUN_MPS_PAD_TO=128 nohup caffeinate -i ... run_mps.py distill.py` (full-run flags + `--dataset_size 900 --log_every 50`) | ~15 min dev checkpoint to dry-run Phases 6–9 end to end; **not a result**. The full epoch (killed at step 2,500/5,733 with flat memory, likely when the session closed, no checkpoint) reruns detached overnight | `experiment/train/armA-dev900{.log,-memtrace.csv}` | OK: 647 steps in 22.7 min, peak tensor 7.20 GB, driver 22.46 GB; val loss 0.466 → 0.362 (step 600) |
| 2026-11-24 | 6–9 dry run (**dev**) | `caffeinate -i experiment/dryrun.sh <pid>` | 20 MATH-500 problems per eval; RL 50 steps; Phase 5 env vars | `experiment/train/dryrun.log`, `experiment/evals/*-dev*-20.*`, `experiment/train/arm{B,C}-dev*` | Pipeline works end to end, 20:39–22:29. **Arm B fits RUN_PLAN's 4×512** with the fixes (peak driver 23.6 GB, ~30 s/step, 50 steps 25 min). **Arm C 4×512 was SIGKILLed (exit 137) before step 1**; 4×384 fits (driver 23.2 GB, 50 steps 26 min). Dev accuracies (n=20, noise ±11 pts): base 15%, A-dev 45% (1,349 tok, 25% cut off), B-dev 40% (540 tok), C-dev 35% (1,477 tok, 25% cut off). SFT-model evals take ~18–20 min per 20 problems at 4096 tokens, so 500 problems ≈ 7–8 h each |
| 2026-11-24 → 25 | 5 / Arm A | `RUN_MPS_GRAD_CKPT=1 RUN_MPS_PAD_TO=128 RUN_MPS_MEMLOG=... nohup caffeinate -i /usr/bin/time -l uv run ../../experiment/run_mps.py distill.py --data_path qwen3-235b-a22b-math-train.json --validation_size 25 --epochs 1 --lr 1e-5 --max_seq_len 2048 --use_think_tokens --grad_clip 1.0 --log_every 50` (started by a detached launcher when the dry run exited) | full epoch, RUN_PLAN flags; 5,758 of 12,000 rows fit 2,048 tokens (5,733 train / 25 val) | `experiment/train/armA-sft-epoch1.pth` (moved from `checkpoints/distill/qwen3-0.6B-distill-step05733-epoch1.pth`), `experiment/train/armA-sft-run2{.log,-memtrace.csv,-metrics.csv}` | **OK**, 22:29 → 01:58: training 208.3 min (209.1 min wall); val loss 0.451 → 0.326, final train loss 0.360; peak tensor 7.33 GB, peak driver 24.44 GB, 0 swaps. Step-50 losses match the killed run exactly (deterministic). Dev checkpoints from the dry run deleted to free disk (disk had hit 0 GB from swap during the Arm C 4×512 check) |
| 2026-11-25 | 6 / Arm A | `RUN_MPS_GRAD_CKPT=1 RUN_MPS_PAD_TO=128 nohup caffeinate -i experiment/eval_arm.sh armA-sft-100 reasoning 100 4096 experiment/train/armA-sft-epoch1.pth` | first 100 problems, `max_new_tokens` 4096 | `experiment/evals/armA-sft-100.{jsonl,log}` | **50.0% (50/100)**, avg 2,008 tokens, **34% cut off** at 4,096; eval 134.4 min (≈1.3 min/problem); peak tensor 2.47 GB, driver 25.07 GB |
| 2026-11-25 | 6 / Arm A | same, `armA-sft-500` (chained after the 100 run) | all 500 problems | `experiment/evals/armA-sft-500-killed125.{jsonl,log}` | **Killed by a signal at problem 126** after 180 min (10:54 → 13:55), no error; same pattern as the killed Phase 5 run. Partial: 48.8% on 125, 2,106 tokens, 36.8% cut off. First 100 records identical to `armA-sft-100` (100/100 `generated_text`), so the eval is deterministic. Relaunched in its own session (`perl -MPOSIX=setsid`), `experiment/evals/armA-sft-500-launcher.log` |
| 2026-11-25 | 6 / Arm A | `armA-sft-500` relaunched with `perl -MPOSIX=setsid` at 19:05 | all 500 | – | **Stopped at problem 3 by choice** (user: SFT's gain over base is shown, move on to RL); 500-problem SFT eval deferred to Phase 9. Phase 6 closed on the 100-problem result: 50.0% vs base 18.0% on the same problems |
| 2026-11-25 | 7 / Arm B | `experiment/phase7.sh` (detached, own session): `RUN_MPS_GRAD_CKPT=1 RUN_MPS_PAD_TO=128 run_mps.py rlvr_grpo_original_no_kl.py --steps 50 --num_rollouts 4 --max_new_tokens 512 --show_eta` | RUN_PLAN's 4×512, 50 steps, seed 42 | `experiment/train/armB-rl{.log,-memtrace.csv,-logs/,-step50.pth}` | **OK**, 19:07 → 19:33: 25.3 min (≈30 s/step); peak tensor 8.30 GB, driver 23.55 GB. Mean reward per 10 steps 0.18 → 0.53 → 0.68 → 0.80 → 0.60; rollout length 251 → 335 tokens |
| 2026-11-25 | 7 / Arm B | `experiment/eval_arm.sh armB-rl-100 base 100 2048 experiment/train/armB-rl-step50.pth` | first 100 problems | `experiment/evals/armB-rl-100.{jsonl,log}` | **49.0% (49/100)**, avg 540 tokens, 7% cut off at 2,048; eval 21.2 min; peak tensor 1.75 GB. Same 100 problems: base 18.0%, SFT 50.0% |
| 2026-11-25 | 7 / Arm B | `experiment/eval_arm.sh armB-rl-500 base 500 2048 experiment/train/armB-rl-step50.pth` | all 500 | `experiment/evals/armB-rl-500.{jsonl,log}` | **46.0% (230/500)**, avg 610 tokens, 8.4% cut off at 2,048; eval 123.1 min; peak tensor 1.77 GB. First 100 records identical to `armB-rl-100` (100/100). Author's base 15.2% on 500 → +30.8 pts from 50 GRPO steps |
| 2026-11-25 → 26 | 8 / Arm C | `experiment/phase8.sh` (detached, own session): `RUN_MPS_GRAD_CKPT=1 RUN_MPS_PAD_TO=128 run_mps.py 7_6_plus_format_reward.py --steps 50 --num_rollouts 4 --max_new_tokens 384 --checkpoint_path experiment/train/armA-sft-epoch1.pth --show_eta` | 4×384 (dry-run memory check), defaults: `--kl_coeff 0.0`, `--clip_eps 10`, format weight 1.0, `--inner_epochs 1`, seed 42 | `experiment/train/armC-sft-rl{.log,-memtrace.csv,-logs/,-step50.pth}` | **OK**, 23:16 → 23:50: 34.0 min; peak tensor 9.52 GB, driver 22.51 GB. Per 10 steps: correctness 0.25 → 0.42 → 0.47 → 0.62 → 0.47, format 0.30 → 0.70 (steps 31–40) → 0.55; rollouts 359–377 tokens (most hit 384; steps 1–2 all cut off, reward 0). Policy ratio 1.00 every step (inner_epochs 1, so the clipped loss equals Arm B's) |
| 2026-11-26 | 8 / Arm C | `experiment/eval_arm.sh armC-sft-rl-100 reasoning 100 4096 experiment/train/armC-sft-rl-step50.pth` | first 100 problems | `experiment/evals/armC-sft-rl-100.{jsonl,log}` | **53.0% (53/100)**, avg 1,285 tokens, **13% cut off** (A: 34%); eval 77.7 min. Same 100 problems: base 18%, A 50%, B 49%. A vs C per problem: both 41, only A 9, only C 12; 67 solved by at least one of A, B, C |
| 2026-11-26 | 8 / Arm C | `armC-sft-rl-500` (chained in `phase8.sh`) | all 500 | `experiment/evals/armC-sft-rl-500-killed195.{jsonl,log}` | **SIGKILLed (exit 137) at problem 196 after 10,797 s**, the same ~3 h wall-time mark as the Phase 6 eval (10,819 s), despite its own session; every run under 3 h finished. Partial: 49.2% on 195, 1,488 tokens, 18.5% cut off; first 100 identical to `armC-sft-rl-100`. Remaining 305 problems run in chunks under 3 h: `experiment/eval_chunks.sh` + `experiment/eval_range.py` (same model loading and `evaluate_math500_stream`, on `math_data[start:end]`; verified identical records on problems 1–2) |
| 2026-11-26 | 8 / Arm C | `experiment/eval_chunks.sh armC-sft-rl-500 reasoning 4096 experiment/train/armC-sft-rl-step50.pth experiment/evals/armC-sft-rl-500-killed195.jsonl 195 300 400 500` | problems 196–500 in 3 chunks (04:13 → 08:24, ≈83 min each), merged with the 195 | `experiment/evals/armC-sft-rl-500{.jsonl,-chunk*.{jsonl,log},-chunks.log}` | **43.0% (215/500)**, avg 1,447 tokens, 16.4% cut off at 4,096; indices 1–500 complete. First 100: 53%, problems 101–500: 40.5% (B: 45.3%). vs B on 500 (46.0%): both right 169, only B 61, only C 46 (McNemar χ² ≈ 2.1, p ≈ 0.15: not significant). By MATH level, B / C: L1 84/79%, L2 70/73%, L3 60/49%, L4 37/34%, L5 16/16% |
