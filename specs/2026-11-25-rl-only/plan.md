# Phase 7: RL Only (Arm B) — Plan

1. Preflight
   1. No other GPU job (`pgrep -fl "evaluate_math500|distill.py|grpo"`); ≥ 6 GB disk free.
   2. `ch06/02_rlvr_grpo_scripts_intro/checkpoints/` empty; `git status` clean for `ch06/`.
2. Train and evaluate in one detached job
   1. `nohup perl -MPOSIX=setsid -e 'setsid() or die; exec @ARGV' caffeinate -i experiment/phase7.sh > experiment/train/armB-rl-phase7.log 2>&1 < /dev/null &`
   2. `phase7.sh`: train (`run_mps.py rlvr_grpo_original_no_kl.py --steps 50 --num_rollouts 4 --max_new_tokens 512 --show_eta`,
      env `RUN_MPS_GRAD_CKPT=1 RUN_MPS_PAD_TO=128 RUN_MPS_MEMLOG`), move the step-50 checkpoint, save and restore logs,
      then `eval_arm.sh armB-rl-100 base 100 2048 ...` and `eval_arm.sh armB-rl-500 base 500 2048 ...`.
3. Log
   1. Training: time, peak memory, reward at steps 1–10 vs 41–50, response length; results.md run log.
   2. Evals: 100 and 500 summaries; fill Arm B's row; compare the first 100 with base and SFT.
4. Close: check the Phase 7 boxes, commit on `phase-7-rl-only`, merge, delete the branch.
