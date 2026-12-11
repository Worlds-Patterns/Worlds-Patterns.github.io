# Chapter Template

Write personal annotations in the standalone `annotations/<book>.md` sidecar file whenever possible so the transcribed base chapter stays untouched; if writing inline `::: 注` blocks, include `来源: 本人` (or `来源: 补编`). Copy the following to start a new chapter (the annotation keys are typed in Chinese; see the [Contributor Guide](index.md)):

````markdown
# Chapter title

底本：《书名》某版，第 x 页。标点为本站所加。

<div class="yuanwen" markdown>
First paragraph of the source text, character for character.
</div>

::: 注 书码·篇·句·a
来源: 本人
类型: 随文批注
日期: YYYY-MM-DD
概念: 五行
---
Your annotation (leave the block out if there is none; prefer annotations/<book>.md).
:::

<div class="yuanwen" markdown>
Second paragraph of the source text.
</div>

## 校勘

| 版本 | 异文 | 说明 |
|------|------|------|
| short name of the base edition | | base text |

## 诸家注

=== "原注"

    Quotation.[^1]

## 参考

[^1]: Source.
````
