# Phase 6: SFT Evaluation (Arm A) — Validation

## Automated checks
- Both `eval_arm.sh` runs exit 0; `experiment/evals/armA-sft-{100,500}.jsonl` have 100 and 500 lines.
- `uv run experiment/summarize_eval.py experiment/evals/armA-sft-500.jsonl --which_model reasoning --max_new_tokens 4096 --log experiment/evals/armA-sft-500.log`
  agrees with the accuracy and length the script printed (`Script reported:` line).
- `uv run ruff check experiment` passes; `git status --short` shows no tracked changes outside
  `experiment/` and `specs/`.

## Manual checks
- `armA-sft-500` accuracy is near the author's 45.0% (at least 40%, otherwise run step 5 of the plan).
- The first 100 records of `armA-sft-500.jsonl` give the same correct/incorrect results as
  `armA-sft-100.jsonl` (greedy decoding, same problems); note any difference.
- Accuracy, average answer length and cut-off rate for both runs are logged in
  `experiment/results.md`, and Arm A's row in the results table is filled in.

## Definition of done
Arm A evaluated on all 500 problems, compared with 45.0%, logged; Phase 6 boxes checked; committed
and merged.
