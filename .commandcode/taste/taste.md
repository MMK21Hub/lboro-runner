# Taste

- Wants Python project scaffolding to follow the conventional/standard layout (e.g. a `__main__.py` for `python -m pkg`, an `__init__.py` that re-exports the entry point and `__version__`) rather than bespoke arrangements. Confidence: 0.6
- Wants identifiers like the project/game slug defined in exactly one place (single source of truth, e.g. `pyproject.toml`) with everything else derived from it, so a rename is a one-line change rather than a find-and-replace. Confidence: 0.7
- Expects code they already wrote (e.g. their own game loop / program structure) to be preserved when new features are added; removing or rewriting it must be justified explicitly or asked about first, never silently replaced for the sake of a demo. Confidence: 0.7
- Prefers simpler, more explicit libraries over feature-rich frameworks that add implicit machinery (e.g. focus management, async/event systems); treats boilerplate as cheap because agents write it, so code volume is not a reason to adopt a heavier tool. Confidence: 0.6
- Prefers working in incremental, step-by-step stages with narrowly scoped changes ("let's do this in steps", "update just this <data structure>") rather than large, monolithic edits, and asks that unrelated code not be touched without permission. Confidence: 0.7
