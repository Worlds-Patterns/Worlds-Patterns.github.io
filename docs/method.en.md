# Scope & Method

## Object of study

The object of study is **the text**, not the world. We ask what a text says and how its symbols and rules are organized. We do not ask whether it is right. That is an empirical question and needs a different method (see below).

## Four levels

| Level | Question | Method | Output |
|-------|----------|--------|--------|
| Textual | What is the text? | Collation of editions, critical notes | "Text" and "Collation" on each chapter |
| Structural | What structure does the symbol system have? | Modelling in discrete mathematics, checked by script | [Concepts](concepts/index.md), `formal/` |
| Rules | What are the inference rules, and are they consistent? | Restate the text as condition → conclusion; compare the commentaries | "Gloss" and "Commentaries" on each chapter |
| Annotation | How do we read it? | Original line-by-line annotations with IDs, dates and revision history | [Annotations](notes.md) |

## Standards of evidence

- **Quotations** give the edition and page.
- **Structural claims** must be checked by a script in `formal/` that runs on every build. This rule has already caught an error: an early draft said that "in each stem combination, the second stem is the first stem's Direct Wealth (正财)". The test showed that this fails for 乙庚 and 丁壬. The correct statement is "the yin stem is the yang stem's Direct Wealth".
- **Interpretive claims** are written as annotations and kept clearly separate from the text and the commentaries. Speculation is labelled as speculation.
- **Disagreements** between commentators are shown side by side and are not reconciled artificially.

## What we do not claim

- That birth-chart reading, divination with the *Changes*, or any other divinatory practice has predictive validity. We know of no pre-registered, blinded study with base-rate controls that supports any of them. A double-blind test of Western astrology found no effect[^carlson].
- That the five phases or yin/yang are physical entities or "energies". The text's cosmological statements are reported as the text's own claims.
- That the formal structures on the [concept pages](concepts/index.md) reveal a deep law of nature. They are small cyclic groups and products of them, and they describe **this symbolic convention**, not the external world.

## How predictive validity could be tested

This site does not attempt it. A minimal design would need pre-registered hypotheses and scoring rules; double blinding, so that chart readers do not see outcomes and assessors do not see charts or hexagrams; comparison against base rates, with correction for multiple comparisons; and a power analysis carried out in advance.

## Translation conventions

| Chinese | English | Reason |
|---------|---------|--------|
| 五行 | five phases (*wuxing*) | Standard in sinology. 行 means a process or stage, not a material element, so we avoid "elements" |
| 气 | *qi* (untranslated) | "Energy" would suggest a physical quantity |
| 天干 / 地支 | stems / branches | We drop "heavenly" and "earthly" |
| 十神 | Ten Gods (*shishen*) | The traditional name is kept. They are ten relational roles, not deities |
| 命 | *ming* / allotted fate | Translated literally |

[^carlson]: Shawn Carlson, "A double-blind test of astrology", *Nature* 318, 419–425 (1985).
