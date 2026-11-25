# Phase 6: SFT Evaluation (Arm A) — Plan

1. Preflight
   1. Confirm no other GPU job is running (`pgrep -fl "evaluate_math500|distill.py|grpo"`).
   2. Confirm `experiment/train/armA-sft-epoch1.pth` exists and at least 3 GB of disk is free.
2. Run both evals, detached, from the repository root:
   1. `RUN_MPS_GRAD_CKPT=1 RUN_MPS_PAD_TO=128 nohup caffeinate -i bash -c 'experiment/eval_arm.sh armA-sft-100 reasoning 100 4096 experiment/train/armA-sft-epoch1.pth && experiment/eval_arm.sh armA-sft-500 reasoning 500 4096 experiment/train/armA-sft-epoch1.pth' > experiment/evals/armA-sft-phase6.log 2>&1 &`
   2. Check `experiment/evals/armA-sft-100.log` for progress after a few minutes.
3. Check the 100-problem result
   1. Read its summary in `experiment/evals/armA-sft-phase6.log`; log it in `experiment/results.md`.
4. Check the 500-problem result
   1. Read its summary; fill Arm A's accuracy and answer length in the results table; log the run.
   2. Compare the first 100 records of `armA-sft-500.jsonl` with `armA-sft-100.jsonl`.
5. Reference checkpoint, only if `armA-sft-500` < 40%
   1. Download the epoch-1 checkpoint from `rasbt/qwen3-from-scratch-distill-checkpoints` into `experiment/train/`.
   2. `experiment/eval_arm.sh armA-ref-100 reasoning 100 4096 experiment/train/<reference>.pth`; log it.
6. Close the phase
   1. Check the Phase 6 boxes in `specs/roadmap.md`; commit on `phase-6-sft-evaluation`; merge; delete the branch.
