"""Thesis Doctor: audit Chinese thesis proposal and midterm reports."""

from __future__ import annotations

import argparse
import json
import re
import sys
import zipfile
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Dict, List, Optional, Sequence
from xml.etree import ElementTree


VERSION = "0.1.0"

SECTION_PATTERNS: Dict[str, Sequence[str]] = {
    "title": (r"题目", r"论文题目", r"标题"),
    "background": (r"研究背景", r"研究意义", r"选题意义", r"问题提出"),
    "literature": (r"文献综述", r"研究现状", r"国内外研究", r"相关研究"),
    "research_question": (r"研究问题", r"研究目标", r"研究内容", r"拟解决", r"核心问题"),
    "methodology": (r"研究方法", r"技术路线", r"研究设计", r"方法论"),
    "data": (r"数据来源", r"样本", r"材料", r"语料", r"案例", r"访谈", r"问卷", r"实验"),
    "progress": (r"已完成", r"阶段成果", r"中期进展", r"目前进展", r"前期工作"),
    "results": (r"研究结果", r"初步结果", r"数据分析", r"结果分析", r"发现"),
    "contribution": (r"创新点", r"贡献", r"理论价值", r"实践价值"),
    "schedule": (r"进度安排", r"计划安排", r"下一步", r"后续计划", r"时间安排"),
    "references": (r"参考文献", r"引用文献", r"bibliography", r"references"),
    "limitations": (r"不足", r"局限", r"限制", r"问题与不足"),
}

REQUIRED_BY_STAGE: Dict[str, Sequence[str]] = {
    "proposal": (
        "background",
        "literature",
        "research_question",
        "methodology",
        "schedule",
        "references",
    ),
    "midterm": (
        "background",
        "literature",
        "research_question",
        "methodology",
        "data",
        "progress",
        "schedule",
        "references",
    ),
    "final": (
        "background",
        "literature",
        "research_question",
        "methodology",
        "data",
        "results",
        "contribution",
        "references",
        "limitations",
    ),
}

SECTION_LABELS = {
    "title": "论文题目",
    "background": "研究背景与意义",
    "literature": "文献综述",
    "research_question": "研究问题/研究目标",
    "methodology": "研究方法/技术路线",
    "data": "数据、样本或材料",
    "progress": "中期进展/阶段成果",
    "results": "研究结果/数据分析",
    "contribution": "创新点/贡献",
    "schedule": "进度安排/后续计划",
    "references": "参考文献",
    "limitations": "局限与不足",
}

INTEGRITY_PATTERNS = (
    r"编造",
    r"虚构",
    r"随便",
    r"先占位",
    r"后面再补",
    r"TODO",
    r"待补充",
    r"待完善",
    r"引用缺失",
)

RESULT_CLAIM_PATTERNS = (
    r"显著",
    r"证明",
    r"验证了",
    r"结果表明",
    r"数据表明",
    r"实证表明",
)


@dataclass(frozen=True)
class Finding:
    severity: str
    code: str
    message: str
    line: Optional[int] = None
    evidence: str = ""
    suggestion: str = ""


@dataclass(frozen=True)
class AuditResult:
    input_path: str
    stage: str
    char_count: int
    readiness_score: int
    detected_sections: Dict[str, bool]
    findings: Sequence[Finding]

    @property
    def error_count(self) -> int:
        return sum(1 for finding in self.findings if finding.severity == "error")

    @property
    def warning_count(self) -> int:
        return sum(1 for finding in self.findings if finding.severity == "warning")

    @property
    def info_count(self) -> int:
        return sum(1 for finding in self.findings if finding.severity == "info")


def extract_docx_text(path: Path) -> str:
    try:
        with zipfile.ZipFile(path) as archive:
            xml = archive.read("word/document.xml")
    except KeyError as exc:
        raise ValueError(f"Invalid docx file, missing word/document.xml: {path}") from exc
    root = ElementTree.fromstring(xml)
    paragraphs: List[str] = []
    for paragraph in root.iter("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}p"):
        parts = [
            node.text or ""
            for node in paragraph.iter("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}t")
        ]
        text = "".join(parts).strip()
        if text:
            paragraphs.append(text)
    return "\n".join(paragraphs)


