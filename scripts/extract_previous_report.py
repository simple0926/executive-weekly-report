#!/usr/bin/env python3
"""Extract text from a previous weekly report (PDF / Markdown / TXT) or collect recent git commits."""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import unicodedata
from pathlib import Path


def normalize_text(text: str) -> str:
    return unicodedata.normalize("NFKC", text).strip()


def extract_pdf_text(path: Path) -> str:
    try:
        from pypdf import PdfReader  # type: ignore

        reader = PdfReader(str(path))
        chunks = []
        for idx, page in enumerate(reader.pages, start=1):
            text = normalize_text(page.extract_text() or "")
            chunks.append(f"--- Page {idx} ---\n{text}")
        return "\n\n".join(chunks).strip()
    except ImportError:
        pass

    try:
        import pdfplumber  # type: ignore

        chunks = []
        with pdfplumber.open(str(path)) as pdf:
            for idx, page in enumerate(pdf.pages, start=1):
                text = normalize_text(page.extract_text() or "")
                chunks.append(f"--- Page {idx} ---\n{text}")
        return "\n\n".join(chunks).strip()
    except ImportError:
        pass

    pdftotext = shutil.which("pdftotext")
    if pdftotext:
        res = subprocess.run([pdftotext, str(path), "-"], capture_output=True, text=True)
        if res.returncode == 0:
            return normalize_text(res.stdout)
        raise RuntimeError(f"pdftotext failed: {res.stderr.strip()}")

    raise RuntimeError(
        "No PDF text extractor available. Install pypdf (`pip install pypdf`), pdfplumber, or poppler (`pdftotext`)."
    )


def collect_git_log(repo: Path, days: int) -> str:
    cmd = [
        "git",
        "-C",
        str(repo),
        "log",
        f"--since={days}.days",
        "--no-merges",
        "--pretty=format:- [%ad] %s (%an)",
        "--date=short",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"git log failed: {res.stderr.strip()}")
    return res.stdout.strip() or "(No commits found in the requested window)"


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Extract previous weekly report text (PDF/MD/TXT) or collect recent git commits."
    )
    parser.add_argument("input", nargs="?", type=Path, help="Path to previous weekly report (.pdf, .md, .txt)")
    parser.add_argument("--git-log", type=int, metavar="DAYS", help="Collect git commits from the past N days")
    parser.add_argument("--repo", type=Path, default=Path("."), help="Git repository path when using --git-log")
    args = parser.parse_args()

    if not args.input and not args.git_log:
        parser.error("Provide an input file path or --git-log DAYS")

    try:
        outputs = []
        if args.input:
            if not args.input.is_file():
                print(f"ERROR: file not found: {args.input}", file=sys.stderr)
                return 2
            suffix = args.input.suffix.lower()
            if suffix == ".pdf":
                outputs.append(extract_pdf_text(args.input))
            else:
                outputs.append(args.input.read_text(encoding="utf-8").strip())
        if args.git_log:
            outputs.append(f"## Git Commits (Last {args.git_log} Days)\n" + collect_git_log(args.repo, args.git_log))
        print("\n\n".join(part for part in outputs if part))
        return 0
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
