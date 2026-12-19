"""Formal checks for four-layer annotation separation, permanent anchors,
optional sidecar metadata, lossless base-text protection, and bilingual sync.

Run standalone:
    python formal/annotations_check.py
"""

from __future__ import annotations

import hashlib
import os
import re
import sys
import tempfile
from html.parser import HTMLParser
from types import SimpleNamespace

import markdown
import yaml
from mkdocs.config import load_config

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "hooks"))
import annotations as A  # noqa: E402


def _make_page(src_uri: str, title: str = "Test", canonical_url: str = "https://sundekun.com/test/", meta: dict | None = None):
    return SimpleNamespace(
        file=SimpleNamespace(src_uri=src_uri),
        title=title,
        canonical_url=canonical_url,
        meta=meta or {},
    )


def _strip_mine_annos(html_text: str) -> str:
    """Remove all `<div class="anno anno-mine"...>...</div>` subtrees from compiled HTML."""

    class _Stripper(HTMLParser):
        def __init__(self):
            super().__init__(convert_charrefs=False)
            self.out: list[str] = []
            self.skip_depth = 0

        def handle_starttag(self, tag, attrs):
            if self.skip_depth > 0:
                if tag not in A.VOID:
                    self.skip_depth += 1
                return
            cls = (dict(attrs).get("class") or "").split()
            if tag == "div" and "anno" in cls and "anno-mine" in cls:
                self.skip_depth = 1
                return
            self.out.append(self.get_starttag_text())

        def handle_startendtag(self, tag, attrs):
            if self.skip_depth == 0:
                self.out.append(self.get_starttag_text())

        def handle_endtag(self, tag):
            if self.skip_depth > 0:
                self.skip_depth -= 1
                return
            self.out.append(f"</{tag}>")

        def handle_data(self, data):
            if self.skip_depth == 0:
                self.out.append(data)

        def handle_entityref(self, name):
            if self.skip_depth == 0:
                self.out.append(f"&{name};")

        def handle_charref(self, name):
            if self.skip_depth == 0:
                self.out.append(f"&#{name};")

        def handle_comment(self, data):
            if self.skip_depth == 0:
                self.out.append(f"<!--{data}-->")

    p = _Stripper()
    p.feed(html_text)
    p.close()
    return "".join(p.out)


def _norm_html(s: str) -> str:
    return re.sub(r">\s+<", "><", s).strip()


def _base_text_hashes() -> dict[str, str]:
    hashes: dict[str, str] = {}
    for sub in ("ditiansui/tongshen", "ditiansui/liuqin", "qianli"):
        d = os.path.join(REPO, "docs", sub)
        for root, dirs, names in os.walk(d):
            dirs.sort()
            for n in sorted(names):
                if n.endswith(".md"):
                    p = os.path.join(root, n)
                    hashes[os.path.relpath(p, REPO)] = hashlib.sha256(open(p, "rb").read()).hexdigest()
    return hashes


def _temp_repo_cfg(tmp: str, lang: str = "zh") -> tuple[dict, str, str]:
    docs = os.path.join(tmp, "docs")
    os.symlink(os.path.join(REPO, "docs"), docs)
    os.symlink(os.path.join(REPO, "data"), os.path.join(tmp, "data"))
    ann = os.path.join(tmp, "annotations")
    os.makedirs(ann)
    for yml_name in ("verified_reviews.yml", "pairs.yml"):
        src_p = os.path.join(REPO, "annotations", yml_name)
        if os.path.isfile(src_p):
            with open(src_p, encoding="utf-8") as src_f:
                with open(os.path.join(ann, yml_name), "w", encoding="utf-8") as dst_f:
                    dst_f.write(src_f.read())
    cfg = {
        "docs_dir": docs,
        "repo_url": "https://github.com/Worlds-Patterns/Worlds-Patterns.github.io",
        "theme": {"language": lang},
        "extra": {
            "annotator": "dekunsun",
            "repo_branch": "main",
            "concept_pages": {
                "十神": "concepts/ganzhi.md",
                "通根": "concepts/kanpan.md",
                "透干": "concepts/kanpan.md",
            },
        },
    }
    return cfg, docs, ann


