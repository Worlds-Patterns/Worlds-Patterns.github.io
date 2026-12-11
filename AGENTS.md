<!-- Antigravity Remote Agents Project: Worlds & Patterns -->
> **云端环境挂载说明（Remote Agents `/home/antigravity/upload`）**：
> - 本项目已关联 3 个 GitHub 仓库：`Worlds-Patterns/Worlds-Patterns.github.io`（主站）、`Worlds-Patterns/ditiansui`（滴天髓）、`Worlds-Patterns/qianli-minggao-text`（千里命稿）。
> - 此前本地会话完成的全部成果已打包上传至云端环境的 **`/home/antigravity/upload/`** 目录（含 `AGENTS.md`、`WORLDS_AND_PATTERNS_对话完整历史导出.md` 及 `Worlds_Patterns_Assets_Bundle.zip`）。首次进入云端会话时，可直接解压 `/home/antigravity/upload/Worlds_Patterns_Assets_Bundle.zip` 并按需同步到对应 GitHub 仓库（亦可将本 `AGENTS.md` 提交至主仓库根目录以便每次自动加载）。

# Worlds & Patterns (`sundekun.com`) · 项目全景记忆与交接总纲（`AGENTS.md` / `CLAUDE.md`）

> **用途**：将本文件（或连同同目录下的 `WORLDS_AND_PATTERNS_对话完整历史导出.md`）放入 `worlds&patterns` 项目工作区根目录（可复制命名为 `AGENTS.md` 或 `CLAUDE.md`），或上传至 Claude / ChatGPT Project 知识库，任何新开启的对话都会自动继承此前全部设计共识、校勘成果与文件资产路径。

---

## 一、项目定位与核心审美原则

