---
hide:
  - navigation
  - toc
---

<div class="wp-hero-wrap" markdown>
<div class="wp-hero-grid" markdown>
<div class="wp-hero" markdown>

# 古籍里的形式结构

<p class="wp-lead">阴阳是一个比特，八卦是三维布尔立方体，五行是五阶循环群。我们从这些结构读进中国古代的知识体系：整理原文，写下注释，标清边界。</p>
<p class="wp-sub">Formal structure in classical Chinese texts. <a href="en/">English →</a></p>

<div class="wp-path">
<a href="#yinyang"><b>阴阳</b><code>Z₂</code></a><span class="arr">→</span>
<a href="#bagua"><b>八卦</b><code>{0,1}³</code></a><span class="arr">→</span>
<a href="#wuxing"><b>五行</b><code>Z₅</code></a><span class="arr">→</span>
<a href="#ganzhi"><b>干支</b><code>Z₂×Z₅, Z₁₂</code></a><span class="arr">→</span>
<a href="#library"><b>书架</b><code>滴天髓 …</code></a>
</div>

<a class="wp-cta" href="play/">🎮 开始互动闯关</a><a class="wp-cta ghost" href="#library">📚 书架</a>

</div>
<div class="wp-fig" data-fig="hero-play"></div>
</div>


</div>

<div class="wp-section" id="yinyang" markdown>
<div class="wp-grid" markdown>
<div markdown>

<div class="wp-kicker">🔢 01 · 阴阳 · Z₂</div>

## 阴阳：一个比特

<div class="wp-quote">易有太极，是生两仪，两仪生四象，四象生八卦。<small>《周易·系辞上》</small></div>

撇开宇宙论的包装，这句话描述的是逐位展开的过程：每「生」一次就多一位，1 位得 2 种状态，2 位得 4 种，3 位得 8 种，6 位得 64 种。

<div class="wp-formal">阳 = 1，阴 = 0
两仪 {0,1}¹ = 2 · 四象 {0,1}² = 4 · 八卦 {0,1}³ = 8 · 六十四卦 {0,1}⁶ = 64</div>

<p class="wp-limit"><b>边界</b>　同构说明的是符号的组织方式，不说明阴阳是物理实体。</p>

[阴阳 →](concepts/yinyang.md)

</div>
<figure class="wp-fig"><div class="wp-bits" data-fig="bits"></div><figcaption>点任意一爻切换阴阳。卦由下往上读，阳爻（实线）记 1，阴爻（断线）记 0。</figcaption></figure>
</div>
</div>

<div class="wp-section" id="bagua" markdown>
<div class="wp-grid" data-fig-group markdown>
<div markdown>

<div class="wp-kicker">🧊 02 · 八卦 · {0,1}³</div>

## 八卦：三维布尔立方体

三爻各取阴阳，八卦恰好是立方体 Q₃ 的 8 个顶点。只改一爻，就是沿立方体走一条棱。

<div class="wp-formal">变一爻 = 汉明距离 1 = 立方体的一条棱
错卦 = 按位取反 x ↦ x ⊕ 111（对径点）
综卦 = 上下颠倒（位序反转）
先天八卦的四组对位，都是互为错卦</div>

<div class="wp-tri"><div class="wp-tri-lines" data-fig="tri-lines"></div><div class="wp-tri-info" data-fig="tri-info"></div></div>

<p class="wp-limit"><b>边界</b>　八卦与方位、五行、人事的对应是约定，不是由布尔结构推出来的。</p>

[八卦 →](concepts/bagua.md)

</div>
<figure class="wp-fig"><svg data-fig="cube" viewBox="0 0 440 380"></svg><figcaption>当前卦为蓝色，它的错卦为橙色，虚线连接二者。顶点坐标为（初爻，二爻，三爻）。</figcaption></figure>
</div>
</div>

<div class="wp-section" id="wuxing" markdown>
<div class="wp-grid" markdown>
<div markdown>

<div class="wp-kicker">🔄 03 · 五行 · Z₅</div>

## 五行：五阶循环群上的两种平移

<div class="wp-quote">五行：一曰水，二曰火，三曰木，四曰金，五曰土。<small>《尚书·洪范》</small></div>

