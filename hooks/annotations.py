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

import hashlib
import html
import json
import logging
import os
import posixpath
import re
import sys
import textwrap
from dataclasses import dataclass, field
from html.parser import HTMLParser

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from t2s import t2s
from terminology import clean_en_text  # noqa: E402
import xipan  # noqa: E402

logger = logging.getLogger("mkdocs")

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
        "题": "rtitle", "title": "rtitle", "来源": "source", "source": "source",
        "篇": "chapter", "chapter": "chapter",
        "相关命例": "related_charts", "related_charts": "related_charts", "related": "related_charts",
        "结构标签": "structure_tags", "structure_tags": "structure_tags", "tags": "structure_tags"}

LABELS = {
    "zh": {"concepts": "概念", "cite": "引用本条", "copied": "已复制引用", "history": "修订历史",
           "id": "编号", "where": "所在", "kind": "类型", "date": "日期", "excerpt": "摘要",
           "none": "暂无批注。", "example": "示例，待重写", "mine_badge": "✍️ 我的批注",
           "sec_notes": "随文与命例批注", "sec_reviews": "命例复盘",
           "featured_more": "读批注 →", "featured_review": "读复盘 →", "featured_book": "原批",
           "passage_src": "原文", "search_ph": "搜编号、人物、原批、关键词、四柱…",
           "all_kinds": "全部", "all_chaps": "全部篇目",
           "count_all": "共 {n} 条批注", "count_hit": "{k} / {n} 条", "empty_hit": "没有匹配的批注。",
           "related": "相关命例", "tags": "结构标签"},
    "en": {"concepts": "Concepts", "cite": "Cite", "copied": "Citation copied", "history": "History",
           "id": "ID", "where": "Location", "kind": "Kind", "date": "Date", "excerpt": "Excerpt",
           "none": "No annotations yet.", "example": "Example; to be replaced", "mine_badge": "✍️ My note",
           "sec_notes": "Passage & chart notes", "sec_reviews": "Case reviews",
           "featured_more": "Read note →", "featured_review": "Read review →", "featured_book": "Book",
           "passage_src": "Passage", "search_ph": "Search ID, person, quote, takeaway, pillars…",
           "all_kinds": "All", "all_chaps": "All chapters",
           "count_all": "{n} notes", "count_hit": "{k} / {n} notes", "empty_hit": "No matching notes.",
           "related": "Related", "tags": "Structure"},
}

KIND_EN = {"结构": "Structure", "考证": "Textual note", "释义": "Explanation", "批评": "Critique",
           "比较": "Comparison", "疑问": "Open question", "复盘": "Case review", "批注": "Note",
           "随文批注": "Passage note", "命例批注": "Chart note"}

# 复盘：我对一个命例的六段式分析
REVIEW_SECTIONS = ["原批判断逻辑", "八字原局核心做功方式", "功用神判断", "各步大运喜忌判断", "总体八字评价", "特别标出"]
REVIEW_EN = [
    "The book's reasoning",
    "How the natal chart works",
    "Key pivots (Gongshen & Yongshen)",
    "Ten-year cycles (Dayun)",
    "Overall assessment",
    "Key takeaway",
]
REVIEW_SPLIT = re.compile(r"^[ \t]*(?:#+[ \t]*)?(?:\*\*)?([1-6])[.、．)）]?[ \t]*(" + "|".join(REVIEW_SECTIONS)
                          + r")[ \t]*[:：]?[ \t]*(?:\*\*)?[ \t]*[:：]?[ \t]*", re.M)


def _normalize_review_md(text: str) -> str:
    """Fix 1-3 space list indents and insert blank lines before un-separated lists."""
    text = re.sub(r"(?m)^ {1,3}(?=\S)", "    ", text)
    lines = text.split("\n")
    out: list[str] = []
    in_list = False
    in_fence = False
    for ln in lines:
        if ln.strip().startswith("```"):
            in_fence = not in_fence
            out.append(ln)
            continue
        if in_fence:
            out.append(ln)
            continue
        if not ln.strip():
            in_list = False
            out.append(ln)
            continue
        is_top_item = bool(re.match(r"^(?:[-*+] |\d+\. )", ln))
        is_indented = ln.startswith("    ") or ln.startswith("\t")
        if is_top_item:
            if out and out[-1].strip() and not in_list:
                out.append("")
            in_list = True
            out.append(ln)
        elif is_indented and in_list:
            out.append(ln)
        else:
            in_list = False
            out.append(ln)
    return "\n".join(out)


def _review_body(body: str, lang: str, anchor_prefix: str = "") -> str:
    """Split a 复盘 note into its six numbered sections; 特别标出 is highlighted."""
    body = re.sub(r"`?(DTS·\d\d·\d\d)`?", lambda m: _human_chart_ref(m.group(1), lang, include_chap=True), body)
    parts = REVIEW_SPLIT.split(body)
    if len(parts) < 4:
        return _normalize_review_md(body)
    out = [f'<div class="rv-preamble" markdown>\n\n{_normalize_review_md(parts[0].strip())}\n\n</div>'] if parts[0].strip() else []
    for i in range(1, len(parts), 3):
        name, text = parts[i + 1], _normalize_review_md(textwrap.dedent(parts[i + 2].strip("\n")).strip())
        k = REVIEW_SECTIONS.index(name)
        head = name if lang == "zh" else REVIEW_EN[k]
        cls = "rv-sec rv-flag" if name == "特别标出" else "rv-sec"
        sec_id = f' id="{anchor_prefix}-s{k + 1}"' if anchor_prefix else ""
        out.append(f'<div class="{cls}"{sec_id} markdown>\n<div class="rv-h"><span>{k + 1}</span>{head}</div>\n\n{text}\n</div>')
    return "\n\n".join(out)


@dataclass
class Note:
    id: str
    meta: dict
    body: str
    src: str            # docs-relative path of the default-language source, e.g. ditiansui/tongshen/01-tiandao.md
    title: str
    concepts: list = field(default_factory=list)
    history_path: str = ""
    snippet: str = ""
    sidecar: bool = False
    related_charts: list = field(default_factory=list)
    structure_tags: list = field(default_factory=list)
    own_snippet: bool = False

    @property
    def anchor(self) -> str:
        return re.sub(r"[^0-9a-z]+", "-", self.id.lower().replace("·", "-")).strip("-")


NOTES: dict[str, dict[str, Note]] = {"zh": {}, "en": {}}
NOTE_LOC: dict[str, dict[str, str]] = {"zh": {}, "en": {}}
FUPAN_CARDS: dict[str, dict] = {}
FUPAN_CARDS_EN: dict[str, dict] = {}
NAV_EN: dict[str, str] = {}
VERIFIED_REVIEWS: set[str] = set()
SYNC_STATUS: dict[str, list[str]] = {"missing_en": [], "related_unmatched": []}

FEATURED_REVIEWS = ["DTS·04·01", "DTS·08·09", "DTS·06·01", "DTS·08·08", "DTS·05·01", "DTS·12·04"]
FEATURED_CHARTS = FEATURED_REVIEWS[:4]
FEATURED_EN = {
    "DTS·04·01": {
        "who": "The Qianlong Emperor",
        "book": "All eight directions submit; Shui 水 and Huo 火 in balance",
        "title": "Why do the same four clashes produce a great ruler here?",
        "point": "In another four-clash chart, the clashes wreck what matters. Here, every clash intercepts a threatening force: Shui 水 checks Huo 火 (Zi 子–Wu 午), and Jin 金 cuts Mu 木 fuel (You 酉–Mao 卯).",
    },
    "DTS·05·01": {
        "who": "A Hanlin official at the capital",
        "book": "Exam degrees one after another; ample savings from office",
        "title": "Besides open restraint, the branches transform secretly below",
        "point": "The commentary stresses the stems—Huo 火 checking Jin 金, Shui 水 generating Mu 木. My review adds the hidden Shen 申–Chen 辰 arch: Chen 辰 turns Qisha into nourishing Shui 水.",
    },
    "DTS·08·09": {
        "who": "Top palace-exam graduate",
        "book": "First place in the realm in the Zi 子 Dayun and Chen 辰 Liunian",
        "title": "Huo 火 does not save the chart from Jin 金—here, Huo 火 is the illness",
        "point": "Using Huo 火 to fight Jin 金 drains weak Jia 甲 from below while Jin 金 strikes from above. When Zi 子 breaks the Huo 火 triad and Chen 辰 guides Jin 金 toward Shui 水, the spring releases.",
    },
    "DTS·09·09": {
        "who": "A scholar passing two exams in one year",
        "book": "Swapped one character to Shen 申; still warns of Ren-Xu 壬戌 Dayun",
        "title": "What one changed branch fixes—and the limit of the whole chart",
        "point": "Swapping Xu 戌 for Shen 申 gives four Wu 戊 stems a Shishen 食神 outlet into Jin 金 and feeds Zi 子 Shui 水—yet Ren still warns of Bijie seizing Caixing in Ren-Xu 壬戌.",
    },
}

FEATURED_PAIRS: list[dict] = []
DUIZHAO_PAIRS: list[dict] = []
DUIZHAO_GROUPS: list[dict] = []
DUIZHAO_SUMMARIES: dict[str, dict] = {}
DUIZHAO_VIRTUAL: dict[str, dict] = {}

_PAIR_CAT_ALIAS = {
    "hair": "hair",
    "毫厘千里": "hair",
    "差一点": "hair",
    "dayun": "dayun",
    "大运相反": "dayun",
    "similar": "similar",
    "相似": "similar",
    "结构相似": "similar",
}

_PAIR_CAT = {
    "hair": ("毫厘千里", "Hair's Breadth"),
    "dayun": ("原局相似 · 大运相反", "Opposite Dayun"),
    "similar": ("结构相似 · 枢纽迥异", "Similar Structure"),
}

_REL_TYPE_CAT = {
    "self_trio": "hair",
    "twins_same_pillar": "similar",
    "twins_adjacent_hour": "hair",
    "same_person_reused": "similar",
    "same_chart_divergent_story": "hair",
    "one_or_two_char_flip": "hair",
    "eight_char_anagram": "hair",
    "opposite_dayun": "dayun",
    "same_suiyun_contrast": "dayun",
    "multi_chart_group": "dayun",
    "doctrinal_contrast": "similar",
    "cross_chapter_near_match": "hair",
}

_SAID_EN = {
    "大同小异": "Book note: closely similar",
    "两造合观": "Book note: paired together",
    "与前造对照": "Book note: contrasted with preceding chart",
    "只换一时": "Book note: one birth hour apart",
}


def _said_en_label(said: str) -> str:
    if said in _SAID_EN:
        return _SAID_EN[said]
    m = re.match(r"只换一(.)字", said or "")
    if m:
        ch = m.group(1)
        py = dict(zip(GAN + ZHI, GAN_PY + ZHI_PY)).get(ch, "")
        return f"Book note: one character changed ({py})".strip()
    return f"Book note: {said}" if said else "Paired in the book"


def _infer_pair_cat(ca: Chart | None, cb: Chart | None, diff: list[bool]) -> str:
    if ca and cb and len(ca.pillars) == 4 and len(cb.pillars) == 4:
        valid_a = [x for x in ca.luck if isinstance(x, tuple) and len(x) == 2]
        valid_b = [x for x in cb.luck if isinstance(x, tuple) and len(x) == 2]
        if ca.day == cb.day and ca.month == cb.month and valid_a and valid_b:
            fwd_a = valid_a[0][0] == (ca.pillars[1][0] + 1) % 10
            fwd_b = valid_b[0][0] == (cb.pillars[1][0] + 1) % 10
            if fwd_a != fwd_b:
                return "dayun"
    if sum(diff) <= 2:
        return "hair"
    return "similar"


def _load_featured_pairs(docs: str):
    FEATURED_PAIRS.clear()
    DUIZHAO_PAIRS.clear()
    DUIZHAO_GROUPS.clear()
    DUIZHAO_SUMMARIES.clear()
    DUIZHAO_VIRTUAL.clear()
    import yaml
    abs_root = os.path.dirname(os.path.abspath(docs))
    dz = os.path.join(abs_root, "data", "duizhao.yml")
    if not os.path.isfile(dz):
        real_root = os.path.dirname(os.path.realpath(docs))
        alt_dz = os.path.join(real_root, "data", "duizhao.yml")
        if os.path.isfile(alt_dz):
            dz = alt_dz
    if os.path.isfile(dz):
        dz_data = yaml.safe_load(open(dz, encoding="utf-8")) or []
        if isinstance(dz_data, dict) and "groups" in dz_data:
            DUIZHAO_SUMMARIES.update(dz_data.get("book_summaries") or {})
            DUIZHAO_VIRTUAL.update(dz_data.get("virtual_charts") or {})
            for g in dz_data.get("groups") or []:
                if isinstance(g, dict) and g.get("charts"):
                    norm_charts = [
                        c if c in DUIZHAO_VIRTUAL else _normalize_chart_id(str(c))
                        for c in g["charts"]
                    ]
                    g_copy = dict(g, charts=norm_charts)
                    DUIZHAO_GROUPS.append(g_copy)
        elif isinstance(dz_data, list):
            for item in dz_data:
                if isinstance(item, dict) and item.get("a") and item.get("b"):
                    aid = _normalize_chart_id(str(item["a"]))
                    bid = _normalize_chart_id(str(item["b"]))
                    DUIZHAO_PAIRS.append({
                        "a": aid,
                        "b": bid,
                        "said": str(item.get("said") or "").strip(),
                    })
                    DUIZHAO_GROUPS.append({
                        "id": f"REL·LEGACY·{aid}·{bid}",
                        "charts": [aid, bid],
                        "said": str(item.get("said") or "").strip(),
                        "said_en": _said_en_label(str(item.get("said") or "").strip()),
                    })
    ann_dir = os.path.join(abs_root, "annotations")
    p = os.path.join(ann_dir, "pairs.yml")
    if not os.path.isfile(p):
        if os.path.isdir(ann_dir):
            return
        real_root = os.path.dirname(os.path.realpath(docs))
        alt = os.path.join(real_root, "annotations", "pairs.yml")
        if not os.path.isfile(alt):
            return
        p = alt
    raw = yaml.safe_load(open(p, encoding="utf-8")) or []
    for item in raw:
        if not isinstance(item, dict) or not item.get("a") or not item.get("b"):
            continue
        aid = _normalize_chart_id(str(item["a"]))
        bid = _normalize_chart_id(str(item["b"]))
        for cid in (aid, bid):
            if cid not in CHARTS["zh"]:
                raise SystemExit(f"[annotations: invalid-pair] annotations/pairs.yml references unknown chart '{cid}'")
        cat_raw = str(item.get("cat") or "").strip().lower()
        cat = _PAIR_CAT_ALIAS.get(cat_raw, "")
        ca, cb = CHARTS["zh"][aid], CHARTS["zh"][bid]
        fa = "".join(GAN[s] + ZHI[b] for s, b in ca.pillars) if len(ca.pillars) == 4 else ""
        fb = "".join(GAN[s] + ZHI[b] for s, b in cb.pillars) if len(cb.pillars) == 4 else ""
        diff = [fa[i] != fb[i] for i in range(8)] if len(fa) == 8 and len(fb) == 8 else [False] * 8
        if not cat:
            cat = _infer_pair_cat(ca, cb, diff)
        FEATURED_PAIRS.append({
            "a": aid,
            "b": bid,
            "cat": cat,
            "tag_zh": str(item.get("tag_zh") or item.get("tag") or "").strip(),
            "tag_en": str(item.get("tag_en") or "").strip(),
            "note_zh": str(item.get("note_zh") or item.get("note") or "").strip(),
            "note_en": str(item.get("note_en") or "").strip(),
        })


def _split_list(val: str) -> list[str]:
    out = []
    for tok in re.split(r"[,，、;；]", val or ""):
        t = tok.strip()
        if t and t not in ("……", "...", "—", "-"):
            out.append(t)
    return out


def _chart_norm_key(cid: str) -> tuple[str, ...]:
    parts = re.split(r"[·\-_/]+", cid.strip())
    return tuple(str(int(p)) if p.isdigit() else p.upper() for p in parts if p)


def _normalize_chart_id(raw: str) -> str:
    cand = raw.strip()
    if not cand:
        return ""
    dotted = re.sub(r"[-_]+", "·", cand)
    if dotted in CHARTS["zh"]:
        return dotted
    key = _chart_norm_key(cand)
    for existing in CHARTS["zh"]:
        if _chart_norm_key(existing) == key:
            return existing
    return dotted


def _load_verified_reviews(docs: str):
    VERIFIED_REVIEWS.clear()
    p = os.path.join(os.path.dirname(os.path.abspath(docs)), "annotations", "verified_reviews.yml")
    if not os.path.isfile(p):
        return
    import yaml
    with open(p, encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}
    VERIFIED_REVIEWS.update(str(x).strip() for x in (data.get("verified_author_reviews") or []) if str(x).strip())


def _provenance_layer(note: Note) -> str:
    if note.meta.get("status") in ("示例", "example"):
        return "example"
    src_tag = note.meta.get("source", "").strip().lower()
    if src_tag in ("补编", "ai", "ai_supplement", "draft", "supplementary"):
        if note.sidecar:
            raise SystemExit(
                f"[annotations: layer-violation] {note.history_path} ({note.id}): "
                "'annotations/' only stores personal annotations; keep supplementary/AI content separate"
            )
        return "supplementary_draft"
    if note.sidecar or src_tag in ("本人", "author", "mine", "user") or note.id in VERIFIED_REVIEWS:
        return "my_annotation"
    where = note.history_path or f"docs/{note.src}"
    raise SystemExit(
        f"[annotations: missing-provenance] {where} ({note.id}): "
        "inline annotation must explicitly declare '来源: 本人' (or be in annotations/verified_reviews.yml) or '来源: 补编'"
    )


def _is_mine(note: Note) -> bool:
    return _provenance_layer(note) == "my_annotation"


def _parse(text: str, src: str, title: str, history_path: str = "") -> list[Note]:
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
        if meta.get("chart"):
            meta["chart"] = _normalize_chart_id(meta["chart"])
        concepts = _split_list(meta.get("concepts", ""))
        related = [_normalize_chart_id(x) for x in _split_list(meta.get("related_charts", ""))]
        tags = _split_list(meta.get("structure_tags", ""))
        out.append(Note(
            nid, meta, body, src, title, concepts,
            history_path=history_path or f"docs/{src}",
            related_charts=related,
            structure_tags=tags,
        ))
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


