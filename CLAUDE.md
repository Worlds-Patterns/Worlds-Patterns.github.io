# CLAUDE.md

## Git 提交约定

- 提交作者：`dekunsun <196768424+dekunsun@users.noreply.github.com>`。提交前确认：
  `git config user.name "dekunsun" && git config user.email "196768424+dekunsun@users.noreply.github.com"`
- 提交信息末尾**不加** `Co-Authored-By`、`Claude-Session` 或任何其他附加行。
- 推送到 `main` 即自动构建并发布到 https://sundekun.com 。

## 站点

- MkDocs Material + mkdocs-static-i18n，中文为默认语言，英文页为同名 `.en.md`。
- 全站内容按三个相互关联的方向组织：Structure · 结构（阴阳、八卦、五行、干支、八字）、Reading · 阅读（古籍整理、原文旁注、历史命例复盘）、Exploration · 探索（互动工具、数学形式化、AI 结构化知识实验）。
- 注释语法与编号规则见 `docs/guide/index.md`；注释系统在 `hooks/annotations.py`。严格分四类独立保存：**原文**（`docs/<书>/`，永不被批注或规则改动）、**我的批注**（`annotations/<书>.md` 与 `annotations/verified_reviews.yml` 确认复盘）、**补编草稿**（须显式标 `来源: 补编`，禁止放进 `annotations/`）、**结构化知识**（`data/kb/` 与构建输出 `assets/data/annotations.json`）。
- 无论是行内 `::: 注 …` 还是 `annotations/*.md`，每条批注都必须写明**显式永久编号**（不得按出现顺序自动编排序号），已发布的注释编号不可更改；修改正文、调整章节顺序或增加英文译文不得改变既有 URL 锚点。同语种重复编号、孤立英文 ID、无效原文定位以及未声明来源的行内注释都会直接阻断构建。
- `annotations/*.md` 支持 `类型 / 日期 / 概念 / 相关命例 / 结构标签 / 格局 / 用神 / 与书 / 篇` 等可选字段，标题后可空一行再写字段；自然写作为先，不强制填写元数据。
- 注释（`::: 注 …` 与 `annotations/*.md`）是我的原创内容，是本站的核心资产：不要代笔撰写或改写批注正文，除非我明确要求；示例注释须标 `状态: 示例`。
- 书的原文照底本逐字录入，不改字、不改意；书与书之间的冲突照样保留。不写不署名的「字词」「释义」。
- 命例（`::: 命例 …`）照录原书盘面；`格局`、`用神` 只填书中明说的，用书的原话，不替书归类。
- 跨书归类（`docs/charts.md`）只按我批注里的 `格局 / 用神` 分组；各书格局体系不同，书中说法只作参考显示，不参与分组。
- 随文与命例自由批注（`·a`、`·b` 等，长短不拘）与独立页面的六段式命例复盘（`类型: 复盘`，`·r`）并存；仅 `annotations/verified_reviews.yml` 明确登记或显式标 `来源: 本人` / 写入 `annotations/` 的条目属于本人批注；标 `来源: 补编` 的待审草稿不进入「我的批注」主索引（`docs/notes.md`）与首页精选。
- 照录繁体底本的页面在页首写 `底本: 繁体`：源文件只存底本原文（繁体、底本句读、`<!-- p:卷一·六 -->` 页码标记），简体阅读文本由 `hooks/t2s.py` 在构建时生成，不要手工写简体版。改字只能依据扫描件，并在提交说明里写明页码。
- 《滴天髓阐微》：章节页在 `docs/ditiansui/tongshen/NN-拼音.md`，命例编号 `DTS·章·序`（与我复盘的编号一致）；复盘一例一页，在 `docs/ditiansui/fupan/章-序.md`，用 `<!-- 命例卡:ID -->` 引盘面，注释编号 `DTS·章·序·r`，`题:` 字段写复盘标题。复盘正文保留我本人的八字判断、取用观点与论证脉络；文风保持平实直白，直接讲清干支生克、旺衰与情理，不硬套计算机/运维/物理等跨界科技术语故弄玄虚。
- 仍受版权保护的书（如韦千里著作，2038 年前）：以我自己的原创批注为主要发表内容；原著只录盘面数据和必要节选（标 `原文: 摘录`），并用 `扫描:` 字段链接原书扫描。不公开全文。
- 首页「来历」时间线的内容在 `data/journey.yml`（中英文都在里面），由 `hooks/journey.py` 渲染到 `<!-- 来历 -->`。加一部书就加一条；加一个书系（如本草）就在 `tracks` 里加一项，页面会自动出现筛选按钮。书影用真书：条目里写 `image:`（放 `docs/assets/books/`）、`image_note`（中英说明）、`image_license`（来源与授权，必填，缺了构建报错）、`image_src`（来源页链接），时间线下方的「书影来源」由这些字段自动生成；图片须公版或有授权，仍在版权期的书（如《千里命稿》）不写 `image`，用 CSS 画的线装书封面。卡片的交错排布和河道在 `docs/assets/js/journey.js`。
- 结构性断言与批注不变量必须在 `formal/` 中有对应检查，提交前运行：
  `python formal/ganzhi.py && python formal/bagua.py && python formal/charts.py && python formal/annotations_check.py && python formal/terminology_check.py && mkdocs build --strict`
  （其中 `formal/` 脚本检验的是有限组合结构、术语规则与底本不变量，不代替历史考证或文化解释。）
