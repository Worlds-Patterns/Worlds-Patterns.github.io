# The Eight Trigrams

## Source

<div class="yuanwen" markdown>
天地定位，山泽通气，雷风相薄，水火不相射，八卦相错。
</div>

"Heaven and earth fix the positions; mountain and lake exchange their breath; thunder and wind press on each other; water and fire do not clash; the eight trigrams intermingle." (*Shuogua*, *Book of Changes*.) Each trigram consists of three lines and is traditionally paired with a natural image: Qian heaven, Kun earth, Gen mountain, Dui lake, Zhen thunder, Xun wind, Kan water, Li fire. The four pairs named here (heaven–earth, mountain–lake, thunder–wind, water–fire) are exactly the four complement pairs discussed below, and the four opposite pairs of the Fu Xi arrangement.

## Structure: the cube $Q_3$

Each of three lines is yin or yang, so the eight trigrams are exactly the 8 vertices of the three-dimensional Boolean cube.

<div data-fig-group markdown>
<figure class="wp-fig"><svg data-fig="cube" viewBox="0 0 440 380"></svg><figcaption>The current trigram is blue, its complement orange, joined by a dashed line. Vertex coordinates are (bottom, middle, top) line.</figcaption></figure>
<div class="wp-tri"><div class="wp-tri-lines" data-fig="tri-lines"></div><div class="wp-tri-info" data-fig="tri-info"></div></div>
</div>

| Trigram | Lines (bottom→top) | Fu Xi order | Binary value | Complement 错 | Reversal 综 |
|---|---|---|---|---|---|
| ☰ Qian 乾 | 111 | 1 | 7 | Kun | Qian |
| ☱ Dui 兑 | 110 | 2 | 6 | Gen | Xun |
| ☲ Li 离 | 101 | 3 | 5 | Kan | Li |
| ☳ Zhen 震 | 100 | 4 | 4 | Xun | Gen |
| ☴ Xun 巽 | 011 | 5 | 3 | Zhen | Dui |
| ☵ Kan 坎 | 010 | 6 | 2 | Li | Kan |
| ☶ Gen 艮 | 001 | 7 | 1 | Dui | Zhen |
| ☷ Kun 坤 | 000 | 8 | 0 | Qian | Kun |

## Formalization

Treat the trigrams as $\{0,1\}^3$ and read them as binary numbers with the bottom line as the most significant bit:

- **Changing one line** = Hamming distance 1 = an edge of the cube. The cube has 12 edges; every trigram has exactly 3 neighbours.
- **Complement (错)** = bitwise NOT, $x \mapsto x \oplus 111$: the antipodal vertex.
- **Reversal (综)** = reverse the line order (turn the figure upside down). Zhen/Gen and Xun/Dui are reversal pairs; Qian, Kun, Li and Kan are unchanged.
- **Fu Xi (先天) order**: Qian 1, Dui 2, Li 3, Zhen 4, Xun 5, Kan 6, Gen 7, Kun 8 is exactly binary $7, 6, \dots, 0$.
- **Fu Xi arrangement**: the four opposite pairs (Qian–Kun, Dui–Gen, Li–Kan, Zhen–Xun) are all complements. The arrangement places antipodes of the cube opposite each other on the circle.
- {identity, complement, reversal, both} forms a Klein four-group $\mathbb{Z}_2 \times \mathbb{Z}_2$.
- The 64 hexagrams are $\{0,1\}^6$, i.e. ordered pairs of trigrams; the Fu Xi hexagram order is binary $63, 62, \dots, 0$.

Every item is checked in [`formal/bagua.py`](https://github.com/Worlds-Patterns/Worlds-Patterns.github.io/blob/main/formal/bagua.py); the line table is also cross-checked against the Unicode trigram characters (U+2630–U+2637).

## Limits

- **Follows from the structure:** the number of trigrams, adjacency, complement and reversal, the Fu Xi order and opposite pairs.
- **Convention:** the images (heaven, earth, thunder, wind, …), the directions (in the later King Wen arrangement: Li south, Kan north, Zhen east, Dui west, …), the five-phase assignments (Zhen and Xun wood, Li fire, …), and the human-affairs associations. None of these follows from the Boolean structure; the King Wen directions in particular show no algebraic pattern.
- **Not claimed:** that trigrams foretell fortune.

## Related notes

<!-- 注释:八卦 -->
