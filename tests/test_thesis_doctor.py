import importlib.util
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = ROOT / "skill" / "thesis-doctor" / "scripts" / "thesis_doctor.py"
SPEC = importlib.util.spec_from_file_location("thesis_doctor", MODULE_PATH)
thesis_doctor = importlib.util.module_from_spec(SPEC)
sys.modules["thesis_doctor"] = thesis_doctor
SPEC.loader.exec_module(thesis_doctor)


class ThesisDoctorTests(unittest.TestCase):
    def test_proposal_with_missing_method_and_refs_is_blocked(self):
        text = (
            "# 开题报告\n\n"
            "论文题目：平台经济中的劳动者权益研究\n\n"
            "## 研究背景与意义\n"
            "平台经济发展迅速，劳动者权益保护成为重要议题。\n\n"
            "## 研究目标\n"
            "分析问题并提出建议。\n"
        )

        result = thesis_doctor.audit_text(text, Path("proposal.md"), "proposal")
        codes = {finding.code for finding in result.findings}

        self.assertEqual(result.stage, "proposal")
        self.assertIn("TD001", codes)
        self.assertIn("TD003", codes)
        self.assertEqual(thesis_doctor.status(result), "BLOCKED")

    def test_midterm_with_data_ethics_and_refs_has_no_blocking_errors(self):
        text = (
            "论文题目：AI 工具与自主学习\n\n"
            "## 研究背景\n背景内容足够明确。\n\n"
            "## 文献综述\n已有文献讨论自我调节学习和 AI 教育应用。\n\n"
            "## 研究问题\n问题一，问题二。\n\n"
            "## 研究方法\n问卷调查和访谈。\n\n"
            "## 数据来源与样本\n已回收问卷 120 份，访谈 8 人，所有访谈获得知情同意并匿名处理。\n\n"
            "## 已完成工作\n完成问卷和访谈。\n\n"
            "## 初步结果\n结果表明学生常用 AI 进行资料解释。\n\n"
            "## 下一步计划\n继续分析数据。\n\n"
            "## 参考文献\n"
            "[1] Zimmerman B J. Theory Into Practice, 2002.\n"
            "[2] Pintrich P R. Handbook of self-regulation, 2000.\n"
            "[3] Holmes W. Artificial intelligence in education, 2019.\n"
            "[4] Luckin R. Intelligence unleashed, 2016.\n"
            "[5] Kasneci E. Learning and Individual Differences, 2023.\n"
        )

        result = thesis_doctor.audit_text(text, Path("midterm.md"), "midterm")

        self.assertEqual(result.error_count, 0)
        self.assertNotEqual(thesis_doctor.status(result), "BLOCKED")

    def test_integrity_placeholder_is_blocking(self):
        text = (
            "## 研究背景\n背景。\n"
            "## 文献综述\n待补充。\n"
            "## 研究问题\n问题。\n"
            "## 研究方法\n方法。\n"
            "## 参考文献\n[1] A, 2020.\n[2] B, 2021.\n[3] C, 2022.\n[4] D, 2023.\n[5] E, 2024.\n"
        )

        result = thesis_doctor.audit_text(text, Path("proposal.md"), "proposal")
        codes = {finding.code for finding in result.findings}

        self.assertIn("TD004", codes)
        self.assertGreaterEqual(result.error_count, 1)

    def test_result_claim_without_data_warns(self):
        text = (
            "## 研究背景\n背景。\n"
            "## 文献综述\n综述。\n"
            "## 研究问题\n问题。\n"
            "## 研究方法\n方法。\n"
            "结果表明该路径有效。\n"
            "## 参考文献\n[1] A, 2020.\n[2] B, 2021.\n[3] C, 2022.\n[4] D, 2023.\n[5] E, 2024.\n"
        )

        result = thesis_doctor.audit_text(text, Path("proposal.md"), "proposal")
        codes = {finding.code for finding in result.findings}

        self.assertIn("TD005", codes)

    def test_method_plan_does_not_count_as_collected_data(self):
        text = (
            "## 研究背景\n背景。\n"
            "## 文献综述\n综述。\n"
            "## 研究问题\n问题。\n"
            "## 研究方法\n本研究计划采用问卷调查法和访谈法。\n"
            "## 进度安排\n计划后续收集数据。\n"
            "## 参考文献\n[1] A, 2020.\n[2] B, 2021.\n[3] C, 2022.\n[4] D, 2023.\n[5] E, 2024.\n"
        )

        result = thesis_doctor.audit_text(text, Path("proposal.md"), "proposal")

        self.assertFalse(result.detected_sections["data"])

    def test_docx_text_extraction(self):
        xml = (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
            "<w:body><w:p><w:r><w:t>论文题目：测试</w:t></w:r></w:p>"
            "<w:p><w:r><w:t>研究背景</w:t></w:r></w:p></w:body></w:document>"
        )
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "demo.docx"
            with zipfile.ZipFile(path, "w") as archive:
                archive.writestr("word/document.xml", xml)

            text = thesis_doctor.read_input(path)

            self.assertIn("论文题目：测试", text)
            self.assertIn("研究背景", text)

    def test_scaffold_keeps_no_fabrication_warning(self):
        text = "论文题目：测试论文\n## 研究背景\n背景。\n## 参考文献\n[1] A, 2020."
        result = thesis_doctor.audit_text(text, Path("proposal.md"), "proposal")
        scaffold = thesis_doctor.render_scaffold(result, text)

        self.assertIn("不得虚构结果", scaffold)
        self.assertIn("不得生成不存在的文献", scaffold)


if __name__ == "__main__":
    unittest.main()
