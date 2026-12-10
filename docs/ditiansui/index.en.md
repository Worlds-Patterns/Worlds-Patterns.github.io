# Di Tian Sui

The *Di Tian Sui* (滴天髓, roughly "Drops from the Marrow of Heaven") is the central theoretical text of *Ziping* (子平) birth-chart reading, written in verse. It is traditionally attributed to Jing Tu (Song dynasty), with notes by Liu Ji (Ming), but both the authorship and the date are disputed. The most widely read commentaries are Ren Tieqiao's *Chanwei* (Qing) and Xu Lewu's *Buzhu* (Republican era).

This site reads the book as **a pre-modern symbolic rule system** and asks three questions:

1. **Text.** What does the text say, and how do the editions differ?
2. **Structure.** What mathematical structure does its symbol system have?
3. **Rules.** Can the rules in the verse be restated as explicit condition → conclusion pairs? Are they consistent? Where do the commentators disagree?

!!! abstract "What we do not claim"
    We do **not** claim that the time of birth predicts anything about a life, and we do **not** offer readings. We know of no rigorous controlled study that supports the predictive validity of this system, and a double-blind test of Western astrology found no effect (Carlson, *Nature* 1985).
    Cosmological statements in the text ("the Way of Heaven", *qi* and so on) are **reported as the text's own claims** and are not endorsed. See [Scope & Method](../method.md).

## Why it may be of interest

**A compact algebraic structure.** The ten stems can be encoded as $\mathbb{Z}_2 \times \mathbb{Z}_5$ (polarity × phase). The "generating" and "controlling" relations of the five phases are the translations $+1$ and $+2$ on $\mathbb{Z}_5$. The "Ten Gods" (ten relational roles, not deities) are simply the differences between two stems. The 60-cycle is an index-2 subgroup of $\mathbb{Z}_{10}\times\mathbb{Z}_{12}$. Among the branches, "clashes" are a rotation, "combinations" a reflection, and "triads" cosets. None of this is deep mathematics. What is notable is how compactly the rules of a pre-modern system can be described, and which parts *cannot* be described this way. → [Stems & Branches](../concepts/ganzhi.md)

**A hand-built expert system.** A chart is a point in a discrete state space of at most 518,400 states. On top of that space the *Di Tian Sui* lays rules that are weighted, defeasible and sometimes in conflict with one another (strength, transformation, climate adjustment, …), much as in an early expert system.

**A ready-made corpus of annotator disagreement.** Several commentators read the same verse differently, which amounts to multiple annotators labelling the same rule inconsistently. That makes the text a small testbed for formalizing rules stated in natural language, for testing how language models read technical prose in classical Chinese, and for measuring interpretive uncertainty.

## How to read this site

| Page | Content |
|------|---------|
| [Scope & Method](../method.md) | Object of study, standards of evidence, translation conventions |
| [Stems & Branches](../concepts/ganzhi.md) | Algebraic description of the stems and branches; every claim is [checked in code](https://github.com/Worlds-Patterns/Worlds-Patterns.github.io/blob/main/formal/ganzhi.py) |
| [Tongshen Lun](tongshen/index.md) | The principles section, 34 chapters, transcribed as printed: the verse, the original note, Ren Tieqiao's commentary and his case charts |
| [Case reviews](fupan/index.md) | Our six-part reviews of the book's case charts (144 so far), in Chinese and English |
| [Liuqin Lun](liuqin/index.md) | The applications section, 29 chapters, in the same format |

## Base edition and conventions { #底本与体例 }

**Base edition.** *Di Tian Sui Chanwei*, commentary by Ren Tieqiao, edited by Li Yutian, Shanghai: Dadong Shuju, 1947 (four *juan*). The text here is transcribed page by page from a scan of that printing. The prefaces and Li Yutian's primer bound in front of it are not part of Ren's book and are left out for now.

**Verbatim transcription.** The text follows the printed edition. Nothing is corrected and nothing is supplied.

- Variant and old character forms are kept. Obvious misprints are kept too and listed in collation notes.
- The punctuation is that of the printed edition (「。」 and 「、」). None is added.
- Three layers are kept visually distinct: the *Di Tian Sui* verse (in large type), the **original note** (原注) and **Ren's commentary** (任氏曰). Each case chart is shown as a numbered card.
- Small boxed labels in the text (e.g. `卷一·六`) are page numbers of the base edition.

**Simplified reading text.** By default each page shows a simplified-character text converted mechanically from the base text. A switch at the top of the page returns to the traditional text as printed. Only the character forms change, and where the two differ the traditional text is authoritative.

**Proofreading.** Two checks are applied to the transcription:

1. Chart rules: the four pillars and luck periods of every chart are checked against the rules for the month stem, the hour stem and the direction of the luck periods. Any chart that fails is re-read against the scan; misprints in the book itself are kept and flagged.
2. Collation: the transcription is compared character by character with an electronic text that circulates online, and every difference is checked against the scan. That electronic text is a later recension with additions and rewritten passages, so it serves only to point to places worth checking and is never preferred to the printed edition.

Errors may remain. Please report them in the [repository](https://github.com/Worlds-Patterns/Worlds-Patterns.github.io/issues) with the base-edition page number.

**Chart numbers.** `DTS·chapter·n`; for example `DTS·08·03` is the third chart of chapter 8 (*Earthly Branches*). Our review of a chart has the same number with `·r` added.

!!! note "Status"
    All 63 chapters (34 of the Tongshen Lun and 29 of the Liuqin Lun) are transcribed and checked against the scan. The chapter texts are in Chinese only for now. The 144 case reviews are available in Chinese and English.
