# Phase 8: SFT → RL (Arm C) — Plan

1. Preflight
   1. No other GPU job; ≥ 6 GB disk free; `ch07/.../checkpoints/` and `logs/` empty.
   2. `uv run 7_6_plus_format_reward.py --help` reviewed; defaults kept (see requirements).
2. Train and evaluate in one detached job
   1. `nohup perl -MPOSIX=setsid -e 'setsid() or die; exec @ARGV' caffeinate -i experiment/phase8.sh > experiment/train/armC-sft-rl-phase8.log 2>&1 < /dev/null &`
   2. `phase8.sh`: `run_mps.py 7_6_plus_format_reward.py --steps 50 --num_rollouts 4 --max_new_tokens 384
      --checkpoint_path experiment/train/armA-sft-epoch1.pth --show_eta` (env `RUN_MPS_GRAD_CKPT=1 RUN_MPS_PAD_TO=128`),
      move the step-50 checkpoint and logs, then `eval_arm.sh armC-sft-rl-100 reasoning 100 4096 ...` and `... 500 ...`.
3. Log
   1. Training: time, memory, reward and format reward per 10 steps, rollout length, cut-off rollouts.
   2. Evals: fill Arm C's row; compare the first 100 with A and B.
4. Close: check the Phase 8 boxes, commit on `phase-8-sft-to-rl`, merge, delete the branch.
