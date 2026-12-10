"""结构化知识（试做）页：把 data/kb/graphs.jsonl（各例的推理图）汇成统计与浏览器。

推理图由工作仓库 work/kb 生成并核对（引文逐字、盘面复核），这里只负责显示：
  `<!-- kb:统计 -->`   四层各有多少条、九类步骤的分布
  `<!-- kb:核对 -->`   程序复核 structural 步骤的结果，以及不符的那些
  `<!-- kb:浏览 -->`   逐例浏览器的外壳；数据写到 assets/data/kb-graphs.json，由 assets/js/kb.js 读取
原批引文在这里转成简体显示；底本文字见各章。
"""
import json
import os
import re
import sys
from collections import Counter

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from t2s import t2s  # noqa: E402

KIND = {"structural": ("盘面", "f"), "strength": ("旺衰", "j"), "mechanism": ("机制", "j"), "yongshen": ("取用", "j"),
        "luck": ("行运", "e"), "outcome": ("生平", "e"), "doctrine": ("论说", "d"), "symbolic": ("取象", "d"), "conclusion": ("断语", "d")}
RES = {"satisfied": "相符", "conflicting": "两说", "not_satisfied": "不符", "unknown": "无法判定"}
_g, _cards = [], {}


def on_pre_build(config, **kw):
    root = os.path.dirname(os.path.abspath(config["docs_dir"]))
    _g.clear()
    with open(os.path.join(root, "data", "kb", "graphs.jsonl"), encoding="utf-8") as f:
        _g.extend(json.loads(l) for l in f if l.strip())
    with open(os.path.join(root, "data", "fupan-cards.yml"), encoding="utf-8") as f:
        _cards.update(yaml.safe_load(f))


def _pillars(docs):
    out = {}
    import glob
    for f in glob.glob(os.path.join(docs, "ditiansui", "*", "*.md")):
        if f.endswith(".en.md"):
            continue
        s = open(f, encoding="utf-8").read()
        chap = re.search(r"^# (.+)$", s, flags=re.M)
        for m in re.finditer(r"^::: 命例 (DTS·\d\d·\d\d)\n(.*?)\n---\n", s, flags=re.S | re.M):
            p = re.search(r"^四柱:\s*(.+)$", m.group(2), flags=re.M)
            if p:
                out[m.group(1)] = (p.group(1).split(), t2s(chap.group(1)) if chap else "")
    return out


def on_post_build(config, **kw):
    pl = _pillars(config["docs_dir"])
    rows = []
    for g in _g:
        c = _cards.get(g["id"], {})
        A = [dict(id=a["id"], k=a["kind"], c=a["claim"], q=t2s(a["quote"]), p=a.get("premises") or [], r=a.get("rule"),
                  m=a.get("machine"), l=a.get("luck") or []) for a in g.get("author_stated", []) if a.get("quote_ok")]
        R = [dict(key=r["key"], s=r["statement"], e=bool(r.get("explicit")), q=t2s(r.get("quote", "")), f=r.get("formalizable"), p=r.get("pending", "")) for r in g.get("rules", [])]
        B = [dict(id=b["id"], k=b.get("kind"), c=b["claim"], q=b["quote"], src=b.get("source", ""), s=b.get("supports") or []) for b in g.get("reconstructed", []) if b.get("quote_ok")]
        M = [dict(id=m["id"], a=m.get("analogy", ""), c=m["claim"], q=m["quote"], src=m.get("source", ""), s=m.get("about") or []) for m in g.get("modern", []) if m.get("quote_ok")]
        ys = g.get("yongshen", {})
        ya = ys.get("author", {})
        if ya.get("quote"):
            ya = dict(ya, quote=t2s(ya["quote"]))
        rows.append(dict(id=g["id"], who=c.get("who", ""), ht=" · ".join(dict.fromkeys(b["tag"] for b in (c.get("book") or []))), pl=pl.get(g["id"], ([], ""))[0], ch=pl.get(g["id"], ([], ""))[1],
                         slug=g["id"][4:].replace("·", "-"), A=A, R=R, B=B, M=M, Y=dict(a=ya, r=ys.get("reviewer", {})), D=g.get("differs", []), Q=g.get("open_questions", [])))
    d = os.path.join(config["site_dir"], "assets", "data")
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "kb-graphs.json"), "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False, separators=(",", ":"))


def _stats() -> str:
    n = len(_g)
    A = [a for g in _g for a in g.get("author_stated", []) if a.get("quote_ok")]
    B = sum(1 for g in _g for b in g.get("reconstructed", []) if b.get("quote_ok"))
    M = sum(1 for g in _g for m in g.get("modern", []) if m.get("quote_ok"))
    R = [r for g in _g for r in g.get("rules", [])]
    kinds = Counter(a["kind"] for a in A)
    fam = {"f": ("陈述盘面", "能对着四柱核对"), "j": ("判断", "旺衰、机制、取用"), "e": ("应事", "行运与生平"), "d": ("论说", "一般论断、取象、断语")}
    tot = max(1, len(A))
    bars = ""
    for k, (name, sub) in fam.items():
        c = sum(v for kk, v in kinds.items() if KIND.get(kk, ("", ""))[1] == k)
        parts = "、".join(f"{KIND[kk][0]} {v}" for kk, v in kinds.most_common() if KIND.get(kk, ("", ""))[1] == k)
        bars += (f'<div class="kb-bar kb-{k}"><b>{name}</b><span class="kb-track"><i style="width:{c / tot * 100:.1f}%"></i></span>'
                 f'<em>{c}</em><small>{parts}</small></div>')
    link = sum(1 for a in A if a.get("premises"))
    tiles = "".join(f'<div class="kb-tile"><b>{v}</b><span>{k}</span><small>{s}</small></div>' for k, v, s in (
        ("命例", f"{n}<small> / 144</small>", "已拆完的；其余在做"), ("原批步骤", len(A), f"其中 {link} 步标了依据"), ("规则", len(R), f"原批明说的 {sum(1 for r in R if r.get('explicit'))} 条"),
        ("复盘补出", B, "原批没有明写的步骤"), ("现代类比", M, "复盘里的比方")))
    return f'<div class="kb-tiles">{tiles}</div><div class="kb-bars">{bars}</div>'


