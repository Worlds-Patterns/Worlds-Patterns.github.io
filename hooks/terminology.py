"""Terminology Single Source of Truth hook (`data/terminology.yaml`).

Build-time responsibilities:
- Load `data/terminology.yaml` (preserving `pinyin_tones`, semantic IDs, and `legacy_aliases`).
- Expand `<!-- 术语表 -->` into the bilingual Glossary & Pronunciation Guide (`docs/concepts/glossary*.md`).
- Expand `<!-- 术语卡:id1,id2,... -->` into restrained first-appearance term cards.
- On English pages (`lang == "en"`), wrap unambiguous domain concepts and Pinyin+Hanzi symbolic entities
  in `<span class="wp-term" tabindex="0" data-term="...">` for hover/click pronunciation and definitions.
- Export `site/assets/data/terminology.json` for client popovers and external structured ingestion.
"""

from __future__ import annotations

import html
import json
import os
import re
from html.parser import HTMLParser

import yaml

DATA: dict = {}
TERMS: list[dict] = []
BY_ID: dict[str, dict] = {}
TERM_RE: re.Pattern | None = None
ALIAS_MATCHERS: list[tuple[re.Pattern, str]] = []

VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
SKIP_TAGS = {"h1", "h2", "h3", "h4", "h5", "h6", "a", "code", "pre", "script", "style", "svg", "button", "label", "textarea", "select", "option"}
SKIP_CLASSES = {
    "arithmatex", "katex", "wp-term", "wp-pron", "wp-term-cards", "wp-term-card",
    "wp-glossary", "wp-wx-legend", "ml-grid", "ml-luck", "ml-orig", "wp-nc-pl",
    "fc-pillars", "jy-face", "jy-roster", "jy-table", "rv-h", "xp", "sc-trad",
    "yuanwen", "wp-quote", "wp-hero-lang", "anno-head", "anno-foot", "wp-collation",
}

_RE_PHON_BRACKET = re.compile(r"\s*`?\[[a-z]+(?:-[a-z]+)*\]`?")
_RE_PAREN_PURE_CJK = re.compile(
    r"\s*[\(（]\s*[`“”‘’\"'「」《》]*[\u4e00-\u9fff][\u4e00-\u9fff、，。；：！？·“”‘’\"'「」《》—–/\s`]*[\)）]"
)
_RE_PAREN_LEAD_CJK = re.compile(
    r"([\(（])\s*`?[\u4e00-\u9fff][\u4e00-\u9fff、，。；：·“”‘’「」《》/\s]*`?\s*(?:[,;:/]|—|–)\s*"
)
_RE_PAREN_TRAIL_CJK = re.compile(
    r"(?:[,;:]\s*|\s*/\s*|(?<=[”\"'’])\s+)`?[“\"'「《]?[\u4e00-\u9fff][\u4e00-\u9fff、，。；：！？·“”‘’「」《》—–\s?]*`?(?=[”\"'’」》]*[\)）])"
)
_RE_SLASH_CJK_GLOSS = re.compile(
    r"(?<=[A-Za-z0-9”\"'’])\s*/\s*`?[“\"'「《]?[\u4e00-\u9fff][\u4e00-\u9fff、，。；：！？·“”‘’「」《》—–\s?]*`?(?=[”\"'’」》\s]*(?:[\)）,;:.!?]|$))"
)
_RE_COMMA_MID_CJK = re.compile(
    r",\s*`?[“\"'「《]?[\u4e00-\u9fff][\u4e00-\u9fff、，。；：！？·“”‘’「」《》—–\s]{0,24}`?(?=\s*[,;\)）])"
)
_RE_AFTER_LATIN_CJK = re.compile(
    r"([A-Za-z][A-Za-z0-9–—'’*-]*|[A-Za-z][A-Za-z0-9–—'’*.,;:!?-]*[”\"'’])\s*(?:·\s*)?[\u4e00-\u9fff]{1,12}(?![A-Za-z\u4e00-\u9fff])"
)


