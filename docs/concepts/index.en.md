# Concepts

New to the subject? Start with [What is bazi?](bazi.md), which covers when it began, what the main books are, and what this site does not claim.

Classical Chinese texts on divination, medicine and the calendar all draw on the same small set of concepts. Each concept page has the same five parts:

1. **Source.** The earliest or most authoritative passage.
2. **Structure.** How the symbols are organized, leaving the cosmology aside.
3. **Formalization.** The mathematics. Every claim is checked by a script in [`formal/`](https://github.com/Worlds-Patterns/Worlds-Patterns.github.io/tree/main/formal).
4. **Scope and limits.** What follows from the structure, what is only convention, and what resists formalization.
5. **Related annotations.** Annotations from any of the books that discuss the concept, collected automatically.

| Concept | Structure | In one line |
|---------|-----------|-------------|
| [Yin–yang](yinyang.md) | $\mathbb{Z}_2$ | One bit per line; 2 polarities, 4 bigrams, 8 trigrams and 64 hexagrams are $2^1, 2^2, 2^3, 2^6$ |
| [Trigrams](bagua.md) | $\{0,1\}^3$ | The 8 vertices of a cube; the complement is the antipodal vertex, and reversal reverses the bit order |
| [Five phases](wuxing.md) | $\mathbb{Z}_5$ | Generating is $+1$, controlling is $+2$ |
| [Stems & branches](ganzhi.md) | $\mathbb{Z}_2\times\mathbb{Z}_5$, $\mathbb{Z}_{12}$ | Stems = polarity × phase; the Ten Gods are differences of stems; the 60-cycle is a subgroup |

!!! abstract "What these structures show"
    They show **how a symbolic convention is organized internally**: a few rules generate many relations, and those rules can be stated compactly in elementary algebra. They do **not** show that yin–yang or the five phases are physical entities, and they lend no support to any prediction. See [Scope & Method](../method.md).
