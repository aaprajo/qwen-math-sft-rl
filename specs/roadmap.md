# Roadmap

Phases are intentionally small — each should be implementable in one focused session.
Source: `../RUN_PLAN.md`, in its suggested order. Book code stays unchanged; new files go under
`experiment/` (new folder) unless a phase says otherwise.

---

## Phase 1: Environment Setup

**Goal:** A working uv environment that uses the Mac GPU.

- [x] `uv sync` in the repo root
- [x] Confirm `torch.backends.mps.is_available()` prints `True`
- [x] Run `SKIP_EXPENSIVE=1 RUN_REAL_DOWNLOAD_TESTS=0 uv run pytest tests/test_ch03.py` as a smoke test
- [x] Create `experiment/results.md` with the empty results table and a run log (command, date, output files)

---

## Phase 2: Baseline Smoke Test (Arm 0, 100 problems)

**Goal:** Prove the evaluation pipeline works and measure its speed.

- [x] `cd ch03/02_math500-verifier-scripts && uv run evaluate_math500.py --dataset_size 100 --which_model base`
- [x] Move the `.jsonl` to `experiment/evals/arm0-base-100.jsonl`
- [x] Log accuracy and wall time in `experiment/results.md`

---

## Phase 3: Measurement Helpers

**Goal:** One script that turns an eval `.jsonl` (plus its `/usr/bin/time -l` log) into a results-table row, without editing book code.

- [x] `experiment/summarize_eval.py`: accuracy, average answer length (tokens, same tokenizer as the eval), cut-off rate, wall time and max RSS
- [x] Run every later eval and training job under `/usr/bin/time -l ... > experiment/<...>.log 2>&1`
- [x] Check it against the Phase 2 numbers printed by `evaluate_math500.py`

---

## Phase 4: RL Smoke Test (Arm B, 10 steps)

**Goal:** Confirm GRPO runs on the Mac and measure seconds per step.

- [x] `cd ch06/02_rlvr_grpo_scripts_intro && uv run rlvr_grpo_original_no_kl.py --steps 10 --num_rollouts 4 --max_new_tokens 512 --show_eta` → OOM on MPS; done with `experiment/run_mps.py` at `--max_new_tokens 256`
- [x] Note seconds per step and peak memory; project the 50-step time
- [x] Delete or set aside the 10-step checkpoint so it is not confused with the real run

---

## Phase 5: SFT Training (Arm A)

**Goal:** One-epoch distillation checkpoint (the longest job; run overnight).

- [x] Download `qwen3-235b-a22b-math-train.json` from `rasbt/math_distill` into `ch08/04_train_with_distillation/`
- [x] `uv run distill.py --data_path qwen3-235b-a22b-math-train.json --validation_size 25 --epochs 1 --lr 1e-5 --max_seq_len 2048 --use_think_tokens --grad_clip 1.0`
- [x] If too slow or out of memory: `--max_seq_len 1024` or `--dataset_size N`, and log the change → OOM fixed without changing the data: `RUN_MPS_GRAD_CKPT=1 RUN_MPS_PAD_TO=128` via `experiment/run_mps.py` (logged)
- [x] Record the checkpoint path (`checkpoints/distill/...-epoch1.pth`) and train time → `experiment/train/armA-sft-epoch1.pth`, 208 min

---

## Phase 6: SFT Evaluation (Arm A)

**Goal:** Check Arm A against the author's 45.0%.

- [x] `experiment/eval_arm.sh armA-sft-100 reasoning 100 4096 <epoch1 checkpoint>`, then the same with `armA-sft-500 ... 500`
  - Done 2026-11-25: **50.0% on the first 100** (2,008 tokens, 34% cut off). The 500 run was killed at problem 126 (48.8% on 125); a rerun was stopped by the user's choice to move on to RL. The 500-problem SFT eval is deferred to Phase 9 (≈12 h).
- [x] If far below 45.0%, evaluate the reference checkpoint from `rasbt/qwen3-from-scratch-distill-checkpoints` to separate training from eval problems
  - Not needed: 50.0% is above the 40% trigger

---

## Phase 7: RL Only (Arm B, full run)

**Goal:** 50-step GRPO from the base model, evaluated.

- [x] 10-step check of RUN_PLAN's 4×512 with `RUN_MPS_GRAD_CKPT=1 RUN_MPS_PAD_TO=128` (the Phase 5 fixes); fall back to 4×256 if it OOMs
  - Covered by the dry run (4×512 fit, driver 23.6 GB); the full run used 4×512
- [x] `uv run ../../experiment/run_mps.py rlvr_grpo_original_no_kl.py --steps 50 --num_rollouts 4 --max_new_tokens <512|256>` with those env vars; restore `logs/` from git afterwards
- [x] `experiment/eval_arm.sh armB-rl-500 base 500 2048 <step 50 checkpoint>`; log time and memory
  - Done 2026-11-25: **46.0% on 500** (610 tokens, 8.4% cut off), 49.0% on the first 100; training 25.3 min, peak tensor 8.30 GB

---

## Phase 8: SFT → RL (Arm C)

**Goal:** 50-step GRPO with format reward, starting from the Arm A checkpoint.

