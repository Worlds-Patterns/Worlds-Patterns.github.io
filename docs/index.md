---
title: 首页
hide:
  - navigation
  - toc
---

<div class="wp-hero-wrap" markdown>
<div class="wp-hero-grid" markdown>
<div class="wp-hero" markdown>

<div class="wp-kicker wp-hero-kicker"><span>结构 · 阅读 · 探索</span><a class="wp-hero-lang" href="en/">English →</a></div>

# Worlds & Patterns

<p class="wp-lead">我喜欢研究世界中的结构与规律，也对中国古代符号体系感兴趣。平时读命理古籍、自己看盘，记录对原文和命例的理解。</p>
<p class="wp-lead">这个网站从离散数学出发，重新理解阴阳、八卦、五行与干支的结构，同时收录我的古书批注、命例复盘和一些计算实验。</p>
<p class="wp-sub">纯属个人兴趣，可以给朋友和朋友的朋友看，不接单算命，不提供付费咨询。</p>

<div class="wp-ctas"><a class="wp-cta" href="#yinyang">📐 结构</a><a class="wp-cta ghost" href="#annotations">📖 阅读</a><a class="wp-cta ghost" href="#exploration">🧪 探索</a></div>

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

<div class="wp-kicker">🔢 01 · 结构 · 阴阳 Z₂</div>

## 阴阳：一个比特

<div class="wp-quote">易有太极，是生两仪，两仪生四象，四象生八卦。<small>《周易·系辞上》</small></div>

撇开宇宙论的包装，这句话描述的是逐位展开的过程：每「生」一次就多一位，1 位得 2 种状态，2 位得 4 种，3 位得 8 种，6 位得 64 种。

<div class="wp-formal">阳 = 1，阴 = 0
两仪 {0,1}¹ = 2 · 四象 {0,1}² = 4 · 八卦 {0,1}³ = 8 · 六十四卦 {0,1}⁶ = 64</div>

<p class="wp-limit"><b>结构与约定</b>　同构刻画的是符号如何逐位编码，具体的物象归属属于传统分类约定。</p>

[阴阳 →](concepts/yinyang.md)

</div>
<figure class="wp-fig"><div class="wp-bits" data-fig="bits"></div><figcaption>三层各自独立：点一爻，只把那一爻阴阳互换，下面随即写出现在是哪一个。卦由下往上读，阳爻（实线）记 1，阴爻（断线）记 0。</figcaption></figure>
</div>
</div>

<div class="wp-section" id="bagua" markdown>
<div class="wp-grid" data-fig-group markdown>
<div markdown>

<div class="wp-kicker">🧊 02 · 结构 · 八卦 {0,1}³</div>

## 八卦：三维布尔立方体

三爻各取阴阳，八卦恰好是立方体 Q₃ 的 8 个顶点。只改一爻，就是沿立方体走一条棱。

<div class="wp-formal">变一爻 = 汉明距离 1 = 立方体的一条棱
错卦 = 按位取反 x ↦ x ⊕ 111（对径点）
综卦 = 上下颠倒（位序反转）
先天八卦的四组对位，都是互为错卦</div>

<div class="wp-tri"><div class="wp-tri-lines" data-fig="tri-lines"></div><div class="wp-tri-info" data-fig="tri-info"></div></div>

<p class="wp-limit"><b>结构与约定</b>　邻接、错综与先天对位由布尔结构推出；八卦与方位、五行、人事的对应则属约定。</p>

[八卦 →](concepts/bagua.md)

</div>
<figure class="wp-fig"><svg data-fig="cube" viewBox="0 0 440 380"></svg><figcaption>当前卦为蓝色，它的错卦为橙色，虚线连接二者。顶点坐标为（初爻，二爻，三爻）。</figcaption></figure>
</div>
</div>

<div class="wp-section" id="wuxing" markdown>
<div class="wp-grid" markdown>
<div markdown>

<div class="wp-kicker">🔄 03 · 结构 · 五行 Z₅</div>

## 五行：五阶循环群上的两种平移

<div class="wp-quote">五行：一曰水，二曰火，三曰木，四曰金，五曰土。<small>《尚书·洪范》</small></div>

《洪范》只列出五行。相生、相克成体系的表述，要到战国至汉代的文献才出现。按相生次序编号（木火土金水 = 0…4），两种关系都是平移：

<div class="wp-formal">生：x ↦ x + 1 (mod 5)　外圈五边形
克：x ↦ x + 2 (mod 5)　内部五角星
任意两行之间，恰好是 同 / 生 / 克 / 被克 / 被生 之一</div>

<p class="wp-limit"><b>结构与约定</b>　五种关系由循环群上的差值决定；「木生火」及方位季节对应属于分类约定。</p>

