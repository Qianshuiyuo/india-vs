# 印度牙高 VS · 网站版

**主地址：https://qianshuiyuo.github.io/india-vs/**（GitHub Pages，国内直连 1.6–2.7s）

备用：https://india-vs2.surge.sh（surge.sh，Linode 美国 IP，国内时通时断）

单文件像素格斗游戏做成了可直接上线的静态站点：无构建、无后端；素材（图片、音效、语音 sprite）放在 `assets/`，`index.html` 只保留 ~136KB 的逻辑与界面。

## 文件

| 文件 | 作用 |
| --- | --- |
| `index.html` | 游戏本体（原第五版 + PWA 元信息 + Service Worker 注册） |
| `manifest.webmanifest` | 安装信息：全屏、锁横屏、主题色、图标 |
| `sw.js` | 离线缓存，第二次打开断网也能玩 |
| `icons/` | 192 / 512 / maskable / iOS 主屏图标 |
| `serve.sh` | 本地起一个静态服务器（手机浏览器直接访问） |

## 本地跑

```bash
./serve.sh          # 默认 8080 端口
# 手机浏览器打开 http://127.0.0.1:8080
```

`file://` 直接双击也能玩，只是没有离线缓存和「添加到主屏幕」。

## 上线（任选其一）

- **GitHub Pages**：新建仓库 → 上传本目录全部文件 → Settings → Pages → Source 选 `main / (root)` → 网址 `https://<用户名>.github.io/<仓库>/`
- **Cloudflare Pages**：Workers & Pages → Create → Pages → Upload assets → 拖入本目录
- **Netlify**：app.netlify.com/drop，把本目录拖进去，秒出网址
- **任意虚拟主机 / 对象存储**：把本目录内容传到网站根目录即可，需要 https 才能装成 App

## 手机安装

安卓 Chrome：打开网址 → 菜单 → 「添加到主屏幕」/「安装应用」，之后全屏横屏启动，跟原生游戏一样。
iOS Safari：分享 → 「添加到主屏幕」。

## 访问统计

两套并行，互不影响：

| 方式 | 位置 | 能看到 |
| --- | --- | --- |
| **GoatCounter** | https://india-vs.goatcounter.com | 访问量、热门路径、来源、浏览器、系统、时间趋势（国家/语言需在 Settings 里打开） |
| **busuanzi** | 首页底部一行小字 | 累计 PV / UV 数字 |

GoatCounter 账号：`473799580@qq.com` / `Gc-WMXgIIiJdrxIh3`，邮箱已验证。
脚本是这一行（已注入 `index.html`，异步加载，不影响游戏）：

```html
<script data-goatcounter="https://india-vs.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
```

Cloudflare Web Analytics 放弃了：它需要手动建 API Token，而 Cloudflare 新版后台在国产手机浏览器里渲染不全、按钮点不动，OAuth 也拿不到 analytics 权限。

## 说明

- 必须 https 才能注册 Service Worker（离线）与安装；`http://127.0.0.1` 属于例外，本地调试可用。
- 游戏是横屏设计，竖屏会提示旋转。
- 原始音频授权说明保留在 `index.html` 末尾的 HTML 注释里。

## 音频 sprite（v7）

36 个 mp3 已合并成 2 个 sprite，手机端音频请求数从 36 降到 2：

| 文件 | 内容 | 大小 |
| --- | --- | --- |
| `assets/audio/sprite-sfx.mp3` | 9 个战斗音效 | 45KB |
| `assets/audio/sprite-voice.mp3` | 27 条角色语音 | 76KB |

- 生成：`node build-audio-sprites.mjs`（需要 ffmpeg；统一 22050Hz mono / 32kbps，段间 100ms 静音）
- 时间轴写在 `index.html` 的 `window.VOICE_SPRITES`，播放时用 `AudioBufferSourceNode.start(when, offset, duration)` 切片
- 页面加载即 `audio.prefetch()` 预取，点击解锁后只剩解码，不再逐文件等网络
- `sw.js` 为网络优先策略，断网才回退缓存；改版时同步改 `CACHE` 版本号与 sprite 的 `?v=` 参数
