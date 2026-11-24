# Phase 5: SFT Training (Arm A) — Requirements

## Scope
In: one epoch of distillation on the Qwen3-235B teacher traces with
`ch08/04_train_with_distillation/distill.py`, run through `experiment/run_mps.py`; a timing run first.
Out: evaluating the checkpoint (Phase 6); generating new traces (no API spend).

## Decisions
- RUN_PLAN settings: `--validation_size 25 --epochs 1 --lr 1e-5 --max_seq_len 2048 --use_think_tokens --grad_clip 1.0`.
- **Timing run first**: `--dataset_size 100` (75 train, 25 val) with `--log_every 25`, to measure
  s/step and peak memory before the full ~12,000-example run.
- **Full run in the background** with `caffeinate -i` so the Mac does not sleep.
- If the projected time is over ~14 h, cut with `--dataset_size N` (keeps the first N examples)
  rather than `--max_seq_len`, and log the deviation; if memory is the problem, use `--max_seq_len 1024`.
- Teacher traces `ch08/04_train_with_distillation/qwen3-235b-a22b-math-train.json` (132 MB,
  12,000 examples) are **not** git-ignored: never stage them.
- Outputs: checkpoint `checkpoints/distill/qwen3-0.6B-distill-stepNNNNN-epoch1.pth`, metrics
  `logs/distill_metrics.csv` (not tracked by git), log `experiment/train/armA-sft.log`.

## Context
`specs/tech-stack.md` (distill defaults, output paths); `experiment/results.md` measurement rules.
