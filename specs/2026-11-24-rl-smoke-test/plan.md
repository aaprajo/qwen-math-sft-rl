# Phase 4: RL Smoke Test — Plan

1. Prepare: `rm ch06/02_rlvr_grpo_scripts_intro/logs/rlvr_grpo_original_no_kl_metrics.{csv,txt}`.
2. Run, from `ch06/02_rlvr_grpo_scripts_intro`:
   `/usr/bin/time -l uv run rlvr_grpo_original_no_kl.py --steps 10 --num_rollouts 4 --max_new_tokens 512 --show_eta > ../../experiment/train/armB-smoke10.log 2>&1`
3. Collect: move the new metrics files and the checkpoint into `experiment/train/`; `git checkout -- ch06/02_rlvr_grpo_scripts_intro/logs`.
4. Measure: seconds per step from the metrics CSV, max RSS from the log; project 50 steps.
5. Log in `experiment/results.md`; check the Phase 4 boxes; commit.