def _checks() -> str:
    res, rows = Counter(), []
    for g in _g:
        for a in g.get("author_stated", []):
            m = a.get("machine")
            if not (m and a.get("quote_ok")):
                continue
            res[m["result"]] += 1
            if m["result"] in ("conflicting", "not_satisfied"):
                rows.append(f'<tr><td><a href="../ditiansui/fupan/{g["id"][4:].replace("·", "-")}/"><code>{g["id"]}</code></a></td><td>「{t2s(a["quote"])}」</td>'
                            f'<td><span class="kb-res kb-{m["result"]}">{RES[m["result"]]}</span></td><td>{m["why"]}</td></tr>')
    tot = sum(res.values())
    head = "　".join(f'<span class="kb-res kb-{k}">{RES[k]}</span> {res[k]}' for k in ("satisfied", "conflicting", "not_satisfied", "unknown") if res[k])
    table = ('<table class="kb-table"><thead><tr><th>命例</th><th>原批</th><th>结果</th><th>程序看到的</th></tr></thead><tbody>' + "".join(rows) + "</tbody></table>") if rows else ""
    return f'<p class="kb-sum">程序复核了 {tot} 条陈述盘面的步骤：{head}</p>{table}'


def _luck(docs) -> str:
    """复盘对各步大运的判断，按「日主五行 × 大运所走的方」数。"""
    GAN, ZHI, WX = "甲乙丙丁戊己庚辛壬癸", "子丑寅卯辰巳午未申酉戌亥", "木火土金水"
    region = {b: "东南西北"[((i - 2) % 12) // 3] for i, b in enumerate(ZHI)}
    pl = _pillars(docs)
    tab, n = Counter(), 0
    for cid, c in _cards.items():
        if cid not in pl:
            continue
        dm = WX[GAN.index(pl[cid][0][2][0]) // 2]
        for g in c["luck"]:
            for st in g["steps"]:
                tab[(dm, region[st[1]], g["v"])] += 1
                n += 1
    names = {"东": "东方木运", "南": "南方火运", "西": "西方金运", "北": "北方水运"}
    head = "<tr><th>日主</th>" + "".join(f"<th>{names[r]}<small>寅卯辰 巳午未 申酉戌 亥子丑</small></th>".replace("寅卯辰 巳午未 申酉戌 亥子丑", "寅卯辰 巳午未 申酉戌 亥子丑".split()["东南西北".index(r)]) for r in "东南西北") + "</tr>"
    body = ""
    for i, dm in enumerate(WX):
        body += f'<tr><th><i class="wx{i}"></i>{dm}</th>'
        for r in "东南西北":
            g, p, x = (tab[(dm, r, v)] for v in "吉平凶")
            t = max(1, g + p + x)
            body += (f'<td><span class="kb-stack" title="吉 {g} · 平 {p} · 凶 {x}"><i class="vg" style="width:{g / t * 100:.0f}%"></i><i class="vp" style="width:{p / t * 100:.0f}%"></i>'
                     f'<i class="vx" style="width:{x / t * 100:.0f}%"></i></span><small>吉 {g} · 平 {p} · 凶 {x}</small></td>')
        body += "</tr>"
    return f'<p class="kb-sum">共 {n} 步大运（{len(_cards)} 例）。每格是复盘判为吉、平、凶的步数。</p><table class="kb-table kb-luck fc"><thead>{head}</thead><tbody>{body}</tbody></table>'


def _browser() -> str:
    opts = "".join(f'<option value="{g["id"]}">{g["id"]}　{_cards.get(g["id"], {}).get("who", "")}</option>' for g in _g)
    return ('<div class="kb" data-kb><div class="kb-pick"><button type="button" data-go="-1" aria-label="上一例">←</button>'
            f'<select aria-label="选择命例">{opts}</select><button type="button" data-go="1" aria-label="下一例">→</button></div>'
            '<div class="kb-out"><p class="kb-wait">需要 JavaScript 才能逐例浏览。</p></div></div>')


def on_page_markdown(markdown, page, config, files, **kw):
    if "<!-- kb:" not in markdown:
        return markdown
    markdown = markdown.replace("<!-- kb:大运 -->", _luck(config["docs_dir"])) if "<!-- kb:大运 -->" in markdown else markdown
    return markdown.replace("<!-- kb:统计 -->", _stats()).replace("<!-- kb:核对 -->", _checks()).replace("<!-- kb:浏览 -->", _browser())
