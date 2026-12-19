# Di Tian Sui

The *Di Tian Sui* (滴天髓, roughly "Drops from the Marrow of Heaven") is the central theoretical text of *Ziping* (子平) birth-chart reading, written in verse. It is traditionally attributed to Jing Tu (Song dynasty), with notes by Liu Ji (Ming), but both the authorship and the date are disputed. The most widely read commentaries are Ren Tieqiao's *Chanwei* (Qing) and Xu Lewu's *Buzhu* (Republican era).

Alongside the full printed transcription, I read and annotate the book across three questions:

1. **Text.** What does the text say, and how do the editions differ?
2. **Structure.** What mathematical structure does its symbol system have?
3. **Rules and annotations.** How do the rules in the verse and commentaries apply to worked charts, where do commentators disagree, and how do I read each case myself?

## Why it may be of interest

**A compact algebraic structure.** The ten Heavenly Stems (`Tiangan 天干`) can be encoded as $\mathbb{Z}_2 \times \mathbb{Z}_5$ (polarity × phase). The generating (`+1`) and controlling (`+2`) relations of Wuxing 五行 are the translations $+1$ and $+2$ on $\mathbb{Z}_5$. **The ten roles** (`shishen 十神`, not deities) are simply the differences between two stems. The 60-cycle is an index-2 subgroup of $\mathbb{Z}_{10}\times\mathbb{Z}_{12}$. Among the Earthly Branches (`Dizhi 地支`), six clashes are a rotation, six combinations a reflection, and triads cosets. None of this is deep mathematics. What is notable is how compactly the rules of a pre-modern system can be described, and which parts *cannot* be described this way. → [Ganzhi 干支](../concepts/ganzhi.md)

**A hand-built expert system.** The stem–branch constraints define a formal combinatorial space of 518,400 configurations (of which real calendar dates realize a subset). On top of that space the *Di Tian Sui* lays rules that are weighted, defeasible and sometimes in conflict with one another (relative strength, transformation, Tiaohou 调候 seasonal adjustment, …), much as in an early expert system.

**A ready-made corpus of annotator disagreement.** Several commentators read the same verse differently, which amounts to multiple annotators labeling the same rule inconsistently. That makes the text a small testbed for formalizing rules stated in natural language, for testing how language models read technical prose in classical Chinese, and for measuring interpretive uncertainty.

## How to read this site

| Page | Content |
|------|---------|
| [Scope & Method](../method.md) | Four levels, evidence and boundaries, translation conventions |
| [Glossary](../concepts/glossary.md) | Bilingual Pinyin terms, approximate US phonetics `[...]`, and open definitions |
| [Reading a Bazi Chart](../concepts/kanpan.md) | Concise overview of hidden stems, rooting, branch interactions, strength, and Yongshen |
| [Ganzhi 干支](../concepts/ganzhi.md) | Algebraic description of the stems and branches; finite combinatorial checks in [`formal/ganzhi.py`](https://github.com/Worlds-Patterns/Worlds-Patterns.github.io/blob/main/formal/ganzhi.py) |
| [Tongshen Lun](tongshen/index.md) | The principles section, 34 chapters, transcribed as printed: the verse, the original note, Ren Tieqiao's commentary and his case charts |
| [Case reviews](fupan/index.md) | My six-part reviews of the book's case charts (144 published), in Chinese and English |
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

1. Chart rules: the four pillars and Dayun 大运 (ten-year cycles) of every chart are checked against the rules for the month stem, the hour stem and the direction of the Dayun. Any chart that fails is re-read against the scan; misprints in the book itself are kept and flagged.
2. Collation: the transcription is compared character by character with an electronic text that circulates online, and every difference is checked against the scan. That electronic text is a later recension with additions and rewritten passages, so it serves only to point to places worth checking and is never preferred to the printed edition.

Errors may remain. Please report them in the [repository](https://github.com/Worlds-Patterns/Worlds-Patterns.github.io/issues) with the base-edition page number.

**Charts and paired cases.** Charts within each chapter are numbered sequentially (*Case 1*, *Case 2*, …) with permanent URL anchors; charts that cross-reference one another or differ by a single character across all 63 chapters are gathered in [Paired Cases](duizhao.md).

!!! note "Status"
    All 63 chapters (34 of the Tongshen Lun and 29 of the Liuqin Lun) are transcribed and checked against the scan. The chapter texts are in Chinese only for now. My 144 [case reviews](fupan/index.md) are available in Chinese and English, and passage/chart annotations will appear directly below the corresponding passages as I add them.
