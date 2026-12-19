---
title: Home
hide:
  - navigation
  - toc
---

<div class="wp-hero-wrap" markdown>
<div class="wp-hero-grid" markdown>
<div class="wp-hero" markdown>

<div class="wp-kicker wp-hero-kicker"><span>STRUCTURE · READING · EXPLORATION</span><a class="wp-hero-lang" href="../">中文 →</a></div>

# Worlds & Patterns

<p class="wp-lead">I enjoy studying structure and patterns in the world, and have a longstanding interest in classical Chinese symbol systems. In my spare time I read traditional fate-calculation (<em>Bazi 八字</em>) texts, read charts myself, and record notes on the source passages and historical cases.</p>
<p class="wp-lead">Starting from discrete mathematics, this site re-examines the structure of Yin and Yang 阴阳, Bagua 八卦, Wuxing 五行, and Ganzhi 干支 (stems and branches), alongside my annotations on classical books, historical case reviews, and computational experiments.</p>
<p class="wp-sub">Purely a personal interest—something to share with friends and friends of friends. I do not take orders for chart readings or offer paid consultations.</p>

<div class="wp-ctas"><a class="wp-cta" href="#yinyang">📐 Structure</a><a class="wp-cta ghost" href="#annotations">📖 Reading</a><a class="wp-cta ghost" href="#exploration">🧪 Exploration</a></div>

</div>
<div class="wp-hero-side" markdown>
<div class="wp-fig" data-fig="hero-play"></div>
<div class="wp-hero-byline" markdown>
<a class="wp-today-hero" data-wp-today="hero" href="play/?today=1#lv-me" hidden></a>

<!-- 作者徽章 -->

</div>
</div>
</div>


</div>

<div class="wp-section wp-daily-sec" id="daily" markdown>

<!-- 首页每日选读 -->

</div>

<div class="wp-section" id="yinyang" markdown>
<div class="wp-grid" markdown>
<div markdown>

<div class="wp-kicker">🔢 01 · STRUCTURE · YIN AND YANG Z₂</div>

## Yin and Yang 阴阳: a binary structure

<div class="wp-quote">易有太极，是生两仪，两仪生四象，四象生八卦。<small>"In the <i>Changes</i> there is Taiji 太极 (the Supreme Ultimate), which gives rise to Liangyi 两仪 (the two polarities); the two polarities give rise to Sixiang 四象 (the four two-line figures); the four two-line figures give rise to Bagua 八卦 (the eight trigrams)." — <i>Xici</i> I, <i>Book of Changes</i></small></div>

In modern combinatorial terms, this construction can be represented by adding one binary digit at each step: one bit gives 2 polarities, two give 4 two-line figures, three give 8 trigrams, and six give 64 hexagrams.

<div class="wp-formal">yang 阳 = 1, yin 阴 = 0
2 polarities {0,1}¹ · 4 two-line figures (Sixiang 四象) {0,1}² · 8 Bagua trigrams {0,1}³ · 64 hexagrams {0,1}⁶</div>

<p class="wp-limit"><b>Structure &amp; convention</b>  The correspondence captures how the symbols are encoded bit by bit; concrete pairings with phenomena and qualities are traditional classification conventions.</p>

[Yin and Yang →](concepts/yinyang.md)

</div>
<figure class="wp-fig"><div class="wp-bits" data-fig="bits"></div><figcaption>The three levels are independent: click a line to flip just that line, and the name below updates. Trigrams and hexagrams are read from the bottom line up; a solid (yang 阳) line is 1 and a broken (yin 阴) line is 0.</figcaption></figure>
</div>
</div>

<div class="wp-section" id="bagua" markdown>
<div class="wp-grid" data-fig-group markdown>
<div markdown>

<div class="wp-kicker">🧊 02 · STRUCTURE · BAGUA {0,1}³</div>

## Bagua 八卦: vertices of a cube

Each of the three lines is either yin or yang, so the eight trigrams (Qian 乾 through Kun 坤) form the 8 vertices of the cube Q₃. Changing one line moves along one edge.

<div class="wp-formal">change one line = Hamming distance 1 = an edge of the cube
complement (Cuogua 错卦) = bit complement x ↦ x ⊕ 111 (the antipode)
reversal (Zonggua 综卦) = turn the figure upside down (reverse the lines)
the four opposite pairs of the Xiantian arrangement are all complements</div>

