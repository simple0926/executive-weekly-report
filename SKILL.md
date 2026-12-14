---
name: executive-weekly-report
description: Turn raw engineering notes, git commits, cross-system updates, and last week's report into an executive-ready, strictly 1-page formal PDF weekly status report. Checks cross-week progress continuity to prevent status regression, translates technical logs into business outcomes, escalates multi-week blockers, and validates 1-page boundaries via scripts. 将零散的研发流水、跨系统进展、Git 提交记录和上周周报，提炼为面向管理层与客户对接人的一页纸正式风项目周报 PDF（自带跨周防进度倒挂自检与单页硬校验）。Do NOT use for daily standup chat messages, detailed bug-tracker dumps, or multi-page technical postmortems.
---

# Executive Weekly Report

Convert fragmented engineering, QA, deployment, and cross-system logs into a crisp, strictly **1-page formal executive weekly status report PDF** with automated single-page verification.

## Core Philosophy

- **Zero status regression across weeks.** Always compare this week's raw notes against last week's report before drafting. Never repeat "drafting initial doc" when last week already reported "initial draft completed."
- **Speak business outcomes, not debug logs.** Collapse scattered bug fixes, test-data prep, and low-level troubleshooting into module milestones, readiness percentages, and clear next-week deliverables.
- **Deterministic 1-page PDF delivery.** Never hand-code fragile CSS from scratch. Render through `scripts/render_weekly_pdf.py` (supports `formal-bw`, `consulting-slate`, and `executive-navy` themes + HTML fallback) and gate delivery with `scripts/validate_onepage_pdf.py`.

## Workflow (4 Steps)

### 1. Gather Inputs & Optional Project Profile
- Collect this week's raw progress (pasted logs, meeting notes, or optional `python3 scripts/extract_previous_report.py --git-log 7 --repo <path>`).
- If the user provides last week's report (`.pdf`, `.md`, or `.txt`), extract clean text first:
  ```bash
  python3 scripts/extract_previous_report.py <last-week-report.pdf>
  ```
- If a reusable `project-profile.json` exists (see [assets/project-profile.example.json](assets/project-profile.example.json)), load its `project_name`, `audience`, `linked_systems`, `key_stakeholders`, `redaction_rules`, and `default_theme`. Never hardcode private project names or personal titles.

### 2. Cross-Week Continuity & Alignment Gate
Read [references/01-continuity-and-writing.md](references/01-continuity-and-writing.md). Before generating the final PDF, compare this week vs. last week and—only when real ambiguity or conflict exists—ask 1–4 short numbered multiple-choice questions (each with a recommended default):
1. **Progress continuity**: flag potential status regression or copy-pasted phrasing from last week.
2. **Abstraction granularity**: confirm hiding low-level tech details in favor of business outcomes.
3. **Cross-system & stakeholder naming**: confirm keeping linked-system updates and stakeholder titles per profile.
4. **Risk escalation**: flag multi-week unresolved blockers for `【持续阻塞】` / `【持续待定】` escalation.

If the user explicitly asks to draft immediately or inputs are already unambiguous, skip questions and proceed with sensible defaults.

### 3. Structure Executive JSON (`report-data.json`)
Organize confirmed content into the 4-section executive structure defined by [assets/report-data.schema.json](assets/report-data.schema.json):
1. **总体状态** (1 concise paragraph: core deliverables, milestone health, key blocker if any).
2. **本周进展** (grouped by business theme; outcome + status/percentage; include substantive cross-system updates).
3. **下周计划** (3–5 concrete actions with verifiable deliverables or sign-off checkpoints).
4. **风险与需协调事项** (3-column table: `事项 | 需配合方 | 影响及措施`, with `blocked` / `pending` badges and target confirmation date).

### 4. Render, Validate 1-Page Gate, & Visual QA
Read [references/02-layout-and-qa.md](references/02-layout-and-qa.md). Render and enforce the hard single-page gate:
```bash
python3 scripts/render_weekly_pdf.py \
  --data report-data.json \
  --html-out weekly-report.html \
  --pdf-out weekly-report-YYYY-MM-DD.pdf \
  --preview-png weekly-report-preview.png \
  --theme formal-bw \
  --allow-html-fallback

python3 scripts/validate_onepage_pdf.py \
  weekly-report-YYYY-MM-DD.pdf \
  --html weekly-report.html
```
- If `validate_onepage_pdf.py` reports `pages > 1`, tighten redundant phrasing and/or re-render with `--density compact` (never drop core risks or cross-system updates) until `result=passed`.
- If `--preview-png` was generated, visually inspect it to confirm crisp header contrast, balanced whitespace, and zero clipped text before handing off.
