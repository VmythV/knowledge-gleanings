# 手写 SVG 规范与图形词汇表

先看 `diagrams.md` 决定这张图该不该手写。确定要手写，再看本文。

图不是插图，是**解释的一部分**。一张图应该能独立回答一个问题。如果去掉图不影响理解，那这张图不该存在。

## 硬性规则

1. **纯手写内联 SVG**，直接放进 HTML。不引外部库、不引外部图片、不用 `<img>`、不用 base64 位图。
2. **必须用 `viewBox`，不写固定 `width`/`height`**。模板 CSS 已设 `width:100%; height:auto`。常用画布：`0 0 720 260`（流程/对比）、`0 0 720 340`（分层/时序）、`0 0 720 420`（复杂结构）。
3. **颜色只用 CSS 变量**：
   ```
   描边/文字：var(--d1) var(--d2) var(--d3) var(--d4) var(--d5)
   填充：    var(--d1-fill) …… var(--d5-fill)
   正文文字：var(--fg)  次要：var(--fg-soft)  弱化：var(--fg-dim)
   分隔线：  var(--line)   面板底：var(--bg-soft)  凹陷底：var(--bg-sunk)
   ```
   **绝不写死 `#333`、`white`、`black`**——深色模式下会瞎。`check_entry.py` 会拦。
4. **文字不转曲，直接用 `<text>`**，字体继承页面。字号 ≥ 12，正文标签 14–16，标题 17–18。
5. **无障碍**：根元素 `role="img"` + `aria-label="用一句话描述这张图在讲什么"`。
6. 每张图配 `<figcaption>`，格式 `<span class="fig-num">图 N</span>说明`。图注写**结论**（"写入必须等两个副本确认"），不要写标题（"写入流程图"）。

## 颜色的语义要贯穿全页

同一个概念在所有图里用同一个颜色。读者会自己建立"蓝色=方案 A"这种映射，换色等于砸掉这个映射。

一个够用的分配惯例：

| 变量 | 惯常含义 |
| --- | --- |
| `--d1` 蓝 | 主角、正在讲的那个东西、推荐做法 |
| `--d2` 绿 | 成功路径、收益、"可以" |
| `--d3` 橙 | 代价、风险、失败路径、"注意" |
| `--d4` 紫 | 第三方、外部约束、另一个维度 |
| `--d5` 灰 | 环境、背景、中性元件、连线 |

## 图形词汇表

**别让九节配四张一样的方框流程图。**下面按"要回答什么问题"分类，每类给出画法要点。

### 讲流程与因果
- **链式流程**：横向方框 + 箭头。步骤 ≤ 5 个，多了拆成两行。
- **分支决策**：菱形或圆角框做判断点，两条支路用不同颜色，终点框写结果而不是动作。
- **循环**：回边走下方，用虚线并标注触发条件，别让它和主线交叉。
- **时序**：竖线做泳道，横箭头做消息，时间从上往下。参与者 ≤ 4 个。

### 讲对比与权衡
- **左右分栏**：中间一条虚线分隔，两边同结构，用 ✓/✗ 对齐条目。最常用。
- **三列递进**：弱 → 中 → 强，颜色从灰到绿，底部一行结论。适合"三种做法只有一种对"。
- **正误并置**：左边"看起来对但错"，右边"实际正确"，错的那边加删除线或半透明。
- **四象限矩阵**：两条正交的轴，四格各填真实例子。**选型类内容的最佳图形**，信息密度最高。

### 讲位置与关系
- **坐标谱系**：横纵轴各代表一个维度，把选项摆在斜坡上，加一条虚线趋势线。适合"每往上一步就多付一点代价"。
- **分层包含**：外框套内框，靠 `-fill` 深浅区分层级，别靠阴影。
- **集合关系**：两圆相交，交集区单独填色并标注。适合辨析"A 和 B 的区别"。
- **树 / 层级**：从上往下分叉，同层对齐，叶子节点写具体例子。

