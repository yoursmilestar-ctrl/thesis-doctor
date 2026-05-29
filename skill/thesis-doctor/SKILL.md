---
name: thesis-doctor
description: Use this skill when a user wants to review, improve, or turn an existing Chinese thesis proposal, opening report, midterm report, research plan, or graduation thesis draft into a defensible final-thesis plan or manuscript scaffold. It audits academic risks, missing evidence, research-question fit, literature and methodology gaps, progress-to-final-paper gaps, citation/reference integrity, and then helps revise toward a final thesis without fabricating data, references, experiments, or conclusions.
---

# Thesis Doctor

Use this skill for Chinese thesis workflows where the user already has an opening report, proposal, midterm report, or partial draft and wants review comments plus a path to final thesis completion.

## Hard Boundaries

- Do not invent references, data, interviews, experiments, survey results, tables, or statistical findings.
- Do not turn an under-evidenced proposal into a fake finished thesis.
- Mark unsupported claims as "需要补证据" instead of silently strengthening them.
- If the source text lacks real results, produce a final-thesis scaffold and completion plan, not fabricated result chapters.
- If the user asks for academic misconduct, refuse that part and offer an integrity-safe workflow.

## Core Workflow

1. Identify the input type: opening report, proposal, midterm report, partial draft, or mixed material.
2. Run the bundled audit script first.
3. Read the report and inspect the original material before rewriting.
4. Produce review comments grouped by severity: blocking, major revision, minor revision.
5. Produce a final-thesis completion plan with missing materials, chapter plan, evidence map, and revision order.
6. Only draft text for sections supported by the provided material; use explicit placeholders for missing data or references.
7. Re-run the audit after editing or scaffolding.

## Audit Command

From this skill directory:

```bash
python scripts/thesis_doctor.py audit --input /path/to/report.md --format markdown
```

If installed:

```bash
thesis-doctor audit --input /path/to/report.docx --format markdown
```

Generate a final-thesis scaffold:

```bash
thesis-doctor scaffold --input /path/to/report.md --output final-thesis-scaffold.md
```

## Review Output Contract

When reviewing, include:

- Overall readiness score and stage diagnosis.
- Blocking issues that prevent final-thesis drafting.
- Academic integrity risks.
- Research-question, literature, methodology, data/results, structure, and reference gaps.
- A chapter-by-chapter finalization plan.
- A "materials needed from user" list.

## Final Drafting Contract

When helping complete the thesis:

- Preserve verified title, topic, method, and available progress.
- Draft introduction, literature review, methodology, and discussion only where the source supports them.
- For results, data analysis, references, tables, and figures, require user-provided evidence or mark placeholders.
- Keep a change log of what was inferred versus what was directly supported.
