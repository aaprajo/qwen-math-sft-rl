# Tech Stack

Derived from the code on 2026-11-24 (commit 9e7d92b). Paths are relative to the repository root.

## Language & Runtime
- Python `>=3.10,<3.15` (`pyproject.toml`). CI uses 3.13. Local `python3` is 3.14.5; no
  `.python-version` pin. Managed with `uv` (`uv.lock`; `[tool.uv] exclude-newer = "7 days"`).
- Package `reasoning_from_scratch` v0.2.0 (`reasoning_from_scratch/__init__.py`), installed from the
  repo as a uv workspace member.
- Core deps: `torch>=2.10,<3` (2.10.0 used in the book), `tokenizers>=0.21.2`, `sympy>=1.14.0`
  (answer verifier), `matplotlib`, `jupyterlab`, `nbformat`.
  Dev group: `pytest`, `ruff`, `pytest-ruff`, `huggingface-hub`, `safetensors`, `transformers`.
  Extra: `datasets` (Appendix F), `chainlit` (Appendix G).
  `requirements.txt` is the plain-pip alternative.
- Device: `reasoning_from_scratch/ch02.py:get_device` picks CUDA, then `mps`, then CPU.
- Not set up yet: no `.venv` in the repo (run `uv sync` first).

## Model
- Qwen3 0.6B implemented from scratch: `reasoning_from_scratch/qwen3.py` (`Qwen3Model`,
  `QWEN_CONFIG_06_B`, `KVCache`), plus `qwen3_batched.py` and `qwen3_optimized.py`.
- Two tokenizers: *base*, and *reasoning* (adds `<think>` tokens). Weights and tokenizers are
  downloaded on first use (`download_qwen3_small`, `reasoning_from_scratch/utils.py:download_file`).

## Code used by the experiment
Library code lives in `reasoning_from_scratch/chNN.py`; each script imports from it.

| Role | Script | Library | Key defaults |
|---|---|---|---|
| Evaluate (MATH-500) | `ch03/02_math500-verifier-scripts/evaluate_math500.py` | `ch03.py` (verifier, `evaluate_model`) | `--dataset_size 10`, `--max_new_tokens 2048`, `--which_model base` |
| SFT / distillation (Arm A) | `ch08/04_train_with_distillation/distill.py` | `ch08.py` | `--epochs 2`, `--lr 5e-6`, `--max_seq_len 2048`, `--validation_size 25` |
| GRPO, base tokenizer (Arm B) | `ch06/02_rlvr_grpo_scripts_intro/rlvr_grpo_original_no_kl.py` | `ch06.py` (`reward_rlvr`, `compute_grpo_loss`) | `--num_rollouts 8`, `--max_new_tokens 512`, `--steps` = all |
| GRPO + format reward, reasoning tokenizer (Arm C) | `ch07/03_rlvr_grpo_scripts_advanced/7_6_plus_format_reward.py` | `ch06.py`, `ch07.py` (`reward_format`) | `--num_rollouts 8`, `--kl_coeff 0.0`, `--clip_eps 10.0` |

Outputs, per script (`SCRIPT_NAME = Path(__file__).stem`):
- Checkpoints: `<script dir>/checkpoints/<script name>/qwen3-0.6B-{distill|rlvr-grpo}-stepNNNNN[suffix].pth`.
- Metrics: `<script dir>/logs/<script name>_metrics.csv`.
- Eval: `math500_<which_model>-<device>-evaluate-script.jsonl` in the working directory.
- `.gitignore` excludes `checkpoints`, `logs`, `*.pth`, `*.csv`, `*.jsonl`, so no results are tracked by git.

## Data
- MATH-500 test set: downloaded by `ch03.py` (`math500_test.json`).
- GRPO training set: `ch06.py:load_math_train` (`math_train.json`).
- Teacher traces for SFT: `qwen3-235b-a22b-math-train.json` from the Hugging Face dataset
  `rasbt/math_distill`, downloaded by hand (see `../RUN_PLAN.md`).

## Testing
- pytest; 29 files in `tests/` (one or more per chapter, plus Qwen3 model tests); fixtures in
  `tests/conftest.py`. Guide: `tests/README.md`.
- Env switches: `SKIP_EXPENSIVE=1` skips heavy tests; `RUN_REAL_DOWNLOAD_TESTS=1` enables network
  download tests (`-k real_download`).
- Command: `SKIP_EXPENSIVE=1 RUN_REAL_DOWNLOAD_TESTS=0 uv run pytest tests`. Not run (no environment yet).

## Tooling
- Lint: `ruff check .` (rules `E4, E7, E9, F` in `pyproject.toml`); plus
  `.github/scripts/check_double_quotes.py` and `check_notebook_line_length.py`.