def clean_en_text(text: str, strip_phonetics: bool = False) -> str:
    """Strip inline Hanzi glosses (and optionally bracketed phonetics) from English prose."""
    if not text:
        return text
    s = text
    if strip_phonetics:
        s = _RE_PHON_BRACKET.sub("", s)
    s = _RE_PAREN_PURE_CJK.sub("", s)
    s = _RE_PAREN_LEAD_CJK.sub(r"\1", s)
    s = _RE_PAREN_TRAIL_CJK.sub("", s)
    s = _RE_SLASH_CJK_GLOSS.sub("", s)
    s = _RE_COMMA_MID_CJK.sub("", s)
    s = _RE_AFTER_LATIN_CJK.sub(r"\1", s)
    s = re.sub(r"[ \t]{2,}", " ", s)
    return s


def _lang(config) -> str:
    lang = str(config["theme"]["language"] or "zh")
    return "en" if lang.startswith("en") else "zh"


def _load(docs_dir: str):
    global DATA, TERMS, BY_ID, TERM_RE, ALIAS_MATCHERS
    root = os.path.dirname(os.path.abspath(docs_dir))
    path = os.path.join(root, "data", "terminology.yaml")
    if not os.path.isfile(path):
        DATA, TERMS, BY_ID, TERM_RE, ALIAS_MATCHERS = {}, [], {}, None, []
        return
    with open(path, encoding="utf-8") as f:
        DATA = yaml.safe_load(f) or {}
    TERMS = list(DATA.get("terms") or [])
    BY_ID = {t["id"]: t for t in TERMS if "id" in t}

    # Build unambiguous matchers for English text auto-linking.
    # Order matters: longer/specific patterns first.
    specs: list[tuple[str, str]] = [
        # System names
        (r"the ten roles|Ten Roles|shishen\s+十神", "system.ten_roles"),
        (r"Yin and Yang\s+阴阳|Yinyang(?:\s+阴阳)?", "system.yinyang"),
        (r"Bagua(?:\s+八卦)?", "system.bagua"),
        (r"Wuxing(?:\s+五行)?", "system.wuxing"),
        (r"Tiangan(?:\s+天干)?", "system.tiangan"),
        (r"Dizhi(?:\s+地支)?", "system.dizhi"),
        (r"Ganzhi(?:\s+干支)?", "system.ganzhi"),
        (r"Bazi\s+八字|\bBazi\b", "system.bazi"),
        # Polarities (explicit Pinyin + Hanzi only)
        (r"yang\s+阳", "polarity.yang"),
        (r"yin\s+阴", "polarity.yin"),
        # Five Phases (explicit Pinyin + Hanzi only)
        (r"Mu\s+木", "phase.mu"),
        (r"Huo\s+火", "phase.huo"),
        (r"Tu\s+土", "phase.tu"),
        (r"Jin\s+金", "phase.jin"),
        (r"Shui\s+水", "phase.shui"),
        # Ten Stems (explicit Pinyin + Hanzi only)
        (r"Jia\s+甲", "stem.jia"),
        (r"Yi\s+乙", "stem.yi"),
        (r"Bing\s+丙", "stem.bing"),
        (r"Ding\s+丁", "stem.ding"),
        (r"Wu\s+戊", "stem.wu"),
        (r"Ji\s+己", "stem.ji"),
        (r"Geng\s+庚", "stem.geng"),
        (r"Xin\s+辛", "stem.xin"),
        (r"Ren\s+壬", "stem.ren"),
        (r"Gui\s+癸", "stem.gui"),
        # Twelve Branches (explicit Pinyin + Hanzi only)
        (r"Zi\s+子", "branch.zi"),
        (r"Chou\s+丑", "branch.chou"),
        (r"Yin\s+寅", "branch.yin"),
        (r"Mao\s+卯", "branch.mao"),
        (r"Chen\s+辰", "branch.chen"),
        (r"Si\s+巳", "branch.si"),
        (r"Wu\s+午", "branch.wu"),
        (r"Wei\s+未", "branch.wei"),
        (r"Shen\s+申", "branch.shen"),
        (r"You\s+酉", "branch.you"),
        (r"Xu\s+戌", "branch.xu"),
        (r"Hai\s+亥", "branch.hai"),
        # Trigrams (Li requires 离 to avoid matching Chinese surname Li)
        (r"Qian\s+乾|\bQian\b", "trigram.qian"),
        (r"Dui\s+兑|\bDui\b", "trigram.dui"),
        (r"Li\s+离", "trigram.li"),
        (r"Zhen\s+震|\bZhen\b", "trigram.zhen"),
        (r"Xun\s+巽|\bXun\b", "trigram.xun"),
        (r"Kan\s+坎|\bKan\b", "trigram.kan"),
        (r"Gen\s+艮|\bGen\b", "trigram.gen"),
        (r"Kun\s+坤|\bKun\b", "trigram.kun"),
        # Five role groups & ten roles
        (r"Bijie(?:\s+比劫)?", "group.bijie"),
        (r"Shishang(?:\s+食伤)?", "group.shishang"),
        (r"Caixing(?:\s+财星)?", "group.caixing"),
        (r"Guansha(?:\s+官杀)?", "group.guansha"),
        (r"Yinxiao(?:\s+印枭)?", "group.yinxiao"),
        (r"Bijian(?:\s+比肩)?", "role.bijian"),
        (r"Jiecai(?:\s+劫财)?", "role.jiecai"),
        (r"Shishen(?:\s+食神)?", "role.shishen"),
        (r"Shangguan(?:\s+伤官)?", "role.shangguan"),
        (r"Piancai(?:\s+偏财)?", "role.piancai"),
        (r"Zhengcai(?:\s+正财)?", "role.zhengcai"),
        (r"Qisha(?:\s+七杀)?", "role.qisha"),
        (r"Zhengguan(?:\s+正官)?", "role.zhengguan"),
        (r"Pianyin(?:\s+偏印)?", "role.pianyin"),
        (r"Xiaoshen(?:\s+枭神)?", "role.xiaoshen"),
        (r"Zhengyin(?:\s+正印)?", "role.zhengyin"),
        # Open-definition & chart-reading concepts
        (r"Yongshen(?:\s+用神)?", "concept.yongshen"),
        (r"Gongshen(?:\s+功神)?", "concept.gongshen"),
        (r"Xishen(?:\s+喜神)?", "concept.xishen"),
        (r"Jishen(?:\s+忌神)?", "concept.jishen"),
        (r"Xianshen(?:\s+闲神)?", "concept.xianshen"),
        (r"Tiaohou(?:\s+调候)?", "concept.tiaohou"),
        (r"Tongguan(?:\s+通关)?", "concept.tongguan"),
        (r"Zuogong(?:\s+做功)?", "concept.zuogong"),
        (r"Lu\s+禄", "concept.lu"),
        (r"Yangren(?:\s+羊刃)?", "concept.yangren"),
        (r"Dayun(?:\s+大运)?", "concept.dayun"),
        (r"Liunian(?:\s+流年)?", "concept.liunian"),
        (r"Rizhu(?:\s+日主)?", "concept.rizhu"),
        (r"Canggan(?:\s+藏干)?", "concept.canggan"),
        (r"Tonggen(?:\s+通根)?", "concept.tonggen"),
        (r"Tougan(?:\s+透干)?", "concept.tougan"),
        (r"Yueling(?:\s+月令)?", "concept.yueling"),
        (r"Geju(?:\s+格局)?", "concept.geju"),
        (r"Congge(?:\s+从格)?", "concept.congge"),
        (r"Huage(?:\s+化格)?", "concept.huage"),
        (r"Zhuanwang(?:\s+专旺)?", "concept.zhuanwang"),
    ]
    ALIAS_MATCHERS = []
    parts = []
    for k, (pat, tid) in enumerate(specs):
        if tid in BY_ID:
            gname = f"T{k}"
            parts.append(f"(?P<{gname}>{pat})")
            ALIAS_MATCHERS.append((gname, tid))
    if parts:
        TERM_RE = re.compile(r"(?<![A-Za-z])(?:" + "|".join(parts) + r")(?![A-Za-z])")
    else:
        TERM_RE = None


