"""注释系统 / Annotation system.

在任意页面中这样写一条注释：

    ::: 注 DTS·1.1·a
    类型: 结构
    日期: 2026-12-09
    概念: 五行, 天干
    状态: 示例          (可选)
    ---
    注释正文，支持 Markdown 与公式。
    :::

构建时：
- 注释块渲染为带固定编号、锚点、引用按钮与修订历史链接的卡片；
- `<!-- 注释索引 -->` 替换为全站注释表；
- `<!-- 注释:五行 -->` 替换为关联该概念的注释列表。

英文页（*.en.md）中可用同一编号写英文版注释；英文站优先显示英文版，没有则回退到中文版。

命例（书中的命盘，照录原书）：

    ::: 命例 QLMG·1·01
    书: 千里命稿
    页: 第一集 1
    人物: 蒋委员长
    造: 乾
    四柱: 丁亥 庚戌 己巳 庚午
    大运: 己酉 戊申 丁未 丙午 乙巳 甲辰 癸卯
    起运: 9
    格局: 伤官佩印        (可选，仅当书中明说)
    用神: 印              (可选，仅当书中明说)
    原文: 摘录            (可选；受版权保护的书只录摘录；「仅盘面」= 只录盘面，正文留空)
    ---
    原文，逐字照录。
    :::

作者对命例的判断写在普通注释里，加上 `命例 / 格局 / 用神 / 与书（同|异）` 字段。
跨书索引（`<!-- 命例:日干月令 -->`、`<!-- 命例:格局 -->`、`<!-- 命例:分歧 -->`、
`<!-- 命例:全部 -->`）只按作者的判断归类；书中的说法仅作参考显示。

`<!-- 命例卡:ID -->` 在别的页面（如复盘页）再显示一次该命例的盘面与原文。

照录繁体底本的页面在页首元数据写 `底本: 繁体`：
- 构建时生成简体阅读文本（见 t2s.py），页面上可切换「简体 / 繁体底本」，源文件只存底本；
- `<!-- p:卷一·四 -->` 显示为底本页码标记。
"""

from __future__ import annotations

import html
import os
import posixpath
import re
import sys
import textwrap
from dataclasses import dataclass, field
from html.parser import HTMLParser

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from t2s import t2s
import xipan  # noqa: E402

BLOCK = re.compile(r"^::: *注 +(\S+)[ \t]*\n(.*?)\n---[ \t]*\n(.*?)\n:::[ \t]*$", re.M | re.S)
H1 = re.compile(r"^# +(.+)$", re.M)
FENCE = re.compile(r"^(`{3,}|~{3,})[^\n]*\n.*?^\1[ \t]*$", re.M | re.S)


def _outside_code(text: str, fn):
    """Apply fn to the parts of text that are not fenced code blocks."""
    out, pos = [], 0
    for m in FENCE.finditer(text):
        out.append(fn(text[pos:m.start()]))
        out.append(m.group(0))
        pos = m.end()
    out.append(fn(text[pos:]))
    return "".join(out)

KEYS = {"类型": "kind", "kind": "kind", "日期": "date", "date": "date",
        "概念": "concepts", "concepts": "concepts", "状态": "status", "status": "status",
        "命例": "chart", "chart": "chart", "格局": "geju", "pattern": "geju",
        "用神": "yong", "useful": "yong", "与书": "agree", "vs_book": "agree",
        "题": "rtitle", "title": "rtitle", "来源": "source", "source": "source"}

LABELS = {
    "zh": {"concepts": "概念", "cite": "引用本条", "copied": "已复制引用", "history": "修订历史",
           "id": "编号", "where": "所在", "kind": "类型", "date": "日期", "excerpt": "摘要",
           "none": "暂无注释。", "example": "示例，待作者改写"},
    "en": {"concepts": "Concepts", "cite": "Cite", "copied": "Citation copied", "history": "History",
           "id": "ID", "where": "Location", "kind": "Kind", "date": "Date", "excerpt": "Excerpt",
           "none": "No annotations yet.", "example": "Example; to be replaced"},
}

KIND_EN = {"结构": "Structure", "考证": "Textual note", "释义": "Explanation", "批评": "Critique",
           "比较": "Comparison", "疑问": "Open question", "复盘": "Case review"}

# 复盘：作者对一个命例的六段式分析
REVIEW_SECTIONS = ["原批判断逻辑", "八字原局核心做功方式", "功用神判断", "各步大运喜忌判断", "总体八字评价", "特别标出"]
REVIEW_EN = ["The reasoning of the book's commentary", "How the natal chart works", "Functional and useful gods",
             "Each luck period: favourable or not", "Overall assessment", "Points to note"]
REVIEW_SPLIT = re.compile(r"^[ \t]*(?:#+[ \t]*)?(?:\*\*)?([1-6])[.、．)）]?[ \t]*(" + "|".join(REVIEW_SECTIONS)
                          + r")[ \t]*[:：]?[ \t]*(?:\*\*)?[ \t]*[:：]?[ \t]*", re.M)


