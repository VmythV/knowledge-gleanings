---
name: knowledge-card
description: 把一次提问变成一张知识卡片：自包含的 HTML 讲解页存进 docs/，重建索引，提交推送，最后交付一个可直接打开的 GitHub Pages 地址。适用于名词解释（"什么是 X"）、问题解答（"为什么 X"、"X 怎么做"）、概念辨析（"A 和 B 有什么区别"）、技术选型（"该用 A 还是 B"），以及任何"帮我搞懂这个"的请求。输出遵循由浅入深的教学结构：一句话概括 + SVG/Mermaid/PlantUML 图解 + 详细展开 + 自测，配可拖动的章节进度导航。用户说"讲讲 X""解释一下 X""出一张卡片""加到知识库"时使用。
---

# knowledge-card

把一个输入（问题 / 名词 / 话题）产出成一个**自包含的条目目录**：一份 HTML 讲解页、原始输入、纯文本正文、元数据；再重建索引，让总索引能一层层指到它；最后提交推送，**交给用户的是线上地址，不是本地路径**。

一个输入 = 一个目录。不追加进已有条目，除非用户明确说"补充/更新那一条"。

## 产出物长什么样

```
docs/<领域>/<条目-slug>/
├── index.html     ← 主产物：讲解页，双击即可离线看
├── input.md       ← 用户的原始输入 + 产出时的设定（模式、时间、追问结果）
├── output.md      ← 正文的纯 markdown 版，便于检索/复制/diff
├── meta.json      ← 索引数据源
└── diagrams/      ← （可选）Mermaid / PlantUML 等图源文件与渲染产物
README.md              ← 根索引（脚本重写 INDEX 区块）
docs/index.html        ← 站点首页（脚本生成）
docs/<领域>/README.md  ← 领域索引 markdown 版（脚本生成）
docs/<领域>/index.html ← 领域索引网页版（脚本生成）
```

## 流程

### 1 · 先判断输入够不够明确

**默认不问，直接写。**绝大多数输入照着写就对了，追问会打断人。只在下面四种情况用 `ask_question`：

| 情况 | 例子 |
| --- | --- |
| 术语有**多个不相干**的常见含义，且上下文不足以消歧 | "讲讲 Transformer"（变压器？模型架构？）、"讲讲 Bean" |
| 范围大到无法收敛成一张卡片 | "讲讲 AI"、"讲讲分布式系统" |
| 想要的是**概念解释**还是**操作步骤**，两者产出差很远 | "Docker 网络"（讲原理？还是讲怎么配？） |
| 读者层次会导致**完全不同**的卡片，且无从推断 | 面向完全外行 vs 面向同行 |

**不要问的情况**（这几种直接写）：

- 上下文已经能消歧。例：在一个 Claude Code 项目里问 "Harness 工程"，显然是 AI 智能体语境——直接写，把撞名的另外两个含义（Harness.io 公司、汽车线束）在 07 节标一句就够了。
- 只有一种主流含义。
- 问了也不改变产出，只是求个确认。
- 能靠"按最可能的理解写 + 在 07 节标注另一种含义"解决的歧义。

**怎么问**：一次最多 2 个问题，每个 2–4 个选项。选项要写清"选了会得到什么样的卡片"，把推荐项放第一个并标「（推荐）」。问完把答案记进 `input.md` 的「补充上下文」，别让这次对话的决定丢失。

### 2 · 定位与命名

**领域目录**（`docs/` 下一级）：先 `ls docs/`，**能复用就复用，不要造近义目录**。没有合适的再新建，同时写 `docs/<领域>/domain.json`：

```json
{ "name": "计算机科学", "desc": "一句话说明这个领域收什么。" }
```

建议的领域集合（英文 kebab-case，中文名放 domain.json）：
`computer-science` · `engineering` · `math` · `science` · `economics` · `humanities` · `life` · `misc`

**条目 slug**：英文 kebab-case，3–5 个词，看得出内容。`cap-theorem`、`why-tcp-three-way-handshake`、`http2-vs-http3`。不要用中文、空格、日期、序号。
若目录已存在：默认视为重做，先读旧内容再覆盖，并保留 `meta.json` 里原来的 `created`。

### 3 · 判断要不要查资料

按需选一档，**不要过度调研**：

