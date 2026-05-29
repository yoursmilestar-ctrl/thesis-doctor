# Risk Model

Thesis Doctor is designed around academic integrity risks rather than pure text generation.

## Blocking Risks

- Missing research question.
- Missing methodology.
- Missing or too-small reference list.
- Placeholder language such as `待补充`, `TODO`, or "后面再补".
- Requests or source text that imply fabricated data, invented references, or unsupported conclusions.

## Major Risks

- Insufficient input length.
- Human-participant methods without ethics or privacy notes.
- Methodology without data, sample, case, or material source.
- Result-like claims without data or result evidence.
- Contribution claims without literature-review support.

## Confidence Gate

The project is release-ready only when:

- Unit tests pass.
- Demo audit and scaffold are regenerated.
- The project can audit itself without blocking findings.
- Sensitive token scans are clean outside `.git`.
- README states clearly that the tool does not fabricate data, references, or results.
- Generated Chinese report files are readable in Windows editors and PowerShell.
- Publishing docs avoid claiming that the tool can produce a complete thesis without user-provided evidence.
