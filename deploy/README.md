# 部署到公网

站点是纯静态的，两种方式都免费，任选其一。

## 方式 A：Cloudflare Pages（推荐，国内可访问，速度中等）

1. 登录 dash.cloudflare.com → 右上头像 → My Profile → API Tokens → Create Token
2. 用模板「Edit Cloudflare Workers」或自定义，权限给 `Account` → `Cloudflare Pages` → `Edit`
3. 拿到 token，再在账号首页右侧复制 **Account ID**
4. 执行：

```bash
cd /root/workspace/india-vs-site
CLOUDFLARE_API_TOKEN=你的token CLOUDFLARE_ACCOUNT_ID=你的accountid ./deploy/cloudflare.sh
```

得到 `https://india-vs.pages.dev`，可直接群发。

## 方式 B：GitHub Pages（需要 GitHub 账号）

1. github.com → Settings → Developer settings → Personal access tokens → Tokens (classic)
2. 勾选 `repo` 权限，生成 token
3. 执行：

```bash
cd /root/workspace/india-vs-site
GH_TOKEN=ghp_xxx GH_USER=你的用户名 ./deploy/github.sh
```

得到 `https://你的用户名.github.io/india-vs/`。

## 方式 C：完全不碰命令行

打开 app.netlify.com/drop，把 `/sdcard/Download/DSH-Go/印度牙高VS-网站版.zip` 上传（手机浏览器可选择文件），
登录后即可得到 `https://xxx.netlify.app`。

## 上线后

- 手机浏览器打开网址 → 菜单 → 添加到主屏幕，全屏横屏启动，和 App 一样
- Service Worker 生效，第二次起断网可玩
- 换绑自定义域名在平台后台 Domains 里加，不需要改代码
