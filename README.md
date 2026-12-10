# Worlds & Patterns

古籍里的形式结构 · Formal structure in classical Chinese texts

网站：<https://sundekun.com>（中文）· <https://sundekun.com/en/>（English）

- **概念**：阴阳、八卦、五行、干支的形式结构，作为进入网站的入口。
- **书架**：一部部古籍的原文、校勘与逐句注释，从《滴天髓》开始。
- **注释**：作者的原创注释，有固定编号、引用格式与修订历史，汇总于注释索引。

## 目录

```
docs/                  网站内容（*.en.md 为英文版）
  concepts/            概念页
  ditiansui/           《滴天髓》
formal/                结构断言的机器验证（CI 中运行）
hooks/annotations.py   注释系统
```

## 本地预览

```bash
pip install -r requirements.txt
python formal/ganzhi.py && python formal/bagua.py
mkdocs serve
```

推送到 `main` 后，GitHub Actions 自动验证、构建并发布。

## 许可

原文属公有领域；注释等原创内容 © dekunsun，CC BY-NC-SA 4.0；`formal/` 中的代码可自由使用。
