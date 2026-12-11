# Concepts

New to the subject? Start with [What is Bazi?](bazi.md), [Reading a Bazi Chart](kanpan.md), and the [Glossary](glossary.md).

Classical Chinese writings on divination, the calendar, and fate calculation draw on the same compact family of symbols. Each concept page follows the same five parts:

1. **Source.** A foundational passage from the classical texts.
2. **Structure.** How the symbols and their relationships are organized.
3. **Formalization.** A mathematical representation of the structure. Finite combinatorial claims are checked by scripts in [`formal/`](https://github.com/Worlds-Patterns/Worlds-Patterns.github.io/tree/main/formal).
4. **Scope and limits.** What follows from the formal structure, what rests on traditional convention, and what resists formalization.
5. **My notes and related readings.** Notes from the classical texts and case reviews that bear on the concept, collected automatically.

| Concept | Mathematical representation | Core idea |
|---------|-----------------------------|-----------|
| [Yin and Yang 阴阳](yinyang.md) | $\mathbb{Z}_2$ | Two complementary states |
| [Bagua 八卦](bagua.md) | $\{0,1\}^3$ | Eight three-line figures forming a cube |
| [Wuxing 五行](wuxing.md) | $\mathbb{Z}_5$ | Five symbolic phases connected by cyclic relations |
| [Ganzhi 干支](ganzhi.md) | $\mathbb{Z}_2\times\mathbb{Z}_5,\ \mathbb{Z}_{12}$ | Stems, branches, and their relational structures |
| [Reading a Bazi Chart](kanpan.md) | Positional and relational structure | From four pillars to chart interpretation |
| [Glossary](glossary.md) | — | Terminology, definitions, and pronunciation |

!!! abstract "Structure and convention"
    These pages lay out **how a symbolic system is organized internally**: a small set of rules generates a large network of relations, compactly expressed in elementary algebra. Concrete imagery, seasonal strength, and chart judgment belong to another layer of convention and interpretation; see [Scope & Method](../method.md).

