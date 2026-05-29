# Market Research

Research date: 2026-05-29

## Public Signals Used

- Chinese thesis-writing products already target topic selection, proposal checks, outlines, AI trace checks, and full writing flows. Examples include PaperGPT's thesis tools and AI论文君.
- Open-source and package ecosystems already contain academic proposal review/generation tools, such as `instaprop` on PyPI and research-proposal review CLIs.
- Academic-integrity discussions around AI-assisted writing frequently center on fabricated references, fake data, and unverifiable claims rather than simply "AI style".
- Existing academic writing assistants are broad; a narrower review-first workflow for Chinese opening and midterm reports is more defensible.

## Candidate Skill Longlist

Risk is scored as 1 = low risk, 5 = high risk. Difficulty and maintenance are also scored 1 = easier/lower, 5 = harder/higher.

| # | Candidate skill | Pain | Frequency | Codex fit | Difficulty | Demo | Search | Differentiation | Maintenance | Star potential | Risk |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | Opening/midterm report to final-thesis readiness doctor | 5 | 5 | 5 | 3 | 5 | 5 | 5 | 3 | 5 | 3 |
| 2 | Chinese thesis reference integrity checker | 5 | 5 | 4 | 4 | 4 | 5 | 4 | 4 | 5 | 4 |
| 3 | Advisor-comment revision planner | 5 | 4 | 5 | 3 | 4 | 4 | 4 | 3 | 4 | 3 |
| 4 | Thesis chapter outline generator | 4 | 5 | 4 | 2 | 5 | 5 | 2 | 2 | 3 | 3 |
| 5 | Literature matrix builder | 5 | 4 | 4 | 4 | 4 | 5 | 3 | 4 | 4 | 4 |
| 6 | GB/T 7714 citation formatter | 4 | 4 | 3 | 4 | 3 | 5 | 2 | 4 | 3 | 3 |
| 7 | Thesis defense Q&A generator | 4 | 4 | 4 | 2 | 4 | 4 | 3 | 2 | 3 | 3 |
| 8 | Methodology fit reviewer | 5 | 4 | 5 | 3 | 4 | 4 | 4 | 3 | 4 | 3 |
| 9 | Survey/interview ethics checklist | 4 | 3 | 4 | 2 | 3 | 3 | 4 | 2 | 3 | 2 |
| 10 | Thesis template compliance checker | 4 | 5 | 3 | 4 | 4 | 5 | 3 | 4 | 4 | 3 |
| 11 | AI disclosure helper for thesis acknowledgements | 3 | 3 | 4 | 2 | 3 | 4 | 3 | 2 | 3 | 2 |
| 12 | Research question narrowing coach | 5 | 4 | 5 | 3 | 4 | 4 | 3 | 3 | 4 | 3 |
| 13 | Thesis progress risk dashboard | 4 | 4 | 4 | 3 | 4 | 4 | 4 | 3 | 4 | 3 |
| 14 | Final draft missing-section auditor | 4 | 5 | 4 | 2 | 4 | 4 | 3 | 2 | 3 | 2 |
| 15 | Plagiarism-safe paraphrase coach | 4 | 4 | 3 | 4 | 3 | 5 | 2 | 4 | 3 | 4 |
| 16 | Chapter-to-evidence mapper | 5 | 4 | 5 | 3 | 4 | 4 | 5 | 3 | 4 | 3 |
| 17 | Data-to-results consistency checker | 5 | 3 | 4 | 5 | 4 | 4 | 4 | 5 | 4 | 4 |
| 18 | Thesis oral defense slide planner | 3 | 4 | 4 | 2 | 5 | 4 | 2 | 2 | 3 | 2 |
| 19 | Academic tone revision skill | 3 | 5 | 4 | 2 | 3 | 5 | 2 | 2 | 3 | 3 |
| 20 | School-specific thesis checklist pack | 4 | 4 | 4 | 3 | 3 | 4 | 4 | 4 | 4 | 3 |

## Decision

Selected: Opening/midterm report to final-thesis readiness doctor.

Reasoning:

- It matches a concrete Chinese workflow: 开题报告 -> 中期报告 -> 论文终稿.
- It is more defensible than a generic thesis writer because it starts from existing material and flags missing evidence.
- It has a strong demo: a proposal with too few references and no collected data becomes a concrete audit report.
- The integrity boundary is a product feature, not a disclaimer.

## Originality Check

This does not claim to invent AI thesis assistance. The differentiation is narrower:

- Review-first instead of generation-first.
- Chinese opening/midterm report workflow instead of generic academic writing.
- Final-thesis scaffold with explicit evidence placeholders.
- Hard refusal boundary against fabricated data, references, experiments, and conclusions.

## Source Notes

- PaperGPT thesis tools: https://papergpt.ai/tools
- AI论文君: https://www.ailunwenjun.com/
- instaprop on PyPI: https://pypi.org/project/instaprop/
- International Center for Academic Integrity generative AI resources: https://academicintegrity.org/
- OWASP-style LLM hallucination and fabricated citation concerns are reflected in public academic-integrity discussions and AI writing policy debates.
