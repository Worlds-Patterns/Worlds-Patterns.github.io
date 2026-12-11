"""讲义图鉴：把 data/jiangyi/ 下的讲义原文渲染成「图鉴」页面。

讲义正文是作者的原文，放在 data/jiangyi/NN-名.md，逐字照用，不在这里改写；
本文件只负责版式：把「逐干精解」「逐组精解」做成一排头像 + 人物卡，其余小节做成卡片。
页面里写 `<!-- 讲义:tiangan -->` 或 `<!-- 讲义:shishen -->` 即可。
没有脚本时所有人物卡依次排开，照样能读；脚本（docs/assets/js/jiangyi.js）只管切换。
"""
import html
import os
import re

MARK = re.compile(r"<!-- 讲义:(\w+) -->")
WX = {"木": "wood", "火": "fire", "土": "earth", "金": "metal", "水": "water"}
WX_PY = {"木": "Mu 木", "火": "Huo 火", "土": "Tu 土", "金": "Jin 金", "水": "Shui 水"}
GAN = "甲乙丙丁戊己庚辛壬癸"
STEM_PY = {
    "甲": "Jia", "乙": "Yi", "丙": "Bing", "丁": "Ding", "戊": "Wu",
    "己": "Ji", "庚": "Geng", "辛": "Xin", "壬": "Ren", "癸": "Gui",
}
# 头像下的小图标与一行关键词，都取自讲义正文里的词
STEM_EMO = {"甲": "🌳⚡", "乙": "🌿🍃", "丙": "☀️🔥", "丁": "🕯️✨", "戊": "⛰️🏯", "己": "🌾☁️", "庚": "⚔️🌙", "辛": "💎💍", "壬": "🌊🚢", "癸": "🌧️💧"}
STEM_KW = {"甲": "高直端庄 · 宽仁磊落 · 重担当", "乙": "斯文清隽 · 外柔内韧 · 能屈能伸", "丙": "热情开朗 · 精力旺盛 · 感染力强", "丁": "外柔内刚 · 思维敏锐 · 热忱持久",
           "戊": "方正沉稳 · 重信守诺 · 胸怀宽厚", "己": "谦卑务实 · 内敛 · 随机应变", "庚": "豪爽重义 · 刚毅冷峻 · 好胜果决", "辛": "清冷矜贵 · 灵动细腻 · 重情爱面子",
           "壬": "聪慧博学 · 反应极快 · 长于谋略", "癸": "至柔内敛 · 机敏细腻 · 富想象力"}
STEM_KW_EN = {
    "甲": "Upright & poised · Generous · Takes charge",
    "乙": "Refined & graceful · Supple yet resilient",
    "丙": "Warm & radiant · High-energy · Magnetic",
    "丁": "Gentle manner, firm core · Focused & sharp",
    "戊": "Steady & square-dealing · Broad & reliable",
    "己": "Modest & practical · Subtle · Adaptable",
    "庚": "Sharp-edged & loyal · Resolute & cool-headed",
    "辛": "Refined & jewel-like · Sensitive & proud",
    "壬": "Quick-witted & resourceful · Strategic mind",
    "癸": "Soft & inward · Perceptive · Imaginative",
}
# 十神五组：键是讲义里的组名；rows 是速查表里属于这一组的两行；off 是相对日主五行在相生序里的位移
GROUPS = [("印枭组", "🛡️📜", ["正印", "枭神"], 4), ("比劫组", "🤝💪", ["比肩", "劫财"], 0), ("食伤组", "🎨💡", ["食神", "伤官"], 1),
          ("财才组", "💰💗", ["偏财", "正财"], 2), ("官杀组", "⚖️🗡️", ["正官", "七杀"], 3)]
GROUPS_EN = [
    ("Yinxiao 印枭", "🛡️📜", "Yinxiao", ["Zhengyin 正印", "Xiaoshen 枭神"], 4),
    ("Bijie 比劫", "🤝💪", "Bijie", ["Bijian 比肩", "Jiecai 劫财"], 0),
    ("Shishang 食伤", "🎨💡", "Shishang", ["Shishen 食神", "Shangguan 伤官"], 1),
    ("Caixing 财星", "💰💗", "Caixing", ["Piancai 偏财", "Zhengcai 正财"], 2),
    ("Guansha 官杀", "⚖️🗡️", "Guansha", ["Zhengguan 正官", "Qisha 七杀"], 3),
]
_src = {}