def check() -> list[str]:
    ok: list[str] = []
    before_hashes = _base_text_hashes()
    assert len(before_hashes) >= 65

    # 1. Path consistency & positive provenance whitelist audit on live repo
    assert not os.path.exists(os.path.join(REPO, "ditiansui.md")), "Unexpected root ditiansui.md"
    assert not os.path.exists(os.path.join(REPO, "qianli.md")), "Unexpected root qianli.md"
    assert os.path.isfile(os.path.join(REPO, "annotations", "ditiansui.md"))
    assert os.path.isfile(os.path.join(REPO, "annotations", "qianli.md"))
    manifest = yaml.safe_load(open(os.path.join(REPO, "annotations", "verified_reviews.yml"), encoding="utf-8"))
    verified_ids = set(manifest["verified_author_reviews"])
    assert len(verified_ids) == 144

    live_cfg = {
        "docs_dir": os.path.join(REPO, "docs"),
        "repo_url": "https://github.com/Worlds-Patterns/Worlds-Patterns.github.io",
        "theme": {"language": "zh"},
        "extra": {"annotator": "dekunsun", "repo_branch": "main", "concept_pages": {}},
    }
    A.on_pre_build(live_cfg)
    assert A.VERIFIED_REVIEWS == verified_ids
    mine_zh = {n.id for n in A._all_mine("zh") if n.meta.get("kind") == "复盘"}
    assert mine_zh == verified_ids, f"Mismatch with whitelist: {len(mine_zh)}"
    assert all(n.meta.get("source") != "补编" for n in A._all_mine("zh"))
    idx_zh = A._notes_index(_make_page("notes.md", "我的批注"), "zh")
    idx_en = A._notes_index(_make_page("notes.en.md", "My Notes"), "en")
    assert "补编" not in idx_zh
    assert 'class="wp-notes-grid"' in idx_zh and idx_zh.count('class="wp-note-card"') == 144
    assert 'class="wp-notes-grid"' in idx_en and idx_en.count('class="wp-note-card"') == 144
    assert "《滴天髓》" in idx_zh and "wp-nc-date" not in idx_zh and "2026-12-10" not in idx_zh
    assert "Di Tian Sui" in idx_en and "wp-nc-date" not in idx_en and "2026-12-10" not in idx_en
    assert idx_zh.index("乾隆皇帝") < idx_zh.index("某京官")
    assert idx_en.index("The Qianlong Emperor") < idx_en.index("A Hanlin official at the capital")

    rec_zh = A._recent_notes(_make_page("notes.md", "我的批注"), "zh", limit=6)
    rec_en = A._recent_notes(_make_page("notes.en.md", "My Notes"), "en", limit=6)
    assert rec_zh.count('class="wp-recent-item"') == 6 and "补编" not in rec_zh
    assert "wp-ri-date" not in rec_zh and "最近更新" not in rec_zh and "2026-12-10" not in rec_zh
    assert rec_en.count('class="wp-recent-item"') == 6 and "Di Tian Sui" in rec_en
    assert "wp-ri-date" not in rec_en and "Last updated" not in rec_en and "2026-12-10" not in rec_en
    assert 'href="feed.xml"' in rec_zh and 'href="feed.xml"' in rec_en

    feat_zh = A._featured_notes(_make_page("notes.md", "我的批注"), "zh", limit=6, reviews_only=True)
    feat_en = A._featured_notes(_make_page("notes.en.md", "My Notes"), "en", limit=6, reviews_only=True)
    assert feat_zh.count('class="wp-note-card"') == 6 and feat_en.count('class="wp-note-card"') == 6

    assert os.path.isfile(os.path.join(REPO, "annotations", "pairs.yml"))
    assert len(A.FEATURED_PAIRS) >= 4
    pairs_zh = A._featured_pairs(_make_page("notes.md", "我的批注"), "zh", limit=0)
    pairs_en = A._featured_pairs(_make_page("notes.en.md", "My Notes"), "en", limit=0)
    assert pairs_zh.count('class="wp-pair-card"') == 4 and pairs_zh.count('class="wp-note-card"') == 8 and 'df"' in pairs_zh
    assert pairs_en.count('class="wp-pair-card"') == 4 and pairs_en.count('class="wp-note-card"') == 8 and 'df"' in pairs_en
    for cat_cls in ("wp-cat-hair", "wp-cat-dayun", "wp-cat-similar"):
        assert cat_cls in pairs_zh and cat_cls in pairs_en
    assert "wp-nc-luck" in pairs_zh and "wp-nc-luck" in pairs_en
    pairs_home = A._featured_pairs(_make_page("index.md", "首页"), "zh", limit=3)
    assert pairs_home.count('class="wp-pair-card"') == 3 and "wp-nc-luck" in pairs_home
    for frag_name, frag in (
        ("idx_zh", idx_zh), ("idx_en", idx_en),
        ("rec_zh", rec_zh), ("rec_en", rec_en),
        ("feat_zh", feat_zh), ("feat_en", feat_en),
        ("pairs_zh", pairs_zh), ("pairs_en", pairs_en),
    ):
        assert "<code>DTS·" not in frag and "·r</code>" not in frag, f"Visible internal ID leaked in {frag_name}"
    for frag_name, frag in (("idx_zh", idx_zh), ("rec_zh", rec_zh), ("feat_zh", feat_zh), ("pairs_zh", pairs_zh)):
        assert 'data-id="DTS·' in frag, f"Missing data-id in {frag_name}"
    rev0928 = A.NOTES["zh"]["DTS·09·28·r"]
    rendered_rev = A._render(rev0928, _make_page(rev0928.src, rev0928.title), live_cfg, "zh")
    assert 'id="dts-09-28-r"' in rendered_rev and 'data-id="DTS·09·28·r"' in rendered_rev
    assert 'class="anno-permalink"' in rendered_rev and "✍️ 我的批注" in rendered_rev
    assert ">DTS·09·28·r<" not in rendered_rev
    assert 'class="wp-rv-brief"' in rendered_rev and "⚡ 核心看点" in rendered_rev
    assert 'class="wp-rv-jumps"' in rendered_rev and '<details class="wp-rv-full"' not in rendered_rev
    assert "经典案例复盘录" not in rendered_rev
    ch0928 = A.CHARTS["zh"]["DTS·09·28"]
    rendered_ch = A._render_chart(ch0928, _make_page(ch0928.src, ch0928.title), "zh", config=live_cfg)
    assert 'id="dts-09-28"' in rendered_ch and 'data-id="DTS·09·28"' in rendered_ch
    assert '<a class="anno-id" href="#dts-09-28">第 28 例</a>' in rendered_ch and ">DTS·09·28<" not in rendered_ch

    deck_zh = A._fupan_deck_data("zh")
    deck_en = A._fupan_deck_data("en")
    assert len(deck_zh) == 144 and len(deck_en) == 144
    assert {x["day"] for x in deck_zh} == set(range(10))
    assert all(x["who"] and x["pt"] and x["body"] and x["foot"] and x["href"] for x in deck_zh)
    assert all(x["who"] and x["pt"] and x["body"] and x["foot"] and x["href"] for x in deck_en)
    spot_zh = A._daily_spotlight(_make_page("index.md", "首页"), "zh")
    spot_en = A._daily_spotlight(_make_page("index.en.md", "Home"), "en")
    assert "data-daily-strip" in spot_zh and "data-daily-shuffle" in spot_zh and "换一例" in spot_zh
    assert "data-daily-strip" in spot_en and "data-daily-shuffle" in spot_en and "Shuffle" in spot_en
    assert "2026-12-10" not in spot_zh and "2026-12-10" not in spot_en and "补编" not in spot_zh and "补编" not in spot_en

    badge_zh = A._author_badge(_make_page("index.md", "首页"), "zh")
    badge_en = A._author_badge(_make_page("index.en.md", "Home"), "en")
    bio_zh = A._author_bio_card(_make_page("about.md", "关于"), "zh")
    bio_en = A._author_bio_card(_make_page("about.en.md", "About"), "en")
    for frag, expected_img in (
        (badge_zh, "assets/sun-dekun.jpg"),
        (badge_en, "../assets/sun-dekun.jpg"),
        (bio_zh, "../assets/sun-dekun.jpg"),
        (bio_en, "../../assets/sun-dekun.jpg"),
    ):
        assert expected_img in frag and "https://ai4s.fyi" in frag and "gloriasun" in frag and "dekunsun" in frag
    ok.append("四层隔离与白名单：144 篇亲笔复盘均与 annotations/verified_reviews.yml 一致，未混入 152 篇补编；近期动态、精选与对照卡、作者徽章渲染正确")

    # 2. Layer boundary enforcement & missing provenance guards
    with tempfile.TemporaryDirectory() as tmp:
        cfg, _, ann = _temp_repo_cfg(tmp)
        with open(os.path.join(ann, "ditiansui.md"), "w", encoding="utf-8") as f:
            f.write("## DTS·04·01·a\n来源: 补编\n\n草稿不应放在 annotations 目录。\n")
        try:
            A.on_pre_build(cfg)
            raise AssertionError("来源: 补编 inside annotations/ should fail")
        except SystemExit as exc:
            assert "[annotations: layer-violation]" in str(exc)

    with tempfile.TemporaryDirectory() as tmp:
        real_docs = os.path.join(REPO, "docs")
        t_docs = os.path.join(tmp, "docs")
        os.makedirs(os.path.join(t_docs, "ditiansui", "tongshen"))
        os.symlink(os.path.join(real_docs, "ditiansui", "tongshen", "04-zhiming.md"),
                   os.path.join(t_docs, "ditiansui", "tongshen", "04-zhiming.md"))
        with open(os.path.join(t_docs, "ditiansui", "tongshen", "01-extra.md"), "w", encoding="utf-8") as f:
            f.write("# Extra\n\n::: 注 DTS·01·9·a\n类型: 批评\n---\n未标来源的内嵌批注应报错。\n:::\n")
        cfg = {"docs_dir": t_docs, "repo_url": "https://github.com/Worlds-Patterns/Worlds-Patterns.github.io",
               "theme": {"language": "zh"}, "extra": {"annotator": "dekunsun", "repo_branch": "main", "concept_pages": {}}}
        try:
            A.on_pre_build(cfg)
            raise AssertionError("Unattributed inline note should fail missing-provenance")
        except SystemExit as exc:
            assert "[annotations: missing-provenance]" in str(exc)
    ok.append("来源约束：annotations/ 拒收补编草稿（layer-violation），行内未署来源阻断构建（missing-provenance）")

    # 3. Optional fields, natural blank-line syntax, and all 4 anchor-invariance tests
    with tempfile.TemporaryDirectory() as tmp:
        cfg, _, ann = _temp_repo_cfg(tmp)
        with open(os.path.join(ann, "ditiansui.md"), "w", encoding="utf-8") as f:
            f.write(
                "## DTS·04·1·a | 不用财星尽可劫\n\n"
                "日期: 2026-12-11\n"
                "概念: 通根, 透干\n"
                "类型: 随文批注\n"
                "相关命例: DTS-05-01\n"
                "结构标签: 显隐关系, 位置依赖\n\n"
                "这里写我对原文的理解……\n"
            )
        with open(os.path.join(ann, "qianli.md"), "w", encoding="utf-8") as f:
            f.write(
                "## QLMG·1·01·a\n\n"
                "注意：完全不填任何元数据行时，正文里的冒号也应完整保留。\n"
            )
        A.on_pre_build(cfg)
        n1 = A.NOTES["zh"]["DTS·04·1·a"]
        n2 = A.NOTES["zh"]["QLMG·1·01·a"]
        assert n1.meta["kind"] == "随文批注"
        assert n1.concepts == ["通根", "透干"]
        assert n1.related_charts == ["DTS·05·01"]
        assert n1.structure_tags == ["显隐关系", "位置依赖"]
        assert n1.body == "这里写我对原文的理解……"
        assert n2.meta["kind"] == "批注"
        assert n2.body.startswith("注意：")
        rendered_1 = A._render(n1, _make_page(n1.src, n1.title), cfg, "zh")
        assert '<span class="anno-tag">显隐关系</span>' in rendered_1
        assert "[《理气》第 1 例]" in rendered_1 and "[DTS·05·01]" not in rendered_1
        assert "2026-12-11" not in rendered_1
        side_idx = A._notes_index(_make_page("notes.md", "我的批注"), "zh")
        assert "#dts-04-1-a" in side_idx and "#qlmg-1-01-a" in side_idx
        assert side_idx.index("#dts-04-1-a") < side_idx.index("乾隆皇帝")
        side_rec = A._recent_notes(_make_page("notes.md", "我的批注"), "zh", limit=6)
        assert side_rec.index("#dts-04-1-a") < side_rec.index("#qlmg-1-01-a")
        assert side_rec.index("#qlmg-1-01-a") < side_rec.index("ditiansui/fupan/")
        assert "《滴天髓》· 知命" in side_rec and "2026-12-11" not in side_rec
        pos_orig = ((n1.src, n1.anchor), (n2.src, n2.anchor))

        # (a) Insert new notes before existing ones
        # (b) Edit body prose & optional metadata
        with open(os.path.join(ann, "ditiansui.md"), "w", encoding="utf-8") as f:
            f.write(
                "## DTS·04·2·a | 如财可养命\n\n先插在前面的一条跨页标测试。\n\n"
                "## DTS·04·1·a | 不用财星尽可劫\n\n"
                "日期: 2026-12-12\n概念: 十神\n结构标签: 位置依赖\n\n修改后的批注正文。\n"
            )
        with open(os.path.join(ann, "qianli.md"), "w", encoding="utf-8") as f:
            f.write(
                "## QLMG·1·02·a\n\n前插的一条命例批注。\n\n"
                "## QLMG·1·01·a\n格局: 伤官佩印\n\n修改后补充格局与新正文。\n"
            )
        A.on_pre_build(cfg)
        assert ((A.NOTES["zh"]["DTS·04·1·a"].src, A.NOTES["zh"]["DTS·04·1·a"].anchor),
                (A.NOTES["zh"]["QLMG·1·01·a"].src, A.NOTES["zh"]["QLMG·1·01·a"].anchor)) == pos_orig

        # (c) Check missing-en log notice before adding EN, then (d) add EN translation and assert same anchor
        assert "DTS·04·1·a" in A.SYNC_STATUS["missing_en"]
        assert "[annotations: missing-en]" in A.check_sync_report("en")
        with open(os.path.join(ann, "ditiansui.en.md"), "w", encoding="utf-8") as f:
            f.write("## DTS·04·1·a\n\nEnglish note keeping identical anchor.\n")
        with open(os.path.join(ann, "qianli.en.md"), "w", encoding="utf-8") as f:
            f.write("## QLMG·1·01·a\n\nEnglish chart note keeping identical anchor.\n")
        A.on_pre_build(cfg)
        assert "DTS·04·1·a" not in A.SYNC_STATUS["missing_en"]
        assert ((A.NOTES["en"]["DTS·04·1·a"].src, A.NOTES["en"]["DTS·04·1·a"].anchor),
                (A.NOTES["en"]["QLMG·1·01·a"].src, A.NOTES["en"]["QLMG·1·01·a"].anchor)) == pos_orig

        with open(os.path.join(ann, "pairs.yml"), "a", encoding="utf-8") as f:
            f.write("\n- a: QLMG-1-01\n  b: QLMG-1-02\n  note_zh: 增补无复盘原盘对照测试。\n")
        A.on_pre_build(cfg)
        custom_pairs = A._featured_pairs(_make_page("notes.md", "我的批注"), "zh", limit=0)
        assert custom_pairs.count('class="wp-pair-card"') == 5
        assert custom_pairs.count('class="wp-note-card"') == 10
        assert "QLMG·1·02" in custom_pairs
    ok.append("可选元数据与永久锚点：空行分隔/零元数据/相关命例/结构标签/pairs.yml 扩充均正常，插条/改文/加译文 URL 锚点 100% 不变")

    # 3e. Reordering chapters does not alter explicit-ID target or anchor
    with tempfile.TemporaryDirectory() as tmp:
        t_docs = os.path.join(tmp, "docs")
        os.makedirs(os.path.join(t_docs, "ditiansui", "tongshen"))
        for name in ("04-zhiming.md", "05-liqi.md"):
            os.symlink(os.path.join(REPO, "docs", "ditiansui", "tongshen", name),
                       os.path.join(t_docs, "ditiansui", "tongshen", name))
        os.symlink(os.path.join(REPO, "docs", "ditiansui", "tongshen", "01-tiandao.md"),
                   os.path.join(t_docs, "ditiansui", "tongshen", "99-reordered.md"))
        os.makedirs(os.path.join(tmp, "annotations"))
        with open(os.path.join(tmp, "annotations", "ditiansui.md"), "w", encoding="utf-8") as f:
            f.write("## DTS·04·1·a | 不用财星尽可劫\n\n章节增删调序后锚点仍应锁定在 04-zhiming。\n")
        cfg = {"docs_dir": t_docs, "repo_url": "https://github.com/Worlds-Patterns/Worlds-Patterns.github.io",
               "theme": {"language": "zh"}, "extra": {"annotator": "dekunsun", "repo_branch": "main", "concept_pages": {}}}
        A.on_pre_build(cfg)
        assert A.NOTES["zh"]["DTS·04·1·a"].src == "ditiansui/tongshen/04-zhiming.md"
        assert A.NOTES["zh"]["DTS·04·1·a"].anchor == "dts-04-1-a"
    ok.append("章节调序不变性：篇目增删或顺序调整不改变既有批注目标路径与 #dts-04-1-a 锚点")

    # 4. Lossless base-text recovery after stripping mounted sidecar HTML (ZH + Traditional/Simplified + QLMG chart notes)
    mk_cfg = load_config(os.path.join(REPO, "mkdocs.yml"))
    exts, ext_cfgs = mk_cfg["markdown_extensions"], mk_cfg["mdx_configs"]
    with tempfile.TemporaryDirectory() as tmp:
        cfg, docs, ann = _temp_repo_cfg(tmp)
        A.on_pre_build(cfg)

        p04_raw = open(os.path.join(REPO, "docs", "ditiansui", "tongshen", "04-zhiming.md"), encoding="utf-8").read()
        p04_page = _make_page("ditiansui/tongshen/04-zhiming.md", "知命", meta={"底本": "繁体"})
        base04_html = A.on_page_content(
            markdown.markdown(A.on_page_markdown(p04_raw, p04_page, cfg, None), extensions=exts, extension_configs=ext_cfgs),
            p04_page, cfg, None,
        )

        ql_raw = open(os.path.join(REPO, "docs", "qianli", "01-diyiji.md"), encoding="utf-8").read()
        ql_page = _make_page("qianli/01-diyiji.md", "第一集", meta={"底本": "繁体"})
        baseql_html = A.on_page_content(
            markdown.markdown(A.on_page_markdown(ql_raw, ql_page, cfg, None), extensions=exts, extension_configs=ext_cfgs),
            ql_page, cfg, None,
        )

        # Now mount passage + cross-marker + chart sidecar notes
        with open(os.path.join(ann, "ditiansui.md"), "w", encoding="utf-8") as f:
            f.write(
                "## DTS·04·1·a | 不用财星尽可劫\n\n随文批注回归测试。\n\n"
                "## DTS·04·2·a | 如财可养命\n\n跨 `<!-- p:卷一·五 -->` 标记挂载。\n\n"
                "## DTS·04·01·a\n\n命例卡下挂载。\n"
            )
        with open(os.path.join(ann, "qianli.md"), "w", encoding="utf-8") as f:
            f.write("## QLMG·1·01·a\n\n千里命稿命例下挂载。\n")
        A.on_pre_build(cfg)

        mnt04_html = A.on_page_content(
            markdown.markdown(A.on_page_markdown(p04_raw, p04_page, cfg, None), extensions=exts, extension_configs=ext_cfgs),
            p04_page, cfg, None,
        )
        mntql_html = A.on_page_content(
            markdown.markdown(A.on_page_markdown(ql_raw, ql_page, cfg, None), extensions=exts, extension_configs=ext_cfgs),
            ql_page, cfg, None,
        )
        assert 'class="anno anno-mine"' in mnt04_html and 'id="dts-04-01-a"' in mnt04_html
        assert 'id="qlmg-1-01-a"' in mntql_html
        assert _norm_html(_strip_mine_annos(mnt04_html)) == _norm_html(base04_html)
        assert _norm_html(_strip_mine_annos(mntql_html)) == _norm_html(baseql_html)
    ok.append("底本保护与无损还原：删去 HTML 中旁注后《知命》（简繁双份）与《千里命稿》还原结果与未挂批注底本完全一致")

    # 5. Bilingual sync & error diagnostics (duplicate, invalid anchor, orphan EN ID)
    with tempfile.TemporaryDirectory() as tmp:
        cfg, _, ann = _temp_repo_cfg(tmp)

        with open(os.path.join(ann, "qianli.md"), "w", encoding="utf-8") as f:
            f.write("## QLMG·1·01·a\n\n第一条。\n\n## QLMG·1·01·a\n\n重复条。\n")
        try:
            A.on_pre_build(cfg)
            raise AssertionError("Duplicate ID did not fail")
        except SystemExit as exc:
            assert "[annotations: duplicate-id]" in str(exc)

        with open(os.path.join(ann, "qianli.md"), "w", encoding="utf-8") as f:
            f.write("## QLMG·1·01·a\n\n正常。\n")
        with open(os.path.join(ann, "qianli.en.md"), "w", encoding="utf-8") as f:
            f.write("## QLMG·1·99·a\n\nOrphaned English note ID.\n")
        try:
            A.on_pre_build(cfg)
            raise AssertionError("Orphaned EN ID did not fail")
        except SystemExit as exc:
            assert "[annotations: orphan-en-id]" in str(exc)

        os.remove(os.path.join(ann, "qianli.en.md"))
        for bad_hdr in (
            "## DTS·04·9·a | 根本不存在的句子",
            "## DTS·04·9·a | 命",
            "## DTS·04·9·a | 高宗純皇帝御造",
            "## DTS·99·99·a",
        ):
            with open(os.path.join(ann, "ditiansui.md"), "w", encoding="utf-8") as f:
                f.write(f"{bad_hdr}\n\n应触发 invalid-anchor。\n")
            try:
                A.on_pre_build(cfg)
                raise AssertionError(f"Invalid anchor {bad_hdr} did not fail")
            except SystemExit as exc:
                assert "[annotations: invalid-anchor]" in str(exc)
    ok.append("中英同步与防错诊断：duplicate-id / orphan-en-id / invalid-anchor / missing-en 四类状态全部精确检出")

    after_hashes = _base_text_hashes()
    assert before_hashes == after_hashes, "Base text files on disk changed!"
    ok.append(f"磁盘底本零改动校验：{len(after_hashes)} 个古籍底本文件 SHA-256 哈希前后完全一致")
    return ok


if __name__ == "__main__":
    for line in check():
        print("✓", line)