<div class="wp-tri"><div class="wp-tri-lines" data-fig="tri-lines"></div><div class="wp-tri-info" data-fig="tri-info"></div></div>

<p class="wp-limit"><b>Structure &amp; convention</b>  Adjacency, complement, reversal, Klein four-group orbits, and Xiantian opposite pairs follow from the Boolean cube; links to compass directions, Wuxing phases, or human affairs are conventions.</p>

[Bagua →](concepts/bagua.md)

</div>
<figure class="wp-fig"><svg data-fig="cube" viewBox="0 0 440 380"></svg><figcaption>The selected trigram is blue and its complement orange, joined by a dashed line. Each vertex is labeled (bottom line, middle line, top line).</figcaption></figure>
</div>
</div>

<div class="wp-section" id="wuxing" markdown>
<div class="wp-grid" markdown>
<div markdown>

<div class="wp-kicker">🔄 03 · STRUCTURE · WUXING Z₅</div>

## Wuxing 五行: two shifts on a cycle of five

<div class="wp-quote">五行：一曰水，二曰火，三曰木，四曰金，五曰土。<small>"The five phases: first water, second fire, third wood, fourth metal, fifth earth." — <i>Hong Fan</i>, <i>Book of Documents</i></small></div>

The *Hong Fan* only lists the phases. The two cycles, in which each phase generates (`+1`) one phase and controls (`+2`) another, are first set out systematically in texts of the Warring States and Han periods. Number the five phases in generating order (Mu 木, Huo 火, Tu 土, Jin 金, Shui 水 = 0…4) and both relations become translations on Z₅:

<div class="wp-formal">generates: x ↦ x + 1 (mod 5)   outer pentagon
controls:  x ↦ x + 2 (mod 5)   inner pentagram
any two phases stand in one of five relations: same / generates / controls / controlled by / generated by</div>

<p class="wp-limit"><b>Structure &amp; convention</b>  The five relations come from differences on the cyclic group; "Mu 木 generates Huo 火" and seasonal correspondences are classification conventions.</p>

