# site-beyondxin

Beyond欣的个人网站，使用 Astro、TypeScript 与原生 CSS 独立维护。

## 本地开发

```sh
pnpm install
pnpm dev
```

提交前运行：

```sh
pnpm check
pnpm build
```

站点内容分工：

- `beyondxin.com`：个人介绍与博客
- `books.beyondxin.com`：读书笔记
- `notes.beyondxin.com`：技术笔记与项目长文
- `github.com/BeyondXinXin`：公开源码

博客直接读取仓库根目录下的 `MyNote/_Blog`。文章默认发布。在 Markdown 文件开头的 frontmatter 中设置 `hidden: true`，下次部署后该文章会从博客列表和 RSS 中移除，详情页也会下线。删除这个字段或设为 `false` 即可恢复发布。
