# Chapter Template

Copy the following to start a new chapter. The keys of the annotation block are typed in Chinese, as shown; see the [Contributor Guide](index.md) for what each one means.

````markdown
# Chapter title

底本：《书名》某版，第 x 页。标点为本站所加。

<div class="yuanwen" markdown>
First paragraph of the source text, character for character.
</div>

::: 注 书码·篇·句·a
类型: 释义
日期: YYYY-MM-DD
概念: 五行
---
The author's annotation (leave the block out if there is none).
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
