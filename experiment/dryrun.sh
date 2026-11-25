#!/usr/bin/env bash
# End-to-end dry run of Phases 6-9 on the ~15-min dev SFT checkpoint (Arm A dev, 900 rows).
# Everything is named *-dev*; nothing here is a result. Run from the repository root:
#   experiment/dryrun.sh <pid of the dev distill.py run, or 0 if it has finished>
# Small sizes: evals on 20 problems; RL runs 50 steps (the scripts only save every 50 steps).
set -uo pipefail

root=$(pwd); train="$root/experiment/train"; n=20
export RUN_MPS_GRAD_CKPT=1 RUN_MPS_PAD_TO=128
say() { echo "[dryrun $(date +%H:%M:%S)] $*"; }

# Wait for the dev SFT run, then move its checkpoint out of the book's checkpoint folder.
pid=${1:-0}
while [[ "$pid" != 0 ]] && kill -0 "$pid" 2>/dev/null; do sleep 30; done
sft=$(ls -t "$root"/ch08/04_train_with_distillation/checkpoints/distill/*.pth 2>/dev/null | head -1)
[[ -n "$sft" ]] || { say "no dev SFT checkpoint found"; exit 1; }
mv "$sft" "$train/armA-dev900.pth"; say "SFT dev checkpoint -> experiment/train/armA-dev900.pth"
grep "\[run_mps\] Peak" "$train/armA-dev900.log"

# Phase 6 (dev): evaluate the dev SFT model.
say "Phase 6: eval armA-dev900-$n"
experiment/eval_arm.sh "armA-dev900-$n" reasoning "$n" 4096 experiment/train/armA-dev900.pth || say "Phase 6 eval FAILED"

# Run one RL job; $1 name, $2 script dir, $3 script, rest = args. Keeps logs, restores tracked logs/.
rl() {
  local name=$1 dir=$2 script=$3; shift 3
  say "RL $name: $script $*"
  ( cd "$root/$dir" && /usr/bin/time -l uv run "$root/experiment/run_mps.py" "$script" "$@" ) > "$train/$name.log" 2>&1
  local rc=$?
  mkdir -p "$train/$name-logs"; cp -R "$root/$dir/logs/." "$train/$name-logs/" 2>/dev/null
  git -C "$root" checkout -- "$dir/logs" 2>/dev/null
  local ck; ck=$(ls -t "$root/$dir/checkpoints/${script%.py}"/*step00050*.pth 2>/dev/null | head -1)
  [[ -n "$ck" ]] && mv "$ck" "$train/$name.pth"
  grep -E "\[run_mps\] Peak|out of memory" "$train/$name.log" | tail -2
  say "RL $name exit $rc"; return $rc
}

# Phase 7 (dev): Arm B memory check at 4x512 with the Phase 5 fixes, fall back to 4x256.
B=ch06/02_rlvr_grpo_scripts_intro; Bs=rlvr_grpo_original_no_kl.py
if rl armB-dev-check10-512 $B $Bs --steps 10 --num_rollouts 4 --max_new_tokens 512 --show_eta; then tokB=512; else tokB=256; fi
say "Arm B uses 4x$tokB"
rl armB-dev50 $B $Bs --steps 50 --num_rollouts 4 --max_new_tokens $tokB --show_eta \
  && experiment/eval_arm.sh "armB-dev50-$n" base "$n" 2048 experiment/train/armB-dev50.pth

# Phase 8 (dev): Arm C from the dev SFT checkpoint; memory check 4x512, then 4x384, then 2x512.
C=ch07/03_rlvr_grpo_scripts_advanced; Cs=7_6_plus_format_reward.py; ckA="$train/armA-dev900.pth"
setC=""
for s in "4 512" "4 384" "2 512"; do
  set -- $s
  if rl "armC-dev-check10-$1x$2" $C $Cs --steps 10 --num_rollouts $1 --max_new_tokens $2 --checkpoint_path "$ckA" --show_eta; then setC="$1 $2"; break; fi
done
if [[ -n "$setC" ]]; then
  set -- $setC; say "Arm C uses $1x$2 (script defaults for kl_coeff/format reward)"
  rl armC-dev50 $C $Cs --steps 50 --num_rollouts $1 --max_new_tokens $2 --checkpoint_path "$ckA" --show_eta \
    && experiment/eval_arm.sh "armC-dev50-$n" reasoning "$n" 4096 experiment/train/armC-dev50.pth
else
  say "Arm C: every rollout setting OOMed"
fi

# Phase 9 (dev): base eval at the same size, then a side-by-side summary.
experiment/eval_arm.sh "arm0-dev-$n" base "$n" 2048
say "Summary (dev, $n problems each):"
for spec in "arm0-dev base 2048" "armA-dev900 reasoning 4096" "armB-dev50 base 2048" "armC-dev50 reasoning 4096"; do
  set -- $spec; f="experiment/evals/$1-$n.jsonl"
  [[ -e $f ]] && { echo "== $1"; uv run experiment/summarize_eval.py "$f" --which_model $2 --max_new_tokens $3 --log "${f%.jsonl}.log"; }
done
say "done"
