# Yin and Yang 阴阳 · A Binary Structure

## Source

<div class="yuanwen" markdown>
易有太极，是生两仪，两仪生四象，四象生八卦。
</div>

"In the *Changes* there is **Taiji 太极** (the Supreme Ultimate), which gives rise to **Liangyi 两仪** (the two polarities); the two polarities give rise to **Sixiang 四象** (the four two-line figures); the four two-line figures give rise to **Bagua 八卦** `[bah-gwah]` (the eight trigrams)." (*Xici* I, *Book of Changes*.)

Here **Liangyi 两仪** names yin 阴 `[yeen]` and yang 阳 `[yahng]`, **Sixiang 四象** names the four possible pairs of lines (*Greater Yang*, *Lesser Yin*, *Lesser Yang*, *Greater Yin*), and **Bagua 八卦** names the eight possible three-line figures.

<!-- 术语卡:system.yinyang,polarity.yang,polarity.yin -->

## Structure

In modern combinatorial terms, this construction can be represented by adding one binary digit at each step: each stage stacks one more line onto the figures from the stage before.

<figure class="wp-fig"><div class="wp-bits" data-fig="bits"></div><figcaption>The three levels are independent: click a line to flip just that line, and the name below updates. Trigrams and hexagrams are read from the bottom line up; a solid (yang 阳) line is encoded as 1 and a broken (yin 阴) line as 0.</figcaption></figure>

## Formalization

With solid yang 阳 encoded as $1$ and broken yin 阴 as $0$, a figure of $n$ lines is an element of $\{0,1\}^n$:

$$
|\{0,1\}^1| = 2,\quad |\{0,1\}^2| = 4,\quad |\{0,1\}^3| = 8,\quad |\{0,1\}^6| = 64 .
$$

On the binary set $\{0,1\}$, exchanging yin 阴 and yang 阳 is **Boolean negation** (bit complement), $x \mapsto 1 - x$—equivalently, the translation $x \mapsto x \oplus 1$ in $\mathbb{Z}_2$ (note that in group theory the additive inverse in $\mathbb{Z}_2$ is $-x = x$, which leaves both elements fixed). Applied to every line of an $n$-line figure simultaneously, bit complement produces what the *Changes* tradition calls the **complement** (`Cuogua 错卦`).

**A historical note.** In his 1703 essay on binary arithmetic (*Explication de l'Arithmétique Binaire*), Gottfried Wilhelm Leibniz discussed the correspondence between binary numbers and the hexagram arrangement traditionally attributed to Fuxi (transmitted through the 11th-century scholar Shao Yong), after receiving a diagram of the Xiantian 先天 order from the French Jesuit missionary Joachim Bouvet. Under the binary encoding used here, the 64 hexagrams correspond bijectively to the integers from 0 to 63—a finite combinatorial correspondence verified across all 64 hexagrams in [`formal/bagua.py`](https://github.com/Worlds-Patterns/Worlds-Patterns.github.io/blob/main/formal/bagua.py).

## Scope and limits

- **Follows from the structure:** the number of $n$-line figures ($2^n$), and the fact that reversing both states line-by-line is bit complement ($x \mapsto 1 - x$).
- **Convention:** the phenomena associated with yin and yang (sun and moon, motion and rest, seasonal warmth and cold, …) belong to traditional correlative classifications that vary across texts and schools.

## My notes and related readings

<!-- 注释:阴阳 -->