def on_pre_build(config, **kw):
    _load(config["docs_dir"])


def _pron_html(term: dict) -> str:
    p = term.get("pronunciation_en") or ""
    if not p:
        return ""
    note = term.get("pronunciation_note_en")
    extra = f' <span class="wp-pron-note">({html.escape(note)})</span>' if note else ""
    return f'<code class="wp-pron">[{html.escape(p)}]</code>{extra}'


def _speak_btn(hanzi: str) -> str:
    return (
        f'<button type="button" class="wp-speak" data-speak="{html.escape(hanzi)}" '
        f'title="Listen in Mandarin" aria-label="Pronounce {html.escape(hanzi)}">🔊</button>'
    )


def _render_termcards(ids_str: str, lang: str) -> str:
    ids = [x.strip() for x in ids_str.split(",") if x.strip()]
    cards = []
    for tid in ids:
        t = BY_ID.get(tid)
        if not t:
            raise SystemExit(f"[terminology: unknown-id] 术语卡引用了不存在的术语 ID: {tid!r}")
        title = html.escape(t["display_en"] if lang == "en" else t["hanzi"])
        if lang == "zh" and t.get("pinyin_tones"):
            pron = f'<code class="wp-pron">{html.escape(t["pinyin_tones"])}</code>'
        else:
            pron = _pron_html(t)
        defn = html.escape(t["definition_en"] if lang == "en" else t["definition_zh"])
        open_badge = (
            f'<span class="wp-tc-open">{"Open definition across texts" if lang == "en" else "开放定义 · 依文献而异"}</span>'
            if t.get("open_definition") else ""
        )
        subs_html = ""
        if t.get("sub_roles"):
            sub_items = []
            for sid in t["sub_roles"]:
                st = BY_ID.get(sid)
                if not st:
                    continue
                rel = (st.get("structure") or {}).get("polarity_relation", "")
                if lang == "en":
                    rel_lbl = "Same polarity" if rel == "same" else ("Opposite polarity" if rel == "opposite" else "")
                else:
                    rel_lbl = "同阴阳" if rel == "same" else ("异阴阳" if rel == "opposite" else "")
                sub_title = html.escape(st["display_en"] if lang == "en" else st["hanzi"])
                sub_pron = _pron_html(st) if lang == "en" else f'<code class="wp-pron">{html.escape(st.get("pinyin_tones", ""))}</code>'
                sub_items.append(
                    f'<span class="wp-tc-sub"><b>{sub_title}</b> {sub_pron} <em>{html.escape(rel_lbl)}</em></span>'
                )
            sub_lab = "Two roles" if lang == "en" else "所含两神"
            subs_html = f'<div class="wp-tc-subs"><span class="wp-tc-sub-lab">{sub_lab}</span>{"".join(sub_items)}</div>'
        cards.append(
            f'<div class="wp-term-card" id="tc-{html.escape(tid.replace(".", "-"))}">'
            f'<div class="wp-tc-head"><b>{title}</b>{pron}{_speak_btn(t["hanzi"])}{open_badge}</div>'
            f'<div class="wp-tc-def">{defn}</div>'
            f'{subs_html}'
            f'</div>'
        )
    return f'<div class="wp-term-cards">{"".join(cards)}</div>'


