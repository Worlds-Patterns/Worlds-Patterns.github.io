"""结构化知识（试做）页：把 data/kb/graphs.jsonl（各例的推理图）汇成统计与浏览器。

推理图由工作仓库 work/kb 生成并核对（引文逐字、盘面复核），这里只负责显示：
  `<!-- kb:统计 -->`   四层各有多少条、九类步骤的分布
  `<!-- kb:核对 -->`   程序复核 structural 步骤的结果，以及不符的那些
  `<!-- kb:浏览 -->`   逐例浏览器的外壳；数据写到 assets/data/kb-graphs.json，由 assets/js/kb.js 读取
原批引文在这里转成简体显示；底本文字见各章。
"""
import html
import json
import os
import re
import sys
from collections import Counter

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from t2s import t2s  # noqa: E402
from terminology import clean_en_text  # noqa: E402
import cards as _cards_mod  # noqa: E402

GAN, ZHI, WX = "甲乙丙丁戊己庚辛壬癸", "子丑寅卯辰巳午未申酉戌亥", "木火土金水"
GAN_PY = ["Jia", "Yi", "Bing", "Ding", "Wu", "Ji", "Geng", "Xin", "Ren", "Gui"]
ZHI_PY = ["Zi", "Chou", "Yin", "Mao", "Chen", "Si", "Wu", "Wei", "Shen", "You", "Xu", "Hai"]
WX_EN = ["Mu 木", "Huo 火", "Tu 土", "Jin 金", "Shui 水"]
WX_PY = ["Mu", "Huo", "Tu", "Jin", "Shui"]

KIND = {
    "structural": ("盘面", "Chart fact", "f"),
    "strength": ("旺衰", "Strength", "j"),
    "mechanism": ("机制", "Mechanism", "j"),
    "yongshen": ("取用", "Yongshen", "j"),
    "luck": ("行运", "Dayun", "e"),
    "outcome": ("生平", "Outcome", "e"),
    "doctrine": ("论说", "Doctrine", "d"),
    "symbolic": ("取象", "Imagery", "d"),
    "conclusion": ("断语", "Verdict", "d"),
}
RES = {
    "satisfied": ("相符", "Verified"),
    "conflicting": ("两说", "Two readings"),
    "not_satisfied": ("不符", "Mismatch"),
    "unknown": ("无法判定", "Undetermined"),
}

_g, _cards, _cards_en, _nav_en = [], {}, {}, {}


def _lang(config) -> str:
    return "en" if str((config.get("theme") or {}).get("language") or "zh").startswith("en") else "zh"


def on_pre_build(config, **kw):
    root = os.path.dirname(os.path.abspath(config["docs_dir"]))
    repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    _g.clear()
    _cards.clear()
    _cards_en.clear()
    _nav_en.clear()
    with open(os.path.join(root, "data", "kb", "graphs.jsonl"), encoding="utf-8") as f:
        _g.extend(json.loads(l) for l in f if l.strip())
    with open(os.path.join(root, "data", "fupan-cards.yml"), encoding="utf-8") as f:
        _cards.update(yaml.safe_load(f) or {})
    en_p = os.path.join(root, "data", "fupan-cards.en.yml")
    if not os.path.isfile(en_p):
        en_p = os.path.join(repo_root, "data", "fupan-cards.en.yml")
    if os.path.isfile(en_p):
        with open(en_p, encoding="utf-8") as f:
            _cards_en.update(yaml.safe_load(f) or {})
    mk = os.path.join(root, "mkdocs.yml")
    if not os.path.isfile(mk):
        mk = os.path.join(repo_root, "mkdocs.yml")
    if os.path.isfile(mk):
        mk_data = yaml.load(open(mk, encoding="utf-8"), Loader=yaml.BaseLoader) or {}
        for plug in mk_data.get("plugins") or []:
            if isinstance(plug, dict) and "i18n" in plug:
                for lc in (plug["i18n"] or {}).get("languages") or []:
                    if isinstance(lc, dict) and lc.get("locale") == "en":
                        _nav_en.update(lc.get("nav_translations") or {})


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


