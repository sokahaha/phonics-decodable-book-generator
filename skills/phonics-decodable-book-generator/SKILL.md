---
name: phonics-decodable-book-generator
description: Generate themed decodable phonics practice books for children aged 3-6. Use when the user asks for a natural拼读解码书, phonics decodable book, CVC practice story, digraph/blend/Magic E story, or any request to create a personalized phonics reader starring a theme/character (e.g. 艾莎, 小马宝莉, 奥特曼, 蜘蛛侠) and a child-provided hero name. Outputs both HTML and PDF.
---

# 自然拼读解码书生成器

## Overview

帮助 3-6 岁孩子生成以他们喜欢的人物/主题为背景的「自然拼读解码练习书」。

- 用户用自然语言描述主题和人物。
- 自动识别 Junior 拼读阶段（P1 音素意识 → P5.5 同音不同形 → P6 拼写）。
- 生成围绕主题的小故事，主角贯穿全书。
- 单字母音素使用圆点；二合字/三合字等组合因素使用连续下划线；blend 中每个辅音仍使用独立圆点。
- 默认在故事完成约 1/3、2/3 和最后一页点亮 1、2、3 颗星，给孩子可见的阅读进度和鼓励。
- 输出 HTML 和 PDF 两种格式。

## Triggering Examples

- "帮我做一本艾莎主题的自然拼读书，主角叫乐乐，Phase 2。"
- "生成一本奥特曼打怪兽的 CVC 解码书。"
- "给 4 岁孩子做一本 sh/ch 二合字的练习书，主角是小马宝莉。"
- "蜘蛛侠主题 Magic E 故事书，主角叫天天。"

## Workflow

### Step 1: 收集需求

确认以下信息：

1. **主题 / 素材**：孩子喜欢的 IP 或场景（冰雪、小马、奥特曼、蜘蛛侠、恐龙、汽车等）。如果用户上传了参考素材（图片/文档），提取其中的视觉元素或关键词作为主题灵感。
2. **人物名称与出场表**：记录主角、配角及每页会出现的人物；所有会出现在画面中的人物都必须进入角色设定，不能只锁定主角。
3. **拼读阶段**：从用户输入中识别目标阶段；如果不明确，询问或默认 P2。
4. **输出格式**：默认同时输出 HTML + PDF。如果用户只要其一，按需求调整。
5. **篇幅要求**：询问故事页数、每页句数、句子长短；家长明确要求时写入 `story_page_count`、`sentences_per_page`、`sentence_length`。
6. **桥接词**：允许少量主题关键词或高频词（如 `magic`）整体认读；写入 `bridge_words`，默认不超过正文词数的 10%–15%，并在家长说明页单独解释。
7. **规则覆盖模式**：用户给出具体规则（如 P3 `ai`）时，默认 `new-focus`：允许前序已学规则自然出现，`ai` 高频复现，不主动引入未选的同 Phase 或后续规则。用户只说“P3 复习”时，使用 `phase-review`：允许 P3 全部已学规则自然出现，但仍可指定一个高频重点。

未指定篇幅时使用默认值：P1 无解码句、6 页；P2 每页 1 句、6 页；P3 每页 1–2 句、8 页；P4 每页 2 句、8 页；P5、P5.5、P6 每页 2–3 句、8 页。每页仍须优先保证适龄短句和页面不溢出。

阶段识别关键词：

- `P1` / `音素意识` / `首音` → Phase 1
- `P2` / `CVC` / `字母音` / `cat dog` → Phase 2
- `P3` / `sh ch th ng` / `ai ee igh oa` / `组合音` → Phase 3
- `P4` / `st gr bl` / `连缀` / `blend` → Phase 4
- `P5` / `Magic E` / `a-e i-e` / `扩展字母组合` / `silent e` → Phase 5
- `P5.5` / `Sound Families` / `同音不同形` / `ee 音族` → Phase 5.5；必须同时确认一个 `sound_family`
- `P6` / `Fix It` / `拼写` / `后缀` / `前缀` / `-ed` / `-ing` → Phase 6；必须同时确认一个 `spelling_rule`

如果家长指定“Phase 2 加 ow”，保留 `phase: 2`，并把 `ow` 写入 `target_graphemes`；这是 P2 主体加单个扩展 grapheme，不把整本书升级为完整 P3。`ow` 必须先确认发音：`/aʊ/`（cow/down）或 `/əʊ/`（snow/home）。P5.5 和 P6 也只允许一个目标：前者选择一个音族，后者选择一个词形规则。

