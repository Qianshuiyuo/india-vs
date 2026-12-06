#!/usr/bin/env python3
# 生成《印度牙高VS-交接说明-v<VERSION>.docx》
import re, sys, os
from docx import Document
from docx.shared import Pt, RGBColor
from docx.oxml.ns import qn
from docx.enum.text import WD_ALIGN_PARAGRAPH

SITE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = '/sdcard/Download/DSH-Go'
V = sys.argv[1] if len(sys.argv) > 1 else re.search(
    r"APP_VERSION = '([0-9.]+)'", open(os.path.join(SITE, 'index.html'), encoding='utf-8').read()).group(1)

doc = Document()
st = doc.styles['Normal']
st.font.name = 'Segoe UI'
st.font.size = Pt(10.5)
st.element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')
for s in ('Title', 'Heading 1', 'Heading 2'):
    f = doc.styles[s].font
    f.name = 'Segoe UI'
    doc.styles[s].element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')

def code(text):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.font.name = 'Consolas'
    r.font.size = Pt(9.5)
    r.element.rPr.rFonts.set(qn('w:eastAsia'), 'Consolas')
    r.font.color.rgb = RGBColor(0x33, 0x33, 0x33)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.left_indent = Pt(12)
    return p

def h1(t): doc.add_heading(t, level=1)
def p(t): 
    par = doc.add_paragraph(t)
    par.paragraph_format.space_after = Pt(4)
    return par

doc.add_heading('印度牙高 VS · 源码交接说明', 0)
par = doc.add_paragraph(f'版本 v{V} · 纯静态像素格斗网页游戏')
par.runs[0].font.size = Pt(11)
par.runs[0].font.color.rgb = RGBColor(0x66, 0x66, 0x66)

h1('一、这是什么')
p('一套可以直接跑、直接改、直接部署的纯静态网页游戏。没有构建步骤、没有后端、没有框架依赖——改完保存就是最新版。')
p('这是一份独立副本：你改它、部署它，都不会影响原作者的线上站点。')

h1('二、文件结构')
for line in [
    'index.html —— 游戏本体。HTML + CSS + 一个约 90KB 的内联脚本，全部逻辑都在这里（136KB）',
    'sw.js —— Service Worker，网络优先策略，HTML 不进缓存，断网才回退',
    'assets/ —— 图片与音频（36 个源 mp3、2 个合成 sprite、2 张精灵表、背景图）',
    'assets/img/hero.webp —— 土豆角色 32 帧精灵表（8 行 × 4 列）',
    'assets/img/naiwa.png —— 奶蛙精灵图',
    'vendor/peerjs.min.js —— 联机用的 WebRTC 封装，只在点「联机」时才加载',
    'deploy/ —— 各平台部署脚本模板 + make-share.py（打分享包）',
    'build-audio-sprites.mjs —— 把 36 个音频合成 2 个 sprite 的脚本，需要 ffmpeg',
    'SHARE.md —— 同样内容的 Markdown 版说明',
]:
    p('• ' + line)

h1('三、怎么跑起来')
p('方式一：起一个本地静态服务（推荐，能测 Service Worker 和 PWA）')
code('cd 项目目录\npython3 -m http.server 8080\n# 浏览器打开 http://127.0.0.1:8080')
p('方式二：直接双击 index.html。file:// 也能玩，只是没有离线缓存和「添加到主屏幕」。')

h1('四、怎么部署到你自己的地址')
p('GitHub Pages（本项目主站方式）')
code('rm -f CNAME            # 别把 surge 的 CNAME 带过去\nGH_TOKEN=你的token GH_USER=你的账号 bash deploy/github.sh 仓库名')
p('Surge（最简单，免费）')
code('npm i -g surge\nsurge login            # 用你自己的邮箱注册\nsurge . 你的域名.surge.sh')
p('Cloudflare Pages：新建项目 → 直接上传这个目录。')
p('其他静态托管：把目录内容传上去即可，但需要 HTTPS 才能装成 App。')
p('注意：部署凭据不在这个包里，你需要用自己的账号。')

h1('五、改之前必须知道的 11 条坑')
for i, line in enumerate([
    '单文件别超过 600KB。超过后在手机弱网下会被截断，表现为「有画面但所有按钮无反应」——末尾脚本没下载完。',
    '音频要同时兼容 data: URI 和文件路径。历史上用 atob() 解码外置资源抛异常，被 catch(_){} 吞掉，导致整局静音且极难排查。',
    'Service Worker 不能用 cache-first，用户会永久卡在坏版本。必须网络优先；HTML 干脆不缓存。',
    '外网统计脚本不能写页面级 script async，会拖住 load 事件让进度条永远转「加载中」。要 load 后 requestIdleCallback 动态注入。',
    '音频预取放在 load 之后 600ms，不要和首屏抢带宽；多个音频串行预取，弱网下并行连接容易被掐断。',
    '触摸加固有边界。长按菜单、双击缩放已处理；但不要拦截单指 touchend，否则摇杆和连击会坏。',
    '国产浏览器对重后台页面无法程序化点击。元素能读到，但自动点击完全不生效，只能靠用户手指操作。',
    'surge.sh 国内链路慢是网络问题。同域名下 1KB 的文件也可能要几十秒，别去优化代码找原因。',
    '联机两端画布必须同一套逻辑坐标（代码里联机时锁 1280×540）。宽度不同会导致「右边地图走不过去」这类诡异 bug。',
    '贴图没加载完不能直接 return。renderNaiwa / renderPotato 直接返回会画出「空气角色」，必须先判 sprite.complete && sprite.naturalWidth，否则走通用像素画兜底。',
    '精灵表不要逐帧缩放。切帧后统一缩放系数、按 bbox 裁切、底部居中，否则角色大小会随帧跳动。',
], 1):
    p(f'{i}. {line}')

