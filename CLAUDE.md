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
- 仍受版权保护的书（如韦千里著作，2038 年前）：以作者原创注释为主要发表内容；原著只录盘面数据和必要节选（标 `原文: 摘录`），并用 `扫描:` 字段链接原书扫描。不公开全文。
- 结构性断言必须在 `formal/` 中有对应检查，提交前运行：
  `python formal/ganzhi.py && python formal/bagua.py && python formal/charts.py && mkdocs build --strict`
- 视觉：清新白蓝色调（强调色 #315efb、Inter 字体、灰色导航、等宽大写小标签、浅灰分段控件）；可以用 emoji；不用祥云、星空、太极图、金色或神秘主义插画。暂不链接 ai4s.fyi。
- 内容立场：转述古籍的宇宙论主张而不认可；不主张任何预测效力（见 `docs/method.md`）。
