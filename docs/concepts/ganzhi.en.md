# Stems & Branches

This page writes the stem–branch system as discrete-mathematical objects. Every claim is checked by [`formal/ganzhi.py`](https://github.com/Worlds-Patterns/Worlds-Patterns.github.io/blob/main/formal/ganzhi.py), which runs on every site build.

!!! info "Scope"
    The mathematics here is elementary: finite cyclic groups, direct products, cosets. It describes the internal structure of a **symbolic convention** and makes no claim about the external world.

## 1. Stems: $\mathbb{Z}_2 \times \mathbb{Z}_5$

Number the ten stems $i = 0,\dots,9$ (甲 $=0$ … 癸 $=9$). The map

$$
i \;\mapsto\; (\,i \bmod 2,\; \lfloor i/2 \rfloor\,) \in \mathbb{Z}_2 \times \mathbb{Z}_5
$$

is a bijection. The first coordinate is polarity ($0$ yang, $1$ yin); the second is phase ($0$ wood, $1$ fire, $2$ earth, $3$ metal, $4$ water).

| | Wood 0 | Fire 1 | Earth 2 | Metal 3 | Water 4 |
|---|---|---|---|---|---|
| **Yang 0** | 甲 jia | 丙 bing | 戊 wu | 庚 geng | 壬 ren |
| **Yin 1** | 乙 yi | 丁 ding | 己 ji | 辛 xin | 癸 gui |

Note that this is **not** the Chinese-Remainder isomorphism $\mathbb{Z}_{10} \cong \mathbb{Z}_2 \times \mathbb{Z}_5$ (that map, $i \mapsto (i \bmod 2,\, i \bmod 5)$, would put 乙 under fire). The stems' linear order is not compatible with the group structure of $\mathbb{Z}_2\times\mathbb{Z}_5$; it is the latter that does the work.

## 2. Phase relations: translations on $\mathbb{Z}_5$

Number the phases in generating order (wood, fire, earth, metal, water $=0..4$). Then

$$
\text{generates}: x \mapsto x+1, \qquad \text{overcomes}: x \mapsto x+2 \pmod 5 .
$$

For any ordered pair $(a,b)$, the difference $b-a \in \mathbb{Z}_5$ falls into exactly one of five relations:

| $b-a$ | 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| Relation | same | $a$ generates $b$ | $a$ overcomes $b$ | $b$ overcomes $a$ | $b$ generates $a$ |

So the generating and overcoming relations are not five arbitrary stipulated pairs each. They are two translations on a cyclic group of order 5, which together form a complete circulant tournament.

## 3. The Ten Gods: a difference of stems

Relative to the day stem $d$, the "Ten God" of another stem $x$ depends only on

$$
x - d \;\in\; \mathbb{Z}_2 \times \mathbb{Z}_5 ,
$$

that is, (same or different polarity) × (phase relation):

| Phase difference | Same polarity | Different polarity |
|---|---|---|
| 0 same as self | Companion 比肩 | Rob Wealth 劫财 |
| 1 self generates | Eating God 食神 | Hurting Officer 伤官 |
| 2 self overcomes | Indirect Wealth 偏财 | Direct Wealth 正财 |
| 3 overcomes self | Seven Killings 七杀 | Direct Officer 正官 |
| 4 generates self | Indirect Resource 偏印 | Direct Resource 正印 |

Traditionally the Ten Gods are memorized as a separate table for each of the ten day stems (100 cells). Here they compress to one $5 \times 2$ table. The check script compares it cell by cell against independently transcribed traditional tables for day stems 甲 and 乙.

## 4. The sexagenary cycle: a subgroup of $\mathbb{Z}_{10} \times \mathbb{Z}_{12}$

The 60-cycle advances stem and branch together: $n \mapsto (n \bmod 10,\; n \bmod 12)$. Its image is

$$
H = \{(x,y) \in \mathbb{Z}_{10}\times\mathbb{Z}_{12} \;:\; x \equiv y \pmod 2\}, \qquad |H| = \operatorname{lcm}(10,12) = 60 .
$$

$H$ has index 2. This is why 甲子 occurs but 甲丑 never does: yang stems pair only with yang branches, and yin with yin.

## 5. Branches: $\mathbb{Z}_{12}$ and the dihedral group

Number the branches 子 $=0$ … 亥 $=11$.

| Relation | Traditional examples | Structure |
|---|---|---|
| Six Clashes 六冲 | 子午, 卯酉 | Rotation $x \mapsto x+6$ (the unique element of order 2 in $\mathbb{Z}_{12}$) |
| Six Combinations 六合 | 子丑, 寅亥, 午未 | Reflection $x \mapsto 1-x$ (an element of $D_{12}$, the symmetry group of the 12-gon) |
| Triads 三合 | 申子辰, 亥卯未 | The 4 cosets of the subgroup $\langle 4\rangle = \{0,4,8\}$; quotient $\cong \mathbb{Z}_4$ |
| Directional sets 三会 | 寅卯辰, 巳午未 | Contiguous intervals: **not** a group-theoretic object |

The directional sets are a counterexample: they are grouped by compass direction and follow none of the algebra above. We list them partly to show that not every rule can be algebraized.

## 6. Stem combinations: $+5$ on $\mathbb{Z}_{10}$

甲己, 乙庚, 丙辛, 丁壬 and 戊癸 all satisfy $y = x + 5 \pmod{10}$. In the language of §3: in each pair, **the yin stem is the yang stem's Direct Wealth**.

## 7. State space

The month stem is determined by the year stem and month branch, and the hour stem by the day stem and hour branch. A four-pillar chart therefore has at most

$$
60 \times 12 \times 60 \times 12 = 518{,}400
$$

states.

## 8. What does not formalize cleanly

Most of what the *Di Tian Sui* actually discusses lies **outside** the algebra above:

- **Hidden stems in branches (藏干).** Which stems each branch contains, and in what proportions, varies by school. There is no single definition.
- **Strength (旺衰).** Judging the day stem's strength combines season, roots and exposed stems; the text gives no numerical rule.
- **Transformation and "following" (从化, 假从, 假化).** Whether these hold depends on threshold judgments. This is where the commentators disagree most.
- **Climate adjustment, mediation, clarity (调候, 通关, 清浊).** Holistic assessments that resist reduction to local rules.

These are the focus of the chapter-by-chapter reading: state each rule as precisely as possible, then record where it cannot be stated precisely and how the commentators diverge.

## Related notes

<!-- 注释:干支 -->

## Running the checks

```bash
python formal/ganzhi.py
```
