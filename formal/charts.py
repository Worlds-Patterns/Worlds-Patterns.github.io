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


if __name__ == "__main__":
    for line in check():
        print("✓", line)
    cs = charts()
    flagged = [c for c in cs if c.warnings]
    print(f"· {len(cs)} recorded charts, {len(flagged)} with rule mismatches (kept as printed)")
    for c in flagged:
        for w in c.warnings:
            print(f"  ⚠ {c.id} ({c.src}): {w}")
