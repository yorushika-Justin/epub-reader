#!/usr/bin/env python3
"""
EPUB 转 Markdown 转换脚本
依赖：ebooklib markdownify beautifulsoup4
安装：pip install ebooklib markdownify beautifulsoup4
"""

import re
import sys
import tempfile
import shutil
from pathlib import Path
from urllib.parse import unquote
from typing import Optional

try:
    from ebooklib import epub
    from markdownify import markdownify
    from bs4 import BeautifulSoup
except ImportError as e:
    print(f"[ERROR] 缺少依赖库: {e.name}")
    print(f"请运行: pip install ebooklib markdownify beautifulsoup4")
    sys.exit(1)


def convert_epub_to_md(input_file: str, output_file: Optional[str] = None) -> str:
    """
    将 EPUB 文件转换为 Markdown 格式

    Args:
        input_file: EPUB 文件路径
        output_file: 输出 Markdown 文件路径（可选）

    Returns:
        转换后的 Markdown 文本内容
    """
    input_path = Path(input_file)
    if not input_path.exists():
        raise FileNotFoundError(f"文件不存在: {input_file}")

    # 创建临时目录存放图片
    temp_dir = Path(tempfile.mkdtemp())
    media_dir = temp_dir / "media"
    media_dir.mkdir(exist_ok=True)

    try:
        # 读取 EPUB
        book = epub.read_epub(str(input_path))

        # 提取图片
        img_map: dict[str, str] = {}
        index = 0
        for item in book.get_items_of_type(ebooklib.ITEM_IMAGE):
            index += 1
            ext = Path(item.file_name).suffix or ".bin"
            filename = f"image_{index:03d}{ext}"
            (media_dir / filename).write_bytes(item.get_content())
            img_map[item.file_name] = filename
            img_map[Path(item.file_name).name] = filename

        # 提取文档内容
        html_parts: list[str] = []
        spine_ids = [sid for sid, _ in book.spine]
        id_to_item = {it.get_id(): it for it in book.get_items_of_type(ebooklib.ITEM_DOCUMENT)}

        for sid in spine_ids:
            item = id_to_item.get(sid)
            if item is None:
                continue
            soup = BeautifulSoup(item.get_content(), "html.parser")

            # 替换图片路径
            for img in soup.find_all("img"):
                src = img.get("src", "")
                if not src:
                    continue
                candidates = [src, Path(src).name, unquote(src), Path(unquote(src)).name]
                resolved = next((img_map.get(c) for c in candidates if c in img_map), None)
                if resolved:
                    img["src"] = f"./media/{resolved}"

            body = soup.find("body") or soup
            html_parts.append(str(body))

        # 合并并转换
        combined_html = "\n\n".join(html_parts)
        markdown = markdownify(combined_html, heading_style="ATX", bullets="-")
        markdown = re.sub(r"\n{3,}", "\n\n", markdown).strip() + "\n"

        # 提取元数据
        title = "未知标题"
        author = "未知作者"
        if book.get_metadata('DC', 'title'):
            title = book.get_metadata('DC', 'title')[0][0]
        if book.get_metadata('DC', 'creator'):
            author = book.get_metadata('DC', 'creator')[0][0]

        # 添加元数据头
        header = f"# {title}\n\n**作者**: {author}\n\n---\n\n"
        markdown = header + markdown

        # 保存文件
        if output_file:
            Path(output_file).write_text(markdown, encoding="utf-8")

        return markdown

    finally:
        # 清理临时目录
        shutil.rmtree(temp_dir, ignore_errors=True)


def get_epub_info(input_file: str) -> dict:
    """
    获取 EPUB 文件的基本信息

    Returns:
        包含 title, author, chapter_count 的字典
    """
    book = epub.read_epub(input_file)

    title = "未知标题"
    author = "未知作者"
    chapter_count = 0

    if book.get_metadata('DC', 'title'):
        title = book.get_metadata('DC', 'title')[0][0]
    if book.get_metadata('DC', 'creator'):
        author = book.get_metadata('DC', 'creator')[0][0]

    # 统计章节数
    chapter_count = len([it for it in book.get_items_of_type(ebooklib.ITEM_DOCUMENT)])

    return {
        'title': title,
        'author': author,
        'chapter_count': chapter_count
    }


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python epub_to_md.py <input.epub> [output.md]")
        sys.exit(1)

    input_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else None

    try:
        result = convert_epub_to_md(input_file, output_file)
        if output_file:
            print(f"[OK] 已转换并保存到: {output_file}")
        else:
            print(result)
    except Exception as e:
        print(f"[ERROR] 转换失败: {e}")
        sys.exit(1)