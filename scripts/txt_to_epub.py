#!/usr/bin/env python3
"""
TXT 转 EPUB 转换脚本
依赖：ebooklib markdownify beautifulsoup4
用法：python txt_to_epub.py <input.txt> [output.epub]
"""

import sys
from pathlib import Path
from ebooklib import epub

def convert_txt_to_epub(input_file: str, output_file: str, title: str = "文档", author: str = "未知"):
    """将 TXT 文件转换为 EPUB 格式"""
    input_path = Path(input_file)
    if not input_path.exists():
        raise FileNotFoundError(f"文件不存在: {input_file}")

    # 读取 TXT 内容
    content = input_path.read_text(encoding="utf-8")

    # 创建 EPUB
    book = epub.EpubBook()
    book.set_identifier('txt_convert')
    book.set_title(title)
    book.set_language('zh')
    book.add_author(author)

    # 分割内容为章节
    lines = content.split('\n')
    chapters = []
    current_chapter = None
    current_content = []
    chapter_count = 0

    for line in lines:
        # 检测章节标题（以 # 开头）
        if line.startswith('# 【') or line.startswith('# '):
            # 保存之前的章节
            if current_chapter is not None:
                chapter_html = f'<html><head><title>{current_chapter}</title></head><body><h1>{current_chapter}</h1><p>' + '</p><p>'.join(current_content) + '</p></body></html>'
                chapter_file = epub.EpubHtml(title=current_chapter, file_name=f'chapter_{chapter_count}.xhtml', lang='zh')
                chapter_file.content = chapter_html
                book.add_item(chapter_file)
                chapters.append(chapter_file)
                chapter_count += 1
                current_content = []

            current_chapter = line.strip().lstrip('# ').strip()
        else:
            if line.strip():
                # 转义 HTML
                escaped_line = line.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
                current_content.append(escaped_line)

    # 保存最后一个章节
    if current_chapter is not None:
        chapter_html = f'<html><head><title>{current_chapter}</title></head><body><h1>{current_chapter}</h1><p>' + '</p><p>'.join(current_content) + '</p></body></html>'
        chapter_file = epub.EpubHtml(title=current_chapter, file_name=f'chapter_{chapter_count}.xhtml', lang='zh')
        chapter_file.content = chapter_html
        book.add_item(chapter_file)
        chapters.append(chapter_file)

    # 添加章节到导航
    book.toc = tuple(chapters)
    book.add_item(epub.EpubNcx())
    book.add_item(epub.EpubNav())

    # 添加默认样式
    style = '''
    body { font-family: sans-serif; padding: 20px; }
    h1 { color: #333; border-bottom: 1px solid #ccc; }
    p { line-height: 1.6; }
    '''
    nav_css = epub.EpubItem(uid="style", file_name="style.css", media_type="text/css", content=style)
    book.add_item(nav_css)
    book.spine = ['nav'] + chapters

    # 保存 EPUB
    epub.write_epub(output_file, book)
    print(f"[OK] 已转换为 EPUB: {output_file}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python txt_to_epub.py <input.txt> [output.epub]")
        sys.exit(1)

    input_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else "output.epub"

    try:
        convert_txt_to_epub(input_file, output_file)
    except Exception as e:
        print(f"[ERROR] 转换失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)