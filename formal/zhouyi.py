"""《周易》经文页的结构检查。

Checks the hexagram pages docs/zhouyi/shangjing.md and xiajing.md, which are
transcribed from Wikisource. Two pieces of the text describe each hexagram's
lines independently: the heading line 「X下Y上」 (lower and upper trigram) and the
line labels of the line statements (初九 / 六二 …, 九 = yang, 六 = yin).
This script verifies that they agree, and checks the received (King Wen) order.

Run:  python formal/zhouyi.py      (exit code 0 = all checks pass)
"""

import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from bagua import TRIGRAMS  # noqa: E402  (lines bottom → top, 1 = yang)

ROOT = pathlib.Path(__file__).resolve().parent.parent
TRAD = {"兌": "兑", "離": "离"}
POS = ["初", "二", "三", "四", "五", "上"]


def parse():
    gua = []
    for name in ("shangjing.md", "xiajing.md"):
        text = (ROOT / "docs" / "zhouyi" / name).read_text(encoding="utf-8")
        for m in re.finditer(r"^## (\d+) (\S+) (\S)\n\n<p class=\"gua-trig\">(.)下(.)上</p>\n\n"
                             r"<div class=\"yuanwen\" markdown>\n(.*?)\n</div>", text, re.M | re.S):
            n, title, sym, lo, up, body = m.groups()
            labels = re.findall(r"^(初[九六]|[九六][二三四五]|上[九六]|用[九六])[：，]", body, re.M)
            gua.append(dict(n=int(n), name=title, sym=sym, part=name,
                            lines=TRIGRAMS[TRAD.get(lo, lo)] + TRIGRAMS[TRAD.get(up, up)], labels=labels))
    return gua


def check():
    ok = []
    g = parse()
    assert [x["n"] for x in g] == list(range(1, 65)), "hexagrams 1–64 in order"
    assert sum(x["part"] == "shangjing.md" for x in g) == 30 and sum(x["part"] == "xiajing.md" for x in g) == 34
    ok.append("64 hexagrams, numbered 1–64: 上经 30, 下经 34")

    for x in g:
        assert x["sym"] == chr(0x4DC0 + x["n"] - 1), f"{x['name']}: Unicode hexagram U+{0x4DC0 + x['n'] - 1:04X}"
    ok.append("each heading carries the Unicode hexagram of its position (U+4DC0 … U+4DFF are in the received order)")

    for x in g:
        six = [l for l in x["labels"] if not l.startswith("用")]
        assert len(six) == 6, f"{x['name']}: {len(six)} line labels"
        for i, (lab, bit) in enumerate(zip(six, x["lines"])):
            pos = lab[0] if lab[0] in "初上" else lab[1]
            num = lab[1] if lab[0] in "初上" else lab[0]
            assert pos == POS[i], f"{x['name']}: label {lab} at line {i + 1}"
            assert (num == "九") == (bit == 1), f"{x['name']}: {lab} disagrees with 「下/上」 trigrams"
        extra = [l for l in x["labels"] if l.startswith("用")]
        assert extra == ({1: ["用九"], 2: ["用六"]}.get(x["n"], [])), f"{x['name']}: {extra}"
    ok.append("for all 64, the line labels (九 = yang, 六 = yin, 初 … 上) agree with the 「X下Y上」 trigrams; 用九/用六 only in 乾/坤")

    pats = [x["lines"] for x in g]
    assert len(set(pats)) == 64
    ok.append("the 64 line patterns are distinct, so they exhaust {0,1}⁶")

    for k in range(0, 64, 2):
        a, b = pats[k], pats[k + 1]
        if a == a[::-1]:
            assert b == tuple(1 - v for v in a), f"pair {k + 1}/{k + 2}"
        else:
            assert b == a[::-1], f"pair {k + 1}/{k + 2}"
    ok.append("received order: each pair (2k−1, 2k) is a hexagram and its inversion, "
              "or its complement when the hexagram is symmetric (4 such pairs)")
    return ok


if __name__ == "__main__":
    for line in check():
        print("✓", line)