当用户未给 Phase，而一个规则可处于多个教学位置或存在多个发音时，必须先向家长确认：首次学习、阶段复习，还是同音不同形比较；同时确认目标发音和例词。不要默认加入两个 Phase 的其他规则。

详细的规则、示例词和家长输入识别关键词见 [references/phonics-phases.md](references/phonics-phases.md)。

### Step 2: 规划故事与词汇（内部步骤）

收集需求后，读取 [references/phonics-phases.md](references/phonics-phases.md)，规划目标 grapheme、复习词、页数、每页句数和阅读里程碑。Phase 是难度上限，不是要求每本书覆盖全 Phase。此步骤不单独向家长请求确认。

1. 读取 [references/phonics-phases.md](references/phonics-phases.md) 中对应阶段的规则表。
2. 列出本阶段需要高频复现的 grapheme 和示例词。
3. 同时从前序阶段挑选部分已学词汇，用于故事中自然复现。
4. 故事页数建议 6–10 页（不含封面/人物页/说明页/封底）。
5. `new-focus`：前序 Phase 规则可自然复习；未选同 Phase 规则和后续规则不得作为可解码词出现。确需使用时，登记为 `bridge_words` 并放到预习词页。
6. `phase-review`：本 Phase 及前序已学规则可自然出现；`target_graphemes` 仍是最高频目标，但不要求排除其他已学规则。

### Step 3: 生成完整文字方案并等待一次确认（唯一硬门槛）

一次性向家长展示完整文字方案，不生成图片，也不生成或展示无插图 HTML/PDF 占位版。方案必须包含：书名、目标年龄、Phase、目标与复习 grapheme、故事页数、每页句数、角色设定、画风、页面布局、图片比例、预习词、三段式故事线、逐页英文句子、逐页画面描述及目标词复现统计。

同时附上中文“学习范围卡”：覆盖模式、允许规则、明确不引入的规则、目标规则的发音/例词和整体认读词。封面只呈现书名、副标题和 Phase/年龄信息；不要使用“Main character: {name}”类标签。人物名字在人物介绍页自然呈现。

明确等待家长回复“确认/修改”。这是制作前唯一一次常规确认；确认前不得调用 ImageGen。若家长提出“每页 3 句”等要求，优先遵守；不适合当前 Phase 时，在本次文字方案中直接提示风险并给出建议版本。

生成文字方案时遵循以下约束：

- 主角是用户提供的人物名称，贯穿全书。
- 主题与参考素材/描述一致，情节有趣、吸引小朋友。
- **每页句子数量**：
  - P2：1 句
  - P3：1–2 句
  - P4：2 句
  - P5 / P5.5 / P6：2–3 句
- 优先使用阶段规则对应的单词 + 高频词；避免生硬硬凑。
- 新学规则要高频复现，前序规则要适当复现。
- 高频词和变体词不标注音素，但允许出现。
- `bridge_words` 以紫色底纹显示，和普通未标注高频词区分；不得让桥接词替代本阶段目标解码词的练习。
- 为重要主题词和本书要出现的、超出当前拼读规则的高频词建立 `preteach_words`（最多 6 个，包含所有 `bridge_words`）。每项写英文 `word` 和简短中文 `note`；它们会在故事前的 “Words to Know” 页供家长先带读。
- 每页 `scene_description` 必须只描述该页文本已发生的行动，并与三段式故事线衔接；图片提示词不得自行添加新的角色、目标或转折。
- 默认保留阅读激励：系统按故事页总数在约 1/3、2/3 和最后一页显示 1、2、3 颗星及英文鼓励语。不要额外增加故事页；把鼓励卡放在对应故事页的文字区。用 `reading_rewards: false` 关闭。

### Step 4: 确认后自动校验（无需家长再次确认）

家长确认完整文字方案后，将兼容字段 `approvals.design` 与 `approvals.text` 同时设为 `true`。在后台自动检查拼读范围、目标词覆盖、桥接词数量、每页句数、句长、文字标注和页面溢出。常规流程不生成、不展示无插图占位版；只有检测到排版风险时才内部使用 `--preview` 诊断，并直接修正或向家长说明具体问题。校验通过后直接进入角色锁定和最终配图。

### Step 5: 生成插图

每页需要一张与句子内容匹配的插图。插图生成使用 WorkBuddy 内置的 **ImageGen** 工具完成。

#### 6.1 批量生成提示词

先运行脚本根据故事内容生成每页的图片提示词：