_NAV_EN_OVERRIDES = {"震兑": "Zhen 震 and Dui 兑", "坎离": "Kan 坎 and Li 离"}


def _load_fupan_cards(docs: str):
    FUPAN_CARDS.clear()
    FUPAN_CARDS_EN.clear()
    NAV_EN.clear()
    root = os.path.dirname(os.path.abspath(docs))
    repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    import yaml
    p = os.path.join(root, "data", "fupan-cards.yml")
    if os.path.isfile(p):
        with open(p, encoding="utf-8") as f:
            FUPAN_CARDS.update(yaml.safe_load(f) or {})
    pe = os.path.join(root, "data", "fupan-cards.en.yml")
    if not os.path.isfile(pe):
        pe = os.path.join(repo_root, "data", "fupan-cards.en.yml")
    if os.path.isfile(pe):
        with open(pe, encoding="utf-8") as f:
            FUPAN_CARDS_EN.update(yaml.safe_load(f) or {})
    mk = os.path.join(root, "mkdocs.yml")
    if not os.path.isfile(mk):
        mk = os.path.join(repo_root, "mkdocs.yml")
    if os.path.isfile(mk):
        with open(mk, encoding="utf-8") as f:
            mk_data = yaml.load(f, Loader=yaml.BaseLoader) or {}
        for plug in mk_data.get("plugins") or []:
            if isinstance(plug, dict) and "i18n" in plug:
                for lang_cfg in (plug["i18n"] or {}).get("languages") or []:
                    if isinstance(lang_cfg, dict) and lang_cfg.get("locale") == "en":
                        NAV_EN.update(lang_cfg.get("nav_translations") or {})
    NAV_EN.update(_NAV_EN_OVERRIDES)


def _split_sidecar_sections(raw: str) -> list[tuple[str, str]]:
    """Mask fenced code blocks, strip HTML comments, and split on `## ` headings."""
    fences = []

    def _save(m):
        fences.append(m.group(0))
        return f"\x00FENCE{len(fences) - 1}\x00"

    masked = FENCE.sub(_save, raw)
    cleaned = re.sub(r"<!--.*?-->", "", masked, flags=re.S)
    parts = re.split(r"^## +(.+?)[ \t]*$", cleaned, flags=re.M)
    out = []
    for i in range(1, len(parts), 2):
        hdr = parts[i].strip()
        body = parts[i + 1]
        for idx, fc in enumerate(fences):
            body = body.replace(f"\x00FENCE{idx}\x00", fc)
        out.append((hdr, body))
    return out


def _resolve_chapter(docs: str, book: str, nid: str, chapter_hint: str = "") -> tuple[str, str]:
    """Resolve sidecar passage note target chapter under docs/<book>/."""
    book_dir = os.path.join(docs, book)
    if not os.path.isdir(book_dir):
        raise SystemExit(f"[annotations: invalid-anchor] annotations/{book}.md: unknown book directory docs/{book}/")
    candidates = []
    for root, _, names in os.walk(book_dir):
        for n in sorted(names):
            if not n.endswith(".md") or n.endswith(".en.md"):
                continue
            rel = os.path.relpath(os.path.join(root, n), docs).replace(os.sep, "/")
            if "/fupan/" in rel:
                continue
            candidates.append(rel)
    if chapter_hint:
        hint = chapter_hint.removesuffix(".md").strip("/")
        hits = [r for r in candidates if r[:-3] == hint or r[:-3] == f"{book}/{hint}" or os.path.basename(r)[:-3] == hint]
        if len(hits) != 1:
            raise SystemExit(f"[annotations: invalid-anchor] annotations/{book}.md ({nid}): chapter hint {chapter_hint!r} matched {hits}")
        target = hits[0]
    else:
        segs = nid.split("·")
        if len(segs) < 2:
            raise SystemExit(f"[annotations: invalid-anchor] annotations/{book}.md ({nid}): cannot infer chapter from ID; add '篇: ...'")
        seg = segs[1].split(".")[0]
        if seg in ("序", "导读", "index"):
            target = f"{book}/index.md"
            if target not in candidates:
                raise SystemExit(f"[annotations: invalid-anchor] annotations/{book}.md ({nid}): {target} not found")
        elif seg == "对照" and f"{book}/duizhao.md" in candidates:
            target = f"{book}/duizhao.md"
        elif book == "qianli" and seg in ("1", "01"):
            target = "qianli/01-diyiji.md"
        elif seg.isdigit():
            prefix = f"{int(seg):02d}-"
            hits = [r for r in candidates if os.path.basename(r).startswith(prefix)]
            if len(hits) != 1:
                raise SystemExit(f"[annotations: invalid-anchor] annotations/{book}.md ({nid}): segment {seg!r} matched {hits}; specify '篇:'")
            target = hits[0]
        else:
            raise SystemExit(f"[annotations: invalid-anchor] annotations/{book}.md ({nid}): cannot infer chapter from {seg!r}; specify '篇:'")
    text = open(os.path.join(docs, target), encoding="utf-8").read()
    t = H1.search(text)
    return target, (t.group(1).strip() if t else target)


def _strip_comments_for_match(s: str) -> str:
    return re.sub(r"<!--.*?-->", "", s, flags=re.S)


def _para_matches(para: str, snippet: str) -> bool:
    clean = _strip_comments_for_match(para)
    if not clean.strip() or clean.strip().startswith("#"):
        return False
    sn = t2s(snippet)
    return snippet in clean or (bool(sn) and sn in t2s(clean))


def _mount_passage_notes(markdown: str, notes: list[Note], page=None, config=None, lang: str = "zh",
                         verify_only: bool = False, src_hint: str = "", allow_en_fallback: bool = False) -> str:
    if not notes:
        return markdown
    holds = []

    def _hold(m):
        holds.append(m.group(0))
        return f"\x00HOLD{len(holds) - 1}\x00"

    masked = FENCE.sub(_hold, markdown)
    masked = BLOCK.sub(_hold, masked)
    masked = CHART.sub(_hold, masked)
    segs = re.split(r"(\n{2,})", masked)
    attach: dict[int, list[Note]] = {}
    tail_notes: list[Note] = []

    for note in notes:
        hits = [k for k in range(0, len(segs), 2) if _para_matches(segs[k], note.snippet)]
        if len(hits) == 1:
            attach.setdefault(hits[0], []).append(note)
        elif len(hits) == 0 and allow_en_fallback and not note.own_snippet:
            tail_notes.append(note)
        else:
            in_chart = []
            for h in holds:
                cm = CHART.match(h)
                if cm and _para_matches(h, note.snippet):
                    in_chart.append(cm.group(1))
            extra = f" (found inside chart block {', '.join(in_chart)}; omit '| ...' and use chart note ID)" if in_chart else ""
            where = src_hint or note.src
            raise SystemExit(
                f"[annotations: invalid-anchor] annotations ({note.id}): snippet {note.snippet!r} matched {len(hits)} paragraph(s) in {where}{extra}"
            )

    if verify_only:
        return markdown

    for k, nlist in attach.items():
        rendered = "\n\n".join(_render(n, page, config, lang) for n in nlist)
        segs[k] = segs[k] + "\n\n" + rendered
    out = "".join(segs)
    for idx, val in enumerate(holds):
        out = out.replace(f"\x00HOLD{idx}\x00", val)
    if tail_notes:
        out = out.rstrip() + "\n\n" + "\n\n".join(_render(n, page, config, lang) for n in tail_notes) + "\n"
    return out


def _load_sidecar_annotations(docs: str):
    """Load standalone personal annotations from <repo_root>/annotations/*.md (explicit permanent IDs)."""
    adir = os.path.join(os.path.dirname(os.path.abspath(docs)), "annotations")
    if not os.path.isdir(adir):
        return
    names = sorted(n for n in os.listdir(adir) if n.endswith(".md"))
    ordered = [n for n in names if not n.endswith(".en.md")] + [n for n in names if n.endswith(".en.md")]
    for fname in ordered:
        lang = "en" if fname.endswith(".en.md") else "zh"
        book = fname[:-6] if lang == "en" else fname[:-3]
        raw = open(os.path.join(adir, fname), encoding="utf-8").read()
        for hdr, raw_body in _split_sidecar_sections(raw):
            parts = hdr.split("|", 1)
            nid = parts[0].strip()
            has_pipe = len(parts) > 1
            snippet = parts[1].strip() if has_pipe else ""
            if not nid or "·" not in nid or re.search(r"\s", nid):
                raise SystemExit(f"[annotations: invalid-anchor] annotations/{fname}: invalid permanent ID {nid!r} (must use e.g. DTS·04·01·a or DTS·04·1·a)")
            if has_pipe and not snippet:
                raise SystemExit(f"[annotations: invalid-anchor] annotations/{fname} ({nid}): empty passage snippet after '|'")
            if nid in NOTES[lang]:
                prev = NOTE_LOC[lang].get(nid, "unknown")
                raise SystemExit(f"[annotations: duplicate-id] Duplicate annotation ID '{nid}' ({lang}): already defined in {prev}, duplicated in annotations/{fname}")

            lines = raw_body.splitlines()
            meta = {}
            idx = 0
            while idx < len(lines) and not lines[idx].strip():
                idx += 1
            while idx < len(lines):
                ln = lines[idx]
                if not ln.strip():
                    break
                if ":" in ln or "：" in ln:
                    k, v = re.split(r"[:：]", ln, maxsplit=1)
                    key = KEYS.get(k.strip())
                    if key:
                        meta[key] = v.strip()
                        idx += 1
                        continue
                break
            body = "\n".join(lines[idx:]).strip()
            if not body:
                raise SystemExit(f"[annotations: invalid-anchor] annotations/{fname} ({nid}): empty annotation body")

            if meta.get("chart"):
                meta["chart"] = _normalize_chart_id(meta["chart"])
            own_snippet = bool(has_pipe and snippet)

            if lang == "en":
                zh_base = NOTES["zh"].get(nid)
                if not zh_base:
                    raise SystemExit(
                        f"[annotations: orphan-en-id] Orphaned English annotation ID '{nid}' in annotations/{fname}: "
                        "no matching Chinese annotation with this ID"
                    )
                for k in ("chart", "date", "kind", "geju", "yong", "agree", "chapter", "status", "source"):
                    if k not in meta and k in zh_base.meta:
                        meta[k] = zh_base.meta[k]
                src = zh_base.src
                title = zh_base.title
                if not snippet:
                    snippet = zh_base.snippet
                concepts = _split_list(meta.get("concepts", "")) or list(zh_base.concepts)
                related = [_normalize_chart_id(x) for x in _split_list(meta.get("related_charts", ""))] or list(zh_base.related_charts)
                tags = _split_list(meta.get("structure_tags", "")) or list(zh_base.structure_tags)
            else:
                concepts = _split_list(meta.get("concepts", ""))
                related = [_normalize_chart_id(x) for x in _split_list(meta.get("related_charts", ""))]
                tags = _split_list(meta.get("structure_tags", ""))
                if snippet:
                    src, title = _resolve_chapter(docs, book, nid, meta.get("chapter", ""))
                else:
                    cid = meta.get("chart") or _normalize_chart_id(nid.rsplit("·", 1)[0])
                    ch = CHARTS["zh"].get(cid)
                    if not ch:
                        raise SystemExit(
                            f"[annotations: invalid-anchor] annotations/{fname}: '{nid}' is not linked to a known chart '{cid}' and has no '| 原文短句'"
                        )
                    meta["chart"] = cid
                    src, title = ch.src, ch.title

            meta.setdefault("kind", "批注")
            note = Note(
                nid, meta, body, src, title, concepts,
                history_path=f"annotations/{fname}", snippet=snippet, sidecar=True,
                related_charts=related, structure_tags=tags, own_snippet=own_snippet,
            )
            _provenance_layer(note)
            if snippet and lang == "zh":
                doc_text = open(os.path.join(docs, src), encoding="utf-8").read()
                _mount_passage_notes(doc_text, [note], verify_only=True, src_hint=src)
            elif own_snippet and lang == "en":
                en_path = os.path.join(docs, src[:-3] + ".en.md")
                target_path = en_path if os.path.isfile(en_path) else os.path.join(docs, src)
                doc_text = open(target_path, encoding="utf-8").read()
                _mount_passage_notes(doc_text, [note], verify_only=True, src_hint=os.path.relpath(target_path, docs))
            NOTES[lang][nid] = note
            NOTE_LOC[lang][nid] = f"annotations/{fname}"


def check_sync_report(lang: str = "zh") -> str:
    miss = SYNC_STATUS["missing_en"]
    unm = SYNC_STATUS["related_unmatched"]
    parts = []
    if miss:
        parts.append(f"[annotations: missing-en] {len(miss)} personal annotation(s) lack English translation (using Chinese fallback): {', '.join(miss[:8])}{' ...' if len(miss) > 8 else ''}")
    else:
        parts.append("[annotations: sync-ok] all personal annotations have English translations")
    if unm:
        parts.append(f"[annotations: related-chart-unmatched] unmatched related_charts: {', '.join(unm)}")
    return "\n".join(parts)


def on_pre_build(config, **kw):
    for d in (*NOTES.values(), *NOTE_LOC.values(), *CHARTS.values()):
        d.clear()
    SYNC_STATUS["missing_en"] = []
    SYNC_STATUS["related_unmatched"] = []
    docs = config["docs_dir"]
    _load_chart_en(docs)
    _load_fupan_cards(docs)
    p = os.path.join(os.path.dirname(os.path.abspath(docs)), "annotations", "verified_reviews.yml")
    if not os.path.isfile(p):
        real_docs = os.path.realpath(docs)
        alt = os.path.join(os.path.dirname(real_docs), "annotations", "verified_reviews.yml")
        if os.path.isfile(alt):
            VERIFIED_REVIEWS.clear()
            import yaml
            with open(alt, encoding="utf-8") as f:
                VERIFIED_REVIEWS.update(str(x).strip() for x in ((yaml.safe_load(f) or {}).get("verified_author_reviews") or []) if str(x).strip())
        else:
            VERIFIED_REVIEWS.clear()
    else:
        _load_verified_reviews(docs)

    doc_texts: list[tuple[str, str, str, str]] = []
    for root, dirs, names in os.walk(docs):
        dirs.sort()
        for n in sorted(names):
            if not n.endswith(".md"):
                continue
            rel = os.path.relpath(os.path.join(root, n), docs).replace(os.sep, "/")
            text = open(os.path.join(root, n), encoding="utf-8").read()
            lang = "en" if rel.endswith(".en.md") else "zh"
            src = rel[:-6] + ".md" if lang == "en" else rel
            t = H1.search(text)
            title = t.group(1).strip() if t else src
            doc_texts.append((rel, lang, src, text))
            for k, ch in enumerate(_parse_charts(text, src, title)):
                ch.order = k
                CHARTS[lang][ch.id] = ch

    for rel, lang, src, text in doc_texts:
        t = H1.search(text)
        title = t.group(1).strip() if t else src
        for note in _parse(text, src, title, history_path=f"docs/{rel}"):
            if note.id in NOTES[lang]:
                prev = NOTE_LOC[lang].get(note.id, "unknown")
                raise SystemExit(
                    f"[annotations: duplicate-id] Duplicate annotation ID '{note.id}' ({lang}): "
                    f"already defined in {prev}, duplicated in docs/{rel}"
                )
            NOTES[lang][note.id] = note
            NOTE_LOC[lang][note.id] = f"docs/{rel}"

    _load_sidecar_annotations(docs)
    _load_featured_pairs(docs)

    for nid, en_note in NOTES["en"].items():
        zh_base = NOTES["zh"].get(nid)
        if not zh_base:
            loc = NOTE_LOC["en"].get(nid, f"docs/{en_note.src}")
            raise SystemExit(
                f"[annotations: orphan-en-id] Orphaned English annotation ID '{nid}' in {loc}: "
                "no matching Chinese annotation with this ID"
            )
        for k in ("source", "status"):
            if k not in en_note.meta and k in zh_base.meta:
                en_note.meta[k] = zh_base.meta[k]

    for lang_map in NOTES.values():
        for note in lang_map.values():
            _provenance_layer(note)
            for rc in note.related_charts:
                if rc not in CHARTS["zh"]:
                    SYNC_STATUS["related_unmatched"].append(f"{note.id}:{rc}")

    SYNC_STATUS["missing_en"] = [
        n.id for n in sorted(NOTES["zh"].values(), key=lambda x: x.id)
        if _is_mine(n) and n.id not in NOTES["en"]
    ]
    if _lang(config) == "en":
        logger.info(check_sync_report("en"))


def _lang(config) -> str:
    lang = str(config["theme"]["language"] or "zh")
    return "en" if lang.startswith("en") else "zh"


def _all(lang: str) -> list[Note]:
    merged = dict(NOTES["zh"])
    if lang == "en":
        merged.update(NOTES["en"])
    items = sorted(merged.values(), key=lambda n: (n.meta.get("kind") == "复盘", n.id))
    items.sort(key=lambda n: n.meta.get("date", ""), reverse=True)
    return items


def _all_mine(lang: str) -> list[Note]:
    return [n for n in _all(lang) if _is_mine(n)]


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


