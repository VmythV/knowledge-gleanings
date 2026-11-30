# GEMINI.md · 知识拾遗（knowledge-gleanings）

## 协作沟通原则

干活时边做边说：动手前一句话说要做什么；之后不用每步都说，有发现、换方向、卡住，或者连着干了四五步时再说一句，沉默不行。

---

## 项目职责与首要规则

本仓库将每次提问沉淀为一张**自包含、可离线阅读的 HTML 知识卡片**，并通过 GitHub Pages（源目录 `docs/`）发布到 <https://vmythv.github.io/knowledge-gleanings/>。

当用户要求创建、更新或重做知识卡片（如“讲讲 X”“解释一下 X”“出一张卡片”“加到知识库”，或显式调用 `/knowledge-card`）时，**必须先读取并严格遵循**：

- 技能主文件：`.agents/skills/knowledge-card/SKILL.md`
- 教学结构方法论：`.agents/skills/knowledge-card/references/methodology.md`
- 图示决策与渲染管线：`.agents/skills/knowledge-card/references/diagrams.md`
- 手写 SVG 规范：`.agents/skills/knowledge-card/references/svg-guide.md`
- 页面模板：`.agents/skills/knowledge-card/assets/template.html`

不要凭印象手写页面骨架，一律从 `template.html` 复制起步。

## 卡片产出流程速览

1. **澄清边界**：默认不打断用户直接写；仅当多义词上下文无法消歧、范围大到一张卡装不下、原理与操作意图不明或受众差异极大时才用 `ask_question` 追问（最多 2 题），并把结果记入 `input.md`。
2. **目录与命名**：一个话题对应一个独立目录 `docs/<领域>/<slug>/`。
   - `<领域>` 优先复用 `docs/` 下已有目录（如 `computer-science`）；新建领域时必须补齐 `docs/<领域>/domain.json`。
   - `<slug>` 用 3–5 个词的英文 `kebab-case`，不用中文、日期或序号。
3. **调研与信源纪律**：基础经典概念直接写；涉及近两年进展、版本号、具体 API 或数据时必须用 `search_web` 核实并在 `09 想再深入` 留下一手链接。二手转述且无法核实一手出处的统计数字一律弃用，并在 `input.md` 记录弃用原因。
4. **教学结构（由浅入深）**：按 `methodology.md` 组织 `01`–`09` 节（可按题型裁剪，但 **01 一句话讲清、至少 1 张图、06 边界与常见误解、08 回顾与自测** 四项必须保留；去掉某节时同步删除侧栏 `.rail-item` 并保持 `s1…sN` 连续）：
   - `01` TL;DR 控制在 1–3 句、零未解释术语，并列清“是什么 / 解决什么 / 代价是什么”。
   - `03` 日常类比**必须标出失效边界**。
   - `05` 走一遍带真实数字、命令或输入输出的具体例子。
   - `08` 自测题问“为什么 / 什么情况下”，不考纯定义背诵。
5. **四件套产物**：
   - `index.html`：单文件自包含，**严禁引用任何外部资源**（CDN、外链字体、外链图片）。
   - `input.md`：一字不改保留用户原话，记录产出时间、调研方式、补充上下文与弃用数据。
   - `output.md`：与 HTML 小节对齐的纯文本版（供 `grep` 与 `diff`）。
   - `meta.json`：含 `title`、`oneliner`（**≤ 45 字**，索引可读性全靠它）、`tags`、`created`、`updated`、`mode`（`direct` / `search` / `agent`）、`sources`。

## 硬性版式与图示红线（`check_entry.py` 会拦截）

- **版式居中不变量**：`.wrap` 的左右外边距必须同时保持 `margin:0 auto`，绝不能改成单侧固定边距。
- **统一视觉与交互组件**：保留 `template.html` 的页眉 `.crumb-link` 面包屑与右上角 `#themeBtn`、窄屏 `#topBar` / `#tocFab` / `#tocSheet` 目录抽屉；小节导读用 `.sec-lead`（不写“目标：”前缀）；`03` 类比失效边界用 `.limit-split`；长步骤用 `ol.step-list`；`06` 常见误解用 `.myth-list > .myth-card` 对照卡；图注用 `<figcaption><span class="fig-num">图 N</span>结论</figcaption>`。
- **HTML 属性引号**：`<title>` 与 `<meta name="description">` 内如需引号一律用中文引号 `“”`，避免直引号截断属性；不留任何 `{{` 模板占位符。
- **响应式表格**：每一个 `<table>` 都必须包裹在 `<div class="table-scroll">...</div>` 内。
- **SVG 与代码画图**：
  - 图种要有变化（对比、分层、坐标谱系等位置有语义的图手写 SVG；时序、状态机、多分支流程写进 `diagrams/` 并用 `render_diagrams.py` 转成主题自适应 SVG 后**整段内联**进 `<figure>`，不用 `<img src>`）。
  - `<svg>` 根标签必须带 `viewBox`、`role="img"`、`aria-label`，**禁止写死 `width` / `height`**。
  - SVG 的 `fill` / `stroke` **只能使用 CSS 变量**（`var(--d1)`–`var(--d5)`、`var(--fg)` 等），严禁硬编码十六进制色值或 `white` / `black`；同一页内 `<marker id="...">` 必须唯一；`<figcaption>` 写结论不写标题。
- **站内链接**：`docs/.nojekyll` 已关闭 Jekyll，卡片页脚链向 `../index.html` 和 `../../index.html`，不要链向站点外的根 `README.md`。

## 校验、发布与交付（必做）

```bash
# 1. 若有 Mermaid / PlantUML / Graphviz / D2 图源，先渲染为自适应 SVG
python3 .agents/skills/knowledge-card/scripts/render_diagrams.py docs/<领域>/<slug>

# 2. 结构检查 + 重建四份索引（绝不手改索引区块）
python3 .agents/skills/knowledge-card/scripts/check_entry.py docs/<领域>/<slug>
python3 .agents/skills/knowledge-card/scripts/reindex.py
```

- **提交与推送**：除非用户明确说“先别推”，否则校验全绿后直接在 `main` 提交并 `git push`。若顺手改了技能/模板/脚本自身，**必须拆成两个独立 commit**（卡片一个、技能改动一个）。
- **上线验证**：推送后用 `gh run watch --exit-status` 确认云端 `check.yml` 与 Pages 部署全绿，并用 `curl -s -o /dev/null -w "%{http_code}\n" https://vmythv.github.io/knowledge-gleanings/<领域>/<slug>/` 确认返回 `200`。
- **回复顺序**：① 首行直接给线上 GitHub Pages 地址 → ② 本卡 TL;DR → ③ 一两句点出重点章节或特色 → ④ 附注本地路径 `docs/<领域>/<slug>/index.html`。
