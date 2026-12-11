# Wuxing 五行 · The Five Phases

## Source

<div class="yuanwen" markdown>
五行：一曰水，二曰火，三曰木，四曰金，五曰土。
</div>

"The five phases: first water, second fire, third wood, fourth metal, fifth earth." (*Hong Fan*, *Book of Documents*.) The passage only lists the phases and their properties, and its order (Shui 水, Huo 火, Mu 木, Jin 金, Tu 土) is **not** the later generating order. The two cycles, in which each phase generates (`+1`, 生) one phase and controls (`+2`, 克) another, are first set out systematically in texts of the Warring States and Han periods.

On this site we refer to the system as **Wuxing 五行** `[woo-sheeng]` and keep the five phase names with their Chinese characters (**Mu 木**, **Huo 火**, **Tu 土**, **Jin 金**, **Shui 水**) in structural diagrams, while stating operations directly in English (`generates (+1)`, `controls (+2)`). Each name indexes a state on a 5-cycle (行), not a chemical substance.

<!-- 术语卡:system.wuxing,phase.mu,phase.huo,phase.tu,phase.jin,phase.shui -->

## Structure: a cycle of five

<figure class="wp-fig"><svg data-fig="wuxing" viewBox="0 0 460 440"></svg><figcaption>Click a phase (Mu 木 <code>[moo]</code>, Huo 火 <code>[hwaw]</code>, Tu 土 <code>[too]</code>, Jin 金 <code>[jeen]</code>, Shui 水 <code>[shway]</code>) to label its relations to the other four. Solid arrows: generates (<code>+1</code>). Dashed arrows: controls (<code>+2</code>).</figcaption></figure>

- **Generating (`+1`):** Mu 木 → Huo 火 → Tu 土 → Jin 金 → Shui 水 → Mu 木
- **Controlling (`+2`):** Mu 木 → Tu 土 → Shui 水 → Huo 火 → Jin 金 → Mu 木

## Formalization

Number the phases in generating order: Mu 木 $=0$, Huo 火 $=1$, Tu 土 $=2$, Jin 金 $=3$, Shui 水 $=4$. Then

$$
\text{generates}: x \mapsto x + 1, \qquad \text{controls}: x \mapsto x + 2 \pmod 5 .
$$

For any ordered pair $(a, b)$, the difference $b - a \in \mathbb{Z}_5$ determines the relation, and the five cases are exhaustive and mutually exclusive:

| $b-a$ | 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| Relation | same phase | $a$ generates $b$ | $a$ controls $b$ | $b$ controls $a$ | $b$ generates $a$ |

So generating and controlling are not ten independently stipulated pairs. They are two translations on a cyclic group, and together they put exactly one directed edge between every pair of phases: a circulant tournament on five vertices. The "counter-control" relation of Chinese medicine (相侮, in which the controlled phase acts back on the phase that controls it) is $x \mapsto x - 2$ in the same group.

Pairing each phase with yin or yang polarity ($\mathbb{Z}_2 \times \mathbb{Z}_5$) yields the ten Heavenly Stems; see [Ganzhi 干支](ganzhi.md) and the [Glossary](glossary.md).

## Scope and limits

- **Follows from the structure:** the division of all pairs into five relations, and the fact that generating (`+1`) and controlling (`+2`) are translations on $\mathbb{Z}_5$.
- **Convention:** the things each phase is associated with (direction, season, organ, color, taste, …). These classifications vary from text to text.
- **Resists formalization:** how strong a generating or controlling relation is—for example when control succeeds and when it is reversed. That depends on conditions that differ from school to school, which are the focus of the book readings and my case notes.

## My notes and related readings

<!-- 注释:五行 -->