def _glossary_section(title: str, sub: str, rows: list[dict], lang: str, show_aliases: bool = True) -> str:
    e = html.escape
    if lang == "en":
        hdr = "<th>Term</th><th>Approximate Pronunciation</th><th>Structure &amp; Meaning</th>" + ("<th>Earlier Translations (Ref.)</th>" if show_aliases else "")
    else:
        hdr = "<th>汉字 / 繁</th><th>拼音（英文主名）</th><th>近似美式注音</th><th>结构与说明</th>"
    trs = []
    for t in rows:
        anc = e(t["id"].replace(".", "-"))
        tid_attr = e(t["id"])
        st = t.get("structure") or {}
        coord_bits = []
        if st.get("epistemic_type"):
            coord_bits.append(f'Type {st["epistemic_type"]}')
        if "phase_offset" in st:
            off = st["phase_offset"]
            pol = st.get("polarity_relation", "")
            coord_bits.append(f'Δ = +{off}' + (f' ({pol})' if pol else ''))
        if st.get("formula"):
            coord_bits.append(st["formula"])
        if st.get("bits"):
            coord_bits.append(f'bits {st["bits"]}')
        coord = f'<span class="wp-gl-coord">{e(" · ".join(coord_bits))}</span> ' if coord_bits else ""
        open_tag = (
            f'<span class="wp-tc-open">{"Open definition" if lang == "en" else "开放定义"}</span> '
            if t.get("open_definition") else ""
        )
        if lang == "en":
            pron = _pron_html(t) or "—"
            defn = e(t["definition_en"])
            aliases = ", ".join(t.get("legacy_aliases") or []) or "—"
            name_cell = f'<b>{e(t["display_en"])}</b> {_speak_btn(t["hanzi"])}'
            al_cell = f'<td class="wp-gl-al">{e(aliases)}</td>' if show_aliases else ""
            trs.append(
                f'<tr id="{anc}" data-term-id="{tid_attr}"><td>{name_cell}</td><td>{pron}</td>'
                f'<td>{coord}{open_tag}{defn}</td>{al_cell}</tr>'
            )
        else:
            trad = f' / {e(t["traditional_hanzi"])}' if t.get("traditional_hanzi") != t.get("hanzi") else ""
            han = f'<b>{e(t["hanzi"])}</b>{trad} {_speak_btn(t["hanzi"])}'
            py = f'{e(t["pinyin_tones"])}<br><small>{e(t["display_en"])}</small>'
            pron = _pron_html(t) or "—"
            defn = e(t["definition_zh"])
            trs.append(
                f'<tr id="{anc}" data-term-id="{tid_attr}"><td>{han}</td><td>{py}</td><td>{pron}</td><td>{coord}{open_tag}{defn}</td></tr>'
            )
    return (
        f'<section class="wp-gl-sec"><h2>{e(title)}</h2><p class="wp-gl-sub">{e(sub)}</p>'
        f'<div class="wp-gl-wrap"><table class="wp-gl-tbl"><thead><tr>{hdr}</tr></thead>'
        f'<tbody>{"".join(trs)}</tbody></table></div></section>'
    )


