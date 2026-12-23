// Render layers of a 3D figure in a browser without a window. Called by the skill's Python scripts:
//   node shoot.mjs jobs.json     { root, three, spec, looks, costume, out, jobs: [{ name, pose, w, h, ... }] }
// The page loads three.js and the engine as plain modules, so nothing has to be bundled.
import { createRequire } from 'module';
import fs from 'fs'; import path from 'path';
const job = JSON.parse(fs.readFileSync(process.argv[2], 'utf8')), require = createRequire(import.meta.url);
let chromium;
for (const p of [process.env.DOT_PLAYWRIGHT, 'playwright', 'playwright-core', ...(job.modules || []).flatMap(d => [path.join(d, 'playwright'), path.join(d, 'playwright-core')])]) { if (!p) continue; try { ({ chromium } = require(p)); break; } catch { /* next place */ } }
if (!chromium) { console.error('error: Playwright was not found (npm install -g playwright-core, or set DOT_PLAYWRIGHT)'); process.exit(3); }
const args = ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'];
let browser;
for (const o of [process.env.DOT_CHROME && { executablePath: process.env.DOT_CHROME }, {}, { channel: 'chrome' }, { channel: 'msedge' }]) { if (!o) continue; try { browser = await chromium.launch({ args, ...o }); break; } catch { /* next browser */ } }
if (!browser) { console.error('error: no Chrome was found (set DOT_CHROME to its path)'); process.exit(3); }
const HOST = 'http://dot3d.local', page = await browser.newPage(), bad = [];
page.on('console', m => { if (m.type() === 'error') bad.push(m.text().slice(0, 600)); }); page.on('pageerror', e => bad.push((e.stack || String(e)).slice(0, 900)));
const html = `<!doctype html><canvas></canvas><script type="importmap">{"imports":{"three":"/three/three.module.js","dot3d/":"/engine/"}}</script>`;
await page.route('**/*', r => {             // only the files of this job are served, nothing goes to the network
  const p = decodeURIComponent(new URL(r.request().url()).pathname), js = f => r.fulfill({ contentType: 'text/javascript', body: fs.readFileSync(f, 'utf8') });
  if (p === '/') return r.fulfill({ contentType: 'text/html', body: html });
  if (p === '/costume.js' && job.costume) return js(job.costume);
  if (/^\/engine\/\w+$/.test(p)) return js(path.join(job.root, p.slice(8) + '.js'));
  if (/^\/three\/[\w.]+\.js$/.test(p)) return js(path.join(job.three, p.slice(7)));
  return r.abort();
});
await page.goto(HOST + '/');
await page.evaluate(async ({ spec, looks, dressed }) => {
  const { makeStage } = await import('/engine/stage'), costume = dressed ? (await import('/costume.js')).default : null;
  window.stage = makeStage(document.querySelector('canvas'), { spec, looks, costume }); window.last = null;
}, { spec: job.spec, looks: job.looks, dressed: !!job.costume }).catch(e => bad.push(String(e)));
const marks = {};
for (const j of bad.length ? [] : job.jobs) {
  const r = await page.evaluate(j => {
    const key = JSON.stringify(j.pose || {}); if (window.last !== key) { window.stage.pose(j.pose || {}); window.last = key; }
    const c = document.querySelector('canvas'), g = window.stage.rig; c.width = j.w; c.height = j.h; window.stage.layer(j);
    return { url: c.toDataURL('image/png'), joints: Object.fromEntries(Object.entries(g.J).map(([k, v]) => [k, g.dotOf(v)])), rest: Object.fromEntries(Object.entries(g.rest).map(([k, v]) => [k, g.dotOf(v)])), notes: g.notes, parts: Object.keys(window.stage.parts) };
  }, j).catch(e => { bad.push(String(e)); return null; });
  if (!r) break;
  fs.writeFileSync(path.join(job.out, j.name + '.png'), Buffer.from(r.url.split(',')[1], 'base64')); delete r.url; marks[j.name] = r;
}
await browser.close();
if (bad.length) { console.error('error: ' + bad.join('\n')); process.exit(1); }
fs.writeFileSync(path.join(job.out, job.marks || 'marks.json'), JSON.stringify(marks));
