# 知识拾遗 · knowledge-gleanings

把每一次"这个到底是什么"的提问，沉淀成一张能离线翻看的讲解卡片。

**在线阅读 → <https://vmythv.github.io/knowledge-gleanings/>**

一次提问 → 一个目录 → 一份 HTML 讲解页。页面用 SVG 图解、由浅入深地讲，开头永远有一句话概括，结尾永远有自测。每张卡片都是自包含的单文件 HTML：无 CDN、无外链字体、无外部图片，断网双击也能看。

## 怎么用

在本项目里对 Claude Code 说：

```
/knowledge-card 什么是 CAP 定理
/knowledge-card 为什么 TCP 要三次握手
/knowledge-card gRPC 和 REST 该怎么选
```

或者直接说"讲讲 X""解释一下 X，加到知识库"。产出落在 `docs/<领域>/<条目>/`，索引自动更新。

看某一条：

```bash
open docs/computer-science/cap-theorem/index.html
```

## 目录怎么组织

```
docs/<领域>/<条目-slug>/
├── index.html   讲解页（自包含，双击即可离线阅读）
├── input.md     原始提问与产出设定
├── output.md    正文的纯文本版，方便 grep 和 diff
└── meta.json    索引数据源
```

索引分三层，一层比一层细：**总索引（领域总表）→ 领域索引（该领域全量列表）→ 条目页正文**。每层都有 markdown 和 HTML 两个版本——前者给 github.com 上浏览，后者给 Pages 站点。

索引由脚本从 `meta.json` 推导，不手工维护：

```bash
python3 .claude/skills/knowledge-card/scripts/check_entry.py      # 条目结构检查
python3 .claude/skills/knowledge-card/scripts/reindex.py          # 重建四份索引
python3 .claude/skills/knowledge-card/scripts/reindex.py --check  # 只校验
```

`check_entry.py` 查的是能被程序判断的事：模板占位符残留、HTML 标签配对、有没有引外部资源、SVG 是否只用 CSS 变量配色、章节导航与小节是否对齐、表格有没有放进滚动容器、站内相对链接是否死链、`meta.json` 字段是否齐全。两个脚本都挂在 GitHub Actions 上，push 时自动跑一遍。

## 站点

GitHub Pages 的源目录是 `docs/`，所以站点地址不带 `/docs/` 这一层：

```
https://vmythv.github.io/knowledge-gleanings/computer-science/cap-theorem/
```

`docs/.nojekyll` 关掉了 Jekyll。这一步是必需的：Jekyll 会把 `.md` 转成 `.html`，而卡片页脚里 `./input.md`、`./output.md` 这些链接写在 HTML 文件里、不会被 Jekyll 重写，线上就会集体 404。关掉之后 `README.md` 不再被渲染成网页，所以站点首页由 `reindex.py` 生成为真正的 `docs/index.html`。

## 索引

<!-- INDEX:START -->

<!-- 本区块由 reindex.py 自动生成，请勿手工编辑 -->

共 **7** 条，分布在 **1** 个领域。

| 领域 | 条数 | 最近更新 |
| --- | --- | --- |
| [计算机科学](docs/computer-science/README.md) | 7 | 2026-12-03 |

### 计算机科学

_算法、分布式系统、网络、编程语言与工程实践中的概念与原理。_

- **[Agent 沙箱（智能体沙箱）](docs/computer-science/agent-sandbox/index.html)** `AI 智能体` `系统安全` — 给智能体的“执行手脚”单独圈出强隔离、网受控的运行牢笼，多租户下普通容器并不够用。
- **[Agent Infra（智能体基础设施）](docs/computer-science/agent-infrastructure/index.html)** `AI 智能体` `系统架构` — 传统云基建假设请求短且无状态，而智能体长周期、常停顿、爱分叉——整套底座都得重做。
- **[Agent = Harness + Model：这是哪一层的切法](docs/computer-science/agent-as-model-plus-harness/index.html)** `AI 智能体` `概念辨析` — 它不定义 agent 是什么，只按“谁能改”把系统切成两半。
- **[后缀树](docs/computer-science/suffix-tree/index.html)** `数据结构` `字符串算法` — 把所有后缀塞进一棵树，重复的片段就自动变成了树上的分叉点。
- **[多 Agent 协作与编排](docs/computer-science/multi-agent-orchestration/index.html)** `AI 智能体` `系统设计` — 本质是拿上下文一致性换并行度，只在子结果“可加”时才划算。
- …… 另有 2 条，见 [计算机科学索引](docs/computer-science/README.md)

<!-- INDEX:END -->

## 卡片长什么样

每张卡片按同一套教学结构组织，可按提问类型裁剪，但一句话概括、SVG 图解、边界与误解、自测四项恒在：

| 节 | 负责什么 |
| --- | --- |
| 01 一句话讲清 | 先给钩子：是什么 / 解决什么 / 代价是什么 |
| 02 为什么会有它 | 先讲没有它时的麻烦，概念才有落点 |
| 03 先建立直觉 | 用日常类比锚定，并标出类比的失效边界 |
| 04 它到底怎么运作 | 上准确定义，拆成步骤，配机制图 |
| 05 走一个具体例子 | 抽象规则落到真实数字上跑一遍 |
| 06 边界与常见误解 | 点名误解并反驳，划出适用范围 |
| 07 和哪些概念挨着 | 接进已有知识网络，辨析易混淆项 |
| 08 回顾与自测 | 主动回忆，折叠答案 |
| 09 想再深入 | 带理由的延伸阅读 |

结构背后的依据见 [`methodology.md`](.claude/skills/knowledge-card/references/methodology.md)。

## 这个技能本身

```
.claude/skills/knowledge-card/
├── SKILL.md                      产出流程与自查清单
├── references/methodology.md     九节的教学职责、深度裁剪、语言规范
├── references/diagrams.md        图示选型 + Mermaid/PlantUML 渲染管线
├── references/svg-guide.md       手写 SVG 规范与按用途分类的图形词汇表
├── assets/template.html          页面模板（明暗主题、响应式、零外部依赖）
├── scripts/check_entry.py        条目结构检查
├── scripts/render_diagrams.py    代码画图 → 主题自适应内联 SVG
└── scripts/reindex.py            索引重建（四份索引一起出）
.github/workflows/check.yml       push 时自动跑检查与索引校验
```

**画图有两条路**。位置本身有语义的图（对比、象限、坐标谱系、类比场景）手写 SVG；只是"谁连着谁"的图（时序、状态机、类图、多分支流程、依赖图）交给 Mermaid / PlantUML / Graphviz / D2：

```bash
python3 .claude/skills/knowledge-card/scripts/render_diagrams.py docs/<领域>/<条目>
```

渲染在**写卡片时**完成，产物内联进 HTML，读者端仍然零依赖零网络。工具吐出的 SVG 颜色是写死的，深色模式会瞎，所以脚本让渲染器先输出一组哨兵颜色，再机械替换成本项目的 CSS 变量——确定性替换，不猜；映射不上的会报警。

## 页面上有什么

- **正文永远居中**：任何视口宽度、任何缩放比例下，正文列左右留白相等。
- **可拖动的章节导航**：正文右侧那条竖轨既是阅读进度条也是目录。点圆点跳章节，按住轨道上下拖可快速定位，键盘上下键微调、PageUp/PageDown 跳章节。宽屏显示章节名，窄屏收成气泡。
- **明暗主题**：跟随系统，左下角按钮可手动切换，选择记在 localStorage。
- **零外部依赖**：CSS、JS、SVG 全部内联，断网可读，打印样式也调过。
