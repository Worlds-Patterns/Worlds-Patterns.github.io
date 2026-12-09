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
- 结构性断言必须在 `formal/` 中有对应检查，提交前运行：
  `python formal/ganzhi.py && python formal/bagua.py && mkdocs build --strict`
- 视觉：清新白蓝色调，与姊妹站 ai4s.fyi 保持一致（强调色 #315efb、Inter 字体、灰色导航、等宽大写小标签、浅灰分段控件）；可以用 emoji；不用祥云、星空、太极图、金色或神秘主义插画。两站互相链接。
- 内容立场：转述古籍的宇宙论主张而不认可；不主张任何预测效力（见 `docs/method.md`）。
