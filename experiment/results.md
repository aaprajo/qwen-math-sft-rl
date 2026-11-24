# Results: SFT vs RL vs SFT → RL on Qwen3 0.6B (MATH-500)

Design: `../RUN_PLAN.md`. Specs: `specs/`. Large outputs (`*.jsonl`, `*.pth`, `*.csv`) are git-ignored;
paths below point to them on this machine.

## Results

| Arm | MATH-500 acc | Author's ref | Avg answer length | Train time | Peak memory |
|---|---|---|---|---|---|
| 0. Base | | 15.2% | | – | |
| A. SFT | | 45.0% | | | |
| B. RL only | | – | | | |
| C. SFT → RL | | – | | | |

## How numbers are measured

- Accuracy, average answer length and cut-off rate: `uv run experiment/summarize_eval.py <jsonl> --which_model <base|reasoning> --max_new_tokens <N> --log <log>`.
- Every run: `/usr/bin/time -l uv run <script> ... > experiment/<evals|train>/<name>.log 2>&1`.
- Eval time: the script's `Total time` (excludes downloads). Train time: `real` from `/usr/bin/time`.
- Peak memory: max resident set size from `/usr/bin/time -l`. A lower bound on Apple Silicon (MPS
  allocations may not all count toward RSS); book scripts only report CUDA memory.

## Environment

| Item | Value |
|---|---|
| Machine | Mac16,11, Apple M4 Pro, 24 GB unified memory |
| macOS | 26.6.2 |
| Python | 3.13.13 (`.python-version`, via uv) |
| PyTorch | 2.10.0, `mps` available |
| Repo commit | `9e7d92b` (book code unchanged) |
| Dependencies | `uv sync --group dev` from `uv.lock` (lock unchanged) |

## Run log

| Date | Phase / Arm | Command | Settings | Outputs | Notes |
|---|---|---|---|---|---|
| 2026-11-24 | 1 / setup | `uv sync --group dev` | Python 3.13 | `.venv/` | OK; `uv.lock` unchanged |
| 2026-11-24 | 1 / setup | `uv run python -c "import torch; print(torch.backends.mps.is_available())"` | – | – | `True`; `get_device()` → `mps` |
| 2026-11-24 | 1 / setup | `SKIP_EXPENSIVE=1 RUN_REAL_DOWNLOAD_TESTS=0 uv run pytest tests/test_ch03.py` | – | – | 15 passed, 3 skipped, 8.0 s |
| 2026-11-24 | 2 / Arm 0 | `cd ch03/02_math500-verifier-scripts && /usr/bin/time -l uv run evaluate_math500.py --dataset_size 100 --which_model base` | 100 problems, `max_new_tokens` 2048 | `experiment/evals/arm0-base-100.{jsonl,log}` | 18.0% (18/100), avg 87.1 tokens, 1% cut off; eval 3.7 min (7.0 min incl. 1.4 GB weight download); max RSS 3.10 GB |