def on_pre_build(config, **kw):
    root = os.path.join(os.path.dirname(os.path.abspath(config["docs_dir"])), "data", "jiangyi")
    for lang, suf in (("zh", ""), ("en", ".en")):
        for key, stem in (("tiangan", "01-tiangan"), ("shishen", "02-shishen")):
            with open(os.path.join(root, f"{stem}{suf}.md"), encoding="utf-8") as f:
                _src[(lang, key)] = f.read()


def _inline(s: str) -> str:
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", html.escape(s, quote=False))
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    return re.sub(r"(?<![\*\w])\*([^\*\s][^\*]*?)\*(?!\*)", r"<em>\1</em>", s)


def _dedent(lines: list) -> list:
    n = min((len(x) - len(x.lstrip(" ")) for x in lines if x.strip()), default=0)
    return [x[n:] for x in lines]


_ITEM = re.compile(r"(- |\d+\. )")


def _render(lines: list) -> str:
    """讲义用到的 markdown 子集：段落、两种列表（可嵌套）、引用块（可在列表里）、表格、粗体、斜体。
    讲义的缩进是 2、3 个空格，列表前也不空行，通用的 Markdown 解析器读不对，所以这里自己按缩进来读。"""
    out, i = [], 0
    while i < len(lines):
        ln = lines[i]
        if not ln.strip():
            i += 1
        elif ln.startswith("|"):
            j = i
            while j < len(lines) and lines[j].startswith("|"):
                j += 1
            rows = [[c.strip() for c in x.strip().strip("|").split("|")] for x in lines[i:j]]
            head = "".join(f"<th>{_inline(c)}</th>" for c in rows[0])
            body = "".join("<tr>" + "".join(f"<td>{_inline(c)}</td>" for c in r) + "</tr>" for r in rows[2:])
            out.append(f"<table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>")
            i = j
        elif ln.startswith(">"):
            j = i
            while j < len(lines) and lines[j].startswith(">"):
                j += 1
            out.append("<blockquote>" + _render([x[1:].removeprefix(" ") for x in lines[i:j]]) + "</blockquote>")
            i = j
        elif _ITEM.match(ln):
            tag = "ul" if ln.startswith("- ") else "ol"
            items = []
            while i < len(lines) and (_ITEM.match(lines[i]) or lines[i].startswith(" ") or not lines[i].strip()):
                if _ITEM.match(lines[i]):
                    if ("ul" if lines[i].startswith("- ") else "ol") != tag:
                        break
                    items.append([_ITEM.sub("", lines[i], count=1), []])
                elif items:
                    items[-1][1].append(lines[i])
                i += 1
            out.append(f"<{tag}>" + "".join(f"<li>{_inline(h)}{_render(_dedent(c))}</li>" for h, c in items) + f"</{tag}>")
        elif ln.startswith(" "):                       # 缩进的一段（如标题行下面的子项）：去掉缩进再读
            j = i
            while j < len(lines) and (lines[j].startswith(" ") or not lines[j].strip()):
                j += 1
            out.append(_render(_dedent(lines[i:j])))
            i = j
        else:
            j = i
            while j < len(lines) and lines[j].strip() and not lines[j].startswith((">", "|", " ")) and not _ITEM.match(lines[j]):
                j += 1
            out.append("<p>" + "<br>".join(_inline(x.strip()) for x in lines[i:j]) + "</p>")
            i = j
    return "".join(out)


def _block(text: str) -> str:
    return _render(_dedent(text.strip("\n").split("\n")))


def _flat(h: str) -> str:
    """原样嵌进页面的 HTML 不能有空行，否则会被当成 markdown 段落。"""
    return re.sub(r"\n\s*\n+", "\n", h)


def _sections(text: str, level: int) -> list:
    """按某一级标题切开，返回 [(标题, 正文)]；第一项标题为空，是标题之前的部分。"""
    parts = re.split(rf"^{'#' * level} (.+)$", text, flags=re.M)
    out = [("", parts[0])]
    out += [(parts[i].strip(), parts[i + 1]) for i in range(1, len(parts), 2)]
    return out


def _strip_rules(s: str) -> str:
    return re.sub(r"^---\s*$", "", s, flags=re.M).strip()


