# GitHub Pages 部署说明

本仓库使用 **Jekyll** 构建，由 GitHub Pages 自动部署。

## 启用 GitHub Pages

1. 打开仓库 **Settings** → **Pages**
2. **Source**：Deploy from a branch
3. **Branch**：master
4. **Folder**：/ (root)

## 访问地址

https://nickllsn.github.io/knowledge-base/

## 目录结构

```
/
├── _config.yml       # Jekyll 配置
├── _layouts/         # 布局模板
├── index.md          # 首页
├── docs/
│   ├── index.md      # 文档中心
│   ├── rocksdb/      # RocksDB（submodule）
│   ├── rocksdb-readme.md  # RocksDB 分类页
│   └── mysql/        # MySQL（待添加）
└── Gemfile           # 依赖
```

## 本地预览

```bash
bundle install
bundle exec jekyll serve
```

## 更新 RocksDB 文档

```bash
git submodule update --remote docs/rocksdb-wiki
git add docs/rocksdb-wiki
git commit -m "Update RocksDB wiki"
git push
```