def _review_body(body: str, lang: str) -> str:
    """Split a 复盘 note into its six numbered sections; 特别标出 is highlighted."""
    parts = REVIEW_SPLIT.split(body)
    if len(parts) < 4:
        return body
    out = [parts[0].strip()] if parts[0].strip() else []
    for i in range(1, len(parts), 3):
        name, text = parts[i + 1], textwrap.dedent(parts[i + 2].strip("\n")).strip()
        # the author indents nested bullets and continuation lines by one space; Markdown needs four
        text = re.sub(r"(?m)^ (?=\S)", "    ", text)
        k = REVIEW_SECTIONS.index(name)
        head = name if lang == "zh" else f"{REVIEW_EN[k]} ({name})"
        cls = "rv-sec rv-flag" if name == "特别标出" else "rv-sec"
        out.append(f'<div class="{cls}" markdown>\n<div class="rv-h"><span>{k + 1}</span>{head}</div>\n\n{text}\n</div>')
    return "\n\n".join(out)


@dataclass
class Note:
    id: str
    meta: dict
    body: str
    src: str            # docs-relative path of the default-language source, e.g. ditiansui/tongshen/01-tiandao.md
    title: str
    concepts: list = field(default_factory=list)

    @property
    def anchor(self) -> str:
        return re.sub(r"[^0-9a-z]+", "-", self.id.lower().replace("·", "-")).strip("-")


NOTES: dict[str, dict[str, Note]] = {"zh": {}, "en": {}}


def _parse(text: str, src: str, title: str) -> list[Note]:
    out = []
    text = FENCE.sub("", text)
    for m in BLOCK.finditer(text):
        nid, head, body = m.group(1), m.group(2), m.group(3).strip()
        meta = {}
        for line in head.splitlines():
            if ":" in line or "：" in line:
                k, v = re.split(r"[:：]", line, maxsplit=1)
                key = KEYS.get(k.strip())
                if key:
                    meta[key] = v.strip()
        concepts = [c.strip() for c in re.split(r"[,，、]", meta.get("concepts", "")) if c.strip()]
        out.append(Note(nid, meta, body, src, title, concepts))
    return out


def _load_chart_en(docs: str):
    """translations/*.charts.en.md: `## ID` then the English translation of that chart's commentary."""
    CHART_EN.clear()
    d = os.path.join(os.path.dirname(os.path.abspath(docs)), "translations")
    if not os.path.isdir(d):
        return
    for n in sorted(os.listdir(d)):
        if n.endswith(".charts.en.md"):
            parts = TR_HEAD.split(open(os.path.join(d, n), encoding="utf-8").read())
            for cid, body in zip(parts[1::2], parts[2::2]):
                if body.strip():
                    CHART_EN[cid] = body.strip()


def on_pre_build(config, **kw):
    for d in (*NOTES.values(), *CHARTS.values()):
        d.clear()
    docs = config["docs_dir"]
    _load_chart_en(docs)
    for root, _, names in os.walk(docs):
        for n in names:
            if not n.endswith(".md"):
                continue
            rel = os.path.relpath(os.path.join(root, n), docs).replace(os.sep, "/")
            text = open(os.path.join(root, n), encoding="utf-8").read()
            lang = "en" if rel.endswith(".en.md") else "zh"
            src = rel[:-6] + ".md" if lang == "en" else rel
            t = H1.search(text)
            for note in _parse(text, src, t.group(1).strip() if t else src):
                NOTES[lang][note.id] = note
            for k, ch in enumerate(_parse_charts(text, src, t.group(1).strip() if t else src)):
                ch.order = k
                CHARTS[lang][ch.id] = ch


def _lang(config) -> str:
    lang = str(config["theme"]["language"] or "zh")
    return "en" if lang.startswith("en") else "zh"


def _all(lang: str) -> list[Note]:
    merged = dict(NOTES["zh"])
    if lang == "en":
        merged.update(NOTES["en"])
    return sorted(merged.values(), key=lambda n: (n.meta.get("date", ""), n.id), reverse=True)


def _rel(from_src: str, to_src: str) -> str:
    return posixpath.relpath(to_src, posixpath.dirname(from_src) or ".")


def _site_dir(src: str) -> str:
    """docs path -> built URL directory: a/b/x.md -> /a/b/x, a/index.md -> /a"""
    p = "/" + src[:-3]
    return p[:-6] or "/" if p.endswith("/index") else p


def _href(from_src: str, to_src: str) -> str:
    """Link for raw HTML, which MkDocs does not rewrite: relative URL between the built pages."""
    return posixpath.relpath(_site_dir(to_src), _site_dir(from_src)) + "/"


