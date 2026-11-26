# Phase 6: SFT Evaluation (Arm A) — Requirements

## Scope
**In**
- Evaluate the Phase 5 checkpoint `experiment/train/armA-sft-epoch1.pth` on MATH-500 with the book's
  `ch03/02_math500-verifier-scripts/evaluate_math500.py`, through `experiment/eval_arm.sh`:
  first 100 problems (`armA-sft-100`), then all 500 (`armA-sft-500`).
- Reasoning tokenizer (`--which_model reasoning`), `--max_new_tokens 4096`.
- Outputs: `experiment/evals/armA-sft-{100,500}.{jsonl,log}` plus a summary from
  `experiment/summarize_eval.py` (accuracy, average answer length, cut-off rate, time, memory).
- Fill Arm A's accuracy and answer length in the `experiment/results.md` results table; log both runs.

**Out**
- Arms 0, B and C (Phases 7–9). Re-training or tuning SFT.
- The reference checkpoint eval, unless the trigger below fires.

## Decisions
- **100 first, then 500, chained in one detached job** (`nohup caffeinate -i`): the 100-problem run
  (~1.5 h) gives an early read before the ~7.5 h full run, and detaching means a closed session
  cannot kill it (the first Phase 5 run was lost that way).
- **Same environment as the dry run** (`RUN_MPS_GRAD_CKPT=1 RUN_MPS_PAD_TO=128`), so the dev and real
  numbers come from identical settings. Padding leaves real-token logits unchanged
  (`experiment/test_run_mps.py`); checkpointing has no effect without a backward pass.
- **4096 new tokens**, as RUN_PLAN and the author use for the reasoning model; the dev run cut off 25%
  of answers at this limit, so the cut-off rate is reported next to accuracy.
- **Reference-checkpoint trigger:** if `armA-sft-500` is below **40%** (more than 2 standard errors,
  ~2.2 points each, under 45.0%), download the author's epoch-1 checkpoint from
  `rasbt/qwen3-from-scratch-distill-checkpoints` (free; `huggingface-hub` is already a dev
  dependency) and evaluate it on 100 problems with the same command. That separates a training
  problem from an eval problem.
- **Failures:** an eval that dies is rerun from scratch (the script cannot resume); an existing
  `.jsonl` makes `eval_arm.sh` refuse, so move a partial one aside first.

## Context
- Mission and constraints: `specs/mission.md` (book code read-only, one Mac, author's 45.0% is the
  sanity check).
- Tech stack: `specs/tech-stack.md` (eval output names collide, so `eval_arm.sh` renames them; disk
  headroom).
- Phase 5 result: 1 epoch, 5,733 steps, val loss 0.326 (`experiment/results.md`).
- Dry run: the dev checkpoint scored 9/20 at 4096 tokens, ~18 min per 20 problems.
- `evaluate_math500.py --dataset_size N` takes the first N problems, so `armA-sft-100` is the first
  100 of `armA-sft-500`.
