# Agent Rules

Use small, focused edits and preserve the project structure.

Before responding after code changes, run:

```bash
python -m unittest discover -s tests
python skill/thesis-doctor/scripts/thesis_doctor.py audit --input examples/proposal-report.md
```

Do not publish, push, deploy, delete files, or rewrite history without explicit user confirmation.
