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
"""

from __future__ import annotations

import html
import os
import posixpath
import re
from dataclasses import dataclass, field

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
        "概念": "concepts", "concepts": "concepts", "状态": "status", "status": "status"}

LABELS = {
    "zh": {"concepts": "概念", "cite": "引用本条", "copied": "已复制引用", "history": "修订历史",
           "id": "编号", "where": "所在", "kind": "类型", "date": "日期", "excerpt": "摘要",
           "none": "暂无注释。", "example": "示例，待作者改写"},
    "en": {"concepts": "Concepts", "cite": "Cite", "copied": "Citation copied", "history": "History",
           "id": "ID", "where": "Location", "kind": "Kind", "date": "Date", "excerpt": "Excerpt",
           "none": "No notes yet.", "example": "Example, to be rewritten by the author"},
}

KIND_EN = {"结构": "Structure", "考证": "Philology", "释义": "Gloss", "批评": "Critique",
           "比较": "Comparison", "疑问": "Open question"}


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


def on_pre_build(config, **kw):
    for d in NOTES.values():
        d.clear()
    docs = config["docs_dir"]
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
    author = config["extra"].get("annotator", "")
    date = note.meta.get("date", "")
    cite = f"{author}. {note.title}, note {note.id}. Worlds Patterns, {date}. {url}"
    status = ""
    if note.meta.get("status") in ("示例", "example"):
        status = f'<span class="anno-status">{L["example"]}</span>'
    concepts = _concept_links(note, page_src, config, lang)
    history = f"{repo}/commits/{branch}/docs/{note.src}"
    foot = [date]
    if concepts:
        foot.append(f"{L['concepts']}：{concepts}" if lang == "zh" else f"{L['concepts']}: {concepts}")
    foot.append(f'<a href="#" class="anno-cite" data-cite="{html.escape(cite)}" data-done="{L["copied"]}">{L["cite"]}</a>')
    foot.append(f"[{L['history']}]({history})")
    return (
        f'<div class="anno" id="{note.anchor}" markdown>\n'
        f'<div class="anno-head"><a class="anno-id" href="#{note.anchor}">{note.id}</a>'
        f'{status}<span class="anno-kind">{kind_shown}</span></div>\n\n'
        f"{note.body}\n\n"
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
    if "<!-- 注释索引 -->" in markdown:
        markdown = markdown.replace("<!-- 注释索引 -->", _table(_all(lang), page, lang))
    for m in set(re.findall(r"<!-- 注释:(\S+?) -->", markdown)):
        sel = [n for n in _all(lang) if m in n.concepts]
        markdown = markdown.replace(f"<!-- 注释:{m} -->", _table(sel, page, lang))
    return markdown
