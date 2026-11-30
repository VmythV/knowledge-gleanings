#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""条目结构检查：把写卡片时的人工自查固化成确定性的计算型传感器。

用法（在项目根目录执行）：
    python3 .agents/skills/knowledge-card/scripts/check_entry.py              # 检查全部条目
    python3 .agents/skills/knowledge-card/scripts/check_entry.py docs/x/y     # 只检查指定条目

有任何一条不通过就以退出码 1 结束，便于挂进 CI。
"""
import html.parser
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
DOCS = ROOT / "docs"

REQUIRED_FILES = ("index.html", "input.md", "output.md", "meta.json")
REQUIRED_META = ("title", "oneliner", "created")
# 自闭合的 HTML 空元素；SVG 的 <rect/> 等由 handle_startendtag 单独处理
VOID = {"meta", "link", "br", "hr", "img", "input", "source",
        "area", "base", "col", "embed", "param", "track", "wbr"}


class TagBalance(html.parser.HTMLParser):
    """只做标签配对检查。SVG 里的 <path .../> 是自闭合，不入栈。"""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.errors = []

    def handle_startendtag(self, tag, attrs):
        pass

    def handle_starttag(self, tag, attrs):
        if tag not in VOID:
            self.stack.append((tag, self.getpos()))

    def handle_endtag(self, tag):
        if not self.stack:
            self.errors.append(f"多余的 </{tag}>，行 {self.getpos()[0]}")
            return
        name, pos = self.stack.pop()
        if name != tag:
            self.errors.append(f"<{name}>（行 {pos[0]}）被 </{tag}>（行 {self.getpos()[0]}）关闭")


def margins_of(body):
    """从一段 CSS 声明里解出左右外边距，简写与单独声明都认。返回 (左, 右)，未声明为 None。"""
    left = right = None
    sh = re.search(r"(?<![-\w])margin\s*:\s*([^;}]+)", body)
    if sh:
        parts = sh.group(1).split()
        if len(parts) == 1:
            left = right = parts[0]
        elif len(parts) == 2:
            left = right = parts[1]
        elif len(parts) == 3:
            left = right = parts[1]
        elif len(parts) >= 4:
            right, left = parts[1], parts[3]
    for prop, name in (("margin-left", "left"), ("margin-right", "right")):
        m = re.search(rf"{prop}\s*:\s*([^;}}]+)", body)
        if m:
            if name == "left":
                left = m.group(1).strip()
            else:
                right = m.group(1).strip()
    return left, right


def check_centering(s, add):
    """正文列必须在视口正中。

    这条是踩过才加的：`margin-left:auto` 配一个固定的 `margin-right`，auto 会吃掉
    全部剩余空间，把正文顶到最右——屏幕越宽偏得越狠，而窄屏上看不出来。要居中，
    两侧必须都是 auto。
    """
    blocks = re.findall(r"\.wrap\s*\{([^}]*)\}", s)
    if not blocks:
        add("找不到 .wrap 规则，正文容器缺失")
        return
    centered = False
    for body in blocks:
        left, right = margins_of(body)
        la, ra = (left == "auto"), (right == "auto")
        if la and ra:
            centered = True
        elif la != ra and left is not None and right is not None:
            fixed = right if la else left
            side = "margin-right" if la else "margin-left"
            add(f".wrap 只有一侧是 auto（另一侧 {side}:{fixed}），正文会被顶到"
                f"{'最右' if la else '最左'}而不是居中——两侧都要 auto")
    if not centered:
        add(".wrap 从未把左右外边距同时设为 auto，正文不会居中")


def check_html(path, add):
    s = path.read_text(encoding="utf-8")

    if "{{" in s:
        add(f"残留模板占位符 {{{{ ×{s.count('{{')}")

    p = TagBalance()
    p.feed(s)
    for e in p.errors:
        add(f"标签不匹配：{e}")
    if p.stack:
        add("标签未闭合：" + "、".join(f"<{n}>（行 {pos[0]}）" for n, pos in p.stack))

    ext = re.findall(r'<(?:script|link|img|iframe)[^>]*(?:src|href)="(?!\.|#)([^"]+)"', s)
    if ext:
        add("引用了外部资源，离线打不开：" + "、".join(ext[:5]))

    if not re.search(r"<title>[^<]+</title>", s):
        add("缺少非空 <title>")
    if not re.search(r'<meta name="description" content="[^"]+"', s):
        add("缺少非空 <meta name=\"description\">（注意别在里面用直引号）")

    svgs = [a for a in re.findall(r"<svg([^>]*)>", s)
            if not ('viewBox="0 0 24 24"' in a and "role=" not in a)]
    if not svgs:
        add("一张正文 SVG 图解都没有")
    for i, attrs in enumerate(svgs, 1):
        for key in ("viewBox", "role=", "aria-label="):
            if key not in attrs:
                add(f"第 {i} 张 SVG 缺少 {key.rstrip('=')}")
        if "width=" in attrs or "height=" in attrs:
            add(f"第 {i} 张 SVG 写了固定 width/height，应该只用 viewBox")

    hard = re.findall(r'(?:fill|stroke)="(#[0-9a-fA-F]{3,8}|white|black)"', s)
    if hard:
        add("SVG 里有写死的颜色，深色模式会瞎：" + "、".join(sorted(set(hard))[:5]))

    check_centering(s, add)

    secs = re.findall(r'<section id="(s\d+)">', s)
    if secs != [f"s{i}" for i in range(1, len(secs) + 1)]:
        add(f"小节 id 不连续：{secs}")

    rail = re.search(r'<nav class="rail".*?</nav>', s, re.S)
    if not rail:
        add("缺少章节导航轨道 <nav class=\"rail\">")
    else:
        r = rail.group(0)
        for part in ('id="railTrack"', 'id="railFill"', 'id="railThumb"'):
            if part not in r:
                add(f"导航轨道缺少 {part}，进度显示或拖动会失效")
        rail_ids = re.findall(r'class="rail-item" href="#(s\d+)"', r)
        if rail_ids != secs:
            add(f"导航轨道与小节不一致：轨道 {rail_ids} vs 小节 {secs}")
        for sid, name in re.findall(r'href="#(s\d+)"><span class="dot"></span>'
                                    r'<span class="lbl">([^<]*)</span>', r):
            if not name.strip():
                add(f"导航轨道里 {sid} 没有标签文字")

    if s.count("<table") != s.count('class="table-scroll"'):
        add(f"有表格没放进 .table-scroll，窄屏会横向溢出"
            f"（表格 {s.count('<table')} 个，容器 {s.count('class=\"table-scroll\"')} 个）")

    hdr = re.search(r'<header class="top">.*?</header>', s, re.S)
    if not hdr:
        add("缺少页眉 <header class=\"top\">")
    else:
        h = hdr.group(0)
        if 'class="crumb-link"' not in h:
            add("页眉缺少返回领域索引的面包屑链接 .crumb-link")
        if 'id="themeBtn"' not in h:
            add("页眉缺少统一的主题切换按钮 #themeBtn（请使用最新 template.html）")

    for mobile_id in ('id="topBar"', 'id="tocFab"', 'id="tocSheet"'):
        if mobile_id not in s:
            add(f"缺少移动端导航组件 {mobile_id}（请使用最新 template.html）")

    if 'class="sec-goal"' in s:
        add("仍在使用旧版 .sec-goal（请改用不带“目标：”前缀的 .sec-lead）")

    for anchor in re.findall(r'<a href="(\.[^"#]+)"', s):
        if not (path.parent / anchor).exists():
            add(f"站内相对链接指向不存在的文件：{anchor}")


def check_entry(edir, add):
    for name in REQUIRED_FILES:
        if not (edir / name).is_file():
            add(f"缺少 {name}")

    mfile = edir / "meta.json"
    if mfile.is_file():
        try:
            meta = json.loads(mfile.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            add(f"meta.json 不是合法 JSON：{e}")
        else:
            for key in REQUIRED_META:
                if not meta.get(key):
                    add(f"meta.json 缺字段 {key}")
            if meta.get("mode") not in (None, "direct", "search", "agent"):
                add(f"meta.json 的 mode 取值非法：{meta['mode']}")
            one = meta.get("oneliner", "")
            if len(one) > 45:
                add(f"meta.json 的 oneliner 太长（{len(one)} 字），索引里会很难读")

    index = edir / "index.html"
    if index.is_file():
        check_html(index, add)


def main():
    targets = [Path(a).resolve() for a in sys.argv[1:]]
    if not targets:
        if not DOCS.is_dir():
            print(f"[check] 找不到 docs/：{DOCS}", file=sys.stderr)
            sys.exit(1)
        targets = sorted(
            e for d in DOCS.iterdir() if d.is_dir() and not d.name.startswith((".", "_"))
            for e in d.iterdir() if e.is_dir() and not e.name.startswith((".", "_"))
        )

    total = 0
    for edir in targets:
        problems = []
        check_entry(edir, problems.append)
        rel = edir.relative_to(ROOT) if edir.is_relative_to(ROOT) else edir
        if problems:
            total += len(problems)
            print(f"✗ {rel}")
            for p in problems:
                print(f"    {p}")
        else:
            print(f"✓ {rel}")

    print(f"\n[check] {len(targets)} 个条目，{total} 处问题")
    sys.exit(1 if total else 0)


if __name__ == "__main__":
    main()
