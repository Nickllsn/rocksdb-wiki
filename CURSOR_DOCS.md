# Cursor @Docs 索引说明

本知识库已配置供 [Cursor @Docs](https://docs.cursor.com/context/%40-symbols/%40-docs) 爬取和索引。

## 添加方式

1. 在 Cursor 中使用 `@Docs`
2. 选择 **Add new doc**
3. 输入以下 URL（**必须使用 docs-index.html，不要用根路径**）：

```
https://nickllsn.github.io/knowledge-base/docs-index.html
```

## 为什么用 docs-index.html？

Docsify 使用客户端渲染（SPA），根路径 `https://nickllsn.github.io/knowledge-base/` 在爬虫首次访问时只有空壳 HTML，实际文档需通过 JavaScript 动态加载。Cursor 爬虫可能无法从根路径发现子页面链接。

`docs-index.html` 是**静态 HTML**，包含 160+ 篇文档的完整链接列表，爬虫可直接解析并逐页抓取。

## 更新索引

新增或删除文档后，运行：

```bash
python3 scripts/generate-docs-index.py
```

然后提交并推送 `docs-index.html` 和 `sitemap.xml`。
