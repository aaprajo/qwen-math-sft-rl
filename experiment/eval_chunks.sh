#!/usr/bin/env bash
# Finish a MATH-500 eval in chunks of under 3 hours (jobs here are killed at 3 h; see eval_range.py),
# then merge with an existing partial run (or "-" for none) and summarize.
# Usage: experiment/eval_chunks.sh <name> <base|reasoning> <max_new_tokens> <checkpoint> <partial.jsonl> <bounds...>
#   e.g. experiment/eval_chunks.sh armC-sft-rl-500 reasoning 4096 experiment/train/armC-sft-rl-step50.pth \
#        experiment/evals/armC-sft-rl-500-killed195.jsonl 195 300 400 500
# Run from the repository root.
set -uo pipefail
name=$1; which=$2; max_new=$3; ckpt=$4; partial=$5; shift 5; bounds=("$@")
root=$(pwd); evals="$root/experiment/evals"
[[ -e "$evals/$name.jsonl" ]] && { echo "exists: $evals/$name.jsonl" >&2; exit 1; }
say() { echo "[chunks $(date +%H:%M:%S)] $*"; }
parts=(); [[ "$partial" == "-" ]] || parts=("$root/$partial")
for ((i = 0; i < ${#bounds[@]} - 1; i++)); do
  s=${bounds[$i]}; e=${bounds[$((i + 1))]}; out="$evals/$name-chunk$s-$e"
  say "chunk $s..$e start"
  ( cd "$root/ch03/02_math500-verifier-scripts" && /usr/bin/time -l uv run "$root/experiment/run_mps.py" \
      "$root/experiment/eval_range.py" --which_model "$which" --start "$s" --end "$e" \
      --max_new_tokens "$max_new" --checkpoint_path "$root/$ckpt" --out "$out.jsonl" ) > "$out.log" 2>&1
  rc=$?; say "chunk $s..$e exit $rc"
  [[ $rc -eq 0 ]] || exit $rc
  parts+=("$out.jsonl")
done
cat "${parts[@]}" > "$evals/$name.jsonl"
say "merged $(wc -l < "$evals/$name.jsonl") records"
uv run experiment/summarize_eval.py "$evals/$name.jsonl" --which_model "$which" --max_new_tokens "$max_new"
