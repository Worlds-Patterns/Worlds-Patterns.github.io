# What is bazi?

**Bazi** (八字, "eight characters"; also called the Four Pillars) is a traditional Chinese system that encodes the moment of a person's birth as eight symbols and then reasons about the person's life from that encoding. This page explains where the system comes from and what the main books are. It **does not claim that the system predicts anything**.

!!! info "A note on dates"
    The dates below follow the commonly given accounts; not all have been checked against primary sources. Reliable information about the early figures, Xu Ziping in particular, is scarce, and the date of the original *Di Tian Sui* is disputed.

## The data structure

The Chinese calendar labels years, months, days and two-hour periods with a repeating cycle of 60 names. Each name pairs one of 10 **stems** with one of 12 **branches**. A birth time is therefore written as four pairs (year, month, day and hour), eight characters in all.

Two of the eight are not free: the month stem is fixed by the year stem and the month, and the hour stem by the day stem and the hour. So there are at most

$$
60 \times 12 \times 60 \times 12 = 518{,}400
$$

distinct charts. The structure of the encoding is described on the [stems and branches](ganzhi.md) page.

On top of this encoding sits a body of written rules: how the symbols support or oppose one another, which of them counts as dominant, and what that is said to imply.

## When and where it began

| When | What happened |
|---|---|
| c. 1250 BCE, Shang | The full 60-name cycle already appears on oracle bones from Anyang in north-central China, where it is used to count days. At this stage it is purely a calendar and has nothing to do with fate. |
| 762–813, Tang | Li Xuzhong 李虚中. His epitaph, written by Han Yu, says he judged a person's lifespan and rank from the stems and branches of the year, month and day of birth. He is usually counted as the first to read fate from a birth date. |
| 10th century | Xu Ziping 徐子平. Tradition credits him with adding the hour, which makes four pillars, and with letting the day stem stand for the person. The method still carries his name (*Ziping*). |
| 13th–19th centuries | The method was written down, argued over and revised by scholars of the Song, Yuan, Ming and Qing. Most of what can be read today comes from this period. |

So the symbols had served as a calendar for about two thousand years before anyone used them to read fate, and four-pillar reading itself is about a thousand years old.

## The main books

| Book | Date | What it is |
|---|---|---|
| *Yuanhai Ziping* 渊海子平 | Song, 13th c. (surviving editions are Ming compilations) | The earliest systematic textbook |
| *Sanming Tonghui* 三命通会 | Ming, 1578 | Wan Minying's encyclopedia of earlier methods |
| *Di Tian Sui* 滴天髓 | Disputed; circulating by the Ming | A short theoretical text in verse, with many later commentaries |
| *Ziping Zhenquan* 子平真诠 | Qing, 18th c. | Shen Xiaozhan's compact, rule-based classification of charts |
| [*Di Tian Sui Chanwei* 滴天髓阐微](../ditiansui/index.md) | Qing; Ren Tieqiao, born 1773 | Ren's commentary on the *Di Tian Sui*, with 512 worked cases. Transcribed in full on this site |
| [*Qianli Minggao* 千里命稿](../qianli/index.md) | 1935 | A casebook by Wei Qianli, a twentieth-century practitioner |

Ren Tieqiao included his own chart in the book ([`DTS·21·13`](../ditiansui/tongshen/21-guansha.md#dts-21-13), born in a 癸巳 year), which is how his birth year is known.

## Why an AI researcher might care

It is a large symbolic rule system built entirely by hand. It has a finite state space, explicit rules with exceptions, authors who disagree with one another, and hundreds of worked cases that show the reasoning step by step. That makes it a ready-made corpus for studying rule systems and case-based reasoning.

## What is not claimed

- There is no good evidence that bazi predicts personality or life events. Controlled tests of comparable systems, such as Western astrology, have come out negative.
- The stems, branches and five phases are **classification conventions**, not physical quantities.
- This site studies the texts and the structure of the rules. Whether the system works is an empirical question that only testing can settle, and nothing here should be read as an endorsement.

A fuller statement is on the [Scope & Method](../method.md) page.
