# Lylighte's Home

[Chiri](https://github.com/the3ash/astro-chiri) 主题驱动的个人博客，基于 [Astro](https://astro.build) 构建。

> Chiri is a minimal blog theme built with Astro, offering customization options while preserving its clean aesthetic.

## 分支结构

| 分支 | 用途 |
|---|---|
| `main` | 同步上游 [the3ash/astro-chiri](https://github.com/the3ash/astro-chiri) |
| `personal` | 个人主页，基于上游定期同步更新框架 |

## 从本机发布

在 `personal` 工作目录运行 `pnpm run deploy`。命令会检查类型、构建网站，将本机 `dist/` 打包后经 SSH 上传。工作目录中未提交的内容也会参与构建。推送源码与发布网站分开进行，单独执行 `git push` 不会上线。

首次使用时，在仓库外的 `~/.config/astro-chiri/deploy.json` 配置以下三个字段。使用本机 SSH 配置和已验证的主机密钥，配置文件无需填写密码或密钥。

| 字段 | 含义 |
|---|---|
| `host` | 本机 SSH 配置中的主机别名 |
| `target` | 网站静态根目录的远端绝对路径 |
| `domain` | 站点域名，用于在服务器本机通过 HTTPS 核对首页 |

本机需要 pnpm、Python 3.11+（`python`）和 OpenSSH，Linux 服务器需要 Python 3.11+（`python3`）和 curl。部署用户须能写入站点根目录的父目录。服务器应能在本机 443 端口按域名提供网站，并允许读取符号链接。

首次发布请使用尚不存在的目标路径，或由管理员先迁移既有目录。脚本只管理自己创建的版本链接。文件校验通过后才切换版本，首页检查失败时自动恢复。运行 `pnpm run rollback` 可切回上一版，再次运行可撤销回退。

## 仓库结构

```
.
├── public/                  # 静态资源
│   ├── feeds/               # RSS/Atom 样式
│   ├── fonts/               # 字体文件
│   ├── og/                  # Open Graph 图片
│   ├── screenshots/         # 截图
│   └── katex.min.css        # KaTeX 样式
├── scripts/                 # 工具脚本
│   ├── deploy.py            # 本机构建产物打包与传输
│   ├── activate.py          # 远端校验、切换与回退
│   ├── new-post.ts          # 新建文章
│   ├── update-link-metadata.ts  # 更新链接元数据
│   └── update-theme.ts      # 更新主题
├── src/
│   ├── components/          # Astro 组件
│   │   ├── examples/        # 示例组件
│   │   ├── layout/          # 布局组件
│   │   ├── ui/              # UI 组件
│   │   └── widgets/         # 功能组件
│   ├── content/             # 内容
│   │   ├── about/           # 关于页面
│   │   └── posts/           # 文章
│   ├── layouts/             # 页面布局
│   ├── pages/               # 路由页面
│   │   ├── [...slug].astro  # 动态路由
│   │   ├── index.astro      # 首页
│   │   ├── atom.xml.ts      # Atom Feed
│   │   ├── rss.xml.ts       # RSS Feed
│   │   ├── api/proxy.ts     # API 代理
│   │   └── open-graph/      # OG 图片生成
│   ├── plugins/             # Remark/Rehype 插件
│   ├── styles/              # 全局样式
│   ├── types/               # TypeScript 类型
│   └── utils/               # 工具函数
├── .github/workflows/
│   └── ci.yml               # 上游 main 分支检查，与网站发布无关
├── astro.config.ts          # Astro 配置
├── tsconfig.json            # TypeScript 配置
└── package.json
```

## 命令

| 命令 | 说明 |
|---|---|
| `pnpm dev` | 本地开发 |
| `pnpm build` | 构建生产版本 |
| `pnpm run deploy` | 在本机构建并立即发布 |
| `pnpm run rollback` | 切换到上一版 |
| `pnpm preview` | 预览构建产物 |
| `pnpm new <title>` | 新建文章（`_title` 为草稿） |
| `pnpm update-theme` | 更新主题到最新版 |

## 原始项目

- 主题：**[the3ash/astro-chiri](https://github.com/the3ash/astro-chiri)**
- 演示：https://chiri.the3ash.com/

## License

[MIT](LICENSE)