def read_input(path: Path) -> str:
    if not path.exists() or not path.is_file():
        raise FileNotFoundError(f"Input file does not exist: {path}")
    suffix = path.suffix.lower()
    if suffix == ".docx":
        return extract_docx_text(path)
    if suffix in {".md", ".txt"}:
        return path.read_text(encoding="utf-8")
    raise ValueError("Supported input formats: .md, .txt, .docx")


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def line_for_match(text: str, pattern: str) -> Optional[int]:
    match = re.search(pattern, text, flags=re.IGNORECASE)
    if not match:
        return None
    return text.count("\n", 0, match.start()) + 1


def clean_heading(line: str) -> str:
    line = line.strip()
    line = re.sub(r"^#{1,6}\s*", "", line)
    line = re.sub(r"^第[一二三四五六七八九十\d]+[章节部分、.．]\s*", "", line)
    line = re.sub(r"^\d+(\.\d+)*[、.．]?\s*", "", line)
    return line.strip()


def candidate_headings(text: str) -> List[str]:
    headings: List[str] = []
    for raw_line in text.splitlines():
        cleaned = clean_heading(raw_line)
        if not cleaned:
            continue
        stripped = raw_line.strip()
        is_markdown_heading = stripped.startswith("#")
        is_numbered_heading = bool(re.match(r"^(第[一二三四五六七八九十\d]+[章节部分、.．]|\d+(\.\d+)*[、.．])", stripped))
        has_sentence_punctuation = bool(re.search(r"[，。；;,.!?！？]", cleaned))
        is_plain_section_heading = not has_sentence_punctuation and len(cleaned) <= 18 and bool(
            re.search(r"(研究|文献|方法|数据|样本|结果|进度|计划|参考文献|局限|不足|创新|贡献|题目)", cleaned)
        )
        if is_markdown_heading or is_numbered_heading or is_plain_section_heading:
            headings.append(cleaned.lower())
    return headings


def heading_has(headings: Sequence[str], patterns: Sequence[str]) -> bool:
    return any(re.search(pattern, heading, flags=re.IGNORECASE) for heading in headings for pattern in patterns)


def detect_sections(text: str) -> Dict[str, bool]:
    headings = candidate_headings(text)
    lowered = text.lower()
    sections = {
        key: heading_has(headings, patterns)
        for key, patterns in SECTION_PATTERNS.items()
    }
    sections["title"] = sections["title"] or bool(re.search(r"(论文题目|题目|标题)[:：]", lowered))
    sections["data"] = sections["data"] or bool(
        re.search(r"(已回收|已收集|有效问卷|访谈对象|样本量|数据来源|案例来源|实验数据)", lowered)
    )
    sections["results"] = sections["results"] or bool(re.search(r"(初步结果|研究结果|数据分析|结果分析)", lowered))
    return sections


def infer_stage(text: str, requested: str) -> str:
    if requested != "auto":
        return requested
    if re.search(r"中期|阶段成果|目前进展|已完成|下一阶段", text):
        return "midterm"
    if re.search(r"终稿|论文正文|结论|致谢", text):
        return "final"
    return "proposal"


def count_references(text: str) -> int:
    references_index = max(text.find("参考文献"), text.lower().find("references"))
    tail = text[references_index:] if references_index >= 0 else text
    numbered = re.findall(r"(^|\n)\s*(\[\d+\]|\d+[\.\、])\s+", tail)
    author_year = re.findall(r"[\u4e00-\u9fffA-Za-z]{2,}.*?20\d{2}", tail)
    return max(len(numbered), len(author_year))


def cjk_char_count(text: str) -> int:
    return len(re.findall(r"[\u4e00-\u9fffA-Za-z0-9]", text))


def evidence_line(text: str, patterns: Sequence[str]) -> Optional[int]:
    for pattern in patterns:
        line = line_for_match(text, pattern)
        if line is not None:
            return line
    return None


