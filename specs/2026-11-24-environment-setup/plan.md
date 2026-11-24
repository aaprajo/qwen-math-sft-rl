# Phase 1: Environment Setup — Plan

## 1. Python and dependencies
1.1 Create `.python-version` containing `3.13`.
1.2 Run `uv sync --group dev` from the repo root (uv installs Python 3.13 if missing).
1.3 Record the versions: `uv run python --version` and
    `uv run python -c "import torch; print(torch.__version__)"`.

## 2. Device check
2.1 Run `uv run python -c "import torch; print(torch.backends.mps.is_available())"`; expect `True`.
2.2 Run `uv run python -c "from reasoning_from_scratch.ch02 import get_device; print(get_device())"`; expect `mps`.

## 3. Smoke test
3.1 Run `SKIP_EXPENSIVE=1 RUN_REAL_DOWNLOAD_TESTS=0 uv run pytest tests/test_ch03.py`.
3.2 If it fails, record the error in the run log and check `troubleshooting.md` before changing anything.

## 4. Results file
4.1 Create `experiment/results.md` with:
    - the results table (rows: 0 Base, A SFT, B RL only, C SFT → RL; columns: MATH-500 acc,
      Avg answer length, Train time, Peak memory), plus a column for the author's reference
      (15.2% base, 45.0% SFT);
    - an **Environment** section (Mac model, memory, macOS, Python, torch, commit `9e7d92b`);
    - a **Run log** table (Date | Phase/Arm | Command | Settings | Outputs | Notes).
4.2 Add the Phase 1 runs (steps 1–3) as the first run-log rows.

## 5. Close out
5.1 Check the Phase 1 boxes in `specs/roadmap.md`.
5.2 Commit `.python-version`, `experiment/results.md`, `specs/` on `phase-1-environment-setup`.
