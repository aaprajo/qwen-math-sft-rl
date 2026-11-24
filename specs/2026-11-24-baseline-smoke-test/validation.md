# Phase 2: Baseline Smoke Test — Validation

## Automated checks
- `wc -l experiment/evals/arm0-base-100.jsonl` reports 100 lines.
- The log ends with an accuracy line from `evaluate_model`.
- `git status --short reasoning_from_scratch ch0* tests` shows nothing.

## Manual checks
- Accuracy is plausibly near the author's 15.2% (100 problems is noisy: roughly 8–25% is fine).
- Seconds per problem noted, to estimate the 500-problem runs.

## Definition of done
Output kept under `experiment/evals/`, run logged in `experiment/results.md`, Phase 2 boxes
checked, committed on the phase branch.