def _concept_links(note: Note, page_src: str, config, lang: str) -> str:
    cmap = config["extra"].get("concept_pages", {})
    parts = []
    for c in note.concepts:
        target = cmap.get(c)
        parts.append(f"[{c}]({_rel(page_src, target)})" if target else c)
    return "、".join(parts) if lang == "zh" else ", ".join(parts)


def _excerpt(body: str, n: int = 60) -> str:
    t = re.sub(r"\$[^$]*\$", "…", body)
    t = re.sub(r"[`*_>#\[\]]|\(http[^)]*\)|\([^)]*\.md[^)]*\)", "", t)
    t = " ".join(t.split())
    return t[:n] + ("…" if len(t) > n else "")


def _render(note: Note, page, config, lang: str) -> str:
    L = LABELS[lang]
    repo = config["repo_url"].rstrip("/")
    branch = config["extra"].get("repo_branch", "main")
    page_src = _src_of(page)
    url = (page.canonical_url or "") + "#" + note.anchor
    kind = note.meta.get("kind", "")
    kind_shown = KIND_EN.get(kind, kind) if lang == "en" else kind
    if kind == "复盘" and note.meta.get("source") == "补编":
        kind_shown = "补编复盘 · 先行审阅本" if lang == "zh" else "Supplementary review (draft)"
    author = config["extra"].get("annotator", "")
    date = note.meta.get("date", "")
    cite = f"{author}. {note.title}, note {note.id}. Worlds & Patterns, {date}. {url}"
    status = ""
    if note.meta.get("status") in ("示例", "example"):
        status = f'<span class="anno-status">{L["example"]}</span>'
    concepts = _concept_links(note, page_src, config, lang)
    history = f"{repo}/commits/{branch}/docs/{note.src}"
    foot = [date]
    if note.meta.get("chart"):
        target = CHARTS["zh"].get(note.meta["chart"])
        bits = [f"[{note.meta['chart']}]({_rel(page_src, target.src)}#{target.anchor})" if target else note.meta["chart"]]
        for k in ("geju", "yong", "agree"):
            if note.meta.get(k):
                bits.append(f"{CL[lang][k]}：{note.meta[k]}" if lang == "zh" else f"{CL[lang][k]}: {note.meta[k]}")
        foot.append(" ".join(bits))
    if concepts:
        foot.append(f"{L['concepts']}：{concepts}" if lang == "zh" else f"{L['concepts']}: {concepts}")
    foot.append(f'<a href="#" class="anno-cite" data-cite="{html.escape(cite)}" data-done="{L["copied"]}">{L["cite"]}</a>')
    foot.append(f"[{L['history']}]({history})")
    body, title, cls = note.body, "", "anno"
    if kind == "复盘":
        cls = "anno anno-review"
        body = _review_body(note.body, lang)
        ch = CHARTS["zh"].get(note.meta.get("chart", ""))
        if note.meta.get("rtitle"):
            title = f'<div class="rv-title">{html.escape(note.meta["rtitle"])}</div>'
        elif ch:
            book = re.sub(r"[《》]", "", ch.meta.get("book", ""))
            who = ch.meta.get("who") or _gz_line(ch)
            title = (f'<div class="rv-title">{html.escape(book)}经典案例复盘录：{html.escape(who)}造</div>' if lang == "zh"
                     else f'<div class="rv-title">Case review · {html.escape(book)}: {html.escape(who)}</div>')
    return (
        f'<div class="{cls}" id="{note.anchor}" markdown>\n'
        f'<div class="anno-head"><a class="anno-id" href="#{note.anchor}">{note.id}</a>'
        f'{status}<span class="anno-kind">{kind_shown}</span></div>\n{title}\n\n'
        f"{body}\n\n"
        f'<div class="anno-foot" markdown>\n{" · ".join(foot)}\n</div>\n'
        f"</div>"
    )


def _src_of(page) -> str:
    src = page.file.src_uri
    return src[:-6] + ".md" if src.endswith(".en.md") else src


def _table(notes: list[Note], page, lang: str) -> str:
    L = LABELS[lang]
    if not notes:
        return L["none"]
    page_src = _src_of(page)
    rows = [f"| {L['id']} | {L['where']} | {L['kind']} | {L['excerpt']} | {L['date']} |",
            "|---|---|---|---|---|"]
    for n in notes:
        kind = KIND_EN.get(n.meta.get("kind", ""), n.meta.get("kind", "")) if lang == "en" else n.meta.get("kind", "")
        link = f"{_rel(page_src, n.src)}#{n.anchor}"
        rows.append(f"| [`{n.id}`]({link}) | {n.title} | {kind} | {_excerpt(n.body)} | {n.meta.get('date', '')} |")
    return "\n".join(rows)


