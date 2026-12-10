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
| [Tongshen Lun](tongshen/index.md) | The principles section, chapter by chapter, transcribed as printed: the verse, the original note, Ren Tieqiao's commentary and the book's case charts |
| [Case reviews](fupan/index.md) | The author's six-part review of each case chart in the book |
| [Liuqin Lun](liuqin/index.md) | The applications section (not yet transcribed) |

## Base edition and conventions { #底本与体例 }

**Base edition.** *Di Tian Sui Chanwei*, commentary by Ren Tieqiao, edited by Li Yutian, Shanghai: Dadong Shuju, 1947 (four *juan*). The text here is transcribed page by page from a scan of that printing. The prefaces and Li Yutian's primer bound in front of it are not part of Ren's book and are left out for now.

**Verbatim.** The text follows the print; nothing is corrected or supplied.

- Variant and old character forms are kept. Obvious misprints are kept too and listed in collation notes.
- Punctuation is the print's own 「。」 and 「、」; none is added.
- Three layers are set apart: the *Di Tian Sui* verse (large type), the **original note** (原注) and **Ren's commentary** (任氏曰). Each case chart is a numbered card.
- Small boxed labels in the text (e.g. `卷一·六`) are page numbers of the base edition.

**Simplified reading text.** Each page shows by default a simplified-character text converted mechanically from the base text; a switch at the top returns to the traditional text as printed. Only character forms change. Where the two differ, the traditional text is authoritative.

**Proofreading.** Two checks are applied to the transcription:

1. Chart rules: the four pillars and luck pillars of every chart are checked against the month-stem, hour-stem and luck-direction rules; failures are re-read on the scan, and misprints in the book itself are kept and flagged.
2. Collation: the transcription is compared character by character with an e-text circulating online, and every difference is looked up on the scan. The e-text is a later recension with additions and rewrites, so it only points to places to check and is never followed against the print.

Errors may remain. Please report them in the [repository](https://github.com/Worlds-Patterns/Worlds-Patterns.github.io/issues) with the base-edition page number.

**Chart numbers.** `DTS·chapter·n`; for example `DTS·08·03` is the third chart of chapter 8 (*Earthly Branches*). The author's review of a chart adds `·r`.

!!! note "Status"
    The Tongshen Lun is being published chapter by chapter; see the [chapter table](tongshen/index.md). Chapter texts and case reviews are in Chinese only for now.
