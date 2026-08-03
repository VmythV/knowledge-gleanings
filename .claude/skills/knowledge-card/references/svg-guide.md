# SVG 图示规范

图不是插图，是**解释的一部分**。一张图应该能独立回答一个问题。如果去掉图不影响理解，那这张图不该存在。

## 硬性规则

1. **纯手写内联 SVG**，直接放进 HTML。不引外部库、不引外部图片、不用 `<img>`、不用 base64 位图。
2. **必须用 `viewBox`，不写固定 `width`/`height`**。模板 CSS 已设 `width:100%; height:auto`。常用画布：`0 0 720 260`（流程/对比）、`0 0 720 340`（分层/时序）、`0 0 720 420`（复杂结构）。
3. **颜色只用 CSS 变量**，这样深浅色主题都能看：
   ```
   描边/文字：var(--d1) var(--d2) var(--d3) var(--d4) var(--d5)
   填充：    var(--d1-fill) …… var(--d5-fill)
   正文文字：var(--fg)  次要文字：var(--fg-soft)  弱化：var(--fg-dim)
   分隔线：  var(--line)
   ```
   **绝不写死 `#333`、`white`、`black`**——深色模式下会瞎掉。
4. **文字不转曲，直接用 `<text>`**，字体继承页面（模板已设 `figure svg text{font-family:inherit}`）。字号 ≥ 12，正文标签 14–16，标题 17–18。
5. **无障碍**：根元素写 `role="img"` + `aria-label="用一句话描述这张图在讲什么"`。
6. 每张图配 `<figcaption>`，格式 `<b>图 N · </b>说明`。图注写**结论**（"写入必须等两个副本确认"），不要写标题（"写入流程图"）。

## 排版细节

- 元素之间留白 ≥ 16（viewBox 单位），别把框贴在一起。
- 圆角矩形统一 `rx="8"`，描边统一 `stroke-width="1.5"`（强调用 `2.5`）。
- 文字垂直居中：`dominant-baseline="middle"`；水平居中：`text-anchor="middle"`。
- 箭头用一个共享的 `<marker>`，注意 **id 在同一个 HTML 文件里必须唯一**（多张图就用 `arrow1`、`arrow2`）。
- 虚线表示"可选/异步/失败路径"：`stroke-dasharray="5 4"`。
- 一张图里的框不超过 7 个。超了就拆成两张，或者分组。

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
    <g font-size="12" fill="var(--fg-dim)" text-anchor="middle">
      <text x="234" y="80">鉴权后转发</text>
      <text x="479" y="80">一次查询</text>
    </g>
  </svg>
  <figcaption><b>图 1 · </b>每层只做一件事，失败也只在本层暴露。</figcaption>
</figure>
```

**左右对比（讲权衡最常用）**
```html
<svg viewBox="0 0 720 240" role="img" aria-label="方案 A 与方案 B 的取舍对比">
  <line x1="360" y1="20" x2="360" y2="220" stroke="var(--line)" stroke-dasharray="4 5"/>
  <text x="180" y="40" text-anchor="middle" font-size="17" fill="var(--d1)">方案 A</text>
  <text x="540" y="40" text-anchor="middle" font-size="17" fill="var(--d3)">方案 B</text>
  <rect x="40" y="60" width="280" height="140" rx="8" fill="var(--d1-fill)" stroke="var(--d1)" stroke-width="1.5"/>
  <rect x="400" y="60" width="280" height="140" rx="8" fill="var(--d3-fill)" stroke="var(--d3)" stroke-width="1.5"/>
  <g font-size="14" fill="var(--fg)">
    <text x="60" y="95">✓ 优点一</text>
    <text x="60" y="125">✗ 缺点一</text>
    <text x="420" y="95">✓ 优点一</text>
    <text x="420" y="125">✗ 缺点一</text>
  </g>
</svg>
```

**时序（谁在什么时候做了什么）**：竖线当泳道，横箭头当消息，时间从上往下。
**分层/包含**：外层大矩形 + 内层小矩形，靠 `-fill` 的深浅区分层级，别靠阴影。

## 自查

写完每张图问三个问题：
- 深色模式下所有元素还看得见吗（有没有写死颜色）？
- 手机宽度下文字会不会挤成一团（框内文字够短吗）？
- 遮住图注还看得懂吗？看不懂说明图缺标签。