[Wuxing →](concepts/wuxing.md) · Pair each phase with yin or yang polarity and you get Heavenly Stems: [Ganzhi 干支 ↓](#ganzhi)

</div>
<figure class="wp-fig"><div data-fig="wx-table"></div><figcaption>The relation between two phases depends only on the difference of their numbers: same +0, generates +1, controls +2, controlled by +3, generated by +4. The diagram at the top of the page shows the same table as a graph.</figcaption></figure>
</div>
</div>

<div class="wp-section" id="ganzhi" markdown>
<div class="wp-grid" markdown>
<div markdown>

<div class="wp-kicker">🧮 04 · STRUCTURE · GANZHI Z₂ × Z₅</div>

## Ganzhi 干支: stems, branches, and the ten roles

The ten Heavenly Stems (Jia 甲 through Gui 癸) pair yin/yang polarity with a Wuxing phase ($\mathbb{Z}_2 \times \mathbb{Z}_5$), and **the ten roles** of chart reading (`shishen 十神`, structural roles rather than deities) are simply the differences between two stems.

<div class="wp-formal">stems = polarity × phase = Z₂ × Z₅
the ten roles = phase difference (5) × same/opposite polarity (2) = 10
60-cycle: yang stems pair only with yang branches, so 60 of the 10 × 12 pairs occur</div>

<p class="wp-limit"><b>Structure &amp; convention</b>  The ten roles table and the 60-cycle subgroup come from the product structure; hidden stems (Canggan 藏干), relative strength, and Yongshen 用神 judgment belong to chart reading.</p>

[🎮 Puzzle 3: One table](play.md#lv-gods) · [🎮 Puzzle 4: Sixty pairs](play.md#lv-jiazi) · [Ganzhi 干支 →](concepts/ganzhi.md) · [Reading a Bazi Chart →](concepts/kanpan.md)

</div>
<div class="wp-fig" data-fig="stems"></div>
</div>
</div>

<div class="wp-section" id="tujian" markdown>

<div class="wp-kicker">📇 05 · STRUCTURE · CARDS</div>

## Heavenly Stems &amp; the ten roles

After the structure, the imagery tradition attached to it: an interactive card for each stem (Jia 甲..Gui 癸) and a card for each group of the ten roles (Yinxiao, Bijie, Shishang, Caixing, Guansha); open the full primer pages for reference tables and short walkthrough videos.

[📇 Heavenly Stems (Tiangan) →](jiangyi/tiangan.md) · [🧭 The Ten Roles →](jiangyi/shishen.md) · [🔤 Glossary →](concepts/glossary.md)

<div class="wp-note-box" markdown>

**📝 Note** — What follows reflects my own working understanding from reading charts. Different classical books have their own takes, and as times change, the same chart can play out quite differently in real life—for instance, someone recorded in an old text as passing the *jinshi* imperial exam at 50 would hardly be going back to school at 50 today; it might instead show up at 50 as a turn of good fortune, earning more money, or rising in status in other ways. If you see things differently, feel free to [get in touch and discuss](about.md#contact).

</div>

<!-- 讲义预览:en -->

</div>

<div class="wp-section" id="bazi-calc" markdown>
<div class="wp-level wp-level-me" id="lv-me" markdown>
<div class="wp-level-head"><h2>🎂 Start with yourself · a date of birth as Bazi 八字</h2><span class="tag">Calendar arithmetic · deterministic</span></div>
<p class="goal">Bazi 八字 [bah-dzuh] is not a verdict. It is the moment of birth written in another notation: the Year, Month, Day, and Hour, each as a stem–branch pair. Enter a date of birth to follow the calendar conversion step by step.</p>
<div data-bazi></div>
</div>
</div>

<div class="wp-section" id="history" markdown>

<div class="wp-jr-head" markdown>
<div markdown>
<div class="wp-kicker">🕰️ 06 · STRUCTURE · HISTORY</div>

## From hexagram lines to birth charts

</div>
<p class="wp-jr-lead">Two independent traditions, the yin and yang lines of the <em>Zhouyi</em> and the sixty-day count, were later combined into four-pillar (<em>Bazi</em>) chart reading, which then produced centuries of competing rulebooks. A European event of about the same date is noted at each stop, purely for chronological scale.</p>
</div>

<!-- 来历 -->

<p class="wp-limit"><b>Note</b>　Dates follow the commonly given accounts. Reliable details about early figures (Xu Ziping in particular) and the dating of the original <em>Di Tian Sui</em> are disputed; the European column gives chronological scale only and implies no historical contact.</p>

[Bazi in brief →](concepts/bazi.md)

</div>

<div class="wp-section" id="annotations" markdown>

<div class="wp-kicker">✍️ 07 · READING · MY NOTES</div>

## My notes on the classical cases

I also calculate and read bazi charts myself, so alongside the classical commentaries I record my own readings—where I agree with a book and where I see a chart differently—with permanent IDs and revision history.

<div class="wp-subhead">⭐ Featured case reviews</div>

<!-- 精选批注 -->

<div class="wp-subhead">⚖️ Paired cases: one character apart &amp; opposite Dayun</div>

<!-- 首页对照预览 -->

<div class="wp-dz-entry-strip"><b>63-chapter paired hub:</b><a href="ditiansui/duizhao/#self">1 · Ren's Trio</a><a href="ditiansui/duizhao/#twins">2 · Real-Life Twins</a><a href="ditiansui/duizhao/#reused">3 · Reused &amp; Divergent</a><a href="ditiansui/duizhao/#hair">4 · 1-Char Flips &amp; Anagrams</a><a href="ditiansui/duizhao/#dayun">5 · Dayun Over Form</a><a href="ditiansui/duizhao/#implicit">6 · Cross-Chapter Matches</a></div>

[Visit My Notes hub →](notes.md) · [Case reviews in *Di Tian Sui* (144) →](ditiansui/fupan/index.md) · [All 63-chapter paired &amp; related charts →](ditiansui/duizhao.md)

</div>

<div class="wp-section" id="library" markdown>

<div class="wp-kicker">📚 08 · READING · LIBRARY</div>

## Collated texts and commentaries

Each book keeps three layers clearly separated: the base text as printed, earlier commentaries, and my own signed annotations beside them.

<div class="wp-books">
<div class="wp-book"><h3><a href="ditiansui/">Di Tian Sui 滴天髓</a></h3><div class="meta">Ziping birth-chart theory · authorship and date disputed</div><div class="bar"><i style="width:100%"></i></div><div class="stat"><em>Chanwei</em> commentary: all 63 chapters (in Chinese) · 512 charts · 144 case reviews</div></div>
<div class="wp-book"><h3><a href="qianli/">Qianli Minggao 千里命稿</a></h3><div class="meta">Casebook · Wei Qianli · 1935 · still in copyright</div><div class="stat">Chart data for 101 cases · brief quotations only</div></div>
<div class="wp-book todo"><h3>…</h3><div class="meta">Every book shares the same concept pages and annotation format</div></div>
</div>

[Library →](library.md) · [Chart Index →](charts.md)

</div>

<div class="wp-section" id="exploration" markdown>

<div class="wp-kicker">🧪 09 · EXPLORATION</div>

## Re-representation, computation, and experiments

Turning discrete structures, calendar arithmetic, and classical arguments into interactive tools, finite combinatorial checks, and AI structured-knowledge experiments.

<div class="wp-books">
<div class="wp-book"><h3><a href="play/">Interactive Tools &amp; Chart Calculator</a></h3><div class="meta">Solar-term calendar arithmetic · four discrete puzzles</div><div class="stat">Convert a birth timestamp into four pillars and solve hands-on puzzles covering the Boolean cube, Wuxing cycle of five, the ten roles difference table, and 60-cycle.</div></div>
<div class="wp-book"><h3><a href="kb/">AI Structured Knowledge (Draft)</a></h3><div class="meta">Reasoning graphs · automated chart-fact checks</div><div class="stat">Decomposes 144 <em>Di Tian Sui</em> commentaries and my reviews into observable chart statements, judgments, rules, and steps checked against code.</div></div>
<div class="wp-book"><h3><a href="mingren/">Notable Charts &amp; Formal Checks</a></h3><div class="meta">Source-graded biographies · automated scripts in formal/</div><div class="stat">Historical charts graded by source reliability, paired with finite combinatorial and 613-chart verification in <a href="https://github.com/Worlds-Patterns/Worlds-Patterns.github.io/tree/main/formal">formal/</a>.</div></div>
</div>

</div>

<div class="wp-section" id="directions" markdown>

<div class="wp-kicker">🧭 SITE MAP · THREE DIRECTIONS</div>

<div class="wp-dirs">
<div class="wp-dir-card"><div class="wp-dir-tag">📐 Structure · 结构</div><div class="wp-dir-q">How are these traditional symbols organized?</div><div class="wp-dir-scope">Yin and Yang, Bagua, Wuxing, Ganzhi, and Bazi</div><div class="wp-dir-links"><a href="concepts/yinyang/">Yin and Yang Z₂</a> <a href="concepts/bagua/">Bagua {0,1}³</a> <a href="concepts/wuxing/">Wuxing Z₅</a> <a href="concepts/ganzhi/">Ganzhi Z₂×Z₅</a> <a href="jiangyi/">Primers</a> <a href="concepts/kanpan/">Reading a Chart</a> <a href="concepts/glossary/">Glossary</a></div></div>
<div class="wp-dir-card"><div class="wp-dir-tag">📖 Reading · 阅读</div><div class="wp-dir-q">How did classical authors read and apply the system?</div><div class="wp-dir-scope">Classical editions, marginalia, and case reviews</div><div class="wp-dir-links"><a href="notes/">My Notes</a> <a href="ditiansui/">Di Tian Sui</a> <a href="ditiansui/fupan/">Case Reviews</a> <a href="qianli/">Qianli Minggao</a> <a href="charts/">613 Charts</a></div></div>
<div class="wp-dir-card"><div class="wp-dir-tag">🧪 Exploration · 探索</div><div class="wp-dir-q">How can this knowledge be computed and studied anew?</div><div class="wp-dir-scope">Interactive tools, mathematical formalization, and AI knowledge</div><div class="wp-dir-links"><a href="play/">Interactive Lab</a> <a href="kb/">AI Knowledge</a> <a href="mingren/">Notable Charts</a> <a href="https://github.com/Worlds-Patterns/Worlds-Patterns.github.io/tree/main/formal">formal/</a></div></div>
</div>

[About →](about.md) · [Scope &amp; Method →](method.md)

</div>

