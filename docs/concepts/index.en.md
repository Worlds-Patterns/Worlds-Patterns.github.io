# Concepts

New to the subject? Start with [What is bazi?](bazi.md): when it began, what the main books are, and what this site does not claim.

These concepts are the shared substrate of classical Chinese texts on divination, medicine and calendrics. Every concept page follows the same order:

1. **Sources.** The earliest or most authoritative textual source.
2. **Structure.** How the symbols are organized once the cosmological framing is set aside.
3. **Formalization.** The mathematics, with every claim machine-checked in [`formal/`](https://github.com/Worlds-Patterns/Worlds-Patterns.github.io/tree/main/formal).
4. **Limits.** What follows from the structure, what is mere convention, and what does not formalize.
5. **Related notes.** Annotations from every text that discuss the concept, collected automatically.

| Concept | Structure | In one line |
|---------|-----------|-------------|
| [Yin–yang](yinyang.md) | $\mathbb{Z}_2$ | One bit; two modes, four images, trigrams, hexagrams are $2^1, 2^2, 2^3, 2^6$ |
| [Trigrams](bagua.md) | $\{0,1\}^3$ | The 8 vertices of a cube; complement is the antipode, reversal reverses the bits |
| [Five phases](wuxing.md) | $\mathbb{Z}_5$ | Generating is $+1$, overcoming is $+2$ |
| [Stems & branches](ganzhi.md) | $\mathbb{Z}_2\times\mathbb{Z}_5$, $\mathbb{Z}_{12}$ | Stems = yin–yang × phases; Ten Gods = a difference of stems; the 60-cycle is a subgroup |

!!! abstract "What these structures show"
    They show **the internal organization of a symbolic convention**: a few rules generate many relations, and those rules happen to be expressible compactly in elementary algebra. They do **not** show that yin–yang or the five phases are physical entities, and they endorse no prediction. See [Scope & Method](../method.md).