def _zh_brief_html(fc: dict, anchor_prefix: str, has_six: bool) -> str:
    """Build Option B Chinese summary lead card + optional section jump bar."""
    jumps = ""
    if anchor_prefix and has_six:
        jumps = (
            f'<nav class="wp-rv-jumps" aria-label="六段导航">'
            f'<span class="wp-rv-j-lbl">分段速览</span>'
            f'<a href="#{anchor_prefix}-s1">1 原批逻辑</a>'
            f'<a href="#{anchor_prefix}-s2">2 原局做功</a>'
            f'<a href="#{anchor_prefix}-s3">3 功用神</a>'
            f'<a href="#{anchor_prefix}-s4">4 各步大运</a>'
            f'<a href="#{anchor_prefix}-s5">5 总体评价</a>'
            f'<a class="is-flag" href="#{anchor_prefix}-s6">⭐ 6 特别标出</a>'
            f'</nav>'
        )
    if not fc:
        return jumps
    b_who = html.escape(t2s(fc.get("who", "")))
    b_life = html.escape(t2s(fc.get("life", "")))
    b_pt = html.escape(t2s(fc.get("point_title", "")))
    b_body = html.escape(t2s(fc.get("point", "")))
    who_html = f'<span class="wp-rv-brief-who">{b_who}</span>' if b_who else ""
    life_html = f'<span class="wp-rv-verdict">原批记载：{b_life}</span>' if b_life else ""
    title_html = f'<div class="wp-rv-brief-title">{b_pt}</div>' if b_pt else ""
    lk_pills = []
    for lk in (fc.get("luck") or []):
        v = str(lk.get("v", ""))
        v_cls = {"吉": "is-good", "凶": "is-bad"}.get(v, "is-flat")
        stage = html.escape(t2s(lk.get("stage", "")))
        steps = html.escape("·".join(t2s(s) for s in (lk.get("steps") or [])))
        lnote = html.escape(t2s(lk.get("note", "")))
        note_html = f"<em>{lnote}</em>" if lnote else ""
        lk_pills.append(
            f'<span class="wp-rv-lk {v_cls}"><b>{stage}</b>'
            f'<span class="wp-rv-lk-st">{steps}</span><i>{html.escape(v)}</i>{note_html}</span>'
        )
    luck_strip = f'<div class="wp-rv-luck-strip">{"".join(lk_pills)}</div>' if lk_pills else ""
    brief = (
        f'<div class="wp-rv-brief">'
        f'<div class="wp-rv-brief-meta"><span class="wp-rv-kicker">⚡ 核心看点</span>{who_html}{life_html}</div>'
        f'{title_html}'
        f'<p class="wp-rv-brief-body">{b_body}</p>'
        f'{luck_strip}'
        f'</div>'
    )
    return f"{brief}\n{jumps}" if jumps else brief


def _review_display(n: Note, lang: str) -> tuple[str, str]:
    cid = n.meta.get("chart", "")
    ch = (CHARTS[lang].get(cid) or CHARTS["zh"].get(cid)) if cid else None
    fc = FUPAN_CARDS.get(cid, {}) if cid else {}
    fc_en = (FUPAN_CARDS_EN.get(cid) or FEATURED_EN.get(cid, {})) if cid else {}
    if lang == "en":
        who = clean_en_text(fc_en.get("who") or "", True) or cid or n.id
        pt = clean_en_text(fc_en.get("point_title") or fc_en.get("title", ""), True)
        return who, pt
    who = t2s(fc.get("who") or (ch.meta.get("who") if ch else "") or (_gz_line(ch) if ch else n.title))
    pt = t2s(fc.get("point_title", ""))
    return who, pt


def _pair_callout_html(note: Note, page_src: str, lang: str) -> str:
    cid = note.meta.get("chart", "")
    if not cid or not _is_mine(note):
        return ""
    ch = CHARTS["zh"].get(cid)
    if not ch or len(ch.pillars) != 4:
        return ""
    e = html.escape
    pos_zh = ["年干", "年支", "月干", "月支", "日干", "日支", "时干", "时支"]
    pos_en = ["Year Stem", "Year Branch", "Month Stem", "Month Branch", "Day Stem", "Day Branch", "Hour Stem", "Hour Branch"]
    revs_by_cid = {
        n.meta.get("chart"): n
        for n in _all_mine(lang)
        if n.meta.get("kind") == "复盘" and n.meta.get("chart")
    }
    fa = "".join(GAN[s] + ZHI[b] for s, b in ch.pillars)
    partners: list[dict] = []
    seen_pid: set[str] = set()

    def _partner_pillars_and_target(pid: str):
        if pid in CHARTS["zh"]:
            pch = CHARTS["zh"][pid]
            if len(pch.pillars) == 4:
                return pch.pillars, pch.src, pch.anchor, pch
            return None, "", "", None
        v = DUIZHAO_VIRTUAL.get(pid)
        if v and len(v.get("pillars") or []) == 4:
            vp = _pillars(" ".join(v["pillars"]))
            if len(vp) == 4:
                return vp, v.get("rel_src", "ditiansui/liuqin/60-chushen.md"), v.get("anchor", _anchor(pid)), None
        return None, "", "", None

    for spec in FEATURED_PAIRS:
        pid = spec["b"] if spec["a"] == cid else (spec["a"] if spec["b"] == cid else "")
        if not pid or pid in seen_pid:
            continue
        p_pillars, p_src, p_anc, _ = _partner_pillars_and_target(pid)
        if not p_pillars:
            continue
        seen_pid.add(pid)
        tag = (
            clean_en_text(spec.get("tag_en") or spec.get("tag_zh") or "", True)
            if lang == "en" else t2s(spec.get("tag_zh") or "")
        )
        note_txt = (
            clean_en_text(spec.get("note_en") or "", True)
            if lang == "en" else t2s(spec.get("note_zh") or "")
        )
        partners.append({
            "pid": pid, "pillars": p_pillars, "src": p_src, "anchor": p_anc,
            "cat": spec["cat"], "tag": tag, "note": note_txt, "rel_id": "",
        })

    for g in DUIZHAO_GROUPS:
        cids = g.get("charts") or []
        if cid not in cids:
            continue
        for pid in cids:
            if pid == cid or pid in seen_pid:
                continue
            p_pillars, p_src, p_anc, pch_obj = _partner_pillars_and_target(pid)
            if not p_pillars:
                continue
            seen_pid.add(pid)
            fb = "".join(GAN[s] + ZHI[b] for s, b in p_pillars)
            diff_idx = [i for i in range(8) if fa[i] != fb[i]]
            diff_mask = [fa[i] != fb[i] for i in range(8)]
            rtype = g.get("relation_type", "")
            cat = _REL_TYPE_CAT.get(rtype) or _infer_pair_cat(ch, pch_obj, diff_mask)
            if lang == "en":
                d_txt = (", ".join(pos_en[i] for i in diff_idx)) if diff_idx else "identical four pillars"
                base_s = g.get("said_en") or _said_en_label(g.get("said", ""))
                tag = clean_en_text(f"{base_s} · {d_txt}" if not diff_idx else f"{base_s} · differs at {d_txt}", True)
            else:
                d_txt = ("、".join(pos_zh[i] for i in diff_idx)) if diff_idx else "四柱全同"
                base_s = g.get("said") or _PAIR_CAT.get(cat, _PAIR_CAT["similar"])[0]
                tag = f"{base_s} · 差在{d_txt}" if diff_idx else f"{base_s} · {d_txt}"
            partners.append({
                "pid": pid, "pillars": p_pillars, "src": p_src, "anchor": p_anc,
                "cat": cat, "tag": tag, "note": "", "rel_id": g.get("id", ""),
            })

    if not partners:
        return ""

    dz_href = _href(page_src, "ditiansui/duizhao.md")
    all_lbl = "All 63-chapter paired cases →" if lang == "en" else "全书 63 篇对照专题 →"
    head_lbl = "⚖️ Paired & Related Charts" if lang == "en" else "⚖️ 关联与对照命例 · 并列阅读"
    rows = []
    for item in partners:
        pid = item["pid"]
        p_pillars = item["pillars"]
        fb = "".join(GAN[s] + ZHI[b] for s, b in p_pillars)
        diff_mask = [fa[i] != fb[i] for i in range(8)]
        pills = _pillar_pills(p_pillars, diff_mask=diff_mask, lang=lang)
        cat = item["cat"]
        cat_lbl = _PAIR_CAT.get(cat, _PAIR_CAT["similar"])[1 if lang == "en" else 0]
        if pid in revs_by_cid:
            pn = revs_by_cid[pid]
            p_who, p_pt = _review_display(pn, lang)
            href = _href(page_src, pn.src)
            cta_lbl = "Read paired review →" if lang == "en" else "读对照复盘 →"
        else:
            bs = DUIZHAO_SUMMARIES.get(pid) or DUIZHAO_VIRTUAL.get(pid) or {}
            if lang == "en":
                p_who = clean_en_text(bs.get("who_en") or pid, True)
                p_pt = clean_en_text(bs.get("summary_en") or "", True)
                cta_lbl = "View in chapter →"
            else:
                p_who = t2s(bs.get("who_zh") or pid)
                p_pt = t2s(bs.get("summary_zh") or "")
                cta_lbl = "看原书命例 →"
            href = f'{_href(page_src, item["src"])}#{item["anchor"]}'
        pt_html = f'<div class="wp-rv-pc-pt">{e(p_pt)}</div>' if p_pt else ""
        note_html = f'<p class="wp-rv-pc-note">{e(item["note"])}</p>' if item["note"] else ""
        rows.append(
            f'<a class="wp-rv-pc-item" href="{e(href)}">'
            f'<div class="wp-rv-pc-meta"><span class="wp-pc-cat wp-cat-{e(cat)}">{e(cat_lbl)}</span>'
            f'<span class="wp-rv-pc-tag">{e(item["tag"])}</span></div>'
            f'<div class="wp-rv-pc-row"><div class="wp-rv-pc-main"><b>{e(p_who)}</b>{pt_html}</div>'
            f'<div class="wp-rv-pc-right">{pills}<span class="wp-rv-pc-go">{cta_lbl}</span></div></div>'
            f'{note_html}</a>'
        )
    return (
        f'<div class="wp-rv-pair-callout">'
        f'<div class="wp-rv-pc-head"><span>{head_lbl}</span><a href="{dz_href}">{all_lbl}</a></div>'
        f'<div class="wp-rv-pc-list">{"".join(rows)}</div>'
        f'</div>'
    )


def _rv_nav_html(note: Note, page_src: str, lang: str) -> str:
    e = html.escape
    revs = sorted(
        [n for n in _all_mine(lang)
         if n.meta.get("kind") == "复盘"
         and n.src.startswith("ditiansui/fupan/")
         and n.src != "ditiansui/fupan/index.md"],
        key=lambda n: (n.src, n.id),
    )
    idx = next((i for i, n in enumerate(revs) if n.id == note.id), -1)
    cid = note.meta.get("chart", "")
    ch = CHARTS["zh"].get(cid) if cid else None
    _, chap_disp, _ = _chap_info(ch.src, ch.title, lang) if ch else ("", "", "")
    if lang == "en":
        chap_disp = clean_en_text(chap_disp, True)
        chap_lbl = f"📖 Chapter: {chap_disp}" if chap_disp else "📖 Book chapter"
        idx_lbl = f"🗂️ All {len(revs)} reviews"
        prev_k, next_k = "← Previous review", "Next review →"
    else:
        chap_lbl = f"📖 返回原书《{chap_disp}》" if chap_disp else "📖 返回原书"
        idx_lbl = f"🗂️ {len(revs)} 篇复盘卡片墙"
        prev_k, next_k = "← 上一例", "下一例 →"

    def _side(n: Note | None, is_prev: bool) -> str:
        if not n:
            return '<div class="wp-rv-nav-item is-empty" aria-hidden="true"></div>'
        who, pt = _review_display(n, lang)
        cls = "is-prev" if is_prev else "is-next"
        lbl = prev_k if is_prev else next_k
        pt_html = f'<small>{e(pt)}</small>' if pt else ""
        return (
            f'<a class="wp-rv-nav-item {cls}" href="{_href(page_src, n.src)}">'
            f'<span>{lbl}</span><b>{e(who)}</b>{pt_html}</a>'
        )

    prev_n = revs[idx - 1] if idx > 0 else None
    next_n = revs[idx + 1] if 0 <= idx < len(revs) - 1 else None
    chap_href = f"{_href(page_src, ch.src)}#{ch.anchor}" if ch else _href(page_src, "ditiansui/index.md")
    idx_href = _href(page_src, "ditiansui/fupan/index.md")
    return (
        f'<nav class="wp-rv-nav" aria-label="{"Case review navigation" if lang == "en" else "命例翻页导航"}">'
        f'{_side(prev_n, True)}'
        f'<div class="wp-rv-nav-mid"><a href="{chap_href}">{e(chap_lbl)}</a><a href="{idx_href}">{e(idx_lbl)}</a></div>'
        f'{_side(next_n, False)}'
        f'</nav>'
    )


def _human_chart_ref(cid: str, lang: str, *, include_book: bool = False, include_chap: bool = True) -> str:
    ch = CHARTS["zh"].get(cid)
    parts = cid.split("·")
    num_s = parts[-1].lstrip("0") or "1"
    if cid.startswith("DTS·") and len(parts) >= 3:
        ch_num_s = parts[1].lstrip("0") or "1"
        ch_zh = t2s(ch.title) if ch else ""
        ch_en = NAV_EN.get(ch_zh, "") if ch_zh else ""
        if re.search(r"[\u4e00-\u9fff]", ch_en):
            ch_en = ""
        if lang == "en":
            ord_lbl = f"Case {num_s}"
            chap_part = ch_en or f"Ch. {ch_num_s}"
            core = f"{chap_part} · {ord_lbl}" if include_chap else ord_lbl
            return f"Di Tian Sui · {core}" if include_book else core
        ord_lbl = f"第 {num_s} 例"
        chap_part = f"《{ch_zh}》" if ch_zh else f"第 {ch_num_s} 篇"
        core = f"{chap_part}{ord_lbl}" if include_chap else ord_lbl
        return (f"滴天髓·{ch_zh} {ord_lbl}" if ch_zh else f"《滴天髓》{core}") if include_book else core
    if cid.startswith("QLMG·"):
        if lang == "en":
            core = f"Case {num_s}"
            return f"Qianli Minggao · {core}" if include_book else core
        core = f"第 {num_s} 例"
        return f"《千里命稿》{core}" if include_book else core
    return cid


def _render(note: Note, page, config, lang: str, embed: bool = False) -> str:
    L = LABELS[lang]
    repo = config["repo_url"].rstrip("/")
    branch = config["extra"].get("repo_branch", "main")
    page_src = _src_of(page)
    home_url = (page.canonical_url or "") + "#" + note.anchor
    kind = note.meta.get("kind", "")
    kind_shown = KIND_EN.get(kind, kind) if lang == "en" else kind
    layer = _provenance_layer(note)
    if kind == "复盘" and layer == "supplementary_draft":
        kind_shown = "补编复盘 · 先行审阅本" if lang == "zh" else "Supplementary review (draft)"
    author = config["extra"].get("annotator", "")
    cite = f"{author}. {note.title}, note {note.id}. Worlds & Patterns. {home_url}"
    status = ""
    if layer == "example":
        status = f'<span class="anno-status">{L["example"]}</span>'
    concepts = _concept_links(note, page_src, config, lang)
    hist_target = note.history_path or f"docs/{note.src}"
    history = f"{repo}/commits/{branch}/{hist_target}"
    foot = []
    if note.meta.get("chart"):
        target = CHARTS["zh"].get(note.meta["chart"])
        orig_lbl = "Original chart" if lang == "en" else "原书命例"
        if target:
            clink = f"#{target.anchor}" if target.src == page_src else f"{_rel(page_src, target.src)}#{target.anchor}"
            bits = [f"[{orig_lbl}]({clink})"]
        else:
            bits = [_human_chart_ref(note.meta["chart"], lang)]
        for k in ("geju", "yong", "agree"):
            if note.meta.get(k):
                bits.append(f"{CL[lang][k]}：{note.meta[k]}" if lang == "zh" else f"{CL[lang][k]}: {note.meta[k]}")
        foot.append(" ".join(bits))
    if concepts:
        foot.append(f"{L['concepts']}：{concepts}" if lang == "zh" else f"{L['concepts']}: {concepts}")
    if note.structure_tags:
        tag_html = " ".join(f'<span class="anno-tag">{html.escape(t)}</span>' for t in note.structure_tags)
        foot.append(f"{L['tags']}：{tag_html}" if lang == "zh" else f"{L['tags']}: {tag_html}")
    if note.related_charts:
        rel_bits = []
        for rcid in note.related_charts:
            rch = CHARTS["zh"].get(rcid)
            rlbl = _human_chart_ref(rcid, lang, include_chap=True)
            if rch:
                rlink = f"#{rch.anchor}" if rch.src == page_src else f"{_rel(page_src, rch.src)}#{rch.anchor}"
                rel_bits.append(f"[{html.escape(rlbl)}]({rlink})")
            else:
                rel_bits.append(html.escape(rlbl))
        sep = "、" if lang == "zh" else ", "
        foot.append(f"{L['related']}：{sep.join(rel_bits)}" if lang == "zh" else f"{L['related']}: {sep.join(rel_bits)}")
    foot.append(f'<a href="#" class="anno-cite" data-cite="{html.escape(cite)}" data-done="{L["copied"]}">{L["cite"]}</a>')
    foot.append(f"[{L['history']}]({history})")
    body, title, cls = note.body, "", "anno"
    badge = f'<span class="anno-badge">{L["mine_badge"]}</span>' if _is_mine(note) else ""
    with_anchors = not (embed and page_src != note.src)
    if kind == "复盘":
        cls = "anno anno-review"
        has_six = len(REVIEW_SPLIT.split(note.body)) >= 4
        body = _review_body(note.body, lang, anchor_prefix=(note.anchor if (lang == "zh" and with_anchors) else ""))
        ch = CHARTS["zh"].get(note.meta.get("chart", ""))
        cid = note.meta.get("chart", "")
        if lang == "en":
            fc_en = (FUPAN_CARDS_EN.get(cid) or FEATURED_EN.get(cid, {})) if cid else {}
            if fc_en:
                b_who = html.escape(clean_en_text(fc_en.get("who", ""), True))
                b_book = html.escape(clean_en_text(fc_en.get("book", ""), True))
                b_pt = html.escape(clean_en_text(fc_en.get("point_title") or fc_en.get("title", ""), True))
                b_body = html.escape(re.sub(r"\s*`?\[[a-z]+(?:-[a-z]+)*\]`?", "", fc_en.get("point", "")))
                verdict_html = f'<span class="wp-rv-verdict">Book\'s verdict: “{b_book}”</span>' if b_book else ""
                who_html = f'<span class="wp-rv-brief-who">{b_who}</span>' if b_who else ""
                title = (
                    f'<div class="wp-rv-brief">'
                    f'<div class="wp-rv-brief-meta"><span class="wp-rv-kicker">⚡ In Brief</span>{who_html}{verdict_html}</div>'
                    + (f'<div class="wp-rv-brief-title">{b_pt}</div>' if b_pt else "")
                    + f'<p class="wp-rv-brief-body">{b_body}</p>'
                    f'</div>'
                )
            elif note.meta.get("rtitle"):
                title = f'<div class="rv-title">{html.escape(note.meta["rtitle"])}</div>'
            body = (
                f'<details class="wp-rv-full" markdown>\n'
                f'<summary class="wp-rv-toggle"><span>Read full 6-part structural analysis</span>'
                f'<small>Natal mechanics · Key pivots · Step-by-step Dayun</small></summary>\n'
                f'<div class="wp-rv-detail" markdown>\n\n{body}\n\n</div>\n</details>'
            )
        else:
            fc_zh = FUPAN_CARDS.get(cid, {}) if (cid and _is_mine(note)) else {}
            ap = note.anchor if with_anchors else ""
            if fc_zh:
                title = _zh_brief_html(fc_zh, ap, has_six)
            elif page_src.startswith("ditiansui/fupan/") and page_src != "ditiansui/fupan/index.md":
                title = _zh_brief_html({}, ap, has_six)
            elif note.meta.get("rtitle"):
                title = f'<div class="rv-title">{html.escape(note.meta["rtitle"])}</div>'
            elif ch:
                book = re.sub(r"[《》]", "", ch.meta.get("book", ""))
                who = ch.meta.get("who") or _gz_line(ch)
                title = f'<div class="rv-title">{html.escape(book)}经典案例复盘录：{html.escape(who)}造</div>'
    elif _is_mine(note):
        cls = "anno anno-mine"
    ident = "" if (embed and page_src != note.src) else f' id="{note.anchor}"'
    id_href = f"#{note.anchor}" if page_src == note.src else f"{_href(page_src, note.src)}#{note.anchor}"
    card_html = (
        f'<div class="{cls}"{ident} data-id="{html.escape(note.id)}" markdown>\n'
        f'<div class="anno-head">{status}{badge}'
        f'<span class="anno-kind">{kind_shown}</span>'
        f'<a class="anno-permalink" href="{id_href}" aria-label="Permalink">#</a></div>\n{title}\n\n'
        f"{body}\n\n"
        f'<div class="anno-foot" markdown>\n{" · ".join(foot)}\n</div>\n'
        f"</div>"
    )
    if (
        kind == "复盘"
        and not embed
        and page_src == note.src
        and page_src.startswith("ditiansui/fupan/")
        and page_src != "ditiansui/fupan/index.md"
    ):
        extras = [x for x in (_pair_callout_html(note, page_src, lang), _rv_nav_html(note, page_src, lang)) if x]
        if extras:
            card_html += "\n\n" + "\n\n".join(extras)
    return card_html


