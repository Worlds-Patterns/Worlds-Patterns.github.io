# 方法与边界

整理古籍和写批注时，我按下面四层把不同性质的内容拆开，互不混写：

## 四个层次

| 层次 | 问题 | 做法 | 产出 |
|---|---|---|---|
| 文献 | 原文是什么？ | 照底本逐字录入、校勘异文 | 各书原文与校勘记 |
| 结构 | 符号体系满足什么代数规律？ | 离散数学刻画 + 代码验证 | [概念](concepts/index.md)、`formal/` |
| 规则 | 传统典籍怎样看盘推理？ | 梳理条件与例外，并列各家异说 | [看盘导览](concepts/kanpan.md)、各书注文 |
| 批注 | 我自己怎么看这段话或这造盘？ | 署名批注与复盘，带永久编号、日期与修订史 | [我的批注](notes.md) |

## 四类内容的独立保存

为防止古籍文献、个人批注、AI 辅助草稿与结构化数据混杂，仓库把四类内容物理隔离、各自独立保存：

| 内容 | 性质 | 存放位置 | 原则 |
|---|---|---|---|
| **原文** | 历史文献证据 | `docs/<书>/` | 按底本逐字照录；旁注挂载与 AI 规则提取绝不修改原始文件 |
| **我的批注** | 个人理解与判断 | `annotations/<书>.md` 与 [白名单](https://github.com/Worlds-Patterns/Worlds-Patterns.github.io/blob/main/annotations/verified_reviews.yml) 确认复盘 | 自然写作、显式永久编号；可选元数据只作辅助索引 |
| **补编草稿** | AI 或辅助整理的待审内容 | 须显式标 `来源: 补编` | 不写入 `annotations/`，不进入[我的批注](notes.md)与首页精选 |
| **结构化知识** | 带来源的机器可读知识 | `data/kb/` 与构建生成的 `assets/data/annotations.json` | 仅从既有材料抽取与复核，不自动晋升为本人批注 |

## 体例与边界

- **底本与引文**：古籍原文照底本录入，保留原字形与句读；引用均注明版本与页码。前人注文（原注、任铁樵等）按原书次序照录，与我自己的批注明确分开。
- **区分结构与约定**：能由离散数学刻画的有限组合结构，放在 `formal/` 目录里在每次构建时运行校验（代码检验的是有限代数与组合关系，不代替历史来源或文化解释）。这条规矩已经帮我抓出过一次错：初稿写过「天干五合每对中，后一干是前一干的正财」，脚本一跑立刻发现乙庚、丁壬两对不成立；改写成「每对中阴干是阳干的正财」后才全部通过。除此之外的五行取象、地支藏干、旺衰轻重与吉凶判断，都属于传统约定或实战权衡，不在代数结构之内。
- **独立批注与分歧并陈**：我写的随文批注和命例判断放在独立 `annotations/` 批注文件或确认复盘页里，标明我的看法与原书是同是异；古书各家之间、或者我与古书之间的分歧都如实保留，不强行调和。

## 术语翻译原则：保留术语，翻译推理

英文版遵循 **Preserve the terminology. Translate the reasoning.**（保留术语，翻译推理）：保留真正承载中文体系概念边界的专名，用自然地道的美式英语讲清结构、关系与论证过程，用精确数学表达式刻画可形式化部分。所有术语、声调拼音、近似美式注音 `[...]`、结构坐标与历史旧译别名均维护在仓库 `data/terminology.yaml`（详见[术语与注音](concepts/glossary.md)）。

为防止过度音译增加英语阅读负担，英文正文的术语按三层 **Pinyin Budget** 节制使用，同时依写作语境区分五个语言层：

| 层级 | 策略 | 示例 | 说明 |
|---|---|---|---|
| **Tier 1 · 核心专名** | 保留拼音（符号实体附汉字） | `Wuxing`、`Bagua`、`Ganzhi`、`Bazi`、`Mu 木..Shui 水`、`Jia 甲..Gui 癸`、`Guansha`、`Yongshen`、`Tiaohou`、`Dayun` | 留住体系自身概念；十神总称写作 **the ten roles**，单神食神记作 `Shishen 食神` |
| **Tier 2 · 有清晰英文对等语** | 自然英文为主，仅首见附拼音 | **Yin and Yang**、`Heavenly Stems`、`Earthly Branches`、`day stem`、`hidden stems`、`rooted`、`month branch`、`complement`、`reversal` | 不在英文句子里反复堆砌 `Rizhu`、`Tonggen`、`Yueling` 等拼音，减轻阅读负担 |
| **Tier 3 · 结构运算与常规描写** | 直接用自然美式英语＋数学符号 | `generates (+1)`、`controls (+2)`、`six clashes`、`seasonal conditions` | 关系算子与常见推理描写用流畅英文写出 |

- **五个语言层分工**：① **古籍引文**保留原意象（如《说卦》`heaven, earth, mountain, lake`）；② **结构解释**用自然现代美式英语；③ **数学形式化**用准确数学语言（如 $x \mapsto 1 - x$ 称 *Boolean negation / bit complement*）；④ **个人批注**保持第一人称；⑤ **机器可读知识**保持稳定 ID、来源与版本。
- **开放定义与自然词保护**：`Yongshen`、`Gongshen`、`Xishen`、`Jishen`、`Tiaohou`（*seasonal adjustment*）、`Lu 禄`、`Yangren`、`Dayun`、`Liunian`、`Geju` 保留跨流派定义开放性；停用 *Eating God / Seven Killings / Useful God / luck period* 等旧式套译作为正式术语，但不禁止在引文、比喻或自然语境中正常使用小写 `wood`、`fire`、`earth`、`metal`、`water`、`officer`、`god`。
- **气 / 命**：`qi`（不译作 *energy*，以免暗示物理量）；`ming` / allotted fate（照实翻译）。


