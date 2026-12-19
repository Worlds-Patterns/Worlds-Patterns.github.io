#!/usr/bin/env python3
"""Terminology Single Source of Truth, homophone, and deprecated-calque checks (P7).

Validates:
1. `data/terminology.yaml` schema, tone diacritics policy, approximate US phonetics,
   open-definition flags, homophone disambiguation, and Z2 x Z5 coordinates.
2. Homophone ambiguity, bare stem/branch glyphs, stem-phase mismatches, and
   bare-glyph + English phase calques across all migrated English files.
3. Context-aware deprecated formal calque and strict US spelling checks across all
   migrated English files, JS modules, and YAML definitions.
4. Bracketed phonetic consistency and fupan review/chart structural invariants.
5. With `--files <path...>`: validates only the specified target files (shard mode).
6. With `--check-built`: verifies exported `site/assets/data/terminology.json` and
   rendered English HTML across all 144 case reviews & chart commentaries.
"""

from __future__ import annotations

import glob
import json
import os
import re
import sys

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
YAML_PATH = os.path.join(ROOT, "data", "terminology.yaml")

VALID_CATEGORIES = {
    "symbolic_entity",
    "domain_concept",
    "structural_operation",
}

CALIBRATED_PRONS = {
    "system.wuxing": "woo-sheeng",
    "group.caixing": "tsigh-sheeng",
    "phase.huo": "hwaw",
    "role.xiaoshen": "shyaow-shuhn",
    "group.yinxiao": "yeen-shyaow",
    "concept.yongshen": "yoong-shuhn",
    "concept.gongshen": "goong-shuhn",
    "concept.tongguan": "toong-gwahn",
    "concept.tiaohou": "tyaow-hoh",
    "trigram.xun": "shween",
    "branch.xu": "shyoo",
}

ROUNDED_LIP_NOTE_IDS = {"trigram.xun", "branch.xu", "concept.dayun", "concept.geju"}

REQUIRED_OPEN_DEFS = {
    "concept.yongshen",
    "concept.gongshen",
    "concept.xishen",
    "concept.jishen",
    "concept.tiaohou",
    "concept.lu",
    "concept.yangren",
    "concept.dayun",
    "concept.liunian",
    "concept.geju",
}

EXPECTED_ROLES_Z2_Z5 = {
    "role.bijian": (0, "same"),
    "role.jiecai": (0, "opposite"),
    "role.shishen": (1, "same"),
    "role.shangguan": (1, "opposite"),
    "role.piancai": (2, "same"),
    "role.zhengcai": (2, "opposite"),
    "role.qisha": (3, "same"),
    "role.zhengguan": (3, "opposite"),
    "role.pianyin": (4, "same"),
    "role.xiaoshen": (4, "same"),
    "role.zhengyin": (4, "opposite"),
}

DEPRECATED_FORMAL_RE = re.compile(
    r"\b(?:"
    r"Eating God|Food God|Hurting Officer|Wounding Officer|Rob Wealth|"
    r"Seven Killings|Direct Officer|Indirect Officer|Direct Seal|Indirect Seal|"
    r"Direct Wealth|Indirect Wealth|Yang Blades?|Useful God|useful god|"
    r"Ten Gods|Ten-God|luck periods?|Luck periods?|"
    r"day master|Day Masters?|Day master|"
    r"Wealth stars?|Officer stars?|Killings stars?|Seal stars?|"
    r"favorable gods?|unfavorable gods?|favourable gods?|unfavourable gods?|idle gods?|"
    r"Killings|Peers"
    r")\b"
)

BARE_GLYPH_PHASE_RE = re.compile(
    r"(?:[甲乙丙丁戊己庚辛壬癸寅卯巳午申酉亥子辰戌丑未])\s+(?:wood|fire|earth|metal|water)\b",
    re.IGNORECASE,
)

STEM_PHASE_ERR_RE = re.compile(r"\b(?:Jia|Yi|Bing|Ding|Wu|Ji|Geng|Xin|Ren|Gui)\s+[木火土金水]")

BARE_STEM_BRANCH_RE = re.compile(
    r"(?:(?<=\s)|(?<=`)|(?<=\[)|(?<=\())([甲乙丙丁戊己庚辛壬癸子丑寅卯辰巳午未申酉戌亥]{1,3})(?=[\s`\]).,;:!?—–-]|$)"
)

VALID_SB_PINYINS = {
    "jia", "yi", "bing", "ding", "wu", "ji", "geng", "xin", "ren", "gui",
    "zi", "chou", "yin", "mao", "chen", "si", "wei", "shen", "you", "xu", "hai",
}

TONE_VOWELS_RE = re.compile(r"[āáǎàēéěèīíǐìōóǒòūúǔùǖǘǚǜ]")

BANNED_PHRASES_RE = re.compile(
    r"(?:"
    r"\b(?:four|4)\s+bigrams?\b"
    r"|\bcalibrated\s+(?:US|American|English|pronunciation|phonetics?)\b"
    r"|King Wen directions in particular show no obvious algebraic pattern"
    r"|negation in (?:\\mathbb\{?Z\}?_2|Z₂)"
    r")",
    re.IGNORECASE,
)

BRITISH_SPELLING_RE = re.compile(
    r"\b(?:"
    r"neighbours?|neighbouring|labelled|labelling|favourable|unfavourable|favours?|favoured|favouring|"
    r"colours?|coloured|judgements?|optimisation|optimise[ds]?|optimising|"
    r"monetisation|monetise[ds]?|monetising|vaporisation|vaporise[ds]?|vaporising|"
    r"characterisation|characterise[ds]?|characterising|realisation|realise[ds]?|realising|"
    r"crystallisation|crystallise[ds]?|commercialisation|commercialise[ds]?|"
    r"synchronisation|synchronise[ds]?|harmonise[ds]?|monopolise[ds]?|monopolising|"
    r"recognise[ds]?|unrecognised|reorganise[ds]?|paralyse[ds]?|paralysing|"
    r"analyse[ds]?|analysing|criticise[ds]?|mobilise[ds]?|stabilise[ds]?|neutralise[ds]?|"
    r"prioritise[ds]?|summarise[ds]?|utilise[ds]?|emphasise[ds]?|minimise[ds]?|maximise[ds]?|"
    r"specialise[ds]?|symbolise[ds]?|centr(?:e|ed)|behaviours?|honour|honours|honoured|"
    r"armour|armoured|tumour|splendour|saviour|vapour|vigour|rigour|labour|harbour|"
    r"rumour|humour|endeavour|defence|defences|defenceless|offence|"
    r"practise|channelled|channelling|shovelling|shovelled|travelling|travelled|travellers?|"
    r"levelled|levelling|modelled|modelling|fuelled|fuelling|cancelled|cancelling|"
    r"signalled|signalling|fulfil|north-eastern|north-western|south-eastern|south-western"
    r")\b",
    re.IGNORECASE,
)

FUPAN_REQUIRED_SECTIONS = (
    "1. 原批判断逻辑：",
    "2. 八字原局核心做功方式：",
    "3. 功用神判断：",
    "4. 各步大运喜忌判断：",
    "5. 总体八字评价：",
    "6. 特别标出：",
)

