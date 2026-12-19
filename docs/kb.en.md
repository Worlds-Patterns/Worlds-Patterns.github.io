---
title: Structured Knowledge (Draft)
---

# Structured Knowledge (Draft)

A classical commentary reads as one continuous paragraph of literary Chinese. This experiment decomposes each passage step by step: which sentence states an observable fact on the four pillars, which draws a structural judgment, and which records the life outcome; which earlier step each inference rests on, and which general rule it invokes. Once separated, the verifiable chart statements can be checked automatically in code.

!!! abstract "🧭 What this is—and what it is not"
    - The decomposition was drafted across all 144 reviewed *Di Tian Sui* cases by aligning Ren Tieqiao's commentary with [my case reviews](ditiansui/fupan/index.md). **Every classical quotation is verified verbatim against the collated text**, though individual step splits remain an unreviewed draft.
    - Code checks **surface chart facts only**: whether two branches clash, whether a stem appears overtly, or whether a given phase is absent. Judgments of strength, *Yongshen* selection, or life success are never automated.
    - What is structured here is **how the text argues**, not whether the argument holds empirically.

## Four provenance layers

| Layer | Source | Epistemic status |
|---|---|---|
| <span class="nw">Chart facts</span> | Deterministic lookup: the ten roles, *Canggan* (hidden stems), clashes, combinations, harms | Invariant across readers for a given lookup convention (minor textbook differences noted) |
| <span class="nw">Book text</span> | Ren Tieqiao's commentary, quoted verbatim | Documented claim in the source book |
| <span class="nw">Review inference</span> | Intermediate reasoning supplied in my case review | My reading, separate from the source text |
| <span class="nw">Everyday analogy</span> | Concrete everyday comparison from the review | Intuitive illustration only; never part of formal inference |

## Current corpus figures

<!-- kb:统计 -->

## Automated chart-fact verification

Each chart-observation step carries an executable predicate (such as "Zi 子 and Wu 午 clash" or "no Tu 土 in the chart") checked directly against the four pillars. **Two readings** indicates cases where changing the lookup scope changes the verdict—most commonly when the book says a phase is "absent" (true on the eight visible characters) while it still sits inside hidden *Canggan* stems.

<!-- kb:核对 -->

## Aggregate Dayun profile

Each case card summarizes my review's verdict across its *Dayun* periods. Counting those verdicts by **day-stem phase** and **Dayun direction**:

<!-- kb:大运 -->

This table describes the **internal convention of these 144 selected cases**: for example, a *Mu* 木 day stem traveling through a western *Jin* 金 *Dayun* is predominantly marked unfavorable, whereas a southern *Huo* 火 *Dayun* leans favorable. Two caveats apply: life outcomes were known beforehand, and the 144 charts were selected by the author to illustrate principles rather than drawn as a random sample. The table shows what the text argues on these examples, not a statistical test of predictive accuracy.

## Inter-chart relationship graph (all 63 chapters)

Reading a single chart traces one chain of reasoning; placing paired charts side by side turns the book into a set of controlled comparisons. Across all 63 chapters (513 classical cases), code scans Ren Tieqiao's cross-references and compares every pair of four-pillar charts by Hamming distance, eight-character multiset, shared year-month-day stems and branches, and *Dayun* direction—presented in full on [Relational & Contrastive Cases](ditiansui/duizhao.md):

<!-- kb:关系 -->

## Case-by-case graph explorer

Select any of the 144 charts to inspect its decomposed reasoning graph, rule references, and automated verification badges.

<!-- kb:浏览 -->
