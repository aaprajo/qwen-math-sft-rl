# Agent Instructions

This clone of *Build a Reasoning Model (From Scratch)* is used for an SFT vs RL vs SFT→RL
experiment on Qwen3 0.6B. Before doing anything:

1. Read `specs/mission.md`, `specs/tech-stack.md` and `specs/roadmap.md`.
2. Work on one roadmap phase per branch (`phase-<N>-<kebab-name>`). Feature specs go in
   `specs/YYYY-MM-DD-<feature>/` (`requirements.md`, `plan.md`, `validation.md`); use the
   `feature-spec` skill in `.claude/skills/feature-spec/` to create them.
3. Do not edit the book code (`reasoning_from_scratch/`, `ch*/`, `tests/`). New code and results go in `experiment/`.
4. No new dependencies, cloud GPUs or paid API calls without asking.
5. When a phase is done, check its boxes in `specs/roadmap.md` and commit the phase on its branch.