《洪范》只列出五行。相生、相克成体系的表述，要到战国至汉代的文献才出现。按相生次序编号（木火土金水 = 0…4），两种关系都是平移：

<div class="wp-formal">生：x ↦ x + 1 (mod 5)　外圈五边形
克：x ↦ x + 2 (mod 5)　内部五角星
任意两行之间，恰好是 同 / 生 / 克 / 被克 / 被生 之一</div>

<p class="wp-limit"><b>边界</b>　「木生火」是古人的分类约定。我们分析这套约定的结构，不主张它描述了物质或能量的转化。</p>

[五行 →](concepts/wuxing.md) · 再乘上阴阳就是十天干：[干支 ↓](#ganzhi)

</div>
<figure class="wp-fig"><div data-fig="wx-table"></div><figcaption>五行两两之间的关系只取决于编号之差：同 +0、生 +1、克 +2、被克 +3、被生 +4。上方的图是同一张表的另一种画法。</figcaption></figure>
</div>
</div>

<div class="wp-section" id="ganzhi" markdown>
<div class="wp-grid" markdown>
<div markdown>

<div class="wp-kicker">🧮 04 · 干支 · Z₂ × Z₅</div>

## 干支：阴阳 × 五行

十天干就是阴阳和五行的组合：五行各分一阳一阴。把它看成 $\mathbb{Z}_2 \times \mathbb{Z}_5$，命理里的「十神」就只是两干之差。

<div class="wp-formal">天干 = 阴阳 × 五行 = Z₂ × Z₅
十神 = 五行差几步（5 种）× 阴阳同不同（2 种）= 10 种
六十甲子：阳干只配阳支，10 × 12 种组合中只出现 60 种</div>

<p class="wp-limit"><b>边界</b>　天干的阴阳五行归属是约定；十神名称附带的吉凶含义不在结构之内。</p>

[🎮 第 3 关：一张表](play.md#lv-gods) · [🎮 第 4 关：六十配对](play.md#lv-jiazi) · [干支详解 →](concepts/ganzhi.md)

</div>
<div class="wp-fig" data-fig="stems"></div>
</div>
</div>

<!-- timeline:begin -->
<div class="wp-section" id="history" markdown>

<div class="wp-kicker">🕰️ 05 · 来历 · HISTORY</div>

## 八字从哪来：八个节点

八字把出生的年、月、日、时各写成一对干支，一共八个字。左边是这套方法怎样一步步成形，右边是欧洲同一时期在发生什么。

<div class="wp-tl">
<div class="wp-tl-row wp-tl-head"><div class="wp-tl-cn">🌏 中国 · 干支与八字</div><div></div><div class="wp-tl-eu">🌍 同一时期的欧洲</div></div>
<div class="wp-tl-row"><div class="wp-tl-card"><div class="wp-tl-when"><b>约前 1250 年</b><span>商 · 安阳</span></div><div class="wp-tl-t">甲骨上的六十干支表</div><p>十个天干配十二个地支，六十个一轮，用来给日子编号。这时它只是日历。</p></div><div class="wp-tl-axis"><i>🦴</i></div><div class="wp-tl-eu"><b>同一时期</b><span>希腊的迈锡尼文明（青铜时代）</span></div></div>
<div class="wp-tl-row wp-tl-gap"><div class="wp-tl-card">⏳ 中间约两千年：干支一直在用，但只用来纪日、纪年</div><div class="wp-tl-axis"></div><div class="wp-tl-eu">古希腊、罗马帝国都在这一段里</div></div>
<div class="wp-tl-row"><div class="wp-tl-card"><div class="wp-tl-when"><b>762–813</b><span>唐</span></div><div class="wp-tl-t">李虚中：用生日论命</div><p>韩愈为他写的墓志说，他用人出生年、月、日的干支推断寿夭贵贱。通常把他算作第一人。</p></div><div class="wp-tl-axis"><i>📜</i></div><div class="wp-tl-eu"><b>800 年</b><span>查理曼在罗马加冕</span></div></div>
<div class="wp-tl-row"><div class="wp-tl-card"><div class="wp-tl-when"><b>10 世纪</b><span>五代 · 宋初</span></div><div class="wp-tl-t">徐子平：定下四柱</div><p>相传由他加上时辰、改以日干代表本人。今天的方法仍叫「子平」，但他的生平资料很少。</p></div><div class="wp-tl-axis"><i>🧮</i></div><div class="wp-tl-eu"><b>962 年</b><span>奥托一世加冕，神圣罗马帝国开始</span></div></div>
<div class="wp-tl-row"><div class="wp-tl-card"><div class="wp-tl-when"><b>13 世纪</b><span>宋</span></div><div class="wp-tl-t">《渊海子平》</div><p>最早的系统教材，通常署宋代徐大升。现在能看到的是明代的合编本。</p></div><div class="wp-tl-axis"><i>📘</i></div><div class="wp-tl-eu"><b>1271 年</b><span>马可·波罗出发东行</span></div></div>
<div class="wp-tl-row"><div class="wp-tl-card"><div class="wp-tl-when"><b>1578</b><span>明</span></div><div class="wp-tl-t">《三命通会》</div><p>万民英编，把此前各家方法汇成一部百科全书。</p></div><div class="wp-tl-axis"><i>📚</i></div><div class="wp-tl-eu"><b>1582 年</b><span>格里高利改历，就是今天的公历</span></div></div>
<div class="wp-tl-row"><div class="wp-tl-card"><div class="wp-tl-when"><b>18 世纪</b><span>清</span></div><div class="wp-tl-t">《子平真诠》</div><p>沈孝瞻著，按「格局」给命盘分类，写法接近一本规则手册。</p></div><div class="wp-tl-axis"><i>📐</i></div><div class="wp-tl-eu"><b>1769 年</b><span>瓦特改良蒸汽机</span></div></div>
<div class="wp-tl-row"><div class="wp-tl-card"><div class="wp-tl-when"><b>1773 年生</b><span>清</span></div><div class="wp-tl-t">任铁樵《滴天髓阐微》</div><p>给《滴天髓》作注，附 512 个命例，连自己的八字也写了进去。<a href="ditiansui/">本站已全文录入 →</a></p></div><div class="wp-tl-axis"><i>🔬</i></div><div class="wp-tl-eu"><b>1789 年</b><span>法国大革命</span></div></div>
<div class="wp-tl-row"><div class="wp-tl-card"><div class="wp-tl-when"><b>1935</b><span>民国</span></div><div class="wp-tl-t">韦千里《千里命稿》</div><p>近代执业者的命例集。<a href="qianli/">本站收录命盘数据与必要节选 →</a></p></div><div class="wp-tl-axis"><i>🗂️</i></div><div class="wp-tl-eu"><b>1936 年</b><span>图灵发表《论可计算数》</span></div></div>
</div>

<p class="wp-limit"><b>边界</b>　年代取通行说法。早期人物（尤其徐子平）的可靠资料很少，《滴天髓》原文的成书年代也有争议。欧洲一栏只为给个时间感，不表示两边有联系。这是一段书的历史，不是「它灵不灵」的证据。</p>

[八字简史 →](concepts/bazi.md)

</div>
<!-- timeline:end -->

<div class="wp-section" id="library" markdown>

<div class="wp-kicker">📚 06 · 书架 · LIBRARY</div>

## 一本一本地读

每部书包括原文、校勘和逐句注释。注释是这个网站的核心：每条都有固定编号，可以引用、检索，并保留修订历史。

<div class="wp-books">
<div class="wp-book"><h3><a href="ditiansui/">滴天髓</a></h3><div class="meta">子平命理 · 通神论 / 六亲论 · 作者与年代存疑</div><div class="bar"><i style="width:100%"></i></div><div class="stat">《阐微》63 篇全文 · 512 命例 · 144 篇复盘</div></div>
<div class="wp-book"><h3><a href="qianli/">千里命稿</a></h3><div class="meta">命例集 · 韦千里 · 1935 · 仍在版权期</div><div class="stat">第一集 101 造盘面 · 原文只作必要节选</div></div>
<div class="wp-book todo"><h3>……</h3><div class="meta">每部书共用概念页与注释体例</div></div>
</div>

[注释索引 →](notes.md) · [方法与边界 →](method.md)

</div>