```bash
python3 scripts/generate_image_prompts.py book_data.json --output-dir ./output/images > image_prompts.json
```

脚本会输出：

```json
[
  {
    "filename": "cover.png",
    "prompt": "children's book illustration, flat color, cute, simple background, safe for kids, Elsa in a snowy ice castle, bright and magical, 3-6 years old"
  },
  {
    "filename": "hero.png",
    "prompt": "children's book illustration, flat color, cute, simple background, safe for kids, portrait of a friendly girl named Elsa with braided blonde hair, wearing a sparkly blue dress, smiling"
  }
]
```

#### 6.2 角色锁定与文生图

先串行生成并锁定一张包含全部出场角色的 `character_reference_image`，并在 JSON 建立结构化的 `character_profiles`。每个角色必须有 `name` 和固定外形 `description`；它逐一覆盖主角、具名配角、反复出现的路人或动物，写明发型、脸型、肤色、年龄/体型、服装、配饰、主色和画风。每个故事页必须列出 `characters` 出场名单。不要只为主角建立形象约束，也不要让提示词自行补充未登记人物。

封面、人物页和所有故事页均须把同一张 `character_reference_image` 作为生图参考，并引用对应的 `character_profiles`；每次只改变动作、表情、镜头和场景。人物的服装、年龄、体型、发型及关键配饰不得无故改变。只有逐页文本或画面描述明确写出剧情变化（例如换雨衣、受伤后贴创可贴、变身、季节换装）时才允许变化；提示词必须点明变化原因，同时保留其他身份特征。生成后逐页核验所有出场人物，而非只核验主角。除非家长明确要求查看角色稿，不增加单独确认步骤。每个 prompt 必须包含页面比例、主体安全区、完整肢体和“no text/no letters/no captions”。

对确认后的图片任务调用 ImageGen：

- `prompt`：使用脚本生成的提示词。
- 图片比例必须匹配页面布局：故事横向页优先 4:3 或 3:2；人物页使用竖版；封面/封底使用 A4 横向构图。
- `quality`：`medium` 或 `high`。
- `style`：`children's book illustration`。
- `output_dir`：保存到 `./output/images/`。

固定前缀：

```
children's book illustration, flat color, cute, simple background, safe for kids,
```

#### 6.3 参考图生图

如果用户上传了参考素材图片，使用 ImageGen 的 `image` 参数传入参考图路径，让生成风格与参考图保持一致：

- `image`: `/path/to/reference.png`
- `input_fidelity`: `high`（保持较高相似度）或 `medium`（仅借鉴风格）
- `prompt`: 描述该页想要的画面，同时保留统一风格前缀

例如：用户上传了一张艾莎的图片，人物页提示词可写：

```
children's book illustration, flat color, cute, simple background, safe for kids, portrait of Elsa smiling, same character style as reference
```

#### 6.4 图片命名与引用

生成后保存为：

- `cover.png`
- `hero.png`
- `page_01.png`, `page_02.png`, ...

更新 `book_data.json` 中的 `hero_image` 和各页 `image` 字段为相对路径，例如 `images/cover.png`。

#### 6.5 受控并发

角色参考图完成后，故事页可以分成 2–3 个并发任务组；每个任务组只负责生成图片并返回 manifest，不直接改写共同的 `book_data.json`。主流程按文件名排序回填，失败任务单独重试，避免无界并发和文件覆盖。若 ImageGen 服务不允许并发，则退化为受控队列，保持同一 manifest 和重试机制。

#### 6.6 四宫格批次生成（效率模式）

当家长选择“四宫格生成后切分”时，故事页按 2×2 批次生成，再精确切分为四张 4:3 横版插图；此模式可用于最终 HTML/PDF，以减少 ImageGen 调用。默认仍以逐页图获得最高画面控制力；不得在未说明的情况下切换两种模式。

```bash
python3 scripts/generate_image_prompts.py book_data.json --output-dir ./output/images --storyboard-4up > storyboard_prompts.json
python3 scripts/split_storyboard.py ./output/images/storyboard_01.png --output-dir ./output/images --prefix page --start-index 1 --count 4 --aspect-ratio 4:3
```

