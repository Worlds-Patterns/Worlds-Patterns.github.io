"""繁体底本 → 简体阅读文本（只用于显示；底本文件本身逐字照录，不改）。

OpenCC 的 t2s 逐字转换，再补三类它不处理或处理不当的字：
- 旧字形与异体（刦 尅 刄 衞 炁 …）；
- 「乾」：卦名、乾造、人名里保留「乾」，只有表示干燥时才作「干」；
- 「覆」：现行规范不并入「复」，保留。
"""
from __future__ import annotations

import re

import opencc

_CC = opencc.OpenCC("t2s")

_VARIANTS = str.maketrans(
    "刦刼刧尅剋尙刄衞倣淸炁囘顚値瞆疎刱剏煖靑阨兎碻妬迺壻浡効蜨塡攷悮隄镕幷逈氊攩漑巵詧蠭崐鎗寗姪曁愼眞卽爲溼敎旣鄕旣黃説悅羣峯綫牀竝濶菓歎覩畧甯祕飮",
    "劫劫劫克克尚刃卫仿清气回颠值聩疏创创暖青厄兔确妒乃婿勃效蝶填考误堤熔并迥毡挡溉卮察蜂昆枪宁侄暨慎真即为湿教既乡既黄说悦群峰线床并阔果叹睹略宁秘饮",
)
_DRY_BEFORE = "不熯土熬暵餅饼枯燥曬晒烘晾焦"
_DRY_AFTER = "燥枯涸渴旱"
_Q, _F = "", ""          # private-use placeholders


def t2s(text: str) -> str:
    """Convert a run of traditional text to simplified, character for character."""
    if not text or not re.search(r"[㐀-鿿]", text):
        return text
    # 乾: protect unless it means "dry"
    def qian(m):
        i = m.start()
        before = text[i - 1] if i else ""
        after = text[i + 1] if i + 1 < len(text) else ""
        return "乾" if (before in _DRY_BEFORE and before) or (after in _DRY_AFTER and after) else _Q
    s = re.sub("乾", qian, text)
    s = s.replace("覆", _F)
    s = re.sub(r"(?<![神地])祇", "只", s)
    s = _CC.convert(s).translate(_VARIANTS)
    return s.replace(_Q, "乾").replace(_F, "覆")
