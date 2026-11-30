#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 Mermaid / PlantUML / Graphviz / D2 源文件渲染成**主题自适应**的内联 SVG。

为什么要有这一步：这类工具画时序图、状态机、类图比手写 SVG 快得多，但它们吐出来的
SVG 颜色是写死的，深色模式下会瞎。做法是让渲染器输出一组**哨兵颜色**，再机械替换成
本项目的 CSS 变量——确定性的字符串替换，不猜。

渲染发生在**写卡片的时候**，产物 SVG 内联进 index.html。读者端零依赖、零网络。

用法（在项目根目录执行）：
    # 渲染一个条目 diagrams/ 目录下的全部源文件
    python3 .../render_diagrams.py docs/computer-science/foo

    # 渲染单个文件（必须给 --label，它会变成 SVG 的 aria-label）
    python3 .../render_diagrams.py docs/.../diagrams/flow.mmd --label "三步流程：输入、判断、产出"

源文件扩展名决定渲染器：.mmd → Mermaid，.puml → PlantUML，.dot → Graphviz，.d2 → D2。
产物写在源文件旁边，同名 .svg。

网络说明：Mermaid 走 mermaid.ink，其余走 kroki.io，都是**公开的第三方渲染服务**，
会把图的源码发过去。别在图里写敏感内容。要完全离线可自建 kroki 后改 KROKI_BASE。
"""
import argparse
import base64
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]

MERMAID_BASE = "https://mermaid.ink/svg/"
KROKI_BASE = "https://kroki.io"

# 让 Mermaid 用 base 主题 + 哨兵色，themeVariables 才会全部生效
MERMAID_INIT = (
    '%%{init: {"theme":"base","flowchart":{"htmlLabels":false},"themeVariables":{'
    '"primaryColor":"#101001","primaryBorderColor":"#101002","primaryTextColor":"#101003",'
    '"lineColor":"#101004","secondaryColor":"#101005","tertiaryColor":"#101006",'
    '"background":"#101007","mainBkg":"#101001","nodeBorder":"#101002",'
    '"textColor":"#101003","fontFamily":"inherit","fontSize":"15px"}}}%%'
)

PLANTUML_SKIN = """skinparam backgroundColor transparent
skinparam shadowing false
skinparam RoundCorner 12
skinparam defaultFontName sans-serif
skinparam ArrowThickness 1.3
skinparam SequenceLifeLineBorderThickness 1.1
skinparam ParticipantBorderThickness 1.4
skinparam ArrowColor #101004
skinparam ActorBorderColor #101002
skinparam ActorBackgroundColor #101001
skinparam ParticipantBorderColor #101002
skinparam ParticipantBackgroundColor #101001
skinparam NoteBorderColor #101002
skinparam NoteBackgroundColor #101006
skinparam SequenceLifeLineBorderColor #101004
skinparam ClassBorderColor #101002
skinparam ClassBackgroundColor #101001
skinparam StateBorderColor #101002
skinparam StateBackgroundColor #101001
skinparam ActivityBorderColor #101002
skinparam ActivityBackgroundColor #101001
skinparam ComponentBorderColor #101002
skinparam ComponentBackgroundColor #101001
"""

# 哨兵 → CSS 变量。派生色是渲染器自己从哨兵算出来的浅色调，取值固定，可以一并映射。
COLOR_MAP = {
    "#101001": "var(--d1-fill)",
    "#101002": "var(--d1)",
    "#101003": "var(--fg)",
    "#101004": "var(--d5)",
    "#101005": "var(--d2-fill)",
    "#101006": "var(--d3-fill)",
    "#101007": "var(--bg-soft)",
    # Mermaid 从 primaryColor 派生的浅色
    "#efeff8": "var(--bg-sunk)",
    "#efeff9": "var(--bg-sunk)",
    # 各渲染器的兜底默认色
    "#000000": "var(--fg)",
    "#000": "var(--fg)",
    "#181818": "var(--d1)",
    "#e2e2f0": "var(--d1-fill)",
    "#ffffff": "var(--bg-soft)",
    "#fff": "var(--bg-soft)",
    "#333333": "var(--fg)",
    "#333": "var(--fg)",
}

# 注进产物 SVG 的样式：字体继承页面，foreignObject 里的 HTML 标签也要跟着主题走
INJECT_STYLE = (
    "text,tspan{font-family:inherit}"
    "foreignObject div,foreignObject span,foreignObject p{"
    "color:var(--fg)!important;font-family:inherit!important}"
    ".edgeLabel,.edgeLabel rect,.labelBkg{fill:var(--bg-soft)!important;"
    "background-color:transparent!important}"
)

EXT_TO_KIND = {".mmd": "mermaid", ".mermaid": "mermaid", ".puml": "plantuml",
               ".plantuml": "plantuml", ".dot": "graphviz", ".gv": "graphviz", ".d2": "d2"}


def die(msg):
    print(f"[render] 错误：{msg}", file=sys.stderr)
    sys.exit(1)


def fetch(url, data=None, ctype=None):
    req = urllib.request.Request(url, data=data)
    req.add_header("User-Agent", "knowledge-gleanings/render_diagrams")
    if ctype:
        req.add_header("Content-Type", ctype)
    try:
        with urllib.request.urlopen(req, timeout=45) as r:
            return r.read().decode("utf-8")
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")[:300]
        die(f"渲染服务返回 {e.code}：{body}\n（图的语法错了，或者服务暂时不可用）")
    except urllib.error.URLError as e:
        die(f"连不上渲染服务：{e.reason}")


def render(kind, source):
    if kind == "mermaid":
        if "%%{init:" not in source:
            source = MERMAID_INIT + "\n" + source
        b64 = base64.urlsafe_b64encode(source.encode("utf-8")).decode("ascii").rstrip("=")
        return fetch(MERMAID_BASE + b64)
    if kind == "plantuml" and "skinparam" not in source:
        source = re.sub(r"(@startuml[^\n]*\n)", r"\1" + PLANTUML_SKIN, source, count=1)
        if "@startuml" not in source:
            source = f"@startuml\n{PLANTUML_SKIN}{source}\n@enduml\n"
    return fetch(f"{KROKI_BASE}/{kind}/svg", source.encode("utf-8"), "text/plain")


def theme(svg, label):
    """把渲染产物改造成本项目的规范：viewBox 自适应 + CSS 变量配色 + 无障碍属性。"""
    svg = svg[svg.index("<svg"):]                       # 丢掉 XML 声明和 DOCTYPE
    svg = re.sub(r"<\?.*?\?>", "", svg)                 # 丢掉 <?plantuml ...?> 等处理指令
    svg = re.sub(r"<!--.*?-->", "", svg, flags=re.S)

    # 外部资源必须先砍掉：Mermaid 会往产物里塞一句 @import 拉 font-awesome 图标字体，
    # 留着的话卡片就不是离线自包含的了（check_entry.py 会拦）。
    svg = re.sub(r"<style[^>]*>\s*@import[^<]*</style>", "", svg)
    svg = re.sub(r"@import\s+url\([^)]*\);?", "", svg)

    m = re.match(r"<svg([^>]*)>", svg)
    attrs = m.group(1)
    if "viewBox" not in attrs:
        die("渲染产物没有 viewBox，无法自适应宽度")
    keep = re.search(r'viewBox="[^"]*"', attrs).group(0)
    # 根元素的 id 必须留着：Mermaid 产物里的整段配色 CSS 都是 `#mermaid-svg xxx` 这样
    # 按根 id 限定作用域的。把 id 丢掉，颜色映射就全部失效，深色模式下箭头会是死黑。
    rid = re.search(r'\sid="[^"]*"', attrs)
    new_open = (f'<svg {keep}{rid.group(0) if rid else ""} xmlns="http://www.w3.org/2000/svg" '
                f'role="img" aria-label="{label}">')
    svg = new_open + svg[m.end():]
    # 内层 style/width/height 一并清掉，交给外层 CSS 控制
    svg = re.sub(r'\s(?:width|height)="[^"]*"', "", svg, count=2)
    svg = re.sub(r'(<svg[^>]*?)\sstyle="[^"]*"', r"\1", svg)
    # 清掉 PlantUML 硬塞的 textLength/lengthAdjust（会硬拉拽中文字距），并抬高 0.5px 发虚细线
    svg = re.sub(r'\s(?:textLength|lengthAdjust)="[^"]*"', "", svg)
    svg = re.sub(r'stroke-width:\s*0\.5\b', "stroke-width:1.2", svg)
    svg = re.sub(r'stroke-width="0\.5"', 'stroke-width="1.2"', svg)

    # 只在**颜色上下文**里判定未映射色。渲染器生成的元素 id（elem20027 之类）
    # 长得也像十六进制，全文扫描会大量误报——会误报的传感器比没有更糟。
    color_ctx = re.findall(
        r'(?:fill|stroke|stop-color|flood-color|color|background(?:-color)?)\s*[:=]\s*"?\s*(#[0-9a-fA-F]{3,8})\b',
        svg)
    unmapped = {c for c in color_ctx if c.lower() not in COLOR_MAP}
    for c, repl in COLOR_MAP.items():
        svg = re.sub(re.escape(c) + r"\b", repl, svg, flags=re.I)

    svg = svg.replace("</svg>", f"<style>{INJECT_STYLE}</style></svg>")
    return svg, unmapped


def one(src, label):
    kind = EXT_TO_KIND.get(src.suffix.lower())
    if not kind:
        die(f"不认识的扩展名 {src.suffix}，支持：{'、'.join(sorted(EXT_TO_KIND))}")
    svg, unmapped = theme(render(kind, src.read_text(encoding="utf-8")), label)
    out = src.with_suffix(".svg")
    out.write_text(svg, encoding="utf-8")
    rel = out.relative_to(ROOT) if out.is_relative_to(ROOT) else out
    print(f"✓ {rel}  ({kind}, {len(svg)} 字节)")
    if unmapped:
        print(f"  ⚠ 有 {len(unmapped)} 个颜色没能映射成 CSS 变量："
              f"{'、'.join(sorted(unmapped))}")
        print("    深色模式下这些地方会不对。改图的配色，或者往 COLOR_MAP 里补一条。")
    return bool(unmapped)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("target", help="条目目录，或单个图源文件")
    ap.add_argument("--label", help="SVG 的 aria-label，一句话说明图在讲什么；渲染单个文件时必填")
    args = ap.parse_args()

    t = Path(args.target).resolve()
    if t.is_file():
        if not args.label:
            die("渲染单个文件必须给 --label，它会变成 SVG 的 aria-label（无障碍必需）")
        sys.exit(1 if one(t, args.label) else 0)

    ddir = t / "diagrams" if (t / "diagrams").is_dir() else t
    srcs = sorted(p for p in ddir.iterdir() if p.suffix.lower() in EXT_TO_KIND)
    if not srcs:
        die(f"{ddir} 下没有可渲染的图源文件")

    warned = False
    for s in srcs:
        # 目录模式下从同名 .txt 读 label，没有就退回文件名，并提示补
        side = s.with_suffix(".txt")
        label = side.read_text(encoding="utf-8").strip() if side.is_file() else ""
        if not label:
            label = s.stem
            print(f"  ⚠ {s.name} 没有同名 .txt 提供图的文字描述，暂用文件名占位")
            warned = True
        warned |= one(s, label)
    sys.exit(1 if warned else 0)


if __name__ == "__main__":
    main()
