# Thesis Doctor

**Review a Chinese thesis proposal or midterm report before turning it into a final paper.**

Thesis Doctor is a local-first Codex skill and CLI for students, advisors, and writing assistants who already have an opening report, proposal, midterm report, or partial thesis draft.

It does not ghostwrite a thesis from nothing. It audits the existing material, identifies what blocks final-thesis drafting, and produces a safe completion plan and scaffold.

In one run, Thesis Doctor can flag:

- unclear or missing research questions
- missing methodology or data source
- weak literature-review support
- too few references
- placeholder text such as `待补充` or `后面再补`
- result claims without data or analysis
- human-participant research without ethics or privacy notes
- the gap between opening/midterm material and a defensible final thesis

The core rule is simple: **no fabricated data, no invented references, no fake results, no unsupported conclusions.**

## Why This Exists

Many thesis workflows get stuck between proposal, midterm report, and final draft. The hard part is rarely "write more words"; it is knowing which claims are supported, which sections are missing, and what evidence is still needed.

Thesis Doctor turns an existing report into three practical outputs:

- review comments
- missing-material checklist
- final-thesis scaffold with evidence placeholders

## Who It Is For

- Students turning a Chinese opening report into a graduation thesis.
- Students revising a midterm report into a final draft.
- Advisors who want structured review comments.
- Codex users who want an integrity-safe thesis completion workflow.

## Demo

Audit the sample proposal:

```bash
python skill/thesis-doctor/scripts/thesis_doctor.py audit \
  --input examples/proposal-report.md \
  --format markdown \
  --fail-level none
```

Generate a final-thesis scaffold:

```bash
python skill/thesis-doctor/scripts/thesis_doctor.py scaffold \
  --input examples/midterm-report.md \
  --output examples/output/final-thesis-scaffold.md
```

Output excerpt:

```text
Thesis Doctor: BLOCKED
Readiness: 36/100

[ERROR] TD003
Reference list is too small for reliable thesis writing.

[WARNING] TD006
Human participant work lacks ethics, consent, privacy, or anonymization notes.
```

Full generated files:

- [Audit report](examples/output/audit-report.md)
- [Final thesis scaffold](examples/output/final-thesis-scaffold.md)

## Installation

Recommended first run, no installation:

```bash
python skill/thesis-doctor/scripts/thesis_doctor.py audit --input examples/proposal-report.md
```

Optional editable CLI install:

```bash
python -m pip install -e . --no-build-isolation --no-index
thesis-doctor audit --input examples/proposal-report.md
```

No API key, server, browser login, or GitHub token is required.

## Quick Start

Audit a Markdown, text, or Word document:

```bash
thesis-doctor audit --input 开题报告.docx --format markdown --output 审查意见.md
```

Force the document stage if auto-detection is wrong:

```bash
thesis-doctor audit --input 中期报告.docx --stage midterm
```

Generate a safe final-thesis scaffold:

```bash
thesis-doctor scaffold --input 中期报告.docx --output 论文终稿骨架.md
```

Supported inputs: `.md`, `.txt`, `.docx`.

## Example Input

```markdown
## 研究方法

本研究计划采用文献分析法、问卷调查法和访谈法。

## 参考文献

[1] Zimmerman B J. Becoming a self-regulated learner, 2002.
```

## Example Output

```text
[ERROR] TD003
  参考文献数量过少，无法支撑可靠的文献综述和终稿论证。

[WARNING] TD007
  已有研究方法，但缺少数据、样本、材料或案例来源。
```

## How It Works

The CLI extracts text from `.md`, `.txt`, or `.docx`, detects whether the material looks like a proposal, midterm report, or final draft, then checks:

- required thesis sections
- reference sufficiency
- placeholder and integrity risks
- result claims without data
- human-participant ethics notes
- method-to-data alignment
- midterm progress evidence
- contribution claims without literature support

The Codex skill in [SKILL.md](skill/thesis-doctor/SKILL.md) explains how an agent should use the audit result to produce review comments and a final-thesis completion plan.

Finding details are documented in [docs/finding-codes.md](docs/finding-codes.md). The risk model is documented in [docs/risk-model.md](docs/risk-model.md).

Market positioning is documented in [docs/market-research.md](docs/market-research.md). The adversarial review loop is documented in [docs/confidence-audit.md](docs/confidence-audit.md).

## Project Structure

```text
.
|-- skill/thesis-doctor/
|   |-- SKILL.md
|   |-- agents/openai.yaml
|   `-- scripts/thesis_doctor.py
|-- examples/
|   |-- proposal-report.md
|   |-- midterm-report.md
|   `-- output/
|-- tests/
|-- docs/
|-- pyproject.toml
`-- README.md
```

## Test

```bash
python -m unittest discover -s tests
```

## Market Position

This project overlaps with academic-writing assistants, but the positioning is narrower:

- It starts from an existing opening or midterm report.
- It reviews readiness before drafting.
- It produces a finalization plan and scaffold, not fake completed research.
- It is local-first and does not require an API key.
- It is designed for Chinese thesis workflows first.

## Roadmap

- Add school-template checklist profiles.
- Add citation-format profiles for GB/T 7714, APA, MLA, and IEEE.
- Add reference parsing and duplicate detection.
- Add advisor-comment ingestion.
- Add DOCX report export.
- Add chapter-level rewrite mode that requires source evidence mapping.

## FAQ

### Can this write my whole thesis?

It can help plan, review, scaffold, and revise supported sections. It should not fabricate data, references, experiments, or conclusions.

### Can it read Word files?

Yes, `.docx` text extraction is supported with the Python standard library.

### Does it verify references online?

No. v0.1.0 counts and flags reference sufficiency, but it does not verify external sources automatically.

### Does it replace advisor feedback?

No. It produces structured review comments and a completion plan that should be reconciled with advisor and school requirements.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT. See [LICENSE](LICENSE).
