"""名人命盘页：data/figures.json（及 figures.en.json）→ `<!-- 名人命盘 -->` 处的卡片与筛选条。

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
from terminology import clean_en_text  # noqa: E402

MARK = "<!-- 名人命盘 -->"
FIELDS = ["计算与信息", "数学", "物理", "化学与生命科学", "天文与地理", "技术与发明", "思想与文学", "命理典籍"]
FIELDS_EN = {
    "计算与信息": "Computing & Information",
    "数学": "Mathematics",
    "物理": "Physics",
    "化学与生命科学": "Chemistry & Life Sciences",
    "天文与地理": "Astronomy & Earth",
    "技术与发明": "Technology & Invention",
    "思想与文学": "Thought & Literature",
    "命理典籍": "Classical Bazi Authors",
}
POS = ["年", "月", "日", "时"]
POS_EN = ["Year", "Month", "Day", "Hour"]
GAN, ZHI = xipan.GAN, xipan.ZHI
GAN_PY = ["Jia", "Yi", "Bing", "Ding", "Wu", "Ji", "Geng", "Xin", "Ren", "Gui"]
ZHI_PY = ["Zi", "Chou", "Yin", "Mao", "Chen", "Si", "Wu", "Wei", "Shen", "You", "Xu", "Hai"]
TEN_EN = {
    "比肩": "Bijian", "劫财": "Jiecai", "食神": "Shishen", "伤官": "Shangguan",
    "偏财": "Piancai", "正财": "Zhengcai", "七杀": "Qisha", "正官": "Zhengguan",
    "偏印": "Pianyin", "正印": "Zhengyin",
}
_d, _en = {}, {"author_notes": {}, "figures": {}}


def _lang(page, config) -> str:
    src_path = getattr(getattr(page, "file", None), "src_path", "") or ""
    if src_path.endswith(".en.md"):
        return "en"
    return "en" if str((config.get("theme") or {}).get("language") or "zh").startswith("en") else "zh"


def on_pre_build(config, **kw):
    root = os.path.dirname(os.path.abspath(config["docs_dir"]))
    repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    with open(os.path.join(root, "data", "figures.json"), encoding="utf-8") as f:
        _d.clear()
        _d.update(json.load(f))
    en_p = os.path.join(root, "data", "figures.en.json")
    if not os.path.isfile(en_p):
        en_p = os.path.join(repo_root, "data", "figures.en.json")
    _en["author_notes"], _en["figures"] = {}, {}
    if os.path.isfile(en_p):
        with open(en_p, encoding="utf-8") as f:
            raw_en = json.load(f)
            _en["author_notes"] = raw_en.get("author_notes") or {}
            _en["figures"] = raw_en.get("figures") or {}
    for x in _d["figures"]:
        if x["field"] not in FIELDS:
            raise SystemExit(f"figures: {x['name']} 的领域「{x['field']}」不在列表里")


def _wx(c):
    return GAN.index(c) // 2 if c in GAN else xipan.ZWX[ZHI.index(c)]


def _host(u):
    m = re.match(r"https?://([^/]+)", u)
    return (m.group(1) if m else u).replace("www.", "")


def _py_gz(gz: str) -> str:
    if len(gz) == 2 and gz[0] in GAN and gz[1] in ZHI:
        return f"{GAN_PY[GAN.index(gz[0])]}-{ZHI_PY[ZHI.index(gz[1])]}"
    return gz


def _card(x, notes, lang: str = "zh"):
    e = html.escape
    p = x["pillars"]
    four = len(p) == 4
    cols = []
    pos_tbl = POS_EN if lang == "en" else POS
    for i in range(4):
        if i < len(p):
            g_zh = "日主" if i == 2 else xipan.god(p[2][0], p[i][0])
            g = ("Day stem" if g_zh == "日主" else TEN_EN.get(g_zh, g_zh)) if lang == "en" else g_zh
            py_sub = f'<span class="ml-py">{_py_gz(p[i])}</span>' if lang == "en" else ""
            cols.append(f'<div class="ml-col{" ml-day" if i == 2 else ""}"><small>{pos_tbl[i]}</small><b class="wx{_wx(p[i][0])}">{p[i][0]}</b>'
                        f'<b class="wx{_wx(p[i][1])}">{p[i][1]}</b>{py_sub}<em>{g}</em></div>')
        else:
            na_lbl = "not given" if lang == "en" else "时辰不详"
            cols.append(f'<div class="ml-col mr-none"><small>{pos_tbl[i]}</small><b>?</b><b>?</b><em>{na_lbl}</em></div>')

    y0 = int(x["date"][:4])
    start = x["start"]
    ages = [round(start + 10 * k) for k in range(len(x["luck"]))]
    years = [y0 + a for a in ages]
    if lang == "en":
        luck = "".join(f'<span><small>{yr}</small>{e(_py_gz(s))}</span>' for s, yr in zip(x["luck"], years))
    else:
        luck = "".join(f'<span><small>{yr}</small>{s}</span>' for s, yr in zip(x["luck"], years))

    en_meta = (_en.get("figures") or {}).get(x["en"], {}) if lang == "en" else {}
    what_txt = clean_en_text(en_meta.get("what") or x["what"], True) if lang == "en" else x["what"]
    rel_note = clean_en_text(en_meta.get("rel") or x["rel"], True) if lang == "en" else x["rel"]

    if lang == "en":
        born = f'{x["date"]} (Gregorian)'
        if x["julian"]:
            born += f' · Julian {x["julian"]}'
        lunar = x["lunar"]
        if lunar:
            lunar = re.sub(r"\s*\(computed.*?\)", " (computed from Gregorian)", lunar)
            born += f' · {lunar}'
        if x["time"]:
            born += f' · {x["time"]}'
        if x["hour_certain"] is True:
            rel = '<span class="mr-rel ok">Birth time recorded</span>'
        elif x["hour_certain"] is False:
            rel = '<span class="mr-rel weak">Birth time uncertain</span>'
        else:
            rel = '<span class="mr-rel none">3 pillars only</span>'
        warn = '<div class="ml-warn">⚠ Birth date lies close to a solar-term boundary; the month pillar may shift by one.</div>' if x["near_term"] else ""
        tags = []
        for n in notes:
            if x["name"] in n["members"]:
                peers = [m["en"] for m in _d["figures"] if m["name"] in n["members"] and m["name"] != x["name"]]
                n_en = (_en.get("author_notes") or {}).get(n["label"], {})
                n_lbl = n_en.get("label") or n["label"]
                tags.append(f'<div class="mr-note">✍️ Author\'s note: with {e(", ".join(peers))} — {e(clean_en_text(n_lbl, True))}</div>')
        tag = "".join(tags)
        luck_hdr = f'Dayun ({"Forward" if x["forward"] else "Backward"}, from age ~{start:.1f})'
        src_pfx = "Sources: "
        xp = ""
        name_head = f'<h3>{e(x["en"])}</h3><span class="mr-en">{e(x["name"])}</span>'
    else:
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
        luck_hdr = f'大运（{"顺" if x["forward"] else "逆"}行，约 {start:.1f} 岁起）'
        src_pfx = "来源："
        xp = xipan.detail(p, x["luck"], "zh", ages=ages, years=years) if four else ""
        name_head = f'<h3>{e(x["name"])}</h3><span class="mr-en">{e(x["en"])}</span>'

    src = " · ".join(f'<a href="{e(u)}">{e(_host(u))}</a>' for u in x["sources"][:4])
    life = x["date"][:4] + "–" + (x["death"][:4] if x["death"] else "")
    has_note = any(x["name"] in n["members"] for n in notes)
    field_lbl = FIELDS_EN.get(x["field"], x["field"]) if lang == "en" else x["field"]
    q_str = " ".join([
        x["name"], x["en"], field_lbl, what_txt, x["date"][:4],
        " ".join(p), " ".join(_py_gz(g) for g in p),
    ]).lower()
    return (
        f'<div class="mr-card" id="{e(x["en"].lower().replace(" ", "-").replace(".", ""))}" '
        f'data-four="{"1" if four else "0"}" data-noted="{"1" if has_note else "0"}" data-q="{e(q_str)}">'
        f'<div class="mr-top">{name_head}<span class="mr-life">{life}</span></div>'
        f'<p class="mr-what">{e(what_txt)}</p>{tag}'
        f'<div class="mr-born">{e(born)} {rel}</div>'
        + (f'<div class="mr-relnote">{e(rel_note)}</div>' if rel_note else "")
        + f'<div class="ml-grid">{"".join(cols)}</div>'
        f'<div class="ml-luck"><b>{e(luck_hdr)}</b>{luck}</div>{warn}{xp}'
        f'<div class="mr-src">{src_pfx}{src}</div></div>'
    )


def on_page_markdown(markdown, page, config, files, **kw):
    if MARK not in markdown:
        return markdown
    lang = _lang(page, config)
    e = html.escape
    figs, notes = _d["figures"], _d.get("author_notes", [])
    n_tot = len(figs)
    n4 = sum(1 for x in figs if len(x["pillars"]) == 4)
    n3 = n_tot - n4
    n_noted = sum(1 for x in figs if any(x["name"] in n["members"] for n in notes))

    if lang == "en":
        summary = f'<p class="mr-sum">{n_tot} figures: {n4} with recorded or estimated birth times (4 pillars); {n3} with 3 pillars only.</p>'
        nav = "".join(
            f'<a href="#f-{i}">{e(FIELDS_EN.get(f, f))}<em>{sum(1 for x in figs if x["field"] == f)}</em></a>'
            for i, f in enumerate(FIELDS) if any(x["field"] == f for x in figs)
        )
        bar = (
            f'<div class="mr-bar" hidden>'
            f'<input type="search" placeholder="Search name, field, or pillars (e.g. Geng-Wu)…" aria-label="Search notable figures">'
            f'<button type="button" class="fc-chip on" data-mk="mode" data-v="" aria-pressed="true">All<em>{n_tot}</em></button>'
            f'<button type="button" class="fc-chip" data-mk="mode" data-v="four" aria-pressed="false">4 Pillars (timed)<em>{n4}</em></button>'
            f'<button type="button" class="fc-chip" data-mk="mode" data-v="three" aria-pressed="false">3 Pillars only<em>{n3}</em></button>'
            + (f'<button type="button" class="fc-chip" data-mk="mode" data-v="noted" aria-pressed="false">✍️ Annotated<em>{n_noted}</em></button>' if n_noted else "")
            + f'<span class="mr-count" data-tpl-all="{n_tot} figures" data-tpl-hit="{{k}} / {n_tot}">{n_tot} figures</span>'
            f'</div>'
        )
        empty_msg = '<p class="mr-empty" hidden>No matching figures found.</p>'
    else:
        summary = f'<p class="mr-sum">共 {n_tot} 人：{n4} 人有出生时刻、排出四柱；其余只排年月日三柱。</p>'
        nav = "".join(
            f'<a href="#f-{i}">{e(f)}<em>{sum(1 for x in figs if x["field"] == f)}</em></a>'
            for i, f in enumerate(FIELDS) if any(x["field"] == f for x in figs)
        )
        bar = (
            f'<div class="mr-bar" hidden>'
            f'<input type="search" placeholder="搜姓名、领域、四柱干支（如 丙午）…" aria-label="筛选名人命盘">'
            f'<button type="button" class="fc-chip on" data-mk="mode" data-v="" aria-pressed="true">全部<em>{n_tot}</em></button>'
            f'<button type="button" class="fc-chip" data-mk="mode" data-v="four" aria-pressed="false">四柱齐全<em>{n4}</em></button>'
            f'<button type="button" class="fc-chip" data-mk="mode" data-v="three" aria-pressed="false">只排三柱<em>{n3}</em></button>'
            + (f'<button type="button" class="fc-chip" data-mk="mode" data-v="noted" aria-pressed="false">✍️ 有标注<em>{n_noted}</em></button>' if n_noted else "")
            + f'<span class="mr-count" data-tpl-all="共 {n_tot} 人" data-tpl-hit="{{k}} / {n_tot} 人">共 {n_tot} 人</span>'
            f'</div>'
        )
        empty_msg = '<p class="mr-empty" hidden>没有匹配的人物。</p>'

    secs = []
    for i, f in enumerate(FIELDS):
        group = [x for x in figs if x["field"] == f]
        if not group:
            continue
        group.sort(key=lambda x: x["date"])
        f_title = FIELDS_EN.get(f, f) if lang == "en" else f
        secs.append(
            f'<section class="mr-sec" data-mr-sec>'
            f'<h2 id="f-{i}">{e(f_title)}</h2>'
            f'<div class="mr-grid">{"".join(_card(x, notes, lang=lang) for x in group)}</div>'
            f'</section>'
        )
    wall = f'<div class="mr-wall" data-mingren>{summary}<div class="mr-nav">{nav}</div>{bar}{"".join(secs)}{empty_msg}</div>'
    return markdown.replace(MARK, wall)