四宫格 prompt 必须要求：整体为 8:6 横版，且每个格子为 4:3 横版；严格 2×2 等分、零格线/零边距、每格主体在中央 75% 安全区，人物和物体不得跨格。每个出场人物都要引用同一份 `character_bible`，确保跨格、跨批次和封面/封底保持同一形象。`split_storyboard.py` 会拒绝不能精确等分或切分后不是 4:3 的图片；最后一张不足四页时用 `--count` 只导出已填充格。生成后逐格核验所有人物的形象一致性、场景是否对应文字、切线是否碰到人物或关键物；任一格失败时仅重生成该页单图，再回填该页。最终 HTML/PDF 允许使用通过核验的切分图。

#### 6.7 成本与默认路径

ImageGen 调用会消耗 credits。默认路径为：完整文字方案一次确认 → 后台自动校验 → 锁定角色参考图 → 受控并发逐页生成最终插图 → HTML/PDF。家长明确选择效率模式时，故事内页改为每四页一张四宫格，再切分、核验和局部重试。生成一本完整插图书通常需要 8–12 张图（封面 + 人物 + 内页 + 封底），四宫格效率模式通常只需 4–6 张图。

### Step 6: 音素标注与构建

运行脚本对故事文本进行音素标注：

```bash
python3 scripts/build_book.py book_data.json --output-dir ./output --pdf
```

该脚本会：

- 使用 Jinja2 渲染 [assets/book-template.html](assets/book-template.html)。
- 调用 `scripts/phonics_marker.py`：单音素生成圆点，组合因素生成连续下划线，blend 逐辅音生成圆点。
- 构建前强制检查 `approvals.design` 与 `approvals.text`，以及 Phase、页数、每页句数；一次文字方案确认后同时写入两项兼容字段，不代表两次确认。
- 检查所有图片文件存在；图片使用 `contain`，避免主体被裁切。
- `--preview` 只用于后台诊断文字溢出等异常，不作为常规确认步骤，也不向家长展示。
- 输出 HTML 文件。
- 如果系统安装了 weasyprint 或 playwright，也输出 PDF。

音素标注规则：

- 每个圆点代表一个音素（phoneme），不是每个字母；一个组合因素下方显示一条连续线。
- 不符合拼读规则的高频词 / 变体词（如 the, was, said）不标注。
- Phase 5 的 Magic E 单词（如 cake）以 split digraph 方式标注；silent `e` 不作为独立发音教授。
- P5.5 书只比较 `sound_family` 指定的同音不同拼写；P6 书只练习 `spelling_rule` 指定的一个词形规则。

### Step 7: 交付

- 向用户展示生成的 HTML 文件（可直接在浏览器中打开预览）。
- 同时提供 PDF 文件供打印。
- 输出目录结构示例：

```
output/
├── frozen_elsa.html
├── frozen_elsa.pdf
└── images/
    ├── cover.png
    ├── hero.png
    ├── page_01.png
    ├── page_02.png
    └── ...
```

## Book Data Schema

`scripts/build_book.py` 需要的 JSON 格式：

```json
{
  "title": "Elsa's Icy Trip",
  "subtitle": "A Decodable Phonics Book",
  "theme": "Frozen",
  "hero_name": "Elsa",
  "supporting_characters": [],
  "character_reference_image": "images/character_reference.png",
  "character_profiles": [
    {"name": "Elsa", "description": "long blonde braid, pale blue dress, silver snowflake cape, child-friendly flat illustration"}
  ],
  "hero_description": "Elsa can make ice and snow. She is kind and brave.",
  "hero_image": "images/hero.png",
  "cover_image": "images/cover.png",
  "back_cover_image": "images/back_cover.png",
  "phase": 2,
  "phase_name": "字母音 + CVC",
  "phase_focus": "CVC words like cat, dog, sun, hat",
  "age_range": "3-6",
  "story_page_count": 8,
  "sentences_per_page": 2,
  "sentence_length": "short",
  "target_graphemes": ["ow"],
  "review_graphemes": ["sh", "ch"],
  "coverage_mode": "new-focus",
  "preteach_words": [
    {"word": "magic", "note": "魔法；故事核心词"},
    {"word": "the", "note": "整体认读词"}
  ],
  "sound_family": "ee",
  "spelling_rule": "past-ed",
  "bridge_words": ["magic"],
  "reading_rewards": true,
  "character_bible": "All listed characters keep their identity unchanged unless the page explicitly describes a story-driven change.",
  "approvals": {"design": true, "text": true},
  "pages": [
    {
      "layout": "text-top",
      "image": "images/page_01.png",
      "characters": ["Elsa"],
      "sentences": ["Elsa has a red cup.", "The sun is up."]
    }
  ]
}
```

字段说明：