| 情况 | 做法 |
| --- | --- |
| 稳定的基础概念、经典原理、数学定义 | 直接答，不查 |
| 涉及版本号、价格、"最新"、近两年的事、具体 API | **必须用 `search_web` 检索核实**，并在 09 节留下来源链接 |
| 库/框架/SDK 的用法与配置 | 优先用官方文档 MCP（若已挂载）或 `search_web` 查官方文档，别凭记忆 |
| 话题跨度大、需要并行摸清多个子问题，或用户明确要求用子 agent | 用 `invoke_subagent`（如 `research` 或 `self`）分头查，收回结果后**由你自己统一撰写**，不要让子 agent 直接写文件 |

用户没要求就不要起子 agent——冷启动的成本通常高于收益。

拿不准的内容，宁可在正文里标"未核实"，也不要编造数字、引文和链接。**二手转述的数字要么找到一手出处，要么不写**，并把弃用理由记进 `input.md`。

### 4 · 先列提纲，再写页面

对照 `references/methodology.md` 想清楚每一节讲什么，特别是：
- 01 的 TL;DR（1–3 句，零术语）
- 03 的类比 **及其失效边界**
- **每张图各自回答哪个问题、用哪种图种**（见下）
- 06 要点名哪几个真实存在的误解

按输入类型裁剪小节（方法论文档末尾有对照表）。**永远保留**：01 一句话、≥1 张图、06 边界与误解、08 自测。

**图的规划**：先读 `references/diagrams.md` 决定每张图手写还是用工具画。要点——
- 位置本身有语义（对比、象限、坐标谱系、类比场景）→ **手写 SVG**
- 只是"谁连着谁"（时序、状态机、类图、多分支流程、依赖图）→ **Mermaid / PlantUML / Graphviz**
- 一张卡片里**图种要有变化**，别九节配四张一模一样的方框流程图。`references/svg-guide.md` 有按"要回答什么问题"分类的图形词汇表。

### 5 · 写 index.html

复制模板，逐块替换：

```bash
mkdir -p docs/<领域>/<slug>
cp .agents/skills/knowledge-card/assets/template.html docs/<领域>/<slug>/index.html
```

模板已含：明暗主题（页眉右上角统一按钮，与索引页共享状态）、**宽屏防重叠章节进度轨 + 窄屏顶部细进度条与底部目录抽屉**、语义提示块、编号步骤卡（`ol.step-list`）、误区对照卡（`.myth-list`）、带复制按钮的代码块（`.code-box`）、横向滚动阴影表格、带一键全展开的折叠自测、打印样式。**不要引入任何外部资源**（CDN、字体、图片），页面必须离线可用。

- 占位符 `{{...}}` 和示例文字全部换掉，**不能留任何 `{{`**。
- `<title>` 和 `<meta name="description">` 里的引号要用中文引号 `“”`，直引号会截断属性。
- **统一组件约定（保持全站视觉一致）**：
  - **页眉顶栏**：保留 `.topbar` 左侧可点击的 `<a class="crumb-link" href="../index.html">← {{DOMAIN_CN}}</a>` 面包屑与右侧 `#themeBtn`，不要把主题按钮挪回页面底部。
  - **小节导读**：`<h2>` 下用 `<p class="sec-lead">……</p>` 写一句针对本卡的具体切入语，**不要加机械的“目标：”前缀**（不用旧版 `.sec-goal`）。
  - **03 类比与失效边界**：放在同一个 `.callout.key` 内，下半部分用 `<div class="limit-split"><b class="tag-limit">类比失效处</b>……</div>` 标出边界，不必再额外跟一个黄色警告框。
  - **长条目步骤拆解**：单条超过两行的高密度有序列表（如 02 的多处痛点、04 的多层机制）优先使用 `<ol class="step-list">`，短句列表用普通 `<ol>` / `<ul>`。
  - **06 常见误解**：统一使用白底对照卡片组 `.myth-list > .myth-card`（上半 `.myth-badge.bad` 标 `误区 N`，下半 `.myth-badge.good` 标 `实际`），**不要连排多个黄色 `.callout.warn` 或把五条误解塞进同一个大黄框**。
  - **代码与命令**：需要展示代码或终端命令时，使用 `.code-box`（含 `.code-bar` 语言名与 `data-copy` 复制按钮）；没有代码时把模板注释块删干净。
  - **图注格式**：统一写成 `<figcaption><span class="fig-num">图 N</span>结论句</figcaption>`。
  - **08 自测顶栏**：保留 `.sec-head` 里的 `#quizToggleAll`（「展开全部解析」按钮）。
