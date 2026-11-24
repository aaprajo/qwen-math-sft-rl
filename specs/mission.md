# Mission

A personal experiment that uses this book repository, unchanged, to compare three ways of
adding reasoning to Qwen3 0.6B on competition math: SFT (distillation) only, RL (GRPO) only,
and SFT followed by RL.

## Purpose
Answer one question with numbers measured on my own hardware: does GRPO on top of a
distilled (SFT) model beat SFT alone, and by more than GRPO alone beats the base model?
Secondary: does SFT→RL keep SFT's accuracy while shortening answers (fewer cut-off rollouts)?

The repo is the official code for Sebastian Raschka's *Build a Reasoning Model (From Scratch)*
(Manning, ISBN 9781633434677), cloned at commit 9e7d92b. The experiment design is in
`../RUN_PLAN.md` (outside the repo).

## Primary Audience
Just me, running on one Apple Silicon Mac (~24 GB unified memory, `mps` device).
Implications: reproducibility and a clear record of every command beat polish; no cloud GPUs;
nothing needs to be packaged for others.

## Constraints
- **Book code is read-only.** Do not edit `reasoning_from_scratch/`, `ch*/` scripts or notebooks
  (the README says the code mirrors the print book). New work goes in new files.
- **Local Mac only.** Keep each training run at or under ~15 GB (RUN_PLAN memory table).
- **No API spend.** Use the published teacher traces on Hugging Face
  (`rasbt/math_distill`), not `generate_with_openrouter.py`.
- **Author's numbers are the sanity check:** base 15.2%, SFT 45.0% on MATH-500; reference
  checkpoints `rasbt/qwen3-from-scratch-distill-checkpoints` and
  `rasbt/qwen3-from-scratch-grpo-checkpoints` on Hugging Face.

## Stakeholder Voices
- Sebastian Raschka (book author, repo owner): methods, scripts, reference results.
- Me: experiment design (`../RUN_PLAN.md`), runs and conclusions.

## What Success Looks Like
- All four arms (0 base, A SFT, B RL, C SFT→RL) trained and evaluated on all 500 MATH-500 problems.
- The results table filled in: accuracy, average answer length, train time, peak memory.
- Arms 0 and A land near the author's 15.2% and 45.0%, so the other numbers can be trusted.
- Every number traceable to a command, checkpoint file and eval `.jsonl` file.
