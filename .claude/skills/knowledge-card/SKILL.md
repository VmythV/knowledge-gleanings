---
name: knowledge-card
description: 把一次提问变成一张可离线阅读的本地 HTML 知识卡片，存进 docs/ 并自动更新 README 索引。适用于名词解释（"什么是 X"）、问题解答（"为什么 X"、"X 怎么做"）、概念辨析（"A 和 B 有什么区别"）、技术选型（"该用 A 还是 B"），以及任何"帮我搞懂这个"的请求。输出遵循由浅入深的教学结构：一句话概括 + SVG 图解 + 详细展开 + 自测。用户说"讲讲 X""解释一下 X""出一张卡片""加到知识库"时使用。
---

# knowledge-card

把一个输入（问题 / 名词 / 话题）产出成一个**自包含的条目目录**：一份 HTML 讲解页、原始输入、纯文本正文、元数据；再重建索引，让根 README 能一层层指到它。

一个输入 = 一个目录。不追加进已有条目，除非用户明确说"补充/更新那一条"。

## 产出物长什么样

```
docs/<领域>/<条目-slug>/
├── index.html     ← 主产物：讲解页，双击即可离线看
├── input.md       ← 用户的原始输入 + 产出时的设定（模式、时间）
├── output.md      ← 正文的纯 markdown 版，便于检索/复制/diff
└── meta.json      ← 索引数据源
README.md          ← 根索引（脚本重写 INDEX 区块）
docs/<领域>/README.md ← 领域索引（脚本整份重写）
```

## 流程

### 1 · 定位与命名

**领域目录**（`docs/` 下一级）：先 `ls docs/`，**能复用就复用，不要造近义目录**。没有合适的再新建，同时写 `docs/<领域>/domain.json`：

```json
{ "name": "计算机科学", "desc": "一句话说明这个领域收什么。" }
```

建议的领域集合（英文 kebab-case，中文名放 domain.json）：
`computer-science` · `engineering` · `math` · `science` · `economics` · `humanities` · `life` · `misc`

**条目 slug**：英文 kebab-case，3–5 个词，看得出内容。`cap-theorem`、`why-tcp-three-way-handshake`、`http2-vs-http3`。不要用中文、空格、日期、序号。
若目录已存在：默认视为重做，先读旧内容再覆盖，并保留 `meta.json` 里原来的 `created`。

### 2 · 判断要不要查资料

按需选一档，**不要过度调研**：

| 情况 | 做法 |
| --- | --- |
| 稳定的基础概念、经典原理、数学定义 | 直接答，不查 |
| 涉及版本号、价格、"最新"、近两年的事、具体 API | **必须 WebSearch/WebFetch**，并在 09 节留下来源链接 |
| 库/框架/SDK 的用法与配置 | 用 context7 拿文档，别凭记忆 |
| 话题跨度大、需要并行摸清多个子问题，或用户明确要求用子 agent | 起 Agent（`general-purpose`）分头查，收回结果后**由你自己统一撰写**，不要让子 agent 直接写文件 |

用户没要求就不要起子 agent——冷启动的成本通常高于收益。

拿不准的内容，宁可在正文里标"未核实"，也不要编造数字、引文和链接。

### 3 · 先列提纲，再写页面

对照 `references/methodology.md` 想清楚每一节讲什么，特别是：
- 01 的 TL;DR（1–3 句，零术语）
- 03 的类比 **及其失效边界**
- 每张 SVG 图各自回答哪个问题
- 06 要点名哪几个真实存在的误解

按输入类型裁剪小节（方法论文档末尾有对照表）。**永远保留**：01 一句话、≥1 张 SVG 图、06 边界与误解、08 自测。

### 4 · 写 index.html

复制模板，逐块替换：

```bash
mkdir -p docs/<领域>/<slug>
cp .claude/skills/knowledge-card/assets/template.html docs/<领域>/<slug>/index.html
```

模板已含：明暗主题 + 手动切换、响应式、侧栏目录高亮、提示块、表格、折叠自测、打印样式。**不要引入任何外部资源**（CDN、字体、图片），页面必须离线可用。

- 占位符 `{{...}}` 和示例文字全部换掉，**不能留任何 `{{`**。
- `<title>` 和 `<meta name="description">` 里的引号要用中文引号 `“”`，直引号会截断属性。
- 删掉用不上的小节时，同步删侧栏目录条目，并把 `01…09` 编号和 `id="sN"` 重排连续。
- SVG 严格按 `references/svg-guide.md` 写：`viewBox` + CSS 变量配色 + `role`/`aria-label` + 图注写结论。

### 5 · 写 input.md / output.md / meta.json

