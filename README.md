# epub-reader

EPUB 电子书阅读与转换工具集。

## 功能

| 脚本 | 功能 | 用法 |
|------|------|------|
| `epub_to_md.py` | EPUB 转 Markdown | `python epub_to_md.py <input.epub> [output.md]` |
| `txt_to_epub.py` | TXT 转 EPUB | `python txt_to_epub.py <input.txt> [output.epub]` |

## 安装依赖

```bash
pip install ebooklib markdownify beautifulsoup4
```

## epub_to_md.py

将 EPUB 文件转换为 Markdown 格式，支持：
- 自动提取书籍元数据（标题、作者）
- 保留图片并导出到 media 目录
- 转换 HTML 为 Markdown 格式

### 命令行用法

```bash
# 输出到文件
python epub_to_md.py book.epub output.md

# 输出到标准输出
python epub_to_md.py book.epub
```

## txt_to_epub.py

将 TXT 文件转换为 EPUB 格式，适用于：
- 笔记导出为电子书
- 小说整理发布

### 格式要求

TXT 文件中使用 `#` 开头的行作为章节标题：

```
# 第一章 标题
内容...

# 第二章 标题
内容...
```

### 命令行用法

```bash
# 指定输出文件名
python txt_to_epub.py notes.txt mybook.epub

# 使用默认输出文件名
python txt_to_epub.py notes.txt
```

## 作为 Claude Skill 使用

将 `SKILL.md` 内容配置到 Claude Code 的自定义技能中，即可通过自然语言调用：

- "阅读这个 epub 文件"
- "将 epub 转换为 markdown"
- "生成读书报告"
- "将 TXT 转换为 epub"

## 文件结构

```
epub-reader/
├── SKILL.md           # Claude Skill 配置
├── README.md          # 本文档
├── references/        # 参考资料
└── scripts/
    ├── epub_to_md.py  # EPUB 转 Markdown
    ├── txt_to_epub.py # TXT 转 EPUB
    └── README.md      # 脚本说明
```

## License

MIT