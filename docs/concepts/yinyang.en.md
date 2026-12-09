# Yin–Yang

## Source

<div class="yuanwen" markdown>
易有太极，是生两仪，两仪生四象，四象生八卦。
</div>

"In change there is the Supreme Ultimate, which produces the two modes; the two modes produce the four images; the four images produce the eight trigrams." (*Xici* I, *Book of Changes*.) The two modes are yin and yang; the four images are the four combinations of two lines; the eight trigrams are the eight combinations of three lines.

## Structure

The passage describes a **bit-by-bit expansion**: each "production" stacks one more line onto the existing figures.

<figure class="wp-fig"><div class="wp-bits" data-fig="bits"></div><figcaption>Click any line to toggle it. Figures read bottom to top; a solid (yang) line is 1, a broken (yin) line is 0.</figcaption></figure>

## Formalization

With yang $=1$ and yin $=0$, a figure of $n$ lines is an element of $\{0,1\}^n$:

$$
|\{0,1\}^1| = 2,\quad |\{0,1\}^2| = 4,\quad |\{0,1\}^3| = 8,\quad |\{0,1\}^6| = 64 .
$$

The "opposition" of yin and yang is negation $x \mapsto 1 - x$ in $\mathbb{Z}_2$. Applied line by line to an $n$-line figure it is bitwise NOT (the "complement" 错卦 of the trigram tradition).

**A note from intellectual history.** In his 1703 *Explication de l'Arithmétique Binaire*, Leibniz pointed out that the Fu Xi ordering of the 64 hexagrams, transmitted through Shao Yong, coincides with the binary numbers 0 to 63. This is a historical fact. It shows the arrangement is combinatorially regular; it does not show any scientific validity. The correspondence is checked in [`formal/bagua.py`](https://github.com/Worlds-Patterns/Worlds-Patterns.github.io/blob/main/formal/bagua.py).

## Limits

- **Follows from the structure:** the number of figures ($2^n$), and that opposition is negation.
- **Convention:** what yin and yang are associated with (sun/moon, male/female, motion/rest, …) is a classification that varies by text and school.
- **Not claimed:** that yin–yang is a physical entity, or that the binary isomorphism means the ancients "discovered" a law of nature.

## Related notes

<!-- 注释:阴阳 -->
