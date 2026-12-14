# Continuity Self-Check & Executive Writing Rules

Load during Steps 2–3 when aligning copy and distilling raw inputs.

## 1. Cross-Week Continuity Rules (Prevent Status Regression)
Compare every active workstream against last week's report:
- **Never walk backward**: If last week reported "初稿已完成 / Initial draft complete", this week or next week MUST progress to "结合最新评审意见修订完善 / 形成可签字评审稿" instead of repeating "编写初稿".
- **Close or escalate lingering items**: Any item open for 2+ consecutive weeks MUST either be explicitly marked closed in 本周进展 or escalated in 风险与需协调事项 with `【持续阻塞】` / `【持续待定】`.
- **Keep terminology stable**: Preserve project names, linked-system names, and agreed stakeholder titles from `project-profile.json` or last week's report unless the user asks to redact them.

## 2. Technical Log → Executive Outcome Translation
- **Collapse noise**: Merge scattered bug fixes ("修复 3 个空指针", "本地造数 20 条", "排查测试环境 Redis 超时") into outcome statements ("核心审批流稳定性与异常兜底完成优化，联调路径通过率 100%").
- **Lead with business results**: Emphasize live deployments, milestone completion percentage, cross-system integration checkpoints, and acceptance readiness.
- **Keep substantive cross-system work**: Whenever an adjacent/upstream/downstream system has real deployment, integration, or confirmed scheme alignment, include it under a dedicated progress theme.

## 3. Four-Section Writing Limits (Fits Comfortably on 1 A4 Page)
- **总体状态**: 1 paragraph, 60–110 Chinese characters (or 2–3 short English sentences).
- **本周进展**: 2–4 themes, 2–3 concise bullets per theme (each 1–2 lines).
- **下周计划**: 3–5 concrete items with deliverables or sign-off dates.
- **风险与需协调事项**: 1–4 rows in `事项 | 需配合方 | 影响及措施`. For `blocked` / `pending` rows, specify:
  1. Which core module or milestone is blocked,
  2. Impact on integration / UAT / go-live dates,
  3. Concrete target date for confirmation.