FUPAN_JARGON_ZH_RE = re.compile(
    r"Kubernetes|K8s|CPU|GPU|P0|WAF|API|1KB|OOM|DDoS|Lock-free|System Audit|End-to-End|Pipeline|99\.999%|"
    r"\b(?:Bug|Debug|Diff|Level)\b|"
    r"机房|服务器|宿主机|开机|重启|死机|宕机|算力|防火墙|中间件|负载均衡|死锁|无锁|高可用|分布式|云原生|"
    r"无限递归|递归|死循环|内核|内存|外挂|液冷|水冷块|水冷系统|冷却液|冷凝器|散热器|熔断|高并发|并发|垃圾回收|子进程|"
    r"吞吐量|网关|路由器|路由|带宽|运维|杀毒|病毒|黑客|蜜罐|拔网线|网线|数据库|废代码|恶意代码|异构代码|代码库|代码|"
    r"恶意编译|编译失败|编译|打补丁|补丁|白皮书|程序员|架构师|跑分|报错|流量洪峰|业务请求|商业请求|恶意请求|数据洪流|"
    r"财富数据|出厂标签|出厂属性|硬编码|封闭沙盒|沙盒|集群|硬件|软件|原装电池|核心电池|电池|主电源|外接电源|接电源|电源|"
    r"供电|断电|发电机|降压变压器|力量变压器|变压器|冷水泵|主力水泵|水泵|抽水机|化学反应炉|反应炉|反应堆|"
    r"相变|热力学|熵增|熵减|量子|空间拓扑|部署拓扑|拓扑|生存协议|顺生协议|熔断协议|自愈协议|邻位协议|协议转换|协议劫持|底层协议|协议",
    re.IGNORECASE,
)

FUPAN_JARGON_EN_RE = re.compile(
    r"\b(?:"
    r"Kubernetes|K8s|CPU|CPUs|GPU|GPUs|P0|WAF|API|APIs|1KB|OOM|DDoS|Lock-free|lock-free|System\s+Audit|End-to-End|"
    r"servers?|data\s+centers?|server\s+rooms?|host\s+machines?|computing\s+power|compute\s+nodes?|compute\s+units?|"
    r"firewalls?|middleware|load[\s-]balanc\w*|deadlock\w*|high[\s-]availability|cloud[\s-]native|"
    r"recurs\w*|infinite\s+loops?|infinite-error\s+loops?|kernels?|RAM|memory\s+leaks?|"
    r"liquid[\s-]cool\w*|coolant|condensers?|heat\s+sinks?|circuit[\s-]breakers?|concurren\w*|"
    r"garbage[\s-]collect\w*|child[\s-]process\w*|subprocess\w*|throughput|gateways?|routers?|routing\s+table|"
    r"bandwidth|DevOps|antivirus|malware|virus\w*|hackers?|honeypots?|backdoors?|databases?|"
    r"codebases?|dead\s+code|waste\s+code|malicious\s+code|compile[ds]?|compiling|compilers?|patch(?:es|ed|ing)?|"
    r"bugs?|debug\w*|white\s+papers?|programmers?|benchmark\s+scores?|error\s+messages?|"
    r"traffic\s+spikes?|data\s+floods?|factory\s+labels?|factory\s+defaults?|hard[\s-]?coded|sandbox\w*|"
    r"clusters?|hardware|software|batter(?:y|ies)|power\s+suppl(?:y|ies)|power\s+grids?|generators?|"
    r"transformers?|water\s+pumps?|reactors?|phase[\s-]transitions?|thermodynamic\w*|entropy|quantum|"
    r"topolog\w*|protocols?|reboots?|rebooting|bootup|downtime|overclock\w*|sunk[\s-]cost"
    r")\b"
)


def check_yaml() -> tuple[dict[str, dict], list[str]]:
    errors: list[str] = []
    if not os.path.isfile(YAML_PATH):
        return {}, [f"Missing YAML file: {YAML_PATH}"]
    with open(YAML_PATH, encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}

    terms = data.get("terms") or []
    by_id: dict[str, dict] = {}
    required_fields = (
        "id", "category", "hanzi", "traditional_hanzi",
        "pinyin", "pinyin_tones", "display_en", "translation_strategy",
        "definition_zh", "definition_en",
    )

    for idx, t in enumerate(terms):
        tid = t.get("id", f"<row {idx}>")
        if tid in by_id:
            errors.append(f"[yaml] Duplicate term id: {tid}")
        by_id[tid] = t
        for fld in required_fields:
            if not t.get(fld):
                errors.append(f"[yaml] {tid}: missing required field '{fld}'")
        if t.get("category") not in VALID_CATEGORIES:
            errors.append(f"[yaml] {tid}: invalid category {t.get('category')!r}")
        py = str(t.get("pinyin", ""))
        if TONE_VOWELS_RE.search(py):
            errors.append(f"[yaml] {tid}: frontend 'pinyin' must have no tone diacritics: {py!r}")
        pt = str(t.get("pinyin_tones", ""))
        if pt and not TONE_VOWELS_RE.search(pt):
            errors.append(f"[yaml] {tid}: 'pinyin_tones' missing tone diacritics: {pt!r}")

    for tid, expected_pron in CALIBRATED_PRONS.items():
        if tid not in by_id:
            errors.append(f"[yaml] Missing calibrated term {tid}")
        elif by_id[tid].get("pronunciation_en") != expected_pron:
            errors.append(
                f"[yaml] {tid} pronunciation_en={by_id[tid].get('pronunciation_en')!r}, expected {expected_pron!r}"
            )

    for tid in ROUNDED_LIP_NOTE_IDS:
        note = (by_id.get(tid) or {}).get("pronunciation_note_en", "")
        if "rounded lips" not in note.lower():
            errors.append(f"[yaml] {tid} must carry rounded-lips note in pronunciation_note_en")

    for tid in REQUIRED_OPEN_DEFS:
        if not (by_id.get(tid) or {}).get("open_definition"):
            errors.append(f"[yaml] {tid} must have open_definition: true")

    # Homophone disambiguation invariants
    if by_id.get("stem.wu", {}).get("display_en") == by_id.get("branch.wu", {}).get("display_en"):
        errors.append("[yaml] stem.wu and branch.wu must have distinct display_en")
    if by_id.get("branch.yin", {}).get("display_en") == by_id.get("polarity.yin", {}).get("display_en"):
        errors.append("[yaml] branch.yin and polarity.yin must have distinct display_en")
    if by_id.get("role.shishen", {}).get("display_en") != "Shishen 食神":
        errors.append("[yaml] role.shishen display_en must be 'Shishen 食神'")
    if by_id.get("system.ten_roles", {}).get("display_en") != "the ten roles":
        errors.append("[yaml] system.ten_roles display_en must be 'the ten roles'")

    # Z2 x Z5 coordinate & semantic polarity checks
    for tid, (off, pol) in EXPECTED_ROLES_Z2_Z5.items():
        st = (by_id.get(tid) or {}).get("structure") or {}
        if (st.get("phase_offset"), st.get("polarity_relation")) != (off, pol):
            errors.append(
                f"[yaml] {tid} coordinates {(st.get('phase_offset'), st.get('polarity_relation'))} != {(off, pol)}"
            )

    for tid, t in by_id.items():
        st = t.get("structure") or {}
        if "polarity" in st:
            pol = st["polarity"]
            if isinstance(pol, (int, bool)) or pol not in {"yang", "yin"}:
                errors.append(f"[yaml] {tid}: structure.polarity must be 'yang'/'yin', got {pol!r}")
        if tid == "polarity.yang":
            if (st.get("polarity"), st.get("line_bit"), st.get("index_parity")) != ("yang", 1, 0):
                errors.append(f"[yaml] {tid}: invalid yang encoding fields {st!r}")
        elif tid == "polarity.yin":
            if (st.get("polarity"), st.get("line_bit"), st.get("index_parity")) != ("yin", 0, 1):
                errors.append(f"[yaml] {tid}: invalid yin encoding fields {st!r}")
        elif tid.startswith(("stem.", "branch.")):
            pol = st.get("polarity")
            exp_par = 0 if pol == "yang" else 1
            exp_bit = 1 if pol == "yang" else 0
            if pol not in {"yang", "yin"} or st.get("index_parity") != exp_par or st.get("line_bit") != exp_bit:
                errors.append(f"[yaml] {tid}: inconsistent stem/branch polarity encoding {st!r}")

    def _walk_yaml(obj: object, ctx: str) -> None:
        if isinstance(obj, dict):
            for k, v in obj.items():
                _walk_yaml(v, f"{ctx}.{k}")
        elif isinstance(obj, list):
            for i, v in enumerate(obj):
                _walk_yaml(v, f"{ctx}[{i}]")
        elif isinstance(obj, str):
            for m in BANNED_PHRASES_RE.finditer(obj):
                errors.append(f"[yaml-phrase] {ctx}: {m.group(0)!r}")
            if ".legacy_aliases[" not in ctx:
                for m in BRITISH_SPELLING_RE.finditer(obj):
                    errors.append(f"[yaml-uk] {ctx}: British spelling {m.group(0)!r}")

    _walk_yaml(data, "terminology.yaml")

    return by_id, errors