# ---------- 十天干 ----------

def _stems_jy(lang: str = "zh", peek: str = "") -> str:
    """十天干的头像 + 人物卡。peek 非空时是首页预览：卡片正文截一段，末尾放一个去全文的链接（文字即 peek）。"""
    src = _src[(lang, "tiangan")]
    sec3 = _sections(src, 2)[3][1]
    # 逐干：头像 + 人物卡
    stems = []
    for title, body in _sections(sec3, 3)[1:]:
        m = re.match(r"\d+\. (.)(.) —— (.+?) · (.+)$", title)
        stem, ph, n1, n2 = m.groups()
        items, cur = [], None
        for ln in _strip_rules(body).split("\n"):
            if ln.startswith("- "):
                mm = re.match(r"- \*\*(.+?)\*\*[：:]?(.*)$", ln)
                cur = {"label": mm.group(1).rstrip("：:"), "text": mm.group(2).strip(), "sub": []}
                items.append(cur)
            elif ln.strip().startswith("- ") and cur is not None:
                cur["sub"].append(ln.strip()[2:])
            elif ln.strip():
                raise SystemExit(f"jiangyi: 十天干「{stem}」里有认不出的行：{ln[:30]}")
        stems.append((stem, ph, n1, n2, items))
    if [s[0] for s in stems] != list(GAN):
        raise SystemExit("jiangyi: 十天干讲义应当正好有甲到癸十节")
    if lang == "en":
        roster = "".join(
            f'<button type="button" class="jy-av" data-i="{i}" style="--k:var(--jy-{WX[ph]})" '
            f'aria-label="{STEM_PY[stem]} {stem} ({WX_PY[ph]}): {html.escape(n1)}">'
            f'<b>{stem}</b><small>{STEM_PY[stem]} · {WX_PY[ph]}</small><small>{html.escape(n1)}</small></button>'
            for i, (stem, ph, n1, n2, _) in enumerate(stems))
    else:
        roster = "".join(
            f'<button type="button" class="jy-av" data-i="{i}" style="--k:var(--jy-{WX[ph]})" aria-label="{stem}{ph}：{n1}">'
            f'<b>{stem}</b><small>{"阴" if i % 2 else "阳"}{ph}</small><small>{n1}</small></button>'
            for i, (stem, ph, n1, n2, _) in enumerate(stems))
    sheets = []
    for i, (stem, ph, n1, n2, items) in enumerate(stems):
        body = ""
        for it in items:
            sub = "".join(f"<div>{_inline(x)}</div>" for x in it["sub"])
            body += (f'<div class="jy-it"><h4>{_inline(it["label"])}</h4>' + (f'<p>{_inline(it["text"])}</p>' if it["text"] else "")
                     + (f'<div class="jy-subs">{sub}</div>' if sub else "") + "</div>")
        prev, nxt = stems[(i - 1) % 10][0], stems[(i + 1) % 10][0]
        more = f'<a class="jy-more" href="jiangyi/tiangan/#jy-{stem}">{html.escape(peek) if lang == "en" else peek} →</a>' if peek else ""
        if lang == "en":
            yy_badge = f'{"Yin 阴" if i % 2 else "Yang 阳"} Stem · #{i + 1} of 10'
            title_html = f'<h3>{STEM_PY[stem]} {stem} · {html.escape(n1)}<span>{html.escape(n2)}</span></h3>'
            kw_html = html.escape(STEM_KW_EN[stem])
            nav_html = f'<button type="button" data-go="-1">← {STEM_PY[prev]} {prev}</button><button type="button" data-go="1">{STEM_PY[nxt]} {nxt} →</button>'
        else:
            yy_badge = f'{"阴" if i % 2 else "阳"}干 · 第 {i + 1} 位'
            title_html = f'<h3>{n1}<span>{n2}</span></h3>'
            kw_html = STEM_KW[stem]
            nav_html = f'<button type="button" data-go="-1">← {prev}</button><button type="button" data-go="1">{nxt} →</button>'
        sheets.append(
            f'<section class="jy-sheet" data-i="{i}"' + ('' if peek else f' id="jy-{stem}"') + f' style="--k:var(--jy-{WX[ph]})"><div class="jy-face">'
            f'<span class="jy-yy">{yy_badge}</span><div class="jy-glyph">{stem}</div><div class="jy-emo">{STEM_EMO[stem]}</div>'
            f'{title_html}<div class="jy-kw">{kw_html}</div>'
            f'<div class="jy-nav">{nav_html}</div></div>'
            f'<div class="jy-body">{body}{more}</div></section>')
    return f'<div class="jy" data-jy><div class="jy-roster jy-r10">{roster}</div>{"".join(sheets)}</div>'