- 首页与互动页的「生日 → 八字」换算在 `docs/assets/js/bazi.js`（纯历法，页面上写明了约定与误差）；改动后运行 `node formal/bazi_calendar.test.js`。它只做历法换算与干支/十神标注，不给用户八字匹配或展示书里同格古例（单凭日干月支无法类比，且避免读者对号入座），也不加任何吉凶解读。
- 视觉：清新白蓝色调（强调色 #315efb、Inter 字体、灰色导航、等宽大写小标签、浅灰分段控件）；可以用 emoji；不用祥云、星空、太极图、金色或神秘主义插画。个人署名区与关于页保留到 ai4s.fyi 的低调链接。
- 叙述与立场：全站用第一人称（「我 / I」）；纯属个人兴趣，可以给朋友和朋友的朋友看，不接单算命，不提供付费咨询；不写说教式或引用占星实验之类的防御性免责声明，也不写口号式理念标语，只平实区分哪些由代数结构推出、哪些属于传统分类约定（见 `docs/method.md` 与 `docs/about.md`）。

## 英文术语与翻译规范（Preserve the terminology. Translate the reasoning.）

- **唯一权威数据源**：`data/terminology.yaml`（构建时经 `hooks/terminology.py` 生成术语表、悬浮提示并导出 `assets/data/terminology.json`）。所有词条按语义 ID（如 `stem.wu` vs `branch.wu`、`branch.yin` vs `polarity.yin`、`role.shishen` vs `system.ten_roles`）唯一标识；极性在底层区分 `polarity: yang/yin`、`line_bit: 1/0` 与 `index_parity: 0/1`。前端不显示声调，但底层 `pinyin_tones` 完整保留带声调拼音，历史旧译名保留在 `legacy_aliases` 中供检索与 AI 对齐使用，不在全站正文中再作正式术语使用。
- **Pinyin Budget（避免过度音译，分三级控制英文负担）**：
  1. **Tier 1 · 核心专名（必须保留拼音）**：`Wuxing`、`Bagua`、`Ganzhi`、`Bazi`、`Mu 木..Shui 水`、`Jia 甲..Gui 癸`、`Zi 子..Hai 亥`、`Qian 乾..Kun 坤`、`Bijie/Shishang/Caixing/Guansha/Yinxiao`、`Bijian..Zhengyin`（单神食神记作 `Shishen 食神`，十神总称写作 `the ten roles`）、`Yongshen`、`Gongshen`、`Xishen`、`Jishen`、`Xianshen`、`Tiaohou`、`Tongguan`、`Lu 禄`、`Yangren`、`Dayun`、`Liunian`、`qi`。
  2. **Tier 2 · 有清晰标准英文者（以自然英文为主，仅首见附拼音+汉字）**：**Yin and Yang**（`阴阳`）、**Heavenly Stems / stems**（`Tiangan 天干`）、**Earthly Branches / branches**（`Dizhi 地支`）、**day stem / day master**（`Rizhu 日主`）、**hidden stems**（`Canggan 藏干`）、**rooted / rooting**（`Tonggen 通根`）、**manifest / appears in the stems**（`Tougan 透干`）、**month branch**（`Yueling 月令`）、**complement**（`Cuogua 错卦`）、**reversal**（`Zonggua 综卦`）、**chart configuration / pattern**（`Geju 格局`）、**following / transformation configuration**（`Congge 从格`, `Huage 化格`, `Zhuanwang 专旺`）、**storage branch**（`ku 库`）、**how the chart works**（`Zuogong 做功`）。不在行文中反复堆叠 `Rizhu 日主`、`Tonggen 通根`、`Yueling 月令` 等拼音。
  3. **Tier 3 · 普通描述与结构运算（直接使用自然美式英语 + 数学符号）**：`generates (+1)`、`controls (+2)`、`six clashes`、`six combinations`、`six harms`、`triads`、`directional sets`、`punishments`、`seasonal conditions`、`relative strength`。拼写统一采用美式英语（`labeled`, `neighbors`, `behavior`, `favorable`, `judgment`, `color`, `defense`, `center`, `vaporize`, `realize`）。
