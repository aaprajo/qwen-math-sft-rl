#!/usr/bin/env bash
# Phase 8 (Arm C): 50 GRPO steps with format reward from the Arm A checkpoint, then MATH-500 evals.
# Run from the repository root, detached (see specs/2026-11-25-sft-to-rl/plan.md).
set -uo pipefail
root=$(pwd); train="$root/experiment/train"; name=armC-sft-rl
dir=ch07/03_rlvr_grpo_scripts_advanced; script=7_6_plus_format_reward.py
export RUN_MPS_GRAD_CKPT=1 RUN_MPS_PAD_TO=128 RUN_MPS_MEMLOG="$train/$name-memtrace.csv"
say() { echo "[phase8 $(date +%H:%M:%S)] $*"; }

say "train start"
( cd "$root/$dir" && /usr/bin/time -l uv run "$root/experiment/run_mps.py" "$script" \
    --steps 50 --num_rollouts 4 --max_new_tokens 384 \
    --checkpoint_path "$train/armA-sft-epoch1.pth" --show_eta ) > "$train/$name.log" 2>&1
rc=$?; say "train exit $rc"
unset RUN_MPS_MEMLOG
mkdir -p "$train/$name-logs"; mv "$root/$dir/logs/"* "$train/$name-logs/" 2>/dev/null
ck="$root/$dir/checkpoints/${script%.py}"
[[ -f "$ck/qwen3-0.6B-rlvr-grpo-step00050.pth" ]] || { say "no step-50 checkpoint"; exit 1; }
mv "$ck/qwen3-0.6B-rlvr-grpo-step00050.pth" "$train/$name-step50.pth"
rm -f "$ck"/*.pth
grep -E "\[run_mps\] Peak|out of memory" "$train/$name.log"

for n in 100 500; do
  say "eval $name-$n start"
  experiment/eval_arm.sh "$name-$n" reasoning "$n" 4096 "experiment/train/$name-step50.pth"
  say "eval $name-$n exit $?"
done
say "done"