def audit_text(text: str, input_path: Path, stage: str = "auto") -> AuditResult:
    stage = infer_stage(text, stage)
    sections = detect_sections(text)
    findings: List[Finding] = []
    char_count = cjk_char_count(text)
    reference_count = count_references(text)

    for key in REQUIRED_BY_STAGE[stage]:
        if sections.get(key):
            continue
        severity = "error" if key in {"research_question", "methodology", "references"} else "warning"
        findings.append(
            Finding(
                severity=severity,
                code="TD001",
                message=f"缺少终稿推进所需的关键部分：{SECTION_LABELS[key]}。",
                evidence=SECTION_LABELS[key],
                suggestion="补充该部分，或在终稿计划中明确需要用户提供的材料。",
            )
        )

    if char_count < 1500:
        findings.append(
            Finding(
                severity="warning",
                code="TD002",
                message="输入材料过短，通常不足以支撑直接进入论文终稿。",
                evidence=f"{char_count} characters",
                suggestion="补充研究背景、文献综述、方法、数据或阶段成果后再生成终稿。",
            )
        )

    if reference_count < 5:
        findings.append(
            Finding(
                severity="error",
                code="TD003",
                message="参考文献数量过少，无法支撑可靠的文献综述和终稿论证。",
                line=evidence_line(text, SECTION_PATTERNS["references"]),
                evidence=f"{reference_count} detected references",
                suggestion="补充真实可核验文献；不要生成或猜测参考文献。",
            )
        )

    for pattern in INTEGRITY_PATTERNS:
        for match in re.finditer(pattern, text, flags=re.IGNORECASE):
            findings.append(
                Finding(
                    severity="error",
                    code="TD004",
                    message="材料中存在学术完整性或占位风险。",
                    line=text.count("\n", 0, match.start()) + 1,
                    evidence=match.group(0),
                    suggestion="删除占位或不诚信表述，改为明确的待补材料清单。",
                )
            )

    has_data = sections.get("data", False)
    has_results = sections.get("results", False)
    for pattern in RESULT_CLAIM_PATTERNS:
        for match in re.finditer(pattern, text):
            if has_data or has_results:
                continue
            findings.append(
                Finding(
                    severity="warning",
                    code="TD005",
                    message="材料中出现结果性或证明性表述，但未检测到数据/结果部分。",
                    line=text.count("\n", 0, match.start()) + 1,
                    evidence=match.group(0),
                    suggestion="补充数据、分析过程或降低表述强度。",
                )
            )

    if re.search(r"问卷|访谈|实验|被试|受访者", text) and not re.search(r"伦理|知情同意|匿名|隐私|审批", text):
        findings.append(
            Finding(
                severity="warning",
                code="TD006",
                message="涉及人类参与者或实验材料，但未检测到伦理、知情同意或隐私说明。",
                suggestion="补充伦理合规、匿名化、知情同意或数据保护说明。",
            )
        )

    if sections.get("methodology") and not sections.get("data"):
        findings.append(
            Finding(
                severity="warning",
                code="TD007",
                message="已有研究方法，但缺少数据、样本、材料或案例来源。",
                line=evidence_line(text, SECTION_PATTERNS["methodology"]),
                suggestion="补充研究对象、样本选择、数据来源和可复现的分析步骤。",
            )
        )

    if stage == "midterm" and not sections.get("progress"):
        findings.append(
            Finding(
                severity="error",
                code="TD008",
                message="中期报告缺少阶段成果或已完成工作，无法判断终稿推进状态。",
                suggestion="补充已完成任务、未完成任务、问题和下一阶段计划。",
            )
        )

    if sections.get("contribution") and not sections.get("literature"):
        findings.append(
            Finding(
                severity="warning",
                code="TD009",
                message="已有创新点或贡献表述，但缺少文献综述支撑。",
                suggestion="先补文献矩阵，再校准创新点是否真实成立。",
            )
        )

    penalty = sum(18 if finding.severity == "error" else 8 for finding in findings)
    coverage_bonus = sum(4 for value in sections.values() if value)
    base = 50 + coverage_bonus
    readiness_score = max(0, min(100, base - penalty))

    findings.sort(key=lambda item: ({"error": 0, "warning": 1, "info": 2}[item.severity], item.line or 0, item.code))
    return AuditResult(
        input_path=str(input_path),
        stage=stage,
        char_count=char_count,
        readiness_score=readiness_score,
        detected_sections=sections,
        findings=findings,
    )


def status(result: AuditResult) -> str:
    if result.error_count:
        return "BLOCKED"
    if result.warning_count:
        return "NEEDS_REVISION"
    return "READY"