def _render_glossary(lang: str) -> str:
    groups = [
        (
            "1. Core Systems, Polarities & Five Phases" if lang == "en" else "一、总纲、阴阳与五行",
            "Always paired with the Chinese character in structural diagrams (e.g., Mu 木, Huo 火, yang 阳, yin 阴) so single syllables stay unmistakable."
            if lang == "en" else "符号实体在英文中采用「拼音＋汉字」写法（如 Mu 木、Wu 戊、Wu 午），避免同音字混淆与失真意译。",
            [t for t in TERMS if t["category"] == "symbolic_entity" and (t["id"].startswith("system.") or t["id"].startswith("polarity.") or t["id"].startswith("phase."))],
        ),
        (
            "2. Heavenly Stems (Tiangan 天干) & Earthly Branches (Dizhi 地支)" if lang == "en" else "二、十天干与十二地支",
            "Each stem and branch pairs its Pinyin name with its Chinese character so homophones like Wu 戊 and Wu 午 or Yin 寅 and yin 阴 stay clearly separated."
            if lang == "en" else "天干与地支在英文中统一保留拼音与汉字，消除 Wu 戊 / Wu 午、Yin 寅 / yin 阴 等同音歧义。",
            [t for t in TERMS if t["id"].startswith("stem.") or t["id"].startswith("branch.")],
        ),
        (
            "3. Eight Trigrams (Bagua 八卦)" if lang == "en" else "三、八卦",
            "Trigrams index the 8 vertices of the 3D Boolean cube {0,1}³ (read from the bottom line up)."
            if lang == "en" else "八卦对应三维布尔立方体 {0,1}³ 的 8 个顶点（自下而上三爻）。",
            [t for t in TERMS if t["id"].startswith("trigram.")],
        ),
        (
            "4. Domain Concepts · The Ten Roles" if lang == "en" else "四、领域概念：十神五组与细分名目",
            "Collectively called 'the ten roles' (shishen 十神 [shir-shuhn]). Individual role names stay untranslated Pinyin; Shishen 食神 keeps the character when distinguishing the specific Δ = +1 same-polarity role. Earlier English translations in the right column are listed only for reference when reading other works."
            if lang == "en" else "「十神」整体在英文中称作 the ten roles；具体单神留拼音正文，其中「食神」记作 Shishen 食神以与总称区分。旧英文译名仅列作外部文献对照。",
            [t for t in TERMS if t["id"] == "system.ten_roles" or t["id"].startswith("group.") or t["id"].startswith("role.")],
        ),
        (
            "5. Domain Concepts · Chart-Reading & Open-Definition Terms" if lang == "en" else "五、领域概念：看盘方法与开放定义术语",
            "Terms marked Open definition vary across classical lineages (Ziping Zhenquan, Di Tian Sui, Qiongtong Baojian, Zuogong). Specific structural phrases in case reviews reflect individual readings rather than closed dictionary equivalents."
            if lang == "en" else "标有「开放定义」的术语在不同典籍与流派中定义各异；复盘文中的「枢纽」「功神」等表达均属于具体案例分析语境，而非排他性词典定义。",
            [t for t in TERMS if t["id"].startswith("concept.")],
        ),
        (
            "6. Structural Operations (English + Mathematical Notation)" if lang == "en" else "六、结构运算：英文动词与数学表达式",
            "Operations and group actions are written directly in English alongside exact modular arithmetic expressions."
            if lang == "en" else "生克、冲合、三合等关系算子在英文中使用自然英语动词搭配精确模算术表达。",
            [t for t in TERMS if t["category"] == "structural_operation"],
        ),
    ]
    key_box = (
        '<div class="wp-gl-key">'
        '<b>Approximate American pronunciation:</b> Brackets <code>[...]</code> give plain American English approximations with no tone marks. '
        '<code>ir</code> (<code>[shir]</code>) marks retroflex <i>shi/zhi/ri</i>; '
        '<code>ee</code> (<code>[sheen]</code>, <code>[jeen]</code>, <code>[sheeng]</code>) marks a tense <i>i</i> sound (not short <i>sit</i>); '
        '<code>oo / oong</code> (<code>[yoong]</code>, <code>[toong]</code>) keeps the clean <i>u</i> glide; '
        '<code>ts / dz</code> (<code>[tsigh]</code>, <code>[dzuh]</code>) distinguishes <i>c / z</i>; '
        '<code>yoo / ween / ywin</code> with <i>(approx., rounded lips)</i> marks Mandarin <i>ü</i> vowels in <i>Xu 戌</i>, <i>Xun 巽</i>, and <i>Dayun 大运</i>.'
        '</div>'
        if lang == "en" else
        '<div class="wp-gl-key">'
        '<b>近似美式注音说明：</b>全站英文面向英语母语读者，方括号 <code>[...]</code> 用美式直觉拼读近似标音、省略声调符号：'
        '用 <code>r</code> 区分卷舌音（<code>十/食 [shir]</code>、<code>支 [jir]</code>）；'
        '用 <code>ee</code> 固定长音 <i>i</i>（<code>五行 [woo-sheeng]</code>、<code>财星 [tsigh-sheeng]</code>、<code>辛 [sheen]</code>）；'
        '用 <code>oong</code> 区分合口洪音（<code>用神 [yoong-shuhn]</code>、<code>功神 [goong-shuhn]</code>、<code>通关 [toong-gwahn]</code>）；'
        '并在 <code>巽 [shween]</code>、<code>戌 [shyoo]</code>、<code>大运 [dah-ywin]</code> 等含撮口音词条后附注圆唇提示。底层术语库设计见页末<a href="#technical-reference">技术说明</a>。'
        '</div>'
    )
    secs = "".join(_glossary_section(t, s, rows, lang) for t, s, rows in groups if rows)
    return f'<div class="wp-glossary">{key_box}{secs}</div>'


