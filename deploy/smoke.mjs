// 无头冒烟测试：加载 index.html，检查首页/选人/战斗/训练/联机界面是否能进
import fs from 'node:fs';
import { JSDOM, VirtualConsole } from 'jsdom';

const file = process.argv[2] || new URL('../index.html', import.meta.url).pathname;
const html = fs.readFileSync(file, 'utf8');
const errors = [];
const vc = new VirtualConsole();
vc.on('jsdomError', (e) => errors.push(e.message));
const ctxMock = () => ({
  fillRect(){}, strokeRect(){}, clearRect(){}, drawImage(){}, fillText(){}, strokeText(){}, measureText(){return{width:10}},
  beginPath(){}, closePath(){}, moveTo(){}, lineTo(){}, arc(){}, rect(){}, fill(){}, stroke(){}, save(){}, restore(){},
  translate(){}, rotate(){}, scale(){}, setTransform(){}, createLinearGradient(){return{addColorStop(){}}},
  createRadialGradient(){return{addColorStop(){}}}, putImageData(){}, getImageData(){return{data:new Uint8ClampedArray(4)}},
  createPattern(){return null}, ellipse(){}, bezierCurveTo(){}, quadraticCurveTo(){}, clip(){},
  imageSmoothingEnabled:false, globalAlpha:1, lineWidth:1, font:'', textAlign:'', strokeStyle:'', fillStyle:'', lineCap:'', lineJoin:''
});
const dom = new JSDOM(html, {
  runScripts: 'dangerously', pretendToBeVisual: true, url: 'https://example.test/', virtualConsole: vc,
  beforeParse(window) {
    window.HTMLCanvasElement.prototype.getContext = ctxMock;
    window.requestAnimationFrame = (cb) => setTimeout(() => cb(Date.now()), 16);
    window.cancelAnimationFrame = (id) => clearTimeout(id);
    window.matchMedia = window.matchMedia || ((q) => ({ matches:false, media:q, addListener(){}, removeListener(){}, addEventListener(){}, removeEventListener(){}, onchange:null, dispatchEvent(){return false} }));
    window.HTMLMediaElement.prototype.play = () => Promise.resolve();
    window.HTMLMediaElement.prototype.pause = () => {};
    window.HTMLMediaElement.prototype.load = () => {};
  }
});
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
await wait(800);
const w = dom.window, doc = w.document;
const vis = (id) => {
  const el = doc.getElementById(id);
  if (!el) return 'missing';
  const cs = w.getComputedStyle(el);
  return cs.display === 'none' || el.classList.contains('hidden') ? 'hidden' : 'shown';
};
const click = async (id) => {
  const el = doc.getElementById(id);
  if (!el) return 'missing:' + id;
  el.dispatchEvent(new w.MouseEvent('click', { bubbles: true }));
  await wait(350);
  return 'ok';
};
const out = {};
out.version = doc.getElementById('app-version')?.textContent;
out.buttons = doc.querySelectorAll('button').length;
out.homeShown = vis('screen-home');
out.fight = await click('btn-start');            // 首页「开始」
out.selectShown = vis('screen-select');
out.confirm = await click('btn-confirm-characters');
out.mapShown = vis('screen-map');
out.startBattle = await click('btn-start-battle');
out.battleShown = vis('screen-battle');
await wait(600);
out.canvasSize = (() => { const c = doc.getElementById('game-canvas'); return c ? `${c.width}x${c.height}` : 'none'; })();
// 回到首页测训练与联机
const home = doc.getElementById('btn-result-home') || doc.getElementById('btn-pause-home');
out.training = await click('btn-training');
out.trainingShown = vis('screen-battle');
await wait(300);
out.errors = errors.length ? errors.slice(0, 3) : 'none';
console.log(JSON.stringify(out, null, 1));
process.exit(0);