def on_page_markdown(markdown, page, config, files, **kw):
    lang = _lang(config)
    pool = {n.id: n for n in _all(lang)}

    def repl(m):
        nid = m.group(1)
        note = pool.get(nid) or _parse(m.group(0), _src_of(page), page.title or "")[0]
        return _render(note, page, config, lang)

    markdown = _outside_code(markdown, lambda s: BLOCK.sub(repl, s))
    charts = {c.id: c for c in _charts(lang)}

    def crepl(m):
        ch = charts.get(m.group(1)) or _parse_charts(m.group(0), _src_of(page), page.title or "")[0]
        return _render_chart(ch, page, lang)

    markdown = _outside_code(markdown, lambda s: CHART.sub(crepl, s))
    for kind in set(re.findall(r"<!-- 命例:(\S+?) -->", markdown)):
        markdown = markdown.replace(f"<!-- 命例:{kind} -->", _chart_index(kind, page, lang))
    if "<!-- 注释索引 -->" in markdown:
        markdown = markdown.replace("<!-- 注释索引 -->", _table(_all(lang), page, lang))
    for m in set(re.findall(r"<!-- 注释:(\S+?) -->", markdown)):
        sel = [n for n in _all(lang) if m in n.concepts]
        markdown = markdown.replace(f"<!-- 注释:{m} -->", _table(sel, page, lang))
    for cid in set(re.findall(r"<!-- 命例卡:(\S+?) -->", markdown)):
        ch = charts.get(cid)
        card = _render_chart(ch, page, lang, embed=True) if ch else f"`{cid}`"
        markdown = markdown.replace(f"<!-- 命例卡:{cid} -->", card)
    markdown = PAGE_MARK.sub(lambda m: f'<span class="pg" title="{CL[lang]["pg"]}">{html.escape(m.group(1))}</span>', markdown)
    return markdown


PAGE_MARK = re.compile(r"<!-- p:(.*?) -->")
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}


class _Rewriter(HTMLParser):
    """Re-emit HTML unchanged except for text nodes, which go through `conv`.
    Text inside annotation cards (the author's own words), code and scripts is left alone."""

    def __init__(self, conv, strip_ids=False):
        super().__init__(convert_charrefs=False)
        self.conv, self.strip_ids, self.out, self.stack = conv, strip_ids, [], []

    def _skipping(self):
        return bool(self.stack) and self.stack[-1][1]

    def handle_starttag(self, tag, attrs):
        raw = self.get_starttag_text()
        if self.strip_ids:
            raw = re.sub(r'\s(?:id|name)="[^"]*"', "", raw)
        cls = (dict(attrs).get("class") or "").split()
        if tag not in VOID:
            self.stack.append((tag, self._skipping() or tag in ("script", "style", "code", "pre") or "anno" in cls))
        self.out.append(raw)

    def handle_startendtag(self, tag, attrs):
        self.out.append(self.get_starttag_text())

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                del self.stack[i:]
                break
        self.out.append(f"</{tag}>")

    def handle_data(self, data):
        self.out.append(data if self._skipping() else self.conv(data))

    def handle_entityref(self, name):
        self.out.append(f"&{name};")

    def handle_charref(self, name):
        self.out.append(f"&#{name};")

    def handle_comment(self, data):
        self.out.append(f"<!--{data}-->")


def _rewrite(html_text: str, conv, strip_ids=False) -> str:
    r = _Rewriter(conv, strip_ids)
    r.feed(html_text)
    r.close()
    return "".join(r.out)


def on_page_content(html_text, page, config, files, **kw):
    """Pages that record a traditional-character base text get a simplified reading copy."""
    if str(page.meta.get("底本", "")) not in ("繁体", "繁"):
        return html_text
    L = CL[_lang(config)]
    simp = _rewrite(html_text, t2s)
    trad = _rewrite(html_text, lambda x: x, strip_ids=True)
    return (f'<div class="sc-bar" role="group" aria-label="{L["sc"]}">'
            f'<button type="button" class="sc-on" data-sc="simp">{L["simp"]}</button>'
            f'<button type="button" data-sc="trad">{L["trad"]}</button></div>\n'
            f'<div class="sc sc-simp">{simp}</div>\n<div class="sc sc-trad" hidden>{trad}</div>')



# ---------------------------------------------------------------------------
# 命例 Charts
# ---------------------------------------------------------------------------

CHART = re.compile(r"^::: *命例 +(\S+)[ \t]*\n(.*?)\n---[ \t]*\n(.*?)\n:::[ \t]*$", re.M | re.S)
CKEYS = {"书": "book", "页": "page", "人物": "who", "造": "sex", "四柱": "pillars", "大运": "luck",
         "起运": "start", "格局": "geju", "用神": "yong", "原文": "textkind", "扫描": "scan"}
GAN, ZHI = "甲乙丙丁戊己庚辛壬癸", "子丑寅卯辰巳午未申酉戌亥"
WX = "木火土金水"
TEN = [["比肩", "劫财"], ["食神", "伤官"], ["偏财", "正财"], ["七杀", "正官"], ["偏印", "正印"]]
MONTHS = [2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 0, 1]          # 月令 order: 寅 … 丑

