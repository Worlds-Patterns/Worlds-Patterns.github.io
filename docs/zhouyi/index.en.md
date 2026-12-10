# Zhouyi 周易

The core text of the *Zhouyi* (the *Yijing*): 64 hexagrams, each with a figure, a name, a hexagram statement and six line statements (the first two hexagrams have one extra line statement each). It is usually dated to the Western Zhou and was compiled by more than one hand; see the first stop of the [timeline](../index.md).

This site reads it as a **symbol system**: two kinds of line, yin and yang, stacked six high give $2^6 = 64$ figures, and the relations between figures are structures that can be checked by machine (see [Trigrams](../concepts/bagua.md)). The statements themselves are divination records and verse. We transcribe them and do not interpret them.

!!! abstract "What we do not claim"
    We report what the *Zhouyi* and its commentators say about the Way of Heaven and about good and bad fortune; we do not endorse it, and we make no claim that divination predicts anything. See [Scope & Method](../method.md).

## Contents

| Part | Hexagrams | Numbers |
|---|---|---|
| [Upper Canon 上经](shangjing.md) | 乾 ䷀ to 离 ䷝ | 1–30 |
| [Lower Canon 下经](xiajing.md) | 咸 ䷞ to 未济 ䷿ | 31–64 |

The ten commentaries are in a separate section, the [Ten Wings](../yizhuan/index.md).

## Text and conventions

- **Source.** The text comes from the hexagram pages of Chinese Wikisource (database dump of 3 December 2026), core text only. That edition does not name its base text; punctuation and paragraphing are the Wikisource editors'. Wikisource also has a proofread transcription of the Song edition with Wang Bi's commentary in the *Sibu Congkan*, with scans, which could be used for collation; we have not done this yet.
- **As transcribed.** No characters are changed. Small bracketed notes 〔一作……〕 are variant readings added by the Wikisource editors, not part of the text.
- **Structural check.** Each hexagram's heading gives its lower and upper trigram (「X下Y上」), and each line statement is labelled 九 (yang) or 六 (yin) with its position. These are two independent pieces of information in the text. [`formal/zhouyi.py`](https://github.com/Worlds-Patterns/Worlds-Patterns.github.io/blob/main/formal/zhouyi.py) checks that they agree for all 64, and that the received order pairs every hexagram with its inversion, or with its complement when it is symmetric.
- The text pages are in Chinese only. The simplified-character text is generated mechanically at build time; a switch at the top of each page shows the traditional characters as transcribed.
