# CLAUDE.md

## Git 提交约定

- 提交作者：`dekunsun <196768424+dekunsun@users.noreply.github.com>`。提交前确认：
  `git config user.name "dekunsun" && git config user.email "196768424+dekunsun@users.noreply.github.com"`
- 提交信息末尾**不加** `Co-Authored-By`、`Claude-Session` 或任何其他附加行。
- 推送到 `main` 即自动构建并发布到 https://sundekun.com 。

## 站点

- MkDocs Material + mkdocs-static-i18n，中文为默认语言，英文页为同名 `.en.md`。
- 注释语法与编号规则见 `docs/guide/index.md`；注释系统在 `hooks/annotations.py`。
- 注释（`::: 注 …`）是作者的原创内容，是本站的核心资产：不要替作者撰写或改写注释正文，除非作者明确要求；示例注释须标 `状态: 示例`。
- 已发布的注释编号不可更改。
- 书的原文照底本逐字录入，不改字、不改意；书与书之间的冲突照样保留。不写不署名的「字词」「释义」。
- 命例（`::: 命例 …`）照录原书盘面；`格局`、`用神` 只填书中明说的，用书的原话，不替书归类。
- 跨书归类（`docs/charts.md`）只按作者批注里的 `格局 / 用神` 分组；各书格局体系不同，书中说法只作参考显示，不参与分组。
- 作者的命例分析用 `类型: 复盘` 六段式（原批判断逻辑 / 八字原局核心做功方式 / 功用神判断 / 各步大运喜忌判断 / 总体八字评价 / 特别标出）。
- 照录繁体底本的页面在页首写 `底本: 繁体`：源文件只存底本原文（繁体、底本句读、`<!-- p:卷一·六 -->` 页码标记），简体阅读文本由 `hooks/t2s.py` 在构建时生成，不要手工写简体版。改字只能依据扫描件，并在提交说明里写明页码。
- 《滴天髓阐微》：章节页在 `docs/ditiansui/tongshen/NN-拼音.md`，命例编号 `DTS·章·序`（与作者复盘的编号一致）；复盘一例一页，在 `docs/ditiansui/fupan/章-序.md`，用 `<!-- 命例卡:ID -->` 引盘面，注释编号 `DTS·章·序·r`，`题:` 字段写复盘标题。复盘正文是作者原话，不改写。
- 暂据维基文库录入的书（周易、易传、阴阳五行文献、李虚中命书、珞琭子赋注、三命通会）：页首写明维基文库页面与修订号；照录稿本，不加标点、不改字，与扫描对校后才改字。《渊海子平》现为无底本的工作本，《子平真诠》原文待录，都待据扫描重录。
- 仍受版权保护的书（如韦千里著作，2038 年前）：以作者原创注释为主要发表内容；原著只录盘面数据和必要节选（标 `原文: 摘录`），并用 `扫描:` 字段链接原书扫描。不公开全文。
- 首页「来历」时间线的内容在 `data/journey.yml`（中英文都在里面），由 `hooks/journey.py` 渲染到 `<!-- 来历 -->`。加一部书就加一条；加一个书系（如本草）就在 `tracks` 里加一项，页面会自动出现筛选按钮。书影用真书：条目里写 `image:`（放 `docs/assets/books/`）、`image_note`（中英说明）、`image_license`（来源与授权，必填，缺了构建报错）、`image_src`（来源页链接），时间线下方的「书影来源」由这些字段自动生成；图片须公版或有授权，仍在版权期的书（如《千里命稿》）不写 `image`，用 CSS 画的线装书封面。卡片的交错排布和河道在 `docs/assets/js/journey.js`。
- 结构性断言必须在 `formal/` 中有对应检查，提交前运行：
  `python formal/ganzhi.py && python formal/bagua.py && python formal/charts.py && python formal/zhouyi.py && mkdocs build --strict`
- 互动页的「生日 → 四柱」换算在 `docs/assets/js/bazi.js`（纯历法，页面上写明了约定与误差）；改动后运行 `node formal/bazi_calendar.test.js`。它只换算并指到同格命例，不加任何解读。
- 视觉：清新白蓝色调（强调色 #315efb、Inter 字体、灰色导航、等宽大写小标签、浅灰分段控件）；可以用 emoji；不用祥云、星空、太极图、金色或神秘主义插画。暂不链接 ai4s.fyi。
- 内容立场：转述古籍的宇宙论主张而不认可；不主张任何预测效力（见 `docs/method.md`）。
