# 书架

每部书一个目录，结构相同：**导读 → 原文（逐篇，照底本录入）→ 作者批注**。

- **原文照录，不改字、不改意**。各书之间本来就互有冲突，冲突本身就是要保留的信息。书中的命盘连同书中的判断一起照录。
- **批注**是作者的原创内容，每条都有固定编号，汇总在[注释索引](notes.md)。
- **跨书整理**（按格局、按十天干 × 十二月令等）在[命例索引](charts.md)，依据的是作者的批注，而不是各书的原话。
- 仍受版权保护的书（如民国著作）只录盘面数据和简短摘录。
- 《滴天髓》《千里命稿》照扫描逐页录入并对校；其余各书暂据维基文库的录入稿或整理本，每页页首写明来源与修订版本，对校完成前不作定本。

| 书 | 领域 | 用到的概念 | 进度 |
|----|------|-----------|------|
| [周易](zhouyi/index.md) | 经文 | [八卦](concepts/bagua.md)、[阴阳](concepts/yinyang.md) | 64 卦全文（维基文库整理本）；卦画与爻题由 `formal/zhouyi.py` 核对；尚未与刻本扫描对校 |
| [六十干支](liushi-jiazi/index.md) | 计数 | [干支](concepts/ganzhi.md) | 干支表；干支配五行的最早记载 |
| [易传](yizhuan/index.md) | 经解 | [阴阳](concepts/yinyang.md)、[八卦](concepts/bagua.md) | 十翼全文（维基文库整理本） |
| [阴阳五行文献](yinyang-wuxing/index.md) | 先秦两汉 | [五行](concepts/wuxing.md)、[干支](concepts/ganzhi.md) | 洪范、应同、月令、天文训、春秋繁露五行九篇（维基文库整理本） |
| [李虚中命书](lixuzhong/index.md) | 唐宋命书（托名） | [干支](concepts/ganzhi.md)、[五行](concepts/wuxing.md) | 四库本三卷全文，未加标点；尚未与扫描对校 |
| [珞琭子赋注](luolu/index.md) | 宋代命书，题徐子平注 | [干支](concepts/ganzhi.md)、[五行](concepts/wuxing.md) | 四库本二卷全文，未加标点；尚未与扫描对校 |
| [渊海子平](yuanhai/index.md) | 子平教材 | [干支](concepts/ganzhi.md)、[五行](concepts/wuxing.md) | 只有过渡用的工作本（无底本、多为简体）；待据明刻本重录 |
| [三命通会](sanming/index.md) | 命理百科（明） | [干支](concepts/ganzhi.md)、[五行](concepts/wuxing.md) | 四库本十二卷全文，未加标点；尚未与扫描对校；书中命例尚未整理成命例卡 |
| [子平真诠](zhenquan/index.md) | 格局（清） | [干支](concepts/ganzhi.md)、[五行](concepts/wuxing.md) | 书目与扫描；原文待录 |
| [滴天髓](ditiansui/index.md) | 子平命理 | [五行](concepts/wuxing.md)、[干支](concepts/ganzhi.md)、[阴阳](concepts/yinyang.md) | 《阐微》全书已录完并逐页对校：[通神论](ditiansui/tongshen/index.md) 34 篇、[六亲论](ditiansui/liuqin/index.md) 29 篇，命例 512 造；[命例复盘](ditiansui/fupan/index.md) 已发 144 篇 |
| [千里命稿](qianli/index.md) | 子平命例集（1935） | [干支](concepts/ganzhi.md)、[五行](concepts/wuxing.md) | 第一集 101 造盘面已录；原文只作必要节选（4 例），其余见原书扫描 |

## 编号规则

- 注释：`书码·篇·句·序`，例如 `DTS·1.1·a` 是《滴天髓》第 1 篇第 1 句的第 a 条注释。
- 命例：`书码·篇（或卷）·序`，例如 `DTS·08·03` 是《滴天髓阐微》第 8 篇的第 3 个命例，`QLMG·1·01` 是《千里命稿》第一集第 1 例。
- 对命例的批注在命例编号后加一个字母：复盘用 `·r`（`DTS·08·03·r`），其他批注用 `·a`、`·b`……

书码：

| 书码 | 书 |
|------|----|
| DTS | 滴天髓 |
| QLMG | 千里命稿 |
| ZY | 周易 |
| YZ | 易传 |
| LXZ | 李虚中命书 |
| LLZ | 珞琭子三命消息赋注 |
| YHZP | 渊海子平 |
| SMTH | 三命通会 |
| ZPZQ | 子平真诠 |
