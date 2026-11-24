# Phase 2: Baseline Smoke Test (Arm 0, 100 problems) — Requirements

## Scope
In: evaluate the untouched Qwen3 0.6B base model on the first 100 MATH-500 problems with
`ch03/02_math500-verifier-scripts/evaluate_math500.py`; keep the output; log accuracy and wall time.
Out: the 500-problem baseline (Phase 9), any checkpoint, any change to book code.

## Decisions
- `--dataset_size 100 --which_model base`, other flags at defaults (`--max_new_tokens 2048`,
  `--device auto` → `mps`, no `--compile`). Why: RUN_PLAN's quick-check setting; defaults keep
  it comparable with the author's setup.
- Output `math500_base-mps-evaluate-script.jsonl` is moved to `experiment/evals/arm0-base-100.jsonl`
  so later evals do not overwrite it (tech-stack gap).
- Wall time measured with `/usr/bin/time -l`, which also gives max resident memory as a rough
  memory figure on a Mac.

## Context
`specs/mission.md` (author's base reference 15.2% on 500); `specs/tech-stack.md` (eval script,
output naming). The first run downloads the base weights and MATH-500 (`reasoning_from_scratch/ch03.py`).
