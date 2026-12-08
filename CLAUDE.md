<!-- Project memory: Claude Code reads this at the start of every session. Fill every <...> in Phase 02. -->
# <Project name> — Classical ML

Purpose: <one sentence, from docs/discovery/01-problem-statement.md>

## Paths
- Code: `src/` · Tests: `tests/` · Settings: `configs/` · Data: `data/` (not committed)
- Process: `docs/phases/` · Decisions: `docs/decisions/`

## Versions
- <model or solver name and exact version>

## Commands
- Test: `pytest` · Lint: `ruff check src tests` · Types: `mypy src` · Eval: `python -m src.evals.eval`

## Conventions
- Branches: `phase-04/<short-experiment-name>`
- Commits: `<phase>: <what changed>`
- The locked test set is used once, in Phase 06.
- Retrained or changed models are never deployed without human approval.
