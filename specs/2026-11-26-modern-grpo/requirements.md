# Phase 10: Modern GRPO from the Base Model (Arm B2) — Requirements

## Scope
**In**
- 50 steps of the book's `ch07/03_rlvr_grpo_scripts_advanced/7_7_improvements/olmo3_style.py` from the
  base model (base tokenizer, plain prompt, correctness-only reward), as Arm B but with the Olmo 3 /
  DAPO / Dr. GRPO changes.
- Evaluate the step-50 checkpoint on all 500 MATH-500 problems (`armB2-500`, base, 2,048 tokens);
  compare with Arm B overall, per problem (McNemar) and by MATH level.
- Log settings, time, memory, reward, response length, policy ratio in `experiment/results.md`.

**Out**
- Arms C2 and B-random (later candidates). Phase 9's evals. Editing book code.

## What the script changes vs Arm B (read from the code)
1. Zero-gradient filtering: a group whose rewards are all equal gives no update.
2. Active sampling: such a group is replaced by the next problem (`math_data[(step + attempt)]`),
   up to 8 tries (fixed in code, not a CLI flag). Problems can therefore repeat across steps.
3. Token-level loss: the clipped objective is averaged over all answer tokens of the group
   (Arm B: sum of log-probs per answer, averaged over answers).
4. No KL (default `--kl_coeff 0.0`), as Arm B.
5. Clip-higher: ratio clipped to [1 − 0.2, 1 + 10].
6. Truncated importance sampling: ratio capped at 1 + 10.
7. No standard-deviation normalization: advantage = reward − group mean.
8. `--inner_epochs 2`: a frozen "old model" copy is made each step; each inner epoch **samples a new
   group** from it and updates the live model, so ratio ≠ 1 in the second epoch and clipping is active.
   Each step therefore costs at least 2 rollout groups (more with active-sampling retries).

## Decisions
- **4 rollouts** (script default 8; 8 does not fit in 24 GB) and **512 tokens** to match Arm B; fall
  back to 384 if the 5-step check runs out of memory or swaps heavily (the old-model copy is the same
  as Arm C's, which needed 384 for the longer SFT answers; base answers are short, so 512 may fit).
- **All other defaults kept** (clip 0.2/10, 2 inner epochs, no KL, lr 1e-5, seed 42, temperature 0.8,
  top-p 0.9), so B2 is "the book's modern recipe" rather than a tuned one.
- **Same 50-step budget as Arm B.** B2 uses more rollouts and problems per step; logged, not hidden.
- **3-hour kill:** a process is killed at ~3 h of wall time. If the 5-step check projects more than
  ~2.5 h for 50 steps, stop and decide (fewer steps, or 384 tokens) before the full run; training
  cannot be split, because restarting loses the optimizer state and restarts the problem order.
- **Env:** `RUN_MPS_GRAD_CKPT=1 RUN_MPS_PAD_TO=128`, detached in its own session.
- **Outputs:** logs and the step-50 checkpoint moved to `experiment/train/armB2-*`; the script's
  `logs/` and `checkpoints/` folders under `7_7_improvements/` are untracked and emptied after.

## Context
- `specs/mission.md`, `specs/tech-stack.md` (GRPO memory, 3-hour kill, run detachment).
- Arm B: 46.0% on 500, 25 min, 27/50 zero-signal steps (`experiment/results.md`).
- Research notes, 2026-11-26: DAPO (2503.14476), Dr. GRPO (2503.20783), Olmo 3 (2512.13961).

## Amendment (2026-11-26, after attempt 1)
- **5-step segments, one process each** (`experiment/b2_segment.py`, driven by
  `experiment/phase10_segments.sh`). Attempt 1 ran as one process: MPS memory grew from 21 GB to 26 GB
  by step 8 (the per-shape leak; retries and two groups per step mean many more shapes than Arm B),
  the Mac swapped until the disk was full, and the job was killed at step 25 after 92 min. Its steps
  averaged 214 s, so a 50-step process would also have reached the 3-hour kill.
- **Same training otherwise:** the book's `train_rlvr_grpo` with the script's defaults; the segment
  gets `math_data[start:]`, so global step k still uses training problem k (plus the next ones on
  retries); weights and AdamW state carry over. Only the random stream differs (seed 42 + start).
  Verified: step 1 reproduces attempt 1's step 1 exactly; a 1-step resume restores AdamW state.
- **Extra safety:** MPS cache freed after every sampled group; `PYTORCH_MPS_HIGH_WATERMARK_RATIO=1.3`
  (about 23 GB) so a runaway segment fails with an out-of-memory error instead of swapping the
  disk full. A failed segment is retried once from the previous segment's state.
- **Eval in two chunks** (`eval_chunks.sh … - 0 250 500`): Arm B's 500 run took 123 min, and B2 may
  write longer answers.