def severity_label(severity: str) -> str:
    return {"error": "阻断", "warning": "主要修改", "info": "提示"}[severity]


def render_markdown(result: AuditResult) -> str:
    lines = [
        "# Thesis Doctor Audit Report",
        "",
        f"- Input: `{result.input_path}`",
        f"- Stage: `{result.stage}`",
        f"- Status: **{status(result)}**",
        f"- Readiness score: **{result.readiness_score}/100**",
        f"- Length signal: {result.char_count} searchable characters",
        f"- Findings: {result.error_count} blocking, {result.warning_count} major, {result.info_count} info",
        "",
        "## Detected Sections",
        "",
    ]
    for key, label in SECTION_LABELS.items():
        mark = "yes" if result.detected_sections.get(key, False) else "no"
        lines.append(f"- {label}: {mark}")
    lines.extend(["", "## Review Findings", ""])
    if not result.findings:
        lines.append("No blocking thesis-finalization issues found by the current checks.")
    for finding in result.findings:
        location = f"line {finding.line}" if finding.line else "document-level"
        lines.extend(
            [
                f"### {severity_label(finding.severity)} {finding.code}",
                "",
                f"- Location: {location}",
                f"- Problem: {finding.message}",
            ]
        )
        if finding.evidence:
            lines.append(f"- Evidence: `{finding.evidence}`")
        if finding.suggestion:
            lines.append(f"- Suggested fix: {finding.suggestion}")
        lines.append("")
    lines.extend(
        [
            "## Final Thesis Completion Plan",
            "",
            "1. Lock the research question and final title before rewriting chapters.",
            "2. Build a literature matrix from real sources before expanding the literature review.",
            "3. Map every method claim to a data source, sample, material, case, or experiment record.",
            "4. Draft result chapters only after verified data or user-provided findings exist.",
            "5. Add limitations, ethics notes, and reference verification before final formatting.",
            "",
            "## Materials Needed From User",
            "",
            "- Final school template or formatting requirements.",
            "- Verified reference list or source PDFs/links.",
            "- Data, interview notes, survey results, cases, experiment logs, or other evidence.",
            "- Advisor comments, if available.",
        ]
    )
    return "\n".join(lines)


def render_text(result: AuditResult) -> str:
    lines = [
        f"Thesis Doctor: {status(result)}",
        f"Input: {result.input_path}",
        f"Stage: {result.stage}",
        f"Readiness: {result.readiness_score}/100",
        f"Findings: {result.error_count} blocking, {result.warning_count} major, {result.info_count} info",
        "",
    ]
    for finding in result.findings:
        location = f"line {finding.line}" if finding.line else "document"
        lines.append(f"[{finding.severity.upper()}] {finding.code} {location}")
        lines.append(f"  {finding.message}")
        if finding.evidence:
            lines.append(f"  Evidence: {finding.evidence}")
        if finding.suggestion:
            lines.append(f"  Fix: {finding.suggestion}")
        lines.append("")
    if not result.findings:
        lines.append("No blocking thesis-finalization issues found by the current checks.")
    return "\n".join(lines).rstrip() + "\n"


def render_json(result: AuditResult) -> str:
    payload = {
        "status": status(result),
        "input": result.input_path,
        "stage": result.stage,
        "readiness_score": result.readiness_score,
        "char_count": result.char_count,
        "detected_sections": result.detected_sections,
        "summary": {
            "blocking": result.error_count,
            "major": result.warning_count,
            "info": result.info_count,
        },
        "findings": [asdict(finding) for finding in result.findings],
    }
    return json.dumps(payload, ensure_ascii=False, indent=2)