CL = {
    "zh": {"geju": "格局", "yong": "用神", "agree": "与书", "pos": ["年", "月", "日", "时"], "luck": "大运",
           "day": "日主", "book": "书中", "mine": "批注", "none": "未批注", "reviewed": "已复盘（未标格局）", "male": "乾造", "female": "坤造",
           "excerpt": "节选 · 全文见原书扫描", "dataonly": "仅录盘面 · 原文见原书扫描", "scan": "原书扫描 ↗", "month": "月", "total": "共 {n} 例 · 覆盖 {k} / 120 格",
           "who": "人物", "id": "编号", "where": "出处", "pillars": "四柱", "cell": "日干 · 月令",
           "nochart": "暂无命例。", "nodiff": "暂无与书不同的判断。", "warn": "书中如此，照录",
           "pg": "底本页码", "sc": "文字", "simp": "简体", "trad": "繁体 · 底本原貌", "review": "作者复盘",
           "inbook": "在原书中的位置"},
    "en": {"geju": "Pattern", "yong": "Useful god", "agree": "vs. book", "pos": ["Year", "Month", "Day", "Hour"],
           "luck": "Luck periods", "day": "Day stem", "book": "book", "mine": "ours", "none": "not yet annotated", "reviewed": "reviewed (no pattern label yet)",
           "male": "male", "female": "female", "excerpt": "Excerpt · full text in the scan", "dataonly": "Chart data only · text in the scan", "scan": "Scan of the original ↗",
           "month": "", "total": "{n} charts · {k} / 120 cells covered", "who": "Person", "id": "ID",
           "where": "Source", "pillars": "Pillars", "cell": "Day stem · month", "nochart": "No charts yet.",
           "nodiff": "No disagreements with the books yet.", "warn": "as printed",
           "pg": "page in the base edition", "sc": "Script", "simp": "Simplified", "trad": "Traditional · as printed",
           "review": "Our case review", "inbook": "In the book",
           "tr": "The book's commentary · English translation", "orig": "Original Chinese text"},
}


def _anchor(cid: str) -> str:
    return re.sub(r"[^0-9a-z]+", "-", cid.lower().replace("·", "-")).strip("-")


def idx60(s: int, b: int) -> int:
    """Position in the sexagenary cycle of stem s, branch b (same parity): n ≡ s (10), n ≡ b (12)."""
    return (6 * s - 5 * b) % 60


def month_stem(year_stem: int, month_branch: int) -> int:
    """五虎遁: 甲己之年丙作首 …"""
    return (2 * (year_stem % 5) + 2 + (month_branch - 2) % 12) % 10


def hour_stem(day_stem: int, hour_branch: int) -> int:
    """五鼠遁: 甲己还加甲 …"""
    return (2 * (day_stem % 5) + hour_branch) % 10


def luck_forward(year_stem: int, sex: str) -> bool:
    """阳男阴女顺行，阴男阳女逆行。"""
    return (year_stem % 2 == 0) == (sex == "乾")


def pillar_checks(p: list, sex: str, luck: list) -> list[str]:
    """Consistency checks on a chart as printed. Returns human-readable problems (empty = consistent)."""
    out = []
    for i, (s, b) in enumerate(p):
        if s % 2 != b % 2:
            out.append(f"{'年月日时'[i]}柱 {GAN[s]}{ZHI[b]} 不在六十甲子中")
    if len(p) == 4:
        ms = month_stem(p[0][0], p[1][1])
        if p[1][0] != ms:
            out.append(f"按五虎遁，月干应为{GAN[ms]}，书作{GAN[p[1][0]]}")
        hs = hour_stem(p[2][0], p[3][1])
        if p[3][0] != hs:
            out.append(f"按五鼠遁，时干应为{GAN[hs]}，书作{GAN[p[3][0]]}")
        if luck and sex in ("乾", "坤"):
            step = 1 if luck_forward(p[0][0], sex) else -1
            m = idx60(*p[1])
            for k, x in enumerate(luck):
                e = (m + step * (k + 1)) % 60
                if _code(x) != e:
                    out.append(f"大运第 {k + 1} 步应为{GAN[e % 10]}{ZHI[e % 12]}（{'顺' if step > 0 else '逆'}行），书作{_show(x)}")
        elif luck:
            # 乾坤未注：顺、逆两种排法都对不上才算不合，按差得少的一种报告
            m, best = idx60(*p[1]), None
            for step in (1, -1):
                bad = [(k, (m + step * (k + 1)) % 60) for k, x in enumerate(luck) if _code(x) != (m + step * (k + 1)) % 60]
                if best is None or len(bad) < len(best[1]):
                    best = (step, bad)
            for k, e in best[1]:
                out.append(f"大运第 {k + 1} 步应为{GAN[e % 10]}{ZHI[e % 12]}（按{'顺' if best[0] > 0 else '逆'}行），书作{_show(luck[k])}")
    return out


