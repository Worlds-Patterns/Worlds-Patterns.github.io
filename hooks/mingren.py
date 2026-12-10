"""名人命盘页：data/figures.json → `<!-- 名人命盘 -->` 处的卡片。

资料由工作仓库 work/kb/figures 收集与排盘（本站 bazi.js 同一套历法：立春换年、节换月、23 时换日，不作真太阳时校正）。
这里只显示：此人做了什么、出生资料与可信度、四柱、大运（起运岁数与年份）、细盘。不下断语，不评相似；
成组的标注只用作者本人的（author_notes）。
"""
import html
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xipan  # noqa: E402

MARK = "<!-- 名人命盘 -->"
FIELDS = ["计算与信息", "数学", "物理", "化学与生命科学", "天文与地理", "技术与发明", "思想与文学", "命理典籍"]
POS = ["年", "月", "日", "时"]
GAN, ZHI = xipan.GAN, xipan.ZHI
_d = {}


def on_pre_build(config, **kw):
    root = os.path.dirname(os.path.abspath(config["docs_dir"]))
    with open(os.path.join(root, "data", "figures.json"), encoding="utf-8") as f:
        _d.clear(); _d.update(json.load(f))
    for x in _d["figures"]:
        if x["field"] not in FIELDS:
            raise SystemExit(f"figures: {x['name']} 的领域「{x['field']}」不在列表里")


def _wx(c):
    return GAN.index(c) // 2 if c in GAN else xipan.ZWX[ZHI.index(c)]


def _host(u):
    m = re.match(r"https?://([^/]+)", u)
    return (m.group(1) if m else u).replace("www.", "")


def _card(x, notes):
    e = html.escape
    p = x["pillars"]
    four = len(p) == 4
    cols = []
    for i in range(4):
        if i < len(p):
            g = "日主" if i == 2 else xipan.god(p[2][0], p[i][0])
            cols.append(f'<div class="ml-col{" ml-day" if i == 2 else ""}"><small>{POS[i]}</small><b class="wx{_wx(p[i][0])}">{p[i][0]}</b>'
                        f'<b class="wx{_wx(p[i][1])}">{p[i][1]}</b><em>{g}</em></div>')
        else:
            cols.append('<div class="ml-col mr-none"><small>时</small><b>?</b><b>?</b><em>时辰不详</em></div>')
    y0 = int(x["date"][:4])
    start = x["start"]
    ages = [round(start + 10 * k) for k in range(len(x["luck"]))]
    years = [y0 + a for a in ages]
    luck = "".join(f'<span><small>{yr}</small>{s}</span>' for s, yr in zip(x["luck"], years))
    born = f'{x["date"]}（公历）'
    if x["julian"]:
        born += f' · 当时儒略历 {x["julian"]}'
    lunar = x["lunar"]
    if lunar:
        lunar = re.sub(r"\s*\(computed.*?\)", "（据公历推算）", lunar)
        born += f' · {lunar}'
    if x["time"]:
        born += f' · {x["time"]}'
    if x["hour_certain"] is True:
        rel = '<span class="mr-rel ok">时辰有记载</span>'
    elif x["hour_certain"] is False:
        rel = '<span class="mr-rel weak">时辰存疑</span>'
    else:
        rel = '<span class="mr-rel none">无时辰，只排三柱</span>'
    warn = '<div class="ml-warn">⚠ 生日离节气很近，月柱可能差一个月</div>' if x["near_term"] else ""
    tag = "".join(f'<div class="mr-note">✍️ 作者标注：与{e("、".join(m for m in n["members"] if m != x["name"]))}{e(n["label"])}</div>'
                  for n in notes if x["name"] in n["members"])
    src = " · ".join(f'<a href="{e(u)}">{e(_host(u))}</a>' for u in x["sources"][:4])
    xp = xipan.detail(p, x["luck"], "zh", ages=ages, years=years) if four else ""
    life = x["date"][:4] + "–" + (x["death"][:4] if x["death"] else "")
    return (f'<div class="mr-card" id="{e(x["en"].lower().replace(" ", "-").replace(".", ""))}">'
            f'<div class="mr-top"><h3>{e(x["name"])}</h3><span class="mr-en">{e(x["en"])}</span><span class="mr-life">{life}</span></div>'
            f'<p class="mr-what">{e(x["what"])}</p>{tag}'
            f'<div class="mr-born">{e(born)} {rel}</div>'
            + (f'<div class="mr-relnote">{e(x["rel"])}</div>' if x["rel"] else "")
            + f'<div class="ml-grid">{"".join(cols)}</div>'
            f'<div class="ml-luck"><b>大运（{"顺" if x["forward"] else "逆"}行，约 {start:.1f} 岁起）</b>{luck}</div>{warn}{xp}'
            f'<div class="mr-src">来源：{src}</div></div>')


def on_page_markdown(markdown, page, config, files, **kw):
    if MARK not in markdown:
        return markdown
    figs, notes = _d["figures"], _d.get("author_notes", [])
    n4 = sum(1 for x in figs if len(x["pillars"]) == 4)
    nav = "".join(f'<a href="#f-{i}">{f}<em>{sum(1 for x in figs if x["field"] == f)}</em></a>' for i, f in enumerate(FIELDS)
                     if any(x["field"] == f for x in figs))
    out = [f'<p class="mr-sum">共 {len(figs)} 人：{n4} 人有出生时刻、排出四柱；其余只排年月日三柱。</p><div class="mr-nav">{nav}</div>']
    for i, f in enumerate(FIELDS):
        group = [x for x in figs if x["field"] == f]
        if not group:
            continue
        group.sort(key=lambda x: x["date"])
        out.append(f'<h2 id="f-{i}">{f}</h2><div class="mr-grid">{"".join(_card(x, notes) for x in group)}</div>')
    return markdown.replace(MARK, "".join(out))
