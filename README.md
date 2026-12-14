# executive-weekly-report (v1.0.0)

把零散的研发流水、测试记录、Git 提交、跨系统联调消息和上周周报，直接变成一份**面向公司领导和客户对接人的「一页纸正式风项目周报 PDF」**。

> **一句话讲清它解决什么问题**：  
> 平时让 AI 写周报，最容易翻车的就三件事：  
> 1. **进度倒挂**：上周明明报了“文档初稿已完成”，这周照抄研发记录又写成“正在编写初稿”，领导一看以为项目原地踏步；  
> 2. **满屏技术流水账**：把修 Bug、造测试数据、查日志全塞进去，管理层根本不想看；  
> 3. **PDF 排版必崩**：不是撑成 2 页多出半行尾巴，就是黑底表头文字隐身、底部莫名其妙冒出 `Page 1 of 1`。  
> 这个 Skill 用**跨周防倒挂自检 + 固定正式风单页模板 + 脚本硬校验页数**，把这三个坑一次性堵死。

支持 **Claude Code、OpenAI Codex、Cursor、Antigravity** 等所有支持 `SKILL.md` 的跨平台工具。

## 成品样张预览

![一页纸正式风项目周报示例](examples/enterprise-platform/preview.png)

---

## 它到底好在哪？

1. **自动对照上周周报，绝不“进度倒挂”**  
   内置提取脚本支持直接读上周的 `.pdf` / `.md` / `.txt` 周报（还专门修了 macOS 中文字体提取变偏旁部首的坑）。写之前先逐项比对，发现重复表述或跨周没关掉的阻塞项，先给你出几道带默认推荐项的简短选择题对齐口径。
2. **自动把“研发流水账”翻译成“管理层语言”**  
   把零碎 Bug 修复、自测造数、底层排查自动收口成业务模块交付状态和完成度百分比；同时保留跨系统联动和关键对接人称呼，避免过度脱敏把重点删没了。
3. **跨周阻塞自动升级预警**  
   风险表固定三列（`事项 | 需配合方 | 影响及措施`），连续两周没闭环的事项自动标红/标橙 `【持续阻塞】` / `【持续待定】`，写明堵住了哪个核心模块、影响什么节点、建议何时确认。
4. **模板 + 脚本锁死「严格 1 页纸」，不怕排版翻车**  
   - 内置 3 套正式公文风主题（默认纯黑极简 `formal-bw`，另配 `consulting-slate` 咨询灰蓝、`executive-navy` 高管深蓝），表头强制黑底纯白字，彻底消灭“表头文字隐身”和多余横线/页脚。
   - 自动探测本地 PDF 渲染引擎（Playwright Chromium → 系统 Chrome/Edge → WeasyPrint）；如果电脑上都没装，也会**优雅降级输出可直接打印成单页 PDF 的独立 HTML**，绝不报错卡死。
   - 自带单页硬校验脚本 `validate_onepage_pdf.py`：超过 1 页直接拦截并提示切 `--density compact` 或精简文案；还可导出 PNG 预览图让 AI 自己“看一眼”确认排版完美再交付。
5. **彻底去私域，任何项目拿去改个配置就能用**  
   项目名称、汇报对象、关联系统、关键对接人称呼全部抽成可选的 `project-profile.json`，零硬编码。

---

## 怎么安装？（30 秒搞定）

把整个 `executive-weekly-report` 文件夹放到你常用工具的 skills 目录里（确保 `SKILL.md` 在第一层）：

- **Claude Code**：放进 `~/.claude/skills/executive-weekly-report`（或项目 `.claude/skills/`）
- **OpenAI Codex**：放进 `~/.codex/skills/executive-weekly-report`
- **Cursor / Antigravity / 其他工具**：放进对应的全局或工作区 `skills/` 目录

---

## 怎么用？

装好后直接把研发流水粘贴给 AI（可选附带上周周报 PDF 或 `project-profile.json`）：

- **标准用法（带上周周报防倒挂）**：  
  > 用 `executive-weekly-report` 帮我把下面这些本周研发记录整理成一页纸黑白正式风周报 PDF，先对照上周周报检查有没有进度冲突再出稿。
- **赶时间直接出稿**：  
  > 用 `executive-weekly-report` 直接按默认口径出本周一页纸周报 PDF，跳过提问，主题用 `formal-bw`。
- **拉取 Git 提交自动起草**：  
  > 先跑 `extract_previous_report.py --git-log 7` 汇总本周提交，再用 `executive-weekly-report` 整理成给管理层看的单页周报。

---

## 10 秒体验内置示例

仓库里带了一套完整脱敏的「企业核心业务平台二期」样例（[`examples/enterprise-platform/`](examples/enterprise-platform/)），包含上周周报、本周原始研发流水、项目配置、结构化 JSON 以及已经渲染校验通过的 `weekly-report.html`、`weekly-report.pdf` 和 `preview.png` 样张：

```bash
# 1. 从上周周报提取文本（支持 PDF / MD / TXT）
python3 scripts/extract_previous_report.py \
  examples/enterprise-platform/last-week-report.md

# 2. 一键渲染单页正式风 PDF（并生成预览 PNG；若无无头浏览器可加 --allow-html-fallback）
python3 scripts/render_weekly_pdf.py \
  --data examples/enterprise-platform/report-data.json \
  --profile examples/enterprise-platform/project-profile.json \
  --html-out examples/enterprise-platform/weekly-report.html \
  --pdf-out examples/enterprise-platform/weekly-report.pdf \
  --preview-png examples/enterprise-platform/preview.png \
  --theme formal-bw

# 3. 跑单页硬校验（检查 pages == 1、无外链、黑底白字表头、无页脚）
python3 scripts/validate_onepage_pdf.py \
  examples/enterprise-platform/weekly-report.pdf \
  --html examples/enterprise-platform/weekly-report.html

# 4. 跑全量自动化测试
python3 -m unittest discover -s tests -v
```

> **依赖说明**：提取与单页校验优先使用 `pypdf`（缺失时自动降级纯标准库页数检查）；PDF 渲染自动探测 `playwright` / 本机 Chrome / Edge / `weasyprint`，都不存在时加 `--allow-html-fallback` 输出可打印 HTML（浏览器打印 → 存为 PDF → 关闭页眉页脚即可）。

---

## 文件里都有什么？

```text
executive-weekly-report/
├── SKILL.md                           # 主指挥说明书（中英双语触发 + 4 步闭环）
├── references/                        # 2 份分阶段指南（跨周写作规则 / 排版与视觉 QA）
├── assets/
│   ├── formal-onepage.html            # 3 主题 + 2 密度档位正式风单页 HTML/CSS 模板
│   ├── project-profile.example.json   # 可复用项目口径配置模板（告别私域硬编码）
│   └── report-data.schema.json        # 周报结构化数据 Schema
├── scripts/
│   ├── extract_previous_report.py     # 提取上周 PDF/MD/TXT 周报（含 macOS 中文归一化）或拉取 Git 日志
│   ├── render_weekly_pdf.py           # 多引擎单页 PDF 渲染 + 预览图生成 + HTML 优雅降级
│   └── validate_onepage_pdf.py        # 严格单页硬门控 + 表头对比度与无外链校验
├── examples/enterprise-platform/      # 完整脱敏端到端样例（含渲染好的 PDF 与预览图）
├── tests/test_scripts.py              # 5 项自动化回归测试（含跨页溢出拦截测试）
└── agents/openai.yaml                 # Codex 展示配置（可选）
```

## 许可

[MIT](LICENSE)
