"""首页「来历」时间线：把 data/journey.yml 渲染成 HTML，替换页面里的 `<!-- 来历 -->`。

数据里每条有 track（书系）。只有一个书系时不出筛选；有两个以上（不算 root）时，
页面上方自动出现筛选按钮。条目里有 `image: assets/...` 就用真实书影，
没有就画一本线装书。卡片的错落排布和河道由 docs/assets/js/journey.js 负责。
"""
import html
import os

import yaml
from PIL import Image

MARK = "<!-- 来历 -->"
UI = {
    "zh": {"all": "全部", "eu": "同期欧洲", "here": "本站已收",
           "credits": "书影来源", "src": "来源 ↗", "more": "作者与成书"},
    "en": {"all": "All", "eu": "Meanwhile in Europe", "here": "On this site",
           "credits": "Image sources", "src": "source ↗", "more": "Author and date"},
}
_data = {}


def on_pre_build(config, **kw):
    root = os.path.dirname(os.path.abspath(config["docs_dir"]))
    with open(os.path.join(root, "data", "journey.yml"), encoding="utf-8") as f:
        d = yaml.safe_load(f)
    for it in d["items"]:
        if it["track"] not in d["tracks"]:
            raise SystemExit(f"journey.yml: unknown track {it['track']!r}")
        for tag in it.get("tags", []):
            p = os.path.join(config["docs_dir"], tag["href"].rstrip("/"))
            if not (os.path.exists(p + ".md") or os.path.exists(os.path.join(p, "index.md"))):
                raise SystemExit(f"journey.yml: link target not found: {tag['href']}")
        for pic in [it, *it.get("panels", []), *it.get("books", [])]:
            if pic.get("image"):
                if not os.path.exists(os.path.join(config["docs_dir"], pic["image"])):
                    raise SystemExit(f"journey.yml: image not found: {pic['image']}")
                if not pic.get("image_license"):      # every real image must say where it is from and under what terms
                    raise SystemExit(f"journey.yml: image without image_license: {pic['image']}")
                with Image.open(os.path.join(config["docs_dir"], pic["image"])) as im:
                    pic["_size"] = im.size            # written into the <img> so the page does not jump when it loads
    d["items"].sort(key=lambda it: it["year"])
    _data.clear()
    _data.update(d)


def _lang(config) -> str:
    return "en" if str(config["theme"]["language"] or "zh").startswith("en") else "zh"


def _pic(d: dict, color: str, lang: str, base: str) -> str:
    """Picture for an item, panel or book: a real image if `image` is set, else the drawn cover, else a diagram."""
    if d.get("image"):
        note = html.escape(d.get("image_note", {}).get(lang, d.get("cover", "")))
        w, h = d["_size"]
        img = f'<img class="wp-bk-img" src="{base}{html.escape(d["image"])}" alt="{note}" width="{w}" height="{h}" loading="lazy">'
        cls = "wp-bk-real bare" if d.get("image_bare") else "wp-bk-real"
        # click enlarges the picture in place; the link to the source sits in the caption of the enlarged view
        lic = d.get("image_license", {})
        lic = html.escape(lic.get(lang, "") if isinstance(lic, dict) else str(lic))
        src = f' data-src="{html.escape(d["image_src"])}"' if d.get("image_src") else ""
        tip = "点击放大" if lang == "zh" else "Click to enlarge"
        return (f'<button type="button" class="{cls}" data-zoom data-note="{note}" data-lic="{lic}"{src} '
                f'title="{tip}" aria-label="{tip}: {note}">{img}</button>')
    if d.get("cover"):
        return (f'<span class="wp-bk" style="--bk:{d.get("cover_color", color)}" aria-hidden="true">'
                f'<b>{html.escape(d["cover"])}</b></span>')
    return _art(d.get("art", ""))


def _credits(lang: str) -> str:
    """Sources and licences of every real image, gathered from the data file."""
    rows = []
    for it in _data["items"]:
        for d in [it, *it.get("panels", []), *it.get("books", [])]:
            if d.get("image"):
                note = d.get("image_note", {}).get(lang, d.get("cover", ""))
                lic = d.get("image_license", {}).get(lang, "")
                src = f' <a href="{html.escape(d["image_src"])}" target="_blank" rel="noopener">{UI[lang]["src"]}</a>' if d.get("image_src") else ""
                rows.append(f"<span>{note}（{lic}）{src}</span>" if lang == "zh" else f"<span>{note} ({lic}){src}</span>")
    if not rows:
        return ""
    return f'<div class="wp-jr-credits"><b>{UI[lang]["credits"]}</b>{"".join(rows)}</div>'


def _art(kind: str) -> str:
    if kind == "jiazi":      # the 60-cycle as a 10 × 6 grid; colour = the stem's phase
        wx = ["#22a06b", "#e5484d", "#d97706", "#71717a", "#3b82f6"]
        cells = "".join(f'<rect x="{(i % 10) * 6}" y="{(i // 10) * 6}" width="4.6" height="4.6" rx="1" fill="{wx[(i % 10) // 2]}"'
                        f' opacity="{1 if i % 2 == 0 else .45}"/>' for i in range(60))
        return f'<svg class="wp-jr-art" viewBox="-2 -2 63 39" aria-hidden="true">{cells}</svg>'
    if kind == "wuxing":     # pentagon = generates, star = overcomes
        import math
        wx = ["#22a06b", "#e5484d", "#d97706", "#71717a", "#3b82f6"]
        pts = [(30 + 22 * math.sin(2 * math.pi * k / 5), 30 - 22 * math.cos(2 * math.pi * k / 5)) for k in range(5)]
        ring = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        star = " ".join(f"{pts[(2 * k) % 5][0]:.1f},{pts[(2 * k) % 5][1]:.1f}" for k in range(5))
        dots = "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5.5" fill="{wx[k]}"/>' for k, (x, y) in enumerate(pts))
        return (f'<svg class="wp-jr-art" viewBox="0 0 60 60" aria-hidden="true"><polygon points="{ring}" fill="none" stroke="#b9cdf7" stroke-width="1.6"/>'
                f'<polygon points="{star}" fill="none" stroke="#b9cdf7" stroke-width="1" stroke-dasharray="2 2"/>{dots}</svg>')
    return ""


