# Phase 3: Measurement Helpers — Requirements

## Scope
In: `experiment/summarize_eval.py`, which turns one eval `.jsonl` plus its `/usr/bin/time -l`
log into the numbers for `experiment/results.md`; a convention for capturing train time and memory.
Out: changes to book scripts; a GPU-memory profiler.

## Decisions
- **Average length** is re-tokenized with the same tokenizer as the eval (`load_tokenizer_only`
  from `reasoning_from_scratch/ch03.py`), so it matches the script's printed figure.
- **Cut-off rate** = share of answers with >= `--max_new_tokens` tokens; it answers RUN_PLAN's
  "fewer cut-off rollouts" question.
- **Peak memory** = max resident set size from `/usr/bin/time -l`. On Apple Silicon, MPS
  allocations live in unified memory and may not be fully counted in RSS, so it is a lower
  bound; note it as such. Book scripts only report CUDA memory.
- **Time**: evals use the script's `Total time` (excludes downloads); training uses wall time
  from `/usr/bin/time` (plus per-step times in `logs/*_metrics.csv`).
- Tokenizer files cached in `experiment/qwen3/` (git-ignored by the existing `qwen3/` rule).

## Context
`specs/tech-stack.md` (Gaps); Phase 2 numbers in `experiment/results.md` are the reference check.