def _tiangan(base: str, lang: str = "zh") -> str:
    src = _src[(lang, "tiangan")]
    top = _sections(src, 2)
    intro = _strip_rules(_sections(top[0][1], 1)[1][1])
    sec1, sec2, sec3 = (dict(top[1:])[k] for k in [t for t, _ in top[1:]])
    out = [f'<div class="jy-intro">{_block(intro)}</div>']

    out.append(_stems_jy(lang=lang))

    # 一、总纲：两种阴阳划分 + 总表
    s1 = dict(_sections(sec1, 3)[1:])
    k_yy, k_tab = list(s1)
    lead = _strip_rules(_sections(sec1, 3)[0][1])
    t1_lbl = re.sub(r"^\d+\.\s*", "", top[1][0]) if lang == "en" else top[1][0].split('、', 1)[-1]
    out.append(f"\n## {t1_lbl}\n")
    out.append(f'<div class="jy-prose">{_block(lead)}</div>')
    out.append(f"\n### {k_yy.split('. ', 1)[-1]}\n")
    boxes = ""
    for n, ln in enumerate(re.findall(r"^\d+\. (.+)$", s1[k_yy], flags=re.M)):
        m = re.match(r"\*\*(.+?)\*\*[：:](.*)$", ln)
        boxes += f'<div class="jy-box"><h4>{"①②③"[n]} {m.group(1)}</h4><p>{_inline(m.group(2))}</p></div>'
    out.append(f'<div class="jy-two">{boxes}</div>')
    out.append(f"\n### {k_tab.split('. ', 1)[-1]}\n")
    rows = [[c.strip() for c in ln.strip().strip("|").split("|")] for ln in s1[k_tab].split("\n") if ln.startswith("|")]
    head, data = rows[0], rows[2:]
    trs = ""
    for r in data:
        ph_hanzi = next(c for c in r[0] if c in WX)
        ph_disp = _inline(r[0]) if lang == "en" else ph_hanzi
        yy_sep = f"{_inline(r[1])} (yang) · {_inline(r[2])} (yin)" if lang == "en" else f"{_inline(r[1])}（阳）{_inline(r[2])}（阴）"
        cells = "".join(f"<div><small>{html.escape(head[j])}</small>{_inline(r[j])}</div>" for j in range(3, len(r)))
        trs += (f'<div class="jy-rw" style="--k:var(--jy-{WX[ph_hanzi]})"><div class="jy-ph">{ph_disp}<span>{yy_sep}</span></div>{cells}</div>')
    out.append(f'<div class="jy-rows">{trs}</div>')

    # 二、心法
    t2 = re.sub(r"^\d+\.\s*", "", top[2][0]) if lang == "en" else top[2][0].split("、", 1)[-1]
    out.append(f"\n## {t2}\n")
    body2 = _strip_rules(sec2)
    para = body2.split("\n- ")[0].strip()
    out.append(f'<div class="jy-rule">{_inline(para)}</div>')
    boxes = ""
    for n, ln in enumerate(re.findall(r"^- (.+)$", body2, flags=re.M)):
        m = re.match(r"\*\*(.+?)\*\*[：:](.*)$", ln)
        boxes += f'<div class="jy-box"><h4>{"🐯🌊👀"[n]} {m.group(1)}</h4><p>{_inline(m.group(2))}</p></div>'
    out.append(f'<div class="jy-three">{boxes}</div>')
    return "\n".join(_flat(x) if x.startswith("<") else x for x in out)


# ---------- 十神 ----------