def _code(x):
    """60-cycle index of a luck entry, or None when the printed pair is not a valid pillar."""
    return idx60(*x) if isinstance(x, tuple) and x[0] % 2 == x[1] % 2 else None


def _show(x) -> str:
    return x if isinstance(x, str) else GAN[x[0]] + ZHI[x[1]]


def _luck(text: str) -> list:
    """大运 as printed: valid pillars as (stem, branch); a misprinted pair (e.g. 丁己) is kept as its two characters."""
    toks = (text or "").split()
    if not toks or any(len(k) != 2 for k in toks):
        return _pillars(text)
    return [(GAN.index(k[0]), ZHI.index(k[1])) if k[0] in GAN and k[1] in ZHI else k for k in toks]


def _pillars(text: str) -> list:
    out = []
    for tok in re.findall(r"[甲乙丙丁戊己庚辛壬癸][子丑寅卯辰巳午未申酉戌亥]", text or ""):
        out.append((GAN.index(tok[0]), ZHI.index(tok[1])))
    return out


@dataclass
class Chart:
    id: str
    meta: dict
    body: str
    src: str
    title: str
    pillars: list
    luck: list
    order: int = 0
    warnings: list = field(default_factory=list)

    @property
    def anchor(self) -> str:
        return _anchor(self.id)

    @property
    def day(self):
        return self.pillars[2][0] if len(self.pillars) == 4 else None

    @property
    def month(self):
        return self.pillars[1][1] if len(self.pillars) == 4 else None


CHARTS: dict[str, dict[str, Chart]] = {"zh": {}, "en": {}}
CHART_EN: dict[str, str] = {}          # chart id -> English translation of the book's commentary
TR_HEAD = re.compile(r"^## +(\S+)[ \t]*$", re.M)


def _parse_charts(text: str, src: str, title: str) -> list[Chart]:
    out = []
    text = FENCE.sub("", text)
    for m in CHART.finditer(text):
        meta = {}
        for line in m.group(2).splitlines():
            if ":" in line or "：" in line:
                k, v = re.split(r"[:：]", line, maxsplit=1)
                if CKEYS.get(k.strip()):
                    meta[CKEYS[k.strip()]] = v.strip()
        p, luck = _pillars(meta.get("pillars")), _luck(meta.get("luck"))
        ch = Chart(m.group(1), meta, m.group(3).strip(), src, title, p, luck)
        ch.warnings = pillar_checks(p, meta.get("sex", ""), luck)
        out.append(ch)
    return out


def _charts(lang: str) -> list[Chart]:
    merged = dict(CHARTS["zh"])
    if lang == "en":
        merged.update(CHARTS["en"])
    return sorted(merged.values(), key=lambda c: (c.src, c.order))


def _judgement(ch: Chart, lang: str) -> dict:
    """The author's latest note on this chart, if any (by date)."""
    mine = [n for n in _all(lang) if n.meta.get("chart") == ch.id]
    out = {"note": None}
    for n in sorted(mine, key=lambda n: n.meta.get("date", "")):
        out["note"] = n
        for k in ("geju", "yong", "agree"):
            if n.meta.get(k):
                out[k] = n.meta[k]
    return out


def _effective(ch: Chart, lang: str, key: str = "geju"):
    """(label, source). Cross-book grouping uses only the author's labels: each book has its own
    system of pattern names, so a book's label is shown for reference but never used as a group."""
    j = _judgement(ch, lang)
    if j.get(key):
        return j[key], "mine"
    if j.get("note") is not None and j["note"].meta.get("source") != "补编":   # reviewed by the author, no pattern label given yet
        return CL[lang]["reviewed"], "reviewed"
    return CL[lang]["none"], "none"


ZHI_WX = [4, 2, 0, 0, 2, 1, 1, 2, 3, 3, 2, 4]   # 子水 丑土 寅卯木 辰土 巳午火 未土 申酉金 戌土 亥水


