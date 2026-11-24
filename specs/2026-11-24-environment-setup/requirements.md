# Phase 1: Environment Setup — Requirements

## Scope
In:
- A uv environment on Python 3.13 with the default and `dev` dependency groups.
- Proof that PyTorch sees the Mac GPU (`mps`).
- A smoke test of the book code: `tests/test_ch03.py` with expensive and real-download tests skipped.
- `experiment/results.md`: the empty results table and a run log.

Out:
- The full test suite, the optional `extra` dependencies (`datasets`, `chainlit`).
- Downloading MATH-500, `math_train.json` or the teacher traces (later phases do that).
- Any change to the book code (`reasoning_from_scratch/`, `ch*/`, `tests/`).

## Decisions
- **Python 3.13**, pinned with a new `.python-version` file in the repo root. Why: it matches CI
  (`.github/workflows/tests-*.yml`) and keeps away from 3.14 edge cases (`chainlit` is
  excluded on 3.14 in `pyproject.toml`). Local `python3` is 3.14.5, so uv may download 3.13.
- **`uv sync --group dev`**, using the existing `uv.lock`. Why: the lock is the reproducible
  record; `dev` brings `pytest` and `ruff`. No new dependencies.
- **`experiment/results.md` is tracked in git.** Large outputs (`*.jsonl`, `*.pth`, `*.csv`) stay
  ignored by the existing `.gitignore`.
- **Run log format:** one row per run with date, phase/arm, exact command, key settings, output
  files, and notes, so every number can be traced back to a command.

## Context
- `specs/mission.md`: personal experiment, one Mac, book code read-only, no API spend.
- `specs/tech-stack.md`: `get_device` in `reasoning_from_scratch/ch02.py` picks `mps`; test
  switches `SKIP_EXPENSIVE` and `RUN_REAL_DOWNLOAD_TESTS`; `tests/conftest.py` downloads the
  Qwen3 tokenizer on first use (needs network once).
- Results table columns come from `../RUN_PLAN.md`: MATH-500 accuracy, average answer length,
  train time, peak memory.
