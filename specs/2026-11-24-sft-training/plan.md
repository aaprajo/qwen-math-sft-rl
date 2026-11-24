# Phase 5: SFT Training — Plan

1. Timing run, from `ch08/04_train_with_distillation`:
   `/usr/bin/time -l uv run ../../experiment/run_mps.py distill.py --data_path qwen3-235b-a22b-math-train.json --dataset_size 100 --validation_size 25 --epochs 1 --lr 1e-5 --max_seq_len 2048 --use_think_tokens --grad_clip 1.0 --log_every 25 > ../../experiment/train/armA-timing100.log 2>&1`
2. Move its checkpoint and metrics to `experiment/train/armA-timing100.*`; compute s/step and project the full epoch.
3. Full run (same command, no `--dataset_size`, `--log_every 50`) under `caffeinate -i`, log to `experiment/train/armA-sft.log`.
4. Record checkpoint path, train time, peak memory, final train/val loss in `experiment/results.md`.
5. Check the Phase 5 boxes; commit.
