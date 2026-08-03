#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""重建索引：扫描 docs/<领域>/<条目>/meta.json，生成四份索引。

    README.md               根 README 的 INDEX 区块 —— 给 github.com 仓库主页看
    docs/index.html         站点首页 —— 给 GitHub Pages 看（Pages 源目录是 docs/）
    docs/<领域>/README.md   领域索引（markdown 版）
    docs/<领域>/index.html  领域索引（网页版）

用法（在项目根目录执行）：
    python3 .claude/skills/knowledge-card/scripts/reindex.py
    python3 .claude/skills/knowledge-card/scripts/reindex.py --check   # 只校验，不写入

设计原则：索引是**推导出来的**，不手工维护。写完条目就跑一次，四份索引永远和 docs/ 一致。
"""
import argparse
import html
import json
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
DOCS = ROOT / "docs"
README = ROOT / "README.md"

START = "<!-- INDEX:START -->"
END = "<!-- INDEX:END -->"
GEN_HINT = "<!-- 本区块由 reindex.py 自动生成，请勿手工编辑 -->"

# 根 README 每个领域最多直接列出的条目数，其余折叠到领域 README
PREVIEW = 5

REQUIRED = ("title", "oneliner", "created")


def die(msg):
    print(f"[reindex] 错误：{msg}", file=sys.stderr)
    sys.exit(1)


def load_entries():
    """返回 {domain_dir_name: (domain_meta, [entry_meta, ...])}"""
    if not DOCS.is_dir():
        die(f"找不到 docs/ 目录：{DOCS}")
    problems, domains = [], {}
    for ddir in sorted(p for p in DOCS.iterdir() if p.is_dir() and not p.name.startswith((".", "_"))):
        dmeta = {"name": ddir.name, "desc": ""}
        dfile = ddir / "domain.json"
        if dfile.is_file():
            try:
                dmeta.update(json.loads(dfile.read_text(encoding="utf-8")))
            except json.JSONDecodeError as e:
                problems.append(f"{dfile.relative_to(ROOT)} 不是合法 JSON：{e}")
        entries = []
        for edir in sorted(p for p in ddir.iterdir() if p.is_dir() and not p.name.startswith((".", "_"))):
            mfile = edir / "meta.json"
            if not mfile.is_file():
                problems.append(f"{edir.relative_to(ROOT)} 缺少 meta.json")
                continue
            try:
                m = json.loads(mfile.read_text(encoding="utf-8"))
            except json.JSONDecodeError as e:
                problems.append(f"{mfile.relative_to(ROOT)} 不是合法 JSON：{e}")
                continue
            missing = [k for k in REQUIRED if not m.get(k)]
            if missing:
                problems.append(f"{mfile.relative_to(ROOT)} 缺字段：{', '.join(missing)}")
                continue
            for fname in ("index.html", "input.md", "output.md"):
                if not (edir / fname).is_file():
                    problems.append(f"{edir.relative_to(ROOT)} 缺少 {fname}")
            m["slug"] = edir.name
            m["domain"] = ddir.name
            entries.append(m)
        entries.sort(key=lambda m: (m.get("created", ""), m["slug"]), reverse=True)
        if entries:
            domains[ddir.name] = (dmeta, entries)
    return domains, problems


def fmt_tags(m):
    tags = m.get("tags") or []
    return "".join(f" `{t}`" for t in tags[:3])


def root_index(domains):
    total = sum(len(v[1]) for v in domains.values())
    L = [GEN_HINT, ""]
    if not total:
        L += ["> 还没有条目。把想弄懂的东西丢给 `/knowledge-card`，第一张卡片就会出现在这里。", ""]
        return "\n".join(L)

    L.append(f"共 **{total}** 条，分布在 **{len(domains)}** 个领域。")
    L.append("")
    L.append("| 领域 | 条数 | 最近更新 |")
    L.append("| --- | --- | --- |")
    for dname, (dmeta, entries) in sorted(domains.items()):
        latest = max(e.get("updated") or e["created"] for e in entries)
        L.append(f"| [{dmeta['name']}](docs/{dname}/README.md) | {len(entries)} | {latest} |")
    L.append("")

    for dname, (dmeta, entries) in sorted(domains.items()):
        L.append(f"### {dmeta['name']}")
        if dmeta.get("desc"):
            L.append("")
            L.append(f"_{dmeta['desc']}_")
        L.append("")
        for e in entries[:PREVIEW]:
            L.append(f"- **[{e['title']}](docs/{dname}/{e['slug']}/index.html)**"
                     f"{fmt_tags(e)} — {e['oneliner']}")
        if len(entries) > PREVIEW:
            L.append(f"- …… 另有 {len(entries) - PREVIEW} 条，见 "
                     f"[{dmeta['name']}索引](docs/{dname}/README.md)")
        L.append("")
    return "\n".join(L).rstrip() + "\n"


def domain_readme(dname, dmeta, entries):
    L = [f"# {dmeta['name']}", ""]
    if dmeta.get("desc"):
        L += [dmeta["desc"], ""]
    L += [f"[← 返回总索引](../../README.md) · 共 {len(entries)} 条", "", GEN_HINT, ""]
    for e in entries:
        L.append(f"## [{e['title']}]({e['slug']}/index.html)")
        L.append("")
        L.append(f"> {e['oneliner']}")
        L.append("")
        bits = [f"建立 {e['created']}"]
        if e.get("updated") and e["updated"] != e["created"]:
            bits.append(f"更新 {e['updated']}")
        if e.get("tags"):
            bits.append("标签 " + "、".join(e["tags"]))
        L.append(f"<sub>{' · '.join(bits)} · "
                 f"[原始输入]({e['slug']}/input.md) · [纯文本]({e['slug']}/output.md)</sub>")
        L.append("")
    return "\n".join(L).rstrip() + "\n"


# ============ 网页版索引（GitHub Pages） ============

PAGE_CSS = """
:root{
  --bg:#fbfaf8; --bg-soft:#ffffff; --bg-sunk:#f2f0ec;
  --fg:#1c1b19; --fg-soft:#57534e; --fg-dim:#8b857e;
  --line:#e3e0da; --line-soft:#eeece7;
  --accent:#2f5fd0; --accent-soft:#e8eefc;
  --shadow:0 1px 2px rgba(20,18,15,.05), 0 8px 24px rgba(20,18,15,.05);
  --radius:14px;
}
@media (prefers-color-scheme: dark){
  :root:not([data-theme="light"]){
    --bg:#14151a; --bg-soft:#1b1d23; --bg-sunk:#101115;
    --fg:#e9e7e3; --fg-soft:#b3b0aa; --fg-dim:#807d77;
    --line:#2c2f37; --line-soft:#23262c;
    --accent:#88aaff; --accent-soft:#1d2436;
    --shadow:0 1px 2px rgba(0,0,0,.35), 0 8px 24px rgba(0,0,0,.30);
  }
}
:root[data-theme="dark"]{
  --bg:#14151a; --bg-soft:#1b1d23; --bg-sunk:#101115;
  --fg:#e9e7e3; --fg-soft:#b3b0aa; --fg-dim:#807d77;
  --line:#2c2f37; --line-soft:#23262c;
  --accent:#88aaff; --accent-soft:#1d2436;
  --shadow:0 1px 2px rgba(0,0,0,.35), 0 8px 24px rgba(0,0,0,.30);
}
*,*::before,*::after{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--fg);
  font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Hiragino Sans GB","Microsoft YaHei","Noto Sans CJK SC",sans-serif;
  font-size:17px;line-height:1.8;text-rendering:optimizeLegibility}