def _groups_jy(lang: str = "zh", peek: str = "") -> str:
    """十神五组的头像 + 人物卡；peek 同 _stems_jy。"""
    src = _src[(lang, "shishen")]
    top = _sections(src, 2)
    loc_text = _sections(_sections(top[1][1], 3)[1][1], 4)[0][1]
    sec2 = top[2][1]
    defs = {}
    for ln in re.findall(r"^- (\*\*.+)$", loc_text, flags=re.M):
        defs[re.match(r"\*\*(.+?)\s*[（(]", ln).group(1).strip()] = ln
    # 逐组：日干选择 + 头像 + 人物卡
    groups = []
    for title, body in _sections(sec2, 3)[1:]:
        m = re.match(r"\d+\. (.+?) —— (.+?) · (.+)$", title)
        subs = [(t, _strip_rules(b)) for t, b in _sections(body, 4)[1:]]
        groups.append((m.group(1), m.group(2), m.group(3), subs))
    groups_cfg = GROUPS if lang == "zh" else GROUPS_EN
    if [g[0] for g in groups] != [g[0] for g in groups_cfg]:
        raise SystemExit(f"jiangyi: 十神讲义五组顺序错误 ({lang}): {[g[0] for g in groups]}")
    if lang == "en":
        roster = "".join(
            f'<button type="button" class="jy-av" data-i="{i}" style="--k:var(--md-accent-fg-color)" aria-label="{html.escape(name)}: {html.escape(a)}">'
            f'<b>{groups_cfg[i][2]}</b><small>{" · ".join(groups_cfg[i][3])}</small><small>{html.escape(a)}</small></button>'
            for i, (name, a, b, _) in enumerate(groups))
    else:
        roster = "".join(
            f'<button type="button" class="jy-av" data-i="{i}" style="--k:var(--md-accent-fg-color)" aria-label="{name}：{a}"><b>{name[:2]}</b><small>{" · ".join(GROUPS[i][2])}</small><small>{a}</small></button>'
            for i, (name, a, b, _) in enumerate(groups))
    sheets = []
    for i, (name, a, b, subs) in enumerate(groups):
        body = "".join(f'<div class="jy-it"><h4>{html.escape(t)}</h4><div class="jy-prose">{_block(x)}</div></div>' for t, x in subs)
        prev, nxt = groups[(i - 1) % 5][0], groups[(i + 1) % 5][0]
        if lang == "en":
            slug = groups_cfg[i][2].lower()
            more = f'<a class="jy-more" href="jiangyi/shishen/#jy-{slug}">{html.escape(peek)} →</a>' if peek else ""
            yy_badge = f'Group {i + 1} of 5'
            glyph_txt = name.split()[-1]
            title_html = f'<h3>{html.escape(name)} · {html.escape(a)}<span>{html.escape(b)}</span></h3>'
            nav_html = f'<button type="button" data-go="-1">← {groups_cfg[(i - 1) % 5][2]}</button><button type="button" data-go="1">{groups_cfg[(i + 1) % 5][2]} →</button>'
            sec_id = f' id="jy-{slug}"'
        else:
            more = f'<a class="jy-more" href="jiangyi/shishen/#jy-{name}">{peek} →</a>' if peek else ""
            yy_badge = f'第 {i + 1} 组'
            glyph_txt = name[:2]
            title_html = f'<h3>{a}<span>{b}</span></h3>'
            nav_html = f'<button type="button" data-go="-1">← {prev[:2]}</button><button type="button" data-go="1">{nxt[:2]} →</button>'
            sec_id = f' id="jy-{name}"'
        sheets.append(
            f'<section class="jy-sheet" data-i="{i}" style="--k:var(--md-accent-fg-color)"' + ('' if peek else sec_id) + '><div class="jy-face">'
            f'<span class="jy-yy">{yy_badge}</span><div class="jy-glyph jy-g2">{glyph_txt}</div><div class="jy-emo">{groups_cfg[i][1]}</div>'
            f'{title_html}<div class="jy-def">{_inline(defs[name])}</div>'
            f'<div class="jy-nav">{nav_html}</div></div>'
            f'<div class="jy-body">{body}{more}</div></section>')
    return f'<div class="jy" data-jy><div class="jy-roster jy-r5">{roster}</div>{"".join(sheets)}</div>'


