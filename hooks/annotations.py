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
REVIEW_EN = ["The reasoning of the book's commentary", "How the natal chart works", "Gongshen and Yongshen assessment",
             "Ten-year cycles (Dayun): assessment", "Overall assessment", "Points to note"]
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
        # nested bullets and continuation lines indented by one space; Markdown needs four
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

FEATURED_CHARTS = ["DTS·04·01", "DTS·05·01", "DTS·08·09", "DTS·09·09"]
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
    date = note.meta.get("date", "")
    date_part = f", {date}" if date else ""
    cite = f"{author}. {note.title}, note {note.id}. Worlds & Patterns{date_part}. {home_url}"
    status = ""
    if layer == "example":
        status = f'<span class="anno-status">{L["example"]}</span>'
    concepts = _concept_links(note, page_src, config, lang)
    hist_target = note.history_path or f"docs/{note.src}"
    history = f"{repo}/commits/{branch}/{hist_target}"
    foot = [date] if date else []
    if note.meta.get("chart"):
        target = CHARTS["zh"].get(note.meta["chart"])
        if target:
            clink = f"#{target.anchor}" if target.src == page_src else f"{_rel(page_src, target.src)}#{target.anchor}"
            bits = [f"[{note.meta['chart']}]({clink})"]
        else:
            bits = [note.meta["chart"]]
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
            if rch:
                rlink = f"#{rch.anchor}" if rch.src == page_src else f"{_rel(page_src, rch.src)}#{rch.anchor}"
                rel_bits.append(f"[{html.escape(rcid)}]({rlink})")
            else:
                rel_bits.append(f"`{html.escape(rcid)}`")
        sep = "、" if lang == "zh" else ", "
        foot.append(f"{L['related']}：{sep.join(rel_bits)}" if lang == "zh" else f"{L['related']}: {sep.join(rel_bits)}")
    foot.append(f'<a href="#" class="anno-cite" data-cite="{html.escape(cite)}" data-done="{L["copied"]}">{L["cite"]}</a>')
    foot.append(f"[{L['history']}]({history})")
    body, title, cls, badge = note.body, "", "anno", ""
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
    elif _is_mine(note):
        cls = "anno anno-mine"
        badge = f'<span class="anno-badge">{L["mine_badge"]}</span>'
    ident = "" if (embed and page_src != note.src) else f' id="{note.anchor}"'
    id_href = f"#{note.anchor}" if page_src == note.src else f"{_href(page_src, note.src)}#{note.anchor}"
    return (
        f'<div class="{cls}"{ident} markdown>\n'
        f'<div class="anno-head"><a class="anno-id" href="{id_href}">{note.id}</a>'
        f'{status}{badge}<span class="anno-kind">{kind_shown}</span></div>\n{title}\n\n'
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


_BOOK_NAME = {"ditiansui": ("滴天髓", "Di Tian Sui"), "qianli": ("千里命稿", "Qianli Minggao")}
_WX_LABELS = {"zh": ["木", "火", "土", "金", "水"], "en": ["Mu 木", "Huo 火", "Tu 土", "Jin 金", "Shui 水"]}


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


def _pillar_pills(pillars: list) -> str:
    return '<div class="wp-nc-pl">' + "".join(
        f'<span class="pl{" day" if i == 2 else ""}"><b class="wx{s // 2}">{GAN[s]}</b><b class="wx{ZHI_WX[b]}">{ZHI[b]}</b></span>'
        for i, (s, b) in enumerate(pillars)
    ) + "</div>"


def _note_card(note: Note, page, lang: str, show_chapter: bool = False) -> tuple[str, dict]:
    L = LABELS[lang]
    here = _src_of(page)
    e = html.escape
    is_rev = note.meta.get("kind") == "复盘"
    cid = note.meta.get("chart", "")
    ch = (CHARTS[lang].get(cid) or CHARTS["zh"].get(cid)) if cid else None
    fc = FUPAN_CARDS.get(cid, {}) if cid else {}
    fc_en = (FUPAN_CARDS_EN.get(cid) or FEATURED_EN.get(cid, {})) if cid else {}
    pl = _pillar_pills(ch.pillars) if ch and len(ch.pillars) == 4 else ""
    src_ref = ch.src if ch else note.src
    title_ref = ch.title if ch else note.title
    chap_key, chap_disp, chap_opt = _chap_info(src_ref, title_ref, lang)
    chap_zh = t2s(title_ref or src_ref)
    chap_en = NAV_EN.get(chap_zh, chap_zh)
    wx_idx = str(ch.day // 2) if ch and ch.day is not None else ""

    qs_zh = list(dict.fromkeys(b["quote"] for b in (fc.get("book") or []) if b.get("quote")))
    quote_plain = ""
    quote_html = ""
    if is_rev:
        if lang == "en":
            who = fc_en.get("who") or (ch.meta.get("who") if ch else "") or (_gz_line(ch) if ch else note.title)
            quote_plain = fc_en.get("book", "") or (_excerpt(CHART_EN[cid], 96) if cid in CHART_EN else "")
            if quote_plain:
                quote_html = f'<div class="wp-nc-q"><span>{L["featured_book"]} · </span>{e(quote_plain)}</div>'
            pt_title = fc_en.get("point_title") or fc_en.get("title", "")
            pt_body = fc_en.get("point", "") or _excerpt(note.body, 200)
            base_foot = f"{GAN_PY[ch.day]} {GAN[ch.day]} · {ZHI_PY[ch.month]} {ZHI[ch.month]}" if ch and ch.day is not None else ""
            foot_label = " · ".join(x for x in (base_foot, chap_disp if show_chapter else "") if x)
        else:
            who = fc.get("who") or (ch.meta.get("who") if ch else "") or (_gz_line(ch) if ch else t2s(note.title))
            quote_plain = t2s("……".join(qs_zh[:2])) if qs_zh else (_excerpt(t2s(ch.body), 48) if ch and ch.body else "")
            if quote_plain:
                quote_html = f'<div class="wp-nc-q"><span>{L["featured_book"]} · </span>「{e(quote_plain)}」</div>'
            pt_title = fc.get("point_title", "")
            pt_body = fc.get("point", "") or _excerpt(note.body, 110)
            base_foot = f"{GAN[ch.day]}日 · {ZHI[ch.month]}月" if ch and ch.day is not None else ""
            foot_label = " · ".join(x for x in (base_foot, chap_disp if show_chapter else "") if x)
        href = _href(here, note.src)
        more_lbl = L["featured_review"]
        card_kind = "review"
    else:
        bkey = note.src.split("/", 1)[0] if "/" in note.src else ""
        book_lbl = _BOOK_NAME.get(bkey, ("", ""))[1 if lang == "en" else 0]
        if ch:
            who = (fc_en.get("who") if lang == "en" else fc.get("who")) or ch.meta.get("who") or _gz_line(ch)
        else:
            who = f"{book_lbl} · {chap_disp}" if book_lbl and book_lbl not in chap_disp else chap_disp
        if note.snippet:
            quote_plain = t2s(note.snippet)
            quote_html = f'<div class="wp-nc-q"><span>{L["passage_src"]} · </span>「{e(quote_plain)}」</div>'
        elif ch:
            if lang == "en":
                quote_plain = fc_en.get("book", "") or (_excerpt(CHART_EN[cid], 96) if cid in CHART_EN else _excerpt(t2s(ch.body), 48))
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
        if ch and ch.day is not None:
            base_foot = (f"{GAN_PY[ch.day]} {GAN[ch.day]} · {ZHI_PY[ch.month]} {ZHI[ch.month]}" if lang == "en"
                         else f"{GAN[ch.day]}日 · {ZHI[ch.month]}月")
            foot_label = " · ".join(x for x in (base_foot, chap_disp if show_chapter else "") if x)
        else:
            foot_label = " · ".join(x for x in (chap_disp if not ch else "", note.meta.get("date", "")) if x)
        href = f"{_href(here, note.src)}#{note.anchor}"
        more_lbl = L["featured_more"]
        card_kind = "note"

    gz = "".join(GAN[s] + ZHI[b] for s, b in ch.pillars) if ch and len(ch.pillars) == 4 else ""
    q_parts = [note.id, cid, who, quote_plain, pt_title, pt_body, chap_zh, chap_en,
               foot_label, note.meta.get("date", ""), gz, " ".join(note.concepts), " ".join(note.structure_tags)]
    q_str = " ".join(" ".join(x for x in q_parts if x).split()).lower()
    card_html = (
        f'<a class="wp-note-card" href="{href}" data-kind="{card_kind}" data-wx="{wx_idx}" data-ch="{e(chap_key)}" data-q="{e(q_str)}">'
        f'<div class="wp-nc-top"><span class="anno-badge">{L["mine_badge"]}</span><code>{e(note.id)}</code>{pl}</div>'
        f'<div class="wp-nc-who">{e(who)}</div>'
        f'{quote_html}'
        + (f'<div class="wp-nc-pt">{e(pt_title)}</div>' if pt_title else "")
        + f'<div class="wp-nc-body">{e(pt_body)}</div>'
        f'<div class="wp-nc-foot"><span>{e(foot_label)}</span><b>{more_lbl}</b></div>'
        f'</a>'
    )
    meta = {"kind": card_kind, "wx": wx_idx, "ch": chap_key, "ch_opt": chap_opt}
    return card_html, meta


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


def _featured_notes(page, lang: str) -> str:
    cards = []
    shorts = [n for n in _all_mine(lang)
              if n.meta.get("kind") != "复盘" and n.meta.get("status") not in ("示例", "example")]
    for n in shorts[:2]:
        cards.append(_note_card(n, page, lang, show_chapter=False)[0])
    for cid in FEATURED_CHARTS:
        if len(cards) >= 4:
            break
        rev = NOTES[lang].get(f"{cid}·r") or NOTES["zh"].get(f"{cid}·r")
        if rev and (CHARTS[lang].get(cid) or CHARTS["zh"].get(cid)):
            cards.append(_note_card(rev, page, lang, show_chapter=False)[0])
    return '<div class="wp-notes-grid">' + "".join(cards) + "</div>"


def on_page_markdown(markdown, page, config, files, **kw):
    lang = _lang(config)
    page_src = _src_of(page)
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
    if "<!-- 注释索引 -->" in markdown:
        markdown = markdown.replace("<!-- 注释索引 -->", '<div data-notes-index="1"></div>')
    if "<!-- 精选批注 -->" in markdown:
        markdown = markdown.replace("<!-- 精选批注 -->", '<div data-featured-notes="1"></div>')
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


def on_page_content(html_text, page, config, files, **kw):
    """Inject featured/notes cards after markdown parsing, and build a simplified reading copy for traditional texts."""
    lang = _lang(config)
    if '<div data-featured-notes="1"></div>' in html_text:
        html_text = html_text.replace('<div data-featured-notes="1"></div>', _featured_notes(page, lang))
    if '<div data-notes-index="1"></div>' in html_text:
        html_text = html_text.replace('<div data-notes-index="1"></div>', _notes_index(page, lang))
    for full_tag, concept_esc in re.findall(r'(<div data-concept-notes="([^"]+)"></div>)', html_text):
        html_text = html_text.replace(full_tag, _concept_notes_grid(html.unescape(concept_esc), page, lang))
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
GAN_PY = ["Jia", "Yi", "Bing", "Ding", "Wu", "Ji", "Geng", "Xin", "Ren", "Gui"]
ZHI_PY = ["Zi", "Chou", "Yin", "Mao", "Chen", "Si", "Wu", "Wei", "Shen", "You", "Xu", "Hai"]
WX = "木火土金水"
TEN = [["比肩", "劫财"], ["食神", "伤官"], ["偏财", "正财"], ["七杀", "正官"], ["偏印", "正印"]]
TEN_EN = [["Bijian", "Jiecai"], ["Shishen 食神", "Shangguan"], ["Piancai", "Zhengcai"], ["Qisha", "Zhengguan"], ["Pianyin", "Zhengyin"]]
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
    head = [f'<a class="anno-id" href="{home}">{ch.id}</a>']
    if ch.meta.get("who"):
        head.append(f'<span class="ml-who">{html.escape(ch.meta["who"])}</span>')
    if ch.meta.get("sex") in ("乾", "坤"):
        head.append(f'<span class="ml-tag">{L["male"] if ch.meta["sex"] == "乾" else L["female"]}</span>')
    if ch.day is not None:
        cell_txt = (f'{GAN_PY[ch.day]} {GAN[ch.day]} · {ZHI_PY[ch.month]} {ZHI[ch.month]}'
                    if lang == "en" else f'{GAN[ch.day]} · {ZHI[ch.month]}{L["month"]}')
        head.append(f'<span class="ml-tag ml-cell">{cell_txt}</span>')
    if ch.meta.get("page"):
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
    ext = [n for n in _all(lang) if n.meta.get("chart") == ch.id and n.src != here and (n.meta.get("kind") == "复盘" or not n.sidecar)]
    own = sorted([n for n in ext if _is_mine(n)], key=lambda n: (n.meta.get("date", ""), n.id))
    if own:
        note = own[-1]
        foot.append(f'<a class="ml-review" href="{_href(here, note.src)}#{note.anchor}">{L["review"]} →</a>')
    elif ext:
        note = sorted(ext, key=lambda n: (n.meta.get("date", ""), n.id))[-1]
        foot.append(f'<a class="ml-review-draft" href="{_href(here, note.src)}#{note.anchor}">{L["draft_review"]} →</a>')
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
    card = (f'<div class="mingli"{ident} markdown>\n'
            f'<div class="anno-head">{"".join(head)}</div>\n{grid}{luck}{xp}{warn}\n\n'
            f'{body}\n\n{footer}\n</div>')
    cnotes = sorted(
        [n for n in _all_mine(lang) if n.sidecar and not n.snippet and n.meta.get("chart") == ch.id],
        key=lambda n: (n.meta.get("date", ""), n.id),
    )
    if cnotes and config is not None:
        card += "".join("\n\n" + _render(n, page, config, lang, embed=embed) for n in cnotes)
    return card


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
                    grp_lbl = (f'{GAN_PY[s]} {GAN[s]} · {ZHI_PY[b]} {ZHI[b]}'
                               if lang == "en" else f'{GAN[s]} · {ZHI[b]}{L["month"]}')
                    out.append(f'<div class="ml-group" id="g-{s}-{b}"><b>{grp_lbl}</b><ul>{items}</ul></div>')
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
               else "| ID | Person | Book: Geju / Yongshen | Author: Geju / Yongshen | Note |")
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
