# 印度牙高 VS · 源码分享包（v0.614）

这是一份**独立副本**，改它不会影响原作者线上的站点。你可以随便改、随便部署到你自己的地址。

## 1. 项目是什么

纯静态像素格斗网页游戏，**无构建、无后端、无框架**：

- `index.html` —— 全部游戏本体（HTML + CSS + 一个约 66KB 的内联脚本）
- `sw.js` —— Service Worker，网络优先，断网才回退缓存
- `assets/` —— 图片、音频
- `vendor/peerjs.min.js` —— 联机用的 WebRTC 封装（只在点「联机」时加载）
- `deploy/` —— 部署脚本

## 2. 怎么跑起来

```bash
cd 这个目录
python3 -m http.server 8080
# 浏览器打开 http://127.0.0.1:8080
```

也可以直接双击 `index.html`（file:// 能玩，但没有 Service Worker 和 PWA）。

## 3. 怎么部署到你自己的地址

**Surge（最简单，免费）**

```bash
npm i -g surge
surge login          # 用你自己的邮箱注册
surge . 你的域名.surge.sh
```

**Cloudflare Pages**：新建项目 → 直接上传这个目录。

**任何静态托管**：把目录内容传上去就行，但需要 HTTPS 才能装成 App。

> 部署凭据（`~/.netrc`）不在这个包里，你需要用自己的账号。

## 4. 改之前必须知道的 9 条坑

1. **单文件别超过 600KB**。超过后在手机弱网下会被截断，表现为「有画面但按钮全无反应」——末尾脚本没下完。
2. **音频要同时兼容 `data:` URI 和文件路径**。历史上用 `atob()` 解码外置资源抛异常，被 `catch(_){}` 吞掉，导致整局静音且很难查。
3. **Service Worker 不能用 cache-first**，用户会永久卡在坏版本。必须网络优先；HTML 干脆不缓存，避免出现「新版一会儿有一会儿没」。
4. **外网统计脚本不能写页面级 `<script async>`**，会拖住 `load` 事件让进度条永远转「加载中」。要 `load` 后 `requestIdleCallback` 动态注入。
5. **音频 prefetch 放 `load` 后 600ms**，不要和首屏抢带宽；多个音频文件串行预取，弱网下并行连接容易被掐断。
6. **长按菜单 / 双击缩放**已加固（format-detection、`-webkit-touch-callout:none`、拦截 contextmenu/selectstart/dragstart/gesturestart、多点 touchmove）。**不要拦截单指 touchend**，否则摇杆和连击会坏。
7. **国产浏览器（vivo / QQ）**对重 React 后台类页面：元素能读到但程序化点击完全不生效，只能靠用户手指。
8. **surge.sh 国内链路慢**，同域名下 1KB 的文件也可能要几十秒；vivo 浏览器还会叠一层「网页防护」云端检测。这是网络问题，别去优化代码找原因。
9. **联机两端画布必须用同一套逻辑坐标**（代码里联机时锁 1280×540）。宽度不同会导致「右边地图走不过去」这种诡异 bug。
10. **贴图没加载完不能直接 `return`**。`renderNaiwa` / `renderPotato` 里若直接返回会画出「空气角色」；必须先判 `sprite.complete && sprite.naturalWidth`，没就绪就走通用像素画兜底。
11. **精灵表不要逐帧缩放**。切帧后统一缩放系数、按 bbox 裁切、**底部居中**对齐，否则角色大小会随帧跳动。切表脚本见 `../build-hero-sheet.py`（不在分享包内）。

## 5. 关键机制速查

**音频 sprite**：36 个 mp3 合成 2 个文件，`window.VOICE_SPRITES` 存 `{url, entries:{名字:[起始秒,时长秒]}}`，播放用 `start(when, offset, duration)`。重新生成：

```bash
node build-audio-sprites.mjs   # 需要 ffmpeg
```

**障碍物**：`ARENA_PLATFORMS` 用背景图的**比例坐标**定义花坛和旗台，`arenaPlatforms()` 会换算成像素。人物站上去靠 `Fighter.physics()` 里「下落且 prevY 越过平台顶」的吸附。

**爆头暴击**：`headshot(hitY, hurtbox, band)` —— 命中点必须落在目标身高最上面 26%（奶蛙 32%），并且**攻击者必须比对手高 12px 以上**（奶蛙腾空即可）。暴击伤害 ×1.6、击退 ×1.35、僵直 ×1.25、额外 +6 能量。

**联机**：PeerJS 公共信令 + WebRTC 直连。房主权威：房主跑全部逻辑、每 33ms 发快照；客机发输入、不发逻辑，但**自己的角色跑本地预测**（零延迟手感），对手走插值。

**土豆精灵表**（v0.612 重建）：`assets/img/hero.webp` 是 **8 行 × 4 列 = 32 帧**的横向精灵表（行序：待机 / 奔跑 / 腾空+蹲防 / 受击 / 直拳 / 投掷 / 重击四段 / 倒地），由用户给的 8×4 姿态图按行内 alpha 间隙切分、预乘 alpha 缩放、统一脚底线对齐生成（脚本 `../build-hero-sheet2.py`），`heroFrame()` 负责算行列；奶蛙用 `assets/img/naiwa.png`。两张图任一缺失都会回落到通用像素画，不会崩。

**训练模式**：首页「训练」→ 假人可控血量（`setDummyMaxHp`）、位置重置（`resetDummy`）、右侧数据面板（`refreshTrainingPanel`）显示帧数 / 伤害 / 连段。

## 6. 版本号

首页左下角显示版本，代码里一个常量：

```js
const APP_VERSION = '0.614';
```

小改动递增末位，大版本进位归零。改版本时记得同时改 HTML 里 `#app-version` 的初始文本。

## 7. 素材来源

角色与音效素材的授权说明在原项目的 `assets/audio-licenses.txt` 里（该文件未随此包分发）。自己替换素材时请确认授权。