# Contributor Guide

## Layout of the repository

```
annotations/           standalone personal notes per book (separated from base texts, drafts, and KB)
  ditiansui.md         passage and chart notes on Di Tian Sui (.en.md for English)
  qianli.md            notes on Qianli Minggao
  verified_reviews.yml positive whitelist of 144 author-confirmed case reviews
data/kb/               provenance-tagged structured reasoning graphs (read-only w.r.t. base texts)
data/terminology.yaml  Single Source of Truth for terms, tone-marked pinyin, approximate US pronunciation, and legacy aliases
docs/
  index.md               home page (Chinese); index.en.md is the English one
  concepts/              concept pages: Yin and Yang, Bagua, Wuxing, Ganzhi, Reading a Bazi Chart, Glossary
  <book>/                one folder per book, e.g. ditiansui/
    index.md             introduction
    <part>/NN-pinyin.md  one file per chapter, e.g. tongshen/01-tiandao.md
  library.md             the bookshelf
  notes.md               my notes index (generated; personal notes and confirmed reviews only)
formal/                  machine checks of finite structural claims, terminology, and annotation invariants, run in CI
hooks/annotations.py     annotation, four-layer separation, and bilingual sync hook
hooks/terminology.py     glossary generator, restrained term cards, and interactive English term popovers
```

- The English version of a page is a file with the same name plus `.en`. Where there is none, the English site shows the Chinese page.
- After adding a file, register it under `nav` in `mkdocs.yml` and update the chapter table on the index page of its part.
- To add a book: create its folder, write the introduction, and add one entry each to `library.md` (bookshelf and book-code table) and to the bookshelf on the home page.

## Four separated layers

1. **Source text (`docs/<book>/`).** Transcribed character for character from the base edition, keeping its character forms and its punctuation; no punctuation is added. Mounting sidecar notes or extracting structured knowledge never alters base Markdown files on disk.
   For a base edition in traditional characters, put `底本: 繁体` in the page metadata and mark the pages of the base edition in the body with `<!-- p:卷一·六 -->`.
2. **Collation.** Only where editions differ, and only the facts of the difference.
3. **My annotations (`annotations/<book>.md` & `annotations/verified_reviews.yml`).** Stored separately from base editions and rendered beneath the matching passage or chart at build time.
4. **Supplementary drafts & structured knowledge.** Drafts must be explicitly marked `来源: 补编` (forbidden inside `annotations/`); machine-readable records live in `data/kb/` and build-generated `assets/data/annotations.json`.

Earlier commentaries (the original note, Ren Tieqiao, Xu Lewu and others) belong to the source layer. They are transcribed in the order of the base edition, each paragraph opening with `**原注**`, `**任氏曰**` and so on. There are no unsigned "glossary" or "paraphrase" sections: any explanation is written as a signed annotation.

For editorial standards see [Scope & Method](../method.md) and the [Glossary](../concepts/glossary.md): back finite structural claims with tests under `formal/`, keep structure distinct from convention, and follow the Pinyin budget under **"Preserve the terminology. Translate the reasoning."**

## Annotation syntax (recommended: sidecar file)

In `annotations/<book>.md` (and `annotations/<book>.en.md` for English translations sharing the same ID), open each note with an **explicit permanent ID** in a level-2 heading:

```markdown
## DTS·04·1·a | 不用财星尽可劫

日期: 2026-12-11
概念: 通根, 透干
类型: 随文批注
相关命例: DTS-05-01
结构标签: 显隐关系, 位置依赖

Free-form passage note mounted directly beneath that paragraph in chapter 4.

## QLMG·1·01·a

日期: 2026-12-11
格局: 伤官佩印
用神: 丁火
与书: 同
概念: 月令, 通关
结构标签: 源流阻断
相关命例: QLMG-1-02

Free-form note on chart QLMG·1·01, of any length.
```

