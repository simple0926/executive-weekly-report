#!/usr/bin/env python3
"""Render structured weekly report JSON into a self-contained 1-page HTML and formal PDF."""

from __future__ import annotations

import argparse
import html
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
TEMPLATE_PATH = SKILL_ROOT / "assets" / "formal-onepage.html"

THEMES = {
    "formal-bw": {
        "COLOR_INK": "#000000",
        "COLOR_ACCENT": "#000000",
        "COLOR_MUTED": "#333333",
        "COLOR_BORDER": "#000000",
        "COLOR_THEAD_BG": "#000000",
        "COLOR_ROW_ALT": "#FAFAFA",
    },
    "consulting-slate": {
        "COLOR_INK": "#1E293B",
        "COLOR_ACCENT": "#0F172A",
        "COLOR_MUTED": "#475569",
        "COLOR_BORDER": "#CBD5E1",
        "COLOR_THEAD_BG": "#1E293B",
        "COLOR_ROW_ALT": "#F8FAFC",
    },
    "executive-navy": {
        "COLOR_INK": "#111827",
        "COLOR_ACCENT": "#0F2942",
        "COLOR_MUTED": "#4B5563",
        "COLOR_BORDER": "#1F3A56",
        "COLOR_THEAD_BG": "#0F2942",
        "COLOR_ROW_ALT": "#F4F7FA",
    },
}

DENSITIES = {
    "normal": {
        "PAGE_MARGIN": "12mm 14mm",
        "BASE_FONT_SIZE": "10pt",
        "LINE_HEIGHT": "1.48",
        "TITLE_FONT_SIZE": "16pt",
        "META_FONT_SIZE": "9pt",
        "HEADING_FONT_SIZE": "11pt",
        "TABLE_FONT_SIZE": "9.2pt",
        "SECTION_GAP": "11px",
        "GROUP_GAP": "7px",
        "ITEM_GAP": "3px",
        "CELL_PAD": "5px 7px",
    },
    "compact": {
        "PAGE_MARGIN": "9mm 12mm",
        "BASE_FONT_SIZE": "9pt",
        "LINE_HEIGHT": "1.35",
        "TITLE_FONT_SIZE": "14.5pt",
        "META_FONT_SIZE": "8.4pt",
        "HEADING_FONT_SIZE": "10pt",
        "TABLE_FONT_SIZE": "8.5pt",
        "SECTION_GAP": "7px",
        "GROUP_GAP": "4px",
        "ITEM_GAP": "2px",
        "CELL_PAD": "3.5px 6px",
    },
}


def esc(value: str) -> str:
    return html.escape(str(value or "").strip(), quote=True)