def _eu(it, lang: str) -> str:
    rows = "".join(f'<div><b>{e["when"][lang]}</b><span>{e["text"][lang]}</span></div>' for e in it.get("eu", []))
    return f'<div class="wp-jr-eu"><small>🌍 {UI[lang]["eu"]}</small>{rows}</div>' if rows else ""


def _item(it, lang: str, tracks: dict, side: str = "", base: str = "") -> str:
    color = tracks[it["track"]]["color"]
    card = [f'<div class="wp-jr-when">{it["when"][lang]}</div>', f'<div class="wp-jr-title">{it["title"][lang]}</div>']
    if it.get("by"):
        card.append(f'<div class="wp-jr-by">{it["by"][lang]}</div>')
    if it.get("panels"):
        ps = []
        for p in it["panels"]:
            pic = _pic(p, color, lang, base)
            meta = f' <small>{p["meta"][lang]}</small>' if p.get("meta") else ""
            ps.append(f'<div class="wp-jr-panel" style="--pc:{p.get("color", color)}">{pic}<div><div class="wp-jr-plabel">{p["label"][lang]}</div>'
                      f'<div class="wp-jr-pname">{p["name"][lang]}{meta}</div><p>{p["text"][lang]}</p></div></div>')
        card.append(f'<div class="wp-jr-panels">{"".join(ps)}</div>')
    pic = _pic(it, color, lang, base)
    if it.get("body"):
        body = f'<p>{it["body"][lang]}</p>'
        card.append(f'<div class="wp-jr-media">{pic}{body}</div>' if pic else body)
    if it.get("books"):
        rows = "".join(f'<div class="wp-jr-book">{_pic(b, color, lang, base)}<div>'
                       f'<div class="wp-jr-pname">{b["name"][lang]} <small>{b["meta"][lang]}</small></div><p>{b["text"][lang]}</p></div></div>'
                       for b in it["books"])
        card.append(f'<div class="wp-jr-books">{rows}</div>')
    if it.get("quote"):
        q = it["quote"]
        card.append(f'<blockquote class="wp-jr-quote">{q["text"][lang]}<cite>{q["src"][lang]}</cite></blockquote>')
    if it.get("synth"):
        card.append(f'<p class="wp-jr-synth">{it["synth"][lang]}</p>')
    if it.get("more"):          # click to open: who wrote it, when, what the picture shows
        rows = "".join(f'<dt>{m["q"][lang]}</dt><dd>{m["a"][lang]}</dd>' for m in it["more"])
        label = it.get("more_label", {}).get(lang, UI[lang]["more"])
        card.append(f'<details class="wp-jr-more"><summary>{label}</summary><dl>{rows}</dl></details>')
    if it.get("tags"):
        card.append('<div class="wp-jr-tags">' + "".join(f'<a href="{t["href"]}">{t[lang]}</a>' for t in it["tags"]) + "</div>")
    card.append(_eu(it, lang))        # the Europe note sits at the foot of the card, so both banks stay full
    cls = "wp-jr-item" + (" wide" if it.get("wide") else f" {side}") + (" here" if it.get("here") else "")
    stream = f' data-stream="{it["stream"]}"' if it.get("stream") else ""
    return (f'<div class="{cls}" data-track="{it["track"]}"{stream} style="--tc:{color}">'
            f'<div class="wp-jr-node"><i>{it.get("icon", "")}</i></div>'
            f'<div class="wp-jr-card">{"".join(card)}</div></div>')


def render(lang: str, base: str = "") -> str:
    tracks, items = _data["tracks"], _data["items"]
    used = [t for t in tracks if t != "root" and any(it["track"] == t for it in items)]
    chips = ""
    if len(used) > 1:
        chips = ('<div class="wp-jr-chips" role="group">'
                 f'<button type="button" class="on" data-track="">{UI[lang]["all"]}</button>'
                 + "".join(f'<button type="button" data-track="{t}" style="--tc:{tracks[t]["color"]}">{tracks[t][lang]}</button>' for t in used)
                 + "</div>")
    out, k = [], 0
    for it in items:          # cards alternate sides; the script re-deals them after filtering
        out.append(_item(it, lang, tracks, "LR"[k % 2], base))
        k += 0 if it.get("wide") else 1
    end = '<div class="wp-jr-end"></div>'          # where the river runs out; journey.js draws down to it
    return f'<div class="wp-jr-wrap">{chips}<div class="wp-jr" data-journey>{"".join(out)}{end}</div>{_credits(lang)}</div>'


def on_page_markdown(markdown, page, config, files, **kw):
    if MARK in markdown:
        base = "../" * len([x for x in page.url.split("/") if x])      # raw HTML: MkDocs does not rewrite these paths
        markdown = markdown.replace(MARK, render(_lang(config), base))
    return markdown
