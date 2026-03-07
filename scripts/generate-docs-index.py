#!/usr/bin/env python3
"""生成 docs-index.html 和 sitemap.xml，供 Cursor Docs 等爬虫发现和索引文档"""

from pathlib import Path
from urllib.parse import quote

BASE_URL = "https://nickllsn.github.io/knowledge-base"
DOCS_DIR = Path(__file__).parent.parent / "docs" / "rocksdb"
OUTPUT_HTML = Path(__file__).parent.parent / "docs-index.html"
OUTPUT_SITEMAP = Path(__file__).parent.parent / "sitemap.xml"

EXCLUDE = {"_Footer", "poc", "poc.html", "poc-test", "log_format.txt", "testpoc.html", "This-is-a-test"}


def get_doc_slugs():
    """获取所有文档的 slug（不含 .md）"""
    slugs = []
    for f in sorted(DOCS_DIR.glob("*.md")):
        slug = f.stem
        if slug not in EXCLUDE:
            slugs.append(slug)
    return slugs


def slug_to_title(slug):
    """将 slug 转为可读标题"""
    return slug.replace("-", " ").replace("_", " ").replace("  ", " ").title()


def main():
    slugs = get_doc_slugs()
    
    # docs-index.html
    html_parts = [
        '<!DOCTYPE html>',
        '<html lang="zh-CN">',
        '<head>',
        '  <meta charset="UTF-8">',
        '  <meta name="viewport" content="width=device-width, initial-scale=1.0">',
        '  <title>RocksDB 文档索引 - Cursor Docs</title>',
        '  <meta name="description" content="RocksDB 技术文档完整索引，供 Cursor @Docs 等工具爬取">',
        '  <link rel="sitemap" type="application/xml" href="sitemap.xml">',
        '</head>',
        '<body>',
        '  <h1>RocksDB 文档索引</h1>',
        '  <p>本页列出所有 RocksDB 文档链接，供 <a href="https://docs.cursor.com/context/%40-symbols/%40-docs">Cursor @Docs</a> 等爬虫发现和索引。</p>',
        '  <p><strong>在 Cursor 中添加：</strong> <code>@Docs</code> → Add new doc → <code>https://nickllsn.github.io/knowledge-base/docs-index.html</code></p>',
        '  <h2>文档列表</h2>',
        '  <ul>',
    ]
    
    for slug in slugs:
        url = f"{BASE_URL}/#/docs/rocksdb/{slug}"
        title = slug_to_title(slug)
        html_parts.append(f'    <li><a href="{url}">{title}</a></li>')
    
    html_parts.extend([
        '  </ul>',
        f'  <p><em>共 {len(slugs)} 篇文档</em></p>',
        '</body>',
        '</html>',
    ])
    
    OUTPUT_HTML.write_text("\n".join(html_parts), encoding="utf-8")
    print(f"Generated {OUTPUT_HTML} with {len(slugs)} doc links")
    
    # sitemap.xml
    sitemap_parts = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
        f'  <url><loc>{BASE_URL}/</loc><priority>1.0</priority></url>',
        f'  <url><loc>{BASE_URL}/docs-index.html</loc><priority>0.9</priority></url>',
    ]
    for slug in slugs:
        url = f"{BASE_URL}/#/docs/rocksdb/{quote(slug, safe='')}"
        sitemap_parts.append(f'  <url><loc>{url}</loc><priority>0.8</priority></url>')
    sitemap_parts.append('</urlset>')
    
    OUTPUT_SITEMAP.write_text("\n".join(sitemap_parts), encoding="utf-8")
    print(f"Generated {OUTPUT_SITEMAP}")


if __name__ == "__main__":
    main()