def build_html(data: dict, profile: dict, theme_name: str, density_name: str) -> str:
    if theme_name not in THEMES:
        raise ValueError(f"Unknown theme '{theme_name}'. Choose from: {', '.join(THEMES)}")
    if density_name not in DENSITIES:
        raise ValueError(f"Unknown density '{density_name}'. Choose from: {', '.join(DENSITIES)}")

    project_name = data.get("project_name") or profile.get("project_name") or "项目"
    title_suffix = profile.get("report_title_suffix", "项目周报")
    title = data.get("report_title") or (
        project_name if project_name.endswith("周报") else f"{project_name}{title_suffix}"
    )
    period = data.get("period", "")
    reporter = data.get("reporter", "")
    audience = data.get("audience") or profile.get("audience", "")

    meta_parts = []
    if period:
        meta_parts.append(f"<span>汇报周期：{esc(period)}</span>")
    if reporter:
        meta_parts.append(f"<span>汇报方：{esc(reporter)}</span>")
    if audience:
        meta_parts.append(f"<span>汇报对象：{esc(audience)}</span>")

    progress_blocks = []
    for group in data.get("progress_groups", []):
        g_theme = esc(group.get("theme", ""))
        items_html = "".join(f"<li>{esc(item)}</li>" for item in group.get("items", []) if str(item).strip())
        progress_blocks.append(
            f'<div class="progress-group"><p class="group-title">{g_theme}</p>'
            f'<ul class="bullet-list">{items_html}</ul></div>'
        )

    plan_items = "".join(
        f"<li>{esc(item)}</li>" for item in data.get("next_week_plan", []) if str(item).strip()
    )
    plan_html = f'<ol class="plan-list">{plan_items}</ol>'

    risks = data.get("risks", [])
    if risks:
        rows = []
        for r in risks:
            severity = str(r.get("severity", "normal")).lower()
            badge = str(r.get("badge", "")).strip()
            impact = str(r.get("impact_and_action", "")).strip()

            if not badge:
                if severity == "blocked" and not impact.startswith("【"):
                    badge = "【持续阻塞】"
                elif severity == "pending" and not impact.startswith("【"):
                    badge = "【持续待定】"
                elif severity == "watch" and not impact.startswith("【"):
                    badge = "【关注】"

            badge_html = ""
            if badge:
                cls = {
                    "blocked": "badge-blocked",
                    "pending": "badge-pending",
                    "watch": "badge-watch",
                }.get(severity, "badge-watch")
                badge_html = f'<span class="{cls}">{esc(badge)}</span>'
                if impact.startswith(badge):
                    impact = impact[len(badge):].lstrip()

            rows.append(
                "<tr>"
                f'<td class="col-item">{esc(r.get("item", ""))}</td>'
                f'<td class="col-owner">{esc(r.get("owner", ""))}</td>'
                f'<td class="col-impact">{badge_html}{esc(impact)}</td>'
                "</tr>"
            )
        risk_html = (
            '<table class="risk-table">'
            "<thead><tr>"
            '<th class="col-item">事项</th>'
            '<th class="col-owner">需配合方</th>'
            '<th class="col-impact">影响及措施</th>'
            "</tr></thead>"
            f'<tbody>{"".join(rows)}</tbody>'
            "</table>"
        )
    else:
        risk_html = '<p class="no-risk">本周暂无阻塞性风险或待协调事项。</p>'

    template = TEMPLATE_PATH.read_text(encoding="utf-8")
    tokens = {}
    tokens.update(THEMES[theme_name])
    tokens.update(DENSITIES[density_name])
    tokens.update({
        "TITLE": esc(title),
        "META_HTML": "".join(meta_parts),
        "OVERALL_STATUS": esc(data.get("overall_status", "")),
        "PROGRESS_HTML": "".join(progress_blocks),
        "PLAN_HTML": plan_html,
        "RISK_HTML": risk_html,
    })

    rendered = template
    for key, val in tokens.items():
        rendered = rendered.replace(f"{{{{{key}}}}}", val)
    return rendered


def find_chrome_binary() -> str | None:
    candidates = [
        shutil.which("google-chrome"),
        shutil.which("chromium"),
        shutil.which("chromium-browser"),
        shutil.which("microsoft-edge"),
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
    ]
    for candidate in candidates:
        if candidate and Path(candidate).is_file():
            return candidate
    return None


def render_with_playwright(html_path: Path, pdf_out: Path, preview_png: Path | None) -> bool:
    try:
        from playwright.sync_api import sync_playwright  # type: ignore
    except ImportError:
        return False

    with sync_playwright() as p:
        browser = p.chromium.launch()
        try:
            page = browser.new_page(viewport={"width": 840, "height": 1188}, device_scale_factor=2)
            page.goto(html_path.resolve().as_uri(), wait_until="load")
            if preview_png:
                preview_png.parent.mkdir(parents=True, exist_ok=True)
                sheet = page.locator(".sheet")
                if sheet.count() > 0:
                    sheet.first.screenshot(path=str(preview_png))
                else:
                    page.screenshot(path=str(preview_png), full_page=True)
            page.emulate_media(media="print")
            page.pdf(
                path=str(pdf_out),
                format="A4",
                print_background=True,
                display_header_footer=False,
                prefer_css_page_size=True,
            )
        finally:
            browser.close()
    return pdf_out.is_file()


