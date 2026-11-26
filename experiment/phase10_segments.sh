#!/usr/bin/env bash
# Phase 10 (Arm B2), second attempt: 50 steps of olmo3_style.py GRPO in 5-step segments (one process each,
# see experiment/b2_segment.py), then MATH-500 (500) in two chunks. Resumable: finished segments are skipped.
# Run from the repository root, detached.
set -uo pipefail
root=$(pwd); train="$root/experiment/train"; name=armB2; seg="$train/$name-seg"
base=ch07/03_rlvr_grpo_scripts_advanced; logs="$root/$base/7_7_improvements/logs"
total=50; size=5
export RUN_MPS_GRAD_CKPT=1 RUN_MPS_PAD_TO=128 PYTORCH_MPS_HIGH_WATERMARK_RATIO=1.3 PYTORCH_MPS_LOW_WATERMARK_RATIO=1.2
mkdir -p "$seg"
say() { echo "[phase10 $(date +%H:%M:%S)] $*"; }

for ((s = 0; s < total; s += size)); do
  e=$((s + size))
  [[ -f "$seg/done-$e" ]] && continue
  init=(); ((s > 0)) && init=(--init_model "$seg/model-$s.pth")
  for try in 1 2; do
    say "segment $((s + 1))..$e try $try start"
    ( cd "$root/$base" && RUN_MPS_MEMLOG="$seg/memtrace-$s.csv" /usr/bin/time -l uv run \
        "$root/experiment/run_mps.py" "$root/experiment/b2_segment.py" --start "$s" --steps "$size" \
        --total_steps "$total" ${init[@]+"${init[@]}"} --opt_state "$seg/adamw.pth" --out_model "$seg/model-$e.pth" \
    ) >> "$seg/train-$s.log" 2>&1
    rc=$?; say "segment $((s + 1))..$e try $try exit $rc"
    [[ $rc -eq 0 ]] && break
  done
  [[ $rc -eq 0 ]] || { say "giving up"; exit 1; }
  touch "$seg/done-$e"
  ((s > 0)) && rm -f "$seg/model-$s.pth"
  grep -h "Peak MPS" "$seg/train-$s.log" | tail -1
done

mkdir -p "$train/$name-logs"; mv "$logs/"* "$train/$name-logs/" 2>/dev/null; rmdir "$logs" 2>/dev/null
mv "$seg/model-$total.pth" "$train/$name-step$total.pth"; rm -f "$seg/adamw.pth"
say "eval $name-500 start"
experiment/eval_chunks.sh "$name-500" base 2048 "experiment/train/$name-step$total.pth" - 0 250 500
say "eval $name-500 exit $?"
say "done"