.wrap{max-width:780px;margin:0 auto;padding:0 20px 80px}
a{color:var(--accent);text-underline-offset:3px}
header.top{padding:64px 0 26px;border-bottom:1px solid var(--line)}
h1{font-size:clamp(30px,5vw,42px);line-height:1.25;margin:0 0 14px;letter-spacing:-.015em}
.sub{font-size:18px;color:var(--fg-soft);margin:0;max-width:60ch}
.crumb{font-size:14px;color:var(--fg-dim);margin-bottom:16px}
.crumb a{color:var(--fg-dim);text-decoration:none}
.crumb a:hover{color:var(--fg)}
.stat{margin:26px 0 0;font-size:14.5px;color:var(--fg-dim)}
h2{font-size:22px;margin:52px 0 4px;letter-spacing:-.005em}
h2 .cnt{font-size:13px;color:var(--fg-dim);font-weight:400;margin-left:8px}
.dsc{margin:0 0 18px;color:var(--fg-dim);font-size:14.5px}
ul.cards{list-style:none;margin:0;padding:0;display:grid;gap:12px}
ul.cards li{background:var(--bg-soft);border:1px solid var(--line);border-radius:var(--radius);
  box-shadow:var(--shadow);transition:border-color .15s}
ul.cards li:hover{border-color:var(--accent)}
ul.cards a.hit{display:block;padding:18px 20px;text-decoration:none;color:inherit}
.ttl{font-size:18px;font-weight:600;margin:0 0 6px;color:var(--fg)}
.one{margin:0;color:var(--fg-soft);font-size:15.5px;line-height:1.7}
.metaline{margin:10px 0 0;font-size:12.5px;color:var(--fg-dim);display:flex;flex-wrap:wrap;gap:6px 10px;align-items:center}
.tag{background:var(--bg-sunk);border:1px solid var(--line-soft);border-radius:999px;padding:1px 9px}
.more{margin:12px 0 0;font-size:14.5px}
footer{margin-top:72px;padding-top:22px;border-top:1px solid var(--line);
  font-size:14px;color:var(--fg-dim);display:flex;flex-wrap:wrap;gap:6px 18px;justify-content:space-between}