- CI (`.github/workflows/`, upstream only): tests on Linux, macOS, Windows, plain pip, old and nightly
  PyTorch; ruff; link and spelling checks; weekly real-download tests. All CPU, `SKIP_EXPENSIVE=1`.
- Env var names used: `OPENROUTER_API_KEY`, `MINIMAX_API_KEY` (teacher generation; not used here),
  `MASTER_ADDR`, `MASTER_PORT` (FSDP script).

## Gaps / Future Considerations
- **Peak memory is not recorded on a Mac.** Use `experiment/run_mps.py` (peak tensor memory); max RSS does not see MPS memory.
- **GRPO memory on MPS is about 2× the repo's CUDA figures.** `ch06.py:sequence_logprob` keeps float32 logits and `log_softmax` over the 151,936-token vocabulary for every rollout until backward. 4 rollouts × 512 tokens OOMs on a 24 GB Mac (22.8 GB of tensors); 4 × 256 peaks at 12.45 GB. `distill.py`, `rlvr_grpo_original_no_kl.py` and
  `7_6_plus_format_reward.py` report it only via `torch.cuda.max_memory_allocated()`. The results
  table needs another source (for example `torch.mps.driver_allocated_memory()` from a wrapper, or
  Activity Monitor).
- **MPS leaks memory per distinct input shape.** Driver memory grows ≈0.3 GB per training step when sequence lengths vary (distillation: OOM between steps 50 and 100 every time) while tensor memory stays flat; `torch.mps.empty_cache()` and `PYTORCH_MPS_LOW_WATERMARK_RATIO` do not help. Fix in `experiment/run_mps.py`: `RUN_MPS_PAD_TO=128` pads no-cache forward passes to 16 length buckets (causal attention, so real-token logits are unchanged) and `RUN_MPS_GRAD_CKPT=1` adds per-block gradient checkpointing (un-fused attention keeps T×T scores for 28 layers). Both are tested for equivalence in `experiment/test_run_mps.py`. KV-cache generation (GRPO rollouts) still sees growing key lengths, so watch driver memory on longer RL runs.
- **RL rollout settings that fit (dry run, 2026-11-24)**: with `RUN_MPS_GRAD_CKPT=1 RUN_MPS_PAD_TO=128`, Arm B fits 4×512 (driver peak 23.6 GB); Arm C (reasoning model, longer answers) does not fit 4×512 (swap grew to 14 GB, process SIGKILLed) but fits 4×384 (driver 23.2 GB, still swapping).
- **`distill.py` saves only at the end of an epoch and cannot resume**; a run killed mid-epoch is lost. Launch long runs detached (`nohup caffeinate -i ...`) so closing a session does not kill them.
- **Disk headroom**: the Mac's disk is nearly full (~10 GB free); swap from an over-memory RL run can fill it. Each checkpoint is 1.4 GB, and the RL scripts save two (step 50 and a final copy): delete the final copy and dev checkpoints when no longer needed.
- **The ch06 GRPO script appends to tracked author logs** (`ch06/02_rlvr_grpo_scripts_intro/logs/*_metrics.{csv,txt}`); move ours out and restore with git after each run.
- **Eval output files overwrite each other.** The `.jsonl` name depends only on model kind and
  device, so Arm A and Arm C (both `reasoning` on `mps`) write the same file. Rename or move it after
  each eval.
- **Average answer length** is printed by `evaluate_math500.py` (tokens, `reasoning_from_scratch/ch03.py:evaluate_math500_stream`) but not saved; the cut-off rate (answers hitting `--max_new_tokens`) is not reported.
- **Train time** is printed per step, not saved as a total; record it from the console or the CSV.
- **No experiment tracking or results file** exists; results live only in the table in `../RUN_PLAN.md`.
- **Basic GRPO is unstable past ~50 steps** (RUN_PLAN, from the repo): deliberate limit of the method.
- **Arm C uses `--kl_coeff 0.0` by default**; confirm whether to keep it (RUN_PLAN says check `--help`).
- `../_to_delete/reasoning-from-scratch-broken` sits next to the repo: an older copy, not part of it.
- **Jobs are killed at 3 hours of wall time**: two 500-problem evals were SIGKILLed at 10,797 s and 10,819 s, even in their own session. Keep each process under ~2.5 h: long evals run in chunks with `experiment/eval_chunks.sh` (greedy decoding makes chunked and full runs identical).
- **`nohup` is not enough for long runs**: two runs (Phase 5 SFT at step 2,500, Phase 6 eval at problem 126) were killed by a signal with no error, most likely when a session closed. Start long jobs in their own session: `nohup perl -MPOSIX=setsid -e 'setsid() or die; exec @ARGV' caffeinate -i ... < /dev/null &`.
