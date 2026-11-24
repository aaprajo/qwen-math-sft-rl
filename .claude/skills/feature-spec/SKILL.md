---
name: feature-spec
description: Write the feature spec (requirements, plan, validation) for the next phase in specs/roadmap.md of this SFT-vs-RL experiment repo. Use when asked to spec, plan or start the next roadmap phase.
---

# Feature spec for the next roadmap phase

1. Find the next phase: the first phase in `specs/roadmap.md` whose boxes are all unchecked
   (or the phase the user names).
2. Create branch `phase-<N>-<kebab-name>` from `main`. Leave uncommitted changes alone and mention them.
3. Before writing anything, ask exactly three questions in one call:
   - **Scope**: what the phase does, produces or measures (commands, output files, data shape).
   - **Decisions**: settings, storage locations, how to handle failures (OOM, slow runs).
   - **Context**: time budget, constraints, open questions.
   Put the answer the specs suggest first in each question.
4. Read `specs/mission.md` and `specs/tech-stack.md`.
5. Create `specs/YYYY-MM-DD-<feature-name>/` (today's date) with:
   - `requirements.md`: **Scope** (in / out), **Decisions** (each choice and why),
     **Context** (pointers to mission, tech stack and the existing scripts whose behavior matters).
   - `plan.md`: numbered task groups, each with numbered sub-tasks naming real files and commands,
     each independently doable.
   - `validation.md`: automated checks (real commands, e.g.
     `SKIP_EXPENSIVE=1 RUN_REAL_DOWNLOAD_TESTS=0 uv run pytest tests`, `uv run ruff check experiment`),
     manual checks (expected numbers, files present, numbers logged in `experiment/results.md`),
     and a definition of done.
6. Rules: book code (`reasoning_from_scratch/`, `ch*/`, `tests/`) is read-only; new files go in
   `experiment/`; no new dependencies, cloud GPUs or API spend without approval; keep the phase small.

After the spec: implement in a fresh session, validate against `validation.md`, check the phase's
boxes in `specs/roadmap.md`, commit on the phase branch, merge, delete the branch.
