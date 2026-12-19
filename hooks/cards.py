"""命例复盘汇总页的卡片墙 + 全书 63 篇关联与对照命例专题馆。

1. `<!-- 复盘卡片 -->`：把 data/fupan-cards.yml（144 篇亲笔复盘）渲染成卡片墙。
2. `<!-- 对照命例 -->`：把 data/duizhao.yml（覆盖《滴天髓阐微》全书 63 篇的六大关系板块）渲染成对照专题馆，
   自动区分「✍️ 我的批注」（144 篇已复盘命例，链至复盘页）与「📖 原书命例」（未复盘原例，链至原书章节锚点），
   并支持从 annotations/duizhao-notes.yml 挂载可选的「✍️ 我的合评」。
3. 独立复盘页末尾 `_crosslink`：自动列出该命例关联的已复盘伙伴例与第 22–63 篇原书关联命例。
"""
from collections import Counter
import glob
import html
import os
import posixpath
import re
import sys

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from t2s import t2s  # noqa: E402
from terminology import clean_en_text  # noqa: E402

MARK = "<!-- 复盘卡片 -->"
MARK2 = "<!-- 对照命例 -->"
POS = ["年干", "年支", "月干", "月支", "日干", "日支", "时干", "时支"]
POS_EN = ["Year Stem", "Year Branch", "Month Stem", "Month Branch", "Day Stem", "Day Branch", "Hour Stem", "Hour Branch"]
GAN, ZHI = "甲乙丙丁戊己庚辛壬癸", "子丑寅卯辰巳午未申酉戌亥"
WX = {"木": 0, "火": 1, "土": 2, "金": 3, "水": 4}
GAN_WX = {g: "木火土金水"[i // 2] for i, g in enumerate(GAN)}
ZHI_WX = dict(zip(ZHI, "水土木木土火火土金金土水"))
Y = {"吉": 6, "平": 17, "凶": 28}
V = {"吉": "vg", "平": "vp", "凶": "vx"}
REGION = {b: "东南西北"[((i - 2) % 12) // 3] for i, b in enumerate(ZHI)}
GAN_PY_MAP = dict(zip(GAN, ["Jia", "Yi", "Bing", "Ding", "Wu", "Ji", "Geng", "Xin", "Ren", "Gui"]))
ZHI_PY_MAP = dict(zip(ZHI, ["Zi", "Chou", "Yin", "Mao", "Chen", "Si", "Wu", "Wei", "Shen", "You", "Xu", "Hai"]))

_cards: list[dict] = []
_cards_en: dict[str, dict] = {}
_book: dict[str, str] = {}
_all_charts: dict[str, dict] = {}
_nav_en: dict[str, str] = {}
_dz_sections: list[dict] = []
_dz_groups: list[dict] = []
_dz_book_summaries: dict[str, dict] = {}
_my_group_notes: dict[str, dict] = {}


def _anchor_id(raw: str) -> str:
    return re.sub(r"[^0-9a-z]+", "-", raw.lower().replace("·", "-")).strip("-")


def _rel_chart_href(from_dir: str, rel_src: str, anchor: str) -> str:
    target_dir = rel_src[:-3] if rel_src.endswith(".md") else rel_src
    rel_p = posixpath.relpath(target_dir, from_dir)
    return f"{rel_p}/#{anchor}"


def _load_nav_en(root: str) -> dict[str, str]:
    out: dict[str, str] = {}
    mk = os.path.join(root, "mkdocs.yml")
    if os.path.isfile(mk):
        mk_data = yaml.load(open(mk, encoding="utf-8"), Loader=yaml.BaseLoader) or {}
        for plug in mk_data.get("plugins") or []:
            if isinstance(plug, dict) and "i18n" in plug:
                for lc in (plug["i18n"] or {}).get("languages") or []:
                    if isinstance(lc, dict) and lc.get("locale") == "en":
                        out.update(lc.get("nav_translations") or {})
    return out


def on_pre_build(config, **kw):
    docs = config["docs_dir"]
    root = os.path.dirname(os.path.abspath(docs))
    if not os.path.isfile(os.path.join(root, "data", "fupan-cards.yml")):
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    _nav_en.clear()
    _nav_en.update(_load_nav_en(root))

    with open(os.path.join(root, "data", "fupan-cards.yml"), encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}
    en_path = os.path.join(root, "data", "fupan-cards.en.yml")
    _cards_en.clear()
    if os.path.isfile(en_path):
        with open(en_path, encoding="utf-8") as f:
            _cards_en.update(yaml.safe_load(f) or {})

    _book.clear()
    _all_charts.clear()
    pillars: dict[str, list[str]] = {}
    for f in sorted(glob.glob(os.path.join(docs, "ditiansui", "*", "*.md"))):
        if f.endswith(".en.md") or f.endswith("index.md"):
            continue
        rel_src = os.path.relpath(f, docs).replace(os.sep, "/")
        s = open(f, encoding="utf-8").read()
        ch_m = re.search(r"^#\s+(.+)$", s, flags=re.M)
        chap_zh = t2s(ch_m.group(1).strip()) if ch_m else os.path.basename(f)[:-3]
        chap_en = _nav_en.get(chap_zh, chap_zh)
        num_m = re.match(r"ditiansui/[^/]+/(\d+)-", rel_src)
        ch_num = num_m.group(1) if num_m else ""
        for m in re.finditer(r"^::: 命例 (DTS·\d\d·\d\d)\n(.*?)\n---\n(.*?)\n:::", s, flags=re.S | re.M):
            cid, meta, raw_b = m.group(1), m.group(2), m.group(3)
            p_m = re.search(r"^四柱:\s*(.+)$", meta, flags=re.M)
            l_m = re.search(r"^大运:\s*(.*)$", meta, flags=re.M)
            z_m = re.search(r"^造:\s*(.*)$", meta, flags=re.M)
            ps = p_m.group(1).split() if p_m else []
            lks = re.findall(r"[甲乙丙丁戊己庚辛壬癸][子丑寅卯辰巳午未申酉戌亥]", l_m.group(1)) if l_m else []
            clean_b = re.sub(r"\s*<!--.*?-->\s*", "", raw_b)
            if ps:
                pillars[cid] = ps
            _book[cid] = clean_b
            _all_charts[cid] = {
                "id": cid,
                "pillars": ps,
                "lucks": lks,
                "sex": z_m.group(1).strip() if z_m else "",
                "chap_zh": chap_zh,
                "chap_en": chap_en,
                "ch_num": ch_num,
                "rel_src": rel_src,
                "anchor": _anchor_id(cid),
                "reviewed": False,
            }

    _cards.clear()
    seen: set[str] = set()
    for f in sorted(glob.glob(os.path.join(docs, "ditiansui", "fupan", "[0-9]*-[0-9]*.md"))):
        if f.endswith(".en.md"):
            continue
        slug = os.path.basename(f)[:-3]
        cid = "DTS·" + slug.replace("-", "·")
        s = open(f, encoding="utf-8").read()
        t = re.search(r"^# (.)(.)(..)(坤|女)?造", s, flags=re.M)
        lk = re.search(r"核定大运（.*?）[：:]\s*(.*)", s)
        d = data.get(cid)
        if d is None and "\n来源: 补编\n" in s:
            continue
        if not (t and lk and d and cid in pillars):
            raise SystemExit(f"fupan-cards: {cid} 缺标题、核定大运、盘面或卡片文字")
        luck = re.findall(r"`(..)`", lk.group(1))
        for b in d.get("book") or []:
            if not b.get("tag") or not b.get("quote") or b["quote"] not in _book.get(cid, ""):
                raise SystemExit(f"fupan-cards: {cid} 的结局标签「{b.get('tag')}」引句不在原批里：{b.get('quote')}")
        used = []
        for g in d["luck"]:
            if g["v"] not in Y:
                raise SystemExit(f"fupan-cards: {cid} 的大运判断只能是 吉/平/凶")
            for x in g["steps"]:
                if x not in luck or x in used:
                    raise SystemExit(f"fupan-cards: {cid} 的大运「{x}」不在核定大运里，或重复")
                used.append(x)
        card_rec = dict(
            d,
            id=cid,
            slug=slug,
            stem=t.group(1),
            phase=t.group(2),
            season=t.group(3),
            female=bool(t.group(4)),
            pillars=pillars[cid],
            lucks=luck,
            reviewed=True,
        )
        _cards.append(card_rec)
        seen.add(cid)
        if cid in _all_charts:
            _all_charts[cid].update(card_rec)
            _all_charts[cid]["reviewed"] = True

    extra = set(data) - seen
    if extra:
        raise SystemExit(f"fupan-cards: 卡片文字里有没有对应复盘页的编号：{sorted(extra)}")

    _dz_sections.clear()
    _dz_groups.clear()
    _dz_book_summaries.clear()
    with open(os.path.join(root, "data", "duizhao.yml"), encoding="utf-8") as f:
        dz_raw = yaml.safe_load(f) or {}

    if isinstance(dz_raw, dict) and "groups" in dz_raw:
        _dz_sections.extend(dz_raw.get("sections") or [])
        _dz_book_summaries.update(dz_raw.get("book_summaries") or {})
        for vcid, vinfo in (dz_raw.get("virtual_charts") or {}).items():
            parent = _all_charts.get(vinfo.get("inline_of", ""), {})
            _all_charts[vcid] = {
                "id": vcid,
                "virtual": True,
                "inline_of": vinfo.get("inline_of", ""),
                "pillars": list(vinfo["pillars"]),
                "lucks": list(vinfo.get("luck") or []),
                "sex": vinfo.get("sex", ""),
                "chap_zh": vinfo.get("ch_zh") or parent.get("chap_zh", ""),
                "chap_en": vinfo.get("ch_en") or parent.get("chap_en", ""),
                "ch_num": parent.get("ch_num", ""),
                "rel_src": vinfo.get("rel_src") or parent.get("rel_src", ""),
                "anchor": vinfo.get("anchor") or parent.get("anchor", ""),
                "badge_zh": vinfo.get("badge_zh", "📖 原批附载命盘"),
                "badge_en": vinfo.get("badge_en", "📖 Inline chart"),
                "who_zh": vinfo.get("who_zh", ""),
                "who_en": vinfo.get("who_en", ""),
                "summary_zh": vinfo.get("summary_zh", ""),
                "summary_en": vinfo.get("summary_en", ""),
                "reviewed": False,
            }
        seen_gids: set[str] = set()
        for g in dz_raw.get("groups") or []:
            gid = g["id"]
            if gid in seen_gids:
                raise SystemExit(f"duizhao: 重复的关系编号 {gid}")
            seen_gids.add(gid)
            cids = g.get("charts") or []
            if len(cids) < 2:
                raise SystemExit(f"duizhao: {gid} 至少需要两张命盘")
            for cid in cids:
                if cid not in _all_charts:
                    raise SystemExit(f"duizhao: {gid} 引用了不存在的命例 {cid}")
                ch_info = _all_charts[cid]
                if not ch_info.get("reviewed") and not ch_info.get("virtual") and cid not in _dz_book_summaries:
                    raise SystemExit(f"duizhao: 未复盘命例 {cid} 缺少 book_summaries 客观提要")
            for q in g.get("quotes") or []:
                q_cid, q_txt = q["chart"], q["text"]
                if q_txt not in _book.get(q_cid, ""):
                    raise SystemExit(f"duizhao: {gid} 引句不在 {q_cid} 的原批里：{q_txt}")
            _dz_groups.append(g)

    _my_group_notes.clear()
    notes_p = os.path.join(os.path.dirname(os.path.abspath(docs)), "annotations", "duizhao-notes.yml")
    if not os.path.isfile(notes_p):
        notes_p = os.path.join(root, "annotations", "duizhao-notes.yml")
    if os.path.isfile(notes_p):
        loaded_notes = yaml.safe_load(open(notes_p, encoding="utf-8")) or {}
        if isinstance(loaded_notes, dict):
            for gid, nobj in loaded_notes.items():
                if isinstance(nobj, dict) and (nobj.get("note_zh") or nobj.get("note_en")):
                    _my_group_notes[str(gid)] = nobj


def _curve(c) -> str:
    v = [None] * len(c["lucks"])
    for g in c["luck"]:
        for x in g["steps"]:
            v[c["lucks"].index(x)] = g["v"]
    segs, cur = [], []
    for k, x in enumerate(v):
        if x:
            cur.append((k + 0.5, Y[x]))
        elif cur:
            segs.append(cur)
            cur = []
    if cur:
        segs.append(cur)
    paths = ""
    for s in segs:
        d = f"M{s[0][0]} {s[0][1]}"
        for (x0, y0), (x1, y1) in zip(s, s[1:]):
            mx = (x0 + x1) / 2
            d += f"C{mx} {y0} {mx} {y1} {x1} {y1}"
        paths += (
            f'<path class="fc-area" d="{d}L{s[-1][0]} 34L{s[0][0]} 34Z"/>'
            f'<path class="fc-line" d="{d}" vector-effect="non-scaling-stroke"/>'
        )
    n = len(v)
    dots = "".join(f'<u class="{V[x]}" style="left:{(k + .5) / n * 100:.2f}%;top:{Y[x]}px"></u>' for k, x in enumerate(v) if x)
    cells = "".join(
        f'<span class="{V[x] if x else "none"}" title="{GAN_PY_MAP.get(a[0], a[0])}-{ZHI_PY_MAP.get(a[1], a[1])}">{a[0]}<br>{a[1]}</span>'
        for a, x in zip(c["lucks"], v)
    )
    return (
        f'<div class="fc-luck" style="grid-template-columns:repeat({n},minmax(0,1fr))">'
        f'<svg viewBox="0 0 {n} 34" preserveAspectRatio="none" aria-hidden="true">'
        f'<line class="fc-mid" x1="0" x2="{n}" y1="17" y2="17" vector-effect="non-scaling-stroke"/>{paths}</svg>'
        f'{dots}{cells}</div>'
    )


WX_PY = {"木": "Mu", "火": "Huo", "土": "Tu", "金": "Jin", "水": "Shui"}
WX_CHIP_EN = {"木": "Mu 木", "火": "Huo 火", "土": "Tu 土", "金": "Jin 金", "水": "Shui 水"}
V_EN = {"吉": "Fav", "平": "Mix", "凶": "Unfav"}
SEASON_EN = {
    "孟春": "Early spring", "仲春": "Mid-spring", "季春": "Late spring",
    "孟夏": "Early summer", "仲夏": "Midsummer", "季夏": "Late summer",
    "孟秋": "Early autumn", "仲秋": "Mid-autumn", "季秋": "Late autumn", "深秋": "Late autumn",
    "孟冬": "Early winter", "仲冬": "Midwinter", "季冬": "Late winter",
}
_EN_TAG_RULES = [
    ("Jinshi / Hanlin", re.compile(r"\b(?:jinshi|hanlin|palace[- ]exam|metropolitan exam)\b", re.I)),
    ("Minister / Governor", re.compile(r"\b(?:emperor|grand secretary|cabinet|minister|governor|commissioner|vice-regal)\b", re.I)),
    ("Prefect / Magistrate", re.compile(r"\b(?:prefect|sub-prefect|magistrate|intendant)\b", re.I)),
    ("Provincial Juren", re.compile(r"\b(?:juren|provincial[- ]exam|provincial graduate)\b", re.I)),
    ("Wealth / Merchant", re.compile(r"\b(?:merchant|trade|commerce|hundred thousand|tens of thousands|wealthy|fortune|million)\b", re.I)),
    ("Military", re.compile(r"\b(?:military|general|commander|army|battle|killed in action)\b", re.I)),
    ("Monk / Ruin", re.compile(r"\b(?:monk|begg|ruin|destitut|poverty|died young|drowned|lost his entire|shaved his head)\b", re.I)),
    ("Longevity", re.compile(r"\b(?:eighty|ninety|long life|longevity)\b", re.I)),
]


def _inline_md(s: str) -> str:
    if not s:
        return ""
    out = html.escape(s)
    out = re.sub(r"`([^`]+)`", r"<code>\1</code>", out)
    out = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", out)
    out = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", out)
    return out


def _protect_who_html(who: str) -> str:
    if not who:
        return ""
    esc = html.escape(who)
    m_par = re.search(r"(（[^）]{1,14}）|\s*\([^)]{1,26}\))$", esc)
    if m_par and m_par.start() > 0:
        return esc[:m_par.start()] + f'<span class="nw">{m_par.group(1)}</span>'
    if len(who) >= 7 and re.search(r"[\u4e00-\u9fff]{2}$", esc):
        return esc[:-2] + f'<span class="nw">{esc[-2:]}</span>'
    return esc


def _en_card_tags(c: dict) -> list[str]:
    en_d = _cards_en.get(c["id"]) or {}
    blob = f"{en_d.get('who', '')} {en_d.get('book', '')}"
    return [lbl for lbl, rx in _EN_TAG_RULES if rx.search(blob)]


def _card(c, chap) -> str:
    e = html.escape
    pl = "".join(
        f'<div class="fc-pl{" day" if i == 2 else ""}"><b class="wx{WX[GAN_WX[p[0]]]}">{p[0]}</b><b class="wx{WX[ZHI_WX[p[1]]]}">{p[1]}</b></div>'
        for i, p in enumerate(c["pillars"])
    )
    stages = "".join(
        f'<li><i class="{V[g["v"]]}">{g["v"]}</i><em>{e(g["stage"])} · {" ".join(g["steps"])}</em><b>{e(g["note"])}</b></li>'
        for g in c["luck"]
    )
    book = c.get("book") or []
    tags = [b["tag"] for b in book]
    qs = []
    for b in book:
        if b["quote"] not in qs:
            qs.append(b["quote"])
    tg = "".join(f'<span class="{"hyp" if t.startswith("假设") else ""}">{e(t)}</span>' for t in dict.fromkeys(tags))
    bk = (
        f'<div class="fc-book"><div class="fc-tags">{tg}</div><p>「{e(t2s("……".join(qs)))}」<cite>原批</cite></p></div>'
        if book
        else '<div class="fc-book"><p class="none">原批没有交代此人的结局。</p></div>'
        if "book" in c
        else ""
    )
    text = " ".join(
        [
            c["id"], c["who"], " ".join(tags), t2s(" ".join(qs)), c["life"], c["point_title"], c["point"],
            chap, c["stem"] + c["phase"], c["season"], "".join(c["pillars"]), "".join(c["lucks"]),
        ]
        + [g["note"] for g in c["luck"]]
    )
    return (
        f'<a class="fc-card" href="{c["slug"]}/" data-id="{e(c["id"])}" data-tags="{e("|".join(dict.fromkeys(tags)), quote=True)}" '
        f'data-ph="{c["phase"]}" data-ch="{c["slug"][:2]}" data-chn="{e(chap)}" data-q="{e(text, quote=True)}">'
        f'<div class="fc-top"><span class="anno-badge">✍️ 我的批注</span><span>《滴天髓》· {e(chap)}</span></div>'
        f'<div class="fc-who"><h3>{_protect_who_html(c["who"])}</h3></div>{bk}<p class="fc-life">{e(c["life"])}</p>'
        f'<div class="fc-pt"><small>特别标出</small><b>{e(c["point_title"])}</b><p>{e(c["point"])}</p></div>'
        f'<div class="fc-chart"><small>四柱（年月日时）</small><small>八步大运 · 每步约十年 →</small><div class="fc-pillars">{pl}</div>{_curve(c)}</div>'
        f'<ul class="fc-stages">{stages}</ul>'
        f'<div class="fc-foot"><i class="wx{WX[c["phase"]]}"></i>{c["stem"]}{c["phase"]}日主 · {c["season"]}生{" · 女" if c["female"] else ""}<span>读全文 →</span></div></a>'
    )


def _card_en(c, chap_en: str) -> str:
    e = html.escape
    en_d = _cards_en.get(c["id"]) or {}
    who = clean_en_text(en_d.get("who") or "Classical chart", True)
    book_v = clean_en_text(en_d.get("book") or "", True)
    pt_t = clean_en_text(en_d.get("point_title") or "", True)
    pt_b = clean_en_text(en_d.get("point") or "", True)
    tags = _en_card_tags(c)
    pl = "".join(
        f'<div class="fc-pl{" day" if i == 2 else ""}" title="{GAN_PY_MAP[p[0]]}-{ZHI_PY_MAP[p[1]]}">'
        f'<b class="wx{WX[GAN_WX[p[0]]]}">{p[0]}</b><b class="wx{WX[ZHI_WX[p[1]]]}">{p[1]}</b></div>'
        for i, p in enumerate(c["pillars"])
    )
    stages = "".join(
        f'<li><i class="{V[g["v"]]}">{V_EN[g["v"]]}</i>'
        f'<em>{" · ".join(f"{GAN_PY_MAP.get(s[0], s[0])}-{ZHI_PY_MAP.get(s[1], s[1])}" for s in g["steps"])}</em></li>'
        for g in c["luck"]
    )
    tg_html = "".join(f"<span>{e(t)}</span>" for t in tags)
    tags_wrap = f'<div class="fc-tags">{tg_html}</div>' if tg_html else ""
    bk = (
        f'<div class="fc-book">{tags_wrap}<p>“{e(book_v)}”<cite>Book</cite></p></div>'
        if book_v
        else (f'<div class="fc-book">{tags_wrap}<p class="none">Outcome not stated in original text.</p></div>' if tags_wrap else "")
    )
    py_pillars = " ".join(f"{GAN_PY_MAP[p[0]]}-{ZHI_PY_MAP[p[1]]}" for p in c["pillars"])
    py_lucks = " ".join(f"{GAN_PY_MAP.get(x[0], x[0])}-{ZHI_PY_MAP.get(x[1], x[1])}" for x in c["lucks"] if len(x) == 2)
    season_lbl = SEASON_EN.get(c["season"], "Classical chart")
    stem_py = GAN_PY_MAP.get(c["stem"], c["stem"])
    ph_py = WX_PY.get(c["phase"], "")
    text = " ".join([
        c["id"], who, " ".join(tags), book_v, pt_t, pt_b, chap_en,
        stem_py, ph_py, season_lbl, py_pillars, py_lucks, "".join(c["pillars"]), "".join(c["lucks"]),
    ])
    return (
        f'<a class="fc-card" href="{c["slug"]}/" data-id="{e(c["id"])}" data-tags="{e("|".join(tags), quote=True)}" '
        f'data-ph="{c["phase"]}" data-ch="{c["slug"][:2]}" data-chn="{e(chap_en)}" data-q="{e(text, quote=True)}">'
        f'<div class="fc-top"><span class="anno-badge">✍️ My review</span><span>Di Tian Sui · {e(chap_en)}</span></div>'
        f'<div class="fc-who"><h3>{_protect_who_html(who)}</h3></div>{bk}'
        f'<div class="fc-pt"><small>Key takeaway</small><b>{e(pt_t)}</b><p>{e(pt_b)}</p></div>'
        f'<div class="fc-chart"><small>Four Pillars (Y·M·D·H)</small><small>8 Dayun cycles · ~10 yrs →</small><div class="fc-pillars">{pl}</div>{_curve(c)}</div>'
        f'<ul class="fc-stages">{stages}</ul>'
        f'<div class="fc-foot"><i class="wx{WX[c["phase"]]}"></i>{stem_py} ({ph_py}) day · {season_lbl}{" · Female" if c["female"] else ""}<span>Read review →</span></div></a>'
    )


def _forward(c) -> bool:
    if not c.get("lucks") or not c.get("pillars") or len(c["pillars"]) < 2:
        return True
    first = c["lucks"][0]
    if len(first) != 2 or first[0] not in GAN or c["pillars"][1][0] not in GAN:
        return True
    return GAN.index(first[0]) == (GAN.index(c["pillars"][1][0]) + 1) % 10


def _regions(c, n=6) -> str:
    return "".join(REGION[x[1]] for x in c["lucks"][:n] if len(x) == 2 and x[1] in REGION)


def _opposite(by: dict[str, dict]) -> list[dict]:
    """144 篇已复盘命例内：同日干、同月令，大运一顺一逆、前六步所走的方至多两步相同，且四柱至少有三个字同位相同。"""
    from itertools import combinations
    out = []
    for a, b in combinations(sorted(by), 2):
        A, B = by[a], by[b]
        if A["pillars"][2][0] != B["pillars"][2][0] or A["pillars"][1][1] != B["pillars"][1][1] or _forward(A) == _forward(B):
            continue
        ov = sum(x == y for x, y in zip(_regions(A), _regions(B)))
        same = sum(x == y for x, y in zip("".join(A["pillars"]), "".join(B["pillars"])))
        if ov <= 2 and same >= 3:
            out.append((-same, a, b))
    return [dict(a=a, b=b) for _, a, b in sorted(out)]


def _side_any(cid: str, ref_pillars: list[str] | None, lang: str, is_ref: bool = False) -> str:
    e = html.escape
    c = _all_charts[cid]
    fa = "".join(c["pillars"])
    fb = "".join(ref_pillars) if ref_pillars else fa
    cells = []
    for i, p in enumerate(c["pillars"]):
        g, z = p[0], p[1]
        ds_cls = " df" if (not is_ref and len(fa) == 8 and len(fb) == 8 and fa[2 * i] != fb[2 * i]) else ""
        db_cls = " df" if (not is_ref and len(fa) == 8 and len(fb) == 8 and fa[2 * i + 1] != fb[2 * i + 1]) else ""
        tip = f' title="{GAN_PY_MAP.get(g, g)}-{ZHI_PY_MAP.get(z, z)}"' if lang == "en" else ""
        cells.append(
            f'<span class="pl{" day" if i == 2 else ""}"{tip}>'
            f'<b class="wx{WX[GAN_WX[g]]}{ds_cls}">{g}</b>'
            f'<b class="wx{WX[ZHI_WX[z]]}{db_cls}">{z}</b></span>'
        )
    pl = '<div class="wp-nc-pl">' + "".join(cells) + "</div>"
    chap_lbl = c.get("chap_en") if lang == "en" else c.get("chap_zh")
    ch_num = c.get("ch_num", "")

    if c.get("reviewed"):
        href = f'../fupan/{c["slug"]}/'
        if lang == "en":
            en_d = _cards_en.get(cid, {})
            badge_cls = "anno-badge"
            badge = "✍️ My review"
            who = clean_en_text(en_d.get("who") or c["who"], True)
            q_txt = clean_en_text(en_d.get("book") or "", True)
            q_html = f'<div class="wp-nc-q"><span>Book · </span>{e(q_txt)}</div>' if q_txt else ""
            pt_title = clean_en_text(en_d.get("point_title") or "", True)
            pt_body = clean_en_text(en_d.get("point") or "", True)
            foot_lbl = f"Ch. {ch_num} · {chap_lbl}"
            more_lbl = "Read review →"
        else:
            badge_cls = "anno-badge"
            badge = "✍️ 我的批注"
            who = c["who"]
            qs = list(dict.fromkeys(b["quote"] for b in (c.get("book") or []) if b.get("quote")))
            q_html = f'<div class="wp-nc-q"><span>原批 · </span>「{e(t2s("……".join(qs[:2])))}」</div>' if qs else ""
            pt_title = c.get("point_title") or ""
            pt_body = c.get("point") or ""
            foot_lbl = f"第 {ch_num} 篇《{chap_lbl}》"
            more_lbl = "读复盘 →"
    else:
        href = _rel_chart_href("ditiansui/duizhao", c["rel_src"], c["anchor"])
        bs = c if c.get("virtual") else (_dz_book_summaries.get(cid) or {})
        badge_cls = "anno-badge anno-badge-book"
        if lang == "en":
            badge = c.get("badge_en", "📖 Book chart") if c.get("virtual") else "📖 Book chart"
            who = clean_en_text(bs.get("who_en") or chap_lbl or "Book chart", True)
            q_html = ""
            pt_title = ""
            pt_body = clean_en_text(bs.get("summary_en") or "", True)
            foot_lbl = f"Ch. {ch_num} · {chap_lbl}"
            more_lbl = "View in chapter →"
        else:
            badge = c.get("badge_zh", "📖 原批附载命盘") if c.get("virtual") else "📖 原书命例"
            who = bs.get("who_zh") or f"《{chap_lbl}》命例"
            q_html = ""
            pt_title = ""
            pt_body = bs.get("summary_zh") or ""
            foot_lbl = f"第 {ch_num} 篇《{chap_lbl}》"
            more_lbl = "看原书命例 →"

    if c.get("lucks"):
        if lang == "en":
            dir_lbl = "Dayun · Forward" if _forward(c) else "Dayun · Backward"
            seq = " · ".join(f"{GAN_PY_MAP.get(x[0], x[0])}-{ZHI_PY_MAP.get(x[1], x[1])}" for x in c["lucks"][:6])
        else:
            dir_lbl = f'大运{"顺" if _forward(c) else "逆"}行'
            seq = " → ".join(c["lucks"][:6])
        luck_html = f'<div class="wp-nc-luck"><b>{e(dir_lbl)}</b><span>{e(seq)}</span></div>'
    else:
        no_lk = "Dayun omitted in this chapter's summary entry" if lang == "en" else "原书本处仅点题，未重列大运"
        luck_html = f'<div class="wp-nc-luck"><span>{e(no_lk)}</span></div>'

    ref_pill = (
        f'<span class="dz-ref-pill">{"Reference" if lang == "en" else "基准盘"}</span> '
        if is_ref
        else ""
    )
    pt_html = f'<div class="wp-nc-pt">{_inline_md(pt_title)}</div>' if pt_title else ""
    return (
        f'<a class="wp-note-card{" dz-is-book" if not c.get("reviewed") else ""}" href="{e(href)}" data-id="{e(cid)}">'
        f'<div class="wp-nc-top"><span class="{badge_cls}">{e(badge)}</span>{pl}</div>'
        f'<div class="wp-nc-who">{ref_pill}{_protect_who_html(who)}</div>'
        f'{q_html}{pt_html}'
        f'<div class="wp-nc-body">{_inline_md(pt_body)}</div>'
        f'{luck_html}'
        f'<div class="wp-nc-foot"><span>{e(foot_lbl)}</span><b>{e(more_lbl)}</b></div>'
        f'</a>'
    )


_REL_BADGE = {
    "self_trio": ("自造三联", "Autobiographical Trio", "hair"),
    "twins_same_pillar": ("同胞双生", "Same-Hour Twins", "similar"),
    "twins_adjacent_hour": ("双生跨时", "Boundary Twins", "hair"),
    "same_person_reused": ("一命重见", "Revisited Chart", "similar"),
    "same_chart_divergent_story": ("同盘异断", "Divergent Biographies", "hair"),
    "one_or_two_char_flip": ("毫厘千里", "Hair's Breadth", "hair"),
    "eight_char_anagram": ("同字换位", "8-Char Anagram", "hair"),
    "opposite_dayun": ("运途顺逆", "Opposite Dayun", "dayun"),
    "same_suiyun_contrast": ("同岁运生死", "Shared Annual Clash", "dayun"),
    "multi_chart_group": ("多造合论", "Multi-Chart Cohort", "dayun"),
    "doctrinal_contrast": ("原书对举", "Book Contrast", "similar"),
    "cross_chapter_near_match": ("跨篇暗合", "Cross-Chapter Match", "hair"),
}


def _group_metrics(cids: list[str]) -> dict:
    p0 = "".join(_all_charts[cids[0]]["pillars"])
    p1 = "".join(_all_charts[cids[1]]["pillars"])
    ham = sum(x != y for x, y in zip(p0, p1)) if len(p0) == 8 and len(p1) == 8 else None
    bag = sum((Counter(p0) - Counter(p1)).values()) if len(p0) == 8 and len(p1) == 8 else None
    pref = 0
    for pa, pb in zip(_all_charts[cids[0]]["pillars"], _all_charts[cids[1]]["pillars"]):
        if pa == pb:
            pref += 1
        else:
            break
    return {"hamming": ham, "multiset_diff": bag, "shared_prefix_pillars": pref}


def _render_group_card(g: dict, lang: str) -> str:
    e = html.escape
    gid = g["id"]
    anc = _anchor_id(gid)
    cids = g["charts"]
    rtype = g.get("relation_type", "doctrinal_contrast")
    prov = g.get("provenance", "author_explicit")
    zh_lbl, en_lbl, cat_style = _REL_BADGE.get(rtype, _REL_BADGE["doctrinal_contrast"])
    cat_lbl = en_lbl if lang == "en" else zh_lbl

    ref_cid = g.get("ref_chart")
    if len(cids) == 2:
        sides_cls = "wp-pc-sides"
        sides_html = (
            _side_any(cids[0], _all_charts[cids[1]]["pillars"], lang)
            + _side_any(cids[1], _all_charts[cids[0]]["pillars"], lang)
        )
    elif len(cids) == 3:
        sides_cls = "wp-pc-sides wp-pc-sides-3"
        rc = ref_cid if ref_cid in cids else cids[1]
        r_pillars = _all_charts[rc]["pillars"]
        sides_html = "".join(
            _side_any(cid, r_pillars, lang, is_ref=(cid == rc))
            for cid in cids
        )
    else:
        sides_cls = "wp-pc-sides wp-pc-sides-multi"
        sides_html = "".join(_side_any(cid, None, lang) for cid in cids)

    has_rev = any(_all_charts[c].get("reviewed") for c in cids)
    all_rev = all(_all_charts[c].get("reviewed") for c in cids)

    if lang == "en":
        tag_txt = clean_en_text(g.get("tag_en") or g.get("said_en") or "", True)
        prov_txt = "Explicit in book" if prov == "author_explicit" else "Programmatic match"
        meta_txt = f"{clean_en_text(g.get('said_en') or '', True)} · {prov_txt}".strip(" ·")
        note_txt = clean_en_text(g.get("note_en") or "", True)
        note_lbl = "Textual & structural note"
    else:
        tag_txt = g.get("tag_zh") or g.get("said") or ""
        prov_txt = "原书明言" if prov == "author_explicit" else "程序检出"
        meta_txt = f"{g.get('said') or ''} · {prov_txt}".strip(" ·")
        note_txt = g.get("note_zh") or ""
        note_lbl = "对照考据"

    note_html = f'<div class="wp-pc-note"><b>{e(note_lbl)}</b>{_inline_md(note_txt)}</div>' if note_txt else ""

    quotes = g.get("quotes") or []
    quote_html = ""
    if quotes:
        if lang == "en":
            q_items = "".join(
                f'<li><em>{e((_all_charts.get(q["chart"]) or {}).get("chap_en") or "Book")}</em>: 「{e(t2s(q["text"]))}」</li>'
                for q in quotes
            )
            quote_html = (
                f'<details class="ml-orig dz-orig-quote">'
                f'<summary>Original Chinese quote ({len(quotes)})</summary>'
                f'<ul>{q_items}</ul></details>'
            )
        else:
            q_chaps = [(_all_charts.get(q["chart"]) or {}).get("chap_zh") or "" for q in quotes]
            multi_chap = len({x for x in q_chaps if x}) > 1
            q_joined = "；".join(
                f'「{e(t2s(q["text"]))}」' + (f'（《{e(ch_n)}》）' if (multi_chap and ch_n) else "")
                for q, ch_n in zip(quotes, q_chaps)
            )
            quote_html = f'<div class="wp-pc-note dz-quote-line"><b>原批原话</b>{q_joined}</div>'

    my_n = _my_group_notes.get(gid)
    my_html = ""
    if my_n:
        my_txt = (my_n.get("note_en") if lang == "en" else my_n.get("note_zh")) or ""
        if my_txt:
            my_lbl = "✍️ My comparison note" if lang == "en" else "✍️ 我的合评"
            dt = f' <small>({e(str(my_n["date"]))})</small>' if my_n.get("date") else ""
            my_html = f'<div class="wp-pc-mynote"><b>{my_lbl}{dt}</b>{_inline_md(my_txt)}</div>'

    q_tokens = [
        gid, rtype, prov, tag_txt, meta_txt, note_txt,
        " ".join(cids),
        " ".join("".join(_all_charts[c]["pillars"]) for c in cids),
        " ".join(
            " ".join(f"{GAN_PY_MAP.get(p[0], '')}-{ZHI_PY_MAP.get(p[1], '')}" for p in _all_charts[c]["pillars"])
            for c in cids
        ),
        " ".join(_all_charts[c].get("chap_zh", "") + " " + _all_charts[c].get("chap_en", "") for c in cids),
        " ".join(
            (_cards_en.get(c, {}).get("who", "") + " " + _all_charts[c].get("who", ""))
            if _all_charts[c].get("reviewed")
            else (
                (_dz_book_summaries.get(c, {}).get("who_zh", "") + " " + _dz_book_summaries.get(c, {}).get("who_en", ""))
                if not _all_charts[c].get("virtual")
                else (_all_charts[c].get("who_zh", "") + " " + _all_charts[c].get("who_en", ""))
            )
            for c in cids
        ),
    ]
    q_blob = " ".join(q_tokens)

    return (
        f'<div class="wp-pair-card" id="{e(anc)}" data-dz-card data-cat="{e(cat_style)}" '
        f'data-prov="{e(prov)}" data-hasrev="{"1" if has_rev else "0"}" data-allrev="{"1" if all_rev else "0"}" '
        f'data-q="{e(q_blob, quote=True)}">'
        f'<div class="wp-pc-head"><div class="wp-pc-title">'
        f'<span class="wp-pc-cat wp-cat-{e(cat_style)}">{e(cat_lbl)}</span>'
        f'<span class="wp-pc-tag">{_inline_md(tag_txt)}</span></div>'
        f'<a class="wp-pc-chap" href="#{e(anc)}">{_inline_md(meta_txt)}</a></div>'
        f'<div class="{sides_cls}">{sides_html}</div>'
        f'{note_html}{quote_html}{my_html}</div>'
    )


def all_relation_groups() -> list[dict]:
    """返回全书所有关系组（含 data/duizhao.yml 的 78 组 + 程序自动检出的 144 例内同格逆运组），供 kb.py 导出 relations.json。"""
    out = [dict(g) for g in _dz_groups]
    existing_pairs = {frozenset(g["charts"]) for g in _dz_groups if len(g["charts"]) == 2}
    by_rev = {c["id"]: c for c in _cards}
    idx = 1
    for o in _opposite(by_rev):
        pair_set = frozenset((o["a"], o["b"]))
        if pair_set in existing_pairs:
            continue
        A, B = by_rev[o["a"]], by_rev[o["b"]]
        same = sum(x == y for x, y in zip("".join(A["pillars"]), "".join(B["pillars"])))
        ds, mb = A["pillars"][2][0], A["pillars"][1][1]
        out.append({
            "id": f"REL·OPP·{idx:02d}",
            "section": "implicit",
            "relation_type": "opposite_dayun",
            "provenance": "structural_discovery",
            "featured": False,
            "charts": [o["a"], o["b"]],
            "said": "同日干同月令 · 大运一顺一逆",
            "said_en": "Same day stem & month branch · Opposite Dayun directions",
            "tag_zh": f"同为{ds}日、生于{mb}月 · 四柱 {same} 字同位而大运一顺一逆",
            "tag_en": f"Same {GAN_PY_MAP[ds]} day, {ZHI_PY_MAP[mb]} month · {same} matching slots with opposite Dayun trajectories",
            "note_zh": "",
            "note_en": "",
            "quotes": [],
        })
        idx += 1
    return out


def _duizhao(markdown: str, lang: str = "zh") -> str:
    e = html.escape
    groups_all = all_relation_groups()
    by_sec: dict[str, list[dict]] = {}
    for g in groups_all:
        by_sec.setdefault(g["section"], []).append(g)

    total_n = len(groups_all)
    explicit_n = sum(1 for g in groups_all if g.get("provenance") == "author_explicit")
    disc_n = total_n - explicit_n
    rev_n = sum(1 for g in groups_all if any(_all_charts[c].get("reviewed") for c in g["charts"]))

    if lang == "en":
        nav_labels = {
            "self": "1 · Ren's Trio",
            "twins": "2 · Twins",
            "reused": "3 · Reused & Divergent",
            "hair": "4 · 1-Char & Anagrams",
            "dayun": "5 · Dayun & Doctrine",
            "implicit": "6 · Cross-Chapter Matches",
        }
        ph = "Search: Ren Tieqiao, twins, Dong Gao, prefect, monk, Jia-Wu…"
        f_all, f_exp, f_disc, f_rev = f"All {total_n}", f"Explicit in book {explicit_n}", f"Programmatic {disc_n}", f"Includes my review {rev_n}"
        tpl_all, tpl_hit = f"{total_n} groups across 63 chapters", "{k} / {n} groups"
        empty_msg = "No comparison groups match the current filter."
    else:
        nav_labels = {
            "self": "一 · 自造三联",
            "twins": "二 · 同胞双生",
            "reused": "三 · 重见与异断",
            "hair": "四 · 毫厘与换位",
            "dayun": "五 · 运途与法理",
            "implicit": "六 · 跨篇暗合",
        }
        ph = "搜：任铁樵、双生、董中堂、知府、为僧、同盘、甲午…"
        f_all, f_exp, f_disc, f_rev = f"全部 {total_n}", f"原书明言 {explicit_n}", f"程序检出 {disc_n}", f"含我的复盘 {rev_n}"
        tpl_all, tpl_hit = f"全书 63 篇共 {total_n} 组", "{k} / {n} 组"
        empty_msg = "没有匹配的关联命例组。"

    sec_jumps = "".join(
        f'<a class="dz-jump-pill" href="#{e(sec["id"])}">{e(nav_labels.get(sec["id"], sec["id"]))}'
        f'<em>{len(by_sec.get(sec["id"], []))}</em></a>'
        for sec in _dz_sections
    )
    bar_html = (
        f'<div class="dz-hub-bar">'
        f'<div class="dz-jumps">{sec_jumps}</div>'
        f'<div class="dz-controls" hidden>'
        f'<input type="search" placeholder="{e(ph)}" aria-label="{e(ph)}">'
        f'<div class="fc-chips">'
        f'<button type="button" class="fc-chip on" data-dz-f="" aria-pressed="true">{e(f_all)}</button>'
        f'<button type="button" class="fc-chip" data-dz-f="explicit" aria-pressed="false">{e(f_exp)}</button>'
        f'<button type="button" class="fc-chip" data-dz-f="discovery" aria-pressed="false">{e(f_disc)}</button>'
        f'<button type="button" class="fc-chip" data-dz-f="reviewed" aria-pressed="false">{e(f_rev)}</button>'
        f'</div>'
        f'<span class="dz-count" data-tpl-all="{e(tpl_all)}" data-tpl-hit="{e(tpl_hit)}">{e(tpl_all)}</span>'
        f'</div></div>'
    )

    sec_blocks = []
    for sec in _dz_sections:
        sid = sec["id"]
        s_groups = by_sec.get(sid, [])
        if not s_groups:
            continue
        if lang == "en":
            stitle = sec["title_en"]
            sintro = sec["intro_en"]
        else:
            stitle = f'{sec["num"]}、{sec["title_zh"]}'
            sintro = sec["intro_zh"]

        if sid == "reused":
            same_p = [g for g in s_groups if g.get("subsection") != "divergent"]
            div_p = [g for g in s_groups if g.get("subsection") == "divergent"]
            sub1 = "3A · Same Historical Person Revisited Across Chapters (6 pairs)" if lang == "en" else "3A · 同一人物跨篇互见（含《地位》篇四位中堂尚书点题复现，共 6 组）"
            sub2 = "3B · Identical Pillars & Dayun, Divergent Life Stories (2 pairs)" if lang == "en" else "3B · 同盘同运而原批生平迥异（「同盘异断」两桩悬案，共 2 组）"
            body_html = (
                f'<h3 class="dz-subhead">{e(sub1)}</h3>'
                f'<div class="wp-pairs-list">{"".join(_render_group_card(g, lang) for g in same_p)}</div>'
                f'<h3 class="dz-subhead">{e(sub2)}</h3>'
                f'<div class="wp-pairs-list">{"".join(_render_group_card(g, lang) for g in div_p)}</div>'
            )
        elif sec.get("fold_rest"):
            open_gs = [g for g in s_groups if g.get("featured")]
            rest_gs = [g for g in s_groups if not g.get("featured")]
            open_html = f'<div class="wp-pairs-list">{"".join(_render_group_card(g, lang) for g in open_gs)}</div>' if open_gs else ""
            if rest_gs:
                sum_lbl = (
                    f"Expand remaining {len(rest_gs)} groups in this section"
                    if lang == "en"
                    else f"展开本节其余 {len(rest_gs)} 组对照命例"
                )
                rest_html = (
                    f'<details class="wp-charts-fold dz-more" data-dz-more>'
                    f'<summary>{e(sum_lbl)}</summary>'
                    f'<div class="wp-pairs-list">{"".join(_render_group_card(g, lang) for g in rest_gs)}</div>'
                    f'</details>'
                )
            else:
                rest_html = ""
            body_html = open_html + rest_html
        else:
            body_html = f'<div class="wp-pairs-list">{"".join(_render_group_card(g, lang) for g in s_groups)}</div>'

        sintro_html = e(sintro)
        sintro_html = re.sub(r"`([^`]+)`", r"<code>\1</code>", sintro_html)
        sintro_html = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", sintro_html)
        sintro_html = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", sintro_html)

        sec_blocks.append(
            f'<section class="dz-sec" id="{e(sid)}" data-dz-sec>'
            f'<h2>{e(stitle)}</h2>'
            f'<p class="dz-sec-intro">{sintro_html}</p>'
            f'{body_html}</section>'
        )

    hub_html = (
        f'<div class="dz-hub" data-duizhao-hub>'
        f'{bar_html}'
        f'{"".join(sec_blocks)}'
        f'<p class="fc-empty dz-empty" hidden>{e(empty_msg)}</p>'
        f'</div>'
    )
    return markdown.replace(MARK2, hub_html)


def _crosslink(markdown: str, slug: str, lang: str = "zh") -> str:
    """复盘页末尾：列出与本例有关联的全部伙伴命例（兼顾已复盘页与第 22–63 篇原书命例）。只加链接，不动复盘正文。"""
    e = html.escape
    cid = "DTS·" + slug.replace("-", "·")
    if cid not in _all_charts:
        return markdown
    from_dir = f"ditiansui/fupan/{slug}"
    items: list[tuple[str, str, str, str]] = []
    seen_o: set[str] = set()

    for g in all_relation_groups():
        if cid not in g["charts"]:
            continue
        for o in g["charts"]:
            if o == cid or o in seen_o or o not in _all_charts:
                continue
            seen_o.add(o)
            oc = _all_charts[o]
            if oc.get("reviewed"):
                href = f'../{oc["slug"]}/'
                if lang == "en":
                    who = clean_en_text(_cards_en.get(o, {}).get("who") or oc["who"], True)
                    badge = "✍️ Review"
                else:
                    who = oc["who"]
                    badge = "✍️ 复盘"
            else:
                href = _rel_chart_href(from_dir, oc["rel_src"], oc["anchor"])
                bs = oc if oc.get("virtual") else (_dz_book_summaries.get(o) or {})
                if lang == "en":
                    who = clean_en_text(bs.get("who_en") or o, True)
                    badge = f'📖 Ch. {oc.get("ch_num", "")} {oc.get("chap_en", "")}'
                else:
                    who = bs.get("who_zh") or o
                    badge = f'📖 第 {oc.get("ch_num", "")} 篇《{oc.get("chap_zh", "")}》'
            why = clean_en_text(g.get("said_en") or "", True) if lang == "en" else (g.get("said") or "")
            items.append((href, who, badge, why))

    if not items:
        return markdown
    lis = "".join(
        f'<li><a href="{e(href)}">{e(who)}</a><em>{e(badge)}</em><span>{e(why)}</span></li>'
        for href, who, badge, why in items
    )
    if lang == "en":
        return (
            markdown.rstrip()
            + f'\n\n<div class="dz-see"><b>📎 Related &amp; paired charts</b><ul>{lis}</ul>'
            + '<a class="dz-all" href="../../duizhao/">Explore all 63-chapter paired &amp; related charts →</a></div>\n'
        )
    return (
        markdown.rstrip()
        + f'\n\n<div class="dz-see"><b>📎 关联与对照命例</b><ul>{lis}</ul>'
        + '<a class="dz-all" href="../../duizhao/">看全书 63 篇关联与对照专题 →</a></div>\n'
    )


def on_page_markdown(markdown, page, config, files, **kw):
    src = page.file.src_uri
    lang = "en" if src.endswith(".en.md") or str((config.get("theme") or {}).get("language", "")).startswith("en") else "zh"
    last = src.rsplit("/", 1)[-1]
    if src.startswith("ditiansui/fupan/") and re.match(r"\d\d-\d\d(\.en)?\.md$", last):
        slug = last[:-6] if last.endswith(".en.md") else last[:-3]
        if not (page.meta and page.meta.get("description")):
            cid = "DTS·" + slug.replace("-", "·")
            by = {c["id"]: c for c in _cards}
            if cid in by:
                if lang == "en":
                    ec = _cards_en.get(cid) or {}
                    raw = f"{ec.get('who', '')} — {ec.get('point_title', '')}: {ec.get('point', '')}".strip(" —:")
                    desc = clean_en_text(raw)
                    if len(desc) > 200:
                        desc = desc[:197].rsplit(" ", 1)[0] + "…"
                else:
                    c = by[cid]
                    desc = f"{c['who']}（{' '.join(c['pillars'])}）· {c['point_title']}：{c['point']}"
                    if len(desc) > 140:
                        desc = desc[:139] + "…"
                if desc:
                    page.meta["description"] = desc
        return _crosslink(markdown, slug, lang=lang)
    if src in ("ditiansui/fupan/index.md", "ditiansui/fupan/index.en.md"):
        if lang == "en":
            markdown = markdown.replace("| ID | Chart | Four pillars |", "| # | Chart | Four pillars |")
            markdown = re.sub(r"\[`DTS·\d\d·(\d\d)`\]", lambda m: f"[Case {int(m.group(1))}]", markdown)
            m_dir = re.search(r"\n(## Knowing Fate \{ #04 \}.*)\Z", markdown, flags=re.S)
            if m_dir:
                dir_body = m_dir.group(1).strip()
                markdown = (
                    markdown[:m_dir.start()]
                    + '\n\n<details class="wp-charts-fold fc-dir-fold" data-fc-dir markdown>\n'
                    + "<summary>Expand chapter-by-chapter directory table (all 144 translated case reviews)</summary>\n\n"
                    + dir_body
                    + "\n\n</details>\n"
                )
        else:
            markdown = markdown.replace("| 编号 | 命例 | 四柱 |", "| 例次 | 命例 | 四柱 |")
            markdown = re.sub(r"\[`DTS·\d\d·(\d\d)`\]", lambda m: f"[第 {int(m.group(1))} 例]", markdown)
            m_dir = re.search(r"\n## 按章目录\n(.*)\Z", markdown, flags=re.S)
            if m_dir:
                dir_body = m_dir.group(1).strip()
                markdown = (
                    markdown[:m_dir.start()]
                    + '\n\n<details class="wp-charts-fold fc-dir-fold" data-fc-dir markdown>\n'
                    + "<summary>展开按章完整目录表（共 296 篇 · 含 144 篇亲笔复盘与 152 篇 🔍 待审补编草稿）</summary>\n\n"
                    + dir_body
                    + "\n\n</details>\n"
                )
    if MARK2 in markdown:
        return _duizhao(markdown, lang=lang)
    if MARK not in markdown:
        return markdown
    if lang == "en":
        out, last_ch = [], None
        for c in _cards:
            ch = c["slug"][:2]
            chap_en = (_all_charts.get(c["id"]) or {}).get("chap_en") or f"Ch. {int(ch)}"
            if ch != last_ch:
                k = sum(1 for x in _cards if x["slug"][:2] == ch)
                out.append(f'<div class="fc-gh"><b>{html.escape(chap_en)}</b><span>Ch. {int(ch)} · {k} {"case" if k == 1 else "cases"}</span></div>')
                last_ch = ch
            out.append(_card_en(c, chap_en))
        cnt_en: dict[str, int] = {}
        for c in _cards:
            for t in _en_card_tags(c):
                cnt_en[t] = cnt_en.get(t, 0) + 1
        top_en = [lbl for lbl, _ in _EN_TAG_RULES if cnt_en.get(lbl, 0) >= 2]
        tiers = "".join(
            f'<button type="button" class="fc-chip" data-k="tag" data-v="{html.escape(t)}">{html.escape(t)}<em>{cnt_en[t]}</em></button>'
            for t in top_en
        )
        phs = "".join(
            f'<button type="button" class="fc-chip" data-k="ph" data-v="{p}"><i class="wx{WX[p]}"></i>{WX_CHIP_EN[p]}<em>{sum(1 for c in _cards if c["phase"] == p)}</em></button>'
            for p in WX
        )
        tagrow = f'<div class="fc-chips"><span>Book outcome</span>{tiers}</div>' if tiers else ""
        bar = (
            f'<div class="fc-bar" hidden><input type="search" placeholder="Search: Qianlong, Hanlin, prefect, monk, clash, Jia-Zi…" aria-label="Search case reviews">'
            f'{tagrow}<div class="fc-chips"><span>Day stem</span>{phs}</div>'
            f'<div class="fc-seg" data-seg="dense"><button type="button" data-v="" class="on">Full</button><button type="button" data-v="1">Compact</button></div>'
            f'<span class="fc-legend"><span class="vg"><i></i>Fav</span><span class="vp"><i></i>Mix</span><span class="vx"><i></i>Unfav</span></span>'
            f'<span class="fc-count"></span></div>'
        )
        wall = f'<div class="fc" data-cards data-lang="en">{bar}<div class="fc-grid">{"".join(out)}</div><p class="fc-empty" hidden>No matching case reviews.</p></div>'
        return markdown.replace(MARK, wall)

    chaps = dict((n, t) for t, n in re.findall(r"^#+ (\S+) \{ #(\d\d) \}", markdown, flags=re.M))
    out, last_ch = [], None
    for c in _cards:
        ch = c["slug"][:2]
        chap_zh = (_all_charts.get(c["id"]) or {}).get("chap_zh") or chaps.get(ch, ch)
        if ch != last_ch:
            k = sum(1 for x in _cards if x["slug"][:2] == ch)
            out.append(f'<div class="fc-gh"><b>{html.escape(chap_zh)}</b><span>第 {ch} 篇 · {k} 例</span></div>')
            last_ch = ch
        out.append(_card(c, chap_zh))
    cnt: dict[str, int] = {}
    for c in _cards:
        for t in dict.fromkeys(b["tag"] for b in (c.get("book") or [])):
            cnt[t] = cnt.get(t, 0) + 1
    top = sorted((t for t in cnt if cnt[t] >= 3 and not t.startswith("假设")), key=lambda t: -cnt[t])[:16]
    tiers = "".join(f'<button type="button" class="fc-chip" data-k="tag" data-v="{html.escape(t)}">{html.escape(t)}<em>{cnt[t]}</em></button>' for t in top)
    phs = "".join(f'<button type="button" class="fc-chip" data-k="ph" data-v="{p}"><i class="wx{WX[p]}"></i>{p}<em>{sum(1 for c in _cards if c["phase"] == p)}</em></button>' for p in WX)
    tagrow = f'<div class="fc-chips"><span>原批所载</span>{tiers}</div>' if tiers else ""
    bar = (
        f'<div class="fc-bar" hidden><input type="search" placeholder="搜：知县、破家、丧妻、甲子…（标签与原文都能搜）" aria-label="搜索命例">'
        f'{tagrow}<div class="fc-chips"><span>日主</span>{phs}</div>'
        f'<div class="fc-seg" data-seg="dense"><button type="button" data-v="" class="on">完整</button><button type="button" data-v="1">紧凑</button></div>'
        f'<span class="fc-legend"><span class="vg"><i></i>吉</span><span class="vp"><i></i>平</span><span class="vx"><i></i>凶</span></span>'
        f'<span class="fc-count"></span></div>'
    )
    wall = f'<div class="fc" data-cards data-lang="zh">{bar}<div class="fc-grid">{"".join(out)}</div><p class="fc-empty" hidden>没有符合条件的命例</p></div>'
    return markdown.replace(MARK, wall)