def render_with_chrome(html_path: Path, pdf_out: Path) -> bool:
    binary = find_chrome_binary()
    if not binary:
        return False
    cmd = [
        binary,
        "--headless=new",
        "--disable-gpu",
        "--no-pdf-header-footer",
        f"--print-to-pdf={pdf_out.resolve()}",
        html_path.resolve().as_uri(),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    return res.returncode == 0 and pdf_out.is_file()


def render_with_weasyprint(html_path: Path, pdf_out: Path) -> bool:
    wp = shutil.which("weasyprint")
    if not wp:
        return False
    res = subprocess.run([wp, str(html_path), str(pdf_out)], capture_output=True, text=True)
    return res.returncode == 0 and pdf_out.is_file()


def main() -> int:
    parser = argparse.ArgumentParser(description="Render weekly report JSON into formal 1-page HTML and PDF.")
    parser.add_argument("--data", required=True, type=Path, help="Path to weekly report JSON file")
    parser.add_argument("--profile", type=Path, help="Optional project-profile.json path")
    parser.add_argument("--html-out", type=Path, help="Optional output path for standalone printable HTML")
    parser.add_argument("--pdf-out", type=Path, help="Output path for single-page PDF")
    parser.add_argument("--preview-png", type=Path, help="Optional PNG preview path for visual QA")
    parser.add_argument("--theme", choices=list(THEMES.keys()), help="Visual theme (defaults to profile or formal-bw)")
    parser.add_argument("--density", choices=list(DENSITIES.keys()), default="normal", help="Spacing density")
    parser.add_argument(
        "--backend",
        choices=["auto", "playwright", "chrome", "weasyprint", "html-only"],
        default="auto",
        help="Rendering backend",
    )
    parser.add_argument(
        "--allow-html-fallback",
        action="store_true",
        help="Succeed with printable HTML output if no PDF backend is installed",
    )
    args = parser.parse_args()

    if not args.data.is_file():
        print(f"ERROR: data file not found: {args.data}", file=sys.stderr)
        return 2

    data = json.loads(args.data.read_text(encoding="utf-8"))
    profile = {}
    if args.profile:
        if not args.profile.is_file():
            print(f"ERROR: profile file not found: {args.profile}", file=sys.stderr)
            return 2
        profile = json.loads(args.profile.read_text(encoding="utf-8"))

    theme_name = args.theme or profile.get("default_theme") or "formal-bw"
    rendered_html = build_html(data, profile, theme_name, args.density)

    if args.html_out:
        args.html_out.parent.mkdir(parents=True, exist_ok=True)
        args.html_out.write_text(rendered_html, encoding="utf-8")
        html_path = args.html_out
        temp_ctx = None
    else:
        temp_ctx = tempfile.TemporaryDirectory()
        html_path = Path(temp_ctx.name) / "weekly-report.html"
        html_path.write_text(rendered_html, encoding="utf-8")

    try:
        if args.backend == "html-only" or not args.pdf_out:
            print(f"backend=html-only")
            print(f"theme={theme_name}")
            print(f"density={args.density}")
            print(f"html={html_path}")
            return 0

        args.pdf_out.parent.mkdir(parents=True, exist_ok=True)
        used_backend = None

        order = (
            ["playwright", "chrome", "weasyprint"]
            if args.backend == "auto"
            else [args.backend]
        )
        for candidate in order:
            try:
                if candidate == "playwright" and render_with_playwright(html_path, args.pdf_out, args.preview_png):
                    used_backend = "playwright"
                    break
                if candidate == "chrome" and render_with_chrome(html_path, args.pdf_out):
                    used_backend = "chrome"
                    break
                if candidate == "weasyprint" and render_with_weasyprint(html_path, args.pdf_out):
                    used_backend = "weasyprint"
                    break
            except Exception as exc:
                print(f"WARN: backend '{candidate}' failed: {exc}", file=sys.stderr)

        if not used_backend:
            if args.allow_html_fallback:
                fallback_html = args.html_out or args.pdf_out.with_suffix(".html")
                fallback_html.write_text(rendered_html, encoding="utf-8")
                print("backend=html-fallback")
                print(f"html={fallback_html}")
                print("NOTE: No headless PDF backend detected. Open the HTML in a browser -> Print -> Save as PDF (disable Headers & Footers).")
                return 0
            print(
                "ERROR: No working PDF backend found (tried Playwright Chromium, system Chrome/Edge, WeasyPrint). "
                "Install playwright (`pip install playwright && playwright install chromium`) or rerun with --allow-html-fallback.",
                file=sys.stderr,
            )
            return 1

        print(f"backend={used_backend}")
        print(f"theme={theme_name}")
        print(f"density={args.density}")
        if args.html_out:
            print(f"html={args.html_out}")
        print(f"pdf={args.pdf_out}")
        if args.preview_png and args.preview_png.is_file():
            print(f"preview_png={args.preview_png}")
        return 0
    finally:
        if temp_ctx is not None:
            temp_ctx.cleanup()


if __name__ == "__main__":
    raise SystemExit(main())
