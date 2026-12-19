"""命例复盘汇总页的卡片墙：把 data/fupan-cards.yml 渲染成卡片，替换页面里的 `<!-- 复盘卡片 -->`。

每张卡：此人是谁、做到多高、一句生平；「特别标出」的精炼版（卡片的重心）；四柱与八步大运，
大运按复盘第 4 段分段，画成一条高低曲线（吉在上、凶在下）。盘面取自各章的命例，大运取自复盘页的「核定大运」。
卡片文字在 data/fupan-cards.yml，是对复盘原文的提要，原文在各复盘页，不在这里改。
筛选、分组、搜索由 docs/assets/js/cards.js 负责；没有脚本时就是一面按章节排的卡片墙。
"""
import glob
import html
import os
import re

import sys
from collections import Counter

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from t2s import t2s  # noqa: E402

MARK = "<!-- 复盘卡片 -->"
MARK2 = "<!-- 对照命例 -->"
POS = ["年干", "年支", "月干", "月支", "日干", "日支", "时干", "时支"]
GAN, ZHI = "甲乙丙丁戊己庚辛壬癸", "子丑寅卯辰巳午未申酉戌亥"
WX = {"木": 0, "火": 1, "土": 2, "金": 3, "水": 4}
GAN_WX = {g: "木火土金水"[i // 2] for i, g in enumerate(GAN)}
ZHI_WX = dict(zip(ZHI, "水土木木土火火土金金土水"))
Y = {"吉": 6, "平": 17, "凶": 28}
V = {"吉": "vg", "平": "vp", "凶": "vx"}
_cards = []
_cards_en = {}
_book, _pairs = {}, []


def on_pre_build(config, **kw):
    docs = config["docs_dir"]
    root = os.path.dirname(os.path.abspath(docs))
    with open(os.path.join(root, "data", "fupan-cards.yml"), encoding="utf-8") as f:
        data = yaml.safe_load(f)
    en_path = os.path.join(root, "data", "fupan-cards.en.yml")
    _cards_en.clear()
    if os.path.isfile(en_path):
        with open(en_path, encoding="utf-8") as f:
            _cards_en.update(yaml.safe_load(f) or {})
    pillars = {}
    for f in glob.glob(os.path.join(docs, "ditiansui", "*", "*.md")):
        if f.endswith(".en.md"):
            continue
        s = open(f, encoding="utf-8").read()
        for m in re.finditer(r"^::: 命例 (DTS·\d\d·\d\d)\n(.*?)\n---\n", s, flags=re.S | re.M):
            p = re.search(r"^四柱:\s*(.+)$", m.group(2), flags=re.M)
            if p:
                pillars[m.group(1)] = p.group(1).split()
        for m in re.finditer(r"^::: 命例 (DTS·\d\d·\d\d)\n.*?\n---\n(.*?)\n:::", s, flags=re.S | re.M):
            _book[m.group(1)] = re.sub(r"\s*<!--.*?-->\s*", "", m.group(2))
    _cards.clear()
    seen = set()
    for f in sorted(glob.glob(os.path.join(docs, "ditiansui", "fupan", "[0-9]*-[0-9]*.md"))):
        if f.endswith(".en.md"):
            continue
        slug = os.path.basename(f)[:-3]
        cid = "DTS·" + slug.replace("-", "·")
        s = open(f, encoding="utf-8").read()
        t = re.search(r"^# (.)(.)(..)(坤|女)?造", s, flags=re.M)
        lk = re.search(r"核定大运（.*?）[：:]\s*(.*)", s)
        d = data.get(cid)
        if d is None and "\n来源: 补编\n" in s:      # 补编复盘暂无卡片文字，只进按章目录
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
        _cards.append(dict(d, id=cid, slug=slug, stem=t.group(1), phase=t.group(2), season=t.group(3), female=bool(t.group(4)),
                           pillars=pillars[cid], lucks=luck))
        seen.add(cid)
    extra = set(data) - seen
    if extra:
        raise SystemExit(f"fupan-cards: 卡片文字里有没有对应复盘页的编号：{sorted(extra)}")
    with open(os.path.join(root, "data", "duizhao.yml"), encoding="utf-8") as f:
        _pairs[:] = yaml.safe_load(f)
    for p in _pairs:
        if p["a"] not in seen or p["b"] not in seen:
            raise SystemExit(f"duizhao: {p['a']} / {p['b']} 没有对应的复盘页")
        for q in p.get("quotes", []):
            if q not in _book[p["b"]]:
                raise SystemExit(f"duizhao: 引句不在 {p['b']} 的原批里：{q}")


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
            segs.append(cur); cur = []
    if cur:
        segs.append(cur)
    paths = ""
    for s in segs:
        d = f"M{s[0][0]} {s[0][1]}"
        for (x0, y0), (x1, y1) in zip(s, s[1:]):
            mx = (x0 + x1) / 2
            d += f"C{mx} {y0} {mx} {y1} {x1} {y1}"
        paths += (f'<path class="fc-area" d="{d}L{s[-1][0]} 34L{s[0][0]} 34Z"/>'
                  f'<path class="fc-line" d="{d}" vector-effect="non-scaling-stroke"/>')
    n = len(v)
    dots = "".join(f'<u class="{V[x]}" style="left:{(k + .5) / n * 100:.2f}%;top:{Y[x]}px"></u>' for k, x in enumerate(v) if x)
    cells = "".join(f'<span class="{V[x] if x else "none"}">{a[0]}<br>{a[1]}</span>' for a, x in zip(c["lucks"], v))
    return (f'<div class="fc-luck" style="grid-template-columns:repeat({n},minmax(0,1fr))"><svg viewBox="0 0 {n} 34" preserveAspectRatio="none" aria-hidden="true">'
            f'<line class="fc-mid" x1="0" x2="{n}" y1="17" y2="17" vector-effect="non-scaling-stroke"/>{paths}</svg>{dots}{cells}</div>')


def _card(c, chap) -> str:
    e = html.escape
    pl = "".join(
        f'<div class="fc-pl{" day" if i == 2 else ""}"><b class="wx{WX[GAN_WX[p[0]]]}">{p[0]}</b><b class="wx{WX[ZHI_WX[p[1]]]}">{p[1]}</b></div>'
        for i, p in enumerate(c["pillars"]))
    stages = "".join(f'<li><i class="{V[g["v"]]}">{g["v"]}</i><em>{e(g["stage"])} · {" ".join(g["steps"])}</em><b>{e(g["note"])}</b></li>' for g in c["luck"])
    book = c.get("book") or []
    tags = [b["tag"] for b in book]
    qs = []
    for b in book:
        if b["quote"] not in qs:
            qs.append(b["quote"])
    tg = "".join(f'<span class="{"hyp" if t.startswith("假设") else ""}">{e(t)}</span>' for t in dict.fromkeys(tags))
    bk = (f'<div class="fc-book"><div class="fc-tags">{tg}</div><p>「{e(t2s("……".join(qs)))}」<cite>原批</cite></p></div>' if book
          else '<div class="fc-book"><p class="none">原批没有交代此人的结局。</p></div>' if "book" in c else "")
    text = " ".join([c["id"], c["who"], " ".join(tags), t2s(" ".join(qs)), c["life"], c["point_title"], c["point"], chap, c["stem"] + c["phase"],
                     c["season"], "".join(c["pillars"]), "".join(c["lucks"])] + [g["note"] for g in c["luck"]])
    return (
        f'<a class="fc-card" href="{c["slug"]}/" data-id="{e(c["id"])}" data-tags="{e("|".join(dict.fromkeys(tags)), quote=True)}" data-ph="{c["phase"]}" data-ch="{c["slug"][:2]}" data-chn="{e(chap)}" data-q="{e(text, quote=True)}">'
        f'<div class="fc-top"><span class="anno-badge">✍️ 我的批注</span><span>《滴天髓》· {e(chap)}</span></div>'
        f'<div class="fc-who"><h3>{e(c["who"])}</h3></div>{bk}<p class="fc-life">{e(c["life"])}</p>'
        f'<div class="fc-pt"><small>特别标出</small><b>{e(c["point_title"])}</b><p>{e(c["point"])}</p></div>'
        f'<div class="fc-chart"><small>四柱（年月日时）</small><small>八步大运 · 每步约十年 →</small><div class="fc-pillars">{pl}</div>{_curve(c)}</div>'
        f'<ul class="fc-stages">{stages}</ul>'
        f'<div class="fc-foot"><i class="wx{WX[c["phase"]]}"></i>{c["stem"]}{c["phase"]}日主 · {c["season"]}生{" · 女" if c["female"] else ""}<span>读全文 →</span></div></a>')


REGION = {b: "东南西北"[((i - 2) % 12) // 3] for i, b in enumerate(ZHI)}   # 大运所走的方：寅卯辰东 巳午未南 申酉戌西 亥子丑北
REG_EN = {"东": "E", "南": "S", "西": "W", "北": "N"}
REG_WX = {"东": 0, "南": 1, "西": 3, "北": 4}
POS_EN = ["Year Stem", "Year Branch", "Month Stem", "Month Branch", "Day Stem", "Day Branch", "Hour Stem", "Hour Branch"]
GAN_PY_MAP = dict(zip(GAN, ["Jia", "Yi", "Bing", "Ding", "Wu", "Ji", "Geng", "Xin", "Ren", "Gui"]))
ZHI_PY_MAP = dict(zip(ZHI, ["Zi", "Chou", "Yin", "Mao", "Chen", "Si", "Wu", "Wei", "Shen", "You", "Xu", "Hai"]))
SAID_EN = {
    "大同小异": "Book note: closely similar",
    "两造合观": "Book note: paired together",
    "与前造对照": "Book note: contrasted with preceding chart",
    "只换一时": "Book note: one birth hour apart",
}


def _said_en(said: str) -> str:
    if said in SAID_EN:
        return SAID_EN[said]
    m = re.match(r"只换一(.)字", said or "")
    if m:
        ch = m.group(1)
        py = GAN_PY_MAP.get(ch) or ZHI_PY_MAP.get(ch) or ""
        return f"Book note: one character changed ({py})".strip()
    return f"Book note: {said}" if said else "Paired in the book"


def _forward(c) -> bool:
    return GAN.index(c["lucks"][0][0]) == (GAN.index(c["pillars"][1][0]) + 1) % 10


def _regions(c, n=6) -> str:
    return "".join(REGION[x[1]] for x in c["lucks"][:n])


def _opposite(by) -> list:
    """同日干、同月令，大运一顺一逆、前六步所走的方至多两步相同，且四柱至少有三个字同位相同。"""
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


def _side(c, other, lang: str = "zh") -> str:
    e = html.escape
    fa, fb = "".join(c["pillars"]), "".join(other["pillars"])
    cells = []
    for i, p in enumerate(c["pillars"]):
        g, z = p[0], p[1]
        ds_cls = " df" if fa[2 * i] != fb[2 * i] else ""
        db_cls = " df" if fa[2 * i + 1] != fb[2 * i + 1] else ""
        tip = f' title="{GAN_PY_MAP.get(g, g)}-{ZHI_PY_MAP.get(z, z)}"' if lang == "en" else ""
        cells.append(
            f'<span class="pl{" day" if i == 2 else ""}"{tip}>'
            f'<b class="wx{WX[GAN_WX[g]]}{ds_cls}">{g}</b>'
            f'<b class="wx{WX[ZHI_WX[z]]}{db_cls}">{z}</b></span>'
        )
    pl = '<div class="wp-nc-pl">' + "".join(cells) + "</div>"
    en_d = _cards_en.get(c["id"], {}) if lang == "en" else {}
    who = en_d.get("who") or c["who"]
    ds, mb = c["pillars"][2][0], c["pillars"][1][1]
    if lang == "en":
        badge = "✍️ My note"
        q_txt = en_d.get("book") or ""
        q_html = f'<div class="wp-nc-q"><span>Book · </span>{e(q_txt)}</div>' if q_txt else ""
        pt_title = en_d.get("point_title") or ""
        pt_body = en_d.get("point") or ""
        dir_lbl = "Dayun · Forward" if _forward(c) else "Dayun · Backward"
        seq = " · ".join(f"{GAN_PY_MAP.get(x[0], x[0])}-{ZHI_PY_MAP.get(x[1], x[1])}" for x in c["lucks"][:5])
        foot_lbl = f"Di Tian Sui · {GAN_PY_MAP.get(ds, ds)} day · {ZHI_PY_MAP.get(mb, mb)} month"
        more_lbl = "Read review →"
    else:
        badge = "✍️ 我的批注"
        qs = list(dict.fromkeys(b["quote"] for b in (c.get("book") or []) if b.get("quote")))
        q_html = f'<div class="wp-nc-q"><span>原批 · </span>「{e(t2s("……".join(qs[:2])))}」</div>' if qs else ""
        pt_title = c.get("point_title") or ""
        pt_body = c.get("point") or ""
        dir_lbl = f'大运{"顺" if _forward(c) else "逆"}行'
        seq = " → ".join(c["lucks"][:6])
        foot_lbl = f"《滴天髓》· {ds}日 · {mb}月"
        more_lbl = "读复盘 →"
    pt_html = f'<div class="wp-nc-pt">{e(pt_title)}</div>' if pt_title else ""
    luck_html = f'<div class="wp-nc-luck"><b>{e(dir_lbl)}</b><span>{e(seq)}</span></div>' if seq else ""
    return (
        f'<a class="wp-note-card" href="../fupan/{c["slug"]}/" data-id="{e(c["id"])}·r">'
        f'<div class="wp-nc-top"><span class="anno-badge">{badge}</span>{pl}</div>'
        f'<div class="wp-nc-who">{e(who)}</div>'
        f'{q_html}{pt_html}'
        f'<div class="wp-nc-body">{e(pt_body)}</div>'
        f'{luck_html}'
        f'<div class="wp-nc-foot"><span>{e(foot_lbl)}</span><b>{more_lbl}</b></div>'
        f'</a>'
    )


_DZ_CAT = {
    "hair": ("毫厘千里", "Hair's Breadth"),
    "dayun": ("原局相似 · 大运相反", "Opposite Dayun"),
    "similar": ("结构相似", "Similar Structure"),
}


def _pair(p, by, lang: str = "zh", cat: str = "hair") -> str:
    e = html.escape
    a, b = by[p["a"]], by[p["b"]]
    fa, fb = "".join(a["pillars"]), "".join(b["pillars"])
    diff_idx = [i for i in range(8) if fa[i] != fb[i]]
    d = [POS[i] for i in diff_idx]
    bag = sum((Counter(fa) - Counter(fb)).values())
    if lang == "en":
        if p.get("tag_en"):
            tag = p["tag_en"]
        elif not d:
            tag = "Identical four pillars"
        elif d == ["时干", "时支"]:
            tag = "One birth hour apart (hour stem & branch shift together)"
        elif bag < len(d):
            tag = f"{bag} character(s) swapped, positions shifted ({len(d)} slots differ)"
        elif len(d) <= 2:
            tag = f"Differs by {len(d)} · " + ", ".join(POS_EN[i] for i in diff_idx)
        else:
            tag = f"Differs by {len(d)} characters"
        luck = ("Same Dayun sequence" if a["lucks"][:6] == b["lucks"][:6]
                else ("Opposite Dayun directions" if _forward(a) != _forward(b) else "Different Dayun"))
        said = _said_en(p["said"]) if p.get("said") else "Paired by structure"
        cat_lbl = _DZ_CAT.get(cat, _DZ_CAT["similar"])[1]
        note_html = ""
    else:
        if p.get("tag"):
            tag = p["tag"]
        elif not d:
            tag = "四柱全同"
        elif d == ["时干", "时支"]:
            tag = "差一个时辰（时支一换，时干随之而定）"
        elif bag < len(d):
            tag = f"用字只换了 {bag} 个，位置有调动（逐位比差 {len(d)} 字）"
        elif len(d) <= 2:
            tag = f"差 {len(d)} 字 · " + "、".join(d)
        else:
            tag = f"差 {len(d)} 字"
        luck = "大运相同" if a["lucks"][:6] == b["lucks"][:6] else ("大运一顺一逆" if _forward(a) != _forward(b) else "大运不同")
        said = f'书中：{p["said"]}' if p.get("said") else "未同列一章"
        cat_lbl = _DZ_CAT.get(cat, _DZ_CAT["similar"])[0]
        note_html = (f'<div class="wp-pc-note"><b>原书合参</b>「{e(t2s("……".join(p["quotes"])))}」</div>'
                     if p.get("quotes") else "")
    meta = f"{said} · {luck}" if said else luck
    return (
        f'<div class="wp-pair-card" data-cat="{e(cat)}">'
        f'<div class="wp-pc-head"><div class="wp-pc-title">'
        f'<span class="wp-pc-cat wp-cat-{e(cat)}">{e(cat_lbl)}</span>'
        f'<span class="wp-pc-tag">{e(tag)}</span></div>'
        f'<span class="wp-pc-chap">{e(meta)}</span></div>'
        f'<div class="wp-pc-sides">{_side(a, b, lang)}{_side(b, a, lang)}</div>'
        f'{note_html}</div>'
    )


def _duizhao(markdown: str, lang: str = "zh") -> str:
    by = {c["id"]: c for c in _cards}
    def bag(p):
        fa, fb = "".join(by[p["a"]]["pillars"]), "".join(by[p["b"]]["pillars"])
        return sum((Counter(fa) - Counter(fb)).values())
    stated = {frozenset((p["a"], p["b"])): p for p in _pairs if p.get("said")}
    opp = []
    for o in _opposite(by):
        p = dict(stated.get(frozenset((o["a"], o["b"])), o))
        A, B = by[o["a"]], by[o["b"]]
        same = sum(x == y for x, y in zip("".join(A["pillars"]), "".join(B["pillars"])))
        ds, mb = A["pillars"][2][0], A["pillars"][1][1]
        p["tag"] = f"同为{ds}日、生于{mb}月 · 四柱 {same} 字同位"
        p["tag_en"] = f"Same {GAN_PY_MAP[ds]} day · {ZHI_PY_MAP[mb]} month · {same} matching slots"
        opp.append(p)
    if lang == "en":
        groups = [
            ("Changing One or Two Characters", "Paired in the book where the eight characters differ by at most two characters.",
             [p for p in _pairs if p.get("said") and bag(p) <= 2], "hair"),
            ("Closely Similar Charts", "Paired in the book where three or four characters differ.",
             [p for p in _pairs if p.get("said") and 3 <= bag(p) <= 4], "similar"),
            ("Contrasting Architectures", "Charts differing widely, placed side by side to illustrate two sides of the same principle.",
             [p for p in _pairs if p.get("said") and bag(p) >= 5], "similar"),
            ("Near-Identical Pairs Not Linked in the Book", "Found programmatically across the 144 reviewed charts: pairs differing by at most two characters without being linked in the original text.",
             [p for p in _pairs if not p.get("said")], "hair"),
            ("Similar Natal Charts, Opposite Dayun Directions",
             "Same day stem and month branch, at least three matching character slots, while forward vs. backward Dayun traverse nearly disjoint directional regions (E: Yin–Mao–Chen, S: Si–Wu–Wei, W: Shen–You–Xu, N: Hai–Zi–Chou)—the 'good Dayun beat a good chart' contrast exemplified by DTS·21·01 and DTS·21·02.",
             opp, "dayun"),
        ]
        out = []
        for title, sub, ps, cat in groups:
            if ps:
                out.append(f"## {title}\n\n{sub} ({len(ps)} pairs).\n\n" + '<div class="wp-pairs-list">' + "".join(_pair(p, by, "en", cat=cat) for p in ps) + "</div>")
        return markdown.replace(MARK2, "\n\n".join(out))
    groups = [
        ("只换一两个字", "书中明说的对照里，两盘用字相差不超过两个的。", [p for p in _pairs if p.get("said") and bag(p) <= 2], "hair"),
        ("大同小异", "书中明说的对照里，相差三四个字的。", [p for p in _pairs if p.get("said") and 3 <= bag(p) <= 4], "similar"),
        ("盘面不同，拿来对照", "两盘差得多，书中是为了说明同一条道理的正反两面而并举。", [p for p in _pairs if p.get("said") and bag(p) >= 5], "similar"),
        ("书中没有明说的", "程序在 144 例里逐对比较，找出相差不超过两个字、而书中没有放在一起讲的。", [p for p in _pairs if not p.get("said")], "hair"),
        ("原局相近、大运相反", "同一个日干、同一个月令，四柱至少三个字同位相同；而大运一顺一逆，前六步所走的方几乎不重合"
         "（方位：寅卯辰东、巳午未南、申酉戌西、亥子丑北）。书里「命好不如运好」一句，说的就是这种情形；书中明说的一组是 21·01 与 21·02：「此造不及前造，只因前造运行西北，此造运走东南」。", opp, "dayun"),
    ]
    out = []
    for title, sub, ps, cat in groups:
        if ps:
            out.append(f"## {title}\n\n{sub}共 {len(ps)} 组。\n\n" + '<div class="wp-pairs-list">' + "".join(_pair(p, by, "zh", cat=cat) for p in ps) + "</div>")
    return markdown.replace(MARK2, "\n\n".join(out))


def _crosslink(markdown, slug, lang: str = "zh") -> str:
    """复盘页末尾：这一例若在「对照命例」里出现，列出对照的那几例。只加链接，不动复盘正文。"""
    by = {c["id"]: c for c in _cards}
    cid = "DTS·" + slug.replace("-", "·")
    if cid not in by:
        return markdown
    items = []
    for p in _pairs:
        if cid in (p["a"], p["b"]):
            o = p["b"] if p["a"] == cid else p["a"]
            if lang == "en":
                why = _said_en(p["said"]) if p.get("said") else "Differs by 1–2 characters (not paired in book)"
            else:
                why = f"书中对照（{p['said']}）" if p.get("said") else "盘面只差一两个字，书中未并举"
            items.append((o, why))
    for p in _opposite(by):
        if cid in (p["a"], p["b"]):
            o = p["b"] if p["a"] == cid else p["a"]
            if o not in [x[0] for x in items]:
                items.append((o, "Similar natal charts, opposite Dayun directions" if lang == "en" else "原局相近、大运相反"))
    if not items:
        return markdown
    if lang == "en":
        lis = "".join(
            f'<li><a href="../{by[o]["slug"]}/">{html.escape(_cards_en.get(o, {}).get("who") or by[o]["who"])}</a><span>{html.escape(why)}</span></li>'
            for o, why in items
        )
        return markdown.rstrip() + f'\n\n<div class="dz-see"><b>📎 Paired cases</b><ul>{lis}</ul><a class="dz-all" href="../../duizhao/">See all paired &amp; contrastive cases →</a></div>\n'
    lis = "".join(f'<li><a href="../{by[o]["slug"]}/">{html.escape(by[o]["who"])}</a><span>{why}</span></li>' for o, why in items)
    return markdown.rstrip() + f'\n\n<div class="dz-see"><b>📎 对照</b><ul>{lis}</ul><a class="dz-all" href="../../duizhao/">看全部对照命例 →</a></div>\n'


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
                    from terminology import clean_en_text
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
    if MARK2 in markdown:
        return _duizhao(markdown, lang=lang)
    if MARK not in markdown:
        return markdown
    chaps = dict((n, t) for t, n in re.findall(r"^#+ (\S+) \{ #(\d\d) \}", markdown, flags=re.M))
    out, last = [], None
    for c in _cards:
        ch = c["slug"][:2]
        if ch != last:
            k = sum(1 for x in _cards if x["slug"][:2] == ch)
            out.append(f'<div class="fc-gh"><b>{chaps.get(ch, ch)}</b><span>第 {ch} 篇 · {k} 例</span></div>')
            last = ch
        out.append(_card(c, chaps.get(ch, ch)))
    cnt = {}
    for c in _cards:
        for t in dict.fromkeys(b["tag"] for b in (c.get("book") or [])):
            cnt[t] = cnt.get(t, 0) + 1
    top = sorted((t for t in cnt if cnt[t] >= 3 and not t.startswith("假设")), key=lambda t: -cnt[t])[:16]
    tiers = "".join(f'<button type="button" class="fc-chip" data-k="tag" data-v="{html.escape(t)}">{html.escape(t)}<em>{cnt[t]}</em></button>' for t in top)
    phs = "".join(f'<button type="button" class="fc-chip" data-k="ph" data-v="{p}"><i class="wx{WX[p]}"></i>{p}<em>{sum(1 for c in _cards if c["phase"] == p)}</em></button>' for p in WX)
    tagrow = f'<div class="fc-chips"><span>原批所载</span>{tiers}</div>' if tiers else ''
    bar = (f'<div class="fc-bar" hidden><input type="search" placeholder="搜：知县、破家、丧妻、甲子…（标签与原文都能搜）" aria-label="搜索命例">'
           f'{tagrow}<div class="fc-chips"><span>日主</span>{phs}</div>'
           f'<div class="fc-seg" data-seg="dense"><button type="button" data-v="" class="on">完整</button><button type="button" data-v="1">紧凑</button></div>'
           f'<span class="fc-legend"><span class="vg"><i></i>吉</span><span class="vp"><i></i>平</span><span class="vx"><i></i>凶</span></span>'
           f'<span class="fc-count"></span></div>')
    wall = f'<div class="fc" data-cards>{bar}<div class="fc-grid">{"".join(out)}</div><p class="fc-empty" hidden>没有符合条件的命例</p></div>'
    return markdown.replace(MARK, wall)
