#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""重建索引：扫描 docs/<领域>/<条目>/meta.json，生成四份索引。

    README.md               根 README 的 INDEX 区块 —— 给 github.com 仓库主页看
    docs/index.html         站点首页 —— 给 GitHub Pages 看（Pages 源目录是 docs/）
    docs/<领域>/README.md   领域索引（markdown 版）
    docs/<领域>/index.html  领域索引（网页版）

用法（在项目根目录执行）：
    python3 .agents/skills/knowledge-card/scripts/reindex.py
    python3 .agents/skills/knowledge-card/scripts/reindex.py --check   # 只校验，不写入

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
  --bg:#fbfaf7; --bg-soft:#ffffff; --bg-sunk:#f3f1ec;
  --fg:#1b1a18; --fg-soft:#524e49; --fg-dim:#878179;
  --line:#e4e0d8; --line-soft:#efece6;
  --accent:#2b5cd9; --accent-soft:#eef3fe; --accent-line:#cddbfb;
  --shadow-sm:0 1px 2px rgba(20,18,15,.04);
  --shadow:0 1px 3px rgba(20,18,15,.05), 0 10px 26px -6px rgba(20,18,15,.06);
  --shadow-hover:0 4px 12px rgba(20,18,15,.07), 0 14px 32px -8px rgba(43,92,217,.10);
  --radius:14px;
}
@media (prefers-color-scheme: dark){
  :root:not([data-theme="light"]){
    --bg:#131419; --bg-soft:#1a1c23; --bg-sunk:#0e0f13;
    --fg:#eceae5; --fg-soft:#b6b2ab; --fg-dim:#807c75;
    --line:#2b2e38; --line-soft:#21242c;
    --accent:#8ab0ff; --accent-soft:#1a2338; --accent-line:#2c3e66;
    --shadow-sm:0 1px 2px rgba(0,0,0,.30);
    --shadow:0 1px 3px rgba(0,0,0,.35), 0 10px 26px -6px rgba(0,0,0,.35);
    --shadow-hover:0 6px 18px rgba(0,0,0,.45), 0 14px 32px -8px rgba(138,176,255,.12);
  }
}
:root[data-theme="dark"]{
  --bg:#131419; --bg-soft:#1a1c23; --bg-sunk:#0e0f13;
  --fg:#eceae5; --fg-soft:#b6b2ab; --fg-dim:#807c75;
  --line:#2b2e38; --line-soft:#21242c;
  --accent:#8ab0ff; --accent-soft:#1a2338; --accent-line:#2c3e66;
  --shadow-sm:0 1px 2px rgba(0,0,0,.30);
  --shadow:0 1px 3px rgba(0,0,0,.35), 0 10px 26px -6px rgba(0,0,0,.35);
  --shadow-hover:0 6px 18px rgba(0,0,0,.45), 0 14px 32px -8px rgba(138,176,255,.12);
}
*,*::before,*::after{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{
  margin:0; background:var(--bg); color:var(--fg);
  font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Hiragino Sans GB","Microsoft YaHei","Noto Sans CJK SC",sans-serif;
  font-size:17px; line-height:1.8; text-rendering:optimizeLegibility;
  -webkit-font-smoothing:antialiased; text-autospace:normal;
}
.wrap{max-width:780px; margin:0 auto; padding:0 22px 84px}
a{color:var(--accent); text-underline-offset:3px}
header.top{padding:48px 0 28px; border-bottom:1px solid var(--line)}
.topbar{display:flex; align-items:center; justify-content:space-between; gap:12px; margin-bottom:16px}
.brand-badge{
  font-size:12.5px; font-weight:600; color:var(--accent);
  background:var(--accent-soft); border:1px solid var(--accent-line);
  border-radius:999px; padding:2.5px 11px;
}
.crumb-link{
  display:inline-flex; align-items:center; gap:4px;
  background:var(--bg-soft); border:1px solid var(--line); border-radius:999px;
  padding:2.5px 11px; color:var(--fg-soft); text-decoration:none; font-size:13px; font-weight:500;
  box-shadow:var(--shadow-sm); transition:border-color .15s, color .15s;
}
.crumb-link:hover{border-color:var(--accent); color:var(--accent)}
.theme-btn{
  flex:none; display:inline-flex; align-items:center; gap:6px;
  height:32px; padding:0 11px; border-radius:999px;
  border:1px solid var(--line); background:var(--bg-soft); color:var(--fg-soft);
  cursor:pointer; box-shadow:var(--shadow-sm); font-size:12.5px; font-family:inherit;
  transition:border-color .15s, color .15s;
}
.theme-btn:hover{border-color:var(--fg-dim); color:var(--fg)}
.theme-btn svg{width:14px; height:14px; stroke:currentColor; fill:none; stroke-width:1.8; stroke-linecap:round; stroke-linejoin:round}

h1{font-size:clamp(30px,5vw,42px); line-height:1.25; margin:0 0 12px; letter-spacing:-.015em; text-wrap:balance}
.sub{font-size:17.5px; color:var(--fg-soft); margin:0; max-width:60ch; line-height:1.72}

.filter-bar{margin:24px 0 4px; display:grid; gap:12px}
.search-wrap{position:relative}
.search-wrap svg{
  position:absolute; left:14px; top:50%; transform:translateY(-50%);
  width:16px; height:16px; stroke:var(--fg-dim); fill:none; stroke-width:2; pointer-events:none;
}
.search-input{
  width:100%; height:42px; padding:0 56px 0 40px;
  border:1px solid var(--line); border-radius:11px;
  background:var(--bg-soft); color:var(--fg); font-size:15px; font-family:inherit;
  box-shadow:var(--shadow-sm); outline:none; transition:border-color .15s, box-shadow .15s;
}
.search-input::placeholder{color:var(--fg-dim)}
.search-input:focus{border-color:var(--accent); box-shadow:0 0 0 3px var(--accent-soft)}
.search-kbd{
  position:absolute; right:12px; top:50%; transform:translateY(-50%);
  font-size:11.5px; color:var(--fg-dim); background:var(--bg-sunk);
  border:1px solid var(--line); border-radius:5px; padding:1px 6px; pointer-events:none;
}
.tag-bar{display:flex; flex-wrap:wrap; gap:7px; align-items:center}
.tag-pill{
  appearance:none; border:1px solid var(--line); background:var(--bg-soft);
  color:var(--fg-soft); border-radius:999px; padding:3px 11px; font-size:12.5px;
  font-family:inherit; cursor:pointer; transition:all .15s;
}
.tag-pill:hover{border-color:var(--fg-dim); color:var(--fg)}
.tag-pill.active{background:var(--accent); border-color:var(--accent); color:#fff; font-weight:600}
:root[data-theme="dark"] .tag-pill.active{color:#111520}
@media (prefers-color-scheme: dark){
  :root:not([data-theme="light"]) .tag-pill.active{color:#111520}
}

.domain-sec{margin-top:42px}
.domain-sec[hidden]{display:none}
h2{font-size:21px; margin:0 0 4px; letter-spacing:-.005em}
h2 .cnt{font-size:13px; color:var(--fg-dim); font-weight:400; margin-left:8px}
.dsc{margin:0 0 18px; color:var(--fg-dim); font-size:14.5px}
ul.cards{list-style:none; margin:0; padding:0; display:grid; gap:12px}
ul.cards li{
  background:var(--bg-soft); border:1px solid var(--line); border-radius:var(--radius);
  box-shadow:var(--shadow); transition:border-color .16s, transform .16s, box-shadow .16s;
}
ul.cards li:hover{border-color:var(--accent); transform:translateY(-1.5px); box-shadow:var(--shadow-hover)}
ul.cards li[hidden]{display:none}
ul.cards a.hit{display:block; padding:18px 22px; text-decoration:none; color:inherit}
.card-top{display:flex; align-items:baseline; justify-content:space-between; gap:12px; margin-bottom:6px}
.ttl{font-size:18px; font-weight:650; margin:0; color:var(--fg); transition:color .15s}
ul.cards li:hover .ttl{color:var(--accent)}
.arrow-hint{flex:none; font-size:14px; color:var(--fg-dim); transition:transform .16s, color .16s}
ul.cards li:hover .arrow-hint{transform:translateX(3px); color:var(--accent)}
.one{margin:0; color:var(--fg-soft); font-size:15.5px; line-height:1.7}
.metaline{margin:12px 0 0; font-size:12.5px; color:var(--fg-dim); display:flex; flex-wrap:wrap; gap:6px 8px; align-items:center}
.tag{background:var(--bg-sunk); border:1px solid var(--line-soft); border-radius:999px; padding:1.5px 9px; color:var(--fg-soft)}
.metaline time{margin-left:auto; font-variant-numeric:tabular-nums}
.more{margin:14px 0 0; font-size:14.5px; font-weight:500}
.more[hidden]{display:none}
.empty-state{
  display:none; text-align:center; padding:36px 20px; color:var(--fg-dim);
  border:1px dashed var(--line); border-radius:var(--radius); margin-top:24px; font-size:15px;
}
footer{
  margin-top:68px; padding-top:22px; border-top:1px solid var(--line);
  font-size:13.5px; color:var(--fg-dim); display:flex; flex-wrap:wrap; gap:6px 18px; justify-content:space-between;
}
footer a{color:var(--fg-soft); text-decoration:none}
footer a:hover{color:var(--accent); text-decoration:underline}
"""

INDEX_JS = """
(function(){
  var root = document.documentElement,
      btn  = document.getElementById('themeBtn'),
      icon = document.getElementById('themeIcon'),
      txt  = document.getElementById('themeText');
  if (btn) {
    var sunSvg  = '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M4.93 19.07l1.41-1.41M17.66 6.34l1.41-1.41"/></svg>';
    var moonSvg = '<svg viewBox="0 0 24 24"><path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/></svg>';
    function effectiveTheme(){
      var cur = root.getAttribute('data-theme');
      if (cur === 'dark' || cur === 'light') return cur;
      return matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
    }
    function syncBtn(){
      var t = effectiveTheme();
      if (icon) icon.innerHTML = t === 'dark' ? moonSvg : sunSvg;
      if (txt)  txt.textContent = t === 'dark' ? '深色' : '浅色';
    }
    try { var saved = localStorage.getItem('kg-theme'); if (saved) root.setAttribute('data-theme', saved); } catch(e){}
    syncBtn();
    matchMedia('(prefers-color-scheme: dark)').addEventListener('change', syncBtn);
    btn.addEventListener('click', function(){
      var next = effectiveTheme() === 'dark' ? 'light' : 'dark';
      root.setAttribute('data-theme', next);
      try { localStorage.setItem('kg-theme', next); } catch(e){}
      syncBtn();
    });
  }

  var input = document.getElementById('searchInput'),
      pills = [].slice.call(document.querySelectorAll('.tag-pill')),
      secs  = [].slice.call(document.querySelectorAll('.domain-sec')),
      empty = document.getElementById('emptyState'),
      curTag = '';
  if (!input) return;

  function applyFilter(){
    var q = input.value.trim().toLowerCase();
    var filtering = Boolean(q || curTag);
    var totalShown = 0;
    secs.forEach(function(sec){
      var cards = [].slice.call(sec.querySelectorAll('ul.cards > li'));
      var more  = sec.querySelector('.more');
      var cnt   = sec.querySelector('.cnt');
      var secShown = 0, secMatch = 0;
      cards.forEach(function(li){
        var tags = (li.getAttribute('data-tags') || '').split(',');
        var text = (li.getAttribute('data-text') || '').toLowerCase();
        var match = (!curTag || tags.indexOf(curTag) !== -1) && (!q || text.indexOf(q) !== -1);
        if (match) secMatch++;
        var vis = match && (filtering || !li.hasAttribute('data-fold'));
        li.hidden = !vis;
        if (vis) secShown++;
      });
      sec.hidden = (secShown === 0);
      if (cnt)  cnt.textContent = (filtering ? secShown : cards.length) + ' 条';
      if (more) more.hidden = filtering;
      totalShown += secShown;
    });
    if (empty) empty.style.display = totalShown ? 'none' : 'block';
  }

  input.addEventListener('input', applyFilter);
  pills.forEach(function(p){
    p.addEventListener('click', function(){
      curTag = p.getAttribute('data-tag') || '';
      pills.forEach(function(x){ x.classList.toggle('active', x === p); });
      applyFilter();
    });
  });
  addEventListener('keydown', function(e){
    if (e.key === '/' && document.activeElement !== input) {
      e.preventDefault(); input.focus();
    } else if (e.key === 'Escape' && document.activeElement === input) {
      input.value = ''; input.blur(); applyFilter();
    }
  });
})();
"""


def esc(t):
    return html.escape(str(t), quote=True)


def top_tags(entries, limit=10):
    counts = {}
    for e in entries:
        for t in (e.get("tags") or []):
            counts[t] = counts.get(t, 0) + 1
    return [t for t, _ in sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[:limit]]


def filter_bar_html(entries):
    if not entries:
        return ""
    pills = [f'        <button class="tag-pill active" type="button" data-tag="">全部 ({len(entries)})</button>']
    for t in top_tags(entries):
        pills.append(f'        <button class="tag-pill" type="button" data-tag="{esc(t)}">{esc(t)}</button>')
    return "\n".join([
        '    <div class="filter-bar">',
        '      <div class="search-wrap">',
        '        <svg viewBox="0 0 24 24"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg>',
        '        <input class="search-input" id="searchInput" type="search" '
        'placeholder="搜索卡片标题、一句话概括或标签…" autocomplete="off">',
        '        <span class="search-kbd">/</span>',
        '      </div>',
        '      <div class="tag-bar">',
        *pills,
        '      </div>',
        '    </div>',
    ])


def theme_btn_html():
    return (
        '      <button class="theme-btn" id="themeBtn" type="button" '
        'title="切换浅色 / 深色主题" aria-label="切换深浅色主题">\n'
        '        <span id="themeIcon" style="display:inline-flex"></span>\n'
        '        <span id="themeText">主题</span>\n'
        '      </button>'
    )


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
<script>{INDEX_JS}</script>
</body>
</html>
"""


def entry_card(e, href, fold=False):
    tag_list = e.get("tags") or []
    tags = "".join(f'<span class="tag">{esc(t)}</span>' for t in tag_list)
    stamp = e.get("updated") or e["created"]
    search_blob = f"{e['title']} {e['oneliner']} {' '.join(tag_list)}"
    fold_attr = ' data-fold="1" hidden' if fold else ""
    return (f'    <li data-tags="{esc(",".join(tag_list))}" data-text="{esc(search_blob)}"{fold_attr}>'
            f'<a class="hit" href="{esc(href)}">\n'
            f'      <div class="card-top"><p class="ttl">{esc(e["title"])}</p><span class="arrow-hint">→</span></div>\n'
            f'      <p class="one">{esc(e["oneliner"])}</p>\n'
            f'      <p class="metaline">{tags}<time datetime="{esc(stamp)}">{esc(stamp)}</time></p>\n'
            f'    </a></li>')


def site_index_html(domains):
    all_entries = [e for _, entries in domains.values() for e in entries]
    total = len(all_entries)
    badge = f"共 {total} 张卡片 · {len(domains)} 个领域" if total else "知识库"
    b = [
        '  <header class="top">',
        '    <div class="topbar">',
        f'      <span class="brand-badge">{esc(badge)}</span>',
        theme_btn_html(),
        '    </div>',
        "    <h1>知识拾遗</h1>",
        '    <p class="sub">把每一次“这个到底是什么”的提问，沉淀成一张能离线翻看的讲解卡片。'
        '开头永远有一句话概括，中间有 SVG 图解，结尾有自测。</p>',
    ]
    if total:
        b.append(filter_bar_html(all_entries))
    b.append("  </header>")

    if not total:
        b.append("  <p>还没有条目。</p>")
    for dname, (dmeta, entries) in sorted(domains.items()):
        b.append('  <section class="domain-sec">')
        b.append(f'    <h2>{esc(dmeta["name"])}<span class="cnt">{len(entries)} 条</span></h2>')
        if dmeta.get("desc"):
            b.append(f'    <p class="dsc">{esc(dmeta["desc"])}</p>')
        b.append('    <ul class="cards">')
        for idx, e in enumerate(entries):
            b.append(entry_card(e, f'{dname}/{e["slug"]}/', fold=(idx >= PREVIEW)))
        b.append("    </ul>")
        if len(entries) > PREVIEW:
            b.append(f'    <p class="more"><a href="{dname}/">查看 {esc(dmeta["name"])} 全部 '
                     f'{len(entries)} 条 →</a></p>')
        b.append("  </section>")
    if total:
        b.append('  <div class="empty-state" id="emptyState">没有匹配的卡片，换个关键词或点“全部”试试。</div>')
    b.append('  <footer><span>索引由 reindex.py 从各条目的 meta.json 推导生成</span>'
             '<span><a href="https://github.com/VmythV/knowledge-gleanings">GitHub 仓库</a></span></footer>')
    return page("知识拾遗", "一句话概括 + SVG 图解 + 由浅入深的讲解卡片合集。", "\n".join(b))


def domain_index_html(dname, dmeta, entries):
    b = [
        '  <header class="top">',
        '    <div class="topbar">',
        '      <a class="crumb-link" href="../">← 知识拾遗</a>',
        theme_btn_html(),
        '    </div>',
        f'    <h1>{esc(dmeta["name"])}</h1>',
    ]
    if dmeta.get("desc"):
        b.append(f'    <p class="sub">{esc(dmeta["desc"])}</p>')
    if entries:
        b.append(filter_bar_html(entries))
    b.append("  </header>")
    b.append('  <section class="domain-sec" style="margin-top:32px">')
    b.append(f'    <h2 style="margin-bottom:16px">全部卡片<span class="cnt">{len(entries)} 条</span></h2>')
    b.append('    <ul class="cards">')
    for e in entries:
        b.append(entry_card(e, f'{e["slug"]}/'))
    b.append("    </ul>")
    b.append("  </section>")
    if entries:
        b.append('  <div class="empty-state" id="emptyState">没有匹配的卡片，换个关键词或点“全部”试试。</div>')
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
