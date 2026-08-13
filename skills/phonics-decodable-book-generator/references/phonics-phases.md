# Junior 解码书阶段规则表（P1–P6）

本表以家长提供的 **Junior 解码书** Phase 划分为唯一课程基准。生成文本、音素标注和构建校验必须按本表执行；不可把通用 Phonics 课程中尚未学过的规则提前混入。

## 通用生成规则

- 每本书只教一个明确目标；复习只可使用先前 Phase 已学规则。
- `new-focus`：给定具体目标规则时的默认模式。允许前序 Phase 已学规则自然出现；未选的同 Phase 规则和后续 Phase 规则不可作为可解码内容。`phase-review`：只指定 Phase 的复习模式，允许该 Phase 及前序已学规则自然出现，但应保持一个高频重点。
- 主题词、高频词或人物名若超出当前可解码范围，只能作为整体认读词；写入 `bridge_words`，总出现量默认不超过正文词数的 15%。
- 单字母音素下方画圆点；一个多字母 grapheme 下方画一条连续横线；辅音连缀中每个辅音分别画圆点。
- P5.5 必须指定一个 `sound_family`；P6 必须指定一个 `spelling_rule`。不可在同一本书混合多个音族或词形规则。
- 未指定篇幅时：P1 为无文字、6 页；P2 为 6 页、每页 1 句；P3–P4 为 8 页、每页 1–2/2 句；P5–P6 为 8 页、每页 2–3 句。家长指定篇幅优先。

## Phase 1：音素意识（Phonemic Awareness）

- **目标**：通过看图说词、首音听辨、押韵、合音与分音，建立对英语语音的敏感度。
- **解码范围**：不引入字母或拼写，不生成可解码句子。
- **页面形式**：主题图 + 英文听力/口语任务，例如 “Can you hear /s/?”。
- **家长输入识别**：`P1`、`Phase 1`、`音素意识`、`听音`、`首音`。

## Phase 2：字母音（Letter Sounds）

- **目标**：学习首批 23 个字母/字母组合音，并从 VC/CVC 单词开始拼读。
- **新教 grapheme**：`s a t p i n m d g o c k ck e u r h b f ff l ll ss`。
- **典型词形**：VC、CVC；如 `at, sit, pin, cat, dog, duck, bell`。
- **句子建议**：每页 1 句。
- **家长输入识别**：`P2`、`Phase 2`、`CVC`、`字母音`、`sat`、`pin`、`tap`。

## Phase 3：组合音（Next 28 Letter Sounds）

- **目标**：在 P2 基础上学习后续 28 个常用字母/字母组合音，熟练拼读已学 GPC。
- **新教 grapheme**：
  - 单字母/组合：`j v w x y z zz qu`
  - 辅音组合：`ch sh th ng`
  - 元音/三合字：`ai ee igh oa oi oo ow ar air ear er ur or ure`
- **例词**：`jam, van, web, fox, yes, fizz, quit, chat, ship, thin, ring, rain, feet, night, boat, coin, book, cow, car, hair, hear, term, fur, fork, pure`。
- **句子建议**：每页 1–2 句。
- **家长输入识别**：`P3`、`Phase 3`、`组合音`、`sh/ch/th/ng`、`ai/ee/igh/oa/oi/oo/ow`。

## Phase 4：辅音连缀（Adjacent Consonants / Blends）

- **目标**：不新增组合音；用已学声音拼读相邻辅音，提升 CCVC、CVCC、CCVCC、CCCVC 等词形的流利度。
- **起始双辅音**：`bl cl fl gl pl sl br cr dr fr gr pr tr sc sk sm sn sp st sw tw`。
- **起始三辅音**：`scr shr spl spr squ str thr`。
- **结尾连缀**：`ct ft ld lf lk lp lt mp nd nk nt pt rd rk rm rn rp rt sk sp st`。
- **典型词形**：`step, camp, spring, frog, clap, stand, milk, desk`。
- **标注**：连缀不是一个新音素；如 `spring` 的 `s p r` 应分别标点。已学 `sh/ch/th/ng` 仍为连续下划线。
- **句子建议**：每页 2 句。
- **家长输入识别**：`P4`、`Phase 4`、`辅音连缀`、`blend`、`CCVC`、`CVCC`、`CCCVC`、`spr`。

