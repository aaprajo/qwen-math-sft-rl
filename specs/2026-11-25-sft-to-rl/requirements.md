# Phase 8: SFT → RL (Arm C) — Requirements

## Scope
**In**
- 50 GRPO steps with a format reward, starting from the Arm A checkpoint
  `experiment/train/armA-sft-epoch1.pth`, using the book's
  `ch07/03_rlvr_grpo_scripts_advanced/7_6_plus_format_reward.py` (reasoning tokenizer).
- Evaluate the step-50 checkpoint with `experiment/eval_arm.sh`: first 100 problems (`armC-sft-rl-100`,
  same as the other arms' 100-problem runs), then all 500 (`armC-sft-rl-500`), 4,096 new tokens.
- Log train time, peak memory, reward and format-reward curves, eval numbers in `experiment/results.md`.

**Out**
- The base and SFT 500-problem evals and the conclusion (Phase 9); tuning GRPO.

## Decisions
- **4 rollouts × 384 tokens**: the dry run's memory check (2026-11-24) found 4×512 SIGKILLed
  (swap filled the disk) and 4×384 fits (driver 23.2 GB, 50 steps 26 min). 2×512 halves the group
  size, which makes GRPO advantages noisier, so 4×384 is preferred. Trade-off: SFT answers average
  ~2,000 tokens, so many rollouts are cut off at 384; the format reward still pays for the
  `<think>`→`</think>` order. If the reward stays near zero, log it (roadmap).
- **`--kl_coeff 0.0`, `--clip_eps 10.0`, `--format_reward_weight 1.0`, unconditional format reward,
  seed 42** (script defaults). No KL matches Arm B (`rlvr_grpo_original_no_kl.py`), so B and C differ
  only in the starting model, the rollout length and the format reward.
- **50 steps**, as Arm B.
- **Eval at 4,096 tokens, reasoning tokenizer**, as Arm A, so C is compared with A directly.
- **One chained job in its own session** (`experiment/phase8.sh` under `perl -MPOSIX=setsid` +
  `caffeinate -i`). The 500-problem eval may take ~12 h (Arm A: ~1.4 min/problem).
- **Checkpoints**: keep step 50 as `experiment/train/armC-sft-rl-step50.pth`, delete the duplicate final copy.
- **Logs**: `ch07/.../logs/` is not tracked; move our files to `experiment/train/armC-sft-rl-logs/`.

## Context
- `specs/mission.md`, `specs/tech-stack.md` (GRPO memory, disk headroom ~8 GB, run detachment).
- Same first 100 problems: base 18.0%, A 50.0%, B 49.0%. B on 500: 46.0%.
- Dry-run Arm C from the 900-row dev SFT model (20 problems): 35%, 1,477 tokens, 25% cut off.
