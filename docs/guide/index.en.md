# Contributor Guide

## Layout of the repository

```
docs/
  index.md               home page (Chinese); index.en.md is the English one
  concepts/              concept pages: yin–yang, trigrams, five phases, stems and branches
  <book>/                one folder per book, e.g. ditiansui/
    index.md             introduction
    <part>/NN-pinyin.md  one file per chapter, e.g. tongshen/01-tiandao.md
  library.md             the bookshelf
  notes.md               index of annotations (generated)
formal/                  machine checks of the structural claims, run in CI
hooks/annotations.py     the annotation and chart system
```

- The English version of a page is a file with the same name plus `.en`. Where there is none, the English site shows the Chinese page.
- After adding a file, register it under `nav` in `mkdocs.yml` and update the chapter table on the index page of its part.
- To add a book: create its folder, write the introduction, and add one entry each to `library.md` (bookshelf and book-code table) and to the bookshelf on the home page.

## How a chapter page is built

A page has three layers, kept apart:

1. **Source text.** Transcribed character for character from the base edition, keeping its character forms and its punctuation; no punctuation is added. The canonical text goes inside `<div class="yuanwen" markdown>`; the head of the page names the base edition and page.
   For a base edition in traditional characters, put `底本: 繁体` in the page metadata and mark the pages of the base edition in the body with `<!-- p:卷一·六 -->`. The source file stores only the base text; the simplified reading text is generated at build time, and the reader can switch between the two.
2. **Collation.** Only where editions differ, and only the facts of the difference.
3. **The author's annotations.** Written in the syntax below, directly after the passage or the chart they comment on.

Earlier commentaries (the original note, Ren Tieqiao, Xu Lewu and others) belong to the source layer. They are transcribed in the order of the base edition, each paragraph opening with `**原注**`, `**任氏曰**` and so on. There are no unsigned "glossary" or "paraphrase" sections: an explanation is written as a signed annotation.

For the writing principles see [Scope & Method](../method.md): report the text's cosmological claims without endorsing them; back each structural claim with a test under `formal/`; follow the translation conventions of that page for terms.

## Annotation syntax

```text
::: 注 DTS·1.1·a
类型: 结构
日期: 2026-12-09
概念: 五行, 干支
---
Body of the annotation. Markdown and formulas such as $\mathbb{Z}_5$ are supported.
:::
```

- **ID**: `book code · chapter · sentence · letter`, unique across the site. Once published it is never changed, so that links from elsewhere keep working.
- **类型** (kind): 结构 structure, 考证 textual evidence, 释义 explanation, 批评 critique, 比较 comparison, 疑问 open question.
- **概念** (concepts): names of [concept pages](../concepts/index.md) (阴阳, 八卦, 五行, 干支, 天干, 地支, 十神). The annotation then appears under "Related annotations" on those pages.
- **状态** (status, optional): `示例` marks a placeholder; the page shows "example, to be rewritten by the author".
- The English version goes in the `.en.md` file under the same ID. The English key names are `kind / date / concepts / status`.

At build time an annotation becomes a card with an anchor, a "cite this" link and a "revision history" link, and is collected into the [Notes Index](../notes.md).

## Charts

A chart in a book is recorded in a chart block, **exactly as the book prints it**:

```text
::: 命例 QLMG·1·01
书: 千里命稿
页: 第一集 1
人物: 蒋委员长
造: 乾
四柱: 丁亥 庚戌 己巳 庚午
大运: 己酉 戊申 丁未 丙午 乙巳 甲辰 癸卯
起运: 9
格局: 伤官佩印
用神: 印
原文: 摘录
---
The book's text, character for character.
:::
```

The keys are: 书 book, 页 page, 人物 person, 造 sex of the chart (乾 male, 坤 female), 四柱 the four pillars, 大运 luck periods, 起运 age at which the first period starts, 格局 pattern, 用神 useful god, 原文 source text.

- **格局 / 用神**: only what the book states, in the book's own words. If the book does not say, leave it out; do not classify on the book's behalf.
- **原文: 摘录** is for books still in copyright: only the necessary excerpts are recorded (usually the sentences of the commentary that carry the judgement), and the page marks the text as an excerpt.
- **扫描** (scan, optional): a link to a scan of the book, shown at the foot of the chart card.
- The build computes the day stem, the month branch and the Ten God of every stem, and checks the month-stem rule (五虎遁), the hour-stem rule (五鼠遁) and the direction of the luck periods. A chart that disagrees with the rules is still recorded as printed; it is flagged with ⚠ on the page and listed by `python formal/charts.py`.

To show the same chart and commentary on another page (a review page, for instance), write `<!-- 命例卡:DTS·04·01 -->`. The card links back to its place in the book.

Your own judgement of a chart is an ordinary annotation with a few more fields:

```text
::: 注 QLMG·1·01·a
类型: 批评
日期: 2026-12-09
命例: QLMG·1·01
格局: 伤官配印格
用神: 丁火
与书: 同
---
Body of the annotation.
:::
```

- **与书** (versus the book): `同` same or `异` different. Charts marked `异` are listed under "Differs from the book" in the [Chart Index](../charts.md).
- The [Chart Index](../charts.md) groups charts only by your own 格局 field. Each book has its own system of patterns; the book's name for a pattern stays in the chart block for reference and is not used for grouping. Keep the spelling of your pattern names consistent.
- **类型: 复盘** (review) uses six sections: `1. 原批判断逻辑`, `2. 八字原局核心做功方式`, `3. 功用神判断`, `4. 各步大运喜忌判断`, `5. 总体八字评价`, `6. 特别标出`. Each section opens with its number and name (the colon is optional); the last one is highlighted on the page. The title goes in the `题:` field; without it the page shows a default title built from the book and the chart.

## Editions

| Short name | Title | Author | Edition | Role |
|------|------|------|----------|------|
| 阐微 | 滴天髓阐微 *Di Tian Sui Chanwei* | Ren Tieqiao (commentary), Li Yutian (collation) | Shanghai: Dadong Shuju, 1947, four *juan*; transcribed from a scan | base text |
| 补注 | 滴天髓补注 *Di Tian Sui Buzhu* | Xu Lewu | (to be filled in) | collation |
| 征义 | 滴天髓征义 *Di Tian Sui Zhengyi* | Ren Tieqiao | (to be filled in) | collation |
| 千里 | 千里命稿 *Qianli Minggao*, volume 1 | Wei Qianli | Shanghai: Wei's office, June 1935; copy in the National Library of China | base text |

## Local preview

```bash
pip install -r requirements.txt
python formal/ganzhi.py && python formal/bagua.py && python formal/charts.py
mkdocs serve
```