## Phase 5：扩展字母组合（Extended Letter Patterns）

- **目标**：学习进一步的元音、辅音和 split digraph 拼写；不要称作“仅元音组合”，因为课程中也有 `wh`、`ph`。
- **新教拼写**：`ay ou ie ea oy ir ue aw wh ph ew oe au ey a-e e-e i-e o-e u-e`。
- **课程中的 `/zh/`**：课程图中以音值列出，但它没有唯一的英文拼写。除非家长提供对应教学词表，自动生成不得把 `zh` 当作可解码字母组合。
- **例词**：`day, out, tie, sea, boy, bird, blue, saw, when, phone, new, toe, haul, key, cake, theme, kite, home, cube`。
- **标注**：多字母组合整体画线。Magic E 显示 split digraph 的两端，不将 silent `e` 误读为独立发音。
- **句子建议**：每页 2–3 句。
- **家长输入识别**：`P5`、`Phase 5`、`扩展字母组合`、`Magic E`、`a-e`、`i-e`、`wh`、`ph`。

## Phase 5.5：同音不同形（Sound Families）

- **目标**：专项比较同一个声音的不同拼写，建立拼写选择意识。不是把 25 个音族塞进同一本书。
- **可选音族**：`ai, ee, igh, oa, oo, y-oo, r, n, m, ch, k, sh, j, v, u, e, i, s, zh-z, ar, or, ur, air, ear`。
- **输入字段**：`"phase": 5.5` 和 `"sound_family": "ee"`。构建脚本会拒绝没有音族的 P5.5 书。
- **例子**：`ee` 音族可围绕 `ee, ea, e-e, e, y, ie` 设计；只选其中适龄、课程确认的拼写。
- **句子建议**：每页 2–3 句。
- **家长输入识别**：`P5.5`、`Phase 5.5`、`同音不同形`、`Sound Families`、`ee 音族`。

## Phase 6：单词拼写（Spelling / Fix It）

- **目标**：在已有解码能力上学习词形与基础拼写规则，而不再只是新 GPC 的解码练习。
- **可选焦点**：`-s, -es, -ing, -ed, -ful, -er, -est, -en, -y, -ly, un-`。
- **输入字段**：`"phase": 6` 和一个 `spelling_rule`：`plural-s`、`plural-es`、`ing`、`past-ed`、`ful`、`comparative-er`、`superlative-est`、`past-en`、`y-ending`、`ly` 或 `prefix-un`。
- **一次一本规则**：例如 `past-ed` 书只练习直接加 `-ed`、去 e 加 `-ed`、双写后加 `-ed` 三类变化；不与 `-ing` 或比较级混合。
- **句子建议**：每页 2–3 句，并在故事后附一个简短的英文 “Fix It” 回顾任务。
- **家长输入识别**：`P6`、`Phase 6`、`拼写`、`Fix It`、`后缀`、`前缀`、`-ed`、`-ing`、`-s/-es`。

## 高频词与桥接词

高频词、人物名和已确认的主题词允许不标注地出现，但**目标 grapheme 中的可解码词不得仅因词频高而跳过标注**。例如当本书目标为 `oo` 时，`moon`、`book`、`look`、`too`、`zoo`、`good`、`food`、`soon` 必须按 `oo` 目标正常标记；这些词不应放入全局“不标注”高频词表。若词不符合当前 Phase，仍必须在 `bridge_words` 中显式登记；例如 P2 故事中的 `magic`。它们是整体认读支持，不能替代目标规则练习。

## 实现对应关系

- `scripts/phonics_marker.py` 保存 P2–P6 的累计拼写映射，并按本表渲染圆点/横线。
- `scripts/build_book.py` 校验阶段值；P5.5 必须有 `sound_family`，P6 必须有 `spelling_rule`。
- 有歧义的拼写（例如 `ow`）在设计方案中必须写明目标发音和例词；必要时以 `target_graphemes` 作为已确认的单一扩展。