def _strip_ignored_blocks(text: str) -> str:
    fm_m = re.match(r"^---\n(.*?)\n---\n", text, flags=re.S)
    title_line = ""
    if fm_m:
        for ln in fm_m.group(1).splitlines():
            if ln.startswith("title:"):
                title_line = ln[6:].strip() + "\n"
        text = text[fm_m.end():]
    text = title_line + text
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    text = re.sub(r'<div class="yuanwen"[^>]*>.*?</div>', "", text, flags=re.S)
    text = re.sub(r"\]\([^)]+\)", "]()", text)
    text = re.sub(r"https?://\S+", "", text)
    return text


def _extract_all_chart_sections(path: str) -> list[tuple[str, str]]:
    with open(path, encoding="utf-8") as f:
        text = f.read()
    blocks = re.split(r"(?m)^## (DTS·\d+·\d+)\s*$", text)
    out = []
    for i in range(1, len(blocks), 2):
        cid = blocks[i].strip()
        out.append((cid, blocks[i + 1]))
    return out


def _check_fupan_structure(norm: str, raw: str, stem: str) -> list[str]:
    errs: list[str] = []
    cid = f"DTS·{stem[:2]}·{stem[3:]}"
    if f"<!-- 命例卡:{cid} -->" not in raw:
        errs.append(f"[struct] {norm}: missing <!-- 命例卡:{cid} -->")
    if f"::: 注 {cid}·r" not in raw:
        errs.append(f"[struct] {norm}: missing ::: 注 {cid}·r")
    if not re.search(r"(?m)^:::\s*$", raw):
        errs.append(f"[struct] {norm}: missing closing :::")
    if "Luck periods as verified" in raw:
        errs.append(f"[struct] {norm}: found 'Luck periods as verified' instead of 'Dayun 大运 as verified'")
    if "Dayun 大运 as verified" not in raw:
        errs.append(f"[struct] {norm}: missing 'Dayun 大运 as verified'")
    for hdr in FUPAN_REQUIRED_SECTIONS:
        if hdr not in raw:
            errs.append(f"[struct] {norm}: missing section heading {hdr!r}")
    return errs


def _check_bare_stem_branch(label: str, clean: str, kind: str) -> list[str]:
    errs: list[str] = []
    for line in clean.splitlines():
        ls = line.lstrip()
        if ls.startswith(("<!--", ":::", "类型:", "日期:", "命例:", "四柱:", "大运:")):
            continue
        check_ln = line
        if kind == "index" and ls.startswith("| [`DTS·"):
            parts = line.split("|")
            check_ln = parts[2] if len(parts) >= 4 else line
        for m in BARE_STEM_BRANCH_RE.finditer(check_ln):
            prefix = check_ln[:m.start()].rstrip(" `*([")
            tok = re.split(r"[^A-Za-z]+", prefix)[-1].lower() if prefix else ""
            if tok not in VALID_SB_PINYINS:
                ctx = check_ln[max(0, m.start() - 18):m.end() + 18]
                errs.append(f"[bare-sb] {label}: un-romanized stem/branch {m.group(1)!r} near {ctx!r}")
    return errs


