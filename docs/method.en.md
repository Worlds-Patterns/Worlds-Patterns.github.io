# Scope & Method

## Object of study

The object of study is **the text**, not the world. We ask "what does this text say, and how are its symbols and rules organized?", not "is it right?". The second is an empirical question that needs a different method (see below).

## Four levels

| Level | Question | Method | Output |
|-------|----------|--------|--------|
| Textual | What is the text? | Collation of editions, critical notes | "Text" and "Collation" on each chapter |
| Structural | What structure does the symbol system satisfy? | Discrete-math modelling + machine checks | [Concepts](concepts/index.md), `formal/` |
| Rules | What are the inference rules, and are they consistent? | Rewrite the text as condition → conclusion; compare commentaries | "Gloss" and "Commentaries" on each chapter |
| Annotation | How do I read it? | Original line-by-line notes with IDs, dates and revision history | [Notes Index](notes.md) |

## Standards of evidence

- **Quotations** cite edition and page.
- **Structural claims** must be machine-checked, live in `formal/`, and run in CI. This rule has already paid off: an early draft said "in each stem combination, the second stem is the first stem's Direct Wealth (正财)". The test showed this fails for 乙庚 and 丁壬; the correct statement is "the yin stem is the yang stem's Direct Wealth".
- **Interpretive claims** are written as annotations, clearly separated from the text and the commentaries. Speculation is labelled as such.
- **Disagreements** between commentators are shown side by side, not forced into agreement.

## What we do not claim

- That birth-chart theory, divination with the *Changes*, or any other mantic art has predictive validity. We know of no pre-registered, blinded, base-rate-controlled study supporting it. Double-blind tests of Western astrology were negative[^carlson].
- That the five phases or yin/yang are physical entities or "energies". The text's cosmological statements are reported as the text's own claims.
- That the formal structures on the [concept pages](concepts/index.md) reveal any deep law of nature. The structures are elementary cyclic groups and their products. They describe **this symbolic convention**, not the external world.

## If you wanted to test predictive validity

This site does not do this. A minimal design would need: pre-registered hypotheses and scoring; double blinding (readers do not see outcomes, assessors do not see charts or hexagrams); comparison with base rates and correction for multiple comparisons; and a power analysis done in advance.

## Translation conventions

| Chinese | English | Reason |
|---------|---------|--------|
| 五行 | five phases (*wuxing*) | Standard in sinology. 行 means a process or stage, not a material element, so not "elements" |
| 气 | *qi* (untranslated) | Not "energy", which suggests a physical quantity |
| 天干 / 地支 | stems / branches | "Heavenly / earthly" dropped |
| 十神 | Ten Gods (*shishen*) | Traditional name kept; structurally, it is the set of ten relative relations |
| 命 | *ming* / allotted fate | Translated literally, without embellishment |

[^carlson]: Shawn Carlson, "A double-blind test of astrology", *Nature* 318, 419–425 (1985).
