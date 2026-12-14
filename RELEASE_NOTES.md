# v1.0.0 Release Notes

一句话总结：**把原本绑定个人项目的单文件周报 Prompt，彻底重构为一套零私域硬编码、自带单页正式风 PDF 渲染模板与防跨页硬校验的跨平台开源 Agent Skill。**

---

## 为什么发布 v1.0.0？

之前我们在真实项目里做了一版周报 Skill，解决“跨周进度倒挂”和“研发流水转业务结果”很有效，但它有三个拦着没法开源的大问题：
1. 写死了特定项目名、系统版本号、对接人称呼和特定工具的斜杠命令；
2. 提了一堆极严的排版要求（严格单页、纯黑极简、黑底白字表头、无页脚），但没有脚本和模板，每次全靠 AI 临场手写代码碰运气；
3. 没有自动验页数的机制，一不留神就撑到第 2 页。

v1.0.0 把这些问题一次性彻底解决。

---

## v1.0.0 核心亮点（What's New）

1. **彻底去私域化，配置化复用**  
   改名为通用定位 `executive-weekly-report`，所有项目名、关联系统、汇报对象、对接人称呼与脱敏口径全部抽离到可选的 `project-profile.json`，任何团队改完就能直接用。
2. **内置 3 套正式公文风单页模板 + 防“表头隐身”死锁**  
   内置 `assets/formal-onepage.html`，提供 `formal-bw`（默认纯黑极简）、`consulting-slate`（咨询灰蓝）、`executive-navy`（高管深蓝）三套主题及 `normal / compact` 两档紧凑度；表头 CSS 强制全列纯白字 `#FFFFFF !important`，彻底告别黑底黑字隐身和多余分割线/页脚。
3. **3 个确定性脚本打通全链路（含优雅降级）**  
   - `scripts/extract_previous_report.py`：自动提取上周 PDF / Markdown / TXT 周报（内置 `NFKC` 归一化，专门修复 macOS 苹方字体 PDF 抽出康熙部首导致文字搜不到的问题），还支持 `--git-log` 一键拉取本周代码提交。
   - `scripts/render_weekly_pdf.py`：自动探测 Playwright Chromium → 本机 Chrome/Edge → WeasyPrint 渲染单页 PDF 与预览 PNG；如果本机啥都没装，支持 `--allow-html-fallback` 输出浏览器一键可打印的单页 HTML。
   - `scripts/validate_onepage_pdf.py`：硬校验 `pages == 1`（超页直接报红拦截并提示切 compact 档或压缩文案），同时核对无外链、无 `Page 1 of 1` 页脚和黑底白字 CSS 契约。
4. **完整脱敏样例 + 自动化测试**  
   附带 `examples/enterprise-platform/` 全套输入输出样例（含实测渲染出的单页 PDF 与预览图），以及 `tests/test_scripts.py` 5 项回归测试（覆盖单页通过、超页拦截、PDF 文本回读与零私域词扫描）。

---

## 快速上手

下载 Release 里的 `executive-weekly-report-v1.0.0.zip` 解压放到你的 Agent `skills/` 目录即可使用，也可以直接跑 `python3 -m unittest discover -s tests -v` 体验完整自检。