def check_migrated_files(by_id: dict[str, dict], only_files: list[str] | None = None) -> list[str]:
    errors: list[str] = []

    en_files = sorted(glob.glob(os.path.join(ROOT, "docs", "**", "*.en.md"), recursive=True))
    fupan_dir = os.path.join(ROOT, "docs", "ditiansui", "fupan")

    norm_only: set[str] | None = None
    if only_files is not None:
        norm_only = set()
        for p in only_files:
            ap = os.path.abspath(p if os.path.isabs(p) else os.path.join(ROOT, p))
            if not os.path.isfile(ap):
                errors.append(f"[cli] Requested file not found: {p}")
            else:
                norm_only.add(os.path.relpath(ap, ROOT).replace(os.sep, "/"))

    # Known non-symbolic uses of Wu/Yin/Li and unambiguous polarity phrases in prose/names/puzzles
    allow_proper_re = re.compile(
        r"\b(?:Li Xuzhong|Li Yutian|Li Chunfeng|Daqing Li|Li Qi|Xu Lewu|(?i:Yin and Yang|Yang and Yin|Greater Yin|Lesser Yin))\b"
    )
    compound_re = re.compile(r"(?:[A-Za-z][a-z]+[-–](?:Wu|Yin|Li)|(?:Wu|Yin)[-–][A-Za-z][a-z]+)")
    pron_tag_re = re.compile(
        r"(?:^|[^A-Za-z])(Wuxing|Yinyang|Bagua|Tiangan|Dizhi|Bazi|Guansha|Caixing|Bijie|Shishang|Yinxiao|Yongshen|Gongshen|Tongguan|Tiaohou|Dayun|Liunian|Xun|Xu|Huo)\s+(?:[^\s`\[]+\s+)?`?\[([a-z-]+)\]`?"
    )

    pron_by_pinyin: dict[str, str] = {}
    for t in by_id.values():
        key = str(t.get("pinyin", "")).replace(" ", "").lower()
        if t.get("pronunciation_en"):
            pron_by_pinyin[key] = t["pronunciation_en"]

    targets: list[tuple[str, str, bool, str]] = []
    fupan_cids: set[str] = set()
    for path in en_files:
        rel = os.path.relpath(path, ROOT)
        norm = rel.replace(os.sep, "/")
        if os.path.dirname(path) == fupan_dir:
            base = os.path.basename(path)
            stem = base[:-6] if base.endswith(".en.md") else base
            if stem != "index":
                fupan_cids.add(f"DTS·{stem[:2]}·{stem[3:]}")
            if norm_only is not None and norm not in norm_only:
                continue
            with open(path, encoding="utf-8") as f:
                raw = f.read()
            if stem == "index":
                targets.append((norm, raw, False, "index"))
            else:
                errors.extend(_check_fupan_structure(norm, raw, stem))
                targets.append((norm, raw, False, "fupan"))
            continue

        if norm_only is not None and norm not in norm_only:
            continue
        is_meta = norm in {
            "docs/concepts/glossary.en.md",
            "docs/method.en.md",
            "docs/guide/index.en.md",
            "docs/concepts/kanpan.en.md",
        }
        with open(path, encoding="utf-8") as f:
            targets.append((norm, f.read(), is_meta, "doc"))

    charts_path = os.path.join(ROOT, "translations", "ditiansui.charts.en.md")
    charts_norm = "translations/ditiansui.charts.en.md"
    if os.path.isfile(charts_path):
        sections = _extract_all_chart_sections(charts_path)
        chart_cids = {cid for cid, _ in sections}
        if norm_only is None and chart_cids != fupan_cids:
            missing_c = sorted(fupan_cids - chart_cids)
            extra_c = sorted(chart_cids - fupan_cids)
            if missing_c:
                errors.append(f"[struct] {charts_norm} missing chart sections: {missing_c[:5]}")
            if extra_c:
                errors.append(f"[struct] {charts_norm} unexpected extra sections: {extra_c[:5]}")
        if norm_only is None or charts_norm in norm_only:
            for cid, body in sections:
                targets.append((f"{charts_norm}#{cid}", body, False, "chart"))

    for jy_name in ("01-tiangan.en.md", "02-shishen.en.md"):
        jy_norm = f"data/jiangyi/{jy_name}"
        jy_path = os.path.join(ROOT, "data", "jiangyi", jy_name)
        if os.path.isfile(jy_path) and (norm_only is None or jy_norm in norm_only):
            with open(jy_path, encoding="utf-8") as f:
                jy_raw = f.read()
            jy_raw = re.sub(r"(?m)^### \d+\. [甲-癸][木-水] —— ", "### ", jy_raw)
            targets.append((jy_norm, jy_raw, False, "primer"))

    fc_zh_path = os.path.join(ROOT, "data", "fupan-cards.yml")
    fc_en_path = os.path.join(ROOT, "data", "fupan-cards.en.yml")
    fc_en_norm = "data/fupan-cards.en.yml"
    if norm_only is None or fc_en_norm in norm_only:
        if not os.path.isfile(fc_en_path):
            errors.append(f"[cards-en] Missing translation file: {fc_en_norm}")
        else:
            with open(fc_zh_path, encoding="utf-8") as f:
                fc_zh = yaml.safe_load(f) or {}
            with open(fc_en_path, encoding="utf-8") as f:
                fc_en = yaml.safe_load(f) or {}
            missing_cards = [k for k in fc_zh if k not in fc_en]
            if missing_cards:
                errors.append(f"[cards-en] {fc_en_norm}: missing {len(missing_cards)} card key(s): {missing_cards[:5]}")
            for cid, entry in fc_en.items():
                if not isinstance(entry, dict):
                    errors.append(f"[cards-en] {fc_en_norm}#{cid}: entry must be a mapping")
                    continue
                vals = []
                for fld in ("who", "book", "point_title", "point"):
                    val = str(entry.get(fld) or "").strip()
                    if not val:
                        errors.append(f"[cards-en] {fc_en_norm}#{cid}: missing non-empty '{fld}'")
                    else:
                        vals.append(val)
                if vals:
                    targets.append((f"{fc_en_norm}#{cid}", "\n".join(vals), False, "card"))

    pairs_yml = os.path.join(ROOT, "annotations", "pairs.yml")
    pairs_norm = "annotations/pairs.yml"
    if os.path.isfile(pairs_yml) and (norm_only is None or pairs_norm in norm_only):
        raw_pairs = yaml.safe_load(open(pairs_yml, encoding="utf-8")) or []
        for idx, item in enumerate(raw_pairs):
            if not isinstance(item, dict):
                continue
            vals = [str(item.get(f) or "").strip() for f in ("tag_en", "note_en") if str(item.get(f) or "").strip()]
            if vals:
                pid = f"{item.get('a', '')}::{item.get('b', '')}"
                targets.append((f"{pairs_norm}#{idx + 1}({pid})", "\n".join(vals), False, "card"))

    for label, raw, is_meta, kind in targets:
        clean = _strip_ignored_blocks(raw)

        # 1. Bare glyph + phase calque & stem/phase typo checks
        for m in BARE_GLYPH_PHASE_RE.finditer(clean):
            errors.append(f"[calque] {label}: bare Hanzi+phase {m.group(0)!r}")
        for m in STEM_PHASE_ERR_RE.finditer(clean):
            errors.append(f"[stem-phase] {label}: stem+phase typo {m.group(0)!r}")

        # 1b. Bare stem/branch glyph check (no bare 甲 or 庚 metal in English prose/titles)
        errors.extend(_check_bare_stem_branch(label, clean, kind))

        # 2. Ambiguous standalone Wu / Yin / Li homophone check
        sanitized = allow_proper_re.sub("", compound_re.sub("", clean))
        sanitized = re.sub(r"\bWu(?=[-\s]*[戊午])", "", sanitized)
        sanitized = re.sub(r"\bYin(?=[-\s]*[寅阴])|\byin(?=[-\s]*阴)", "", sanitized)
        sanitized = re.sub(r"\bLi(?=[-\s]*离)", "", sanitized)
        sanitized = re.sub(r"`[^`]+`", "", sanitized)
        for m in re.finditer(r"(?<![A-Za-z])(Wu|Yin|Li)(?![A-Za-z])", sanitized):
            ctx_start = max(0, m.start() - 25)
            ctx_end = min(len(sanitized), m.end() + 25)
            snippet = sanitized[ctx_start:ctx_end].replace("\n", " ")
            if not is_meta:
                errors.append(f"[homophone] {label}: ambiguous standalone {m.group(1)!r} near {snippet!r}")

        # 3. Context-aware deprecated formal calque check
        if not is_meta:
            for m in DEPRECATED_FORMAL_RE.finditer(clean):
                errors.append(f"[deprecated-term] {label}: forbidden formal calque {m.group(0)!r}")
            for m in re.finditer(r"\bOwl\b", clean):
                errors.append(f"[deprecated-term] {label}: forbidden formal calque 'Owl'")

        # 3b. Editorial, jargon & US spelling checks across migrated files
        for m in BANNED_PHRASES_RE.finditer(clean):
            errors.append(f"[editorial] {label}: disallowed phrase {m.group(0)!r}")
        for m in BRITISH_SPELLING_RE.finditer(clean):
            errors.append(f"[spelling] {label}: British spelling {m.group(0)!r}")
        if kind == "fupan" or label.startswith("data/fupan-cards.en.yml") or label in (
            "docs/ditiansui/fupan/index.en.md", "docs/notes.en.md"
        ):
            for m in FUPAN_JARGON_EN_RE.finditer(clean):
                errors.append(f"[jargon-en] {label}: forced tech jargon {m.group(0)!r}")

        # 4. Bracketed phonetic consistency check
        for m in pron_tag_re.finditer(clean):
            term_word = m.group(1).lower()
            actual_pron = m.group(2)
            expected = pron_by_pinyin.get(term_word)
            if expected and actual_pron != expected:
                errors.append(
                    f"[pron] {label}: {m.group(1)} [{actual_pron}] != canonical [{expected}]"
                )

    # Check Chinese fupan cards, reviews, and notes for forced tech/physics jargon
    zh_fupan = [
        p for p in sorted(glob.glob(os.path.join(fupan_dir, "*.md")))
        if not p.endswith(".en.md")
    ]
    zh_notes = os.path.join(ROOT, "docs", "notes.md")
    if os.path.isfile(zh_notes):
        zh_fupan.append(zh_notes)
    for zp in zh_fupan:
        znorm = os.path.relpath(zp, ROOT).replace(os.sep, "/")
        if norm_only is not None and znorm not in norm_only:
            continue
        with open(zp, encoding="utf-8") as f:
            zraw = f.read()
        for m in FUPAN_JARGON_ZH_RE.finditer(_strip_ignored_blocks(zraw)):
            errors.append(f"[jargon-zh] {znorm}: forced tech jargon {m.group(0)!r}")

    fc_zh_norm = "data/fupan-cards.yml"
    if os.path.isfile(fc_zh_path) and (norm_only is None or fc_zh_norm in norm_only):
        with open(fc_zh_path, encoding="utf-8") as f:
            fc_zh_data = yaml.safe_load(f) or {}
        for cid, entry in fc_zh_data.items():
            if not isinstance(entry, dict):
                continue
            texts = [str(entry.get("point_title") or ""), str(entry.get("point") or "")]
            for lk in (entry.get("luck") or []):
                if isinstance(lk, dict) and lk.get("note"):
                    texts.append(str(lk.get("note")))
            for txt in texts:
                for m in FUPAN_JARGON_ZH_RE.finditer(txt):
                    errors.append(f"[jargon-zh] {fc_zh_norm}#{cid}: forced tech jargon {m.group(0)!r}")

    kb_norm = "data/kb/graphs.jsonl"
    kb_path = os.path.join(ROOT, "data", "kb", "graphs.jsonl")
    if os.path.isfile(kb_path) and (norm_only is None or kb_norm in norm_only):
        with open(kb_path, encoding="utf-8") as f:
            for idx, line in enumerate(f, 1):
                if not line.strip():
                    continue
                row = json.loads(line)
                cid = row.get("id", f"line-{idx}")
                s = json.dumps(row, ensure_ascii=False)
                for m in FUPAN_JARGON_ZH_RE.finditer(s):
                    errors.append(f"[jargon-kb] {kb_norm}#{cid}: forced tech jargon {m.group(0)!r}")
                for m in FUPAN_JARGON_EN_RE.finditer(s):
                    errors.append(f"[jargon-kb-en] {kb_norm}#{cid}: forced tech jargon {m.group(0)!r}")

    dz_norm = "data/duizhao.yml"
    dz_path = os.path.join(ROOT, "data", "duizhao.yml")
    if os.path.isfile(dz_path) and (norm_only is None or dz_norm in norm_only):
        with open(dz_path, encoding="utf-8") as f:
            dz_data = yaml.safe_load(f) or {}
        cjk_re = re.compile(r"[\u4e00-\u9fff]")

        def _check_dz_en(ctx: str, val: str, is_html: bool = False) -> None:
            if not val:
                return
            check_s = re.sub(r"<[^>]+>", " ", val) if is_html else val
            if cjk_re.search(check_s):
                errors.append(f"[cjk-dz] {dz_norm}#{ctx}: CJK character in English field {val[:60]!r}")
            for m in FUPAN_JARGON_EN_RE.finditer(check_s):
                errors.append(f"[jargon-dz-en] {dz_norm}#{ctx}: forced tech jargon {m.group(0)!r}")
            for m in DEPRECATED_FORMAL_RE.finditer(check_s):
                errors.append(f"[deprecated-dz] {dz_norm}#{ctx}: {m.group(0)!r}")
            for m in BANNED_PHRASES_RE.finditer(check_s):
                errors.append(f"[editorial-dz] {dz_norm}#{ctx}: {m.group(0)!r}")
            for m in BRITISH_SPELLING_RE.finditer(check_s):
                errors.append(f"[spelling-dz] {dz_norm}#{ctx}: {m.group(0)!r}")

        def _check_dz_zh(ctx: str, val: str) -> None:
            if not val:
                return
            for m in FUPAN_JARGON_ZH_RE.finditer(val):
                errors.append(f"[jargon-dz-zh] {dz_norm}#{ctx}: forced tech jargon {m.group(0)!r}")

        for sec in dz_data.get("sections") or []:
            sid = sec.get("id", "sec")
            _check_dz_en(f"sec.{sid}.title_en", str(sec.get("title_en") or ""))
            _check_dz_en(f"sec.{sid}.intro_en", str(sec.get("intro_en") or ""), is_html=True)
            _check_dz_zh(f"sec.{sid}.intro_zh", str(sec.get("intro_zh") or ""))
        for vid, vc in (dz_data.get("virtual_charts") or {}).items():
            if isinstance(vc, dict):
                _check_dz_en(f"vc.{vid}.who_en", str(vc.get("who_en") or ""))
                _check_dz_en(f"vc.{vid}.summary_en", str(vc.get("summary_en") or ""))
                _check_dz_zh(f"vc.{vid}.summary_zh", str(vc.get("summary_zh") or ""))
        for cid, bs in (dz_data.get("book_summaries") or {}).items():
            if isinstance(bs, dict):
                _check_dz_en(f"bs.{cid}.who_en", str(bs.get("who_en") or ""))
                _check_dz_en(f"bs.{cid}.summary_en", str(bs.get("summary_en") or ""))
                _check_dz_zh(f"bs.{cid}.summary_zh", str(bs.get("summary_zh") or ""))
        for g in dz_data.get("groups") or []:
            gid = g.get("id", "grp")
            _check_dz_en(f"{gid}.said_en", str(g.get("said_en") or ""))
            _check_dz_en(f"{gid}.tag_en", str(g.get("tag_en") or ""))
            _check_dz_en(f"{gid}.note_en", str(g.get("note_en") or ""))
            _check_dz_zh(f"{gid}.said", str(g.get("said") or ""))
            _check_dz_zh(f"{gid}.tag_zh", str(g.get("tag_zh") or ""))
            _check_dz_zh(f"{gid}.note_zh", str(g.get("note_zh") or ""))

    # Check migrated JS UI strings unless running targeted --files check on markdown files only
    for js_name in ("figures.js", "bazi.js", "play.js", "terminology.js", "kb.js", "cards.js"):
        js_norm = f"docs/assets/js/{js_name}"
        if norm_only is not None and js_norm not in norm_only:
            continue
        js_path = os.path.join(ROOT, "docs", "assets", "js", js_name)
        if os.path.isfile(js_path):
            with open(js_path, encoding="utf-8") as f:
                js_txt = f.read()
            for m in DEPRECATED_FORMAL_RE.finditer(js_txt):
                errors.append(f"[deprecated-js] {js_norm}: {m.group(0)!r}")
            for m in BANNED_PHRASES_RE.finditer(js_txt):
                errors.append(f"[editorial-js] {js_norm}: {m.group(0)!r}")
            for m in BRITISH_SPELLING_RE.finditer(js_txt):
                errors.append(f"[spelling-js] {js_norm}: {m.group(0)!r}")

    return errors


