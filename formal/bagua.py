"""八卦的形式化模型，以及对「八卦」「阴阳」概念页每一条断言的机器验证。

Formal model of the eight trigrams, with machine checks for every claim on
the site's yin–yang and trigram pages.

Run:  python formal/bagua.py      (exit code 0 = all claims verified)
"""

import unicodedata
from itertools import combinations, product

# Lines are listed bottom → top (初爻, 二爻, 三爻); 1 = yang (solid), 0 = yin (broken).
TRIGRAMS = {
    "乾": (1, 1, 1), "兑": (1, 1, 0), "离": (1, 0, 1), "震": (1, 0, 0),
    "巽": (0, 1, 1), "坎": (0, 1, 0), "艮": (0, 0, 1), "坤": (0, 0, 0),
}
IMAGE = dict(zip("乾兑离震巽坎艮坤", "天泽火雷风水山地"))
UNICODE_IMAGE = dict(zip("天泽火雷风水山地",
                         ["HEAVEN", "LAKE", "FIRE", "THUNDER", "WIND", "WATER", "MOUNTAIN", "EARTH"]))

XIANTIAN_ORDER = "乾兑离震巽坎艮坤"          # 先天八卦次序：乾一兑二离三震四巽五坎六艮七坤八
XIANTIAN_OPPOSITES = ["乾坤", "兑艮", "离坎", "震巽"]   # 先天方位中相对的四对
ZONG_TRADITIONAL = {"震": "艮", "艮": "震", "巽": "兑", "兑": "巽",
                    "乾": "乾", "坤": "坤", "离": "离", "坎": "坎"}

# First nine hexagrams of the 先天 (Fu Xi / Shao Yong) 64-hexagram order,
# given as (lower trigram, upper trigram).
XIANTIAN_64_HEAD = [("乾", "乾", "乾"), ("夬", "乾", "兑"), ("大有", "乾", "离"),
                    ("大壮", "乾", "震"), ("小畜", "乾", "巽"), ("需", "乾", "坎"),
                    ("大畜", "乾", "艮"), ("泰", "乾", "坤"), ("履", "兑", "乾")]


def value(bits):
    """Read lines as a binary number with the bottom line as the most significant bit."""
    b0, b1, b2 = bits
    return 4 * b0 + 2 * b1 + b2


def complement(bits):
    return tuple(1 - x for x in bits)


def reverse(bits):
    return tuple(reversed(bits))


def hamming(a, b):
    return sum(x != y for x, y in zip(a, b))


def check():
    ok = []

    # 1. Trigrams <-> {0,1}^3 is a bijection.
    assert set(TRIGRAMS.values()) == set(product((0, 1), repeat=3))
    ok.append("八卦 ↔ {0,1}³ is a bijection (8 = 2³)")

    # 2. Independent check against Unicode: U+2630..U+2637 encode yin = 1 with the
    #    bottom line as the high bit, so code point offset = 7 − value.
    for name, bits in TRIGRAMS.items():
        ch = chr(0x2630 + 7 - value(bits))
        assert unicodedata.name(ch) == "TRIGRAM FOR " + UNICODE_IMAGE[IMAGE[name]], (name, ch)
    ok.append("line table agrees with the Unicode trigram block U+2630–U+2637")

    # 3. 两仪/四象/八卦/六十四卦 = 2^1, 2^2, 2^3, 2^6.
    assert [len(list(product((0, 1), repeat=n))) for n in (1, 2, 3, 6)] == [2, 4, 8, 64]
    ok.append("两仪, 四象, 八卦, 六十四卦 = |{0,1}ⁿ| for n = 1, 2, 3, 6")

    # 4. 先天 order is binary 7, 6, ..., 0 (bottom line = most significant bit).
    assert [value(TRIGRAMS[t]) for t in XIANTIAN_ORDER] == list(range(7, -1, -1))
    ok.append("先天八卦次序 乾兑离震巽坎艮坤 = binary 7, 6, …, 0 (bottom line as high bit)")

    # 5. 先天 64 order = lower trigram major, upper trigram minor, so binary 63, 62, ...
    for k, (_, lower, upper) in enumerate(XIANTIAN_64_HEAD):
        assert 8 * value(TRIGRAMS[lower]) + value(TRIGRAMS[upper]) == 63 - k
    ok.append("先天六十四卦次序 begins 乾 夬 大有 大壮 小畜 需 大畜 泰 履 = binary 63, 62, …, 55")

    # 6. The cube Q3: changing one line = an edge; 12 edges, every vertex of degree 3.
    names = list(TRIGRAMS)
    edges = [(a, b) for a, b in combinations(names, 2) if hamming(TRIGRAMS[a], TRIGRAMS[b]) == 1]
    assert len(edges) == 12
    assert all(sum(n in e for e in edges) == 3 for n in names)
    ok.append("changing one line = an edge of the cube Q₃ (12 edges, each trigram has 3 neighbours)")

    # 7. 错卦 = complement = antipodal point; 先天 opposite positions are exactly the complements.
    for pair in XIANTIAN_OPPOSITES:
        a, b = pair
        assert complement(TRIGRAMS[a]) == TRIGRAMS[b]
        assert hamming(TRIGRAMS[a], TRIGRAMS[b]) == 3
    ok.append("错卦 = x ↦ x ⊕ 111 (antipode); the 先天 opposite pairs 乾坤 兑艮 离坎 震巽 are all 错卦 pairs")

    # 8. 综卦 = reversal of line order; matches the traditional pairs.
    inv = {v: k for k, v in TRIGRAMS.items()}
    for name, bits in TRIGRAMS.items():
        assert inv[reverse(bits)] == ZONG_TRADITIONAL[name]
    ok.append("综卦 = line reversal: 震↔艮, 巽↔兑; 乾 坤 离 坎 are self-symmetric")

    # 9. Complement and reversal generate a Klein four-group acting on the trigrams.
    ident = lambda x: x
    cr = lambda x: complement(reverse(x))
    ops = [ident, complement, reverse, cr]
    for f, g in product(ops, repeat=2):
        h = lambda x, f=f, g=g: f(g(x))
        assert any(all(h(b) == k(b) for b in TRIGRAMS.values()) for k in ops)
    for f in ops:
        assert all(f(f(b)) == b for b in TRIGRAMS.values())
    ok.append("{identity, 错, 综, 错综} is a Klein four-group (Z₂ × Z₂)")

    return ok


if __name__ == "__main__":
    for line in check():
        print("✓", line)
