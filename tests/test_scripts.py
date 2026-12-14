#!/usr/bin/env python3
"""Regression tests for executive-weekly-report scripts, templates, and hygiene."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"

SAMPLE_DATA = {
    "project_name": "企业核心业务平台二期",
    "period": "2026.12.07 - 2026.12.13",
    "reporter": "项目交付组",
    "audience": "公司管理层 / 客户对接人",
    "overall_status": "本周完成核心审批模块上线验证及跨系统接口联调，整体进度符合里程碑计划；1 项第三方鉴权回调配置仍待客户侧确认。",
    "progress_groups": [
        {
            "theme": "核心功能开发与上线保障",
            "items": [
                "审批工作流与退回重提功能完成正式环境发布，核心路径运行稳定（完成度 100%）。",
                "台账统计页查询性能与筛选体验完成优化，列表加载时间缩短至 1 秒内。"
            ]
        },
        {
            "theme": "跨系统联动与验收准备",
            "items": [
                "与旧版核心系统完成历史单据同步联调，首批 5,000 条样本校验一致。",
                "结合最新评审意见修订完善验收测试方案，已形成可签字评审稿。"
            ]
        }
    ],
    "next_week_plan": [
        "完成统一身份中心回调白名单配置并关闭鉴权联调阻塞项。",
        "组织业务部门开展 UAT 验收演练，收集并闭环首批意见。",
        "冻结验收报告与运维手册终稿，确认正式切换窗口。"
    ],
    "risks": [
        {
            "item": "统一身份中心生产回调白名单未开通",
            "owner": "客户信息中心（张工）",
            "severity": "blocked",
            "badge": "【持续阻塞】",
            "impact_and_action": "已连续 2 周待开通，当前阻塞单点登录模块生产联调，影响下周 UAT 启动；建议周三前确认开通时点。"
        },
        {
            "item": "历史数据清洗字段口径待确认",
            "owner": "业务运营组",
            "severity": "pending",
            "badge": "【持续待定】",
            "impact_and_action": "旧版系统 3 个扩展字段映射规则尚未拍板，影响全量迁移脚本定稿；建议周二评审会上确认。"
        }
    ]
}


def run_cmd(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


class WeeklyReportScriptsTests(unittest.TestCase):
    def test_extract_previous_report_supports_markdown_and_pdf(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            md = root / "last-week.md"
            md.write_text("# 上周周报\n- 验收测试方案初稿已完成\n", encoding="utf-8")
            res = run_cmd([sys.executable, str(SCRIPTS / "extract_previous_report.py"), str(md)])
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn("验收测试方案初稿已完成", res.stdout)

    def test_render_html_fallback_and_css_contract(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data_path = root / "data.json"
            html_out = root / "report.html"
            data_path.write_text(json.dumps(SAMPLE_DATA, ensure_ascii=False), encoding="utf-8")

            res = run_cmd([
                sys.executable,
                str(SCRIPTS / "render_weekly_pdf.py"),
                "--data", str(data_path),
                "--html-out", str(html_out),
                "--theme", "formal-bw",
                "--backend", "html-only",
            ])
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertTrue(html_out.is_file())
            html = html_out.read_text(encoding="utf-8")
            self.assertIn("color: #FFFFFF !important", html)
            self.assertIn("【持续阻塞】", html)
            self.assertNotIn("Page 1 of 1", html)

    def test_render_and_validate_single_page_pdf_end_to_end(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data_path = root / "data.json"
            html_out = root / "report.html"
            pdf_out = root / "report.pdf"
            data_path.write_text(json.dumps(SAMPLE_DATA, ensure_ascii=False), encoding="utf-8")

            render = run_cmd([
                sys.executable,
                str(SCRIPTS / "render_weekly_pdf.py"),
                "--data", str(data_path),
                "--html-out", str(html_out),
                "--pdf-out", str(pdf_out),
                "--theme", "formal-bw",
            ])
            self.assertEqual(render.returncode, 0, render.stdout + render.stderr)
            self.assertTrue(pdf_out.is_file())

            validate = run_cmd([
                sys.executable,
                str(SCRIPTS / "validate_onepage_pdf.py"),
                str(pdf_out),
                "--html", str(html_out),
            ])
            self.assertEqual(validate.returncode, 0, validate.stdout + validate.stderr)
            self.assertIn("pages=1", validate.stdout)
            self.assertIn("result=passed", validate.stdout)

            # Also verify PDF extraction reads back the generated PDF cleanly
            ext = run_cmd([sys.executable, str(SCRIPTS / "extract_previous_report.py"), str(pdf_out)])
            self.assertEqual(ext.returncode, 0, ext.stderr)
            self.assertIn("企业核心业务平台二期", ext.stdout)

    def test_validator_rejects_multipage_overflow_pdf(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            bloated = dict(SAMPLE_DATA)
            bloated["progress_groups"] = [
                {
                    "theme": f"业务模块 {i}",
                    "items": [f"完成核心功能交付与联调验证，覆盖第 {j} 项业务子场景并输出详尽测试结论。" * 3 for j in range(1, 7)]
                }
                for i in range(1, 7)
            ]
            data_path = root / "bloated.json"
            pdf_out = root / "bloated.pdf"
            data_path.write_text(json.dumps(bloated, ensure_ascii=False), encoding="utf-8")

            render = run_cmd([
                sys.executable,
                str(SCRIPTS / "render_weekly_pdf.py"),
                "--data", str(data_path),
                "--pdf-out", str(pdf_out),
            ])
            self.assertEqual(render.returncode, 0, render.stdout + render.stderr)

            validate = run_cmd([sys.executable, str(SCRIPTS / "validate_onepage_pdf.py"), str(pdf_out)])
            self.assertNotEqual(validate.returncode, 0, "Multi-page PDF must fail single-page validation")
            self.assertIn("exceeds 1-page limit", validate.stderr)

    def test_zero_private_hardcoding_across_skill(self):
        forbidden = ["郭老师", "产品检验", "/grill me"]
        for path in ROOT.rglob("*"):
            if not path.is_file() or path.suffix.lower() in {".pdf", ".png", ".pyc"} or path == Path(__file__):
                continue
            text = path.read_text(encoding="utf-8", errors="ignore")
            for term in forbidden:
                self.assertNotIn(term, text, f"Private hardcoded term '{term}' found in {path}")


if __name__ == "__main__":
    unittest.main()
