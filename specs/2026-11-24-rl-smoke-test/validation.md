# Phase 4: RL Smoke Test — Validation

## Automated checks
- The run exits 0 and the metrics CSV has 10 step rows.
- `git status --short ch06 reasoning_from_scratch tests` is empty after step 3.

## Manual checks
- Max RSS well under 24 GB; no swap reported in the log.
- Reward values are not all NaN; loss is finite.
- Projected 50-step time written in the run log.

## Definition of done
Smoke run logged with s/step, memory and projection; book files unchanged; Phase 4 boxes checked; committed.