class _TermAutoLinker(HTMLParser):
    """Wrap unambiguous terminology mentions in English HTML text nodes."""

    def __init__(self, strip_hanzi: bool = False):
        super().__init__(convert_charrefs=False)
        self.strip_hanzi = strip_hanzi
        self.out: list[str] = []
        self.stack: list[tuple[str, bool]] = []

    def _skipping(self) -> bool:
        return bool(self.stack) and self.stack[-1][1]

    def handle_starttag(self, tag, attrs):
        raw = self.get_starttag_text()
        cls = set((dict(attrs).get("class") or "").split())
        if tag not in VOID:
            skip = self._skipping() or tag in SKIP_TAGS or bool(cls & SKIP_CLASSES)
            self.stack.append((tag, skip))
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
        if self._skipping() or not TERM_RE or not data.strip():
            self.out.append(data)
            return

        def repl(m: re.Match) -> str:
            matched = m.group(0)
            disp = re.sub(r"\s*[\u4e00-\u9fff]+", "", matched).strip() or matched if self.strip_hanzi else matched
            for gname, tid in ALIAS_MATCHERS:
                if m.group(gname) is not None:
                    return f'<span class="wp-term" tabindex="0" data-term="{tid}">{disp}</span>'
            return disp

        self.out.append(TERM_RE.sub(repl, data))

    def handle_entityref(self, name):
        self.out.append(f"&{name};")

    def handle_charref(self, name):
        self.out.append(f"&#{name};")

    def handle_comment(self, data):
        self.out.append(f"<!--{data}-->")