### 讲数量与变化
- **条形对比**：讲"15 倍""90.2%"这类数字时，画出来比写出来冲击强得多。基线对齐，数值直接标在条上。
- **增长/溢出**：一排递增的小条 + 一条虚线上限，越界的部分换成警示色。讲"上下文会溢出"这类问题极好用。
- **时间轴**：一条横线，事件挂在上下两侧交错，避免标签打架。

### 讲结构与场景
- **场景图**：画具体的东西（机房、窗口、工位），用最简的几何形状暗示实物，别追求写实。
- **注解图**：主体图 + 细引线指向局部 + 短标注。适合"这个位置发生了什么"。

## 让图更好读的几个技法

- **强调与淡出**：想让读者先看某处，就把其余元素的 `opacity` 降到 `.45`。比加粗更有效。
- **编号徽标**：图里的步骤用带圈数字，和正文的有序列表编号对齐，读者能立刻对上。
- **图内小标题**：一张图分成两块时，每块上方给一个 15px 的小标题，比拆成两张图更省版面。
- **底部结论行**：在图的最下方留一行 13–14px 的灰字，写这张图的"所以呢"。图注之外再补一刀，很有用。
- **留白**：元素间距 ≥ 16（viewBox 单位）。挤在一起的图读者不会看。
- **一张图 ≤ 7 个框**：超了就拆，或者分组。

## 可直接抄的骨架

**带箭头的流程**
```html
<figure>
  <svg viewBox="0 0 720 180" role="img" aria-label="请求经过网关、服务、数据库三层">
    <defs>
      <marker id="arrow1" viewBox="0 0 10 10" refX="9" refY="5"
              markerWidth="7" markerHeight="7" orient="auto-start-reverse">
        <path d="M0,0 L10,5 L0,10 z" fill="var(--d5)"/>
      </marker>
    </defs>
    <g stroke-width="1.5">
      <rect x="40"  y="60" width="150" height="60" rx="8" fill="var(--d1-fill)" stroke="var(--d1)"/>
      <rect x="285" y="60" width="150" height="60" rx="8" fill="var(--d2-fill)" stroke="var(--d2)"/>
      <rect x="530" y="60" width="150" height="60" rx="8" fill="var(--d3-fill)" stroke="var(--d3)"/>
      <line x1="190" y1="90" x2="278" y2="90" stroke="var(--d5)" marker-end="url(#arrow1)"/>
      <line x1="435" y1="90" x2="523" y2="90" stroke="var(--d5)" marker-end="url(#arrow1)"/>
    </g>
    <g font-size="15" fill="var(--fg)" text-anchor="middle" dominant-baseline="middle">
      <text x="115" y="90">网关</text>
      <text x="360" y="90">服务</text>
      <text x="605" y="90">数据库</text>
    </g>
  </svg>
  <figcaption><span class="fig-num">图 1</span>每层只做一件事，失败也只在本层暴露。</figcaption>
</figure>
```
> **`<marker>` 的 id 在同一个 HTML 文件里必须唯一**——多张图就用 `arrow1`、`arrow2`。

**四象限矩阵**
```html
<svg viewBox="0 0 720 380" role="img" aria-label="两个维度交叉出的四类元件及其例子">
  <g stroke-width="1.5">
    <rect x="150" y="70"  width="270" height="135" rx="8" fill="var(--d1-fill)" stroke="var(--d1)"/>
    <rect x="426" y="70"  width="266" height="135" rx="8" fill="var(--d1-fill)" stroke="var(--d1)" stroke-dasharray="6 5"/>
    <rect x="150" y="213" width="270" height="135" rx="8" fill="var(--d2-fill)" stroke="var(--d2)"/>
    <rect x="426" y="213" width="266" height="135" rx="8" fill="var(--d2-fill)" stroke="var(--d2)" stroke-dasharray="6 5"/>
  </g>
  <g font-size="15" font-weight="600" fill="var(--fg)" text-anchor="middle">
    <text x="285" y="52">维度 A · 左</text><text x="559" y="52">维度 A · 右</text>
  </g>
  <g font-size="15" font-weight="600" text-anchor="middle">
    <text x="75" y="132" fill="var(--d1)">维度 B · 上</text>
    <text x="75" y="275" fill="var(--d2)">维度 B · 下</text>
  </g>
  <g font-size="14" fill="var(--fg)"><text x="174" y="104">具体例子……</text></g>
</svg>
```
> 虚线边框可以承载第二重语义（例如"不确定/不可靠"），记得在图注或图内说明。

