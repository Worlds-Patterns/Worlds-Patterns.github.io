"""细盘：一张命盘的查表事实，作为命例卡下方可展开的一块（hooks/annotations.py 调用）。

只做查表与组合，不判断强弱、格局、用神，也不下断语：
  十神（天干、藏干）· 星运（日干在各支的十二长生）· 自坐（各柱天干在本支）· 空亡（各柱所在旬）
  大运逐步的十神与星运 · 原局及原局与大运之间的干支关系（合、冲、刑、害、会）
不列神煞与纳音：《滴天髓阐微·知命》任氏曰「奇格异局，神煞纳音诸名目，乃好事妄造，非关命理休咎」。
藏干、刑害等表依通行本；与本站 work/kb/facts.py 同一套。
"""
import html

GAN, ZHI = "甲乙丙丁戊己庚辛壬癸", "子丑寅卯辰巳午未申酉戌亥"
GODS = ["比肩", "劫财", "食神", "伤官", "偏财", "正财", "七杀", "正官", "偏印", "正印"]
SHORT = dict(zip(GODS, ["比", "劫", "食", "伤", "才", "财", "杀", "官", "枭", "印"]))
HIDDEN = {"子": "癸", "丑": "己癸辛", "寅": "甲丙戊", "卯": "乙", "辰": "戊乙癸", "巳": "丙庚戊",
          "午": "丁己", "未": "己丁乙", "申": "庚壬戊", "酉": "辛", "戌": "戊辛丁", "亥": "壬甲"}
ZWX = [4, 2, 0, 0, 2, 1, 1, 2, 3, 3, 2, 4]
STAGES = ["长生", "沐浴", "冠带", "临官", "帝旺", "衰", "病", "死", "墓", "绝", "胎", "养"]
BIRTH = {"甲": "亥", "丙": "寅", "戊": "寅", "庚": "巳", "壬": "申", "乙": "午", "丁": "酉", "己": "酉", "辛": "子", "癸": "卯"}

STEM_COMBINE = {frozenset(p): h for p, h in (("甲己", "土"), ("乙庚", "金"), ("丙辛", "水"), ("丁壬", "木"), ("戊癸", "火"))}
STEM_CLASH = {frozenset(p) for p in ("甲庚", "乙辛", "丙壬", "丁癸")}
CLASH = {frozenset(p) for p in ("子午", "丑未", "寅申", "卯酉", "辰戌", "巳亥")}
COMBINE6 = {frozenset(p): h for p, h in (("子丑", "土"), ("寅亥", "木"), ("卯戌", "火"), ("辰酉", "金"), ("巳申", "水"), ("午未", "土"))}
HARM = {frozenset(p) for p in ("子未", "丑午", "寅巳", "卯辰", "申亥", "酉戌")}
TRINE = {"申子辰": "水", "亥卯未": "木", "寅午戌": "火", "巳酉丑": "金"}
MEET = {"寅卯辰": "木", "巳午未": "火", "申酉戌": "金", "亥子丑": "水"}
PUNISH3 = ["寅巳申", "丑戌未"]
SELF_PUNISH = "辰午酉亥"


