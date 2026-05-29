# Confidence Audit

The project cannot honestly claim mathematical 100% confidence. The practical release gate is that known implementation, integrity, documentation, and publishing risks have been identified, fixed, or explicitly bounded.

## Round 1: False Readiness Risk

Finding: the first detector treated body text mentioning questionnaires/interviews as if the proposal already had a data-source section.

Fix: section detection now prioritizes headings and only uses substantive data signals for collected data.

Verification:

- Added `test_method_plan_does_not_count_as_collected_data`.
- Re-ran the sample proposal audit.

## Round 2: Heading Overmatch Risk

Finding: short body sentences such as "计划后续收集数据" were still treated as headings.

Fix: plain-text heading detection now rejects sentence punctuation and requires heading-like short phrases.

Verification:

- Unit tests pass.
- Proposal report now correctly shows data/materials as missing.

## Round 3: Chinese Output Readability Risk

Finding: generated Chinese Markdown files were UTF-8 without BOM, which displayed incorrectly in Windows PowerShell.

Fix: generated output files now use `utf-8-sig`.

Verification:

- `Get-Content` displays generated Chinese report and scaffold correctly.

## Round 4: Cross-Tool Checks

Checks:

- `readme-proof audit --project .` passes.
- `agent-rules-doctor audit --project .` passes.
- Sensitive token scan is clean outside `.git`.
- Tests pass.

## Remaining Boundaries

- The tool does not verify external references online.
- It cannot judge discipline-specific novelty deeply.
- It cannot produce a real final thesis without user-provided evidence.
- It uses deterministic heuristics, so human review remains necessary.
