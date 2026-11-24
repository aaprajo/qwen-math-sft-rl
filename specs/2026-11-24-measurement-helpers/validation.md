# Phase 3: Measurement Helpers — Validation

## Automated checks
- `uv run ruff check experiment` passes.
- `uv run experiment/summarize_eval.py experiment/evals/arm0-base-100.jsonl --which_model base --max_new_tokens 2048 --log experiment/evals/arm0-base-100.log`
  prints accuracy 18.0% and avg length 87.1 tokens, equal to the script's own 18.0% / 87.09.

## Manual checks
- The RSS caveat (lower bound on MPS) is written in `experiment/results.md`.

## Definition of done
Script committed, check passes, convention documented, Phase 3 boxes checked.
