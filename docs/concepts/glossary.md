# 术语与注音

全站英文版遵循同一条翻译原则：**保留术语，翻译推理（Preserve the terminology. Translate the reasoning.）**。就像英文围棋界沿用 *ko*、*sente*、*tesuji* 一样，把真正承载体系边界的概念留给中文原名，用自然地道的美式英语讲清结构、关系与论证过程，同时避免过度音译增加阅读负担：

1. **符号实体（Symbolic entities）**：采用**拼音＋汉字**（如 `Mu 木`、`Wu 戊`、`Wu 午`、`Yin 寅`），既避免意译成物质元素带来的误解，也消除无声调拼音的同音歧义。
2. **领域概念与分级预算（Pinyin Budget）**：`Guansha`、`Yongshen`、`Tiaohou`、`Dayun` 等核心概念保留拼音并附**近似美式拼读** `[...]`；已有清晰标准英文对等语的概念（如 *Yin and Yang*、*Heavenly Stems*、*Earthly Branches*、*day stem*、*hidden stems*、*complement*、*reversal*）首见附注后即用自然英文叙述。总称「十神」英文写作 **the ten roles**，单神「食神」保留 **`Shishen 食神`**。
3. **结构运算（Structural operations）**：直接使用**自然英文动词＋数学表达式**（如 `generates (+1)`、`controls (+2)`、`clash (+6)`）。

<!-- 术语表 -->

## 技术说明 {#technical-reference}

为方便跨文献检索与未来 AI 结构化知识提取，全站术语以仓库 [`data/terminology.yaml`](https://github.com/Worlds-Patterns/Worlds-Patterns.github.io/blob/main/data/terminology.yaml) 作为唯一数据源，并在构建时导出为 `assets/data/terminology.json`：

- **语义 ID 消歧**：按唯一语义 ID 区分同音词（如 `stem.wu` 戊 vs `branch.wu` 午、`branch.yin` 寅 vs `polarity.yin` 阴、`system.ten_roles` 十神总称 vs `role.shishen` 食神单神）。
- **显式极性字段**：底层区分语义极性（`polarity: yang / yin`）、八卦爻位比特（`line_bit: 1 / 0`）与干支 0-based 序号奇偶性（`index_parity: 0 / 1`），互不混淆。
- **声调拼音与旧译别名**：正文英文省略声调符号以保持版面清爽，但 YAML/JSON 底层与悬浮词卡页脚完整保留 `pinyin_tones`，并将停用的旧式意译名保留于 `legacy_aliases` 供文献对齐使用。