- `phase`：`1`–`6` 或 `5.5`，决定 Junior 阶段规则和音素标注范围。
- `coverage_mode`：`new-focus`（默认：给出 `target_graphemes` 时）或 `phase-review`（默认：只给 Phase 时）。
- `target_graphemes`：新授聚焦时必填（P3–P5），最多 2 个；目标规则高频出现，前序规则自然复习。
- `sound_family`：仅 P5.5 必填；例如 `ee`、`air`。一本书只选一个。
- `spelling_rule`：仅 P6 必填；例如 `past-ed`、`ing`、`prefix-un`。一本书只选一个。
- `preteach_words`：故事前供家长带读的核心词/整体认读词，最多 6 个；`bridge_words` 会自动加入其中。
- `character_reference_image`：锁定全部人物后的参考图。每次最终生图都必须作为参考图传入 ImageGen。
- `character_profiles`：每位出场角色一项，必须包含 `name` 和固定外形 `description`。脚本会拒绝漏设主角、具名配角或页面出场人物的资料。
- `characters`：每个故事页实际出现在插图中的角色名单；提示词只注入该名单的固定外形，脚本会拒绝未建档的角色。
- `character_bible`：可选的全局连续性规则；不能替代 `character_profiles`。
- `layout`：每页布局。`text-top` 表示文字在上方、插图在下方；默认（空字符串）表示左侧插图、右侧文字。
- `approvals`：家长一次确认完整文字方案后，将 `design` 与 `text` 同时设为 `true`；两个字段仅为构建兼容，不要求两轮确认。
- `sentences`：每页的句子列表，脚本会自动标注音素。
- 图片路径使用相对于输出 HTML 的相对路径。

## Resources

### references/phonics-phases.md

完整的 Junior P1–P6 规则表：

- 每个阶段的 grapheme、发音、示例词。
- 家长输入识别关键词。
- 高频词/变体词列表。
- 音素标注映射表（供脚本使用）。

在确定阶段和选择词汇时读取此文件。

### assets/book-template.html

儿童绘本风格的 HTML 模板，包含：

- 封面、人物介绍页、家长说明页。
- 家长说明页以中文为主；儿童故事文本和单词本身保持英文。
- 故事内页（每页一句/多句 + 插图区域）。
- 音素圆点样式、打印友好的 A4 横向 CSS。

脚本 `build_book.py` 会使用此模板渲染最终书籍。

### scripts/phonics_marker.py

音素标注工具：

- `mark_sentence(sentence, phase)`：将句子中的每个单词拆分为音素，并生成带圆点的 HTML。
- 内置 P2–P6 的累计 grapheme 映射和高频词列表；P5.5 使用 P5 解码范围。

### scripts/generate_image_prompts.py

插图提示词批量生成脚本：

- 输入：`book_data.json`
- 输出：JSON 列表，每项包含 `filename`、`prompt`、`reference_image`、`output_path`；调用 ImageGen 时必须把 `reference_image` 作为参考图一并传入。
- 用法：

```bash
python3 scripts/generate_image_prompts.py book_data.json --output-dir ./output/images > image_prompts.json
```

生成后，将列表中的每个 `prompt` 与同条目的 `reference_image` 一并传给 ImageGen 工具，图片保存到 `--output-dir` 对应路径，再回填到 `book_data.json` 中。

使用 `--storyboard-4up` 生成可切分的四宫格提示词。家长选择效率模式时，切分并核验后的图可用于最终打印版；否则仅用于预览。

### scripts/split_storyboard.py

将无边框的 2×2 storyboard 精确均分为四张 4:3 图。用于效率模式时，必须在切分后逐格检查安全区、角色一致性和内容对应关系；支持 `--gutter` 处理已知等宽格线、`--start-index` 防止多张 storyboard 的文件名冲突、`--count` 跳过最后一张的空格。

### scripts/build_book.py

书籍构建脚本：

- 输入：`book_data.json`
- 输出：HTML（必选）+ PDF（可选，依赖 weasyprint/playwright）
- 用法：

```bash
python3 scripts/build_book.py book_data.json --output-dir ./output --pdf
```

## Important Constraints

- 目标读者 3-6 岁，故事要简单、有趣、有画面感。
- 人物名作为主角贯穿全书。
- 主题要符合小朋友兴趣，允许使用热门动画/卡通 IP 作为主题灵感。
- 插图风格统一为可爱、简洁、安全的儿童绘本风格。
- 输出时同时提供 HTML（便于预览）和 PDF（便于打印）。
