# Thesis Doctor Audit Report

- Input: `examples\proposal-report.md`
- Stage: `proposal`
- Status: **BLOCKED**
- Readiness score: **36/100**
- Length signal: 818 searchable characters
- Findings: 1 blocking, 3 major, 0 info

## Detected Sections

- 论文题目: yes
- 研究背景与意义: yes
- 文献综述: yes
- 研究问题/研究目标: yes
- 研究方法/技术路线: yes
- 数据、样本或材料: no
- 中期进展/阶段成果: no
- 研究结果/数据分析: no
- 创新点/贡献: no
- 进度安排/后续计划: yes
- 参考文献: yes
- 局限与不足: no

## Review Findings

### 阻断 TD003

- Location: line 33
- Problem: 参考文献数量过少，无法支撑可靠的文献综述和终稿论证。
- Evidence: `3 detected references`
- Suggested fix: 补充真实可核验文献；不要生成或猜测参考文献。

### 主要修改 TD002

- Location: document-level
- Problem: 输入材料过短，通常不足以支撑直接进入论文终稿。
- Evidence: `818 characters`
- Suggested fix: 补充研究背景、文献综述、方法、数据或阶段成果后再生成终稿。

### 主要修改 TD006

- Location: document-level
- Problem: 涉及人类参与者或实验材料，但未检测到伦理、知情同意或隐私说明。
- Suggested fix: 补充伦理合规、匿名化、知情同意或数据保护说明。

### 主要修改 TD007

- Location: line 25
- Problem: 已有研究方法，但缺少数据、样本、材料或案例来源。
- Suggested fix: 补充研究对象、样本选择、数据来源和可复现的分析步骤。

## Final Thesis Completion Plan

1. Lock the research question and final title before rewriting chapters.
2. Build a literature matrix from real sources before expanding the literature review.
3. Map every method claim to a data source, sample, material, case, or experiment record.
4. Draft result chapters only after verified data or user-provided findings exist.
5. Add limitations, ethics notes, and reference verification before final formatting.

## Materials Needed From User

- Final school template or formatting requirements.
- Verified reference list or source PDFs/links.
- Data, interview notes, survey results, cases, experiment logs, or other evidence.
- Advisor comments, if available.