[五行 →](concepts/wuxing.md) · 再乘上阴阳就是十天干：[干支 ↓](#ganzhi)

</div>
<figure class="wp-fig"><div data-fig="wx-table"></div><figcaption>五行两两之间的关系只取决于编号之差：同 +0、生 +1、克 +2、被克 +3、被生 +4。上方的图是同一张表的另一种画法。</figcaption></figure>
</div>
</div>

<div class="wp-section" id="ganzhi" markdown>
<div class="wp-grid" markdown>
<div markdown>

<div class="wp-kicker">🧮 04 · 结构 · 干支 Z₂ × Z₅</div>

## 干支：阴阳 × 五行

十天干就是阴阳和五行的组合：五行各分一阳一阴。把它看成 $\mathbb{Z}_2 \times \mathbb{Z}_5$，命理里的「十神」就只是两干之差。

<div class="wp-formal">天干 = 阴阳 × 五行 = Z₂ × Z₅
十神 = 五行差几步（5 种）× 阴阳同不同（2 种）= 10 种
六十甲子：阳干只配阳支，10 × 12 种组合中只出现 60 种</div>

<p class="wp-limit"><b>结构与约定</b>　十神差表与六十甲子子群由乘积结构给出；地支藏干、旺衰取用与吉凶轻重则进入具体命盘的判读。</p>

[🎮 第 3 关：一张表](play.md#lv-gods) · [🎮 第 4 关：六十配对](play.md#lv-jiazi) · [干支详解 →](concepts/ganzhi.md) · [看盘导览 →](concepts/kanpan.md)

</div>
<div class="wp-fig" data-fig="stems"></div>
</div>
</div>

<div class="wp-section" id="tujian" markdown>

<div class="wp-kicker">📇 05 · 结构 · 图鉴</div>

## 十个字，十种关系

结构讲完，再看传统给它们配的「画」：每个天干一张人物卡，每组十神一张关系卡；点进各自图鉴页可看完整拆解与讲解短视频。

[📇 十天干图鉴 →](jiangyi/tiangan.md) · [🧭 十神图鉴 →](jiangyi/shishen.md)

<div class="wp-note-box" markdown>

**📝 说明**　这里整理的是我看盘时的个人理解。各部古书都有自己的讲法；而且随着时代变化，同一个盘面也会有不同的体现——例如古代 50 岁才中进士的人，在当代基本上不会 50 岁去上学，更可能体现在 50 岁有了好运、赚了更多钱，或者其他地位提升。如果你有其他看法，欢迎[联系我讨论](about.md#contact)。

</div>

<!-- 讲义预览:zh -->

</div>

<div class="wp-section" id="bazi-calc" markdown>
<div class="wp-level wp-level-me" id="lv-me" markdown>
<div class="wp-level-head"><h2>🎂 先从你自己开始 · 生日变成八字</h2><span class="tag">历法换算 · 确定性</span></div>
<p class="goal">八字不是算出来的「结果」，而是把出生时刻换一种写法：年、月、日、时各写成一对干支。填一个生日，看看节气与干支一步步怎么换算。</p>
<div data-bazi></div>
</div>
</div>

<div class="wp-section" id="history" markdown>

<div class="wp-jr-head" markdown>
<div markdown>
<div class="wp-kicker">🕰️ 06 · 结构 · 来历</div>

## 从卦象到八字

</div>
<p class="wp-jr-lead">两个源头、一次合流，再到一部一部的书。每一站旁边标出欧洲同一时期的一件事，只为给个时间感。</p>
</div>

<!-- 来历 -->

<p class="wp-limit"><b>说明</b>　年代取通行说法，早期人物（尤其徐子平）与《滴天髓》原文的成书年代历来有争议；欧洲一栏仅作时间参照，不表示两地曾有交流。</p>

[八字简史 →](concepts/bazi.md)

</div>

<div class="wp-section" id="annotations" markdown>

<div class="wp-kicker">✍️ 07 · 阅读 · 我的批注</div>

## 我的古书批注

我平时自己也会算一些八字，所以把读古书与复盘命例时对原批的推敲、认同与不同看法直接记在书边，每条批注都保留固定编号与修订记录。

<div class="wp-subhead">⭐ 精选复盘</div>

<!-- 精选批注 -->

<div class="wp-subhead">⚖️ 对照命例 · 毫厘千里与大运顺逆</div>

<!-- 首页对照预览 -->

<div class="wp-dz-entry-strip"><b>全书 63 篇关联专题：</b><a href="ditiansui/duizhao/#self">一 · 任氏自造三联盘</a><a href="ditiansui/duizhao/#twins">二 · 现实同胞双生</a><a href="ditiansui/duizhao/#reused">三 · 一命重见与同盘异断</a><a href="ditiansui/duizhao/#hair">四 · 只换一字与同字换位</a><a href="ditiansui/duizhao/#dayun">五 · 命好不如运好</a><a href="ditiansui/duizhao/#implicit">六 · 跨篇暗合盘</a></div>

[进入「我的批注」专栏 →](notes.md) · [滴天髓命例复盘（144 篇） →](ditiansui/fupan/index.md) · [全书 63 篇关联与对照专题 →](ditiansui/duizhao.md)

</div>

<div class="wp-section" id="library" markdown>

<div class="wp-kicker">📚 08 · 阅读 · 古籍书架</div>

## 一本一本地读

每部书都分清原文、前人注与我的批注三层：原文照底本录入，不改字、不改意，与我自己的判断并列对照。

<div class="wp-books">
<div class="wp-book"><h3><a href="ditiansui/">滴天髓</a></h3><div class="meta">子平命理 · 通神论 / 六亲论 · 作者与年代存疑</div><div class="bar"><i style="width:100%"></i></div><div class="stat">《阐微》63 篇全文 · 512 命例 · 144 篇本人复盘</div></div>
<div class="wp-book"><h3><a href="qianli/">千里命稿</a></h3><div class="meta">命例集 · 韦千里 · 1935 · 仍在版权期</div><div class="stat">第一集 101 造盘面 · 原文只作必要节选</div></div>
<div class="wp-book todo"><h3>……</h3><div class="meta">每部书共用概念页与批注体例</div></div>
</div>

[书架总览 →](library.md) · [命例索引 →](charts.md)

</div>

<div class="wp-section" id="exploration" markdown>

<div class="wp-kicker">🧪 09 · 探索 · EXPLORATION</div>

## 重新表示、计算与实验

把离散结构、历法规则与古书论证写成可交互的工具、可复核的代码，以及面向 AI 的结构化知识实验。

<div class="wp-books">
<div class="wp-book"><h3><a href="play/">互动工具与排盘</a></h3><div class="meta">节气历法换算 · 四个离散结构关卡</div><div class="stat">输入出生时刻换算四柱，并通过四个小关卡动手推演布尔立方体、五阶循环群、十神差表与六十甲子。</div></div>
<div class="wp-book"><h3><a href="kb/">AI 结构化知识（试做）</a></h3><div class="meta">推理图拆解 · 程序逐条复核盘面事实</div><div class="stat">把《滴天髓》144 例原批与我的复盘拆成盘面陈述、判断、规则与补步，能计算的断言由程序自动核对。</div></div>
<div class="wp-book"><h3><a href="mingren/">名人命盘与形式化脚本</a></h3><div class="meta">史料分级盘库 · formal/ 自动校验</div><div class="stat">收集生辰出处可考的历史人物命盘；全站代数同构、节气历法与 613 造盘面均由 <a href="https://github.com/Worlds-Patterns/Worlds-Patterns.github.io/tree/main/formal">formal/</a> 脚本核验。</div></div>
</div>

</div>

<div class="wp-section" id="directions" markdown>

<div class="wp-kicker">🧭 全站导览 · SITE MAP</div>

<div class="wp-dirs">
<div class="wp-dir-card"><div class="wp-dir-tag">📐 Structure · 结构</div><div class="wp-dir-q">这些传统符号如何组织？</div><div class="wp-dir-scope">阴阳、八卦、五行、干支、八字</div><div class="wp-dir-links"><a href="concepts/yinyang/">阴阳 Z₂</a> <a href="concepts/bagua/">八卦 {0,1}³</a> <a href="concepts/wuxing/">五行 Z₅</a> <a href="concepts/ganzhi/">干支 Z₂×Z₅</a> <a href="jiangyi/">基础讲义</a> <a href="concepts/kanpan/">看盘导览</a></div></div>
<div class="wp-dir-card"><div class="wp-dir-tag">📖 Reading · 阅读</div><div class="wp-dir-q">古人如何理解和使用这套系统？</div><div class="wp-dir-scope">古籍整理、原文旁注、历史命例复盘</div><div class="wp-dir-links"><a href="notes/">我的批注</a> <a href="ditiansui/">滴天髓</a> <a href="ditiansui/fupan/">命例复盘</a> <a href="qianli/">千里命稿</a> <a href="charts/">613 造总汇</a></div></div>
<div class="wp-dir-card"><div class="wp-dir-tag">🧪 Exploration · 探索</div><div class="wp-dir-q">这些知识可以怎样被重新表示、计算和研究？</div><div class="wp-dir-scope">互动工具、数学形式化、AI 结构化知识实验</div><div class="wp-dir-links"><a href="play/">互动工具</a> <a href="kb/">AI 结构化知识</a> <a href="mingren/">名人命盘</a> <a href="https://github.com/Worlds-Patterns/Worlds-Patterns.github.io/tree/main/formal">formal/</a></div></div>
</div>

[关于 →](about.md) · [方法与边界 →](method.md)

</div>