- **章节导航**：`<nav class="rail">` 里每个 `.rail-item` 写成 `<a class="rail-item" href="#s1"><span class="dot"></span><span class="lbl">小节名</span></a>`（序号由 CSS 自动生成），必须和小节的 `id`、`<h2>` 文字一一对应、顺序一致；窄屏底部抽屉会自动从 `.rail-item` 同步生成。删掉某节时同步删导航项，并把 `01…09` 编号和 `id="sN"` 重排连续。
- **版式不变量：正文永远在视口正中**。`.wrap` 必须 `margin:0 auto`，**两侧都得是 auto**。给固定的 `margin-right` 配 `margin-left:auto` 不是居中——auto 会吃掉全部剩余空间把正文顶到最右，而且窄屏上看不出来、屏幕越宽越离谱。导航栏不占文档流，靠 `left:calc(50% + var(--maxw)/2 + 36px)` 贴到正文右侧，所以改布局时别动 `.wrap` 的外边距。`check_entry.py` 会拦这条。
- 手写 SVG 严格按 `references/svg-guide.md`：`viewBox` + CSS 变量配色 + `role`/`aria-label` + 图注写结论。
- 用工具画的图：源文件放 `diagrams/`，跑 `render_diagrams.py` 渲染，再把产物 `.svg` **整段粘进 `<figure>`**，不要用 `<img src>`。

```bash
python3 .agents/skills/knowledge-card/scripts/render_diagrams.py docs/<领域>/<slug>
```

### 6 · 写 input.md / output.md / meta.json

`input.md`：
```markdown
# 原始输入

> 用户原话，一字不改。

- 产出时间：YYYY-MM-DD
- 调研方式：直接回答 / 网络检索 / 子 agent 调研（写清哪种）
- 补充上下文：用户额外说明的背景、限定范围、**追问得到的答复**；没有就写"无"
- 未采用的数据：找不到一手出处而弃用的说法（如果有）
```

`output.md`：HTML 正文的 markdown 版。保持相同小节顺序和标题，图的位置写成 `![图 1 · 图注](index.html#s2)` 一行占位并保留图注文字。这份是给 grep 和 diff 用的，不必美化。

`meta.json`：
```json
{
  "title": "CAP 定理",
  "oneliner": "网络一旦分区，系统只能在“继续可用”和“保证一致”之间选一个。",
  "tags": ["分布式", "一致性"],
  "created": "2026-08-02",
  "updated": "2026-08-02",
  "mode": "direct",
  "sources": ["https://example.com/..."]
}
```
- `title` 用中文，与 `<h1>` 一致；`oneliner` ≤ 45 字，与页面 TL;DR 同义但更短，**索引全靠它可读**。
- `mode`：`direct` / `search` / `agent`。
- 重做条目时 `created` 保持不变，只改 `updated`。

### 7 · 跑检查 + 重建索引（必做，不要手改索引）

```bash
python3 .agents/skills/knowledge-card/scripts/check_entry.py docs/<领域>/<slug>
python3 .agents/skills/knowledge-card/scripts/reindex.py
```

`check_entry.py` 检查占位符残留、标签配对、外部资源、SVG 规范、导航与小节对齐、表格容器、站内死链、meta 字段——有问题就退出码 1，逐条列出来，改完再跑。不带参数则检查全部条目。

`reindex.py` 扫描全部 `meta.json`，生成四份索引：根 `README.md` 的 `<!-- INDEX:START -->…<!-- INDEX:END -->` 区块、`docs/index.html`（站点首页）、每个 `docs/<领域>/README.md` 和 `docs/<领域>/index.html`。校验用 `--check`（只读）。这两条检查同样挂在 GitHub Actions 上，push 时会再跑一遍。

**渐进式索引的三层**：总索引给领域总表 + 每领域最近 5 条 → 领域索引给该领域全部条目 + 一句话概括 → 条目 `index.html` 是正文。任何一层都能点到下一层。

**站点约定**：GitHub Pages 的源目录是 `docs/`，`docs/.nojekyll` 关掉了 Jekyll（否则 `.md` 会被转成 `.html`，卡片里写死的 `./input.md` 之类链接会集体 404）。所以卡片页脚指向 `../index.html`（领域索引）和 `../../index.html`（总索引），**不要**再指向仓库根的 `README.md`——那在站点范围之外。

