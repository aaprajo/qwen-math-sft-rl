# Phase 5: SFT Training — Validation

## Automated checks
- Timing and full runs exit 0; `checkpoints/distill/*-epoch1.pth` exists after the full run.
- `logs/distill_metrics.csv` shows validation loss lower at the end than at the first log.
- `git status --short` shows no tracked-file changes outside `experiment/` and `specs/`.

## Manual checks
- Peak tensor memory well under 24 GB; no swap in the `/usr/bin/time` output.
- Any deviation (dataset size, sequence length) logged with the reason.

## Definition of done
An epoch-1 SFT checkpoint, its train time and memory logged; Phase 5 boxes checked; committed.
