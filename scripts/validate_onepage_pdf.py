#!/usr/bin/env python3
"""Validate that a rendered weekly report PDF strictly fits on 1 page and follows layout contracts."""

from __future__ import annotations

import argparse
import re
import sys
import unicodedata
from pathlib import Path


def inspect_pdf(pdf_path: Path) -> tuple[int, str]:
    try:
        from pypdf import PdfReader  # type: ignore

        reader = PdfReader(str(pdf_path))
        pages = len(reader.pages)
        text = unicodedata.normalize(
            "NFKC", "\n".join((p.extract_text() or "") for p in reader.pages)
        ).strip()
        return pages, text
    except ImportError:
        raw = pdf_path.read_bytes()
        # Fallback pure-stdlib page count heuristic
        pages = len(re.findall(rb"/Type\s*/Page\b(?!s)", raw))
        return pages, ""


def validate_html_contract(html_path: Path) -> list[str]:
    errors = []
    text = html_path.read_text(encoding="utf-8")
    if re.search(r"https?://", text, re.I):
        # Allow only schema/doctype-free external URL check inside style/script/link
        for match in re.finditer(r"""(?:src|href)\s*=\s*['"]((?:https?:)?//[^'"]+)['"]""", text, re.I):
            errors.append(f"external dependency in HTML: {match.group(1)}")
        for match in re.finditer(r"url\(\s*['\"]?((?:https?:)?//[^)'\"\s]+)", text, re.I):
            errors.append(f"external CSS URL in HTML: {match.group(1)}")

    if "table.risk-table thead th" in text:
        if not re.search(r"color:\s*#ffffff\s*!important", text, re.I):
            errors.append("risk table header missing explicit pure-white (#FFFFFF !important) text rule")

    if re.search(r"Page\s+1\s+of\s+1", text, re.I):
        errors.append("HTML contains forbidden footer text 'Page 1 of 1'")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify 1-page weekly report PDF boundaries and layout hygiene.")
    parser.add_argument("pdf", type=Path, help="Path to rendered PDF")
    parser.add_argument("--html", type=Path, help="Optional source HTML path to check CSS & zero-external-link rules")
    parser.add_argument("--require", action="append", default=[], help="Text that must appear in extracted PDF text")
    args = parser.parse_args()

    if not args.pdf.is_file():
        print(f"ERROR: PDF not found: {args.pdf}", file=sys.stderr)
        return 2

    size = args.pdf.stat().st_size
    if size == 0:
        print(f"ERROR: PDF is empty (0 bytes): {args.pdf}", file=sys.stderr)
        return 1

    pages, extracted_text = inspect_pdf(args.pdf)
    errors = []

    if pages < 1:
        errors.append("could not detect any valid PDF pages")
    elif pages > 1:
        errors.append(
            f"PDF has {pages} pages and exceeds 1-page limit; tighten copy or re-render with --density compact"
        )

    if extracted_text:
        if re.search(r"Page\s+1\s+of\s+1", extracted_text, re.I):
            errors.append("PDF contains forbidden footer 'Page 1 of 1'")
        for required in args.require:
            if required not in extracted_text:
                errors.append(f"missing required text in PDF: {required}")

    if args.html:
        if not args.html.is_file():
            errors.append(f"HTML file not found: {args.html}")
        else:
            errors.extend(validate_html_contract(args.html))

    print(f"file={args.pdf}")
    print(f"bytes={size}")
    print(f"pages={pages}")
    print(f"text_chars={len(extracted_text)}")

    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        print("result=failed")
        return 1

    print("result=passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