### 8 · 提交并推送（必做）

本地文件不是产出，**线上那一页才是**。第 7 步全绿就直接提交推送，不要停下来问要不要推。

```bash
git add docs/<领域>/<slug> README.md docs/index.html docs/<领域>/README.md docs/<领域>/index.html
git commit -m "新增卡片：<meta.json 里的 title>"
git push
```

- 在 `main` 上直接提交推送。这个仓库就是一个内容站，卡片之间互不冲突，开分支走 PR 只是给自己添堵。
- **这一趟顺手改了技能自身**（模板、脚本、`SKILL.md`、references）**就拆成两个 commit**：一个卡片，一个技能改动。以后想知道"某次改动是不是把卡片写法带偏了"，靠的就是这条分界。
- 重做已有条目时，commit 信息写 `更新卡片：<title>` 并在正文一行说清改了什么。

推完盯一眼 CI，`check.yml` 会在云端重跑 `check_entry.py` 和 `reindex.py --check`：

```bash
gh run watch --exit-status   # 或 gh run list --limit 1
```

红了就修完再推。**不要把红的 main 和一个打不开的链接一起交给用户。**

### 9 · 交付

线上地址是这样拼的（Pages 从 `main` 分支的 `docs/` 发布，push 后约一分钟生效）：

```
https://vmythv.github.io/knowledge-gleanings/<领域>/<slug>/
```

**交之前先确认它真的活着**，别让用户去点一个 404：

```bash
curl -s -o /dev/null -w "%{http_code}\n" https://vmythv.github.io/knowledge-gleanings/<领域>/<slug>/
```

不是 `200` 就等十几秒重试；连着几次都不行，说明 Pages 构建还没跟上或者路径拼错了，去查而不是硬交。

**回复给用户的东西，按这个顺序：**

1. **线上地址**（放最前面，这是这次的交付物本身）
2. 这次的 TL;DR —— 别让用户为了看一句话去开浏览器
3. 一两句说明这张卡的重点章节或特别之处
4. 本地路径 `docs/<领域>/<slug>/index.html` 作为附注，给想 diff 和离线看的人

用户明确说了"先别推""我自己看看"之类的话，就停在第 7 步，把本地路径交给他——这是唯一的例外。

## 自查清单

内容（只能自己判断）
- [ ] TL;DR 一到三句、无未解释术语，且**是不完整而非错误**的简化
- [ ] 类比标注了失效边界
- [ ] 至少一节走了具体例子（真实数字/命令/输入输出）
- [ ] 06 点名了真实存在的误解，不是凑数
- [ ] 自测题问"为什么/什么时候"，不是问"是什么"
- [ ] 时效性内容有来源链接；不确定处已标注；二手数字已核实或已弃用
- [ ] 图种有变化，不是同一种图重复四遍
- [ ] 每张图遮住图注仍能看懂

结构（跑脚本，别用眼睛核）
- [ ] `check_entry.py` 通过
- [ ] `reindex.py` 跑过，索引里能找到新条目
- [ ] 用工具画的图跑过 `render_diagrams.py`，没有"未映射颜色"告警

发布（不推等于没产出）
- [ ] 已 `git push` 到 `main`；技能自身的改动单独一个 commit
- [ ] `gh run watch` 绿了
- [ ] 线上地址 `curl` 回 `200`
- [ ] 回复的第一行就是那个线上地址

## 参考

- `references/methodology.md` — 九节各自的教学职责、深度裁剪表、语言规范
- `references/diagrams.md` — **先读**：这张图该手写还是用工具画 + Mermaid/PlantUML 渲染管线
- `references/svg-guide.md` — 手写 SVG 的规范与按用途分类的图形词汇表
- `assets/template.html` — 页面模板（含可拖动章节导航）
- `scripts/check_entry.py` — 条目结构检查（计算型传感器）
- `scripts/render_diagrams.py` — Mermaid/PlantUML/Graphviz/D2 → 主题自适应内联 SVG
- `scripts/reindex.py` — 索引重建，四份索引一起出（`--check` 只校验）
- `docs/computer-science/cap-theorem/` — 完整样例条目，写之前扫一眼，对齐 SVG 画法、图注口吻、误解章节的写法
