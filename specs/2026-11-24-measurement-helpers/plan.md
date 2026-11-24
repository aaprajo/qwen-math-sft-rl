# Phase 3: Measurement Helpers — Plan

1. `experiment/summarize_eval.py`
   1.1 Parse the `.jsonl` (`index`, `generated_text`, `correct`, ... from `evaluate_math500_stream`).
   1.2 Compute accuracy, average tokens, cut-off rate.
   1.3 Parse the log: `real`, `maximum resident set size`, and the script's `Accuracy`, `Total time`, `Average response length`.
2. Convention: every eval and training run is `/usr/bin/time -l uv run <script> ... > experiment/<evals|train>/<arm>-<what>.log 2>&1`; move eval `.jsonl` files to `experiment/evals/`.
3. Check against Phase 2; note the convention in `experiment/results.md`; check the roadmap boxes; commit.