def _autolink_terms(html_text: str, strip_hanzi: bool = False) -> str:
    if not TERM_RE:
        return html_text
    p = _TermAutoLinker(strip_hanzi=strip_hanzi)
    p.feed(html_text)
    p.close()
    return "".join(p.out)


_PRESERVE_TAGS = {"script", "style", "svg", "pre", "textarea", "select", "option"}
_PRESERVE_CLASSES = {
    "arithmatex", "katex", "wp-term-cards", "wp-term-card", "wp-glossary",
    "wp-wx-legend", "ml-grid", "ml-orig", "wp-nc-pl", "fc-pillars",
    "jy-face", "jy-roster", "jy-table", "xp", "sc-trad", "yuanwen",
    "wp-quote", "wp-hero-lang", "wp-collation",
}
_INLINE_TAGS = {"em", "i", "b", "strong", "span", "code", "a", "u", "small", "sub", "sup"}
_RE_LEAD_CJK_FOLLOW = re.compile(r'^([”"\'’]*)\s*(?:·\s*)?[\u4e00-\u9fff]{1,12}(?![A-Za-z\u4e00-\u9fff])')
_RE_CODE_PHON_HTML = re.compile(r"\s*<code>\[[a-z]+(?:-[a-z]+)*\]</code>")
_RE_XTAG_CODE_PAREN = re.compile(r"\s*[\(（]\s*<code>[\u4e00-\u9fff、，。；：·/\s]+</code>\s*[\)）]")
_RE_XTAG_CODE_LEAD = re.compile(r"([\(（])\s*<code>[\u4e00-\u9fff、，。；：·/\s]+</code>\s*(?:[,;:/]|—|–)\s*")