def check_built(by_id: dict[str, dict]) -> tuple[list[str], dict[str, int]]:
    errors: list[str] = []
    json_path = os.path.join(ROOT, "site", "assets", "data", "terminology.json")
    if not os.path.isfile(json_path):
        errors.append(f"[built] Missing exported JSON: {json_path}")
    else:
        with open(json_path, encoding="utf-8") as f:
            data = json.load(f)
        if len(data.get("terms") or []) != len(by_id):
            errors.append(
                f"[built] terminology.json count {len(data.get('terms') or [])} != YAML {len(by_id)}"
            )

    checks = [
        (
            "site/en/concepts/glossary/index.html",
            ("wp-glossary", "woo-sheeng", "tsigh-sheeng", "shyoo", "Technical Reference", "Approximate Pronunciation"),
        ),
        ("site/en/concepts/bagua/index.html", ('data-fig="klein"', "Klein four-group")),
        ("site/en/concepts/yinyang/index.html", ("Yin and Yang", "Joachim Bouvet", "two-line figures")),
        ("site/en/concepts/wuxing/index.html", ("wp-term-cards", "wp-term")),
        ("site/en/concepts/ganzhi/index.html", ("wp-term-cards", "the ten roles", "Shishen 食神")),
        ("site/en/ditiansui/fupan/index.html", ("Guansha", "the day stem")),
        ("site/en/ditiansui/fupan/04-01/index.html", ("wp-term", "Dayun", "Yongshen")),
        ("site/en/ditiansui/fupan/06-01/index.html", ("wp-term", "Dayun", "Yongshen")),
        ("site/en/ditiansui/fupan/11-01/index.html", ("wp-term", "Dayun", "Yongshen")),
        ("site/en/ditiansui/fupan/17-01/index.html", ("wp-term", "Dayun", "Yongshen")),
        ("site/en/ditiansui/fupan/21-01/index.html", ("wp-term", "Dayun", "Yongshen")),
        ("site/en/index.html", ("Towering Timber", "Rational Conservatives", "Read the full card", "wp-note-box")),
        ("site/en/jiangyi/index.html", ("Heavenly Stems (Tiangan)", "The Ten Roles", 'href="../about/#contact"')),
        ("site/en/jiangyi/tiangan/index.html", ("Towering Timber", "Living vs. Dead", "Heavenly Stems (Tiangan)", "Core Principle:", "../../../assets/video/tiangan-dizhi.mp4", "wp-note-box", "Mandarin")),
        ("site/en/jiangyi/shishen/index.html", ("Rational Conservatives", "Yongshen", "Gongshen", "../../../assets/video/shishen.mp4", "wp-note-box", "Mandarin")),
        ("site/en/ditiansui/tongshen/index.html", ("Tongshen Lun", "The Way of Heaven")),
        ("site/en/ditiansui/tongshen/04-zhiming/index.html", ("wp-en-edition-note", "Principle and Qi", "Knowing Fate")),
        ("site/index.html", ("参天栋梁", "读完整张卡", "阳干 · 第", "wp-note-box")),
        ("site/jiangyi/index.html", ('href="../about/#contact"',)),
        ("site/jiangyi/tiangan/index.html", ("参天栋梁", "阳干 · 第", "物象与人体", "wp-note-box")),
        ("site/jiangyi/shishen/index.html", ("wp-note-box",)),
        ("site/about/index.html", ('id="contact"',)),
        ("site/en/about/index.html", ('id="contact"',)),
        ("site/notes/index.html", ("wp-notes-grid", "wp-note-card", "乾隆皇帝", "同样四冲，为什么他成大器？", "读复盘 →")),
        ("site/en/notes/index.html", ("wp-notes-grid", "wp-note-card", "The Qianlong Emperor", "Why do the same four clashes produce a great ruler here?", "Read review →")),
        ("site/en/qianli/index.html", ("Songlu Zhuren", "Classical texts in the public domain", "Switch to dark mode", "固可信", " / 命")),
        ("site/en/kb/index.html", ("Structured Knowledge (Draft)", "Classical texts in the public domain")),
        ("site/en/mingren/index.html", ("Notable People", "Alan Turing", "Computing &amp; Information", "data-mingren")),
        ("site/charts/index.html", ("data-charts-all", "data-charts-cells")),
        ("site/en/charts/index.html", ("data-charts-all", "data-charts-cells", "differs")),
        ("site/ditiansui/fupan/18-01/index.html", ('class="wp-rv-nav"', "144 篇复盘卡片墙")),
        ("site/en/ditiansui/fupan/09-05/index.html", ('class="wp-rv-pair-callout"', 'class="wp-rv-nav"', "Paired & Related Charts")),
    ]
    for rel, needles in checks:
        p = os.path.join(ROOT, rel)
        if not os.path.isfile(p):
            errors.append(f"[built] Missing built HTML: {rel}")
            continue
        with open(p, encoding="utf-8") as f:
            html_txt = f.read()
        for n in needles:
            if n not in html_txt:
                errors.append(f"[built] {rel}: expected marker {n!r} not found")

    for en_rel in (
        "site/en/index.html",
        "site/en/jiangyi/index.html",
        "site/en/jiangyi/tiangan/index.html",
        "site/en/jiangyi/shishen/index.html",
    ):
        ep = os.path.join(ROOT, en_rel)
        if os.path.isfile(ep):
            with open(ep, encoding="utf-8") as f:
                etxt = f.read()
            for leaked in ("参天栋梁", "物象与人体", "生克制化", "读完整张卡", "阳干 · 第", "第 1 组"):
                if leaked in etxt:
                    errors.append(f"[built] {en_rel}: untranslated Chinese primer string {leaked!r} leaked into English HTML")

    en_notes_p = os.path.join(ROOT, "site", "en", "notes", "index.html")
    if os.path.isfile(en_notes_p):
        with open(en_notes_p, encoding="utf-8") as f:
            entxt = f.read()
        for leaked in ("我的批注", "最近批注", "精选复盘", "对照命例", "原批 ·", "读复盘", "读批注", "全部篇目", "共 144", "作者"):
            if leaked in entxt:
                errors.append(f"[built] site/en/notes/index.html: Chinese UI label {leaked!r} leaked into English notes page")

    rel_json_p = os.path.join(ROOT, "site", "assets", "data", "relations.json")
    if not os.path.isfile(rel_json_p):
        errors.append(f"[built] Missing exported relations JSON: {rel_json_p}")
    else:
        with open(rel_json_p, encoding="utf-8") as f:
            rel_data = json.load(f)
        if rel_data.get("version") != 2 or int(rel_data.get("total_groups") or 0) < 78:
            errors.append(f"[built] relations.json unexpected schema/count: version={rel_data.get('version')}, total_groups={rel_data.get('total_groups')}")

    req_dz_markers = (
        'class="dz-hub-bar"',
        'id="self"',
        'id="twins"',
        'id="reused"',
        'id="hair"',
        'id="dayun"',
        'id="implicit"',
        "wp-pc-sides-3",
        "anno-badge-book",
    )
    for dz_rel in ("site/ditiansui/duizhao/index.html", "site/en/ditiansui/duizhao/index.html"):
        dzp = os.path.join(ROOT, dz_rel)
        if not os.path.isfile(dzp):
            errors.append(f"[built] Missing built HTML: {dz_rel}")
        else:
            with open(dzp, encoding="utf-8") as f:
                dz_html = f.read()
            for mk in req_dz_markers:
                if mk not in dz_html:
                    errors.append(f"[built] {dz_rel}: missing {mk}")

    en_duizhao_p = os.path.join(ROOT, "site", "en", "ditiansui", "duizhao", "index.html")
    if os.path.isfile(en_duizhao_p):
        with open(en_duizhao_p, encoding="utf-8") as f:
            dztxt = f.read()
        for leaked in ("原批未载结局", "书中的说法", "大运顺行", "大运逆行", "看全部对照命例", "两人大运相同", "差一个时辰", "原批原话", "对照考据", "我的批注", "原书命例"):
            if leaked in dztxt:
                errors.append(f"[built] site/en/ditiansui/duizhao/index.html: Chinese UI label {leaked!r} leaked")
        if "Paired &amp; Related Charts" not in dztxt and "Paired & Related Charts" not in dztxt:
            errors.append("[built] site/en/ditiansui/duizhao/index.html: missing English heading")

    for xref_rel, xref_needles in (
        ("site/ditiansui/fupan/21-13/index.html", ("38-xiongdi/#dts-38-02", 'class="wp-rv-pair-callout"')),
        ("site/en/ditiansui/fupan/21-13/index.html", ("38-xiongdi/#dts-38-02", 'class="wp-rv-pair-callout"')),
        ("site/ditiansui/liuqin/38-xiongdi/index.html", ('class="ml-rel"', "../../fupan/21-13/")),
        ("site/kb/index.html", ("relations.json", "../ditiansui/duizhao/#self")),
        ("site/en/kb/index.html", ("relations.json", "../ditiansui/duizhao/#self")),
    ):
        xp = os.path.join(ROOT, xref_rel)
        if not os.path.isfile(xp):
            errors.append(f"[built] Missing built HTML: {xref_rel}")
        else:
            xtxt = open(xp, encoding="utf-8").read()
            for nd in xref_needles:
                if nd not in xtxt:
                    errors.append(f"[built] {xref_rel}: missing cross-link marker {nd!r}")

    portrait_p = os.path.join(ROOT, "site", "assets", "sun-dekun.jpg")
    if not os.path.isfile(portrait_p) or os.path.getsize(portrait_p) < 1000:
        errors.append("[built] Missing or empty built portrait: site/assets/sun-dekun.jpg")

    import xml.etree.ElementTree as ET
    for feed_rel in ("site/notes/feed.xml", "site/en/notes/feed.xml"):
        fp = os.path.join(ROOT, feed_rel)
        if not os.path.isfile(fp):
            errors.append(f"[built] Missing Atom feed: {feed_rel}")
        else:
            try:
                root_el = ET.fromstring(open(fp, encoding="utf-8").read())
                entries = root_el.findall("{http://www.w3.org/2005/Atom}entry")
                if len(entries) < 6:
                    errors.append(f"[built] {feed_rel}: expected >= 6 entries, got {len(entries)}")
            except ET.ParseError as exc:
                errors.append(f"[built] {feed_rel}: invalid XML ({exc})")

    for badge_rel in (
        "site/index.html",
        "site/en/index.html",
        "site/notes/index.html",
        "site/en/notes/index.html",
        "site/about/index.html",
        "site/en/about/index.html",
    ):
        bp = os.path.join(ROOT, badge_rel)
        if os.path.isfile(bp):
            with open(bp, encoding="utf-8") as f:
                btxt = f.read()
            for req in (
                "sun-dekun.jpg",
                "Dekun Sun",
                "https://ai4s.fyi",
                "https://www.linkedin.com/in/gloriasun",
                "https://x.com/gloria_sun",
                "https://github.com/dekunsun",
            ):
                if req not in btxt:
                    errors.append(f"[built] {badge_rel}: missing author link/asset {req!r}")

    for notes_rel in ("site/notes/index.html", "site/en/notes/index.html"):
        np = os.path.join(ROOT, notes_rel)
        if os.path.isfile(np):
            with open(np, encoding="utf-8") as f:
                ntxt = f.read()
            nmarkers = ('id="recent"', 'id="featured"', 'id="contrasts"', 'id="archive"')
            if not all(m in ntxt for m in nmarkers):
                errors.append(f"[built] {notes_rel}: missing section anchors {nmarkers}")
            else:
                idxs = [ntxt.index(m) for m in nmarkers]
                if idxs != sorted(idxs):
                    errors.append(f"[built] {notes_rel}: expected section order recent < featured < contrasts < archive, got {idxs}")

    for dl in ("zh", "en"):
        dp = os.path.join(ROOT, "site", "assets", "data", f"fupan-deck.{dl}.json")
        if not os.path.isfile(dp):
            errors.append(f"[built] Missing exported fupan deck: {dp}")
        else:
            with open(dp, encoding="utf-8") as f:
                deck = json.load(f)
            if len(deck) != 144:
                errors.append(f"[built] fupan-deck.{dl}.json count {len(deck)} != 144")
            elif dl == "en":
                cjk_re = re.compile(r"[\u4e00-\u9fff]")
                for item in deck:
                    for fld in ("who", "quote", "pt", "body", "foot"):
                        val = str(item.get(fld) or "")
                        if cjk_re.search(val):
                            errors.append(f"[built] fupan-deck.en.json ({item.get('id')}) contains CJK in '{fld}': {val[:60]!r}")

    for req_asset in ("site/favicon.ico", "site/assets/apple-touch-icon.png", "site/assets/og-card.png", "site/assets/og-card-en.png"):
        if not os.path.isfile(os.path.join(ROOT, req_asset)):
            errors.append(f"[built] Missing brand/social asset: {req_asset}")

    for home_rel, exp_og in (
        ("site/index.html", "https://sundekun.com/assets/og-card.png"),
        ("site/en/index.html", "https://sundekun.com/assets/og-card-en.png"),
    ):
        hp = os.path.join(ROOT, home_rel)
        if os.path.isfile(hp):
            with open(hp, encoding="utf-8") as f:
                htxt = f.read()
            markers = ('id="daily"', 'id="yinyang"', 'id="exploration"', 'id="directions"')
            if not all(m in htxt for m in markers):
                errors.append(f"[built] {home_rel}: missing section anchors {markers}")
            else:
                i_day, i_y, i_e, i_d = (htxt.index(m) for m in markers)
                if not (i_day < i_y < i_e < i_d):
                    errors.append(f"[built] {home_rel}: expected section order daily < yinyang < exploration < directions, got {(i_day, i_y, i_e, i_d)}")
            for meta_req in ('property="og:title"', f'content="{exp_og}"', 'name="twitter:card" content="summary_large_image"'):
                if meta_req not in htxt:
                    errors.append(f"[built] {home_rel}: missing social meta {meta_req}")

    from html.parser import HTMLParser

    class _ReviewVisibleText(HTMLParser):
        def __init__(self):
            super().__init__(convert_charrefs=True)
            self.in_article = False
            self.article_depth = 0
            self.skip_depth = 0
            self.out: list[str] = []

        def handle_starttag(self, tag, attrs):
            cls = set((dict(attrs).get("class") or "").split())
            if tag == "article":
                if not self.in_article:
                    self.in_article = True
                    self.article_depth = 1
                else:
                    self.article_depth += 1
                return
            if self.in_article:
                if self.skip_depth > 0:
                    self.skip_depth += 1
                elif tag in ("script", "style", "svg") or "ml-grid" in cls or "wp-nc-pl" in cls or "ml-orig" in cls or "wp-quote" in cls:
                    self.skip_depth = 1

        def handle_endtag(self, tag):
            if not self.in_article:
                return
            if self.skip_depth > 0:
                self.skip_depth -= 1
                return
            if tag == "article":
                self.article_depth -= 1
                if self.article_depth <= 0:
                    self.in_article = False

        def handle_data(self, data):
            if self.in_article and self.skip_depth == 0:
                self.out.append(data)

    all_fupan = sorted(glob.glob(os.path.join(ROOT, "docs", "ditiansui", "fupan", "*.en.md")))
    case_stems = [
        os.path.basename(p)[:-6]
        for p in all_fupan
        if os.path.basename(p) != "index.en.md"
    ]
    cjk_any_re = re.compile(r"[\u4e00-\u9fff]+")
    for fid in case_stems:
        built_p = os.path.join(ROOT, "site", "en", "ditiansui", "fupan", fid, "index.html")
        if not os.path.isfile(built_p):
            errors.append(f"[built] Missing built case HTML: site/en/ditiansui/fupan/{fid}/index.html")
        else:
            with open(built_p, encoding="utf-8") as f:
                btxt = f.read()
            if "Luck periods as verified" in btxt:
                errors.append(f"[built] Stale header in {built_p}")
            for req in ('class="wp-rv-brief"', '<details class="wp-rv-full"', '<details class="ml-orig"'):
                if req not in btxt:
                    errors.append(f"[built] site/en/ditiansui/fupan/{fid}/index.html: missing {req}")
            parser = _ReviewVisibleText()
            parser.feed(btxt)
            parser.close()
            vis = "".join(parser.out)
            if "(原批判断逻辑)" in vis or "滴天髓阐微" in vis:
                errors.append(f"[built] site/en/ditiansui/fupan/{fid}/index.html: untranslated section/page header leaked")
            vis_clean = vis.replace('"適行"', "").replace('"右命"', "").replace("“適行”", "").replace("“右命”", "")
            hits = cjk_any_re.findall(vis_clean)
            if hits:
                errors.append(f"[built] site/en/ditiansui/fupan/{fid}/index.html: stray visible CJK {hits[:5]!r}")
        zh_p = os.path.join(ROOT, "site", "ditiansui", "fupan", fid, "index.html")
        if not os.path.isfile(zh_p):
            errors.append(f"[built] Missing built Chinese case HTML: site/ditiansui/fupan/{fid}/index.html")
        else:
            with open(zh_p, encoding="utf-8") as f:
                ztxt = f.read()
            for req in ('class="wp-rv-brief"', "⚡ 核心看点", 'class="wp-rv-jumps"', 'class="wp-rv-luck-strip"'):
                if req not in ztxt:
                    errors.append(f"[built] site/ditiansui/fupan/{fid}/index.html: missing {req}")
            if '<details class="wp-rv-full"' in ztxt:
                errors.append(f"[built] site/ditiansui/fupan/{fid}/index.html: unexpected collapsed wp-rv-full")
            if fid == "18-01":
                if "最好的平衡是首尾自成呼应" not in ztxt or "\n- <strong>" in ztxt or "\n1. <strong>" in ztxt:
                    errors.append("[built] site/ditiansui/fupan/18-01/index.html: missing summary card or unparsed list block")

    if os.path.isfile(en_duizhao_p):
        dz_parser = _ReviewVisibleText()
        dz_parser.feed(open(en_duizhao_p, encoding="utf-8").read())
        dz_parser.close()
        dz_hits = cjk_any_re.findall("".join(dz_parser.out))
        if dz_hits:
            errors.append(f"[built] site/en/ditiansui/duizhao/index.html: stray visible CJK {dz_hits[:8]!r}")

    class _AllVisibleText(HTMLParser):
        def __init__(self):
            super().__init__(convert_charrefs=True)
            self.skip = 0
            self.out: list[str] = []

        def handle_starttag(self, tag, attrs):
            if tag in ("script", "style"):
                self.skip += 1

        def handle_endtag(self, tag):
            if tag in ("script", "style") and self.skip > 0:
                self.skip -= 1

        def handle_data(self, data):
            if self.skip == 0:
                self.out.append(data)

    raw_id_re = re.compile(r"(?:DTS|QLMG|REL)·[0-9A-Za-z·]+")
    for clean_rel in (
        "site/ditiansui/duizhao/index.html",
        "site/en/ditiansui/duizhao/index.html",
        "site/ditiansui/fupan/index.html",
        "site/en/ditiansui/fupan/index.html",
        "site/ditiansui/fupan/21-13/index.html",
        "site/en/ditiansui/fupan/21-13/index.html",
        "site/ditiansui/tongshen/04-zhiming/index.html",
        "site/ditiansui/liuqin/38-xiongdi/index.html",
        "site/charts/index.html",
        "site/en/charts/index.html",
        "site/kb/index.html",
        "site/en/kb/index.html",
    ):
        cp = os.path.join(ROOT, clean_rel)
        if os.path.isfile(cp):
            vp = _AllVisibleText()
            vp.feed(open(cp, encoding="utf-8").read())
            vp.close()
            leaked_ids = raw_id_re.findall(" ".join(vp.out))
            if leaked_ids:
                errors.append(f"[built] {clean_rel}: visible internal ID leaked to frontend {leaked_ids[:6]!r}")

    for dz_rel in ("site/ditiansui/duizhao/index.html", "site/en/ditiansui/duizhao/index.html"):
        dz_p = os.path.join(ROOT, dz_rel)
        if os.path.isfile(dz_p):
            dz_html = open(dz_p, encoding="utf-8").read()
            if 'class="nw"' not in dz_html:
                errors.append(f"[built] {dz_rel}: missing orphan-wrap protection span.nw")
            vp = _AllVisibleText()
            vp.feed(dz_html)
            vp.close()
            dz_vis = "".join(vp.out)
            if "`" in dz_vis:
                errors.append(f"[built] {dz_rel}: raw backtick leaked to visible text")
            raw_md_em = re.findall(r"\*[A-Za-z][A-Za-z0-9 -]{1,30}\*", dz_vis)
            if raw_md_em:
                errors.append(f"[built] {dz_rel}: raw markdown asterisks leaked {raw_md_em[:5]!r}")

    for fp_rel, reqs in (
        ("site/ditiansui/fupan/index.html", ('class="fc-grid"', 'class="fc-card"', "data-fc-dir")),
        ("site/en/ditiansui/fupan/index.html", ('class="fc-grid"', 'class="fc-card"', "data-fc-dir")),
        ("site/ditiansui/tongshen/04-zhiming/index.html", ('class="ml-chap-nav"', "ml-cn-pill")),
        ("site/ditiansui/tongshen/21-guansha/index.html", ('class="ml-chap-nav"', "ml-cn-pill")),
        ("site/qianli/01-diyiji/index.html", ('class="ml-chap-nav ml-chap-nav-fold"', "ml-cn-pill")),
        ("site/ditiansui/fupan/21-13/index.html", ("wp-rv-h1-main", "wp-rv-h1-sub")),
        ("site/en/ditiansui/fupan/21-13/index.html", ("wp-rv-h1-main", "wp-rv-h1-sub")),
    ):
        fp_p = os.path.join(ROOT, fp_rel)
        if os.path.isfile(fp_p):
            fp_html = open(fp_p, encoding="utf-8").read()
            for req in reqs:
                if req not in fp_html:
                    errors.append(f"[built] {fp_rel}: missing expected UI marker {req!r}")

    stats = {
        "total_fupan_reviews": len(case_stems),
        "total_chart_entries": 144,
    }
    return errors, stats


