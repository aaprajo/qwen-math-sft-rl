#!/usr/bin/env bash
# Phase 10 (Arm B2): 50 steps of the book's olmo3_style.py GRPO from the base model, then MATH-500 (500).
# Run from the repository root, detached (see specs/2026-11-26-modern-grpo/plan.md).
set -uo pipefail
root=$(pwd); train="$root/experiment/train"; name=armB2
base=ch07/03_rlvr_grpo_scripts_advanced; script=7_7_improvements/olmo3_style.py
out="$root/$base/7_7_improvements"
export RUN_MPS_GRAD_CKPT=1 RUN_MPS_PAD_TO=128 RUN_MPS_MEMLOG="$train/$name-memtrace.csv"
say() { echo "[phase10 $(date +%H:%M:%S)] $*"; }

say "train start"
( cd "$root/$base" && /usr/bin/time -l uv run "$root/experiment/run_mps.py" "$script" \
    --steps 50 --num_rollouts 4 --max_new_tokens 512 --show_eta ) > "$train/$name.log" 2>&1
rc=$?; say "train exit $rc"
unset RUN_MPS_MEMLOG
mkdir -p "$train/$name-logs"; mv "$out/logs/"* "$train/$name-logs/" 2>/dev/null; rmdir "$out/logs" 2>/dev/null
ck="$out/checkpoints/olmo3_style"
[[ -f "$ck/qwen3-0.6B-rlvr-grpo-step00050.pth" ]] || { say "no step-50 checkpoint"; exit 1; }
mv "$ck/qwen3-0.6B-rlvr-grpo-step00050.pth" "$train/$name-step50.pth"
rm -f "$ck"/*.pth
grep -E "\[run_mps\] Peak|out of memory" "$train/$name.log"

say "eval $name-500 start"
experiment/eval_arm.sh "$name-500" base 500 2048 "experiment/train/$name-step50.pth"
say "eval $name-500 exit $?"
say "done"
