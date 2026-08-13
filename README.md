# Phonics Decodable Book Generator

一个用于生成儿童自然拼读解码书的 Agent skill，适合 3–6 岁儿童。它可以根据主题、角色和 phonics 阶段生成完整文字方案、图片提示词，并把已准备好的 `book_data.json` 渲染成 HTML；安装可选 PDF 依赖后也可以输出 PDF。

## 给 Agent 安装

把下面的 GitHub skill 路径交给支持 GitHub skill 安装的 Agent：

```text
https://github.com/sokahaha/phonics-decodable-book-generator/tree/main/skills/phonics-decodable-book-generator
```

如果 Agent 使用 Codex 的安装脚本，也可以运行：

```bash
python3 "$HOME/.codex/skills/.system/skill-installer/scripts/install-skill-from-github.py" \
  --url https://github.com/sokahaha/phonics-decodable-book-generator/tree/main/skills/phonics-decodable-book-generator
```

安装完成后，新开一个 Agent 对话，让它读取并使用 `phonics-decodable-book-generator` skill。

## 普通用户下载

在 GitHub 页面点击 **Code → Download ZIP**，解压后将下面这个文件夹复制到你的 Agent skill 目录：

```text
skills/phonics-decodable-book-generator/
```

不要只复制仓库根目录；真正的 skill 根目录是包含 `SKILL.md` 的 `skills/phonics-decodable-book-generator/`。

## 本地运行依赖

核心标注和 HTML 构建依赖 Python 3.10+ 与 Jinja2：

```bash
python3 -m pip install -r requirements.txt
```

可选依赖：

- `Pillow`：四宫格 storyboard 切图。
- `weasyprint` 或 `playwright`：PDF 输出，二选一即可。

```bash
python3 -m pip install Pillow weasyprint
# 或：python3 -m pip install Pillow playwright && playwright install chromium
```

插图生成不是本地脚本自动完成的；需要由宿主 Agent 调用其可用的 ImageGen/图像生成工具，并把生成图片放入 `book_data.json` 指定的相对路径。

## 手动构建

在 skill 目录中执行：

```bash
python3 scripts/generate_image_prompts.py book_data.json --output-dir ./output/images > image_prompts.json
python3 scripts/build_book.py book_data.json --output-dir ./output --pdf
```

四宫格切图：

```bash
python3 scripts/split_storyboard.py storyboard.png \
  --output-dir ./output/images --prefix page --count 4 --aspect-ratio 4:3
```

示例数据和 schema 位于 `scripts/sample_data*.json` 与 `SKILL.md`。最终构建前，`book_data.json` 必须有：

- `approvals.design: true` 与 `approvals.text: true`
- 与故事页一致的 `character_profiles`、`characters` 和 `character_reference_image`
- 对应图片文件的相对路径

## 验证

```bash
python3 -m unittest discover -s scripts -p 'test_*.py' -v
python3 -m compileall -q scripts
```

## 目录结构

```text
skills/phonics-decodable-book-generator/
├── SKILL.md
├── assets/book-template.html
├── references/phonics-phases.md
└── scripts/
    ├── build_book.py
    ├── generate_image_prompts.py
    ├── phonics_marker.py
    └── split_storyboard.py
```

## License

MIT License，详见根目录 `LICENSE`。