1. **站点名称与线上地址**：**Worlds & Patterns**（[https://sundekun.com/](https://sundekun.com/)）
2. **核心理念**：
   - 以离散数学与形式结构作为中国古典知识体系的清爽入口：阴阳（`Z₂` 一个比特）→ 八卦（`{0,1}³` 三维布尔立方体，变一爻=汉明距离 1，错卦=按位取反）→ 五行（`Z₅` 五阶循环群：生克双有向环）→ 天干地支与十神（`Z₂×Z₅`, `Z₁₂` 与 `D₁₂` 二面体群对称，含 `六害 = 7 - x (mod 12)` 反射定理）。
   - **真正的核心资产**：逐部接入核校后的历代古籍全本原文，以及**作者原创的逐章导读与逐例六段式深度批注**。
   - **诚实标清认识论边界（`Type A / B / C / D` 四分法）**：区分严格数学同构（Type A）、传统人工映射约定（Type B）、可被推翻的非单调条件规则（Type C，如《滴天髓》对俗论的冲突消解）与关于现实人生的经验主张（Type D，不做宿命论预测宣称）。
3. **视觉与文风铁律**：
   - **清爽现代交互实验室 + 人文藏书馆质感**：浅色 `#ffffff`/`#F8FAFC`、深色 `#0d1726`、强调靛蓝 `#315efb`/`#7b97ff` + 五行清爽明快色（木 `#10B981`、火 `#F43F5E`、土 `#D97706`、金 `#EAB308`、水 `#0EA5E9`）。
   - **严禁俗套玄学视觉**：不使用祥云、星空、金色旋转太极图、泛黄仿古宣纸背景；同时也不要在页面文案里生硬标榜“我们拒绝玄学”——直接用干净克制的内容本身说话。
   - **英文表达自然地道**：面向英语母语研究者（如美国 AI / CS 研究者），避免生硬中式直译；天干地支拼音附美式直观发音提示，并配备生日快速排盘/生肖干支体验框。

---

## 二、品牌标志系统（大树 + 高台圆形花坛 + 绕圈行走小男孩）

采用经典出版级**「同一构图、三级响应式标志（Responsive Brand System）」**，所有透明底文件位于 `/Users/xtc/.gemini/antigravity/scratch/ditiansui_chanwei_notes/site_spec/logos/`：

1. **首页 Hero / 关于页 / 书籍扉页藏书票（`140px–220px`）**：`hero-oak-boy-transparent.png`（原画精抠全透明底，保留阳光老树皮、两层浅石圆花坛、绣球花丛与右侧低头迈步的 3–4 岁小男孩）。
2. **全站顶部 `64px` 导航栏（`40px` 高度）**：`logo-camphor-boy-emblem-128.png` / `256.png`（同构图版画净色提纯透明版，合并碎叶噪点，小尺寸清晰利落）。
3. **浏览器标签页（`16px` Favicon）**：`favicon-oak.svg`（同色系光学简化矢量图标）。
4. **接入代码与说明**：`site_spec/logos/SUNDEKUN_LOGO_INTEGRATION.md`。

---

## 三、已完成古籍全本、复盘与基础讲义资产清单

所有数据与成品文档均存放在 `/Users/xtc/.gemini/antigravity/scratch/ditiansui_chanwei_notes/`：

### 1. 第一部书：《滴天髓阐微》（清道光十三年 1833 任铁樵本 · 全 63 篇 · 513 原例 + 1 现代实盘 = 514 例 100% 完备）
- **统一六段式复盘规范**：
  `### 滴天髓经典案例复盘录：xxxxx造`
  `1. 原批判断逻辑：` / `2. 八字原局核心做功方式` / `3. 功用神判断` / `4. 各步大运喜忌判断` / `5. 总体八字评价` / `6. 特别标出`（重点标注独立判断、与任氏商榷处、双生盘一字之差或跨篇同盘异断）。
- **来源严格区分，作者原稿零改动**：
  - **作者原有 145 篇批注**（144 古例 + `EX-01` 2022 壬寅年戊土现代男命）：100% 原貌保留，JSON 中标记 `"commentaryAuthor": "user"`，独立备份于 `滴天髓阐微_145例六段式批注完整合集.{md,docx}`、`formatted_commentaries/` 及 `site_spec/content_pack/ditiansui_full_book_63ch_145backup.json`。
  - **补编 369 篇同格式独立深度复盘**（逾 67 万字，单篇均长 1,825 字，校复《合局》篇 53-05/06 排盘窜行及 20 余处五虎遁/五鼠遁干支大运讹误）：JSON 中标记 `"commentaryAuthor": "ai_supplement"`。
- **主交付文件**：
  - 全本合编：`滴天髓阐微_全书63篇514例原著与全本复盘合编.{md,docx}`
  - 369 例补编专集：`滴天髓阐微_补编369例六段式复盘合集.{md,docx}`
  - 64 卷分章 Markdown：`full_514_commentaries/` + 全局索引 `00_全书514例总目录与命例全局索引.md`
  - 网站全量结构化数据包：`site_spec/content_pack/ditiansui_full_book_63ch.json`

### 2. 第二部书：《千里命稿（第一集）》（民国二十四年 1935 年 6 月上海韦氏命苑铅印初版）
- **版本价值**：章太炎题签、韦千里自序，完整录校初版全部 **101 则民国真实人物主命例**（含起运岁数，涵盖蒋介石、章太炎、杜月笙、梅兰芳、顾维钧、阮玲玉、英皇乔治五世、韦千里自造等，保存了后世通行本删去的约 80 则史料实盘）+ **22 则文中附论对照八字** + 69 条铅字排印校勘记 + 书末《命学讲义》润例牌记。
- **主交付文件**：
  - `千里命稿_1935初版全本原著与校勘底本.{md,docx}`
  - 分卷目录：`qianli_1935_chapters/`
  - 网站结构化数据包：`site_spec/content_pack/qianli_minggao_1935_full.json`

### 3. 基础入门精讲讲义（已精简去口水话、移除课后思考题与复杂生僻八字，做成交互图鉴）
- `基础讲义_01_十天干精讲.md`（十天干五行阴阳、四时方位性情、十干类象、甲乙木死活特点）
- `基础讲义_02_十神精讲.md`（五组十神推导表、功神 vs 用神做功体系、各十神生克心性）
- `00a_五行生克与十神底层物理导论.md` & `00a_Five_Phases_Systems_Logic_Guide_EN.md`

### 4. 网站交互改造样板与前端规范（`site_spec/`）
- `WEBSITE_ARCHITECTURE_FOR_CLAUDE.md` & `site_spec/01_DESIGN_SYSTEM_AND_LAYOUTS.md`
- `site_spec/02_MASTER_VISUAL_REFERENCE.html`（全站单页导论 + 双书阅读器 + 10×12 跨书星宿索引总参考）
- `site_spec/04_BOOK_CARDS_HUB_MOCKUP.html`（解决 `/ditiansui/fupan/` 纯文字长表格丑乱问题的「三层渐进卡片汇总台 + 原地展开/一键全展 + 右侧对读抽屉」样板）
- `site_spec/05_STEMS_AND_TENGODS_GUIDE_MOCKUP.html`（《十天干精讲》与《十神精讲》交互阅读样板：日干十神实时高亮转换器 + 十干名片库）
- `site_spec/06_TREE_LOGO_PICKER_PREVIEW.html`（Logo 顶栏深浅色预览器）
