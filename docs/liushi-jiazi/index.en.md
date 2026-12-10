# The sexagenary cycle 六十干支

The cycle of sixty is not a book but a counting scheme: the ten stems and twelve branches advance together, giving sixty names in a round. Shang oracle bones from Anyang (from about 1250 BCE) already carry the complete table, used to number days; its use for years, months and hours came later, and a bazi chart needs all four. See the first stop of the [timeline](../index.md), and [Stems & Branches](../concepts/ganzhi.md) for the algebra.

## The table

The Shang tables list these sixty names in order. Here they are set out by ten-day week (旬), each beginning on a 甲 day:

| Week | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| 甲子 | 甲子 | 乙丑 | 丙寅 | 丁卯 | 戊辰 | 己巳 | 庚午 | 辛未 | 壬申 | 癸酉 |
| 甲戌 | 甲戌 | 乙亥 | 丙子 | 丁丑 | 戊寅 | 己卯 | 庚辰 | 辛巳 | 壬午 | 癸未 |
| 甲申 | 甲申 | 乙酉 | 丙戌 | 丁亥 | 戊子 | 己丑 | 庚寅 | 辛卯 | 壬辰 | 癸巳 |
| 甲午 | 甲午 | 乙未 | 丙申 | 丁酉 | 戊戌 | 己亥 | 庚子 | 辛丑 | 壬寅 | 癸卯 |
| 甲辰 | 甲辰 | 乙巳 | 丙午 | 丁未 | 戊申 | 己酉 | 庚戌 | 辛亥 | 壬子 | 癸丑 |
| 甲寅 | 甲寅 | 乙卯 | 丙辰 | 丁巳 | 戊午 | 己未 | 庚申 | 辛酉 | 壬戌 | 癸亥 |

Because stems and branches each advance one step at a time, a stem only ever meets branches of the same parity, so of the 120 conceivable pairs only 60 occur. This, and the claims built on it, are checked by [`formal/ganzhi.py`](https://github.com/Worlds-Patterns/Worlds-Patterns.github.io/blob/main/formal/ganzhi.py).

## Stems and branches assigned to the phases

On the oracle bones the names are only ordinals. The earliest explicit assignment of each stem and branch to a phase is in the *Huainanzi* (Western Han):

<div class="yuanwen" markdown>
甲乙寅卯，木也；丙丁巳午，火也；戊己四季，土也；庚辛申酉，金也；壬癸亥子，水也。
</div>

“甲乙寅卯 are wood; 丙丁巳午 fire; 戊己 and the four seasonal ends earth; 庚辛申酉 metal; 壬癸亥子 water.” Full text: [*Huainanzi*, “Tianwen”](../yinyang-wuxing/tianwen.md). Later books add further schemes, such as the *nayin* sounds in [*juan* 1](../sanming/juan-01.md) of the *Sanming Tonghui*.