def god(day: str, other: str) -> str:
    d, o = GAN.index(day), GAN.index(other)
    return GODS[((o // 2 - d // 2) % 5) * 2 + (0 if d % 2 == o % 2 else 1)]


def stage(stem: str, branch: str) -> str:
    s, b0, b = GAN.index(stem), ZHI.index(BIRTH[stem]), ZHI.index(branch)
    return STAGES[(b - b0) % 12 if s % 2 == 0 else (b0 - b) % 12]


def kong(stem: str, branch: str) -> str:
    k = (ZHI.index(branch) - GAN.index(stem)) % 12
    return ZHI[(k + 10) % 12] + ZHI[(k + 11) % 12]


def relations(items: list) -> list:
    """items: [(label, stem, branch)]. 只列出存在的组合，不判断成不成、化不化。"""
    out = []
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            (la, sa, ba), (lb, sb, bb) = items[i], items[j]
            k = frozenset((sa, sb))
            if k in STEM_COMBINE:
                out.append(("干", f"{la}{sa}·{lb}{sb}", f"合（{STEM_COMBINE[k]}）"))
            if k in STEM_CLASH:
                out.append(("干", f"{la}{sa}·{lb}{sb}", "冲"))
            k = frozenset((ba, bb))
            pair = f"{la}{ba}·{lb}{bb}"
            if k in CLASH:
                out.append(("支", pair, "冲"))
            if k in COMBINE6:
                out.append(("支", pair, f"六合（{COMBINE6[k]}）"))
            if k in HARM:
                out.append(("支", pair, "害"))
            if k == frozenset("子卯"):
                out.append(("支", pair, "刑"))
            if ba == bb and ba in SELF_PUNISH:
                out.append(("支", pair, "自刑"))
            for t in PUNISH3:
                if ba != bb and ba in t and bb in t:
                    out.append(("支", pair, f"刑（{t}）"))
    have = {}
    for lab, _, b in items:
        have.setdefault(b, []).append(lab)
    for table, name in ((MEET, "三会"), (TRINE, "三合")):
        for tri, h in table.items():
            got = sorted((c for c in tri if c in have), key=lambda c: [it[2] for it in items].index(c))
            who = "·".join(f"{have[c][0]}{c}" for c in got)
            if len(got) == 3:
                out.append(("支", who, f"{name}{h}{'方' if name == '三会' else '局'}"))
            elif len(got) == 2 and name == "三合":
                out.append(("支", who, f"半合{h}局" if tri[1] in got else f"拱{h}（缺{tri[1]}）"))
    return out


def _c(x: str) -> str:
    w = GAN.index(x) // 2 if x in GAN else ZWX[ZHI.index(x)]
    return f'<b class="wx{w}">{x}</b>'


def detail(pillars: list, luck: list, lang: str = "zh", ages: list | None = None, years: list | None = None) -> str:
    """pillars: four 'GZ' strings (年月日时); luck: list of 'GZ' strings (invalid pairs skipped)."""
    if lang != "zh" or len(pillars) != 4:
        return ""
    e = html.escape
    day = pillars[2][0]
    pos = ["年柱", "月柱", "日柱", "时柱"]
    head = "".join(f"<th>{p}</th>" for p in pos)
    r_god = "".join(f'<td>{"日主" if i == 2 else god(day, p[0])}</td>' for i, p in enumerate(pillars))
    r_hid = "".join("<td>" + "".join(f'<span>{_c(h)}<i>{SHORT[god(day, h)]}</i></span>' for h in HIDDEN[p[1]]) + "</td>" for p in pillars)
    r_st = "".join(f"<td>{stage(day, p[1])}</td>" for p in pillars)
    r_self = "".join(f"<td>{stage(p[0], p[1])}</td>" for p in pillars)
    r_kong = "".join(f"<td>{kong(p[0], p[1])}</td>" for p in pillars)
    grid = (f'<table class="xp-t"><thead><tr><th></th>{head}</tr></thead><tbody>'
            f'<tr><th>天干十神</th>{r_god}</tr><tr><th>藏干</th>{r_hid}</tr>'
            f'<tr><th>星运</th>{r_st}</tr><tr><th>自坐</th>{r_self}</tr><tr><th>空亡</th>{r_kong}</tr></tbody></table>')
    lk = [x for x in luck if len(x) == 2 and x[0] in GAN and x[1] in ZHI and GAN.index(x[0]) % 2 == ZHI.index(x[1]) % 2]
    lrow = ""
    if lk:
        cells = []
        for k, x in enumerate(lk):
            top = ""
            if years and k < len(years):
                top = f'<small>{years[k]}</small>'
            if ages and k < len(ages):
                top += f'<small>{ages[k]}岁</small>'
            cells.append(f'<div class="xp-l">{top}<span>{_c(x[0])}<i>{SHORT[god(day, x[0])]}</i></span>'
                         f'<span>{_c(x[1])}<i>{SHORT[god(day, HIDDEN[x[1]][0])]}</i></span><em>{stage(day, x[1])}</em></div>')
        lrow = f'<div class="xp-h">大运 · 十神与星运</div><div class="xp-luck">{"".join(cells)}</div>'
    items = [(p[0], s[0], s[1]) for p, s in zip(["年", "月", "日", "时"], pillars)]
    rel = relations(items)
    rel_html = "".join(f'<li><span>{e(m)}</span><b>{e(t)}</b></li>' for _, m, t in rel) or "<li>四柱之间没有合、冲、刑、害、会</li>"
    lrel = ""
    if lk:
        rows = []
        for x in lk:
            r = [t for t in relations(items + [("运", x[0], x[1])]) if "运" in t[1]]
            if r:
                rows.append(f'<li><span>{_c(x[0])}{_c(x[1])}运</span>' + "；".join(f"{e(m)} {e(t)}" for _, m, t in r) + "</li>")
        if rows:
            lrel = f'<div class="xp-h">各步大运与原局</div><ul class="xp-rel xp-lrel">{"".join(rows)}</ul>'
    note = ('<p class="xp-note">十神简称：比 比肩 · 劫 劫财 · 食 食神 · 伤 伤官 · 才 偏财 · 财 正财 · 杀 七杀 · 官 正官 · 枭 偏印 · 印 正印；'
            '大运地支取主气论十神。星运是日干在该支的十二长生，自坐是该柱天干在本支。只列查表结果，不判断合化成不成、冲克轻重。'
            '不列神煞、纳音：任铁樵说「神煞纳音诸名目，乃好事妄造，非关命理休咎」（知命篇）。</p>')
    return (f'<details class="xp"><summary>细盘 · 十神、藏干、星运、空亡、干支关系</summary>{grid}{lrow}'
            f'<div class="xp-h">原局干支关系</div><ul class="xp-rel">{rel_html}</ul>{lrel}{note}</details>')