h1('六、关键机制速查')
doc.add_heading('音频 sprite', level=2)
p('36 个 mp3 合成 2 个文件，window.VOICE_SPRITES 里存 {url, entries:{名字:[起始秒, 时长秒]}}，播放时用 start(when, offset, duration) 切片。')
code('node build-audio-sprites.mjs   # 需要 ffmpeg')

doc.add_heading('障碍物', level=2)
p('ARENA_PLATFORMS 用背景图的比例坐标定义花坛和旗台，arenaPlatforms() 换算成像素。角色站上去靠 Fighter.physics() 里「下落且 prevY 越过平台顶」的吸附，不做侧向阻挡。')

doc.add_heading('爆头暴击', level=2)
p('headshot(hitY, hurtbox, band) —— 命中点必须落在目标身高最上面 26%（奶蛙 32%），并且攻击者必须比对手高 12px 以上（奶蛙腾空即可）。暴击伤害 ×1.6、击退 ×1.35、僵直 ×1.25、额外 +6 能量。')

doc.add_heading('联机对战', level=2)
p('PeerJS 公共信令 + WebRTC 直连。房主权威：房主跑全部逻辑、每 33ms 发一次状态快照；客机只发输入不跑逻辑，但自己的角色跑本地预测（零延迟手感），对手动作走插值。房间码 4 位，peer id 前缀 iyvs2-。')

doc.add_heading('土豆精灵表与渲染兜底', level=2)
p('hero.webp 是 8 行 × 4 列的 32 帧精灵表，行序：待机 / 奔跑 / 腾空落地 / 蹲捂 / 直拳 / 投掷地球仪 / 受击 / 倒地；heroFrame() 算行列，renderPotato() 画帧。奶蛙用 naiwa.png，renderNaiwa() 画。任一贴图没就绪都回落到通用像素画，不会崩。')

doc.add_heading('训练模式', level=2)
p('首页「训练」进假人靶场：setDummyMaxHp 调血量、resetDummy 复位、refreshTrainingPanel 刷新右侧数据面板（帧数 / 伤害 / 连段）。')

h1('七、版本号规则')
p('首页左下角显示当前版本，代码里只有一个常量控制：')
code(f"const APP_VERSION = '{V}';")
p('小改动递增末位（0.611 → 0.612），大版本进位归零（→ 1.000）。改的时候记得同时更新 HTML 里 #app-version 的初始文本。')

h1('八、素材授权')
p('角色与音效的授权说明在原项目的 assets/audio-licenses.txt（未随此包分发）。自己替换素材时请确认授权情况。')

h1('九、最近三版改了什么（v0.612 → v0.614）')
for line in [
    '土豆 32 帧精灵表按用户提供的 8×4 姿态图重建：不再用固定 256×200 网格硬切，改成按行内 alpha 间隙切出每个姿态，避免相邻姿态被切进来。',
    '缩放改为预乘 alpha（premultiplied）后再 LANCZOS，去掉半透明边缘发黑/白边；全表共用一个缩放系数，不逐帧缩放。',
    '每帧按 bbox 水平居中、脚底统一对齐到同一条基线（CH-6），消除站姿跳动。',
    '贴图地址加 ?v=2 缓存参数，Service Worker 缓存名升到 india-vs-v10，避免用户看到旧帧。',
    'v0.613：行语义修正 —— 第 3 行是腾空 + 蹲防，第 4 行是落地缓冲；重击改成 蹬地(f0) → 腾空(f1) → 落地砸击(第4行 f1) → 落地缓冲(第4行 f3)，普通跳跃落地也接 12ms 落地缓冲帧。',
    'v0.614：按用户指认，精灵表**倒数第二行**是重击四段（起跳 / 滞空 / 向下砸 / 落地），重击动画直接按 actionTime 走这 4 帧；普通跳跃落地也复用该行第 4 帧。',
    '仍然 8 行 × 4 列：待机 / 奔跑 / 腾空+蹲防 / 受击 / 直拳 / 投掷 / 重击四段 / 倒地。',
]:
    p('• ' + line)

h1('九、v0.604 → v0.611 改了什么')
for line in [
    '土豆角色换成用户提供的 32 帧精灵表（黑衣胖脸梗角色），新增 heroFrame() / renderPotato()。',
    '新增投掷地球仪远程技（drawGlobe）与配套音效。',
    '新增训练模式：假人靶场 + 伤害数据面板。',
    '爆头暴击 + 花坛/旗台可站立平台 + 实景照片背景（0.60x 段完成）。',
    '联机对战走 P2P WebRTC，房主权威快照同步（原 v9 方案并入主线）。',
    '主站迁到 GitHub Pages，surge 降为备用；README / SHARE / HANDOFF 全部对齐 v0.611。',
]:
    p('• ' + line)

path = os.path.join(OUT, f'印度牙高VS-交接说明-v{V}.docx')
doc.save(path)
print('saved', path, os.path.getsize(path), 'bytes')