# Di Tian Sui

The *Di Tian Sui* (滴天髓, roughly "Drops from the Marrow of Heaven") is the core text of *Ziping* (子平) Chinese birth-chart theory, written in seven-character verse. It is traditionally attributed to Jing Tu (Song dynasty) with commentary by Liu Ji (Ming), but both the authorship and the date are disputed. The most widely read commentaries are Ren Tieqiao's *Chanwei* (Qing) and Xu Lewu's *Buzhu* (Republican era).

This site reads it as **a pre-modern symbolic rule system** and asks three questions:

1. **Text.** What does the text say, and how do the editions differ?
2. **Structure.** What mathematical structure does its symbol system satisfy?
3. **Rules.** Can the rules in the verse be extracted as explicit condition → conclusion pairs? Are they consistent? Where do the commentators disagree?

!!! abstract "What we do not claim"
    We do **not** claim that birth time predicts life outcomes, and we do **not** offer readings. We know of no rigorous controlled study supporting the predictive validity of this system; double-blind tests of Western astrology came out negative (Carlson, *Nature* 1985).
    Cosmological statements in the text (e.g. "the Way of Heaven", *qi*) are **reported as the text's own claims**, not endorsed. See [Scope & Method](../method.md).

## Why it might interest you

**A compact algebraic structure.** The ten stems encode as $\mathbb{Z}_2 \times \mathbb{Z}_5$ (polarity × phase). The "generating" and "overcoming" relations of the five phases are the translations $+1$ and $+2$ on $\mathbb{Z}_5$. The "Ten Gods" are simply the difference of two stems. The 60-cycle is an index-2 subgroup of $\mathbb{Z}_{10}\times\mathbb{Z}_{12}$. Branch "clashes", "combinations" and "triads" are a rotation, a reflection, and cosets. None of this is deep mathematics. What is notable is how compactly a pre-modern system's rules can be described, and which parts *cannot* be. → [Stems & Branches](../concepts/ganzhi.md)

**A hand-built expert system.** A chart lives in a discrete state space of at most 518,400 states. On top of it, the *Di Tian Sui* supplies weighted, defeasible, mutually conflicting rules (strength, transformation, climate adjustment, …), much like an early expert system.

**A ready-made annotator-disagreement corpus.** Several commentators read the same verse differently, which amounts to multiple annotators labelling the same rule inconsistently. That makes the text a small testbed for formalizing natural-language rules, for having language models read classical-Chinese technical prose, and for measuring interpretive uncertainty.

## How to read this site

| Page | Content |
|------|---------|
| [Scope & Method](../method.md) | Object of study, standards of evidence, translation conventions |
| [Stems & Branches](../concepts/ganzhi.md) | Algebraic description of the stems and branches; every claim is [checked in code](https://github.com/Worlds-Patterns/Worlds-Patterns.github.io/blob/main/formal/ganzhi.py) |
| [Tongshen Lun](tongshen/index.md) | The principles section, chapter by chapter: text → collation → gloss → commentaries → annotations |
| [Liuqin Lun](liuqin/index.md) | The applications section |

!!! note "Status"
    Work in progress. Finished chapters appear in the sidebar; the rest are listed on each section's index page. Untranslated pages fall back to Chinese.
