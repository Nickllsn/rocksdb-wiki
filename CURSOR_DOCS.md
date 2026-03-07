# Cursor @Docs 索引说明

本知识库使用 Jekyll 构建，文档预渲染为静态 HTML，便于 Cursor @Docs 抓取。

## 重要：必须使用公网 URL

**Cursor Docs 爬虫运行在云端，无法访问局域网或 localhost**。本地预览地址（如 `http://192.168.158.111:4000/`）无法被索引。

请使用 **GitHub Pages 公网地址**，并确保已 `git push` 完成部署。

## 添加方式

各分类可单独添加，使用独立 path：

| 分类 | URL |
|------|-----|
| RocksDB | `https://nickllsn.github.io/knowledge-base/docs/rocksdb-wiki/` |
| 全部文档 | `https://nickllsn.github.io/knowledge-base/docs/` |

## 优势

- **静态 HTML**：无需 JavaScript，爬虫可直接解析
- **分类 path**：按需添加单个分类，减少索引量
- **全量链接**：各分类入口页（如 `/docs/rocksdb-wiki/`）列出全部文档链接，爬虫可据此发现并索引所有子页面
- **sitemap.xml**：自动生成，帮助爬虫发现所有页面