- **Natural writing first; metadata is completely optional.** You never have to fill in all fields—a blank line right under the heading before prose, or zero metadata lines altogether, works cleanly.
- **Optional fields:**
  - `类型` (*kind*): defaults to `批注`; also supports `随文批注`, `结构`, `考证`, `释义`, `批评`, `比较`, `疑问`, `复盘`.
  - `概念` (*concepts*): links to concept pages (`阴阳`, `五行`, `干支`, `十神`, `通根`, `透干`, `藏干`, `月令`, `通关`, `用神`, `格局`, `大运`).
  - `相关命例` (*related_charts*): comma-separated chart IDs (accepts `DTS-05-01` or `DTS·05·01`), linked in the card footer.
  - `结构标签` (*structure_tags*): comma-separated structural descriptors rendered as tags in the card footer.
  - Plus optional `日期`, `格局`, `用神`, `与书`, `篇`, `状态`.
- **Explicit permanent ID (mandatory, never positional):** `book·chapter·line·letter` or `chart·letter`, unique within a language. Once published it is never changed: editing note prose, inserting new notes anywhere, reordering chapters, or adding English translations leaves every URL anchor untouched.
- **Automatic mounting & build diagnostics:**
  - Chart notes (`QLMG·1·01·a`): stripping the last `·letter` resolves the chart and mounts the card directly below that chart.
  - Passage notes (`ID | snippet`): resolves the chapter and verifies a unique paragraph hit in Traditional or Simplified Chinese across inline page markers (on `.en.md` pages without an explicit English snippet, falls back cleanly at page end).
  - Duplicate IDs (`[annotations: duplicate-id]`), orphaned English IDs (`[annotations: orphan-en-id]`), broken anchors (`[annotations: invalid-anchor]`), unattributed inline blocks (`[annotations: missing-provenance]`), and `来源: 补编` inside `annotations/` (`[annotations: layer-violation]`) fail the build immediately. Missing English translations are listed via `[annotations: missing-en]` while falling back to Chinese.

Inline blocks inside chapter Markdown remain supported (requiring `来源: 本人` or `来源: 补编`, unless listed in `annotations/verified_reviews.yml`):

```text
::: 注 DTS·1.1·a
来源: 本人
类型: 结构
日期: 2026-12-09
概念: 五行, 干支
---
Body of the annotation. Markdown and formulas such as $\mathbb{Z}_5$ are supported.
:::
```

- **概念** (concepts): names of [concept pages](../concepts/index.md). The annotation then appears under "My notes and related readings" on those pages.
- **状态** (status, optional): `示例` marks a placeholder; the page shows "Example; to be replaced".

At build time an annotation becomes a card with an anchor, a "cite this" link and a "revision history" link, and is added to [My Notes](../notes.md).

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

The keys are: 书 book, 页 page, 人物 person, 造 sex of the chart (乾 male, 坤 female), 四柱 the four pillars, 大运 ten-year cycles (`Dayun`), 起运 age at which the first cycle starts, 格局 `Geju` (pattern), 用神 `Yongshen`, 原文 source text.

- **格局 / 用神**: only what the book states, in the book's own words. If the book does not say, leave it out; do not classify on the book's behalf.
- **原文: 摘录** is for books still in copyright: only the necessary excerpts are recorded (usually the sentences of the commentary that carry the judgment), and the page marks the text as an excerpt.
- **扫描** (scan, optional): a link to a scan of the book, shown at the foot of the chart card.
- The build computes the day stem, the month branch and the role (of the ten roles) of every stem, and checks the month-stem rule (五虎遁), the hour-stem rule (五鼠遁) and the direction of `Dayun` 大运. A chart that disagrees with the rules is still recorded as printed; it is flagged with ⚠ on the page and listed by `python formal/charts.py`.

To show the same chart and commentary on another page (a review page, for instance), write `<!-- 命例卡:DTS·04·01 -->`. The card links back to its place in the book.

Your own judgment of a chart is an ordinary annotation with a few more fields:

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

- **与书** (versus the book): `同` same or `异` different. Charts marked `异` are listed under "Disagreements" in the [Chart Index](../charts.md).
- The [Chart Index](../charts.md) groups charts only by your own 格局 field. Each book has its own system of `Geju`; the book's name for a pattern stays in the chart block for reference and is not used for grouping. Keep the spelling of your labels consistent.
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
python formal/ganzhi.py && python formal/bagua.py && python formal/charts.py && python formal/annotations_check.py && python formal/terminology_check.py
mkdocs serve
```