def _render_chart(ch: Chart, page, lang: str, embed: bool = False) -> str:
    L = CL[lang]
    here = _src_of(page)
    home = f"{_href(here, ch.src)}#{ch.anchor}" if embed else f"#{ch.anchor}"
    head = [f'<a class="anno-id" href="{home}">{ch.id}</a>']
    if ch.meta.get("who"):
        head.append(f'<span class="ml-who">{html.escape(ch.meta["who"])}</span>')
    if ch.meta.get("sex") in ("乾", "坤"):
        head.append(f'<span class="ml-tag">{L["male"] if ch.meta["sex"] == "乾" else L["female"]}</span>')
    if ch.day is not None:
        head.append(f'<span class="ml-tag ml-cell">{GAN[ch.day]} · {ZHI[ch.month]}{L["month"]}</span>')
    if ch.meta.get("page"):
        head.append(f'<span class="ml-page">{html.escape(ch.meta.get("book", ""))} {html.escape(ch.meta["page"])}</span>')
    grid = ""
    if len(ch.pillars) == 4:
        d = ch.day
        cols = []
        for i, (s, b) in enumerate(ch.pillars):
            if i == 2:
                god = L["day"]
            else:
                df, dp = (s // 2 - d // 2) % 5, int(s % 2 != d % 2)
                god = TEN[df][dp]
            cols.append(f'<div class="ml-col{" ml-day" if i == 2 else ""}"><small>{L["pos"][i]}</small>'
                        f'<b class="wx{s // 2}">{GAN[s]}</b><b class="wx{ZHI_WX[b]}">{ZHI[b]}</b><em>{god}</em></div>')
        grid = f'<div class="ml-grid">{"".join(cols)}</div>'
    luck = ""
    if ch.luck:
        try:
            a0 = int(re.sub(r"\D", "", ch.meta.get("start", "")) or 0)
        except ValueError:
            a0 = 0
        cells = "".join(f'<span><small>{a0 + 10 * k if a0 else ""}</small>{_show(x)}</span>' for k, x in enumerate(ch.luck))
        luck = f'<div class="ml-luck"><b>{L["luck"]}</b>{cells}</div>'
    warn = "".join(f'<div class="ml-warn">⚠ {html.escape(w)}（{L["warn"]}）</div>' for w in ch.warnings)
    xp = xipan.detail([GAN[s] + ZHI[b] for s, b in ch.pillars], [_show(x) for x in ch.luck], lang) if len(ch.pillars) == 4 else ""
    foot = []
    for k in ("geju", "yong"):
        if ch.meta.get(k):
            foot.append(f'{L["book"]}{L[k]}：{html.escape(ch.meta[k])}' if lang == "zh"
                        else f'{L[k]} ({L["book"]}): {html.escape(ch.meta[k])}')
    if ch.meta.get("textkind") in ("摘录", "excerpt"):
        foot.append(L["excerpt"])
    elif ch.meta.get("textkind") in ("仅盘面", "data"):
        foot.append(L["dataonly"])
    if ch.meta.get("scan"):
        foot.append(f'<a href="{html.escape(ch.meta["scan"])}">{L["scan"]}</a>')
    note = _judgement(ch, lang).get("note")
    if note and note.src != here:
        rl = L["review"] if note.meta.get("source") != "补编" else ("补编复盘" if lang == "zh" else "Supplementary review")
        foot.append(f'<a class="ml-review" href="{_href(here, note.src)}#{note.anchor}">{rl} →</a>')
    if embed:
        foot.append(f'<a href="{home}">{L["inbook"]} →</a>')
    footer = f'<div class="anno-foot">{" · ".join(foot)}</div>' if foot else ""
    ident = "" if embed else f' id="{ch.anchor}"'
    body = f'<div class="ml-body" markdown>\n{t2s(ch.body) if embed else ch.body}\n</div>'
    tr = CHART_EN.get(ch.id) if lang == "en" else None
    if tr:      # English site: the translation, then the book's own words
        tr = f'<div class="ml-tr" markdown>\n{tr}\n</div>'
        body = (f'<div class="ml-lab">{L["tr"]}</div>\n{tr}\n\n<div class="ml-lab">{L["orig"]}</div>\n{body}' if embed
                else f'{body}\n\n<div class="ml-lab">{L["tr"]}</div>\n{tr}')
    return (f'<div class="mingli"{ident} markdown>\n'
            f'<div class="anno-head">{"".join(head)}</div>\n{grid}{luck}{xp}{warn}\n\n'
            f'{body}\n\n{footer}\n</div>')


def on_post_build(config, **kw):
    """assets/charts.json: every chart's pillars and where it lives, for the birthday tool on the Play page."""
    import json
    by_chart = {}
    for n in sorted(_all("zh"), key=lambda n: n.meta.get("date", "")):
        if n.meta.get("chart"):
            by_chart[n.meta["chart"]] = n
    rows = []
    for ch in _charts("zh"):
        if ch.day is None:
            continue
        note = by_chart.get(ch.id)
        rows.append({"id": ch.id, "p": " ".join(GAN[s] + ZHI[b] for s, b in ch.pillars), "d": ch.day, "m": ch.month,
                     "u": f"{_site_dir(ch.src)[1:]}/#{ch.anchor}",
                     "r": f"{_site_dir(note.src)[1:]}/#{note.anchor}" if note else ""})
    out = os.path.join(config["site_dir"], "assets")
    if os.path.basename(os.path.normpath(config["site_dir"])) == "en":      # the English build lives in site/en; write to the root
        out = os.path.join(os.path.dirname(os.path.normpath(config["site_dir"])), "assets")
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "charts.json"), "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False, separators=(",", ":"))


