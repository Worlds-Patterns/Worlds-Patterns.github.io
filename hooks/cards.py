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

import yaml

MARK = "<!-- 复盘卡片 -->"
GAN, ZHI = "甲乙丙丁戊己庚辛壬癸", "子丑寅卯辰巳午未申酉戌亥"
WX = {"木": 0, "火": 1, "土": 2, "金": 3, "水": 4}
GAN_WX = {g: "木火土金水"[i // 2] for i, g in enumerate(GAN)}
ZHI_WX = dict(zip(ZHI, "水土木木土火火土金金土水"))
TIERS = ["帝王将相", "高官", "中下级官员", "科名·读书人", "富商·富户", "平常", "困顿·破败", "夭折·凶亡", "未载"]
Y = {"吉": 6, "平": 17, "凶": 28}
V = {"吉": "vg", "平": "vp", "凶": "vx"}
_cards = []


def on_pre_build(config, **kw):
    docs = config["docs_dir"]
    root = os.path.dirname(os.path.abspath(docs))
    with open(os.path.join(root, "data", "fupan-cards.yml"), encoding="utf-8") as f:
        data = yaml.safe_load(f)
    pillars = {}
    for f in glob.glob(os.path.join(docs, "ditiansui", "*", "*.md")):
        if f.endswith(".en.md"):
            continue
        s = open(f, encoding="utf-8").read()
        for m in re.finditer(r"^::: 命例 (DTS·\d\d·\d\d)\n(.*?)\n---\n", s, flags=re.S | re.M):
            p = re.search(r"^四柱:\s*(.+)$", m.group(2), flags=re.M)
            if p:
                pillars[m.group(1)] = p.group(1).split()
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
        if not (t and lk and d and cid in pillars):
            raise SystemExit(f"fupan-cards: {cid} 缺标题、核定大运、盘面或卡片文字")
        luck = re.findall(r"`(..)`", lk.group(1))
        if d["tier"] not in TIERS:
            raise SystemExit(f"fupan-cards: {cid} 的 tier「{d['tier']}」不在九档之内")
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
    text = " ".join([c["id"], c["who"], c["height"], c["tier"], c["life"], c["point_title"], c["point"], chap, c["stem"] + c["phase"],
                     c["season"], "".join(c["pillars"]), "".join(c["lucks"])] + [g["note"] for g in c["luck"]])
    return (
        f'<a class="fc-card" href="{c["slug"]}/" data-tier="{c["tier"]}" data-ph="{c["phase"]}" data-ch="{c["slug"][:2]}" data-chn="{e(chap)}" data-q="{e(text, quote=True)}">'
        f'<div class="fc-top"><code>{c["id"]}</code><span>{e(chap)}</span><span class="fc-tier">{c["tier"]}</span></div>'
        f'<div class="fc-who"><h3>{e(c["who"])}</h3><span>{e(c["height"])}</span></div><p class="fc-life">{e(c["life"])}</p>'
        f'<div class="fc-pt"><small>特别标出</small><b>{e(c["point_title"])}</b><p>{e(c["point"])}</p></div>'
        f'<div class="fc-chart"><small>四柱（年月日时）</small><small>八步大运 · 每步约十年 →</small><div class="fc-pillars">{pl}</div>{_curve(c)}</div>'
        f'<ul class="fc-stages">{stages}</ul>'
        f'<div class="fc-foot"><i class="wx{WX[c["phase"]]}"></i>{c["stem"]}{c["phase"]}日主 · {c["season"]}生{" · 女" if c["female"] else ""}<span>读全文 →</span></div></a>')


def on_page_markdown(markdown, page, config, files, **kw):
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
    tiers = "".join(f'<button type="button" class="fc-chip" data-k="tier" data-v="{t}">{t}<em>{sum(1 for c in _cards if c["tier"] == t)}</em></button>'
                    for t in TIERS if any(c["tier"] == t for c in _cards))
    phs = "".join(f'<button type="button" class="fc-chip" data-k="ph" data-v="{p}"><i class="wx{WX[p]}"></i>{p}<em>{sum(1 for c in _cards if c["phase"] == p)}</em></button>' for p in WX)
    bar = (f'<div class="fc-bar" hidden><input type="search" placeholder="搜：知县、破家、甲子、关键词…" aria-label="搜索命例">'
           f'<div class="fc-chips"><span>人生结局</span>{tiers}</div><div class="fc-chips"><span>日主</span>{phs}</div>'
           f'<div class="fc-seg" data-seg="by"><button type="button" data-v="ch" class="on">按书中章节</button><button type="button" data-v="tier">按人生结局</button></div>'
           f'<div class="fc-seg" data-seg="dense"><button type="button" data-v="" class="on">完整</button><button type="button" data-v="1">紧凑</button></div>'
           f'<span class="fc-legend"><span class="vg"><i></i>吉</span><span class="vp"><i></i>平</span><span class="vx"><i></i>凶</span></span>'
           f'<span class="fc-count"></span></div>')
    wall = f'<div class="fc" data-cards data-tiers="{"|".join(TIERS)}">{bar}<div class="fc-grid">{"".join(out)}</div><p class="fc-empty" hidden>没有符合条件的命例</p></div>'
    return markdown.replace(MARK, wall)