- [x] Memory check first: 4×512 OOMs on MPS for the base model (Phase 4) and the SFT model answers longer; test 10 steps at 4×512 (with the Phase 5 env vars), then 4×384 and 2×512, pick the setting that fits, and log the trade-off
  - From the dry run: 4×512 SIGKILLed (swap filled the disk), 4×384 fits (driver 22.5 GB in the full run); used 4×384
- [x] `uv run 7_6_plus_format_reward.py --help`; decide on `--kl_coeff` and format-reward settings and log them
  - Kept defaults: `--kl_coeff 0.0` (matches Arm B), `--clip_eps 10`, format weight 1.0, `--inner_epochs 1` (so the clipped loss equals Arm B's)
- [x] `uv run ../../experiment/run_mps.py 7_6_plus_format_reward.py --steps 50 <rollout settings from the memory check> --checkpoint_path <Arm A epoch1>.pth`
- [x] If the reward stays near zero (cut-off rollouts), log it: a longer budget does not fit in 24 GB with this script
  - Not near zero: correctness 0.25 → 0.62 (steps 31–40), format 0.30 → 0.70; most rollouts still hit 384 tokens
- [x] `experiment/eval_arm.sh armC-sft-rl-500 reasoning 500 4096 <step 50 checkpoint>`
  - Done 2026-11-26: **43.0% on 500** (1,447 tokens, 16.4% cut off), 53.0% on the first 100. The full run was killed at 3 h (problem 196); finished with `experiment/eval_chunks.sh`

---

## Phase 9: Final Evaluations and Results

**Goal:** A filled-in results table and an answer to the research question.

- [ ] `experiment/eval_arm.sh arm0-base-500 base 500 2048` and compare with 15.2%
- [ ] `armA-sft-500` (deferred from Phase 6): ~12 h, so run in chunks under 3 h with `experiment/eval_chunks.sh` (pass an empty partial file)
  - **Skipped for now** (user, 2026-11-26): the author's 45.0% on all 500 stands in for Arm A until this runs
- [ ] Collect accuracy, length and cut-off rate for every arm from the `eval_arm.sh` summaries
- [ ] Fill in `experiment/results.md`: accuracy, length, train time, peak memory
- [ ] Write the conclusion: C vs A, C−A vs B−base, and answer length A vs C

---

## Phase 10: Modern GRPO from the Base Model (Arm B2)

**Goal:** Test whether the newer GRPO fixes beat the book's basic GRPO (Arm B, 46.0%) at the same 50-step budget, with no new code: the book's `ch07/03_rlvr_grpo_scripts_advanced/7_7_improvements/olmo3_style.py`.

**Why:** 27 of Arm B's 50 steps had all four rollouts score the same and taught nothing. `olmo3_style.py` adds the Olmo 3 / DAPO / Dr. GRPO fixes: (1) zero-gradient filtering and (2) active sampling (retry the next problem, up to 8 tries, until the group's rewards differ), (3) token-level loss, (4) no KL, (5) clip-higher (ε low 0.2, high 10), (6) truncated importance sampling, (7) no standard-deviation normalization; and 2 inner epochs (each rollout group used for two updates). Same base model, base tokenizer, plain prompt, correctness-only reward as Arm B, so B2 − B isolates the algorithm. See the research notes from 2026-11-26 (DAPO, Dr. GRPO, Olmo 3).

- [x] Read `olmo3_style.py --help` and the code; log the defaults kept and any changed (`--num_rollouts` 8 → 4, `--max_new_tokens` 512 to match Arm B)
- [x] Memory and time check: 5 steps at 4×512 with `RUN_MPS_GRAD_CKPT=1 RUN_MPS_PAD_TO=128` (it keeps an old-model copy like Arm C, which needed 4×384); fall back to 4×384 and log the deviation. Active sampling can cost up to 8 rollout groups per step: estimate the 50-step time, keep each process under ~2.5 h (3-hour kill)
- [x] `run_mps.py olmo3_style.py --steps 50 --num_rollouts 4 --max_new_tokens <512|384>` from the base model, detached in its own session; move logs and the step-50 checkpoint to `experiment/train/armB2-*` (attempt 1 was killed at step 25 by memory growth and swap; attempt 2 runs in 5-step segments via `experiment/phase10_segments.sh`)
- [x] Log per step (retries per step are not logged by the script; dead steps 1 of 50 vs Arm B 27): reward, how many active-sampling retries, zero-gradient steps skipped, problems seen, response length, policy ratio
- [x] `experiment/eval_arm.sh armB2-500 base 500 2048 <step 50 checkpoint>` (~2 h, under the 3-hour limit; run as two chunks with `eval_chunks.sh`); compare with Arm B on all 500 and per problem (McNemar) and by MATH level
- [x] Add Arm B2 to `experiment/results.md` (its own row: same budget in steps, but more rollouts and problems per step)

**Result:** 43.4% on MATH-500 vs Arm B 46.0% (McNemar p = 0.22): no gain at this budget, at 6× the training time. See `experiment/results.md`.

**Later candidates (not scheduled):** C2 (Arm C with DAPO overlong filtering or soft overlong penalty and a conditional or GDPO format reward, needs a script in `experiment/`); B-random (Arm B with random rewards, a spurious-reward control).