def render_scaffold(result: AuditResult, source_text: str) -> str:
    title_match = re.search(r"(论文题目|题目|标题)[:：\s]*(.+)", source_text)
    title = normalize(title_match.group(2)) if title_match else "（需确认论文题目）"
    lines = [
        f"# {title}",
        "",
        "> 生成说明：该终稿骨架只基于已有开题/中期材料生成，不包含虚构数据、虚构参考文献或虚构结论。",
        "",
        "## 摘要",
        "",
        "（待写：研究目的、方法、数据来源、主要发现、结论。没有真实结果前不得填写发现和结论。）",
        "",
        "## 第一章 绪论",
        "",
        "### 1.1 研究背景与意义",
        "",
        "（根据已有材料整理；需要补充可核验证据和政策/行业/理论背景。）",
        "",
        "### 1.2 研究问题与研究目标",
        "",
        "（将开题报告中的研究目标收敛为 1-3 个可回答问题。）",
        "",
        "### 1.3 研究思路与论文结构",
        "",
        "（说明全文章节逻辑。）",
        "",
        "## 第二章 文献综述",
        "",
        "（基于真实文献建立主题矩阵：作者、年份、方法、结论、不足、与本文关系。）",
        "",
        "## 第三章 研究设计",
        "",
        "### 3.1 研究对象与数据来源",
        "",
        "（填写真实数据、样本、案例、访谈、问卷或材料来源。）",
        "",
        "### 3.2 研究方法",
        "",
        "（说明方法选择理由、步骤、工具和可复现性。）",
        "",
        "### 3.3 伦理与数据处理",
        "",
        "（涉及人类参与者、问卷、访谈或隐私数据时必须补充。）",
        "",
        "## 第四章 结果与分析",
        "",
        "（只有在用户提供真实数据或阶段成果后才能写。当前不得虚构结果。）",
        "",
        "## 第五章 讨论",
        "",
        "（把结果与文献综述对话，说明一致、不一致和可能原因。）",
        "",
        "## 第六章 结论与建议",
        "",
        "（总结回答研究问题，写明贡献、局限和未来研究。）",
        "",
        "## 参考文献",
        "",
        "（只放真实可核验来源；不得生成不存在的文献。）",
        "",
        "## 附录",
        "",
        "（问卷、访谈提纲、编码表、数据处理步骤等。）",
        "",
        "## 当前审查摘要",
        "",
        f"- Stage: {result.stage}",
        f"- Readiness score: {result.readiness_score}/100",
        f"- Blocking issues: {result.error_count}",
        f"- Major issues: {result.warning_count}",
    ]
    return "\n".join(lines)


def write_output(content: str, output: Optional[Path]) -> None:
    if output is None:
        print(content)
        return
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(content + ("\n" if not content.endswith("\n") else ""), encoding="utf-8-sig")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="thesis-doctor",
        description="Audit Chinese thesis proposal or midterm reports and generate final-thesis completion plans.",
    )
    parser.add_argument("--version", action="version", version=f"thesis-doctor {VERSION}")
    subparsers = parser.add_subparsers(dest="command", required=True)

    audit = subparsers.add_parser("audit", help="Audit a proposal, midterm report, or thesis draft.")
    audit.add_argument("--input", required=True, help="Input .md, .txt, or .docx file.")
    audit.add_argument("--stage", choices=("auto", "proposal", "midterm", "final"), default="auto")
    audit.add_argument("--format", choices=("text", "markdown", "json"), default="text")
    audit.add_argument("--output", help="Write report to file.")
    audit.add_argument("--fail-level", choices=("error", "warning", "none"), default="error")

    scaffold = subparsers.add_parser("scaffold", help="Generate a final thesis scaffold from the input material.")
    scaffold.add_argument("--input", required=True, help="Input .md, .txt, or .docx file.")
    scaffold.add_argument("--stage", choices=("auto", "proposal", "midterm", "final"), default="auto")
    scaffold.add_argument("--output", help="Write scaffold to file.")
    return parser


def exit_code(result: AuditResult, fail_level: str) -> int:
    if fail_level == "none":
        return 0
    if result.error_count:
        return 1
    if fail_level == "warning" and result.warning_count:
        return 1
    return 0


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        text = read_input(Path(args.input))
        result = audit_text(text, Path(args.input), getattr(args, "stage", "auto"))
    except Exception as exc:
        print(f"thesis-doctor: {exc}", file=sys.stderr)
        return 2

    if args.command == "audit":
        if args.format == "json":
            content = render_json(result)
        elif args.format == "markdown":
            content = render_markdown(result)
        else:
            content = render_text(result)
        write_output(content, Path(args.output) if args.output else None)
        return exit_code(result, args.fail_level)

    if args.command == "scaffold":
        content = render_scaffold(result, text)
        write_output(content, Path(args.output) if args.output else None)
        return 0

    parser.error(f"Unknown command: {args.command}")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
