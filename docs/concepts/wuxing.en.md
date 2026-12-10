# The Five Phases

## Source

<div class="yuanwen" markdown>
五行：一曰水，二曰火，三曰木，四曰金，五曰土。
</div>

"The five phases: first water, second fire, third wood, fourth metal, fifth earth." (*Hong Fan*, *Book of Documents*.) The passage only lists the phases and their properties, and its order (water, fire, wood, metal, earth) is **not** the later generating order. The two cycles, in which each phase generates (生) one phase and controls (克) another, are first set out systematically in texts of the Warring States and Han periods.

We translate 五行 as "five phases", the standard rendering in sinology: 行 means a process or stage, not a material element. For 克 we write "controls"; other books use "overcomes", "conquers" or "restrains".

## Structure: a cycle of five

<figure class="wp-fig"><svg data-fig="wuxing" viewBox="0 0 400 380"></svg><figcaption>Click a phase to label its relations to the other four. Solid arrows: generating (+1). Dashed arrows: controlling (+2).</figcaption></figure>

- Generating: wood → fire → earth → metal → water → wood
- Controlling: wood → earth → water → fire → metal → wood

## Formalization

Number the phases in generating order: wood $=0$, fire $=1$, earth $=2$, metal $=3$, water $=4$. Then

$$
\text{generates}: x \mapsto x + 1, \qquad \text{controls}: x \mapsto x + 2 \pmod 5 .
$$

For any ordered pair $(a, b)$, the difference $b - a \in \mathbb{Z}_5$ determines the relation, and the five cases are exhaustive and mutually exclusive:

| $b-a$ | 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| Relation | same | $a$ generates $b$ | $a$ controls $b$ | $b$ controls $a$ | $b$ generates $a$ |

So the generating and controlling relations are not ten independently stipulated pairs. They are two translations on a cyclic group, and together they put exactly one directed edge between every pair of phases: a circulant tournament on five vertices. The "counter-control" relation of Chinese medicine (相侮, in which the controlled phase acts back on the phase that controls it) is $x \mapsto x - 2$ in the same group.

Pairing each phase with a polarity (the direct product $\mathbb{Z}_2 \times \mathbb{Z}_5$) gives the ten stems; see [Stems & branches](ganzhi.md).

## Scope and limits

- **Follows from the structure:** the division of all pairs into five relations, and the fact that generating and controlling are translations.
- **Convention:** the things each phase is associated with (direction, season, organ, colour, taste, …). These classifications vary from text to text.
- **Resists formalization:** how strong a generating or controlling relation is, for example when control succeeds and when it is reversed. That depends on conditions that differ from school to school, and those conditions are what the reading of each book examines.
- **Not claimed:** that the five phases describe any transformation of matter or energy.

## Related annotations

<!-- 注释:五行 -->