- **五个语言层级（按内容语境选用，不机械一刀切）**：
  1. **Classical quotation 原典引文**：尽量保留原文意象与历史语境（如《说卦传》使用 `heaven, earth, mountain, lake, water, fire`，《洪范》使用 `water, fire, wood, metal, earth`）。
  2. **Structural explanation 结构解释**：自然、地道的现代美式英语，不夹杂生硬的拼音拼接。
  3. **Mathematical formalization 数学形式化**：精确数学术语（如称 $x \mapsto 1-x$ 为 **Boolean negation / bit complement**，而非 $\mathbb{Z}_2$ 加法逆元）。
  4. **My annotation 我的批注**：保留第一人称与个人分析风格。
  5. **Machine-readable knowledge 机器知识**：`data/terminology.yaml`、`data/kb/` 等中的稳定 ID、结构定义、来源与版本。
- **注音标注约定**：方括号 `[...]` 为**近似美式英语拼读注音（approximate pronunciation）**，不用「校准注音」类工程师口吻。
- **开放定义原则**：`Yongshen 用神`、`Gongshen 功神`、`Xishen 喜神`、`Jishen 忌神`、`Tiaohou 调候`（*Seasonal adjustment*）、`Lu 禄`（依传统十二长生对应）、`Yangren 羊刃`（依文献查表）、`Dayun 大运`（*Ten-year cycle / Dayun*）、`Liunian 流年`（*Annual cycle / Liunian*）与 `Geju 格局` 不收窄成单一排他词典释义；复盘中如「枢纽 / control node」属具体命例的结构解读。
- **自然词保护**：禁用旧式神鬼/官职套译（*Eating God, Hurting Officer, Rob Wealth, Seven Killings, Direct/Indirect Officer, Direct/Indirect Seal, Yang Blade, Ten Gods, Useful God*），但不禁止在历史引言、比喻或普通语境中正常使用 `wood / fire / metal / water / officer / god` 等小写英文普通词汇。
- **英文页面去繁就简与精华先行**：`.en.md` 源文件继续保留 `Wu 戊` / `Wu 午`、`Yin 寅` / `yin 阴` 等消歧汉字供词条链接和 `terminology_check.py` 校验，但构建渲染面向英语读者的页面（`/en/` 顶栏日期、卡片、正文与标题）时由 `hooks/terminology.py` / `bazi.js` 剥离随文汉字，仅在四柱盘格（配拼音标注重音）、基础图鉴卡、`Glossary` 术语表、`Original Chinese text` 折叠块及悬浮释义框中保留汉字；英文命例解析页顶部先呈现 30 秒可读的 `⚡ In Brief` 结构看点摘要卡，文言原文与完整六段逐运技术推演默认折叠收起、可一键展开。