`input.md`：
```markdown
# 原始输入

> 用户原话，一字不改。

- 产出时间：YYYY-MM-DD
- 调研方式：直接回答 / 网络检索 / 子 agent 调研（写清哪种）
- 补充上下文：用户额外说明的背景、限定范围；没有就写"无"
```

`output.md`：HTML 正文的 markdown 版。保持相同小节顺序和标题，SVG 图的位置写成 `![图 1 · 图注](index.html#s2)` 一行占位并保留图注文字。这份是给 grep 和 diff 用的，不必美化。

`meta.json`：
```json
{
  "title": "CAP 定理",
  "oneliner": "网络一旦分区，系统只能在'继续可用'和'保证一致'之间选一个。",
  "tags": ["分布式", "一致性"],
  "created": "2026-08-02",
  "updated": "2026-08-02",
  "mode": "direct",
  "sources": ["https://example.com/..."]
}
```
- `title` 用中文，与 `<h1>` 一致；`oneliner` ≤ 40 字，与页面 TL;DR 同义但更短，**索引全靠它可读**。
- `mode`：`direct` / `search` / `agent`。
- 重做条目时 `created` 保持不变，只改 `updated`。

### 6 · 跑检查 + 重建索引（必做，不要手改索引）

```bash
python3 .claude/skills/knowledge-card/scripts/check_entry.py docs/<领域>/<slug>
python3 .claude/skills/knowledge-card/scripts/reindex.py
```

`check_entry.py` 检查占位符残留、标签配对、外部资源、SVG 规范、目录与小节对齐、表格容器、站内死链、meta 字段——有问题就退出码 1，逐条列出来，改完再跑。不带参数则检查全部条目。

`reindex.py` 扫描全部 `meta.json`，生成四份索引：根 `README.md` 的 `<!-- INDEX:START -->…<!-- INDEX:END -->` 区块、`docs/index.html`（站点首页）、每个 `docs/<领域>/README.md` 和 `docs/<领域>/index.html`。校验用 `--check`（只读）。这两条检查同样挂在 GitHub Actions 上，push 时会再跑一遍。

**渐进式索引的三层**：总索引（`docs/index.html` 网页版 / 根 README markdown 版）给领域总表 + 每领域最近 5 条 → 领域索引给该领域全部条目 + 一句话概括 → 条目 `index.html` 是正文。任何一层都能点到下一层。

**站点约定**：GitHub Pages 的源目录是 `docs/`，`docs/.nojekyll` 关掉了 Jekyll（否则 `.md` 会被转成 `.html`，卡片里写死的 `./input.md` 之类链接会集体 404）。所以卡片页脚指向 `../index.html`（领域索引）和 `../../index.html`（总索引），**不要**再指向仓库根的 `README.md`——那在站点范围之外。

### 7 · 交付

跑一遍自查（下方清单），然后告诉用户产出路径，附一条可直接打开的命令：

```bash
open docs/<领域>/<slug>/index.html
```

回复里带上这次的 TL;DR，别让用户为了看一句话去开浏览器。

## 自查清单

内容
- [ ] TL;DR 一到三句、无未解释术语，且**是不完整而非错误**的简化
- [ ] 类比标注了失效边界
- [ ] 至少一节走了具体例子（真实数字/命令/输入输出）
- [ ] 06 点名了真实存在的误解，不是凑数
- [ ] 自测题问"为什么/什么时候"，不是问"是什么"
- [ ] 时效性内容有来源链接；不确定处已标注

页面
- [ ] 没有残留 `{{` 占位符和模板示例文字
- [ ] 无任何外部资源引用，断网可正常渲染
- [ ] 小节编号 / `id` / 侧栏目录三者一致且连续
- [ ] SVG 只用 CSS 变量配色，深浅两种主题下都清晰
- [ ] 窄屏（~380px）下不横向溢出；表格在 `.table-scroll` 里

归档
- [ ] 四个文件齐全，`meta.json` 字段完整
- [ ] `check_entry.py` 与 `reindex.py` 都跑过且无报错，索引里能找到新条目

页面那一组里能被程序判断的项，`check_entry.py` 已经全包了——**跑脚本，别用眼睛核**。清单上留给你自己判断的只有内容那一组。

## 参考

- `references/methodology.md` — 九节各自的教学职责、深度裁剪表、语言规范
- `references/svg-guide.md` — SVG 配色/尺寸/无障碍规则，可直接抄的图骨架
- `assets/template.html` — 页面模板
- `scripts/check_entry.py` — 条目结构检查（计算型传感器）
- `scripts/reindex.py` — 索引重建，四份索引一起出（`--check` 只校验）
- `docs/computer-science/cap-theorem/` — 完整样例条目，写之前扫一眼，对齐 SVG 画法、图注口吻、误解章节的写法
