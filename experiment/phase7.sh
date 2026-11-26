#!/usr/bin/env bash
# Phase 7 (Arm B): 50 GRPO steps from the base model, then MATH-500 evals (100, then 500).
# Run from the repository root, detached (see specs/2026-11-25-rl-only/plan.md).
set -uo pipefail
root=$(pwd); train="$root/experiment/train"
dir=ch06/02_rlvr_grpo_scripts_intro; script=rlvr_grpo_original_no_kl.py
export RUN_MPS_GRAD_CKPT=1 RUN_MPS_PAD_TO=128 RUN_MPS_MEMLOG="$train/armB-rl-memtrace.csv"
say() { echo "[phase7 $(date +%H:%M:%S)] $*"; }

say "train start"
( cd "$root/$dir" && /usr/bin/time -l uv run "$root/experiment/run_mps.py" "$script" \
    --steps 50 --num_rollouts 4 --max_new_tokens 512 --show_eta ) > "$train/armB-rl.log" 2>&1
rc=$?; say "train exit $rc"
unset RUN_MPS_MEMLOG
mkdir -p "$train/armB-rl-logs"; cp -R "$root/$dir/logs/." "$train/armB-rl-logs/"
git -C "$root" checkout -- "$dir/logs"
ck="$root/$dir/checkpoints/${script%.py}"
[[ -f "$ck/qwen3-0.6B-rlvr-grpo-step00050.pth" ]] || { say "no step-50 checkpoint"; exit 1; }
mv "$ck/qwen3-0.6B-rlvr-grpo-step00050.pth" "$train/armB-rl-step50.pth"
rm -f "$ck"/*.pth
grep -E "\[run_mps\] Peak|out of memory" "$train/armB-rl.log"

for n in 100 500; do
  say "eval armB-rl-$n start"
  experiment/eval_arm.sh "armB-rl-$n" base "$n" 2048 experiment/train/armB-rl-step50.pth
  say "eval armB-rl-$n exit $?"
done
say "done"
