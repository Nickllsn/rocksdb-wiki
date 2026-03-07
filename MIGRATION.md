# 迁移指南：Docsify → Jekyll + Submodule

## 变更说明

1. **Jekyll**：使用 Jekyll 替代 Docsify，文档由 Markdown 预渲染为静态 HTML
2. **RocksDB 文档**：通过 git submodule 跟踪 [EighteenZi/rocksdb_wiki](https://github.com/EighteenZi/rocksdb_wiki)（RocksDB 官方 wiki 镜像）
3. **分类 path**：各分类独立 URL，便于 Cursor @Docs 按需抓取
   - RocksDB: `/knowledge-base/docs/rocksdb-wiki/`
   - MySQL: `/knowledge-base/docs/mysql/`

## 迁移步骤

### 1. Submodule 已添加

RocksDB 文档已通过 submodule 引入。更新 submodule：`git submodule update --remote docs/rocksdb-wiki`

### 2. 移除 Docsify 相关文件

```bash
git rm index.html _sidebar.md docs-index.html sitemap.xml scripts/generate-docs-index.py
```

### 3. 提交并推送

```bash
git add .
git commit -m "Migrate to Jekyll, add RocksDB wiki as submodule"
git push origin master
```

### 4. 更新 submodule（后续）

```bash
cd docs/rocksdb-wiki
git pull origin master
cd ../..
git add docs/rocksdb-wiki
git commit -m "Update RocksDB wiki submodule"
git push
```

## Cursor @Docs 使用

各分类可单独添加：

| 分类 | URL |
|------|-----|
| RocksDB | `https://nickllsn.github.io/knowledge-base/docs/rocksdb-wiki/` |
| 全部文档 | `https://nickllsn.github.io/knowledge-base/docs/` |

静态 HTML 无需 JavaScript，爬虫可直接抓取。
