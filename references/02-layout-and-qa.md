# Layout Contract & Post-Render QA

Load during Step 4 when rendering and verifying the final PDF.

## 1. Visual Themes (`--theme`)
- **`formal-bw` (default)**: Pure black (`#000000`) titles, left section accent bars, and table borders; pure black table header (`#000000`) with forced pure white (`#FFFFFF !important`) text across all 3 columns; zero horizontal divider lines under headings; zero page footers or page numbers (`Page 1 of 1`); red (`#B91C1C`) / amber (`#B45309`) reserved strictly for risk warning badges (`【持续阻塞】`, `【持续待定】`).
- **`consulting-slate`**: Deep slate (`#1E293B`) headings and headers with crisp `#CBD5E1` borders for B2B/consulting teams.
- **`executive-navy`**: Corporate navy (`#0F2942`) accents and headers for leadership briefings.

## 2. Multi-Backend Rendering & Fallback
`scripts/render_weekly_pdf.py` probes backends automatically (`--backend auto`):
1. **Playwright Chromium** (preferred: supports both exact A4 PDF and `--preview-png` visual QA screenshot).
2. **System Chrome / Edge / Chromium headless** (`--no-pdf-header-footer --print-to-pdf`).
3. **WeasyPrint CLI** (`weasyprint`).
4. **Printable HTML fallback** (`--allow-html-fallback`): when no headless PDF engine exists on the host, outputs a standalone A4-ready HTML file with print instructions (browser Print → Save as PDF → disable Headers & Footers).

## 3. Mandatory 1-Page Gate & Visual Inspection
1. Run `scripts/validate_onepage_pdf.py <pdf> --html <html_out>`.
2. If `pages > 1`:
   - First trim redundant adjectives/filler phrases without deleting core risks or cross-system updates.
   - Re-render with `--density compact` and re-run `validate_onepage_pdf.py` until `pages=1` and `result=passed`.
3. Inspect `--preview-png` (when available) to confirm:
   - All 3 risk table header cells (`事项`, `需配合方`, `影响及措施`) have crisp white text on dark background.
   - Zero page footer / URL / `Page 1 of 1` artifacts.
   - Content fills ~70%–92% of the A4 page cleanly without cramped clipping or awkward half-empty gaps.