def _shishen(base: str, lang: str = "zh") -> str:
    src = _src[(lang, "shishen")]
    top = _sections(src, 2)
    intro = _strip_rules(_sections(top[0][1], 1)[1][1])
    sec1, sec2 = top[1][1], top[2][1]
    out = [f'<div class="jy-intro">{_block(intro)}</div>']

    s1 = _sections(sec1, 3)[1:]                       # 1. 定位法则   2. 两大阵营
    locate, camps = s1[0][1], s1[1][1]
    loc_parts = _sections(locate, 4)                  # 速查总表是四级标题
    loc_text, tab_title, tab_text = loc_parts[0][1], loc_parts[1][0], loc_parts[1][1]
    rows = [[c.strip() for c in ln.strip().strip("|").split("|")] for ln in tab_text.split("\n") if ln.startswith("|")]
    table = {re.sub(r"\*", "", r[0]): r[1:] for r in rows[2:]}          # 十神 → 十个日干下的字
    if len(table) != 10 or any(len(v) != 10 for v in table.values()):
        raise SystemExit("jiangyi: 十神速查总表应为 10 行 × 10 列")
    out.append(_groups_jy(lang=lang))

    # 一、总纲
    t1_lbl = re.sub(r"^\d+\.\s*", "", top[1][0]) if lang == "en" else top[1][0].split('、', 1)[-1]
    out.append(f"\n## {t1_lbl}\n")
    out.append(f"\n### {s1[0][0].split('. ', 1)[-1]}\n")
    out.append(f'<div class="jy-prose">{_block(_strip_rules(loc_text))}</div>')
    out.append(f"\n#### {tab_title}\n")
    out.append(f'<div class="jy-table">{_block(_strip_rules(tab_text))}</div>')
    out.append(f"\n### {s1[1][0].split('. ', 1)[-1]}\n")
    camps = _strip_rules(camps)
    lead, rest = camps.split("\n1. ", 1)
    items = re.split(r"\n\d+\. ", "1. " + rest.split("\n> ", 1)[0])
    items = [re.sub(r"^\d+\. ", "", x) for x in items]
    quote = "> " + rest.split("\n> ", 1)[1]
    out.append(f'<div class="jy-rule">{_inline(lead.strip())}</div>')
    order = [0, 2, 1]                                  # 版面上：用神派 | 食伤（双重身份）| 功神派
    cls = ["jy-camp-use", "jy-camp-both", "jy-camp-work"]
    boxes = "".join(f'<div class="jy-box {cls[n]}"><div class="jy-prose">{_block(items[k])}</div></div>' for n, k in enumerate(order))
    out.append(f'<div class="jy-three jy-camps">{boxes}</div>')
    out.append(f'<div class="jy-prose">{_block(quote)}</div>')
    return "\n".join(_flat(x) if x.startswith("<") else x for x in out)


PEEK = re.compile(r"<!-- 讲义预览:(\w+) -->")
PEEK_TXT = {"zh": ("十天干", "十神", "读完整张卡"), "en": ("The Ten Stems (Tiangan)", "The Ten Roles", "Read the full card")}


def _peek(lang: str) -> str:
    """首页预览：十天干、十神两块上下排开，卡片正文只露一截。"""
    a, b, more = PEEK_TXT[lang]
    use_lang = lang if lang in ("zh", "en") else "zh"
    return _flat(f'<div class="jy-peek"><div class="jy-ph2">📇 {a}</div>{_stems_jy(lang=use_lang, peek=more)}'
                 f'<div class="jy-ph2">🧭 {b}</div>{_groups_jy(lang=use_lang, peek=more)}</div>')


def _page_lang(page, config) -> str:
    src_path = getattr(getattr(page, "file", None), "src_path", "") or ""
    url = getattr(page, "url", "") or ""
    if src_path.endswith(".en.md") or url == "en" or url.startswith("en/"):
        return "en"
    lang = (config.get("theme") or {}).get("language")
    return "en" if lang == "en" else "zh"


def on_page_content(html_, page, config, files, **kw):
    """首页预览放在 markdown 区块里面，原样 HTML 会被再解析一遍，所以等页面转成 HTML 之后再换进去。"""
    p = PEEK.search(html_)
    return html_.replace(p.group(0), _peek(p.group(1))) if p else html_


def on_page_markdown(markdown, page, config, files, **kw):
    m = MARK.search(markdown)
    if not m:
        return markdown
    base = "../" * len([x for x in page.url.split("/") if x])
    lang = _page_lang(page, config)
    body = {"tiangan": _tiangan, "shishen": _shishen}[m.group(1)](base, lang)
    return markdown.replace(m.group(0), body)
