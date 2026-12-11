"""八卦的形式化模型，以及对「八卦」「阴阳」概念页有限组合结构断言的机器验证。

Formal model of the eight trigrams and sixty-four hexagrams, with machine checks
for the finite combinatorial structures on the site's Yin and Yang and Bagua
pages (not historical provenance or cultural interpretations).

Run:  python formal/bagua.py      (exit code 0 = all finite structures verified)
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

# Complete 64-hexagram Xiantian (Shao Yong / Fuxi) sequence, as (name, lower, upper),
# corresponding to binary values 63 down to 0 with the lower trigram as the high 3 bits.
XIANTIAN_64 = [
    ("乾", "乾", "乾"), ("夬", "乾", "兑"), ("大有", "乾", "离"), ("大壮", "乾", "震"),
    ("小畜", "乾", "巽"), ("需", "乾", "坎"), ("大畜", "乾", "艮"), ("泰", "乾", "坤"),
    ("履", "兑", "乾"), ("兑", "兑", "兑"), ("睽", "兑", "离"), ("归妹", "兑", "震"),
    ("中孚", "兑", "巽"), ("节", "兑", "坎"), ("损", "兑", "艮"), ("临", "兑", "坤"),
    ("同人", "离", "乾"), ("革", "离", "兑"), ("离", "离", "离"), ("丰", "离", "震"),
    ("家人", "离", "巽"), ("既济", "离", "坎"), ("贲", "离", "艮"), ("明夷", "离", "坤"),
    ("无妄", "震", "乾"), ("随", "震", "兑"), ("噬嗑", "震", "离"), ("震", "震", "震"),
    ("益", "震", "巽"), ("屯", "震", "坎"), ("颐", "震", "艮"), ("复", "震", "坤"),
    ("姤", "巽", "乾"), ("大过", "巽", "兑"), ("鼎", "巽", "离"), ("恒", "巽", "震"),
    ("巽", "巽", "巽"), ("井", "巽", "坎"), ("蛊", "巽", "艮"), ("升", "巽", "坤"),
    ("讼", "坎", "乾"), ("困", "坎", "兑"), ("未济", "坎", "离"), ("解", "坎", "震"),
    ("涣", "坎", "巽"), ("坎", "坎", "坎"), ("蒙", "坎", "艮"), ("师", "坎", "坤"),
    ("遁", "艮", "乾"), ("咸", "艮", "兑"), ("旅", "艮", "离"), ("小过", "艮", "震"),
    ("渐", "艮", "巽"), ("蹇", "艮", "坎"), ("艮", "艮", "艮"), ("谦", "艮", "坤"),
    ("否", "坤", "乾"), ("萃", "坤", "兑"), ("晋", "坤", "离"), ("豫", "坤", "震"),
    ("观", "坤", "巽"), ("比", "坤", "坎"), ("剥", "坤", "艮"), ("坤", "坤", "坤"),
]

# Independent received Zhouyi (King Wen) 64-hexagram composition table #1..#64.
KING_WEN_64 = [
    ("乾", "乾", "乾"), ("坤", "坤", "坤"), ("屯", "震", "坎"), ("蒙", "坎", "艮"),
    ("需", "乾", "坎"), ("讼", "坎", "乾"), ("师", "坎", "坤"), ("比", "坤", "坎"),
    ("小畜", "乾", "巽"), ("履", "兑", "乾"), ("泰", "乾", "坤"), ("否", "坤", "乾"),
    ("同人", "离", "乾"), ("大有", "乾", "离"), ("谦", "艮", "坤"), ("豫", "坤", "震"),
    ("随", "震", "兑"), ("蛊", "巽", "艮"), ("临", "兑", "坤"), ("观", "坤", "巽"),
    ("噬嗑", "震", "离"), ("贲", "离", "艮"), ("剥", "坤", "艮"), ("复", "震", "坤"),
    ("无妄", "震", "乾"), ("大畜", "乾", "艮"), ("颐", "震", "艮"), ("大过", "巽", "兑"),
    ("坎", "坎", "坎"), ("离", "离", "离"), ("咸", "艮", "兑"), ("恒", "巽", "震"),
    ("遁", "艮", "乾"), ("大壮", "乾", "震"), ("晋", "坤", "离"), ("明夷", "离", "坤"),
    ("家人", "离", "巽"), ("睽", "兑", "离"), ("蹇", "艮", "坎"), ("解", "坎", "震"),
    ("损", "兑", "艮"), ("益", "震", "巽"), ("夬", "乾", "兑"), ("姤", "巽", "乾"),
    ("萃", "坤", "兑"), ("升", "巽", "坤"), ("困", "坎", "兑"), ("井", "巽", "坎"),
    ("革", "离", "兑"), ("鼎", "巽", "离"), ("震", "震", "震"), ("艮", "艮", "艮"),
    ("渐", "艮", "巽"), ("归妹", "兑", "震"), ("丰", "离", "震"), ("旅", "艮", "离"),
    ("巽", "巽", "巽"), ("兑", "兑", "兑"), ("涣", "坎", "巽"), ("节", "兑", "坎"),
    ("中孚", "兑", "巽"), ("小过", "艮", "震"), ("既济", "离", "坎"), ("未济", "坎", "离"),
]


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


def hex_bits(lower: str, upper: str) -> tuple[int, ...]:
    return TRIGRAMS[lower] + TRIGRAMS[upper]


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

    # 5. Full 64-hexagram check: 先天 order maps bijectively onto binary 63..0
    #    and matches the independent received Zhouyi composition table KING_WEN_64.
    assert len(XIANTIAN_64) == 64 and len(KING_WEN_64) == 64
    assert set(XIANTIAN_64) == set(KING_WEN_64)
    assert len({name for name, _, _ in XIANTIAN_64}) == 64
    for k, (name, lower, upper) in enumerate(XIANTIAN_64):
        assert 8 * value(TRIGRAMS[lower]) + value(TRIGRAMS[upper]) == 63 - k, (k, name)
    for m in range(32):
        _, l1, u1 = KING_WEN_64[2 * m]
        _, l2, u2 = KING_WEN_64[2 * m + 1]
        h1, h2 = hex_bits(l1, u1), hex_bits(l2, u2)
        expected = complement(h1) if reverse(h1) == h1 else reverse(h1)
        assert h2 == expected, (KING_WEN_64[2 * m], KING_WEN_64[2 * m + 1])
    ok.append("先天六十四卦次序 (all 64 hexagrams, 乾→坤) = binary 63, 62, …, 0; cross-checked against Zhouyi table")

    # 6. The cube Q3: changing one line = an edge; 12 edges, every vertex of degree 3.
    names = list(TRIGRAMS)
    edges = [(a, b) for a, b in combinations(names, 2) if hamming(TRIGRAMS[a], TRIGRAMS[b]) == 1]
    assert len(edges) == 12
    assert all(sum(n in e for e in edges) == 3 for n in names)
    ok.append("changing one line = an edge of the cube Q₃ (12 edges, each trigram has 3 neighbors)")

    # 7. 错卦 = bit complement (Boolean negation x ↦ 1 − x per line) = antipodal point.
    for pair in XIANTIAN_OPPOSITES:
        a, b = pair
        assert complement(TRIGRAMS[a]) == TRIGRAMS[b]
        assert hamming(TRIGRAMS[a], TRIGRAMS[b]) == 3
    ok.append("错卦 = bit complement x ↦ x ⊕ 111 (antipode); the 先天 opposite pairs 乾坤 兑艮 离坎 震巽 are all 错卦 pairs")

    # 8. 综卦 = reversal of line order; matches the traditional pairs.
    inv = {v: k for k, v in TRIGRAMS.items()}
    for name, bits in TRIGRAMS.items():
        assert inv[reverse(bits)] == ZONG_TRADITIONAL[name]
    ok.append("综卦 = line reversal: 震↔艮, 巽↔兑; 乾 坤 离 坎 are self-symmetric")

    # 9. Complement and reversal generate a Klein four-group acting on the trigrams,
    #    partitioning the 8 trigrams into two orbits of size 2 and one orbit of size 4.
    ident = lambda x: x
    cr = lambda x: complement(reverse(x))
    ops = [ident, complement, reverse, cr]
    for f, g in product(ops, repeat=2):
        h = lambda x, f=f, g=g: f(g(x))
        assert any(all(h(b) == k(b) for b in TRIGRAMS.values()) for k in ops)
    for f in ops:
        assert all(f(f(b)) == b for b in TRIGRAMS.values())
    orbits = {frozenset(inv[f(bits)] for f in ops) for bits in TRIGRAMS.values()}
    assert orbits == {frozenset({"乾", "坤"}), frozenset({"离", "坎"}), frozenset({"震", "巽", "艮", "兑"})}
    assert sorted(len(o) for o in orbits) == [2, 2, 4]
    ok.append("{identity, 错, 综, 错综} is a Klein four-group (Z₂ × Z₂) with orbits of size 2, 2, 4")

    return ok


if __name__ == "__main__":
    for line in check():
        print("✓", line)
