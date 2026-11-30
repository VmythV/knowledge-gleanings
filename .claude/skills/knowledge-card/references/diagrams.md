# 图示总纲：这张图该怎么画

先决定**用哪种方式画**，再去看具体画法。选错方式会浪费大量时间：用手写 SVG 去画时序图很痛苦，用 Mermaid 去画类比图则根本画不出来。

## 决策：手写 SVG 还是代码画图

| 图要表达什么 | 用什么 | 理由 |
| --- | --- | --- |
| **类比、隐喻、场景**（售票窗口、新人工位、两个机房） | 手写 SVG | 没有标准布局，全靠构思，工具帮不上忙 |
| **对比、权衡、象限**（方案 A vs B、四象限矩阵） | 手写 SVG | 版面即论点，需要精确控制 |
| **坐标关系、趋势、谱系**（并行度 vs 一致性风险） | 手写 SVG | 点的位置本身携带语义 |
| **概念结构、包含关系**（分层、集合） | 手写 SVG | 通常要配合文字标注和强调 |
| **时序图**（谁在什么时候给谁发了什么） | PlantUML | 有标准记法，手画既慢又容易画歪 |
| **状态机**（状态 + 迁移条件） | PlantUML / Mermaid | 同上 |
| **类图 / ER 图** | PlantUML | 同上 |
| **有分支的流程图**（判断、循环、多路径） | Mermaid | 自动布局省事，节点一多手画就乱 |
| **依赖图 / 调用图**（节点多、边多） | Graphviz | 自动布局是它的强项 |

一句话判据：**这张图的"位置"有没有语义？**有（左边代表旧方案、右上代表高风险），就手写；没有，只是"谁连着谁"，就交给工具排。

**默认仍是手写 SVG。**一张卡片里最好有图种变化，不要九节配四张一模一样的方框流程图。

## 代码画图：怎么用

源文件放在条目目录的 `diagrams/` 下，扩展名决定渲染器：

```
docs/<领域>/<slug>/diagrams/
├── flow.mmd        Mermaid
├── flow.txt        （可选）这张图的一句话文字描述，会变成 aria-label
├── seq.puml        PlantUML
├── deps.dot        Graphviz
└── arch.d2         D2
```

渲染：

```bash
# 渲染整个条目的 diagrams/ 目录
python3 .agents/skills/knowledge-card/scripts/render_diagrams.py docs/<领域>/<slug>

# 渲染单个文件（--label 必填，它会变成 SVG 的 aria-label）
python3 .agents/skills/knowledge-card/scripts/render_diagrams.py \
    docs/<领域>/<slug>/diagrams/seq.puml --label "时序图：主 agent 下发任务书，子 agent 回传结论"
```

产物是同名 `.svg`。**把它的内容整段粘进 `index.html` 的 `<figure>` 里**，不要用 `<img src="...">`——卡片必须是单文件自包含的。

```html
<figure>
  <!-- 粘贴 diagrams/seq.svg 的全部内容 -->
  <svg viewBox="0 0 ..." role="img" aria-label="...">…</svg>
  <figcaption><span class="fig-num">图 3</span>写结论的那句话</figcaption>
</figure>
```

源文件和产物都留在仓库里：源文件可改可 diff，产物是实际被内联的东西。

## 这套管线做了什么

渲染器吐出来的 SVG 颜色是写死的，深色模式下会瞎。脚本的做法不是"猜哪个颜色该换"，而是：

1. **让渲染器输出一组哨兵颜色**——给 Mermaid 塞 `theme:"base"` + `themeVariables`，给 PlantUML 塞 `skinparam`，把调色板全部指定成 `#101001`–`#101007` 这样的假颜色。
2. **机械替换**成本项目的 CSS 变量（`var(--d1)`、`var(--fg)`……）。确定性的字符串替换，不猜。
3. 去掉固定 `width`/`height`（只留 `viewBox`）、注入 `font-family:inherit`、补上 `role` 和 `aria-label`。
4. 任何**没能映射的颜色都会报警**——只在颜色上下文里判定，不会被元素 id 之类的十六进制串误伤。

看到"有 N 个颜色没能映射"就得处理：要么调整图的配色，要么往脚本的 `COLOR_MAP` 里补一条。放着不管，深色模式下那块就是错的。

## 网络与隐私

- Mermaid 走 `mermaid.ink`，PlantUML / Graphviz / D2 走 `kroki.io`。都是**第三方公开渲染服务，会收到图的源码**。别在图里写敏感信息。
- 调用只发生在**写卡片的时候**。产物是内联 SVG，读者打开页面时不会有任何网络请求。
- 要完全离线：自建 kroki（`docker run -p 8000:8000 yuzutech/kroki`），改脚本里的 `KROKI_BASE` 即可。Mermaid 需要额外的 `kroki-mermaid` 伴生服务——公开的 kroki.io 上这个后端是坏的，所以脚本才走 mermaid.ink。

## 常见问题

**渲染报 400 并打印解析错误** → 图的语法写错了，报错信息里有行号和位置，照着改。

**中文显示成方块** → PlantUML 里加 `skinparam defaultFontName "PingFang SC"`；Mermaid 走 `fontFamily:"inherit"`（脚本已默认注入），继承页面字体。

**图太宽，窄屏被压扁** → Mermaid 用 `graph TD`（纵向）代替 `graph LR`；PlantUML 时序图参与者别超过 5 个。

**产物里有 `foreignObject`** → 正常，Mermaid 用它装标签。脚本注入的样式已经覆盖了里面的颜色和字体。
