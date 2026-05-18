# 航空企业网站模板

这是一个多页面双语企业网站模板，适合航空类展示项目。

## 结构说明

- `index.html` - 首页
- `about.html` - 关于我们
- `services.html` - 服务
- `news.html` - 新闻
- `contact.html` - 联系我们
- `styles.css` - 全局样式
- `scripts.js` - 中英语言切换脚本

## 使用方式

1. 在项目根目录打开 `index.html` 进行浏览器预览，或使用本地静态服务器：

```bash
# 在项目目录运行（Python 3）
python -m http.server 8000
# 然后打开 http://localhost:8000/airline_site/index.html
```

2. 在页面顶部点击 `中文` / `EN` 切换语言，或在链接后添加 `?lang=en`。

## 如何更新内容与图片（推荐流程）

- 文本内容集中在 `content.json`（中 / 英），直接编辑该文件后刷新页面即可生效。
- 图片资源放在 `assets/` 目录，替换对应的 SVG/PNG/JPG 文件即可（比如 `assets/logo.svg`、`assets/hero.svg`、`assets/cert.svg`、`assets/map.svg`）。
- 若要新增证书或其它图片，放到 `assets/` 并在 `index.html` 或 `about.html` 中添加对应的 `img` 标签。

## 简单编辑与发布建议

- 开发时：在本地编辑 `content.json` 与 `assets/`，用浏览器预览并确认语言切换正常。
- 线上发布：将 `airline_site/` 目录部署到任意静态主机（GitHub Pages、Netlify、Vercel、nginx 等）。
- 版本控制：建议使用 Git 管理 `content.json` 与 `assets/`，便于回滚与多人协作。

如果你需要，我可以：
- 把 `content.json` 转成更易管理的 Markdown 表单或面板格式；
- 帮你生成更多风格统一的占位 svg 图片或替换为公司真实素材；
- 添加一个简单的脚本把 `content.json` 导出成多语言 CSV，便于翻译校对。
