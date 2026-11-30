# 部署（GitHub Pages）

站点：https://yushi-design156.github.io/lunar-power/

## 为什么会 404 过一次

Pages 的源是 **main 分支 / 根目录**（不是 `/docs`）。根目录当时没有 `index.html`，Jekyll 就把 `README.md` 渲染成首页——所以公网打开看到的是 README 里的模拟器标题，而 `docs/index.html` 的报告根本没被发布。

## 现在怎么发

1. `python3 scripts/landing.py` 生成 `docs/index.html`（数字全部从 `out/*.json` 读，不手写）
2. `cp docs/index.html index.html` —— 根目录那份才是线上文件
3. 根目录和 `docs/` 都保留 `.nojekyll`（关闭 Jekyll，避免 README/主题注入）
4. `git push origin main`，等 60–90 秒构建

## 自检

```bash
curl -s -o /dev/null -w '%{http_code}\n' https://yushi-design156.github.io/lunar-power/
curl -s https://yushi-design156.github.io/lunar-power/ | grep -o '<title>[^<]*'
```

期望：`200`，标题含「地面站过境丢失报告 v1.0」。

## 不用做的事

- 不需要 `gh auth login`：推送走 SSH（`~/.ssh/config` 已把 github.com 钉到 140.82.113.4）
- 不需要 gh-pages 分支：根目录直发，`gh-pages` 已删