footer a{color:var(--fg-soft)}
.theme-btn{position:fixed;right:16px;bottom:16px;z-index:9;width:40px;height:40px;border-radius:50%;
  border:1px solid var(--line);background:var(--bg-soft);color:var(--fg-soft);cursor:pointer;
  box-shadow:var(--shadow);font-size:16px;line-height:1}
.theme-btn:hover{color:var(--fg)}
"""

THEME_JS = """
(function(){
  var root=document.documentElement, btn=document.getElementById('themeBtn');
  var saved=null; try{saved=localStorage.getItem('kg-theme')}catch(e){}
  if(saved){root.setAttribute('data-theme',saved)}
  btn.addEventListener('click',function(){
    var cur=root.getAttribute('data-theme');
    if(cur!=='dark'&&cur!=='light'){
      cur=matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light';
    }
    var next=cur==='dark'?'light':'dark';
    root.setAttribute('data-theme',next);
    try{localStorage.setItem('kg-theme',next)}catch(e){}
  });
})();
"""


def esc(t):
    return html.escape(str(t), quote=True)


def page(title, description, body):
    return f"""<!DOCTYPE html>
<html lang="zh-CN" data-theme="auto">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<style>{PAGE_CSS}</style>
</head>
<body>
<div class="wrap">
{body}
</div>
<button class="theme-btn" id="themeBtn" title="切换主题" aria-label="切换深浅色主题">◐</button>
<script>{THEME_JS}</script>
</body>
</html>
"""


def entry_card(e, href):
    tags = "".join(f'<span class="tag">{esc(t)}</span>' for t in (e.get("tags") or []))
    stamp = e.get("updated") or e["created"]
    return (f'    <li><a class="hit" href="{esc(href)}">\n'
            f'      <p class="ttl">{esc(e["title"])}</p>\n'
            f'      <p class="one">{esc(e["oneliner"])}</p>\n'
            f'      <p class="metaline">{tags}<span>{esc(stamp)}</span></p>\n'
            f'    </a></li>')


def site_index_html(domains):
    total = sum(len(v[1]) for v in domains.values())
    b = ['  <header class="top">',
         "    <h1>知识拾遗</h1>",
         '    <p class="sub">把每一次“这个到底是什么”的提问，沉淀成一张能离线翻看的讲解卡片。'
         '开头永远有一句话概括，中间有 SVG 图解，结尾有自测。</p>']
    if total:
        b.append(f'    <p class="stat">共 {total} 条，分布在 {len(domains)} 个领域。</p>')
    b.append("  </header>")

    if not total:
        b.append("  <p>还没有条目。</p>")
    for dname, (dmeta, entries) in sorted(domains.items()):
        b.append(f'  <h2>{esc(dmeta["name"])}<span class="cnt">{len(entries)} 条</span></h2>')
        if dmeta.get("desc"):
            b.append(f'  <p class="dsc">{esc(dmeta["desc"])}</p>')
        b.append('  <ul class="cards">')
        for e in entries[:PREVIEW]:
            b.append(entry_card(e, f'{dname}/{e["slug"]}/'))
        b.append("  </ul>")
        if len(entries) > PREVIEW:
            b.append(f'  <p class="more"><a href="{dname}/">查看 {esc(dmeta["name"])} 全部 '
                     f'{len(entries)} 条 →</a></p>')
    b.append('  <footer><span>索引由 reindex.py 从各条目的 meta.json 推导生成</span>'
             '<span><a href="https://github.com/VmythV/knowledge-gleanings">GitHub 仓库</a></span></footer>')
    return page("知识拾遗", "一句话概括 + SVG 图解 + 由浅入深的讲解卡片合集。", "\n".join(b))


def domain_index_html(dname, dmeta, entries):
    b = ['  <header class="top">',
         '    <p class="crumb"><a href="../">← 知识拾遗</a></p>',
         f'    <h1>{esc(dmeta["name"])}</h1>']
    if dmeta.get("desc"):
        b.append(f'    <p class="sub">{esc(dmeta["desc"])}</p>')
    b.append(f'    <p class="stat">共 {len(entries)} 条。</p>')
    b.append("  </header>")
    b.append('  <ul class="cards" style="margin-top:36px">')
    for e in entries:
        b.append(entry_card(e, f'{e["slug"]}/'))
    b.append("  </ul>")
    b.append('  <footer><span>索引由 reindex.py 自动生成</span>'
             '<span><a href="../">← 返回总索引</a></span></footer>')
    return page(f'{dmeta["name"]} · 知识拾遗',
                dmeta.get("desc") or f'{dmeta["name"]}领域的讲解卡片。', "\n".join(b))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="只校验结构与索引是否最新，不写文件")
    args = ap.parse_args()

    domains, problems = load_entries()
    if problems:
        for p in problems:
            print(f"[reindex] 警告：{p}", file=sys.stderr)

    if not README.is_file():
        die("找不到根 README.md")
    text = README.read_text(encoding="utf-8")
    if START not in text or END not in text:
        die(f"README.md 缺少 {START} / {END} 标记，无法定位索引区块")

    head, rest = text.split(START, 1)
    _, tail = rest.split(END, 1)
    new_text = f"{head}{START}\n\n{root_index(domains)}\n{END}{tail}"

    changed = []

    def emit(target, content):
        if not target.is_file() or target.read_text(encoding="utf-8") != content:
            changed.append(str(target.relative_to(ROOT)))
            if not args.check:
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(content, encoding="utf-8")

    emit(README, new_text)
    emit(DOCS / "index.html", site_index_html(domains))

    for dname, (dmeta, entries) in domains.items():
        emit(DOCS / dname / "README.md", domain_readme(dname, dmeta, entries))
        emit(DOCS / dname / "index.html", domain_index_html(dname, dmeta, entries))

    # 关掉 GitHub Pages 的 Jekyll：否则 .md 会被转成 .html，
    # 卡片 HTML 里写死的 ./input.md 之类的链接会集体 404。
    nojekyll = DOCS / ".nojekyll"
    if not nojekyll.exists():
        changed.append("docs/.nojekyll")
        if not args.check:
            nojekyll.write_text("", encoding="utf-8")

    if args.check:
        if changed or problems:
            print("[reindex] 索引未同步或结构有问题：" + ", ".join(changed or ["见上方警告"]))
            sys.exit(1)
        print("[reindex] 索引已是最新。")
    else:
        print(f"[reindex] 完成（{date.today()}）：" + (", ".join(changed) if changed else "无变化"))
        if problems:
            sys.exit(1)


if __name__ == "__main__":
    main()
