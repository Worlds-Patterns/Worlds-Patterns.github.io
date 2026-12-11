# Glossary

This site follows one editorial rule in English: **Preserve the terminology. Translate the reasoning.**

Traditional Chinese concepts—much like *ko*, *sente*, and *tesuji* in the game of Go—carry boundaries that break down when forced into English stand-ins. Once a concept is defined cleanly, keeping its original name lets the reasoning itself read in natural modern English.

1. **Symbolic entities** pair **Pinyin with the Chinese character** (`Mu 木`, `Wu 戊`, `Wu 午`, `Yin 寅`) so short syllables and homophones stay visually distinct at a glance.
2. **Core domain concepts** (`Wuxing`, `Guansha`, `Yongshen`, `Tiaohou`, `Dayun`) keep their Pinyin names alongside an **approximate American English pronunciation** in brackets `[...]` when introduced, with hover or tap definitions across every page. Concepts with clear English equivalents (*Yin and Yang*, *Heavenly Stems*, *Earthly Branches*, *day stem*, *hidden stems*, *rooted*, *month branch*, *complement*, *reversal*) use ordinary English after their first introduction. Collectively, 十神 is called **the ten roles**, while **`Shishen 食神`** is reserved for the specific `+1` same-polarity role.
3. **Structural operations** use clear English verbs paired with mathematical expressions (`generates (+1)`, `controls (+2)`, `clash (+6)`).

<!-- 术语表 -->

## Technical Reference

For external research, automated checks, and AI-assisted structuring, all entries on this page are maintained in a single canonical file, [`data/terminology.yaml`](https://github.com/Worlds-Patterns/Worlds-Patterns.github.io/blob/main/data/terminology.yaml), and exported on build to `assets/data/terminology.json`:

- **Semantic IDs instead of bare Pinyin.** Homophones never collide in structured data (`stem.wu` for Wu 戊 vs. `branch.wu` for Wu 午; `branch.yin` for Yin 寅 vs. `polarity.yin` for yin 阴; `system.ten_roles` for the system vs. `role.shishen` for Shishen 食神).
- **Explicit polarity coordinates.** Semantic polarity (`yang` / `yin`) is stored separately from trigram line bits (`line_bit`: `1` solid yang, `0` broken yin) and zero-based stem/branch index parity (`index_parity`: `0` even/yang, `1` odd/yin).
- **Tone-marked Hanyu Pinyin.** Tone diacritics (`pinyin_tones`, e.g., `shíshén`, `wǔxíng`) are omitted from running English prose for visual cleanliness, but preserved on every term in YAML/JSON and displayed in interactive term popovers.
- **Legacy aliases for alignment.** Historical translations retired from active site prose (*Eating God*, *Hurting Officer*, *Seven Killings*, *Direct/Indirect Seal*, *Yang Blade*, *Useful God*, *Ten Gods*) are retained under `legacy_aliases` solely for bibliographic search and cross-source mapping.