def _chart_link(ch: Chart, page) -> str:
    return f"{_rel(_src_of(page), ch.src)}#{ch.anchor}"


def _label_html(ch: Chart, lang: str) -> str:
    label, src = _effective(ch, lang)
    j = _judgement(ch, lang)
    out = (f'<span class="ml-src ml-src-mine">{"批" if lang == "zh" else "A"}</span> ' if src == "mine" else "") + html.escape(label)
    if j.get("agree") in ("异", "differ"):
        out += ' <span class="ml-diff">异</span>'
    if ch.meta.get("geju"):
        out += f' <span class="ml-src">{"书" if lang == "zh" else "book"}：{html.escape(ch.meta["geju"])}</span>'
    return out


def _chart_index(kind: str, page, lang: str) -> str:
    L = CL[lang]
    charts = [c for c in _charts(lang) if c.day is not None]
    if not charts:
        return L["nochart"]
    if kind == "日干月令":
        cell = {}
        for c in charts:
            cell.setdefault((c.day, c.month), []).append(c)
        head = "".join(f"<th>{ZHI[b]}<small>M{k + 1}</small></th>" for k, b in enumerate(MONTHS))
        rows = []
        for s in range(10):
            tds = []
            for b in MONTHS:
                cs = cell.get((s, b))
                tds.append(f'<td class="on wx{s // 2}"><a href="#g-{s}-{b}">{len(cs)}</a></td>' if cs else "<td>·</td>")
            rows.append(f'<tr><th class="wx{s // 2}">{GAN[s]}</th>{"".join(tds)}</tr>')
        total = L["total"].format(n=len(charts), k=len(cell))
        out = [f'<div class="ml-index"><div class="ml-count">{total}</div>'
               f'<div class="ml-scroll"><table class="ml-table"><thead><tr><th>{L["cell"]}</th>{head}</tr></thead>'
               f'<tbody>{"".join(rows)}</tbody></table></div></div>']
        for s in range(10):
            for b in MONTHS:
                if (s, b) in cell:
                    items = "".join(f'<li><a href="{_href(_src_of(page), c.src)}#{c.anchor}">{c.id}</a> {html.escape(c.meta.get("who", ""))}'
                                    f' · {_gz_line(c)} · {_label_html(c, lang)}</li>' for c in cell[(s, b)])
                    out.append(f'<div class="ml-group" id="g-{s}-{b}"><b>{GAN[s]} · {ZHI[b]}{L["month"]}</b><ul>{items}</ul></div>')
        return "\n".join(out)
    if kind == "格局":
        groups = {}
        for c in charts:
            groups.setdefault(_effective(c, lang)[0], []).append(c)
        out = []
        for label in sorted(groups, key=lambda k: (k == L["none"], k == L["reviewed"], k)):
            items = "".join(f'<li><a href="{_href(_src_of(page), c.src)}#{c.anchor}">{c.id}</a> {html.escape(c.meta.get("who", ""))}'
                            f' · {_gz_line(c)} · {_label_html(c, lang)}</li>' for c in groups[label])
            out.append(f'<div class="ml-group"><b>{html.escape(label)}</b> <small>{len(groups[label])}</small><ul>{items}</ul></div>')
        return "\n".join(out)
    if kind == "分歧":
        rows = []
        for c in charts:
            j = _judgement(c, lang)
            if j.get("agree") in ("异", "differ"):
                n = j["note"]
                rows.append(f'| [{c.id}]({_chart_link(c, page)}) | {c.meta.get("who", "")} | '
                            f'{c.meta.get("geju", "—")} / {c.meta.get("yong", "—")} | '
                            f'{j.get("geju", "—")} / {j.get("yong", "—")} | '
                            f'[{n.id}]({_rel(_src_of(page), n.src)}#{n.anchor}) |')
        if not rows:
            return L["nodiff"]
        hdr = ("| 编号 | 人物 | 书中 格局 / 用神 | 批注 格局 / 用神 | 注释 |" if lang == "zh"
               else "| ID | Person | Book: pattern / useful | Author: pattern / useful | Note |")
        return "\n".join([hdr, "|---|---|---|---|---|", *rows])
    if kind == "全部":
        hdr = (f"| {L['id']} | {L['who']} | {L['pillars']} | {L['cell']} | {L['geju']} | {L['where']} |")
        rows = [hdr, "|---|---|---|---|---|---|"]
        for c in charts:
            rows.append(f'| [{c.id}]({_chart_link(c, page)}) | {c.meta.get("who", "")} | {_gz_line(c)} | '
                        f'{GAN[c.day]} · {ZHI[c.month]} | {_label_html(c, lang)} | {c.meta.get("book", "")} {c.meta.get("page", "")} |')
        return "\n".join(rows)
    return ""


def _gz_line(c: Chart) -> str:
    return " ".join(GAN[s] + ZHI[b] for s, b in c.pillars)