def _translate_why_en(why: str) -> str:
    if not why:
        return ""
    m = re.match(r"^字面没有，但藏干有：(.+)$", why)
    if m:
        items = []
        for tok in m.group(1).split("、"):
            mm = re.match(r"^(.)中(.)$", tok.strip())
            if mm and mm.group(1) in ZHI and mm.group(2) in GAN:
                b_py = ZHI_PY[ZHI.index(mm.group(1))]
                s_py = GAN_PY[GAN.index(mm.group(2))]
                items.append(f"{s_py} {mm.group(2)} inside {b_py} {mm.group(1)}")
            else:
                items.append(tok.strip())
        return "Absent from surface pillars; present in hidden Canggan stems: " + ", ".join(items)
    return why


def on_post_build(config, **kw):
    pl = _pillars(config["docs_dir"])
    rows = []
    for g in _g:
        cid = g["id"]
        c = _cards.get(cid, {})
        ce = _cards_en.get(cid, {})
        ch_zh = pl.get(cid, ([], ""))[1]
        ch_en = _nav_en.get(ch_zh, ch_zh)
        pillars = pl.get(cid, ([], ""))[0]
        pl_py = [
            f"{GAN_PY[GAN.index(p[0])]}-{ZHI_PY[ZHI.index(p[1])]}"
            if len(p) == 2 and p[0] in GAN and p[1] in ZHI else p
            for p in pillars
        ]
        A = [dict(id=a["id"], k=a["kind"], c=a["claim"], q=t2s(a["quote"]), p=a.get("premises") or [], r=a.get("rule"),
                  m=a.get("machine"), l=a.get("luck") or []) for a in g.get("author_stated", []) if a.get("quote_ok")]
        R = [dict(key=r["key"], s=r["statement"], e=bool(r.get("explicit")), q=t2s(r.get("quote", "")), f=r.get("formalizable"), p=r.get("pending", "")) for r in g.get("rules", [])]
        B = [dict(id=b["id"], k=b.get("kind"), c=b["claim"], q=b["quote"], src=b.get("source", ""), s=b.get("supports") or []) for b in g.get("reconstructed", []) if b.get("quote_ok")]
        M = [dict(id=m["id"], a=m.get("analogy", ""), c=m["claim"], q=m["quote"], src=m.get("source", ""), s=m.get("about") or []) for m in g.get("modern", []) if m.get("quote_ok")]
        ys = g.get("yongshen", {})
        ya = ys.get("author", {})
        if ya.get("quote"):
            ya = dict(ya, quote=t2s(ya["quote"]))
        who_en = clean_en_text(ce.get("who", ""), True) if ce else ""
        ce_book = ce.get("book") if ce else ""
        if isinstance(ce_book, str):
            ht_en = clean_en_text(ce_book, True)
        elif isinstance(ce_book, list):
            ht_en = ", ".join(clean_en_text(b.get("tag", ""), True) for b in ce_book if isinstance(b, dict) and b.get("tag"))
        else:
            ht_en = ""
        rows.append(dict(
            id=cid,
            who=c.get("who", ""),
            who_en=who_en or cid,
            ht=" · ".join(dict.fromkeys(b["tag"] for b in (c.get("book") or []))),
            ht_en=ht_en,
            pl=pillars,
            pl_py=pl_py,
            ch=ch_zh,
            ch_en=ch_en,
            slug=cid[4:].replace("·", "-"),
            A=A, R=R, B=B, M=M,
            Y=dict(a=ya, r=ys.get("reviewer", {})),
            D=g.get("differs", []),
            Q=g.get("open_questions", []),
        ))
    d = os.path.join(config["site_dir"], "assets", "data")
    if os.path.basename(os.path.normpath(config["site_dir"])) == "en":
        root_d = os.path.join(os.path.dirname(os.path.normpath(config["site_dir"])), "assets", "data")
    else:
        root_d = d
    os.makedirs(d, exist_ok=True)
    os.makedirs(root_d, exist_ok=True)
    with open(os.path.join(d, "kb-graphs.json"), "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False, separators=(",", ":"))

    C = _ensure_cards(config)
    rel_groups = []
    for g in C.all_relation_groups():
        cids = g["charts"]
        c_objs = []
        for cid in cids:
            ci = C._all_charts.get(cid, {})
            c_objs.append({
                "id": cid,
                "pillars": ci.get("pillars", []),
                "luck": ci.get("lucks", []),
                "chapter_zh": ci.get("chap_zh", ""),
                "chapter_en": ci.get("chap_en", ""),
                "reviewed": bool(ci.get("reviewed")),
                "virtual": bool(ci.get("virtual")),
            })
        rel_groups.append({
            "id": g["id"],
            "anchor": C._anchor_id(g["id"]),
            "section": g["section"],
            "relation_type": g.get("relation_type", ""),
            "provenance": g.get("provenance", "author_explicit"),
            "featured": bool(g.get("featured")),
            "charts": c_objs,
            "metrics": C._group_metrics(cids),
            "said_zh": g.get("said", ""),
            "said_en": g.get("said_en", ""),
            "tag_zh": g.get("tag_zh", ""),
            "tag_en": g.get("tag_en", ""),
            "note_zh": g.get("note_zh", ""),
            "note_en": g.get("note_en", ""),
            "quotes": [{"chart": q["chart"], "text": t2s(q["text"])} for q in (g.get("quotes") or [])],
        })
    rel_payload = {
        "version": 2,
        "book": "滴天髓阐微",
        "total_chapters": 63,
        "total_groups": len(rel_groups),
        "sections": [
            {"id": s["id"], "title_zh": s["title_zh"], "title_en": s["title_en"]}
            for s in C._dz_sections
        ],
        "groups": rel_groups,
    }
    with open(os.path.join(root_d, "relations.json"), "w", encoding="utf-8") as f:
        json.dump(rel_payload, f, ensure_ascii=False, separators=(",", ":"))


def _ensure_cards(config):
    target = os.path.abspath(_cards_mod.__file__)
    for mod in list(sys.modules.values()):
        f_attr = getattr(mod, "__file__", None)
        if f_attr and os.path.abspath(f_attr) == target and getattr(mod, "_all_charts", None):
            return mod
    if not _cards_mod._all_charts:
        _cards_mod.on_pre_build(config)
    return _cards_mod


def _stats(lang: str = "zh") -> str:
    n = len(_g)
    A = [a for g in _g for a in g.get("author_stated", []) if a.get("quote_ok")]
    B = sum(1 for g in _g for b in g.get("reconstructed", []) if b.get("quote_ok"))
    M = sum(1 for g in _g for m in g.get("modern", []) if m.get("quote_ok"))
    R = [r for g in _g for r in g.get("rules", [])]
    kinds = Counter(a["kind"] for a in A)
    if lang == "en":
        fam = {
            "f": ("Chart facts", "Checkable against the four pillars"),
            "j": ("Judgment", "Strength, mechanics, Yongshen"),
            "e": ("Outcomes", "Dayun cycles and biography"),
            "d": ("Doctrine", "General principles, imagery, verdicts"),
        }
    else:
        fam = {"f": ("陈述盘面", "能对着四柱核对"), "j": ("判断", "旺衰、机制、取用"), "e": ("应事", "行运与生平"), "d": ("论说", "一般论断、取象、断语")}
    tot = max(1, len(A))
    bars = ""
    lbl_idx = 1 if lang == "en" else 0
    cls_idx = 2
    sep = ", " if lang == "en" else "、"
    for k, (name, sub) in fam.items():
        c = sum(v for kk, v in kinds.items() if KIND.get(kk, ("", "", ""))[cls_idx] == k)
        parts = sep.join(f"{KIND[kk][lbl_idx]} {v}" for kk, v in kinds.most_common() if KIND.get(kk, ("", "", ""))[cls_idx] == k)
        bars += (f'<div class="kb-bar kb-{k}"><b>{name}</b><span class="kb-track"><i style="width:{c / tot * 100:.1f}%"></i></span>'
                 f'<em>{c}</em><small>{parts}</small></div>')
    link = sum(1 for a in A if a.get("premises"))
    if lang == "en":
        specs = (
            ("Charts", f"{n}<small> / 144</small>", "Author-reviewed cases decomposed"),
            ("Book steps", len(A), f"{link} with explicit premise links"),
            ("Rules", len(R), f"{sum(1 for r in R if r.get('explicit'))} stated explicitly in the text"),
            ("Inferred steps", B, "Implicit reasoning filled by reviews"),
            ("Analogies", M, "Everyday comparisons from reviews"),
        )
    else:
        specs = (
            ("命例", f"{n}<small> / 144</small>", "已拆完的；其余在做"),
            ("原批步骤", len(A), f"其中 {link} 步标了依据"),
            ("规则", len(R), f"原批明说的 {sum(1 for r in R if r.get('explicit'))} 条"),
            ("复盘补出", B, "原批没有明写的步骤"),
            ("复盘比方", M, "复盘里的比方"),
        )
    tiles = "".join(f'<div class="kb-tile"><b>{v}</b><span>{k}</span><small>{s}</small></div>' for k, v, s in specs)
    return f'<div class="kb-tiles">{tiles}</div><div class="kb-bars">{bars}</div>'


def _checks(docs, lang: str = "zh") -> str:
    pl = _pillars(docs)
    res, rows = Counter(), []
    r_idx = 1 if lang == "en" else 0
    for g in _g:
        cid = g["id"]
        ch_zh = pl.get(cid, ([], ""))[1]
        ch_en = _nav_en.get(ch_zh, ch_zh)
        if lang == "en":
            who_d = clean_en_text((_cards_en.get(cid) or {}).get("who", ""), True)
            c_lbl = f"{ch_en} · {who_d}".strip(" ·") if ch_en else (who_d or "Case")
        else:
            who_d = (_cards.get(cid) or {}).get("who", "")
            c_lbl = f"《{ch_zh}》· {who_d}".strip(" ·") if ch_zh else (who_d or "命例")
        for a in g.get("author_stated", []):
            m = a.get("machine")
            if not (m and a.get("quote_ok")):
                continue
            res[m["result"]] += 1
            if m["result"] in ("conflicting", "not_satisfied"):
                why_txt = _translate_why_en(m["why"]) if lang == "en" else m["why"]
                rows.append(f'<tr><td><a href="../ditiansui/fupan/{cid[4:].replace("·", "-")}/">{html.escape(c_lbl)}</a></td><td>「{t2s(a["quote"])}」</td>'
                            f'<td><span class="kb-res kb-{m["result"]}">{RES[m["result"]][r_idx]}</span></td><td>{html.escape(why_txt)}</td></tr>')
    tot = sum(res.values())
    head = (" · " if lang == "en" else "　").join(
        f'<span class="kb-res kb-{k}">{RES[k][r_idx]}</span> {res[k]}'
        for k in ("satisfied", "conflicting", "not_satisfied", "unknown") if res[k]
    )
    if lang == "en":
        th = "<tr><th>Chart</th><th>Original quote</th><th>Check</th><th>Observed by code</th></tr>"
        sum_p = f'<p class="kb-sum">Code checked {tot} surface-chart statements: {head}</p>'
    else:
        th = "<tr><th>命例</th><th>原批</th><th>结果</th><th>程序看到的</th></tr>"
        sum_p = f'<p class="kb-sum">程序复核了 {tot} 条陈述盘面的步骤：{head}</p>'
    table = (f'<table class="kb-table"><thead>{th}</thead><tbody>' + "".join(rows) + "</tbody></table>") if rows else ""
    return f'{sum_p}{table}'


def _luck(docs, lang: str = "zh") -> str:
    """复盘对各步大运的判断，按「日主五行 × 大运所走的方」数。"""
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
    if lang == "en":
        names = {
            "东": ("East · Mu", "Yin-Mao-Chen"),
            "南": ("South · Huo", "Si-Wu-Wei"),
            "西": ("West · Jin", "Shen-You-Xu"),
            "北": ("North · Shui", "Hai-Zi-Chou"),
        }
        head = "<tr><th>Day stem</th>" + "".join(f"<th>{names[r][0]}<small>{names[r][1]}</small></th>" for r in "东南西北") + "</tr>"
    else:
        names = {
            "东": ("东方木运", "寅卯辰"),
            "南": ("南方火运", "巳午未"),
            "西": ("西方金运", "申酉戌"),
            "北": ("北方水运", "亥子丑"),
        }
        head = "<tr><th>日主</th>" + "".join(f"<th>{names[r][0]}<small>{names[r][1]}</small></th>" for r in "东南西北") + "</tr>"
    body = ""
    for i, dm in enumerate(WX):
        dm_lbl = WX_EN[i] if lang == "en" else dm
        body += f'<tr><th><i class="wx{i}"></i>{dm_lbl}</th>'
        for r in "东南西北":
            g, p, x = (tab[(dm, r, v)] for v in "吉平凶")
            t = max(1, g + p + x)
            if lang == "en":
                tip = f"Favorable {g} · Mixed {p} · Unfavorable {x}"
                cap = f"Fav {g} · Mix {p} · Unfav {x}"
            else:
                tip = f"吉 {g} · 平 {p} · 凶 {x}"
                cap = tip
            body += (f'<td><span class="kb-stack" title="{tip}"><i class="vg" style="width:{g / t * 100:.0f}%"></i><i class="vp" style="width:{p / t * 100:.0f}%"></i>'
                     f'<i class="vx" style="width:{x / t * 100:.0f}%"></i></span><small>{cap}</small></td>')
        body += "</tr>"
    sum_p = (
        f'<p class="kb-sum">{n} <em>Dayun</em> periods across {len(_cards)} charts. Each cell counts the periods marked favorable, mixed, or unfavorable in the reviews.</p>'
        if lang == "en" else
        f'<p class="kb-sum">共 {n} 步大运（{len(_cards)} 例）。每格是复盘判为吉、平、凶的步数。</p>'
    )
    return f'{sum_p}<table class="kb-table kb-luck fc"><thead>{head}</thead><tbody>{body}</tbody></table>'


def _browser(docs, lang: str = "zh") -> str:
    pl = _pillars(docs)
    if lang == "en":
        opts = "".join(
            f'<option value="{g["id"]}">{html.escape(_nav_en.get(pl.get(g["id"], ([], ""))[1], pl.get(g["id"], ([], ""))[1]))} — '
            f'{html.escape(clean_en_text((_cards_en.get(g["id"]) or {}).get("who", ""), True) or _cards.get(g["id"], {}).get("who", ""))}</option>'
            for g in _g
        )
        return ('<div class="kb" data-kb><div class="kb-pick"><button type="button" data-go="-1" aria-label="Previous chart">←</button>'
                f'<select aria-label="Select chart">{opts}</select><button type="button" data-go="1" aria-label="Next chart">→</button></div>'
                '<div class="kb-out"><p class="kb-wait">JavaScript is required to browse graphs case by case.</p></div></div>')
    opts = "".join(
        f'<option value="{g["id"]}">《{html.escape(pl.get(g["id"], ([], ""))[1])}》· {html.escape(_cards.get(g["id"], {}).get("who", ""))}</option>'
        for g in _g
    )
    return ('<div class="kb" data-kb><div class="kb-pick"><button type="button" data-go="-1" aria-label="上一例">←</button>'
            f'<select aria-label="选择命例">{opts}</select><button type="button" data-go="1" aria-label="下一例">→</button></div>'
            '<div class="kb-out"><p class="kb-wait">需要 JavaScript 才能逐例浏览。</p></div></div>')


def _relations_summary(config, lang: str = "zh") -> str:
    C = _ensure_cards(config)
    groups = C.all_relation_groups()
    total = len(groups)
    explicit_n = sum(1 for g in groups if g.get("provenance") == "author_explicit")
    prog_n = total - explicit_n
    distinct_charts = len({cid for g in groups for cid in g["charts"]})
    sig_zh = {
        "self": "自传锚点与比邻对读（任铁樵自造、知府造与同日寅时造）",
        "twins": "八字全同（Hamming = 0）或同年月日、时辰顺延",
        "reused": "八字全同（Hamming = 0）：同人跨篇复见 vs 同盘异事",
        "hair": "1–2 字微差或八字多重集全同、柱位对调",
        "dayun": "原局对照 + 大运顺逆或岁运冲合分途",
        "implicit": "跨篇同年月日换时或 7/8 字高度重合",
    }
    sig_en = {
        "self": "Autobiographical anchor and adjacent contrast (Ren Tieqiao, prefect, and same-day Yin-hour chart)",
        "twins": "Identical 8 characters (Hamming = 0) or shared Y-M-D with adjacent hours",
        "reused": "Identical 8 characters (Hamming = 0): same person vs. divergent biographies",
        "hair": "1-2 character difference or identical 8-character multiset in swapped pillars",
        "dayun": "Paired charts diverging under opposite Dayun directions or annual triggers",
        "implicit": "Cross-chapter shared Y-M-D or 7-of-8 character overlap",
    }
    rows = []
    for sec in C._dz_sections:
        sid = sec["id"]
        sg = [g for g in groups if g["section"] == sid]
        s_exp = sum(1 for g in sg if g.get("provenance") == "author_explicit")
        s_prg = len(sg) - s_exp
        s_rev = sum(1 for g in sg if any(C._all_charts.get(cid, {}).get("reviewed") for cid in g["charts"]))
        title = sec["title_en"] if lang == "en" else sec["title_zh"]
        sig = sig_en.get(sid, "") if lang == "en" else sig_zh.get(sid, "")
        if lang == "en":
            prov_cell = f"{s_exp} explicit · {s_prg} detected"
            rev_cell = f"{s_rev} / {len(sg)}"
        else:
            prov_cell = f"原书明言 {s_exp} · 程序检出 {s_prg}"
            rev_cell = f"{s_rev} / {len(sg)}"
        rows.append(
            f'<tr><td><a href="../ditiansui/duizhao/#{sid}">{html.escape(title)}</a></td>'
            f'<td><b>{len(sg)}</b></td><td>{prov_cell}</td><td>{rev_cell}</td><td>{html.escape(sig)}</td></tr>'
        )
    if lang == "en":
        json_href = "../../assets/data/relations.json"
        sum_p = (
            f'<p class="kb-sum">{total} relational groups linking {distinct_charts} charts across all 63 chapters '
            f'({explicit_n} stated in Ren Tieqiao\'s commentary · {prog_n} detected combinatorially) — '
            f'exported as <a href="{json_href}"><code>relations.json</code></a>.</p>'
        )
        th = "<tr><th>Section</th><th>Groups</th><th>Provenance</th><th>With review</th><th>Structural signature</th></tr>"
    else:
        json_href = "../assets/data/relations.json"
        sum_p = (
            f'<p class="kb-sum">全书 63 篇共检出 <b>{total}</b> 组跨命例关联，涉及 <b>{distinct_charts}</b> 造'
            f'（原书明言 {explicit_n} 组 · 程序检出 {prog_n} 组），完整图谱已导出为 '
            f'<a href="{json_href}"><code>relations.json</code></a>。</p>'
        )
        th = "<tr><th>专题板块</th><th>组数</th><th>来源构成</th><th>含我的复盘</th><th>结构特征</th></tr>"
    return f'{sum_p}<table class="kb-table"><thead>{th}</thead><tbody>{"".join(rows)}</tbody></table>'


def on_page_markdown(markdown, page, config, files, **kw):
    if "<!-- kb:" not in markdown:
        return markdown
    lang = _lang(config)
    docs = config["docs_dir"]
    markdown = markdown.replace("<!-- kb:大运 -->", _luck(docs, lang)) if "<!-- kb:大运 -->" in markdown else markdown
    markdown = markdown.replace("<!-- kb:关系 -->", _relations_summary(config, lang)) if "<!-- kb:关系 -->" in markdown else markdown
    return markdown.replace("<!-- kb:统计 -->", _stats(lang)).replace("<!-- kb:核对 -->", _checks(docs, lang)).replace("<!-- kb:浏览 -->", _browser(docs, lang))
