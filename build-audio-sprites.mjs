// 把 36 个独立 mp3 合并成 2 个 sprite：sfx 与 voice
// 目的：把手机端「36 次 RTT」压到「2 次」，消除逐文件加载延迟
// 依赖：ffmpeg / ffprobe，node 18+
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';

const ROOT = path.dirname(new URL(import.meta.url).pathname);
const SRC = path.join(ROOT, 'assets/audio');
const TMP = path.join(ROOT, '.build-audio');
const RATE = 22050;          // 统一采样率（mono）
const GAP = 0.1;             // 段间静音 100ms，吸收 mp3 编码器整体延迟
const BITRATE = '32k';

const groups = { sfx: [], voice: [] };
for (const f of fs.readdirSync(SRC).filter((n) => n.endsWith('.mp3') && !n.startsWith('sprite-')).sort()) {
  const name = f.replace(/\.mp3$/, '');
  (name.startsWith('sfx_') ? groups.sfx : groups.voice).push(name);
}

fs.rmSync(TMP, { recursive: true, force: true });
fs.mkdirSync(TMP, { recursive: true });

const out = {};
for (const [key, names] of Object.entries(groups)) {
  const chunks = [];
  const entries = {};
  let t = GAP;                                  // 开头留 gap
  chunks.push(Buffer.alloc(Math.round(GAP * RATE) * 2));
  for (const name of names) {
    const src = path.join(SRC, name + '.mp3');
    const raw = execFileSync('ffmpeg', ['-v', 'error', '-i', src, '-f', 's16le', '-acodec', 'pcm_s16le', '-ac', '1', '-ar', String(RATE), '-'], { maxBuffer: 1 << 28 });
    const dur = raw.length / 2 / RATE;
    entries[name] = [Number(t.toFixed(3)), Number(dur.toFixed(3))]; // 实测编码器整体延迟约 50ms，落在 100ms 段间静音内，无需补偿
    chunks.push(raw);
    chunks.push(Buffer.alloc(Math.round(GAP * RATE) * 2));
    t += dur + GAP;
  }
  const pcm = Buffer.concat(chunks);
  const rawPath = path.join(TMP, key + '.pcm');
  fs.writeFileSync(rawPath, pcm);
  const mp3Path = path.join(ROOT, 'assets/audio', `sprite-${key}.mp3`);
  execFileSync('ffmpeg', ['-v', 'error', '-y', '-f', 's16le', '-ar', String(RATE), '-ac', '1', '-i', rawPath,
    '-c:a', 'libmp3lame', '-b:a', BITRATE, '-ar', String(RATE), '-ac', '1', '-write_xing', '0', mp3Path]);
  out[key] = { url: `assets/audio/sprite-${key}.mp3`, entries };
  const kb = (fs.statSync(mp3Path).size / 1024).toFixed(0);
  console.log(`${key}: ${names.length} 段 -> ${kb}KB, 时间轴 ${t.toFixed(2)}s`);
}

fs.writeFileSync('/tmp/sprites.json', JSON.stringify(out, null, 1));
fs.rmSync(TMP, { recursive: true, force: true });
console.log(JSON.stringify(out));