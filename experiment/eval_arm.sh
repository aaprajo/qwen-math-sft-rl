#!/usr/bin/env bash
# Evaluate one arm on MATH-500 with the book's evaluate_math500.py and summarize it.
#
# Usage: experiment/eval_arm.sh <name> <base|reasoning> <dataset_size> <max_new_tokens> [checkpoint]
#   e.g. experiment/eval_arm.sh armA-sft-500 reasoning 500 4096 ch08/04_train_with_distillation/checkpoints/distill/<file>.pth
#
# Writes experiment/evals/<name>.jsonl and <name>.log, then prints the summary.
# Paths are relative to the repository root; run it from there.
set -euo pipefail

name=$1; which=$2; n=$3; max_new=$4; ckpt=${5:-}
root=$(pwd)
evals="$root/experiment/evals"
mkdir -p "$evals"
[[ -e "$evals/$name.jsonl" ]] && { echo "exists: $evals/$name.jsonl" >&2; exit 1; }

args=(--dataset_size "$n" --which_model "$which" --max_new_tokens "$max_new")
[[ -n "$ckpt" ]] && args+=(--checkpoint_path "$root/$ckpt")

cd "$root/ch03/02_math500-verifier-scripts"
/usr/bin/time -l uv run "$root/experiment/run_mps.py" evaluate_math500.py "${args[@]}" > "$evals/$name.log" 2>&1
mv "math500_${which}-mps-evaluate-script.jsonl" "$evals/$name.jsonl"

cd "$root"
uv run experiment/summarize_eval.py "$evals/$name.jsonl" \
  --which_model "$which" --max_new_tokens "$max_new" --log "$evals/$name.log"
grep "\[run_mps\]" "$evals/$name.log" || true
