# 印度牙高 VS — 交接说明（给 WorkBuddy）

> 像素格斗网页游戏，纯静态站点，无构建、无后端。改完直接把文件覆盖上传即可。

## 1. 现状

| 项 | 值 |
| --- | --- |
| 线上地址 | https://india-vs2.surge.sh （Surge，主用） |
| 备用地址 | https://india-vs.pages.dev （Cloudflare，**旧版未同步**） |
| 源目录 | 本交接包根目录（原位置：手机 proot 里 `/root/workspace/india-vs-site`） |
| 首屏体积 | index.html 约 104KB（gzip 约 29KB），资源全部外置 |
| 音频 | 36 段合成 2 个 sprite（sfx 45KB / voice 76KB） |

## 2. 目录结构

```
index.html              游戏本体（HTML + CSS + 一个 66KB 的内联脚本，无外链依赖）
sw.js                   Service Worker，网络优先，断网才回退缓存（CACHE = india-vs-v7）
manifest.webmanifest    PWA 信息（全屏、锁横屏）
assets/audio/           36 个原始 mp3 + sprite-sfx.mp3 + sprite-voice.mp3
assets/img/             5 张 png 素材
icons/                  PWA 图标
build-audio-sprites.mjs 用 ffmpeg 把 36 个 mp3 合成 2 个 sprite，并生成时间轴
deploy/                 各平台部署脚本（surge / cloudflare / github）
```

## 3. 本地预览

改完直接开 `index.html` 也能玩（file:// 可用），但要测 PWA 与音频解码需起 http：

```bash
python3 -m http.server 8080
# 手机浏览器打开 http://127.0.0.1:8080
```

## 4. 部署

**Surge（当前主用）**，凭据在 `~/.netrc`，必须在手机 proot 环境里执行：

```bash
script -qec "surge . india-vs2.surge.sh" /dev/null
```

注意：部署前把 `index.html.bak*` 这类大备份移出目录，否则一起上传。

## 5. 必须知道的坑（都是真踩过的）

1. **单文件不要超过 600KB**。657KB 版本在手机网络下会被截断，表现为「有画面但所有按钮无响应」——末尾的游戏脚本没下载完。
2. **音频必须同时兼容 `data:` URI 与文件路径**。历史上用 `atob()` 解码外置资源抛异常，被 `catch(_){}` 吞掉，导致整局静音。
3. **Service Worker 不能用 cache-first**，用户会永久卡在坏版本。必须是网络优先；坏缓存用「自毁 SW」（清 caches + unregister + navigate 重载）清一次。
4. **外网统计脚本绝不能写页面级 `<script async>`**。`busuanzi.ibruce.info` 和 `gc.zgo.at` 会拖住 `load` 事件，弱网下表现为进度条永远转「加载中」。正确做法：`load` 后 `requestIdleCallback` 动态注入（index.html 末尾已有实现）。
5. **音频 prefetch 放在 `load` 后 600ms**，不要和首屏抢带宽；两个 sprite 串行预取，并行在弱网下容易被掐断。
6. **长按菜单 / 双击缩放**已加固（format-detection、`-webkit-touch-callout:none`、拦截 contextmenu/selectstart/dragstart/gesturestart、多点 touchmove）。**不要拦截单指 touchend**，否则摇杆和连击会坏。
7. **国产浏览器（vivo / QQ）**对重 React 后台类页面：元素能读到但程序化点击（accessibility action）完全不生效，只能靠用户手指操作。
8. **surge.sh 在国内链路慢**：同域名下 1KB 的 sw.js 也可能要几十秒，vivo 浏览器还会加一层「网页防护」云端检测。这不是页面问题，别去优化代码找原因。
9. **vivo 浏览器打不开 pages.dev**（被内置加速服务误拦）。

## 6. 音频 sprite 的数据结构

`index.html` 里：

```js
window.VOICE_SPRITES = {
  sfx:   { url: 'assets/audio/sprite-sfx.mp3?v=7',   entries: { sfx_hit: [4.344, 0.287], ... } },
  voice: { url: 'assets/audio/sprite-voice.mp3?v=7', entries: { zhang_intro: [17.059, 0.34], ... } }
};
```

`entries[name] = [起始秒, 时长秒]`，播放用：

```js
source.start(when, entry.start, entry.duration + 0.03);
```

要新增/替换音频时，把新 mp3 放进 `assets/audio/`，跑 `node build-audio-sprites.mjs`（需 ffmpeg），
再把输出的 JSON 覆盖到 `VOICE_SPRITES`，并把 `?v=` 版本号 +1。

段间固定 100ms 静音，mp3 编码器整体延迟实测约 50ms，落在静音段内，无需补偿 offset。

## 7. 可以接着做的事（建议）

- 把最新版同步到 Cloudflare Pages（当前还是 653KB 旧版）
- 首屏再瘦身：把 66KB 内联脚本外置成 `game.js`，让 HTML 先渲染
- 加个「点击开始」的封面页，AudioContext 解锁更自然
- 竖屏适配（目前锁横屏）
- 记录最高分 / 连击统计到 localStorage

## 8. 分工提醒

- WorkBuddy 可以改这份代码、生成新素材、写新版本。
- **部署这一步需要在手机 proot 环境里跑 surge 命令**，改完把文件交回给 DSH 部署，或改走 GitHub Pages。