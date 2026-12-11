# 干支

本页把天干、地支系统写成离散数学对象。其中有限组合结构断言都由 [`formal/ganzhi.py`](https://github.com/Worlds-Patterns/Worlds-Patterns.github.io/blob/main/formal/ganzhi.py) 验证，每次构建网站时自动运行。

!!! info "范围说明"
    这里的数学都很初等：有限循环群、直积、陪集。它们刻画的是一套**符号约定**的有限组合结构，不涉及历史来源或文化解释。

## 1. 天干：$\mathbb{Z}_2 \times \mathbb{Z}_5$

把天干按 0-based 序号编号 $i = 0,\dots,9$（甲 $=0$ … 癸 $=9$），映射

$$
i \;\mapsto\; (\,i \bmod 2,\; \lfloor i/2 \rfloor\,) \in \mathbb{Z}_2 \times \mathbb{Z}_5
$$

是一个双射。第一个分量是**序列奇偶性**（偶索引 $0$ 为阳干甲、丙……，奇索引 $1$ 为阴干乙、丁……），第二个是五行（$0$ 木、$1$ 火、$2$ 土、$3$ 金、$4$ 水）。

> **编码口径说明**：在[阴阳](yinyang.md)与[八卦](bagua.md)页中，阳爻记比特 $1$、阴爻记比特 $0$；这里干支用 $i \bmod 2$ 记 0-based 序号奇偶性（$p = 1 - b$），以便干支同奇偶配出甲子（$0+0$）。两者在计算十神阴阳同异 $(p_2 - p_1) \bmod 2$ 时结果完全等价；仓库术语库中已同时显式区分 `polarity`（yang/yin）、`line_bit` 与 `index_parity`。

| | 木 0 | 火 1 | 土 2 | 金 3 | 水 4 |
|---|---|---|---|---|---|
| **阳（偶序 0）** | 甲 | 丙 | 戊 | 庚 | 壬 |
| **阴（奇序 1）** | 乙 | 丁 | 己 | 辛 | 癸 |

注意这**不是**中国剩余定理给出的同构 $\mathbb{Z}_{10} \cong \mathbb{Z}_2 \times \mathbb{Z}_5$（那个映射是 $i \mapsto (i \bmod 2,\, i \bmod 5)$，会把乙分到火）。天干的线性次序与 $\mathbb{Z}_2\times\mathbb{Z}_5$ 的群结构并不相容，真正起作用的是后者。

## 2. 五行生克：$\mathbb{Z}_5$ 上的平移

按相生次序编号五行（木火土金水 $=0..4$），则

$$
\text{生}: x \mapsto x+1, \qquad \text{克}: x \mapsto x+2 \pmod 5 .
$$

对任意有序对 $(a,b)$，差 $b-a \in \mathbb{Z}_5$ 恰好落在五种关系之一：

| $b-a$ | 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| 关系 | 同 | $a$ 生 $b$ | $a$ 克 $b$ | $b$ 克 $a$ | $b$ 生 $a$ |

所以「生克」并不是五对任意规定的关系，而是一个 5 阶循环群上的两个平移，二者合起来构成一个完全的循环竞赛图。

## 3. 十神：两干之差

以日干 $d$ 为参照，另一干 $x$ 的「十神」只取决于

$$
x - d \;\in\; \mathbb{Z}_2 \times \mathbb{Z}_5 ,
$$

即（阴阳是否相同）×（五行关系）：

| 五行差 | 同阴阳 | 异阴阳 |
|---|---|---|
| 0 同我 | 比肩 | 劫财 |
| 1 我生 | 食神 | 伤官 |
| 2 我克 | 偏财 | 正财 |
| 3 克我 | 七杀 | 正官 |
| 4 生我 | 偏印 | 正印 |

传统上十神要按十个日干各背一张表（共 100 格），在这里压缩成一张 $5 \times 2$ 的表。验证脚本把它与独立录入的甲、乙两日的传统表逐格核对过。

## 4. 六十甲子：$\mathbb{Z}_{10} \times \mathbb{Z}_{12}$ 的子群

干支纪年同时推进天干与地支：$n \mapsto (n \bmod 10,\; n \bmod 12)$。它的像是

$$
H = \{(x,y) \in \mathbb{Z}_{10}\times\mathbb{Z}_{12} \;:\; x \equiv y \pmod 2\}, \qquad |H| = \operatorname{lcm}(10,12) = 60 .
$$

$H$ 是指数为 2 的子群。这就是为什么有「甲子」却没有「甲丑」：阳干只配阳支，阴干只配阴支。

## 5. 地支：$\mathbb{Z}_{12}$ 与二面体群

地支编号 子 $=0$ … 亥 $=11$。

| 关系 | 传统例子 | 结构 |
|---|---|---|
| 六冲 | 子午、卯酉 | 旋转 $x \mapsto x+6$（$\mathbb{Z}_{12}$ 中唯一的 2 阶元） |
| 六合 | 子丑、寅亥、午未 | 反射 $x \mapsto 1-x$（12 边形对称群 $D_{12}$ 中的元素） |
| 三合 | 申子辰、亥卯未 | 子群 $\langle 4\rangle = \{0,4,8\}$ 的 4 个陪集，商群 $\cong \mathbb{Z}_4$ |
| 三会（方） | 寅卯辰、巳午未 | 连续区间，**不是**群论对象 |

三会是一个反例：它按方位划分，不服从上面的代数规律。列在这里，也是为了说明并非每条规则都能被代数化。

## 6. 天干五合：$\mathbb{Z}_{10}$ 上的 $+5$

甲己、乙庚、丙辛、丁壬、戊癸都满足 $y = x + 5 \pmod{10}$。用第 3 节的语言说：每一对中，**阴干是阳干的正财**。

## 7. 形式组合空间

月干由年干和月支唯一确定（五虎遁），时干由日干和时支唯一确定（五鼠遁）。在这两项干支约束下，四柱的形式组合空间共有

$$
60 \times 12 \times 60 \times 12 = 518{,}400
$$

种组合。这里刻画的是符号规则允许的理论组合总数，**不一定等于真实历法中所有可实现的出生时间组合**：真实时间受到回归年节气交节时刻与连续六十甲子纪日的共同制约，并非每一种形式组合都在有限历史时段内都能出现。

## 8. 哪些部分无法干净地形式化

《滴天髓》和实际看盘真正讨论的，大多落在上面这些代数结构**之外**：

- **地支藏干**：各支藏哪几干、比例多少，各派说法不同，没有唯一的定义。
- **旺衰**：日主强弱要综合月令、通根、透干来判断，文本没有给出数值规则。
- **从化、假从、假化**：何时成立依赖阈值判断，注家对此分歧最大。
- **调候、通关、清浊**：属于整体评估，难以化为局部规则。

这些正是[看盘导览](kanpan.md)和逐篇古书批注聚焦的地方：先把这些关系和术语理顺，再在具体命例里记录各家的取舍与我自己的判断。

## 相关注释

<!-- 注释:干支 -->

## 运行验证

```bash
python formal/ganzhi.py
```

```text
✓ 天干 ≅ Z2 × Z5 (as a set, via i ↦ (i mod 2, ⌊i/2⌋))
✓ 五行生克 = translations by +1 / +2 on Z5; 5 relation types partition all ordered pairs
✓ 十神 = (other − self) in Z2 × Z5; reproduces the traditional tables for 甲 and 乙; translation-invariant
✓ 六十甲子 = index-2 subgroup {(x,y) : x ≡ y mod 2} of Z10 × Z12, order lcm(10,12)=60
✓ 六冲 = the order-2 rotation x ↦ x + 6 on Z12
✓ 六合 = the reflection x ↦ 1 − x (an element of the dihedral group D12)
✓ 三合 = the 4 cosets of the subgroup ⟨4⟩ ≅ Z3 in Z12 (quotient ≅ Z4)
✓ 天干五合 = x ↦ x + 5 on Z10; equivalently, in each pair the yin stem is the yang stem's 正财
✓ 每柱干支阴阳一致 (stem and branch polarity agree in all 60 pillars)
✓ 四柱形式组合空间 = 60 × 12 × 60 × 12 = 518,400 (formal combinatorial space; calendar realization is a subset)
```
