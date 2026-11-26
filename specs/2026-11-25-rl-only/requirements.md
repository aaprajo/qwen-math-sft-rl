# Phase 7: RL Only (Arm B) — Requirements

## Scope
**In**
- 50 GRPO steps from the base model with the book's
  `ch06/02_rlvr_grpo_scripts_intro/rlvr_grpo_original_no_kl.py` (RLVR, no KL, base tokenizer).
- Evaluate the step-50 checkpoint on MATH-500 with `experiment/eval_arm.sh`: first 100 problems
  (`armB-rl-100`, same problems as `arm0-base-100` and `armA-sft-100`), then all 500 (`armB-rl-500`).
- Log train time, peak memory, reward curve and eval numbers in `experiment/results.md`.

**Out**
- Arm C (Phase 8), the base and SFT 500-problem evals (Phase 9), tuning GRPO.

## Decisions
- **4 rollouts × 512 tokens, 50 steps, seed 42** (script default): RUN_PLAN's setting. The dry run
  (2026-11-24) ran exactly this with `RUN_MPS_GRAD_CKPT=1 RUN_MPS_PAD_TO=128`: driver peak 23.6 GB,
  ~30 s/step, 25 min. So the roadmap's 10-step memory check is already done; fall back to 4×256 only
  if the run OOMs.
- **50 steps**: basic GRPO is unstable past ~50 steps (RUN_PLAN).
- **Eval at 2,048 tokens, base tokenizer**, as for the base model, so B is compared with 0 directly.
- **One chained job in its own session** (`experiment/phase7.sh` under `perl -MPOSIX=setsid` +
  `caffeinate -i`): `nohup` alone did not protect two earlier runs (`specs/tech-stack.md`).
- **Checkpoints**: keep the step-50 copy as `experiment/train/armB-rl-step50.pth`; delete the
  duplicate final copy (disk headroom ~10 GB).
- **Tracked logs**: copy `ch06/.../logs/` to `experiment/train/armB-rl-logs/`, then `git checkout --` it.

## Context
- `specs/mission.md`, `specs/tech-stack.md` (GRPO memory on MPS, disk headroom, ch06 log appends).
- Dry-run Arm B (dev eval on 20 problems): 40%, 540 tokens, 5% cut off; ~4 min per 20 problems.
- Base on the first 100: 18.0%; SFT on the first 100: 50.0%.
