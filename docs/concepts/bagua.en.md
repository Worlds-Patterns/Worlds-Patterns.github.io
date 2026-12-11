# Bagua 八卦 · The Eight Trigrams

## Source

<div class="yuanwen" markdown>
天地定位，山泽通气，雷风相薄，水火不相射，八卦相错。
</div>

"Heaven and earth fix their positions; mountain and lake exchange their *qi* `[chee]`; thunder and wind press against each other; water and fire do not attack each other; the eight trigrams (Bagua 八卦 `[bah-gwah]`) interlace with one another." (*Shuogua*, *Book of Changes*.) Each trigram has three lines and is traditionally associated with a natural image: Qian 乾 (heaven), Kun 坤 (earth), Gen 艮 (mountain), Dui 兑 (lake), Zhen 震 (thunder), Xun 巽 (wind), Kan 坎 (water), Li 离 (fire). The four pairs named in the passage are exactly the four complement pairs discussed below, and also the four pairs that face each other across the **Xiantian 先天** circular arrangement (traditionally attributed to Fuxi).

## Structure: the cube $Q_3$

Each of the three lines is either yin or yang, so the eight trigrams form the 8 vertices of the three-dimensional Boolean cube.

<div data-fig-group markdown>
<figure class="wp-fig"><svg data-fig="cube" viewBox="0 0 440 380"></svg><figcaption>The selected trigram is blue and its complement orange, joined by a dashed line. Each vertex is labeled (bottom line, middle line, top line).</figcaption></figure>
<div class="wp-tri"><div class="wp-tri-lines" data-fig="tri-lines"></div><div class="wp-tri-info" data-fig="tri-info"></div></div>
</div>

| Trigram | Pronunciation | Lines (bottom→top) | Xiantian order | Binary value $v$ | Complement (`Cuogua 错卦`) | Reversal (`Zonggua 综卦`) |
|---|---|---|---|---|---|---|
| ☰ Qian 乾 | `[chyen]` | 111 | 1 | 7 | Kun 坤 | Qian 乾 |
| ☱ Dui 兑 | `[dway]` | 110 | 2 | 6 | Gen 艮 | Xun 巽 |
| ☲ Li 离 | `[lee]` | 101 | 3 | 5 | Kan 坎 | Li 离 |
| ☳ Zhen 震 | `[juhn]` | 100 | 4 | 4 | Xun 巽 | Gen 艮 |
| ☴ Xun 巽 | `[shween]` *(approx., rounded lips)* | 011 | 5 | 3 | Zhen 震 | Dui 兑 |
| ☵ Kan 坎 | `[kahn]` | 010 | 6 | 2 | Li 离 | Kan 坎 |
| ☶ Gen 艮 | `[guhn]` | 001 | 7 | 1 | Dui 兑 | Zhen 震 |
| ☷ Kun 坤 | `[kwuhn]` | 000 | 8 | 0 | Qian 乾 | Kun 坤 |

## Formalization

Treat the trigrams as elements of $\{0,1\}^3$ with solid yang $=1$ and broken yin $=0$, and define a binary valuation $v(b_0, b_1, b_2) = 4b_0 + 2b_1 + b_2$ reading from the bottom line $b_0$ to the top line $b_2$:

- **Changing one line** is a move of Hamming distance 1 along one edge of the cube. The cube has 12 edges, and every trigram has exactly 3 neighbors.
- **Complement (`Cuogua 错卦`)** is bit complement (Boolean negation per line), $x \mapsto x \oplus 111$, which maps each trigram to its antipodal vertex.
- **Reversal (`Zonggua 综卦`)** reverses the order of the lines, turning the three-line figure upside down. Zhen 震 / Gen 艮 and Xun 巽 / Dui 兑 are reversal pairs; Qian 乾, Kun 坤, Li 离, and Kan 坎 are palindromic and remain unchanged.
- **Xiantian 先天 order (traditionally attributed to Fuxi):** Qian 乾 1, Dui 兑 2, Li 离 3, Zhen 震 4, Xun 巽 5, Kan 坎 6, Gen 艮 7, Kun 坤 8. Under the binary encoding chosen here, this sequence corresponds to

$$
v(\text{Qian}) = 7,\quad v(\text{Dui}) = 6,\quad \dots,\quad v(\text{Kun}) = 0 .
$$

- **Xiantian arrangement:** the four pairs that face each other across the circle (Qian 乾–Kun 坤, Dui 兑–Gen 艮, Li 离–Kan 坎, Zhen 震–Xun 巽) are all complements—placing antipodal vertices of the cube opposite one another.
- **Klein four-group ($\mathbb{Z}_2 \times \mathbb{Z}_2$) and orbits:** identity $I$, complement $C$, reversal $R$, and their composition $CR = RC$ satisfy $C^2 = R^2 = I$ and commute, forming the Klein four-group. Notice that a group of four operations does not produce four distinct trigrams on every starting figure: for the asymmetric trigrams (Zhen 震, Xun 巽, Gen 艮, Dui 兑), the four operations cycle through an orbit of size 4; for the palindromic trigrams (Qian 乾, Kun 坤, Li 离, Kan 坎), reversal leaves the figure fixed ($R(x)=x$), so their orbits have size 2 (`{Qian, Kun}` and `{Li, Kan}`).

<div class="wp-fig wp-klein-fig" data-fig="klein"></div>

- **Hexagrams ($\{0,1\}^6$):** ordered pairs of lower and upper trigrams yield all 64 hexagrams, where the **Xiantian order** corresponds to the binary integers $63, 62, \dots, 0$ under $8\,v(\text{lower}) + v(\text{upper})$.

Every finite combinatorial claim above—including all 64 hexagrams cross-checked against an independent *Zhouyi* composition table and the Unicode trigram block (`U+2630–U+2637`)—is verified in [`formal/bagua.py`](https://github.com/Worlds-Patterns/Worlds-Patterns.github.io/blob/main/formal/bagua.py).

## Scope and limits

- **Follows from the structure:** the number of trigrams ($8$), adjacency along cube edges, complement and reversal symmetries, Klein four-group orbits, and the antipodal pairing of the Xiantian arrangement.
- **Convention:** the natural images (heaven, earth, thunder, wind, …), compass directions in the **Houtian 后天 arrangement** (traditionally attributed to King Wen: Li 离 south, Kan 坎 north, Zhen 震 east, Dui 兑 west, …), Wuxing 五行 assignments (Zhen 震 and Xun 巽 as Mu 木, Li 离 as Huo 火, …), and family or social correspondences do not follow from the Boolean cube encoding.

## My notes and related readings

<!-- 注释:八卦 -->

