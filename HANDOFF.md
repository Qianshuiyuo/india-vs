# 印度牙高 VS · 项目交接

> 最后更新：2026-12-07 · 版本 **v0.613**（土豆动作帧重建 + 重击/跳跃落地帧） · 分享包已同步（share-v0.613.zip / 交接说明-v0.613.docx）

## 线上地址（两个都在跑）

| 地址 | 平台 | 国内直连 | 备注 |
|---|---|---|---|
| https://qianshuiyuo.github.io/india-vs/ | GitHub Pages | ✓ 可用（1.6–2.7s） | 主站 |
| https://india-vs2.surge.sh | surge.sh | 时通时断（Linode 美国 IP 易被墙） | 备用 |

## 部署命令

```bash
cd /root/workspace/india-vs-site

# GitHub Pages（主）
GH_TOKEN=<token> GH_USER=Qianshuiyuo bash deploy/github.sh india-vs

# surge（备用）—— netrc 交互已失效，用 token 环境变量
TOK=$(awk '/password/{print $2}' ~/.netrc)
SURGE_LOGIN=473799580@qq.com SURGE_TOKEN="$TOK" surge . india-vs2.surge.sh
```

## 三个必须记住的坑

1. **CNAME 污染**：surge 每次部署都会在目录里生成 `CNAME`（内容是 `india-vs.surge.sh`）。推到 GitHub Pages 前**必须 `rm -f CNAME`**，否则 GitHub 会把站点绑到 surge 域名，表现是"打开是旧版/角色不对/奶蛙消失"。
2. **sw.js 必须网络优先**，HTML 不进缓存，否则用户永久卡旧版。当前 CACHE=`india-vs-v9`。
3. **贴图未加载要回退**：`renderNaiwa` / `renderPotato` 内部如果直接 `return` 会画出"空气"角色。分支里必须先判断 `sprite.complete && sprite.naturalWidth` 再进专用渲染，否则走通用像素画。

## 角色贴图现状

- `assets/img/hero.webp`（202KB，1024×1600）— **8 行 × 4 列 = 32 帧**精灵表，来自用户提供的 `ref-char.png`（黑衣胖脸梗角色，昵称"土豆"），v0.612 按行内 alpha 间隙重切+预乘 alpha+脚底线对齐。行序：待机 / 奔跑 / 腾空+蹲防 / 受击 / 直拳 / 投掷地球仪 / 重击四段（起跳→滞空→下砸→落地）/ 倒地。v0.614 按用户指认把重击改到倒数第二行，落地缓冲帧也取这一行第 4 帧。
- `assets/img/naiwa.png`（79KB）— 奶蛙精灵图。
- `potatoSprite` → hero.webp；`naiwaSprite` → naiwa.png。

## 重新抠图 / 换素材的脚本

```bash
python3 /root/workspace/build-hero-sheet.py    # 8x4 网格切分 → 去边 → 归一化 → 拼表
```
规则：统一缩放系数（不要逐帧缩放，否则角色大小跳动）、按角色 bbox 裁切后**底部居中**对齐。

## 生图 / 看图工具（火山方舟）

- API Key 在用户处（聊天记录里出现过 `ark-` 开头的一串，已提示轮换）
- 可用模型：`doubao-seedream-5-0-flash-260915`（图片生成，约 ¥0.22/张）；`doubao-seed-2-1-lite-260915`（视觉理解，看一张图约 ¥0.002）
- 脚本：
  - `gen-char.mjs` — 图生图批量出姿态（`ARK_KEY` `ARK_MODEL` `ARK_REF` `ARK_OUT`）
  - `gen-potato.mjs` — 纯文生图
  - `see.mjs` — **看图**：`ARK_KEY=xxx node see.mjs <图> "问题"`，用于核对角色一致性
- 已开通：Seedream 5.0 Flash、Seed 2.1 Lite。Pro/Turbo 系列账号无权限。

## 待办

- [x] 验收：奶蛙是否正常显示、土豆 32 帧是否是你给的图里那个角色（无头自检通过：v0.611、44 个按钮、选人→地图→战斗全部可进，0 报错）
- [x] 分享包已按 v0.611 重出：`/sdcard/Download/DSH-Go/india-vs-share-v0.611/` + `.zip`（917KB）+ `印度牙高VS-交接说明-v0.611.docx`
- [ ] 若要彻底摆脱 surge 依赖，可只保留 GitHub Pages
- [ ] GH token 与 Ark key 用完后轮换

## 自检 / 出包命令

```bash
cd /root/workspace/india-vs-site

# 无头冒烟测试（需要 jsdom，本机在 /tmp/jsd/node_modules）
cd /tmp/jsd && node /root/workspace/india-vs-site/deploy/smoke.mjs /root/workspace/india-vs-site/index.html
# 期望：version v0.611、buttons 44、battleShown shown、errors none

# 出分享包 + 交接文档（版本号自动读 index.html 的 APP_VERSION）
python3 /root/workspace/india-vs-site/deploy/make-share.py
python3 /root/workspace/india-vs-site/deploy/make-handoff-doc.py
```

## 源目录

`/root/workspace/india-vs-site`（1.3M）· 备份 `/root/workspace/india-vs-backups/`
