# Yin–Yang

## Source

<div class="yuanwen" markdown>
易有太极，是生两仪，两仪生四象，四象生八卦。
</div>

"In the *Changes* there is the Supreme Ultimate. It gives rise to the two polarities; the two polarities give rise to the four bigrams; the four bigrams give rise to the eight trigrams." (*Xici* I, *Book of Changes*.) The two polarities (两仪) are yin and yang. The four bigrams (四象, literally "four images") are the four possible pairs of lines, and the eight trigrams are the eight possible triples.

## Structure

The passage describes a construction that **adds one bit per step**: each "giving rise" stacks one more line on the figures already there.

<figure class="wp-fig"><div class="wp-bits" data-fig="bits"></div><figcaption>The three levels are independent: click a line to flip just that line, and the name below updates. Trigrams and hexagrams are read from the bottom line up; a solid (yang) line is 1 and a broken (yin) line is 0.</figcaption></figure>

## Formalization

With yang $=1$ and yin $=0$, a figure of $n$ lines is an element of $\{0,1\}^n$:

$$
|\{0,1\}^1| = 2,\quad |\{0,1\}^2| = 4,\quad |\{0,1\}^3| = 8,\quad |\{0,1\}^6| = 64 .
$$

The opposition of yin and yang is negation, $x \mapsto 1 - x$ in $\mathbb{Z}_2$. Applied to every line of an $n$-line figure, it is bitwise NOT, which the trigram tradition calls the "complement" (错卦).

**A historical note.** In his 1703 *Explication de l'Arithmétique Binaire*, Leibniz pointed out that the Fu Xi ordering of the 64 hexagrams, which goes back to Shao Yong (11th century), matches the binary numbers 0 to 63. This shows that the arrangement is combinatorially regular. It is not evidence of any scientific validity. The correspondence is checked in [`formal/bagua.py`](https://github.com/Worlds-Patterns/Worlds-Patterns.github.io/blob/main/formal/bagua.py).

## Scope and limits

- **Follows from the structure:** the number of figures ($2^n$), and the fact that opposition is negation.
- **Convention:** the things yin and yang are associated with (sun and moon, male and female, motion and rest, …). These classifications vary from text to text and school to school.
- **Not claimed:** that yin and yang are physical entities, or that the match with binary numbers means the ancients "discovered" a law of nature.

## Related annotations

<!-- 注释:阴阳 -->