def main() -> int:
    args = sys.argv[1:]
    check_site = "--check-built" in args
    only_files: list[str] | None = None
    if "--files" in args:
        i = args.index("--files") + 1
        only_files = []
        while i < len(args) and not args[i].startswith("--"):
            only_files.append(args[i])
            i += 1
        if not only_files:
            print("Usage: terminology_check.py [--files <path> ...] [--check-built]", file=sys.stderr)
            return 2

    by_id, errors = check_yaml()
    errors.extend(check_migrated_files(by_id, only_files=only_files))

    stats = None
    if check_site and only_files is None:
        built_errs, stats = check_built(by_id)
        errors.extend(built_errs)

    if errors:
        print(f"FAILED ({len(errors)} issue{'s' if len(errors) != 1 else ''}):", file=sys.stderr)
        for err in errors:
            print("  -", err, file=sys.stderr)
        return 1

    print(f"✓ YAML terminology verified: {len(by_id)} entries, approximate phonetics, polarity encodings & Z2xZ5 coordinates")
    if only_files is not None:
        print(f"✓ Targeted check passed ({len(only_files)} file{'s' if len(only_files) != 1 else ''}): 0 calques, 0 bare stem/branch glyphs, 0 ambiguous Wu/Yin/Li, 0 deprecated terms, 0 UK spellings")
    else:
        print("✓ Full-site English corpus verified: 0 bare-glyph calques, 0 bare stem/branch glyphs, 0 ambiguous Wu/Yin/Li, 0 deprecated formal terms, 0 UK spellings")
    if stats is not None:
        print(
            f"✓ Built site artifacts verified (`site/assets/data/terminology.json` & HTML); "
            f"{stats['total_fupan_reviews']} case reviews & {stats['total_chart_entries']} chart entries complete (0 backlog)"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