**坐标谱系（讲权衡斜坡）**
```html
<svg viewBox="0 0 720 380" role="img" aria-label="五个选项沿对角线排列，越往右上并行度越高、一致性风险越大">
  <g stroke-width="1.5">
    <line x1="108" y1="330" x2="690" y2="330" stroke="var(--line)"/>
    <line x1="108" y1="330" x2="108" y2="50"  stroke="var(--line)"/>
    <line x1="140" y1="310" x2="600" y2="80" stroke="var(--d5)" stroke-dasharray="6 6"/>
    <circle cx="150" cy="300" r="9" fill="var(--d2-fill)" stroke="var(--d2)"/>
    <circle cx="360" cy="195" r="9" fill="var(--d1-fill)" stroke="var(--d1)"/>
    <circle cx="570" cy="90"  r="9" fill="var(--d3-fill)" stroke="var(--d3)"/>
  </g>
  <g font-size="14" font-weight="600" fill="var(--fg)">
    <text x="168" y="296">选项一</text><text x="378" y="191">选项二</text><text x="588" y="86">选项三</text>
  </g>
  <g font-size="13" fill="var(--fg-dim)">
    <text x="116" y="42">纵轴含义 ↑</text><text x="600" y="352">横轴含义 →</text>
  </g>
</svg>
```

**数量对比条**
```html
<svg viewBox="0 0 720 170" role="img" aria-label="多 agent 的 token 消耗约为普通对话的十五倍">
  <g stroke-width="1.5">
    <rect x="150" y="36" width="36"  height="30" rx="4" fill="var(--d2-fill)" stroke="var(--d2)"/>
    <rect x="150" y="82" width="144" height="30" rx="4" fill="var(--d1-fill)" stroke="var(--d1)"/>
    <rect x="150" y="128" width="540" height="30" rx="4" fill="var(--d3-fill)" stroke="var(--d3)"/>
  </g>
  <g font-size="14" fill="var(--fg-soft)" text-anchor="end" dominant-baseline="middle">
    <text x="138" y="51">普通对话</text><text x="138" y="97">单 agent</text><text x="138" y="143">多 agent</text>
  </g>
  <g font-size="14" font-weight="600" dominant-baseline="middle">
    <text x="196" y="51" fill="var(--d2)">1×</text>
    <text x="304" y="97" fill="var(--d1)">4×</text>
    <text x="540" y="143" fill="var(--d3)">15×</text>
  </g>
</svg>
```

**增长与溢出**（讲"迟早撑爆"）
```html
<svg viewBox="0 0 720 150" role="img" aria-label="上下文随读取来源数量单调增长，第四个来源起超出窗口上限">
  <line x1="60" y1="40" x2="700" y2="40" stroke="var(--d3)" stroke-dasharray="4 5"/>
  <g fill="var(--d5)">
    <rect x="70"  y="98" width="62" height="22" rx="3"/>
    <rect x="170" y="86" width="62" height="34" rx="3"/>
    <rect x="270" y="70" width="62" height="50" rx="3"/>
  </g>
  <g fill="var(--d3)">
    <rect x="370" y="46" width="62" height="74" rx="3"/>
    <rect x="470" y="28" width="62" height="92" rx="3"/>
  </g>
  <text x="616" y="36" font-size="12.5" fill="var(--fg-dim)">窗口上限</text>
</svg>
```

**时序**：竖线当泳道，横箭头当消息，时间从上往下——但**这类图优先用 PlantUML**，见 `diagrams.md`。

## 自查

写完每张图问四个问题：
- 深色模式下所有元素还看得见吗（有没有写死颜色）？
- 手机宽度下文字会不会挤成一团（框内文字够短吗）？
- 遮住图注还看得懂吗？看不懂说明图缺标签。
- 这张图和同一页的其他图，**图种是不是重复了**？

前两条 `check_entry.py` 能帮你查一部分，后两条只能自己判断。
