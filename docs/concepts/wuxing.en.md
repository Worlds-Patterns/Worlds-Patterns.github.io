# The Five Phases

## Source

<div class="yuanwen" markdown>
五行：一曰水，二曰火，三曰木，四曰金，五曰土。
</div>

"The five phases: first water, second fire, third wood, fourth metal, fifth earth." (*Hong Fan*, *Book of Documents*.) The passage only lists the phases and their properties; its order (water, fire, wood, metal, earth) is **not** the later generating order. Systematic generating and overcoming cycles appear in texts from the Warring States to the Han.

We translate 五行 as "five phases", the standard sinological rendering: 行 denotes a process or stage, not a material element.

## Structure: a cycle of five

<figure class="wp-fig"><svg data-fig="wuxing" viewBox="0 0 400 380"></svg><figcaption>Click a phase to label its four relations. Solid arrows: generating (+1). Dashed arrows: overcoming (+2).</figcaption></figure>

- Generating: wood → fire → earth → metal → water → wood
- Overcoming: wood → earth → water → fire → metal → wood

## Formalization

Number the phases in generating order: wood $=0$, fire $=1$, earth $=2$, metal $=3$, water $=4$. Then

$$
\text{generates}: x \mapsto x + 1, \qquad \text{overcomes}: x \mapsto x + 2 \pmod 5 .
$$

For any ordered pair $(a, b)$, the difference $b - a \in \mathbb{Z}_5$ fixes the relation, and the five cases are exhaustive and exclusive:

| $b-a$ | 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| Relation | same | $a$ generates $b$ | $a$ overcomes $b$ | $b$ overcomes $a$ | $b$ generates $a$ |

So the generating and overcoming relations are not ten independently stipulated pairs. They are two translations on a cyclic group. Together they give every pair of phases exactly one directed edge: a complete circulant tournament. The "insulting" relation of Chinese medicine (相侮, the overcome phase acting back on its overcomer) is $x \mapsto x - 2$ in the same group.

Multiply the phases by yin–yang $\mathbb{Z}_2$ and you get the ten stems; see [Stems & branches](ganzhi.md).

## Limits

- **Follows from the structure:** the five-way partition of relations, and that generating and overcoming are translations.
- **Convention:** what each phase is associated with (direction, season, organ, colour, taste, …) is a classification that varies between texts.
- **Does not formalize:** the strength of generating and overcoming, e.g. when overcoming succeeds and when it is reversed. That depends on each school's conditions, which is exactly what the text-by-text reading examines.
- **Not claimed:** that the five phases describe transformations of matter or energy.

## Related notes

<!-- 注释:五行 -->
