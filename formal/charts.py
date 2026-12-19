"""命例盘面检查：验证 hooks/annotations.py 里的排盘规则，再逐一核对站上录入的命例。

Checks the chart rules used by the site hook (sexagenary index, 五虎遁, 五鼠遁,
luck-pillar direction), then reports every recorded chart that breaks a rule.
A chart that breaks a rule is NOT an error: books are recorded as printed.

Run:  python formal/charts.py
"""

import importlib.util
import os
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("annotations", ROOT / "hooks" / "annotations.py")
A = importlib.util.module_from_spec(spec)
sys.modules["annotations"] = A
spec.loader.exec_module(A)


def check() -> list[str]:
    ok = []
    # 1. idx60 is the CRT inverse on the parity subgroup of Z10 × Z12.
    for n in range(60):
        assert A.idx60(n % 10, n % 12) == n
    ok.append("idx60(s, b) = (6s − 5b) mod 60 inverts n ↦ (n mod 10, n mod 12) on all 60 pillars")

    # 2. 五虎遁 / 五鼠遁 reproduce the mnemonic verses.
    tiger = dict(zip("甲乙丙丁戊己庚辛壬癸", "丙戊庚壬甲丙戊庚壬甲"))   # 甲己之年丙作首 …
    rat = dict(zip("甲乙丙丁戊己庚辛壬癸", "甲丙戊庚壬甲丙戊庚壬"))     # 甲己还加甲 …
    for i, g in enumerate(A.GAN):
        assert A.GAN[A.month_stem(i, 2)] == tiger[g]
        assert A.GAN[A.hour_stem(i, 0)] == rat[g]
    ok.append("五虎遁 and 五鼠遁 formulas match the verses for all ten stems")

    # 3. Luck pillars: 阳男阴女顺, 阴男阳女逆.
    assert A.luck_forward(0, "乾") and not A.luck_forward(1, "乾")
    assert A.luck_forward(1, "坤") and not A.luck_forward(0, "坤")
    ok.append("luck direction: yang-year male / yin-year female run forward, others backward")
    return ok


def charts() -> list:
    found = []
    for path in sorted((ROOT / "docs").rglob("*.md")):
        if path.name.endswith(".en.md"):
            continue
        rel = os.path.relpath(path, ROOT / "docs")
        found += A._parse_charts(path.read_text(encoding="utf-8"), rel, rel)
    return found


def check_relations(cs: list) -> str:
    import re
    import yaml

    dz_path = ROOT / "data" / "duizhao.yml"
    data = yaml.safe_load(dz_path.read_text(encoding="utf-8")) or {}
    sections = data.get("sections") or []
    sec_ids = [s["id"] for s in sections]
    assert sec_ids == ["self", "twins", "reused", "hair", "dayun", "implicit"], f"unexpected sections: {sec_ids}"

    by_id = {c.id: c for c in cs}
    pillars_by_id: dict[str, list[str]] = {}
    body_by_id: dict[str, str] = {}
    for c in cs:
        pillars_by_id[c.id] = [f"{A.GAN[s]}{A.ZHI[b]}" for s, b in c.pillars]
        body_by_id[c.id] = re.sub(r"\s*<!--.*?-->\s*", "", c.body)

    for vid, vc in (data.get("virtual_charts") or {}).items():
        assert vc["inline_of"] in pillars_by_id, f"virtual chart parent missing: {vc['inline_of']}"
        ps = vc["pillars"] if isinstance(vc["pillars"], list) else str(vc["pillars"]).split()
        assert len(ps) == 4, f"virtual chart {vid} needs 4 pillars"
        pillars_by_id[vid] = ps

    groups = data.get("groups") or []
    assert len(groups) >= 78, f"expected >= 78 groups in data/duizhao.yml, got {len(groups)}"
    seen_gids: set[str] = set()
    quote_cnt = 0
    for g in groups:
        gid = g["id"]
        assert gid not in seen_gids, f"duplicate group id: {gid}"
        seen_gids.add(gid)
        assert g.get("section") in sec_ids, f"{gid}: invalid section {g.get('section')}"
        cids = g.get("charts") or []
        assert len(cids) >= 2, f"{gid}: expected >= 2 charts"
        for cid in cids:
            assert cid in pillars_by_id, f"{gid}: unknown chart {cid}"
        for q in g.get("quotes") or []:
            qc, qt = q["chart"], q["text"]
            assert qc in body_by_id, f"{gid}: quote chart {qc} missing"
            assert qt in body_by_id[qc], f"{gid}: quote {qt!r} not verbatim in {qc}"
            quote_cnt += 1

        rtype = g.get("relation_type", "")
        ps_list = [pillars_by_id[c] for c in cids]
        if rtype in ("same_person_reused", "same_chart_divergent_story", "twins_same_pillar"):
            assert len({tuple(p) for p in ps_list}) == 1, f"{gid} ({rtype}): expected identical 4 pillars, got {ps_list}"
        elif rtype == "eight_char_anagram":
            s0, s1 = "".join(ps_list[0]), "".join(ps_list[1])
            assert sorted(s0) == sorted(s1) and s0 != s1, f"{gid}: expected exact 8-char anagram, got {ps_list}"
        elif rtype == "twins_adjacent_hour":
            assert ps_list[0][:3] == ps_list[1][:3] and ps_list[0][3] != ps_list[1][3], (
                f"{gid}: expected identical Y-M-D and distinct hour, got {ps_list}"
            )

    return f"data/duizhao.yml verified: {len(groups)} relational groups across 6 sections, {quote_cnt} verbatim classical quotes & combinatorial invariants"


if __name__ == "__main__":
    for line in check():
        print("✓", line)
    cs = charts()
    print("✓", check_relations(cs))
    flagged = [c for c in cs if c.warnings]
    print(f"· {len(cs)} recorded charts, {len(flagged)} with rule mismatches (kept as printed)")
    for c in flagged:
        for w in c.warnings:
            print(f"  ⚠ {c.id} ({c.src}): {w}")
