// The costume to turn around in a page: views, color looks, parts on and off.
import { makeStage } from 'dot3d/stage';
import costume from 'costume';
const D = window.DOT3D, $ = s => document.querySelector(s), c = $('#view3d'), st = makeStage(c, { spec: D.spec, looks: D.looks, costume });
const V = D.views, state = { look: Object.keys(D.looks)[0], hidden: new Set() };
st.pose({});
let queued = false, go = 0, last = null;
const draw = () => {
  queued = false; const r = Math.min(2, devicePixelRatio || 1), w = Math.round(c.clientWidth * r), h = Math.round(c.clientHeight * r); if (!w || !h) return;
  const { theta, phi } = st.view; st.layer({ w, h, dot: 0, ground: D.ground, doll: 'grey', look: state.look, omit: [...state.hidden], view: { theta, phi, x: V.x, y: V.y, height: Math.max(V.height, 100 * h / w) } });
};
const ask = () => { if (!queued) { queued = true; requestAnimationFrame(draw); } };
const button = (box, text, on, click) => { const b = document.createElement('button'); b.type = 'button'; b.textContent = text; b.setAttribute('aria-pressed', on); b.onclick = () => click(b); $(box).append(b); };
const only = b => { for (const x of b.parentNode.children) x.setAttribute('aria-pressed', x === b); };
const turn = (t, p) => {
  const a = { ...st.view }, id = ++go, t0 = performance.now(), still = matchMedia('(prefers-reduced-motion: reduce)').matches; let d = (t - a.theta) % (2 * Math.PI); if (d > Math.PI) d -= 2 * Math.PI; if (d < -Math.PI) d += 2 * Math.PI;
  const step = now => { if (id !== go) return; const k = still ? 1 : Math.min(1, (now - t0) / 350), e = k * k * (3 - 2 * k); st.view.theta = a.theta + d * e; st.view.phi = a.phi + (p - a.phi) * e; draw(); if (k < 1) requestAnimationFrame(step); };
  requestAnimationFrame(step);
};
V.list.forEach(([n, t, p], i) => button('#views', n, i === 0, b => { only(b); turn(t, p); }));
Object.keys(D.looks).forEach((n, i) => { if (n) button('#looks3d', n, i === 0, b => { only(b); state.look = n; ask(); }); });
for (const [k, n] of D.parts) if (st.parts[k]) button('#parts3d', n, true, b => { const off = !state.hidden.delete(k); if (off) state.hidden.add(k); b.setAttribute('aria-pressed', !off); ask(); });
c.onpointerdown = e => { last = [e.clientX, e.clientY]; go++; c.setPointerCapture(e.pointerId); };
c.onpointermove = e => { if (!last) return; st.view.theta -= (e.clientX - last[0]) * 0.01; st.view.phi = Math.max(-0.3, Math.min(0.9, st.view.phi + (e.clientY - last[1]) * 0.008)); last = [e.clientX, e.clientY]; ask(); };
c.onpointerup = c.onpointercancel = () => { last = null; };
new ResizeObserver(ask).observe(c); Object.assign(st.view, { theta: 0, phi: 0 }); draw();
