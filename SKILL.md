---
name: epub-reader
description: 专门用于读取和解析 EPUB 电子书文件的技能。当用户提到"阅读 epub"、"读取 epub"、"epub 文件"、"epub 转 markdown"、"epub 转换"、"读书报告"、"书籍总结"、"生成读书报告"时，必须使用此技能。此技能可以帮助用户提取 epub 内容、分析书籍结构、转换格式，并自动清理临时文件。
---

# EPUB Reader Skill

专门用于读取和解析 EPUB 电子书文件的技能。

## 核心功能

1. **读取 EPUB**：使用 `ebooklib` 直接读取 EPUB 内容
2. **内容分析**：提取书籍信息（标题、作者、章节结构）
3. **格式转换**：支持将 EPUB 转换为 Markdown 格式
4. **TXT 转 EPUB**：将 TXT 文件转换为 EPUB 格式（新增）
5. **自动清理**：处理完毕后自动删除 C 盘临时文件

## 使用流程

### 1. 检查依赖

确保已安装所需库：
```bash
pip install ebooklib markdownify beautifulsoup4
```

### 2. 读取 EPUB 文件

使用 `ebooklib` 读取 EPUB 文件：

```python
from ebooklib import epub
from pathlib import Path

def read_epub(file_path: str) -> dict:
    book = epub.read_epub(file_path)
    # 提取元数据
    title = book.get_metadata('DC', 'title')[0][0] if book.get_metadata('DC', 'title') else '未知标题'
    author = book.get_metadata('DC', 'creator')[0][0] if book.get_metadata('DC', 'creator') else '未知作者'

    # 提取文档内容
    html_parts = []
    for item in book.get_items_of_type(ebooklib.ITEM_DOCUMENT):
        soup = BeautifulSoup(item.get_content(), 'html.parser')
        body = soup.find('body') or soup
        html_parts.append(str(body))

    return {
        'title': title,
        'author': author,
        'content': '\n\n'.join(html_parts),
        'chapters': len(html_parts)
    }
```

### 3. 转换为 Markdown

使用 `markdownify` 将 HTML 内容转换为 Markdown：

```python
from markdownify import markdownify

def convert_to_markdown(html_content: str) -> str:
    markdown = markdownify(html_content, heading_style='ATX', bullets='-')
    markdown = re.sub(r'\n{3,}', '\n\n', markdown).strip() + '\n'
    return markdown
```

### 4. 内容分析

根据用户需求提供：
- **摘要**：提取书籍主要内容
- **章节导航**：列出书籍章节结构
- **关键词分析**：提取高频词汇
- **读书报告**：生成规范的读书报告

### 5. TXT 转 EPUB（新增功能）

将 TXT 文件转换为 EPUB 格式，适用于将笔记、小说等内容导出为电子书：

```python
from ebooklib import epub

def convert_txt_to_epub(input_file: str, output_file: str, title: str = "文档", author: str = "未知"):
    book = epub.EpubBook()
    book.set_identifier('txt_convert')
    book.set_title(title)
    book.set_language('zh')
    book.add_author(author)

    content = Path(input_file).read_text(encoding="utf-8")
    lines = content.split('\n')
    chapters = []
    current_chapter = None
    current_content = []

    for line in lines:
        if line.startswith('# 【') or line.startswith('# '):
            if current_chapter:
                chapter_file = epub.EpubHtml(title=current_chapter, file_name=f'chapter_{len(chapters)}.xhtml', lang='zh')
                chapter_file.content = f'<html><body><h1>{current_chapter}</h1><p>{"</p><p>".join(current_content)}</p></body></html>'
                book.add_item(chapter_file)
                chapters.append(chapter_file)
            current_chapter = line.strip().lstrip('# ').strip()
            current_content = []
        elif line.strip():
            escaped = line.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
            current_content.append(escaped)

    if current_chapter:
        chapter_file = epub.EpubHtml(title=current_chapter, file_name=f'chapter_{len(chapters)}.xhtml', lang='zh')
        chapter_file.content = f'<html><body><h1>{current_chapter}</h1><p>{"</p><p>".join(current_content)}</p></body></html>'
        book.add_item(chapter_file)
        chapters.append(chapter_file)

    book.toc = tuple(chapters)
    book.add_item(epub.EpubNcx())
    book.add_item(epub.EpubNav())
    book.spine = ['nav'] + chapters

    epub.write_epub(output_file, book)
```

**命令行用法：**
```bash
python D:/Claude-Code/Skills/epub-reader/scripts/txt_to_epub.py <input.txt> [output.epub]
```

### 6. 临时文件清理

处理完毕后自动删除 C 盘临时文件：

```python
import tempfile
import shutil

def cleanup_temp_files():
    temp_dir = tempfile.gettempdir()
    # 清理与 epub 处理相关的临时文件
    for item in Path(temp_dir).glob('*epub*'):
        if item.is_file():
            item.unlink()
        elif item.is_dir():
            shutil.rmtree(item)
```

## 文件保存规则

**重要**：转换后的文件保存位置必须每次询问用户确认，除非用户明确指定保存路径。

## 输出格式示例

### 书籍信息输出
```
书名：《XXX》
作者：XXX
章节数：XX
```

### 摘要输出
```
## 内容摘要

[书籍主要内容摘要]

## 章节结构

1. 第一章：...
2. 第二章：...
...
```

## 注意事项

1. EPUB 文件可能包含图片，需要单独处理
2. 部分 EPUB 编码可能不是 UTF-8，需要处理编码问题
3. 清理临时文件时只删除与 epub 相关的文件，避免误删其他文件
4. 始终遵循用户指定的文件保存位置规则
5. TXT 转 EPUB 功能按 `#` 标题分割章节