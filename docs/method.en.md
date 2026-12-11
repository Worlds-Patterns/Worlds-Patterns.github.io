# Scope & Method

When transcribing classical texts and writing my own annotations, I separate four distinct layers so that source material, formal structure, and personal judgment are never mixed together:

## Four levels

| Level | Question | Method | Output |
|---|---|---|---|
| Textual | What did the book print? | Character-for-character transcription and collation | Source texts and collation notes |
| Structural | What algebraic structure do the symbols obey? | Discrete mathematics + finite combinatorial checks | [Concepts](concepts/index.md), `formal/` |
| Rules | How do classical rulebooks read a chart? | Lay out conditions, exceptions, and differing commentators | [Reading a Bazi Chart](concepts/kanpan.md), historical commentaries |
| Annotation | How do I read this passage or chart? | Signed annotations and case reviews with permanent IDs and git history | [My Notes](notes.md) |

## Four independently stored layers

To keep historical texts, personal judgment, unreviewed AI drafts, and structured exports strictly separate, each layer lives in its own store:

| Layer | Nature | Where it lives | Rule |
|---|---|---|---|
| **Source text** | Historical textual evidence | `docs/<book>/` | Transcribed verbatim from base editions; mounting notes or extracting AI graphs never edits base files |
| **My annotations** | Personal reading & judgment | `annotations/<book>.md` and reviews in [verified_reviews.yml](https://github.com/Worlds-Patterns/Worlds-Patterns.github.io/blob/main/annotations/verified_reviews.yml) | Free-form prose with permanent IDs; optional metadata is only an aid for indexing |
| **Supplementary drafts** | AI or assisted drafts awaiting review | Explicitly marked `来源: 补编` | Forbidden inside `annotations/`; excluded from [My Notes](notes.md) and homepage highlights |
| **Structured knowledge** | Provenance-tagged machine-readable data | `data/kb/` and build-generated `assets/data/annotations.json` | Derived for inspection and search only; never promoted automatically to personal notes |

## Evidence and boundaries

- **Base editions and citations.** Source texts follow the printed edition verbatim without altering characters or punctuation, with edition and page cited. Historical commentaries (the original note, Ren Tieqiao, etc.) belong to the source layer and stay clearly separated from my own annotations.
- **Structure vs. convention.** Finite combinatorial claims about the symbols are checked by scripts under `formal/` on each build (these verify finite algebraic and combinatorial properties, not historical provenance or cultural interpretations). That discipline already caught a real mistake: an early draft stated that "in each stem combination, the second stem is the first stem's Zhengcai 正财", which failed the script for Yi 乙–Geng 庚 and Ding 丁–Ren 壬; the correct statement is that the yin 阴 stem is the yang 阳 stem's Zhengcai 正财. Everything beyond the algebra—seasonal imagery, hidden stems, strength weighing, and chart judgment calls—belongs to traditional conventions or interpretive reading.
- **Signed notes and preserved disagreements.** My passage notes and chart readings stay in standalone `annotations/` files or confirmed review pages, carrying permanent IDs, dates, and an explicit note of whether I agree (`同`) or disagree (`异`) with the book. Conflicts between commentators, or between a book and my own reading, are kept side by side rather than smoothed over.

## Terminology, Pinyin budget, and language layers

The English edition follows one guiding rule: **Preserve the terminology. Translate the reasoning.** Classical concepts retain their own names when no English word carries the boundary accurately, while English explains their structures, relationships, and arguments, and mathematical notation states what can be formalized. All terms, underlying tone-marked pinyin, approximate American English pronunciations `[...]`, mathematical coordinates, and legacy aliases are maintained in [`data/terminology.yaml`](https://github.com/Worlds-Patterns/Worlds-Patterns.github.io/blob/main/data/terminology.yaml) and summarized in the [Glossary](concepts/glossary.md).

To keep English prose natural rather than weighed down by transliteration, terms follow a three-tier **Pinyin budget**:

| Tier | Rule | Examples |
|---|---|---|
| **Tier 1 · Core concepts** | Keep Pinyin (symbols pair Pinyin + Chinese character) | `Wuxing`, `Bagua`, `Ganzhi`, `Bazi`, `Mu 木..Shui 水`, `Jia 甲..Gui 癸`, `Zi 子..Hai 亥`, `Qian 乾..Kun 坤`, role groups (`Bijie`, `Shishang`, `Caixing`, `Guansha`, `Yinxiao`), the ten roles (`Shishen 食神`, `Qisha`, `Zhengguan`, …), `Yongshen`, `Gongshen`, `Xishen`, `Jishen`, `Xianshen`, `Tiaohou`, `Tongguan`, `Lu 禄`, `Yangren`, `Dayun`, `Liunian`, `qi` |
| **Tier 2 · Standard English equivalents** | Lead with clear English; attach Pinyin + character on first introduction | **Yin and Yang** (`阴阳`), **Heavenly Stems / stems** (`Tiangan 天干`), **Earthly Branches / branches** (`Dizhi 地支`), **the day stem** (`Rizhu 日主`), **hidden stems** (`Canggan 藏干`), **rooted / rooting** (`Tonggen 通根`), **manifest in the stems** (`Tougan 透干`), **month branch** (`Yueling 月令`), **complement** (`Cuogua 错卦`), **reversal** (`Zonggua 综卦`), **chart configuration** (`Geju 格局`), **following / transformation** (`Congge 从格`, `Huage 化格`), **storage branch** (`ku 库`), **how the chart works** (`Zuogong 做功`), **the ten roles** (`shishen 十神`) |
| **Tier 3 · Operations & prose** | Use ordinary US English directly (plus math notation) | `generates (+1)`, `controls (+2)`, `six clashes`, `six combinations`, `six harms`, `triads`, `directional sets`, `punishments`, `seasonal conditions`, `relative strength` |

Different kinds of writing on the site also deliberately use different registers rather than forcing one mechanical rule across every paragraph:

1. **Classical quotations** preserve original imagery and historical context (`heaven, earth, mountain, lake, water, fire` in *Shuogua* or *Hong Fan*).
2. **Structural explanations** use idiomatic modern American English.
3. **Mathematical formalizations** use standard algebraic and combinatorial terminology (e.g., *Boolean negation* or *bit complement* for $x \mapsto 1 - x$, rather than additive inverse in $\mathbb{Z}_2$).
4. **My annotations** keep a direct first-person voice and personal analytical vocabulary.
5. **Machine-readable knowledge** stores stable semantic IDs (`stem.wu` vs. `branch.wu`, `role.shishen` vs. `system.ten_roles`), structural coordinates, provenance, and versions.

- **Preserving open definitions.** Terms such as `Yongshen 用神`, `Gongshen 功神`, `Xishen 喜神`, `Jishen 忌神`, `Tiaohou 调候` (*seasonal adjustment*), `Lu 禄`, `Yangren 羊刃`, `Dayun 大运` (*ten-year cycle / Dayun*), `Liunian 流年` (*annual cycle / Liunian*), and `Geju` vary across classical schools and texts. Where individual case reviews interpret `Yongshen` as a "key pivot" or "control node," that marks a case-specific structural reading rather than a closed dictionary definition.
- **Historical translations demoted, not erased.** Legacy formal calques (*Eating God*, *Hurting Officer*, *Rob Wealth*, *Seven Killings*, *Direct/Indirect Seal*, *Yang Blade*, *Useful God*, *Ten Gods*, *luck period*) are retired from active site prose and retained as `legacy_aliases` in `data/terminology.yaml` for archival lookup and AI alignment. Meanwhile, ordinary English words (`wood`, `fire`, `earth`, `metal`, `water`, `officer`, `god`) remain welcome whenever historical quotations, classical imagery, or general prose call for them.
- ***qi* and *ming*.** `qi` is left untranslated to avoid implying a measurable physical energy; `ming` is rendered literally as *ming* / allotted fate.


