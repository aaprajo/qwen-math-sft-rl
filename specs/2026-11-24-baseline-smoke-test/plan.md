# Phase 2: Baseline Smoke Test — Plan

## 1. Run
1.1 `cd ch03/02_math500-verifier-scripts`
1.2 `/usr/bin/time -l uv run evaluate_math500.py --dataset_size 100 --which_model base 2>&1 | tee ../../experiment/evals/arm0-base-100.log`

## 2. Keep outputs
2.1 Move `math500_base-mps-evaluate-script.jsonl` to `experiment/evals/arm0-base-100.jsonl`.
2.2 Leave downloaded weights and `math500_test.json` where the script put them (git-ignored).

## 3. Log
3.1 Add a run-log row to `experiment/results.md`: command, accuracy, wall time, max RSS.
3.2 Check the Phase 2 boxes in `specs/roadmap.md`; commit on `phase-2-baseline-smoke-test`.
