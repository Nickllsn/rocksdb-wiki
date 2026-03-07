# GitHub Pages 部署说明

本仓库已配置为使用 [Docsify](https://docsify.js.org/) 在 GitHub Pages 上展示文档。

## 启用 GitHub Pages

1. 打开仓库：https://github.com/Nickllsn/knowledge-base
2. 进入 **Settings** → **Pages**（在左侧 "Code and automation" 下）
3. 在 **Build and deployment** 中：
   - **Source** 选择 **Deploy from a branch**
   - **Branch** 选择 `master`（或你的主分支）
   - **Folder** 选择 **/ (root)**
4. 点击 **Save**

## 访问地址

部署完成后，站点将发布在：

**https://nickllsn.github.io/knowledge-base/**

首次部署可能需要几分钟生效。

## 目录结构

```
/
├── index.html          # Docsify 入口
├── README.md           # 首页
├── _sidebar.md         # 侧边栏导航
├── .nojekyll
├── docs/
│   └── rocksdb/        # RocksDB 文档
│       ├── Home.md
│       └── ...
└── (后续可添加 docs/mysql/, docs/redis/ 等)
```

## 已添加的文件

| 文件 | 说明 |
|------|------|
| `index.html` | Docsify 入口，配置了侧边栏、搜索等 |
| `README.md` | 首页，文档分类导航 |
| `_sidebar.md` | 侧边栏导航 |
| `.nojekyll` | 禁用 Jekyll，确保以静态文件方式部署 |

## 使用自定义域名

若使用自定义域名，需修改 `index.html` 中的 `basePath`：

```javascript
basePath: '/',  // 根路径
```

## Cursor @Docs 索引

供 Cursor AI 索引文档时，请添加：`https://nickllsn.github.io/knowledge-base/docs-index.html`（详见 [CURSOR_DOCS.md](CURSOR_DOCS.md)）

## 本地预览

```bash
npx docsify-cli serve .
```

浏览器访问 http://localhost:3000