def _src_of(page) -> str:
    src = page.file.src_uri
    return src[:-6] + ".md" if src.endswith(".en.md") else src


def _table(notes: list[Note], page, lang: str) -> str:
    L = LABELS[lang]
    if not notes:
        return L["none"]
    page_src = _src_of(page)
    rows = [f"| {L['id']} | {L['where']} | {L['kind']} | {L['excerpt']} |",
            "|---|---|---|---|"]
    for n in notes:
        kind = KIND_EN.get(n.meta.get("kind", ""), n.meta.get("kind", "")) if lang == "en" else n.meta.get("kind", "")
        link = f"{_rel(page_src, n.src)}#{n.anchor}"
        rows.append(f"| [`{n.id}`]({link}) | {n.title} | {kind} | {_excerpt(n.body)} |")
    return "\n".join(rows)


_BOOK_NAME = {"ditiansui": ("滴天髓", "Di Tian Sui"), "qianli": ("千里命稿", "Qianli Minggao")}
_WX_LABELS = {"zh": ["木", "火", "土", "金", "水"], "en": ["Mu 木", "Huo 火", "Tu 土", "Jin 金", "Shui 水"]}
_BATCH_DATE = "2026-12-10"

_AUTHOR_LINKS = [
    ("LinkedIn", "https://www.linkedin.com/in/gloriasun",
     '<svg viewBox="0 0 24 24" width="13" height="13" aria-hidden="true" focusable="false"><path fill="currentColor" fill-rule="evenodd" d="M3 0h18a3 3 0 0 1 3 3v18a3 3 0 0 1-3 3H3a3 3 0 0 1-3-3V3a3 3 0 0 1 3-3zM20.45 20.45v-6.3c0-3.08-.67-5.44-4.26-5.44-1.72 0-2.88.95-3.35 1.85h-.05V9H9.35v11.45h3.55v-5.67c0-1.49.28-2.94 2.14-2.94 1.82 0 1.85 1.71 1.85 3.04v5.57zM5.34 7.43a2.07 2.07 0 1 0 0-4.14 2.07 2.07 0 0 0 0 4.14zM7.12 20.45V9H3.55v11.45z"/></svg>'),
    ("X", "https://x.com/gloria_sun",
     '<svg viewBox="0 0 24 24" width="12" height="12" aria-hidden="true" focusable="false"><path fill="currentColor" d="M18.9 1.15h3.68l-8.04 9.19L24 22.85h-7.4l-5.8-7.58-6.63 7.58H.49l8.6-9.83L0 1.15h7.59l5.24 6.93zm-1.29 19.5h2.04L6.48 3.24H4.3z"/></svg>'),
    ("GitHub", "https://github.com/dekunsun",
     '<svg viewBox="0 0 24 24" width="13" height="13" aria-hidden="true" focusable="false"><path fill="currentColor" d="M12 .3a12 12 0 0 0-3.8 23.38c.6.12.83-.26.83-.57L9 21.07c-3.34.72-4.04-1.61-4.04-1.61-.55-1.39-1.34-1.76-1.34-1.76-1.08-.74.09-.73.09-.73 1.2.09 1.84 1.24 1.84 1.24 1.07 1.83 2.81 1.3 3.5 1 .1-.78.42-1.31.76-1.61-2.67-.3-5.47-1.33-5.47-5.93 0-1.31.47-2.38 1.24-3.22-.14-.3-.54-1.52.1-3.18 0 0 1-.32 3.3 1.23a11.5 11.5 0 0 1 6 0c2.28-1.55 3.29-1.23 3.29-1.23.64 1.66.24 2.88.12 3.18a4.65 4.65 0 0 1 1.23 3.22c0 4.61-2.8 5.63-5.48 5.92.42.36.81 1.1.81 2.22l-.01 3.29c0 .31.2.69.82.57A12 12 0 0 0 12 .3z"/></svg>'),
]


def _root_base(page, lang: str) -> str:
    url = getattr(page, "url", None)
    if url is not None:
        segs = [x for x in url.split("/") if x and x != "."]
        if lang == "en" and (not segs or segs[0] != "en"):
            segs = ["en"] + segs
        return "../" * len(segs)
    sdir = _site_dir(_src_of(page)).strip("/")
    depth = (len([x for x in sdir.split("/") if x]) if sdir else 0) + (1 if lang == "en" else 0)
    return "../" * depth


def _author_top_row(lang: str) -> str:
    role = "作者" if lang == "zh" else "AUTHOR"
    icons = "".join(
        f'<a class="wp-ab-ico" href="{href}" target="_blank" rel="noopener" aria-label="{lbl}" title="{lbl}">{svg}</a>'
        for lbl, href, svg in _AUTHOR_LINKS
    )
    return (
        f'<span class="wp-ab-top"><span class="wp-ab-role">{role}</span>'
        f'{icons}<a class="wp-ab-ai4s" href="https://ai4s.fyi" target="_blank" rel="noopener" title="AI4S.fyi">AI4S.fyi ↗</a></span>'
    )


def _author_badge(page, lang: str) -> str:
    here = _src_of(page)
    about_href = "./" if here == "about.md" else _href(here, "about.md")
    img_src = f"{_root_base(page, lang)}assets/sun-dekun.jpg"
    return (
        f'<div class="wp-author-badge">'
        f'<a class="wp-ab-photo" href="{about_href}" aria-label="Dekun Sun"><img src="{img_src}" alt="Dekun Sun" width="32" height="32"></a>'
        f'<div class="wp-ab-info">{_author_top_row(lang)}<a class="wp-ab-name" href="{about_href}">Dekun Sun</a></div>'
        f'</div>'
    )


def _author_bio_card(page, lang: str) -> str:
    img_src = f"{_root_base(page, lang)}assets/sun-dekun.jpg"
    if lang == "zh":
        p1 = '宾夕法尼亚大学（Penn）材料科学与计算机科学背景。创办并日常维护 <a href="https://ai4s.fyi" target="_blank" rel="noopener"><b>AI4S.fyi</b> ↗</a>——一份持续追踪 AI for Science 研究、人物、机构与资本的一手来源图谱。'
        p2 = '业余喜欢研究世界中的离散结构与中国古典符号体系，平时读《滴天髓》《千里命稿》等命理古籍，自己排盘复盘，把随文批注和命例推演记在这里。'
    else:
        p1 = 'Trained in materials science and computer science at the University of Pennsylvania. Founder and editor of <a href="https://ai4s.fyi" target="_blank" rel="noopener"><b>AI4S.fyi</b> ↗</a>, an ongoing source-linked map of AI for Science research, people, companies, and capital.'
        p2 = 'Outside of work, I study discrete structures and classical Chinese symbol systems—reading historical <em>Bazi</em> texts such as <em>Di Tian Sui</em> and <em>Qianli Minggao</em>, reading charts myself, and recording my marginalia and case reviews here.'
    return (
        f'<div class="wp-about-author">'
        f'<div class="wp-aa-photo"><img src="{img_src}" alt="Dekun Sun" width="64" height="64"></div>'
        f'<div class="wp-aa-body"><div class="wp-aa-head"><strong class="wp-aa-name">Dekun Sun</strong>{_author_top_row(lang)}</div>'
        f'<p>{p1}</p><p>{p2}</p></div>'
        f'</div>'
    )


def _chap_info(src: str, raw_title: str, lang: str) -> tuple[str, str, str]:
    chap_zh = t2s(raw_title or src)
    chap_en = NAV_EN.get(chap_zh, chap_zh)
    chap_disp = chap_en if lang == "en" else chap_zh
    m_dts = re.match(r"ditiansui/[^/]+/(\d+)-", src)
    if m_dts:
        num = m_dts.group(1)
        return f"DTS·{num}", chap_disp, f"{num} {chap_disp}"
    if src.startswith("qianli/"):
        bk = "Qianli Minggao" if lang == "en" else "千里命稿"
        return f"QLMG·{src[:-3].rsplit('/', 1)[-1]}", chap_disp, f"{bk} · {chap_disp}"
    return f"DOC·{src}", chap_disp, chap_disp


def _book_chap_label(src: str, raw_title: str, lang: str) -> str:
    _, chap_disp, _ = _chap_info(src, raw_title, lang)
    bkey = src.split("/", 1)[0] if "/" in src else ""
    if bkey == "ditiansui":
        return f"Di Tian Sui · {chap_disp}" if lang == "en" else f"《滴天髓》· {chap_disp}"
    if bkey == "qianli":
        return f"Qianli Minggao · {chap_disp}" if lang == "en" else f"《千里命稿》· {chap_disp}"
    return chap_disp


def _pillar_pills(pillars: list, diff_mask: list[bool] | None = None, lang: str = "zh") -> str:
    cells = []
    for i, (s, b) in enumerate(pillars):
        ds = " df" if diff_mask and diff_mask[2 * i] else ""
        db = " df" if diff_mask and diff_mask[2 * i + 1] else ""
        tip = f' title="{GAN_PY[s]}-{ZHI_PY[b]}"' if lang == "en" else ""
        cells.append(
            f'<span class="pl{" day" if i == 2 else ""}"{tip}>'
            f'<b class="wx{s // 2}{ds}">{GAN[s]}</b>'
            f'<b class="wx{ZHI_WX[b]}{db}">{ZHI[b]}</b></span>'
        )
    return '<div class="wp-nc-pl">' + "".join(cells) + "</div>"


def _chart_luck_html(ch: Chart | None, lang: str) -> str:
    if not ch or len(ch.pillars) != 4:
        return ""
    valid = [x for x in (ch.luck or [])[:6] if isinstance(x, tuple) and len(x) == 2]
    if not valid:
        return ""
    is_fwd = valid[0][0] == (ch.pillars[1][0] + 1) % 10
    if lang == "en":
        dir_lbl = "Dayun · Forward" if is_fwd else "Dayun · Backward"
        seq = " · ".join(f"{GAN_PY[s]}-{ZHI_PY[b]}" for s, b in valid[:5])
    else:
        dir_lbl = "大运顺行" if is_fwd else "大运逆行"
        seq = " → ".join(f"{GAN[s]}{ZHI[b]}" for s, b in valid[:6])
    return f'<div class="wp-nc-luck"><b>{html.escape(dir_lbl)}</b><span>{html.escape(seq)}</span></div>'


