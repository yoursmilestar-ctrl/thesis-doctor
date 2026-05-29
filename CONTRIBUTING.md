# Contributing

## Local setup

```bash
python -m pip install -e . --no-build-isolation --no-index
python -m unittest discover -s tests
```

## Guidelines

- Do not add features that fabricate data, citations, results, or references.
- Keep audit findings evidence-based and tied to input text.
- Add tests for each new finding code.
- Prefer deterministic checks in the CLI and leave domain-specific rewriting guidance to the Codex skill.
- Keep Chinese thesis workflows first-class; English support can be added later without weakening Chinese patterns.
