# Phase 1: Environment Setup — Validation

## Automated checks
- `uv run python --version` prints `Python 3.13.x`.
- `uv run python -c "import torch; assert torch.backends.mps.is_available()"` exits 0.
- `uv run python -c "from reasoning_from_scratch.ch02 import get_device; assert str(get_device()) == 'mps'"` exits 0.
- `SKIP_EXPENSIVE=1 RUN_REAL_DOWNLOAD_TESTS=0 uv run pytest tests/test_ch03.py` passes (skips are fine).
- `git status --short` shows no changes under `reasoning_from_scratch/`, `ch*/` or `tests/`.

## Manual checks
- `experiment/results.md` exists with the four-arm results table, the Environment section filled
  in, and a run log with the Phase 1 commands and their outcomes.
- `uv.lock` is unchanged (`git diff --stat uv.lock` is empty); if uv rewrote it, note why in the run log.

## Definition of done
All automated checks pass, `experiment/results.md` is filled in as above, the Phase 1 boxes in
`specs/roadmap.md` are checked, and the work is committed on `phase-1-environment-setup`.