def _note_card(
    note: Note, page, lang: str, show_chapter: bool = False,
    diff_mask: list[bool] | None = None, show_luck: bool = False,
) -> tuple[str, dict]:
    L = LABELS[lang]
    here = _src_of(page)
    e = html.escape
    is_rev = note.meta.get("kind") == "复盘"
    cid = note.meta.get("chart", "")
    ch = (CHARTS[lang].get(cid) or CHARTS["zh"].get(cid)) if cid else None
    fc = FUPAN_CARDS.get(cid, {}) if cid else {}
    fc_en = (FUPAN_CARDS_EN.get(cid) or FEATURED_EN.get(cid, {})) if cid else {}
    pl = _pillar_pills(ch.pillars, diff_mask, lang=lang) if ch and len(ch.pillars) == 4 else ""
    src_ref = ch.src if ch else note.src
    title_ref = ch.title if ch else note.title
    chap_key, chap_disp, chap_opt = _chap_info(src_ref, title_ref, lang)
    src_lbl = _book_chap_label(src_ref, title_ref, lang)
    chap_zh = t2s(title_ref or src_ref)
    chap_en = NAV_EN.get(chap_zh, chap_zh)
    wx_idx = str(ch.day // 2) if ch and ch.day is not None else ""

    qs_zh = list(dict.fromkeys(b["quote"] for b in (fc.get("book") or []) if b.get("quote")))
    quote_plain = ""
    quote_html = ""
    if is_rev:
        if lang == "en":
            who = clean_en_text(fc_en.get("who") or (ch.meta.get("who") if ch else "") or (_gz_line(ch) if ch else note.title), True)
            quote_plain = clean_en_text(fc_en.get("book", "") or (_excerpt(CHART_EN[cid], 96) if cid in CHART_EN else ""), True)
            if quote_plain:
                quote_html = f'<div class="wp-nc-q"><span>{L["featured_book"]} · </span>{e(quote_plain)}</div>'
            pt_title = clean_en_text(fc_en.get("point_title") or fc_en.get("title", ""), True)
            pt_body = clean_en_text(fc_en.get("point", "") or _excerpt(note.body, 200), True)
            base_foot = f"{GAN_PY[ch.day]} day · {ZHI_PY[ch.month]} month" if ch and ch.day is not None else ""
            foot_label = " · ".join(x for x in (src_lbl, base_foot) if x)
        else:
            who = fc.get("who") or (ch.meta.get("who") if ch else "") or (_gz_line(ch) if ch else t2s(note.title))
            quote_plain = t2s("……".join(qs_zh[:2])) if qs_zh else (_excerpt(t2s(ch.body), 48) if ch and ch.body else "")
            if quote_plain:
                quote_html = f'<div class="wp-nc-q"><span>{L["featured_book"]} · </span>「{e(quote_plain)}」</div>'
            pt_title = fc.get("point_title", "")
            pt_body = fc.get("point", "") or _excerpt(note.body, 110)
            base_foot = f"{GAN[ch.day]}日 · {ZHI[ch.month]}月" if ch and ch.day is not None else ""
            foot_label = " · ".join(x for x in (src_lbl, base_foot) if x)
        href = _href(here, note.src)
        more_lbl = L["featured_review"]
        card_kind = "review"
    else:
        if ch:
            who = (fc_en.get("who") if lang == "en" else fc.get("who")) or ch.meta.get("who") or _gz_line(ch)
        else:
            who = src_lbl
        if note.snippet:
            quote_plain = t2s(note.snippet)
            quote_html = f'<div class="wp-nc-q"><span>{L["passage_src"]} · </span>「{e(quote_plain)}」</div>'
        elif ch:
            if lang == "en":
                quote_plain = clean_en_text(fc_en.get("book", "") or (_excerpt(CHART_EN[cid], 96) if cid in CHART_EN else _excerpt(t2s(ch.body), 48)), True)
                if quote_plain:
                    quote_html = f'<div class="wp-nc-q"><span>{L["featured_book"]} · </span>{e(quote_plain)}</div>'
            else:
                quote_plain = t2s("……".join(qs_zh[:2])) if qs_zh else _excerpt(t2s(ch.body), 48)
                if quote_plain:
                    quote_html = f'<div class="wp-nc-q"><span>{L["featured_book"]} · </span>「{e(quote_plain)}」</div>'
        pt_title = note.meta.get("rtitle", "")
        if not pt_title:
            meta_bits = [
                f"{CL[lang][k]}：{note.meta[k]}" if lang == "zh" else f"{CL[lang][k]}: {note.meta[k]}"
                for k in ("geju", "yong", "agree") if note.meta.get(k)
            ]
            if meta_bits:
                pt_title = " · ".join(meta_bits)
            elif note.structure_tags:
                pt_title = " · ".join(note.structure_tags)
        pt_body = _excerpt(note.body, 140 if lang == "zh" else 220)
        if lang == "en":
            who = clean_en_text(who, True)
            pt_title = clean_en_text(pt_title, True)
            pt_body = clean_en_text(pt_body, True)
        if ch and ch.day is not None:
            base_foot = (f"{GAN_PY[ch.day]} day · {ZHI_PY[ch.month]} month" if lang == "en"
                         else f"{GAN[ch.day]}日 · {ZHI[ch.month]}月")
            foot_label = " · ".join(x for x in (src_lbl, base_foot) if x)
        else:
            foot_label = src_lbl
        href = f"{_href(here, note.src)}#{note.anchor}"
        more_lbl = L["featured_more"]
        card_kind = "note"

    luck_html = _chart_luck_html(ch, lang) if show_luck else ""
    gz = "".join(GAN[s] + ZHI[b] for s, b in ch.pillars) if ch and len(ch.pillars) == 4 else ""
    q_parts = [note.id, cid, who, quote_plain, pt_title, pt_body, chap_zh, chap_en, src_lbl,
               foot_label, gz, " ".join(note.concepts), " ".join(note.structure_tags)]
    q_str = " ".join(" ".join(x for x in q_parts if x).split()).lower()
    card_html = (
        f'<a class="wp-note-card" href="{href}" data-id="{e(note.id)}" data-kind="{card_kind}" data-wx="{wx_idx}" data-ch="{e(chap_key)}" data-q="{e(q_str)}">'
        f'<div class="wp-nc-top"><span class="anno-badge">{L["mine_badge"]}</span>{pl}</div>'
        f'<div class="wp-nc-who">{e(who)}</div>'
        f'{quote_html}'
        + (f'<div class="wp-nc-pt">{e(pt_title)}</div>' if pt_title else "")
        + f'<div class="wp-nc-body">{e(pt_body)}</div>'
        + f'{luck_html}'
        f'<div class="wp-nc-foot"><span>{e(foot_label)}</span><b>{more_lbl}</b></div>'
        f'</a>'
    )
    meta = {"kind": card_kind, "wx": wx_idx, "ch": chap_key, "ch_opt": chap_opt}
    return card_html, meta


def _chart_fallback_card(
    ch: Chart, page, lang: str, diff_mask: list[bool] | None = None, show_luck: bool = False,
) -> str:
    e = html.escape
    here = _src_of(page)
    pl = _pillar_pills(ch.pillars, diff_mask, lang=lang) if len(ch.pillars) == 4 else ""
    src_lbl = _book_chap_label(ch.src, ch.title, lang)
    fc = (FUPAN_CARDS_EN.get(ch.id) or FEATURED_EN.get(ch.id, {})) if lang == "en" else FUPAN_CARDS.get(ch.id, {})
    who = fc.get("who") or ch.meta.get("who") or _gz_line(ch)
    if lang == "en":
        badge = "📖 Chart"
        who = clean_en_text(who, True)
        q_txt = clean_en_text(fc.get("book") or (_excerpt(CHART_EN[ch.id], 110) if ch.id in CHART_EN else ""), True)
        q_html = f'<div class="wp-nc-q"><span>Book · </span>{e(q_txt)}</div>' if q_txt else ""
        body_txt = clean_en_text(fc.get("point") or (_excerpt(CHART_EN[ch.id], 180) if ch.id in CHART_EN else ""), True)
        base_foot = f"{GAN_PY[ch.day]} day · {ZHI_PY[ch.month]} month" if ch.day is not None else ""
        more_lbl = "View chart →"
    else:
        badge = "📖 原盘"
        q_txt = _excerpt(t2s(ch.body), 64) if ch.body else ""
        q_html = f'<div class="wp-nc-q"><span>原文 · </span>「{e(q_txt)}」</div>' if q_txt else ""
        body_txt = fc.get("point") or (_excerpt(t2s(ch.body), 120) if ch.body else "")
        base_foot = f"{GAN[ch.day]}日 · {ZHI[ch.month]}月" if ch.day is not None else ""
        more_lbl = "看原盘 →"
    foot_label = " · ".join(x for x in (src_lbl, base_foot) if x)
    luck_html = _chart_luck_html(ch, lang) if show_luck else ""
    href = f"{_href(here, ch.src)}#{ch.anchor}"
    return (
        f'<a class="wp-note-card" href="{href}" data-id="{e(ch.id)}">'
        f'<div class="wp-nc-top"><span class="anno-badge">{badge}</span>{pl}</div>'
        f'<div class="wp-nc-who">{e(who)}</div>'
        f'{q_html}'
        + (f'<div class="wp-nc-body">{e(body_txt)}</div>' if body_txt else "")
        + f'{luck_html}'
        f'<div class="wp-nc-foot"><span>{e(foot_label)}</span><b>{more_lbl}</b></div>'
        f'</a>'
    )


def _notes_index(page, lang: str) -> str:
    L = LABELS[lang]
    e = html.escape
    mine = [n for n in _all_mine(lang) if n.meta.get("status") not in ("示例", "example")]
    if not mine:
        return f'<p class="wp-notes-empty">{e(L["none"])}</p>'
    cards, metas = [], []
    for n in mine:
        chtml, m = _note_card(n, page, lang, show_chapter=True)
        cards.append(chtml)
        metas.append(m)

    kind_counts = {}
    wx_counts = {}
    ch_map: dict[str, tuple[str, int]] = {}
    for m in metas:
        kind_counts[m["kind"]] = kind_counts.get(m["kind"], 0) + 1
        if m["wx"]:
            wx_counts[m["wx"]] = wx_counts.get(m["wx"], 0) + 1
        prev_lbl, prev_n = ch_map.get(m["ch"], (m["ch_opt"], 0))
        ch_map[m["ch"]] = (prev_lbl, prev_n + 1)

    kind_html = ""
    if len(kind_counts) > 1:
        k_all = f'<button type="button" class="fc-chip on" data-nk="kind" data-v="" aria-pressed="true">{e(L["all_kinds"])}<em>{len(mine)}</em></button>'
        k_note = f'<button type="button" class="fc-chip" data-nk="kind" data-v="note" aria-pressed="false">{e(L["sec_notes"])}<em>{kind_counts["note"]}</em></button>'
        k_rev = f'<button type="button" class="fc-chip" data-nk="kind" data-v="review" aria-pressed="false">{e(L["sec_reviews"])}<em>{kind_counts["review"]}</em></button>'
        kind_html = f'<div class="wp-notes-kinds">{k_all}{k_note}{k_rev}</div>'

    wx_chips = "".join(
        f'<button type="button" class="fc-chip" data-nk="wx" data-v="{i}" aria-pressed="false">'
        f'<i class="wx{i}"></i>{e(_WX_LABELS[lang][i])}<em>{wx_counts[str(i)]}</em></button>'
        for i in range(5) if wx_counts.get(str(i))
    )
    ch_opts = "".join(
        f'<option value="{e(k)}">{e(lbl)} ({cnt})</option>'
        for k, (lbl, cnt) in sorted(ch_map.items())
    )
    bar = (
        f'<div class="wp-notes-bar" hidden>'
        f'<input type="search" placeholder="{e(L["search_ph"])}" aria-label="{e(L["search_ph"])}">'
        f'{kind_html}'
        f'<div class="wp-notes-wx">{wx_chips}</div>'
        f'<select class="wp-notes-sel" aria-label="{e(L["all_chaps"])}"><option value="">{e(L["all_chaps"])}</option>{ch_opts}</select>'
        f'<span class="wp-notes-count" data-tpl-all="{e(L["count_all"])}" data-tpl-hit="{e(L["count_hit"])}">{e(L["count_all"].format(n=len(mine)))}</span>'
        f'</div>'
    )
    return (
        f'<div class="wp-notes-wall" data-notes-wall>{bar}'
        f'<div class="wp-notes-grid">{"".join(cards)}</div>'
        f'<p class="wp-notes-empty" hidden>{e(L["empty_hit"])}</p></div>'
    )


def _concept_notes_grid(concept: str, page, lang: str) -> str:
    L = LABELS[lang]
    sel = [n for n in _all_mine(lang) if concept in n.concepts and n.meta.get("status") not in ("示例", "example")]
    if not sel:
        return f'<p class="wp-notes-empty">{html.escape(L["none"])}</p>'
    return '<div class="wp-notes-grid">' + "".join(_note_card(n, page, lang, show_chapter=True)[0] for n in sel) + "</div>"


def _select_recent_mine(lang: str, limit: int = 6) -> list[Note]:
    mine = [n for n in _all_mine(lang) if n.meta.get("status") not in ("示例", "example")]
    pinned = (
        {f"{cid}·r" for cid in FEATURED_REVIEWS}
        | {f"{p['a']}·r" for p in FEATURED_PAIRS}
        | {f"{p['b']}·r" for p in FEATURED_PAIRS}
    )
    fresh = [n for n in mine if n.meta.get("date", "") > _BATCH_DATE or n.meta.get("kind") != "复盘"]
    fresh.sort(key=lambda n: (n.meta.get("date", ""), n.meta.get("kind") != "复盘", n.id), reverse=True)
    batch = [n for n in mine if n not in fresh]
    batch.sort(key=lambda n: (n.meta.get("date", ""), n.id), reverse=True)

    diversified: list[Note] = []
    seen_chaps: set[str] = set()
    used_ids: set[str] = set()
    for n in batch:
        if n.id in pinned:
            continue
        cid = n.meta.get("chart", "")
        ch = CHARTS["zh"].get(cid) if cid else None
        key = ch.src if ch else n.src
        if key not in seen_chaps:
            diversified.append(n)
            seen_chaps.add(key)
            used_ids.add(n.id)
    for n in batch:
        if n.id not in used_ids and n.id not in pinned:
            diversified.append(n)
            used_ids.add(n.id)
    for n in batch:
        if n.id not in used_ids:
            diversified.append(n)
    return (fresh + diversified)[:limit]


def _recent_notes(page, lang: str, limit: int = 6, compact: bool = False) -> str:
    e = html.escape
    here = _src_of(page)
    mine_all = [n for n in _all_mine(lang) if n.meta.get("status") not in ("示例", "example")]
    if not mine_all:
        return f'<p class="wp-notes-empty">{e(LABELS[lang]["none"])}</p>'
    sel = _select_recent_mine(lang, limit)
    feed_href = "feed.xml" if here == "notes.md" else f"{_href(here, 'notes.md')}feed.xml"
    stat = (
        f'已收录 <b>{len(mine_all)}</b> 条亲笔批注与复盘'
        if lang == "zh" else
        f'<b>{len(mine_all)}</b> signed notes &amp; reviews'
    )
    rss_lbl = "RSS 订阅" if lang == "zh" else "RSS Feed"
    more_link = ""
    if compact:
        more_lbl = "进入批注专栏 →" if lang == "zh" else "All notes →"
        more_link = f'<a class="wp-recent-more" href="{_href(here, "notes.md")}#recent">{more_lbl}</a>'
    head = (
        f'<div class="wp-recent-head">'
        f'<span class="wp-recent-stat">{stat}</span>'
        f'<div class="wp-recent-actions">{more_link}<a class="wp-rss-link" href="{feed_href}">{rss_lbl}</a></div>'
        f'</div>'
    )

    rows = []
    for n in sel:
        is_rev = n.meta.get("kind") == "复盘"
        cid = n.meta.get("chart", "")
        ch = (CHARTS[lang].get(cid) or CHARTS["zh"].get(cid)) if cid else None
        fc = FUPAN_CARDS.get(cid, {}) if cid else {}
        fc_en = (FUPAN_CARDS_EN.get(cid) or FEATURED_EN.get(cid, {})) if cid else {}
        src_ref = ch.src if ch else n.src
        title_ref = ch.title if ch else n.title
        src_lbl = _book_chap_label(src_ref, title_ref, lang)
        if is_rev:
            who = (fc_en.get("who") if lang == "en" else fc.get("who")) or (ch.meta.get("who") if ch else "") or (_gz_line(ch) if ch else src_lbl)
            pt = (fc_en.get("point_title") or fc_en.get("title", "")) if lang == "en" else fc.get("point_title", "")
            summary = pt or _excerpt(n.body, 72 if lang == "zh" else 110)
            kind_lbl = "Case review" if lang == "en" else "亲笔复盘"
            href = _href(here, n.src)
        else:
            who = (fc_en.get("who") if lang == "en" else fc.get("who")) or (ch.meta.get("who") if ch else "") or src_lbl
            summary = n.meta.get("rtitle") or (t2s(n.snippet) if n.snippet else _excerpt(n.body, 72 if lang == "zh" else 110))
            kind_lbl = KIND_EN.get(n.meta.get("kind", "批注"), "Note") if lang == "en" else (n.meta.get("kind") or "批注")
            href = f"{_href(here, n.src)}#{n.anchor}"
        pl = _pillar_pills(ch.pillars, lang=lang) if ch and len(ch.pillars) == 4 else ""
        rows.append(
            f'<a class="wp-recent-item" href="{href}" data-id="{e(n.id)}">'
            f'<div class="wp-ri-meta"><span class="wp-ri-src">{e(src_lbl)}</span></div>'
            f'<div class="wp-ri-main"><div class="wp-ri-top"><span class="wp-ri-kind">{e(kind_lbl)}</span>'
            f'<b>{e(who)}</b></div><div class="wp-ri-sum">{e(summary)}</div></div>'
            f'<div class="wp-ri-right">{pl}<span class="wp-ri-arr">→</span></div>'
            f'</a>'
        )
    return f'<div class="wp-recent-feed{" wp-recent-compact" if compact else ""}">{head}{"".join(rows)}</div>'


def _featured_notes(page, lang: str, limit: int = 4, reviews_only: bool = False) -> str:
    cards = []
    if not reviews_only:
        shorts = [n for n in _all_mine(lang)
                  if n.meta.get("kind") != "复盘" and n.meta.get("status") not in ("示例", "example")]
        for n in shorts[:2]:
            cards.append(_note_card(n, page, lang, show_chapter=True)[0])
    for cid in FEATURED_REVIEWS:
        if len(cards) >= limit:
            break
        rev = NOTES[lang].get(f"{cid}·r") or NOTES["zh"].get(f"{cid}·r")
        if rev and (CHARTS[lang].get(cid) or CHARTS["zh"].get(cid)):
            cards.append(_note_card(rev, page, lang, show_chapter=True)[0])
    return '<div class="wp-notes-grid">' + "".join(cards) + "</div>"


def _featured_pairs(page, lang: str, limit: int = 0) -> str:
    e = html.escape
    pos_zh = ["年干", "年支", "月干", "月支", "日干", "日支", "时干", "时支"]
    pos_en = ["Year Stem", "Year Branch", "Month Stem", "Month Branch", "Day Stem", "Day Branch", "Hour Stem", "Hour Branch"]
    specs = FEATURED_PAIRS[:limit] if limit > 0 else FEATURED_PAIRS
    out = []
    for spec in specs:
        aid, bid = spec["a"], spec["b"]
        ca, cb = CHARTS["zh"].get(aid), CHARTS["zh"].get(bid)
        if not (ca and cb and len(ca.pillars) == 4 and len(cb.pillars) == 4):
            continue
        fa = "".join(GAN[s] + ZHI[b] for s, b in ca.pillars)
        fb = "".join(GAN[s] + ZHI[b] for s, b in cb.pillars)
        diff_idx = [i for i in range(8) if fa[i] != fb[i]]
        diff = [fa[i] != fb[i] for i in range(8)]
        src_a = _book_chap_label(ca.src, ca.title, lang)
        src_b = _book_chap_label(cb.src, cb.title, lang)
        chap_lbl = src_a if src_a == src_b else f"{src_a} · {src_b}"
        cat = spec.get("cat") or _infer_pair_cat(ca, cb, diff)
        cat_lbl = _PAIR_CAT.get(cat, _PAIR_CAT["similar"])[1 if lang == "en" else 0]
        if lang == "en":
            tag_txt = spec.get("tag_en") or spec.get("tag_zh") or (
                f"Differs by {len(diff_idx)} · " + ", ".join(pos_en[i] for i in diff_idx)
                if diff_idx else "Identical four pillars"
            )
            note_txt = spec.get("note_en") or spec.get("note_zh") or ""
            why_lbl = "Key contrast"
        else:
            tag_txt = spec.get("tag_zh") or (
                f"差 {len(diff_idx)} 字 · " + "、".join(pos_zh[i] for i in diff_idx)
                if diff_idx else "四柱全同"
            )
            note_txt = spec.get("note_zh") or ""
            why_lbl = "对照要点"

        mine_pool = _all_mine(lang)
        show_luck = cat == "dayun"
        sides = []
        for cid, ch_obj in ((aid, ca), (bid, cb)):
            note_obj = NOTES[lang].get(f"{cid}·r") or NOTES["zh"].get(f"{cid}·r")
            if not note_obj:
                note_obj = next((n for n in mine_pool if n.meta.get("chart") == cid), None)
            if note_obj:
                sides.append(_note_card(note_obj, page, lang, show_chapter=True, diff_mask=diff, show_luck=show_luck)[0])
            else:
                sides.append(_chart_fallback_card(ch_obj, page, lang, diff_mask=diff, show_luck=show_luck))

        note_html = f'<div class="wp-pc-note"><b>{why_lbl}</b>{e(note_txt)}</div>' if note_txt else ""
        out.append(
            f'<div class="wp-pair-card" data-cat="{e(cat)}">'
            f'<div class="wp-pc-head"><div class="wp-pc-title">'
            f'<span class="wp-pc-cat wp-cat-{e(cat)}">{e(cat_lbl)}</span>'
            f'<span class="wp-pc-tag">{e(tag_txt)}</span></div>'
            f'<span class="wp-pc-chap">{e(chap_lbl)}</span></div>'
            f'<div class="wp-pc-sides">{"".join(sides)}</div>'
            f'{note_html}'
            f'</div>'
        )
    return '<div class="wp-pairs-list">' + "".join(out) + "</div>"


def _fupan_deck_data(lang: str) -> list[dict]:
    revs = sorted(
        [n for n in _all_mine(lang) if n.meta.get("kind") == "复盘" and n.meta.get("status") not in ("示例", "example")],
        key=lambda n: n.id,
    )
    deck: list[dict] = []
    for note in revs:
        cid = note.meta.get("chart", "")
        ch = (CHARTS[lang].get(cid) or CHARTS["zh"].get(cid)) if cid else None
        if not ch or len(ch.pillars) != 4 or ch.day is None:
            continue
        fc = FUPAN_CARDS.get(cid, {})
        fc_en = FUPAN_CARDS_EN.get(cid) or FEATURED_EN.get(cid, {})
        src_lbl = _book_chap_label(ch.src, ch.title, lang)
        if lang == "en":
            who = clean_en_text(fc_en.get("who") or ch.meta.get("who") or _gz_line(ch), True)
            quote = clean_en_text(fc_en.get("book", "") or (_excerpt(CHART_EN[cid], 96) if cid in CHART_EN else ""), True)
            pt = clean_en_text(fc_en.get("point_title") or fc_en.get("title", ""), True)
            body = clean_en_text(fc_en.get("point", "") or _excerpt(note.body, 200), True)
            base_foot = f"{GAN_PY[ch.day]} day · {ZHI_PY[ch.month]} month"
        else:
            qs_zh = list(dict.fromkeys(b["quote"] for b in (fc.get("book") or []) if b.get("quote")))
            who = fc.get("who") or ch.meta.get("who") or _gz_line(ch)
            quote = t2s("……".join(qs_zh[:2])) if qs_zh else (_excerpt(t2s(ch.body), 48) if ch.body else "")
            pt = fc.get("point_title", "")
            body = fc.get("point", "") or _excerpt(note.body, 110)
            base_foot = f"{GAN[ch.day]}日 · {ZHI[ch.month]}月"
        foot = " · ".join(x for x in (src_lbl, base_foot) if x)
        href = f"{_site_dir(note.src)[1:]}/"
        deck.append({
            "id": note.id,
            "day": ch.day,
            "href": href,
            "pillars": [[s, b] for s, b in ch.pillars],
            "who": who,
            "quote": quote,
            "pt": pt,
            "body": body,
            "foot": foot,
        })
    return deck


def _fupan_deck_json(lang: str) -> tuple[str, str]:
    raw = json.dumps(_fupan_deck_data(lang), ensure_ascii=False, separators=(",", ":"))
    return raw, hashlib.sha1(raw.encode("utf-8")).hexdigest()[:8]


def _daily_spotlight(page, lang: str) -> str:
    e = html.escape
    here = _src_of(page)
    _, ver = _fupan_deck_json(lang)
    deck_url = f"{_root_base(page, lang)}assets/data/fupan-deck.{lang}.json?v={ver}"

    default_rev = NOTES[lang].get("DTS·04·01·r") or NOTES["zh"].get("DTS·04·01·r")
    fallback_card = _note_card(default_rev, page, lang, show_chapter=True)[0] if default_rev else ""

    tag_lbl = "Today's Case Review" if lang == "en" else "今日同日主复盘"
    reset_lbl = "Today's" if lang == "en" else "回今日"
    shuf_lbl = "Shuffle" if lang == "en" else "换一例"

    left_head = (
        f'<div class="wp-ds-head">'
        f'<span class="wp-ds-tag" data-daily-lbl>{tag_lbl}</span>'
        f'<div class="wp-ds-acts">'
        f'<button type="button" class="wp-ds-reset" data-daily-reset hidden>{reset_lbl}</button>'
        f'<button type="button" class="wp-shuffle-btn" data-daily-shuffle>'
        f'<span class="wp-shuf-ico" aria-hidden="true">↻</span><span>{shuf_lbl}</span></button>'
        f'</div></div>'
    )

    mine_count = len([n for n in _all_mine(lang) if n.meta.get("status") not in ("示例", "example")])
    notes_href = _href(here, "notes.md")
    fupan_href = _href(here, "ditiansui/fupan/index.md")
    duizhao_href = _href(here, "ditiansui/duizhao.md")
    feed_href = f"{notes_href}feed.xml"

    right_tag = "✍️ Recent Notes &amp; Reviews" if lang == "en" else "✍️ 最近收录 · 亲笔批注"
    right_top_more = f"My Notes ({mine_count}) →" if lang == "en" else f"我的批注（{mine_count}）→"
    all_fupan_lbl = f"📖 All {mine_count} reviews →" if lang == "en" else f"📖 全部 {mine_count} 篇复盘 →"
    duizhao_lbl = "⚖️ Paired cases →" if lang == "en" else "⚖️ 毫厘千里对照 →"

    rows_html = []
    for n in _select_recent_mine(lang, 3):
        is_rev = n.meta.get("kind") == "复盘"
        cid = n.meta.get("chart", "")
        ch = (CHARTS[lang].get(cid) or CHARTS["zh"].get(cid)) if cid else None
        fc = FUPAN_CARDS.get(cid, {}) if cid else {}
        fc_en = (FUPAN_CARDS_EN.get(cid) or FEATURED_EN.get(cid, {})) if cid else {}
        src_ref = ch.src if ch else n.src
        title_ref = ch.title if ch else n.title
        src_lbl = _book_chap_label(src_ref, title_ref, lang)
        if is_rev:
            who = (fc_en.get("who") if lang == "en" else fc.get("who")) or (ch.meta.get("who") if ch else "") or n.id
            pt = (fc_en.get("point_title") or fc_en.get("title", "")) if lang == "en" else fc.get("point_title", "")
            summary = pt or _excerpt(n.body, 72 if lang == "zh" else 110)
            href = _href(here, n.src)
        else:
            who = (fc_en.get("who") if lang == "en" else fc.get("who")) or (ch.meta.get("who") if ch else "") or src_lbl
            summary = n.meta.get("rtitle") or (t2s(n.snippet) if n.snippet else _excerpt(n.body, 72 if lang == "zh" else 110))
            href = f"{_href(here, n.src)}#{n.anchor}"
        pl = _pillar_pills(ch.pillars, lang=lang) if ch and len(ch.pillars) == 4 else ""
        rows_html.append(
            f'<a class="wp-ds-row" href="{href}">'
            f'<div class="wp-dsr-main"><div class="wp-dsr-top"><span class="wp-dsr-src">{e(src_lbl)}</span><b>{e(who)}</b></div>'
            f'<div class="wp-dsr-sum">{e(summary)}</div></div>'
            f'<div class="wp-dsr-right">{pl}<span class="wp-ri-arr">→</span></div>'
            f'</a>'
        )

    right_head = (
        f'<div class="wp-ds-head">'
        f'<span class="wp-ds-tag">{right_tag}</span>'
        f'<a class="wp-ds-more" href="{notes_href}">{right_top_more}</a>'
        f'</div>'
    )
    panel_foot = (
        f'<div class="wp-ds-foot">'
        f'<a href="{fupan_href}">{all_fupan_lbl}</a>'
        f'<a href="{duizhao_href}">{duizhao_lbl}</a>'
        f'<a class="wp-rss-link" href="{feed_href}">RSS</a>'
        f'</div>'
    )

    return (
        f'<div class="wp-daily-strip" data-daily-strip data-deck="{e(deck_url)}">'
        f'<div class="wp-daily-col">{left_head}<div class="wp-ds-slot" data-daily-card>{fallback_card}</div></div>'
        f'<div class="wp-daily-col">{right_head}<div class="wp-ds-panel"><div class="wp-ds-rows">{"".join(rows_html)}</div>{panel_foot}</div></div>'
        f'</div>'
    )


def on_page_markdown(markdown, page, config, files, **kw):
    lang = _lang(config)
    page_src = _src_of(page)
    if page_src.startswith("ditiansui/fupan/") and page_src != "ditiansui/fupan/index.md":
        markdown = re.sub(r"(?m)^命例 `DTS·\d\d·\d\d` · 出自", "出自", markdown)
        markdown = re.sub(r"(?m)^Case `DTS·\d\d·\d\d` · from ", "From ", markdown)
        markdown = re.sub(
            r"`(DTS·\d\d·\d\d)`",
            lambda m: _human_chart_ref(m.group(1), lang, include_chap=True),
            markdown,
        )
    pnotes = [n for n in _all_mine(lang) if n.sidecar and n.snippet and n.src == page_src]
    if pnotes:
        markdown = _mount_passage_notes(
            markdown, pnotes, page=page, config=config, lang=lang,
            allow_en_fallback=page.file.src_uri.endswith(".en.md"),
        )

    pool = {n.id: n for n in _all(lang)}

    def repl(m):
        nid = m.group(1)
        note = pool.get(nid) or _parse(m.group(0), page_src, page.title or "")[0]
        return _render(note, page, config, lang)

    markdown = _outside_code(markdown, lambda s: BLOCK.sub(repl, s))
    charts = {c.id: c for c in _charts(lang)}

    def crepl(m):
        ch = charts.get(m.group(1)) or _parse_charts(m.group(0), page_src, page.title or "")[0]
        return _render_chart(ch, page, lang, config=config)

    markdown = _outside_code(markdown, lambda s: CHART.sub(crepl, s))
    for kind in set(re.findall(r"<!-- 命例:(\S+?) -->", markdown)):
        markdown = markdown.replace(f"<!-- 命例:{kind} -->", _chart_index(kind, page, lang))
    if "<!-- 作者徽章 -->" in markdown:
        markdown = markdown.replace("<!-- 作者徽章 -->", '<div data-author-badge="1"></div>')
    if "<!-- 作者简介卡 -->" in markdown:
        markdown = markdown.replace("<!-- 作者简介卡 -->", '<div data-author-bio="1"></div>')
    if "<!-- 最近批注 -->" in markdown:
        markdown = markdown.replace("<!-- 最近批注 -->", '<div data-recent-notes="6"></div>')
    if "<!-- 首页最近批注 -->" in markdown:
        markdown = markdown.replace("<!-- 首页最近批注 -->", '<div data-recent-notes="3"></div>')
    if "<!-- 首页每日选读 -->" in markdown:
        markdown = markdown.replace("<!-- 首页每日选读 -->", '<div data-daily-spotlight="1"></div>')
    if "<!-- 精选复盘 -->" in markdown:
        markdown = markdown.replace("<!-- 精选复盘 -->", '<div data-featured-reviews="6"></div>')
    if "<!-- 注释索引 -->" in markdown:
        markdown = markdown.replace("<!-- 注释索引 -->", '<div data-notes-index="1"></div>')
    if "<!-- 精选批注 -->" in markdown:
        markdown = markdown.replace("<!-- 精选批注 -->", '<div data-featured-notes="1"></div>')
    if "<!-- 精选对照 -->" in markdown:
        markdown = markdown.replace("<!-- 精选对照 -->", '<div data-featured-pairs="all"></div>')
    if "<!-- 首页对照预览 -->" in markdown:
        markdown = markdown.replace("<!-- 首页对照预览 -->", '<div data-featured-pairs="3"></div>')
    for m in set(re.findall(r"<!-- 注释:(\S+?) -->", markdown)):
        markdown = markdown.replace(f"<!-- 注释:{m} -->", f'<div data-concept-notes="{html.escape(m)}"></div>')
    for cid in set(re.findall(r"<!-- 命例卡:(\S+?) -->", markdown)):
        ch = charts.get(cid)
        card = _render_chart(ch, page, lang, embed=True, config=config) if ch else f"`{cid}`"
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


def _split_fupan_h1(html_text: str, page_src: str, lang: str) -> str:
    """Split long case-review <h1> titles into a clean main headline + muted structural subtitle without altering <title> or source markdown."""
    m = re.search(r"<h1([^>]*)>(.*?)</h1>", html_text, flags=re.S)
    if not m:
        return html_text
    attrs, inner = m.group(1), m.group(2)
    if "wp-rv-h1" in attrs:
        return html_text
    hl_m = re.search(r'(<a\s+class="headerlink"[^>]*>.*?</a>)\s*$', inner, flags=re.S)
    hdr_link = hl_m.group(1) if hl_m else ""
    content = inner[:hl_m.start()].strip() if hl_m else inner.strip()

    slug = os.path.basename(page_src)[:-3]
    cid = "DTS·" + slug.replace("-", "·")

    if lang == "en":
        idx = content.find(" (")
        if idx <= 0 or not content.endswith(")"):
            return html_text
        prefix_html = content[:idx].strip()
        sub_html = content[idx + 2:-1].strip()
        who_en = clean_en_text((FUPAN_CARDS_EN.get(cid) or {}).get("who", ""), True)
        if who_en:
            m_par = re.search(r"(\s*\([^)]{1,26}\))$", html.escape(who_en))
            who_html = (
                html.escape(who_en)[:m_par.start()] + f'<span class="nw">{m_par.group(1)}</span>'
                if (m_par and m_par.start() > 0)
                else html.escape(who_en)
            )
            main_html = f"{prefix_html} · {who_html}"
        else:
            main_html = prefix_html
    else:
        idx = content.find("（")
        if idx <= 0 or not content.endswith("）"):
            return html_text
        prefix_html = content[:idx].strip()
        sub_html = content[idx + 1:-1].strip()
        who_zh = (FUPAN_CARDS.get(cid) or {}).get("who", "")
        if who_zh:
            esc_w = html.escape(who_zh)
            m_par = re.search(r"(（[^）]{1,14}）)$", esc_w)
            who_html = (
                esc_w[:m_par.start()] + f'<span class="nw">{m_par.group(1)}</span>'
                if (m_par and m_par.start() > 0)
                else esc_w
            )
            main_html = f"{prefix_html} · {who_html}"
        else:
            main_html = prefix_html

    cls_attr = re.sub(r'class="([^"]*)"', r'class="\1 wp-rv-h1"', attrs) if 'class="' in attrs else f'{attrs} class="wp-rv-h1"'
    new_h1 = (
        f'<h1{cls_attr}>'
        f'<span class="wp-rv-h1-main">{main_html}{hdr_link}</span>'
        f'<span class="wp-rv-h1-sub">{sub_html}</span>'
        f'</h1>'
    )
    return html_text[:m.start()] + new_h1 + html_text[m.end():]


def _chapter_chart_nav(page_src: str, lang: str) -> str:
    """Compact chart quick-jump strip at the top of classical chapter pages (outside .sc-simp/.sc-trad)."""
    ch_list = sorted([c for c in CHARTS["zh"].values() if c.src == page_src], key=lambda c: c.order)
    if len(ch_list) < 2:
        return ""
    e = html.escape
    revs_set = {
        n.meta.get("chart")
        for n in _all_mine(lang)
        if n.meta.get("kind") == "复盘" and n.meta.get("chart")
    }
    sidecar_set = {
        n.meta.get("chart")
        for n in _all_mine(lang)
        if n.sidecar and n.meta.get("chart")
    }
    pills = []
    for ch in ch_list:
        num_s = ch.id.split("·")[-1].lstrip("0") or "1"
        has_rev = ch.id in revs_set
        has_side = (not has_rev) and (ch.id in sidecar_set)
        if lang == "en":
            who_en = clean_en_text((FUPAN_CARDS_EN.get(ch.id) or {}).get("who", ""), True)
            short_en = re.sub(r"^(?:A|An|The)\s+", "", re.sub(r"\s*\(.*?\)", "", who_en).strip(), flags=re.I)
            if short_en and len(short_en) <= 18:
                pill_txt = short_en
            elif len(ch.pillars) == 4:
                pill_txt = f"{GAN_PY[ch.pillars[2][0]]}-{ZHI_PY[ch.pillars[2][1]]}"
            else:
                pill_txt = ""
            p_str = " ".join(f"{GAN_PY[s]}-{ZHI_PY[b]}" for s, b in ch.pillars)
            tip = f"Case {num_s}" + (f" · {p_str}" if p_str else "") + (f" · {who_en}" if who_en else "") + (" (Reviewed)" if has_rev else "")
        else:
            who_zh = t2s(ch.meta.get("who") or (FUPAN_CARDS.get(ch.id) or {}).get("who") or "")
            short_zh = re.sub(r"（.*?）", "", who_zh).strip()
            if short_zh and len(short_zh) <= 6:
                pill_txt = short_zh
            elif len(ch.pillars) == 4:
                pill_txt = GAN[ch.pillars[2][0]] + ZHI[ch.pillars[2][1]]
            else:
                pill_txt = ""
            p_str = " ".join(GAN[s] + ZHI[b] for s, b in ch.pillars)
            tip = f"第 {num_s} 例" + (f" · {p_str}" if p_str else "") + (f" · {who_zh}" if who_zh else "") + ("（已复盘）" if has_rev else "")

        mark = '<i>✍️</i>' if has_rev else ('<div class="anno anno-mine ml-cn-side">✍️</div>' if has_side else "")
        txt_span = f"<span>{e(pill_txt)}</span>" if pill_txt else ""
        pills.append(
            f'<a class="ml-cn-pill{" has-mine" if has_rev else ""}" href="#{ch.anchor}" title="{e(tip, quote=True)}">'
            f'<b>{num_s}</b>{txt_span}{mark}</a>'
        )

    n_rev = sum(1 for c in ch_list if c.id in revs_set)
    if len(ch_list) > 35:
        if lang == "en":
            sum_lbl = f"Jump to any of the {len(ch_list)} recorded charts in this volume" + (f" ({n_rev} reviewed)" if n_rev else "")
        else:
            sum_lbl = f"展开本集 {len(ch_list)} 例命盘速览跳转" + (f"（✍️ {n_rev} 篇已复盘）" if n_rev else "")
        return (
            f'<details class="ml-chap-nav ml-chap-nav-fold">'
            f'<summary>{e(sum_lbl)}</summary>'
            f'<div class="ml-cn-list">{"".join(pills)}</div>'
            f'</details>\n'
        )

    if lang == "en":
        aria_lbl = "Charts in this chapter"
        head_lbl = f"<b>{len(ch_list)} cases</b>" + (f"<em>✍️ {n_rev} reviewed</em>" if n_rev else "")
    else:
        aria_lbl = "本篇命例速览"
        head_lbl = f"<b>本篇 {len(ch_list)} 例</b>" + (f"<em>✍️ {n_rev} 篇复盘</em>" if n_rev else "")
    return (
        f'<nav class="ml-chap-nav" aria-label="{aria_lbl}">'
        f'<span class="ml-cn-head">{head_lbl}</span>'
        f'<div class="ml-cn-list">{"".join(pills)}</div>'
        f'</nav>\n'
    )


def on_page_content(html_text, page, config, files, **kw):
    """Inject featured/notes cards after markdown parsing, and build a simplified reading copy for traditional texts."""
    lang = _lang(config)
    if '<div data-author-badge="1"></div>' in html_text:
        html_text = html_text.replace('<div data-author-badge="1"></div>', _author_badge(page, lang))
    if '<div data-author-bio="1"></div>' in html_text:
        html_text = html_text.replace('<div data-author-bio="1"></div>', _author_bio_card(page, lang))
    if '<div data-recent-notes="6"></div>' in html_text:
        html_text = html_text.replace('<div data-recent-notes="6"></div>', _recent_notes(page, lang, limit=6, compact=False))
    if '<div data-recent-notes="3"></div>' in html_text:
        html_text = html_text.replace('<div data-recent-notes="3"></div>', _recent_notes(page, lang, limit=3, compact=True))
    if '<div data-daily-spotlight="1"></div>' in html_text:
        html_text = html_text.replace('<div data-daily-spotlight="1"></div>', _daily_spotlight(page, lang))
    if '<div data-featured-reviews="6"></div>' in html_text:
        html_text = html_text.replace('<div data-featured-reviews="6"></div>', _featured_notes(page, lang, limit=6, reviews_only=True))
    if '<div data-featured-notes="1"></div>' in html_text:
        html_text = html_text.replace('<div data-featured-notes="1"></div>', _featured_notes(page, lang, limit=4, reviews_only=False))
    if '<div data-featured-pairs="all"></div>' in html_text:
        html_text = html_text.replace('<div data-featured-pairs="all"></div>', _featured_pairs(page, lang, limit=0))
    if '<div data-featured-pairs="3"></div>' in html_text:
        html_text = html_text.replace('<div data-featured-pairs="3"></div>', _featured_pairs(page, lang, limit=3))
    if '<div data-notes-index="1"></div>' in html_text:
        html_text = html_text.replace('<div data-notes-index="1"></div>', _notes_index(page, lang))
    for full_tag, concept_esc in re.findall(r'(<div data-concept-notes="([^"]+)"></div>)', html_text):
        html_text = html_text.replace(full_tag, _concept_notes_grid(html.unescape(concept_esc), page, lang))
    page_src = _src_of(page)
    if page_src.startswith("ditiansui/fupan/") and page_src != "ditiansui/fupan/index.md":
        html_text = _split_fupan_h1(html_text, page_src, lang)
    en_banner = ""
    if lang == "en":
        if re.match(r"^ditiansui/(?:tongshen|liuqin)/\d+-.*\.md$", page_src):
            en_banner = (
                '<div class="wp-en-edition-note">'
                '<strong>📖 Classical Chinese Edition</strong> — The verse and commentary on this page are presented in the collated Chinese base text '
                '(toggle <b>Simplified</b> / <b>Traditional</b> below). Every chart block shows romanized stems, branches, and ten-role labels; '
                'translated commentaries and full case reviews (<code>✍️ My case review →</code>) appear under each reviewed chart.'
                '</div>'
            )
        elif page_src == "qianli/01-diyiji.md":
            en_banner = (
                '<div class="wp-en-edition-note">'
                '<strong>📖 Classical Casebook (Chart Data)</strong> — Because Wei Qianli\'s 1935 text remains in copyright, this volume records verified '
                'pillars, Dayun cycles, and brief quotations only, with romanized pillar headers and ten-role labels added for English readers. '
                'See the <a href="../">Qianli Minggao overview</a> for bibliographic and collation notes.'
                '</div>'
            )

    if str(page.meta.get("底本", "")) not in ("繁体", "繁"):
        extra_top = "\n".join(x for x in (en_banner, _chapter_chart_nav(page_src, lang).strip() if page_src == "qianli/01-diyiji.md" else "") if x)
        if extra_top:
            m_h1 = re.search(r"</h1>", html_text)
            if m_h1:
                pos = m_h1.end()
                html_text = html_text[:pos] + "\n" + extra_top + html_text[pos:]
            else:
                html_text = extra_top + "\n" + html_text
        return html_text
    L = CL[_lang(config)]
    simp = _rewrite(html_text, t2s)
    trad = _rewrite(html_text, lambda x: x, strip_ids=True)
    head_banner = (en_banner + "\n") if en_banner else ""
    chap_nav = _chapter_chart_nav(page_src, lang)
    return (f'{head_banner}<div class="sc-bar" role="group" aria-label="{L["sc"]}">'
            f'<button type="button" class="sc-on" data-sc="simp">{L["simp"]}</button>'
            f'<button type="button" class="sc-on-off" data-sc="trad">{L["trad"]}</button></div>\n'.replace(' class="sc-on-off"', "")
            + f'{chap_nav}<div class="sc sc-simp">{simp}</div>\n<div class="sc sc-trad" hidden>{trad}</div>')



# ---------------------------------------------------------------------------
# 命例 Charts
# ---------------------------------------------------------------------------

CHART = re.compile(r"^::: *命例 +(\S+)[ \t]*\n(.*?)\n---[ \t]*\n(.*?)\n:::[ \t]*$", re.M | re.S)
CKEYS = {"书": "book", "页": "page", "人物": "who", "造": "sex", "四柱": "pillars", "大运": "luck",
         "起运": "start", "格局": "geju", "用神": "yong", "原文": "textkind", "扫描": "scan"}
GAN, ZHI = "甲乙丙丁戊己庚辛壬癸", "子丑寅卯辰巳午未申酉戌亥"
GAN_PY = ["Jia", "Yi", "Bing", "Ding", "Wu", "Ji", "Geng", "Xin", "Ren", "Gui"]
ZHI_PY = ["Zi", "Chou", "Yin", "Mao", "Chen", "Si", "Wu", "Wei", "Shen", "You", "Xu", "Hai"]
WX = "木火土金水"
TEN = [["比肩", "劫财"], ["食神", "伤官"], ["偏财", "正财"], ["七杀", "正官"], ["偏印", "正印"]]
TEN_EN = [["Bijian", "Jiecai"], ["Shishen", "Shangguan"], ["Piancai", "Zhengcai"], ["Qisha", "Zhengguan"], ["Pianyin", "Zhengyin"]]
MONTHS = [2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 0, 1]          # 月令 order: 寅 … 丑

CL = {
    "zh": {"geju": "格局", "yong": "用神", "agree": "与书", "pos": ["年", "月", "日", "时"], "luck": "大运",
           "day": "日主", "book": "书中", "mine": "批注", "none": "未批注", "reviewed": "已复盘（未标格局）", "male": "乾造", "female": "坤造",
           "excerpt": "节选 · 全文见原书扫描", "dataonly": "仅录盘面 · 原文见原书扫描", "scan": "原书扫描 ↗", "month": "月", "total": "共 {n} 例 · 覆盖 {k} / 120 格",
           "who": "人物", "id": "编号", "where": "出处", "pillars": "四柱", "cell": "日干 · 月令",
           "nochart": "暂无命例。", "nodiff": "暂无与书不同的判断。", "warn": "书中如此，照录",
           "pg": "底本页码", "sc": "文字", "simp": "简体", "trad": "繁体 · 底本原貌", "review": "✍️ 我的复盘",
           "draft_review": "补编草稿（待审）", "inbook": "在原书中的位置"},
    "en": {"geju": "Configuration", "yong": "Yongshen", "agree": "vs. book", "pos": ["Year", "Month", "Day", "Hour"],
           "luck": "Dayun", "day": "Day stem", "book": "book", "mine": "mine", "none": "not yet annotated", "reviewed": "reviewed (no configuration label yet)",
           "male": "male", "female": "female", "excerpt": "Excerpt · full text in the scan", "dataonly": "Chart data only · text in the scan", "scan": "Scan of the original ↗",
           "month": "", "total": "{n} charts · {k} / 120 cells covered", "who": "Person", "id": "ID",
           "where": "Source", "pillars": "Pillars", "cell": "Day stem · month", "nochart": "No charts yet.",
           "nodiff": "No disagreements with the books yet.", "warn": "as printed",
           "pg": "page in the base edition", "sc": "Script", "simp": "Simplified", "trad": "Traditional · as printed",
           "review": "✍️ My case review", "draft_review": "Supplementary draft", "inbook": "In the book",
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
    """My latest own note on this chart, if any (excluding unreviewed supplementary drafts)."""
    mine = [n for n in _all_mine(lang) if n.meta.get("chart") == ch.id]
    out = {"note": None}
    for n in sorted(mine, key=lambda n: (n.meta.get("date", ""), n.id)):
        out["note"] = n
        for k in ("geju", "yong", "agree"):
            if n.meta.get(k):
                out[k] = n.meta[k]
    return out


def _effective(ch: Chart, lang: str, key: str = "geju"):
    """(label, source). Cross-book grouping uses only my own labels: each book has its own
    system of pattern names, so a book's label is shown for reference but never used as a group."""
    j = _judgement(ch, lang)
    if j.get(key):
        return j[key], "mine"
    if j.get("note") is not None:   # reviewed by me, no pattern label given yet
        return CL[lang]["reviewed"], "reviewed"
    return CL[lang]["none"], "none"


ZHI_WX = [4, 2, 0, 0, 2, 1, 1, 2, 3, 3, 2, 4]   # 子水 丑土 寅卯木 辰土 巳午火 未土 申酉金 戌土 亥水


def _render_chart(ch: Chart, page, lang: str, embed: bool = False, config=None) -> str:
    L = CL[lang]
    here = _src_of(page)
    home = f"{_href(here, ch.src)}#{ch.anchor}" if embed else f"#{ch.anchor}"
    if embed:
        id_lbl = "Book chart" if lang == "en" else "原书命盘"
    else:
        id_lbl = _human_chart_ref(ch.id, lang, include_chap=False)
    head = [f'<a class="anno-id" href="{home}">{html.escape(id_lbl)}</a>']
    if lang == "en":
        who_en = (FUPAN_CARDS_EN.get(ch.id) or FEATURED_EN.get(ch.id, {})).get("who", "")
        if who_en:
            head.append(f'<span class="ml-who">{html.escape(clean_en_text(who_en, True))}</span>')
    elif ch.meta.get("who"):
        head.append(f'<span class="ml-who">{html.escape(ch.meta["who"])}</span>')
    if ch.meta.get("sex") in ("乾", "坤"):
        head.append(f'<span class="ml-tag">{L["male"] if ch.meta["sex"] == "乾" else L["female"]}</span>')
    if ch.day is not None:
        cell_txt = (f'{GAN_PY[ch.day]} day · {ZHI_PY[ch.month]} month'
                    if lang == "en" else f'{GAN[ch.day]} · {ZHI[ch.month]}{L["month"]}')
        head.append(f'<span class="ml-tag ml-cell">{cell_txt}</span>')
    if lang == "zh" and ch.meta.get("page"):
        head.append(f'<span class="ml-page">{html.escape(ch.meta.get("book", ""))} {html.escape(ch.meta["page"])}</span>')
    grid = ""
    if len(ch.pillars) == 4:
        d = ch.day
        ten_tbl = TEN_EN if lang == "en" else TEN
        cols = []
        for i, (s, b) in enumerate(ch.pillars):
            if i == 2:
                god = L["day"]
            else:
                df, dp = (s // 2 - d // 2) % 5, int(s % 2 != d % 2)
                god = ten_tbl[df][dp]
            py_sub = f'<span class="ml-py">{GAN_PY[s]}-{ZHI_PY[b]}</span>' if lang == "en" else ""
            cols.append(f'<div class="ml-col{" ml-day" if i == 2 else ""}"><small>{L["pos"][i]}</small>'
                        f'<b class="wx{s // 2}">{GAN[s]}</b><b class="wx{ZHI_WX[b]}">{ZHI[b]}</b>{py_sub}<em>{god}</em></div>')
        grid = f'<div class="ml-grid">{"".join(cols)}</div>'
    luck = ""
    if ch.luck:
        try:
            a0 = int(re.sub(r"\D", "", ch.meta.get("start", "")) or 0)
        except ValueError:
            a0 = 0
        def _luck_show(x):
            if lang == "en" and isinstance(x, tuple) and len(x) == 2:
                return f"{GAN_PY[x[0]]}-{ZHI_PY[x[1]]}"
            return _show(x)
        cells = "".join(f'<span><small>{a0 + 10 * k if a0 else ""}</small>{_luck_show(x)}</span>' for k, x in enumerate(ch.luck))
        luck = f'<div class="ml-luck"><b>{L["luck"]}</b>{cells}</div>'
    warn = "".join(f'<div class="ml-warn">⚠ {html.escape(w)}（{L["warn"]}）</div>' for w in ch.warnings) if lang == "zh" else ""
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
    ext = [n for n in _all(lang) if n.meta.get("chart") == ch.id and n.src != here and (n.meta.get("kind") == "复盘" or not n.sidecar)]
    own = sorted([n for n in ext if _is_mine(n)], key=lambda n: (n.meta.get("date", ""), n.id))
    if own:
        note = own[-1]
        foot.append(f'<a class="ml-review" href="{_href(here, note.src)}#{note.anchor}">{L["review"]} →</a>')
    if embed:
        foot.append(f'<a href="{home}">{L["inbook"]} →</a>')
    footer = f'<div class="anno-foot">{" · ".join(foot)}</div>' if foot else ""
    rel_bar = _chart_rel_html(ch, here, lang) if (not embed and here.startswith("ditiansui/")) else ""
    ident = "" if embed else f' id="{ch.anchor}"'
    body = f'<div class="ml-body" markdown>\n{t2s(ch.body) if embed else ch.body}\n</div>'
    tr = CHART_EN.get(ch.id) if lang == "en" else None
    if tr:      # English site: the translation, then collapsed original Chinese text
        tr = f'<div class="ml-tr" markdown>\n{tr}\n</div>'
        orig_block = (
            f'<details class="ml-orig" markdown>\n'
            f'<summary>{L["orig"]}</summary>\n'
            f'{body}\n'
            f'</details>'
        )
        body = (f'<div class="ml-lab">{L["tr"]}</div>\n{tr}\n\n{orig_block}' if embed
                else f'{orig_block}\n\n<div class="ml-lab">{L["tr"]}</div>\n{tr}')
    card = (f'<div class="mingli"{ident} data-id="{html.escape(ch.id)}" markdown>\n'
            f'<div class="anno-head">{"".join(head)}</div>\n{grid}{luck}{xp}{warn}\n\n'
            f'{body}\n\n{rel_bar}{footer}\n</div>')
    cnotes = sorted(
        [n for n in _all_mine(lang) if n.sidecar and not n.snippet and n.meta.get("chart") == ch.id],
        key=lambda n: (n.meta.get("date", ""), n.id),
    )
    if cnotes and config is not None:
        card += "".join("\n\n" + _render(n, page, config, lang, embed=embed) for n in cnotes)
    return card


def _chart_rel_html(ch: Chart, here: str, lang: str) -> str:
    """原书章节命例卡底部的双向关联命例条（不改底本文件，构建时动态注入）。"""
    if not DUIZHAO_GROUPS:
        return ""
    e = html.escape
    revs_by_cid = {
        n.meta.get("chart"): n
        for n in _all_mine(lang)
        if n.meta.get("kind") == "复盘" and n.meta.get("chart")
    }
    dz_base = _href(here, "ditiansui/duizhao.md")
    items = []
    for g in DUIZHAO_GROUPS:
        cids = g.get("charts") or []
        if ch.id not in cids:
            continue
        gid_anc = _anchor(g.get("id", ""))
        dz_link = f"{dz_base}#{gid_anc}" if gid_anc else dz_base
        partners_html = []
        for pid in cids:
            if pid == ch.id:
                continue
            if pid in CHARTS["zh"]:
                pch = CHARTS["zh"][pid]
                ch_zh = t2s(pch.title)
                ch_disp = NAV_EN.get(ch_zh, ch_zh) if lang == "en" else f"《{ch_zh}》"
                p_href = f"{_href(here, pch.src)}#{pch.anchor}" if pch.src != here else f"#{pch.anchor}"
                if lang == "en":
                    p_who = clean_en_text(
                        (FUPAN_CARDS_EN.get(pid) or {}).get("who")
                        or (DUIZHAO_SUMMARIES.get(pid) or {}).get("who_en")
                        or _human_chart_ref(pid, "en", include_chap=False),
                        True,
                    )
                    lbl = f"{ch_disp} · {p_who}" if pch.src != here else p_who
                else:
                    p_who = t2s(
                        (FUPAN_CARDS.get(pid) or {}).get("who")
                        or (DUIZHAO_SUMMARIES.get(pid) or {}).get("who_zh")
                        or pch.meta.get("who")
                        or _human_chart_ref(pid, "zh", include_chap=False)
                    )
                    lbl = f"{ch_disp}{p_who}" if pch.src != here else p_who
                p_part = f'<a href="{e(p_href)}">{e(lbl)}</a>'
                if pid in revs_by_cid:
                    rn = revs_by_cid[pid]
                    rv_lbl = "review" if lang == "en" else "复盘"
                    p_part += f' <a href="{e(_href(here, rn.src))}">[{rv_lbl}]</a>'
                partners_html.append(p_part)
            elif pid in DUIZHAO_VIRTUAL:
                v = DUIZHAO_VIRTUAL[pid]
                vlbl = clean_en_text(v.get("who_en") or "Twin brother", True) if lang == "en" else (v.get("who_zh") or "孪生弟盘")
                partners_html.append(f'<a href="{e(dz_link)}">{e(vlbl)}</a>')
        if not partners_html:
            continue
        said_lbl = (
            clean_en_text(g.get("said_en") or _said_en_label(g.get("said", "")), True)
            if lang == "en" else (g.get("said") or "关联对照")
        )
        hub_lbl = "Paired hub ↗" if lang == "en" else "对照专题 ↗"
        sep = ", " if lang == "en" else "、"
        items.append(
            f'<span class="ml-rel-item">{sep.join(partners_html)}'
            f'<small>（{e(said_lbl)} · <a href="{e(dz_link)}">{hub_lbl}</a>）</small></span>'
        )
    if not items:
        return ""
    head = "🔗 Related charts:" if lang == "en" else "🔗 关联命例："
    joiner = " · "
    return f'<div class="ml-rel"><b>{head}</b>{joiner.join(items)}</div>\n'


def on_post_build(config, **kw):
    """Export assets/charts.json (for the Play tool) and read-only provenance-tagged assets/data/annotations.json."""
    import json
    by_chart = {}
    for n in sorted(_all("zh"), key=lambda n: (_is_mine(n), n.meta.get("kind") == "复盘", n.meta.get("date", ""), n.id)):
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

    data_out = os.path.join(out, "data")
    os.makedirs(data_out, exist_ok=True)
    anno_rows = []
    for n in sorted(NOTES["zh"].values(), key=lambda x: (x.meta.get("date", ""), x.id)):
        layer = _provenance_layer(n)
        if layer == "example":
            continue
        prov = n.history_path or f"docs/{n.src}"
        if n.id in VERIFIED_REVIEWS and not n.sidecar:
            prov = f"{prov} (verified: annotations/verified_reviews.yml)"
        sdir = _site_dir(n.src)
        url = f"{sdir}/#{n.anchor}" if sdir != "/" else f"/#{n.anchor}"
        anno_rows.append({
            "id": n.id,
            "layer": layer,
            "provenance": prov,
            "book": n.src.split("/", 1)[0] if "/" in n.src else "",
            "src": n.src,
            "anchor": n.anchor,
            "url": url,
            "has_en": n.id in NOTES["en"],
            "kind": n.meta.get("kind", ""),
            "date": n.meta.get("date", ""),
            "chart": n.meta.get("chart", ""),
            "geju": n.meta.get("geju", ""),
            "yong": n.meta.get("yong", ""),
            "agree": n.meta.get("agree", ""),
            "concepts": n.concepts,
            "structure_tags": n.structure_tags,
            "related_charts": n.related_charts,
        })
    with open(os.path.join(data_out, "annotations.json"), "w", encoding="utf-8") as f:
        json.dump(anno_rows, f, ensure_ascii=False, separators=(",", ":"))
    for dl in ("zh", "en"):
        raw_deck, _ = _fupan_deck_json(dl)
        with open(os.path.join(data_out, f"fupan-deck.{dl}.json"), "w", encoding="utf-8") as f:
            f.write(raw_deck)

    def _write_feed(feed_dir: str, feed_lang: str, site_base: str):
        os.makedirs(feed_dir, exist_ok=True)
        is_en_feed = feed_lang == "en"
        feed_items = [n for n in _select_recent_mine(feed_lang, 25) if n.meta.get("status") not in ("示例", "example")]
        latest_dt = max((n.meta.get("date", "") for n in feed_items), default="2026-12-10") or "2026-12-10"
        xe = lambda s: html.escape(str(s or ""), quote=False)
        xa = lambda s: html.escape(str(s or ""), quote=True)
        entries = []
        for n in feed_items:
            cid = n.meta.get("chart", "")
            ch = (CHARTS[feed_lang].get(cid) or CHARTS["zh"].get(cid)) if cid else None
            fc = FUPAN_CARDS.get(cid, {}) if cid else {}
            fc_en = (FUPAN_CARDS_EN.get(cid) or FEATURED_EN.get(cid, {})) if cid else {}
            src_ref = ch.src if ch else n.src
            title_ref = ch.title if ch else n.title
            src_lbl = _book_chap_label(src_ref, title_ref, feed_lang)
            if n.meta.get("kind") == "复盘":
                who = (fc_en.get("who") if is_en_feed else fc.get("who")) or (ch.meta.get("who") if ch else "") or (_gz_line(ch) if ch else src_lbl)
                pt = (fc_en.get("point_title") or fc_en.get("title", "")) if is_en_feed else fc.get("point_title", "")
                summary = (fc_en.get("point", "") if is_en_feed else fc.get("point", "")) or _excerpt(n.body, 180)
                if is_en_feed:
                    who = clean_en_text(who, True)
                    pt = clean_en_text(pt, True)
                    summary = clean_en_text(summary, True)
                entry_title = f"{who} — {pt or src_lbl}"
            else:
                pt = n.meta.get("rtitle", "")
                summary = _excerpt(n.body, 180)
                if is_en_feed:
                    pt = clean_en_text(pt, True)
                    summary = clean_en_text(summary, True)
                entry_title = f"{src_lbl} — {pt}" if pt else src_lbl
            sdir = _site_dir(n.src)
            path_part = "/" if sdir == "/" else f"{sdir}/"
            if n.meta.get("kind") == "复盘":
                entry_url = f"{site_base}{path_part}"
            else:
                entry_url = f"{site_base}{path_part}#{n.anchor}"
            dt = n.meta.get("date", "") or latest_dt
            entries.append(
                f'  <entry>\n'
                f'    <title>{xe(entry_title)}</title>\n'
                f'    <id>{xe(entry_url)}</id>\n'
                f'    <link href="{xa(entry_url)}"/>\n'
                f'    <updated>{xe(dt)}T00:00:00Z</updated>\n'
                f'    <category term="{xe(src_lbl)}"/>\n'
                f'    <summary>{xe(f"{src_lbl} · {summary}")}</summary>\n'
                f'  </entry>'
            )
        feed_title = "Worlds & Patterns — My Notes (Dekun Sun)" if is_en_feed else "Worlds & Patterns — 我的批注（Dekun Sun）"
        feed_sub = (
            "Recent signed Bazi classical marginalia and case reviews by Dekun Sun."
            if is_en_feed else
            "Dekun Sun 对《滴天髓》《千里命稿》等命理古籍的最近亲笔批注与命例复盘。"
        )
        feed_xml = (
            '<?xml version="1.0" encoding="utf-8"?>\n'
            '<feed xmlns="http://www.w3.org/2005/Atom">\n'
            f'  <title>{xe(feed_title)}</title>\n'
            f'  <subtitle>{xe(feed_sub)}</subtitle>\n'
            f'  <link href="{xa(site_base)}/notes/feed.xml" rel="self"/>\n'
            f'  <link href="{xa(site_base)}/notes/"/>\n'
            f'  <id>{xa(site_base)}/notes/</id>\n'
            f'  <updated>{xe(latest_dt)}T00:00:00Z</updated>\n'
            '  <author><name>Dekun Sun</name><uri>https://ai4s.fyi</uri></author>\n'
            + "\n".join(entries)
            + "\n</feed>\n"
        )
        with open(os.path.join(feed_dir, "feed.xml"), "w", encoding="utf-8") as f:
            f.write(feed_xml)

    if os.path.basename(os.path.normpath(config["site_dir"])) == "en":
        _write_feed(os.path.join(config["site_dir"], "notes"), "en", "https://sundekun.com/en")
    else:
        _write_feed(os.path.join(config["site_dir"], "notes"), "zh", "https://sundekun.com")
        en_dir = os.path.join(config["site_dir"], "en")
        if os.path.isdir(en_dir):
            _write_feed(os.path.join(en_dir, "notes"), "en", "https://sundekun.com/en")
            sm_root = os.path.join(config["site_dir"], "sitemap.xml")
            sm_en = os.path.join(en_dir, "sitemap.xml")
            if os.path.isfile(sm_root) and not os.path.isfile(sm_en):
                import shutil
                shutil.copyfile(sm_root, sm_en)


def _chart_link(ch: Chart, page) -> str:
    return f"{_rel(_src_of(page), ch.src)}#{ch.anchor}"


def _chart_who_disp(ch: Chart, lang: str) -> str:
    if lang == "en":
        fc_en = FUPAN_CARDS_EN.get(ch.id) or FEATURED_EN.get(ch.id) or {}
        if fc_en.get("who"):
            return clean_en_text(fc_en["who"], True)
    return ch.meta.get("who", "")


def _gz_py_line(c: Chart) -> str:
    return " ".join(f"{GAN_PY[s]}-{ZHI_PY[b]}" for s, b in c.pillars)


def _label_html(ch: Chart, lang: str) -> str:
    label, src = _effective(ch, lang)
    j = _judgement(ch, lang)
    out = (f'<span class="ml-src ml-src-mine">{"批" if lang == "zh" else "A"}</span> ' if src == "mine" else "") + html.escape(label)
    if j.get("agree") in ("异", "differ"):
        diff_txt = "differs" if lang == "en" else "异"
        out += f' <span class="ml-diff">{diff_txt}</span>'
    if ch.meta.get("geju"):
        sep = "：" if lang == "zh" else ": "
        out += f' <span class="ml-src">{"书" if lang == "zh" else "book"}{sep}{html.escape(ch.meta["geju"])}</span>'
    return out


def _chart_index(kind: str, page, lang: str) -> str:
    L = CL[lang]
    e = html.escape
    charts = [c for c in _charts(lang) if c.day is not None]
    if not charts:
        return L["nochart"]
    if kind == "日干月令":
        cell = {}
        for c in charts:
            cell.setdefault((c.day, c.month), []).append(c)
        if lang == "en":
            head = "".join(f"<th>{ZHI_PY[b]}<small>M{k + 1} · {ZHI[b]}</small></th>" for k, b in enumerate(MONTHS))
        else:
            head = "".join(f"<th>{ZHI[b]}<small>M{k + 1}</small></th>" for k, b in enumerate(MONTHS))
        rows = []
        for s in range(10):
            tds = []
            for b in MONTHS:
                cs = cell.get((s, b))
                tds.append(f'<td class="on wx{s // 2}"><a href="#g-{s}-{b}">{len(cs)}</a></td>' if cs else "<td>·</td>")
            stem_hdr = f"{GAN_PY[s]} {GAN[s]}" if lang == "en" else GAN[s]
            rows.append(f'<tr><th class="wx{s // 2}">{stem_hdr}</th>{"".join(tds)}</tr>')
        total = L["total"].format(n=len(charts), k=len(cell))
        groups = []
        for s in range(10):
            for b in MONTHS:
                if (s, b) in cell:
                    items = "".join(
                        f'<li><a href="{_href(_src_of(page), c.src)}#{c.anchor}">{e(_human_chart_ref(c.id, lang, include_book=True))}</a> {e(_chart_who_disp(c, lang))}'
                        f' · {(_gz_py_line(c) if lang == "en" else _gz_line(c))} · {_label_html(c, lang)}</li>'
                        for c in cell[(s, b)]
                    )
                    grp_lbl = (f'{GAN_PY[s]} {GAN[s]} · {ZHI_PY[b]} {ZHI[b]}'
                               if lang == "en" else f'{GAN[s]} · {ZHI[b]}{L["month"]}')
                    groups.append(f'<div class="ml-group" id="g-{s}-{b}"><b>{grp_lbl}</b><ul>{items}</ul></div>')
        fold_lbl = (
            f'Expand grouped chart lists ({len(cell)} / 120 cells — or click any count above to jump)'
            if lang == "en" else
            f'展开按「日干 × 月令」分组明细（{len(cell)} / 120 格，点击上方数字也可直达）'
        )
        return (
            f'<div class="ml-index"><div class="ml-count">{total}</div>'
            f'<div class="ml-scroll"><table class="ml-table"><thead><tr><th>{L["cell"]}</th>{head}</tr></thead>'
            f'<tbody>{"".join(rows)}</tbody></table></div></div>\n'
            f'<details class="wp-charts-fold" data-charts-cells>'
            f'<summary>{fold_lbl}</summary>'
            f'<div class="wp-charts-fold-body">{"".join(groups)}</div>'
            f'</details>'
        )
    if kind == "格局":
        groups = {}
        for c in charts:
            groups.setdefault(_effective(c, lang)[0], []).append(c)
        out = []
        for label in sorted(groups, key=lambda k: (k == L["none"], k == L["reviewed"], k)):
            items = "".join(
                f'<li><a href="{_href(_src_of(page), c.src)}#{c.anchor}">{e(_human_chart_ref(c.id, lang, include_book=True))}</a> {e(_chart_who_disp(c, lang))}'
                f' · {(_gz_py_line(c) if lang == "en" else _gz_line(c))} · {_label_html(c, lang)}</li>'
                for c in groups[label]
            )
            out.append(f'<div class="ml-group"><b>{e(label)}</b> <small>{len(groups[label])}</small><ul>{items}</ul></div>')
        fold_lbl = (
            f'Expand configuration groups ({len(groups)} groups across {len(charts)} charts)'
            if lang == "en" else
            f'展开按格局分组明细（共 {len(groups)} 组 · {len(charts)} 例）'
        )
        return (
            f'<details class="wp-charts-fold" data-charts-geju>'
            f'<summary>{fold_lbl}</summary>'
            f'<div class="wp-charts-fold-body">{"".join(out)}</div>'
            f'</details>'
        )
    if kind == "分歧":
        rows = []
        for c in charts:
            j = _judgement(c, lang)
            if j.get("agree") in ("异", "differ"):
                n = j["note"]
                n_lbl = (("Read review →" if lang == "en" else "读复盘 →")
                         if n.meta.get("kind") == "复盘"
                         else ("Read note →" if lang == "en" else "读批注 →"))
                rows.append(f'| [{_human_chart_ref(c.id, lang, include_book=True)}]({_chart_link(c, page)}) | {_chart_who_disp(c, lang)} | '
                            f'{c.meta.get("geju", "—")} / {c.meta.get("yong", "—")} | '
                            f'{j.get("geju", "—")} / {j.get("yong", "—")} | '
                            f'[{n_lbl}]({_rel(_src_of(page), n.src)}#{n.anchor}) |')
        if not rows:
            return L["nodiff"]
        hdr = ("| 出处 | 人物 | 书中 格局 / 用神 | 批注 格局 / 用神 | 注释 |" if lang == "zh"
               else "| Source | Person | Book: Geju / Yongshen | Author: Geju / Yongshen | Note |")
        return "\n".join([hdr, "|---|---|---|---|---|", *rows])
    if kind == "全部":
        n_tot = len(charts)
        n_dts = sum(1 for c in charts if c.src.startswith("ditiansui/"))
        n_ql = sum(1 for c in charts if c.src.startswith("qianli/"))
        n_rev = sum(1 for c in charts if _judgement(c, lang).get("note") is not None)
        tr_rows = []
        for c in charts:
            bk = "dts" if c.src.startswith("ditiansui/") else ("qlmg" if c.src.startswith("qianli/") else "other")
            is_rev = "1" if _judgement(c, lang).get("note") is not None else "0"
            who_disp = _chart_who_disp(c, lang)
            who_zh = c.meta.get("who", "")
            pillars_disp = _gz_py_line(c) if lang == "en" else _gz_line(c)
            cell_disp = f"{GAN_PY[c.day]} · {ZHI_PY[c.month]}" if lang == "en" else f"{GAN[c.day]} · {ZHI[c.month]}"
            where_disp = f'{c.meta.get("book", "")} {c.meta.get("page", "")}'.strip()
            lbl_plain = _effective(c, lang)[0]
            h_ref = _human_chart_ref(c.id, lang, include_book=True)
            q_str = " ".join(x for x in (
                c.id, h_ref, who_disp, who_zh, _gz_line(c), _gz_py_line(c),
                cell_disp, lbl_plain, c.meta.get("geju", ""), where_disp,
            ) if x).lower()
            href = f"{_href(_src_of(page), c.src)}#{c.anchor}"
            tr_rows.append(
                f'<tr data-book="{bk}" data-rev="{is_rev}" data-q="{e(q_str)}">'
                f'<td><a href="{href}">{e(h_ref)}</a></td>'
                f'<td>{e(who_disp)}</td>'
                f'<td>{e(pillars_disp)}</td>'
                f'<td>{e(cell_disp)}</td>'
                f'<td>{_label_html(c, lang)}</td>'
                f'<td>{e(where_disp)}</td>'
                f'</tr>'
            )
        if lang == "en":
            bar = (
                f'<div class="wp-charts-bar" hidden>'
                f'<input type="search" placeholder="Search person, chapter, pillars (e.g. Xin-Mao or 辛卯), or source…" aria-label="Search all charts">'
                f'<button type="button" class="fc-chip on" data-ck="filter" data-v="" aria-pressed="true">All<em>{n_tot}</em></button>'
                f'<button type="button" class="fc-chip" data-ck="filter" data-v="rev" aria-pressed="false">✍️ Reviewed<em>{n_rev}</em></button>'
                f'<button type="button" class="fc-chip" data-ck="filter" data-v="dts" aria-pressed="false">Di Tian Sui<em>{n_dts}</em></button>'
                f'<button type="button" class="fc-chip" data-ck="filter" data-v="qlmg" aria-pressed="false">Qianli Minggao<em>{n_ql}</em></button>'
                f'<span class="wp-charts-count" data-tpl-all="{n_tot} charts" data-tpl-hit="{{k}} / {n_tot}">{n_tot} charts</span>'
                f'</div>'
            )
            fold_lbl = f"Expand full table ({n_tot} charts — or search / filter above)"
            empty_msg = '<p class="wp-charts-empty" hidden>No matching charts found.</p>'
        else:
            bar = (
                f'<div class="wp-charts-bar" hidden>'
                f'<input type="search" placeholder="搜人物、篇名、四柱干支（如 辛卯 丁酉）、格局…" aria-label="检索全部命例">'
                f'<button type="button" class="fc-chip on" data-ck="filter" data-v="" aria-pressed="true">全部<em>{n_tot}</em></button>'
                f'<button type="button" class="fc-chip" data-ck="filter" data-v="rev" aria-pressed="false">✍️ 已复盘<em>{n_rev}</em></button>'
                f'<button type="button" class="fc-chip" data-ck="filter" data-v="dts" aria-pressed="false">滴天髓<em>{n_dts}</em></button>'
                f'<button type="button" class="fc-chip" data-ck="filter" data-v="qlmg" aria-pressed="false">千里命稿<em>{n_ql}</em></button>'
                f'<span class="wp-charts-count" data-tpl-all="共 {n_tot} 例" data-tpl-hit="{{k}} / {n_tot} 例">共 {n_tot} 例</span>'
                f'</div>'
            )
            fold_lbl = f"展开全部 {n_tot} 造完整索引表（上方搜索或筛选会自动展开）"
            empty_msg = '<p class="wp-charts-empty" hidden>没有匹配的命例。</p>'
        src_col = "Source" if lang == "en" else "出处"
        hdr = f"<tr><th>{src_col}</th><th>{L['who']}</th><th>{L['pillars']}</th><th>{L['cell']}</th><th>{L['geju']}</th><th>{L['where']}</th></tr>"
        table = (
            f'<div class="wp-charts-tbl-wrap"><table class="wp-charts-all-tbl">'
            f'<thead>{hdr}</thead><tbody>{"".join(tr_rows)}</tbody></table>{empty_msg}</div>'
        )
        return (
            f'<div class="wp-charts-all-box" data-charts-all-box>{bar}'
            f'<details class="wp-charts-fold" data-charts-all><summary>{fold_lbl}</summary>{table}</details>'
            f'</div>'
        )
    return ""


def _gz_line(c: Chart) -> str:
    return " ".join(GAN[s] + ZHI[b] for s, b in c.pillars)