class _EnglishProseCleaner(HTMLParser):
    """Strip inline Chinese glosses from compiled English HTML while keeping charts & reference blocks intact."""

    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.out: list[str] = []
        self.stack: list[tuple[str, bool]] = []
        self.prev_ended_latin = False

    def _skipping(self) -> bool:
        return bool(self.stack) and self.stack[-1][1]

    def handle_starttag(self, tag, attrs):
        raw = self.get_starttag_text()
        cls = set((dict(attrs).get("class") or "").split())
        if tag not in VOID:
            skip = self._skipping() or tag in _PRESERVE_TAGS or bool(cls & _PRESERVE_CLASSES)
            self.stack.append((tag, skip))
        if tag not in _INLINE_TAGS:
            self.prev_ended_latin = False
        self.out.append(raw)

    def handle_startendtag(self, tag, attrs):
        if tag not in _INLINE_TAGS:
            self.prev_ended_latin = False
        self.out.append(self.get_starttag_text())

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                del self.stack[i:]
                break
        if tag not in _INLINE_TAGS:
            self.prev_ended_latin = False
        self.out.append(f"</{tag}>")

    def handle_data(self, data):
        if self._skipping():
            self.out.append(data)
            return
        s = data
        if self.prev_ended_latin:
            s = _RE_LEAD_CJK_FOLLOW.sub(r"\1", s)
        s = clean_en_text(s, strip_phonetics=False)
        if s.strip():
            self.prev_ended_latin = bool(re.search(r"[A-Za-z0-9\"'’”*]$", s.rstrip()))
        self.out.append(s)

    def handle_entityref(self, name):
        self.out.append(f"&{name};")

    def handle_charref(self, name):
        self.out.append(f"&#{name};")

    def handle_comment(self, data):
        self.out.append(f"<!--{data}-->")


def _clean_en_html(html_text: str, strip_review_phonetics: bool = False) -> str:
    if strip_review_phonetics:
        html_text = _RE_CODE_PHON_HTML.sub("", html_text)
    html_text = _RE_XTAG_CODE_PAREN.sub("", html_text)
    html_text = _RE_XTAG_CODE_LEAD.sub(r"\1", html_text)
    p = _EnglishProseCleaner()
    p.feed(html_text)
    p.close()
    return "".join(p.out)


def on_page_markdown(markdown, page, config, files, **kw):
    if "<!-- 术语表 -->" in markdown:
        markdown = markdown.replace("<!-- 术语表 -->", '<div data-wp-glossary="1"></div>')
    for ids_str in set(re.findall(r"<!-- 术语卡:([^>\n]+?) -->", markdown)):
        markdown = markdown.replace(f"<!-- 术语卡:{ids_str} -->", f'<div data-wp-termcards="{html.escape(ids_str)}"></div>')
    return markdown


def on_page_content(html_text, page, config, files, **kw):
    lang = _lang(config)
    if '<div data-wp-glossary="1"></div>' in html_text:
        html_text = html_text.replace('<div data-wp-glossary="1"></div>', _render_glossary(lang))
    for raw_ids in set(re.findall(r'<div data-wp-termcards="([^"]+)"></div>', html_text)):
        ids_clean = html.unescape(raw_ids)
        html_text = html_text.replace(f'<div data-wp-termcards="{raw_ids}"></div>', _render_termcards(ids_clean, lang))
    if lang == "en":
        src_uri = getattr(getattr(page, "file", None), "src_uri", "") or ""
        is_meta_doc = src_uri in (
            "concepts/glossary.en.md", "concepts/glossary.md",
            "guide/index.en.md", "guide/index.md",
            "method.en.md", "method.md",
        )
        is_fupan_review = src_uri.startswith("ditiansui/fupan/") and not src_uri.endswith(("index.md", "index.en.md"))
        html_text = _autolink_terms(html_text, strip_hanzi=(not is_meta_doc))
        if not is_meta_doc:
            html_text = _clean_en_html(html_text, strip_review_phonetics=is_fupan_review)
            if getattr(page, "title", None):
                page.title = clean_en_text(str(page.title))
    return html_text


def on_post_build(config, **kw):
    out = os.path.join(config["site_dir"], "assets", "data")
    if os.path.basename(os.path.normpath(config["site_dir"])) == "en":
        out = os.path.join(os.path.dirname(os.path.normpath(config["site_dir"])), "assets", "data")
    os.makedirs(out, exist_ok=True)
    payload = {
        "version": DATA.get("version", 1),
        "policy": DATA.get("policy", {}),
        "terms": TERMS,
    }
    with open(os.path.join(out, "terminology.json"), "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, separators=(",", ":"))
