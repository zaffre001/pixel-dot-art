// 자정의 티파티: a gothic lolita dress. Every garment is a solid around the 3D body, cut on the standing figure;
// `ride` takes the finished piece along with the pose. at: 'fine' is only for the big view, 'dot' only for the one-dot view.
import * as THREE from 'three';
import { V, cloth, newId, rad, lerp, near, smooth, ease, keyed, curveOf, surface, shell, limb, decal, moon, slab, bow, rose } from 'dot3d/kit';
import { foot, SOLE } from 'dot3d/doll';
const PI = Math.PI;

export default function costume(rig) {
  const { J, trunk: BODY } = rig, P = {}, RIDE = { pants: 'skirt', coat: 'torso', belt: 'torso', neck: 'torso' };
  const mesh = (part, geo, mat, o = {}) => { const m = cloth(geo, mat, o); m.userData.at = o.at; (P[part] ||= new THREE.Group()).add(m); return m; };
  const add = (part, geo, mat, o = {}) => mesh(part, RIDE[part] ? rig.ride(RIDE[part], geo, o) : geo, mat, o);        // cut on the trunk
  const group = (part, g, p, r = [0, 0, 0]) => { g.position.copy(p); g.rotation.set(...r); if (RIDE[part]) rig.ride(RIDE[part], g); (P[part] ||= new THREE.Group()).add(g); return g; };
  const grow = n => BODY.map(r => [r[0], r[1] + n, r[2] + n, r[3] + n, ...r.slice(4)]);

  // ==== skirt (pants): bell overskirt open in front, three tiers of ruffles, bloomers and striped tights
  const bell = (d, gap) => [
    [58, 5.3 + d, 4.5 + d, 4.5 + d, gap * 0.1, 2.05, 2.05], [55, 7 + d, 6.4 + d, 6.8 + d, gap * 0.25, 2.2, 2.2], [51, 11 + d, 10.6 + d, 11.6 + d, gap * 0.5, 2.5, 2.5],
    [45, 15.8 + d, 15.4 + d, 16.8 + d, gap * 0.8, 2.8, 2.8], [37, 20 + d, 19.6 + d, 21.6 + d, gap, 2.8, 2.6], [30, 23 + d, 22.5 + d, 25.2 + d, gap * 1.15, 2.8, 2.3],
  ];
  const soft = n => (a, y) => { const k = smooth(57, 33, y); return 0.075 * k * (Math.abs(Math.sin(n / 2 * (a + 0.12 * Math.sin(2 * a)))) ** 0.8 * 1.8 - 0.75); };
  const scallop = (n, h) => (a, k) => k > 0.86 ? h * Math.abs(Math.sin(n / 2 * (a + 0.12 * Math.sin(2 * a)))) * -smooth(0.86, 1, k) : 0;
  const N = 14, over = shell(bell(0, 30), { fold: soft(N), lift: scallop(N, 2.6) }), sid = newId();
  add('pants', over.piece(30, 58, { nu: 260, nv: 50 }), 'velvet', { back: 'rose', id: sid });
  add('pants', over.piece(34, 36.4, { nu: 260, nv: 4, out: 0.35 }), 'rose', { back: 'rose', id: sid });
  add('pants', over.piece(32.2, 33, { nu: 260, nv: 2, out: 0.35 }), 'gold', { back: 'rose', id: sid });
  // lace standing out under the hem and along the opening
  const frill = (n, amp) => (a, y) => amp * Math.sin(n * a);
  const trim = shell(bell(0.9, 29), { fold: (a, y) => soft(N)(a, y) + 0.02 * Math.sin(56 * a), lift: (a, k) => 1.1 * scallop(N, 2.6)(a, k) - 0.6 * Math.abs(Math.sin(28 * a)) * smooth(0.93, 1, k) });
  add('pants', trim.piece(27.2, 32.5, { nu: 420, nv: 8, out: -1.6 }), 'lace', { back: 'lace' });
  for (const s of [1, -1]) {
    const e = (y, g) => s * g, o = (y, g) => s * (g - rad(9 + 2 * Math.sin(y * 1.7)) * smooth(60, 48, y));
    add('pants', over.piece(29, 55, { nu: 4, nv: 60, out: 0.5, a0: s > 0 ? o : e, a1: s > 0 ? e : o }), 'lace', { back: 'lace' });
  }
  for (const [y0, y1, d, n] of [[43.5, 57, -2.3, 26], [34, 47, -3.1, 30], [26, 39, -3.6, 34]]) for (const at of ['fine', 'dot']) {
    const m = at === 'dot' ? 12 : n, t = shell(bell(d, 0).concat([[22, 24.4 + d, 24 + d, 27 + d, 0, 2.8, 2]]), { fold: (a, y) => 0.05 * smooth(y1, y0, y) * Math.sin(m * a) }), id = newId();
    add('pants', t.piece(y0, y1, { nu: 300, nv: 20 }), 'lace', { back: 'lace', id, at, light: at === 'dot' ? 0.12 : 0 });
    if (at === 'fine') add('pants', t.piece(y0 + 1.6, y0 + 2.7, { nu: 300, nv: 3, out: 0.55 }), 'lilac', { back: 'lilac', id, at });
    else add('pants', t.piece(y0, y0 + 1.5, { nu: 300, nv: 3, out: 0.55 }), 'lilac', { back: 'lilac', id, at, tone: 2, shadow: false });
  }
  // golden moons between the pleats, a bow on every second scallop
  for (let i = -5; i <= 5; i++) {
    const a = (i + 0.0) * 2 * PI / N + PI, big = i % 2 === 0;
    if (Math.abs(Math.atan2(Math.sin(a), Math.cos(a))) < rad(40)) continue;
    const r = 20; add('pants', decal(moon(big ? 2.3 : 1.7), (x, y) => over.at(a + x / r, 41 + (big ? 0 : 1.2) + y, 0.45)), 'gold', { tone: 3, shadow: false, id: sid, at: 'fine' });
    if (!big) add('pants', decal(moon(3.4, 0.75), (x, y) => over.at(a + x / r, 41.5 + y, 0.45)), 'gold', { tone: 3, shadow: false, id: sid, at: 'dot', whole: true });
  }
  for (const s of [1, -1]) for (const [y, z] of [[36, 3.2], [44.5, 2.8], [51, 2.3]]) { const a = s * (over.gap(y) + 0.06); group('pants', bow(z, 'rose', { tails: 0.6 }), over.at(a, y, 1.2), [0, a, 0]).userData.at = 'fine'; }
  for (const s of [1, -1]) for (const y of [36.5, 46.5]) { const a = s * (over.gap(y) + 0.08); group('pants', bow(4, 'rose', { knot: 'gold', tails: 0, light: 0.22 }), over.at(a, y, 1.2), [0, a, 0]).userData.at = 'dot'; }
  for (const s of 'LR') {
    const pts = [J['hi' + s], J['kn' + s], J['an' + s]], id = newId(), r = t => keyed([[0, 4.6], [0.3, 4], [0.5, 3.1], [0.72, 2.9], [1, 2]], t)[0];
    for (let i = 0; i < 12; i++) mesh('tights', limb(pts, r, { t0: i / 12, t1: (i + 1) / 12, nu: 22, nv: 4, front: rig.front['leg' + s] }), i % 2 ? 'lace' : 'lilac', { id });
    mesh('pants', limb(pts, (t, a) => keyed([[0, 5.8], [0.3, 5.8], [0.42, 4.6], [0.5, 5.4]], t)[0] * (1 + 0.06 * Math.sin(9 * a) * smooth(0.38, 0.5, t)), { t1: 0.47, nu: 60, capStart: true, front: rig.front['leg' + s] }), 'lace', { back: 'lace' });
  }

  // ==== shoes: platform Mary Janes
  for (const s of 'LR') {
    const F = rig.feet[s], a = F.at, d = F.dir, side = V(d.z, 0, -d.x), id = newId(), shoe = (geo, mat, o) => mesh('shoes', F.go(geo), mat, o);
    const low = foot(rig, s, 0.75), p = low.attributes.position;
    for (let i = 0; i < p.count; i++) p.setY(i, Math.min(p.getY(i), SOLE + 2.3 + 0.8 * Math.max(0, -(V(p.getX(i), 0, p.getZ(i)).sub(V(a.x, 0, a.z)).dot(d)))));
    low.computeVertexNormals();
    shoe(foot(rig, s, 0.1), 'lace'); shoe(low, 'patent', { id });
    shoe(surface((u, v) => {
      const t = u * PI * 2, c = Math.cos(t), z = Math.sin(t), k = v > 0.7 ? lerp(1, 0, (v - 0.7) / 0.3) : 1;
      return V(a.x, lerp(0, SOLE + 0.4, Math.min(1, v / 0.7)), a.z).addScaledVector(d, 2.6 + Math.sign(c) * Math.abs(c) ** 0.75 * 6.2 * k).addScaledVector(side, Math.sign(z) * Math.abs(z) ** 0.85 * 3.2 * k);
    }, 36, 6, true), 'patent');
    shoe(surface((u, v) => { const t = u * PI * 2, c = Math.cos(t), z = Math.sin(t); return V(a.x, lerp(0.5, 1.2, v), a.z).addScaledVector(d, 2.6 + Math.sign(c) * Math.abs(c) ** 0.75 * 6.4).addScaledVector(side, Math.sign(z) * Math.abs(z) ** 0.85 * 3.4); }, 36, 1, true), 'rose', { shadow: false });
    shoe(surface((u, v) => {        // strap over the instep
      const t = lerp(-0.1, PI + 0.1, u); return V(a.x, SOLE + 1.4 + Math.sin(t) * 5.2, a.z).addScaledVector(side, Math.cos(t) * 3.4).addScaledVector(d, lerp(0.9, 2.5, v) + Math.sin(t) * 0.4);
    }, 18, 3), 'patent');
    F.go(group('shoes', bow(2.2, 'rose', { knot: 'gold', tails: 0 }), V(a.x, SOLE + 4.4, a.z).addScaledVector(d, 5.6), [-0.6, Math.atan2(d.x, d.z), 0]));
  }

  // ==== bodice (coat): velvet over a white ruffled front, laced; puffed sleeves with lace trumpets
  const bod = shell(grow(1)), cid = newId();
  add('coat', bod.piece(56, 74, { nu: 48, nv: 24 }), 'velvet', { id: cid });
  const V2 = y => lerp(0.42, 0.95, smooth(57, 72, y));
  add('coat', bod.piece(56.5, 73.8, { nu: 40, nv: 30, out: 0.3, a0: y => -V2(y), a1: y => V2(y) }), 'lace', { id: cid });
  for (const s of [1, -1]) {
    add('coat', surface((u, v) => { const y = lerp(56.5, 73.8, v), w = 1.7 + 0.45 * Math.sin(v * 34); return bod.at(s * (V2(y) - 0.12 + u * w * 0.2), y, 0.5 + Math.sin(u * PI) * 1.3); }, 6, 60, false, s > 0), 'lace', { back: 'lace' });
  }
  for (let i = 0; i < 4; i++) for (const s of [1, -1]) {      // lacing
    const y = 58 + i * 2.9, a = V2(y) * 0.72, b = V2(y + 2.9) * 0.72;
    add('coat', new THREE.TubeGeometry(curveOf([bod.at(-s * a, y, 0.7), bod.at(0, y + 1.45, 1.1), bod.at(s * b, y + 2.9, 0.7)]), 8, 0.36, 6), 'rose', { shadow: false, at: 'fine' });
  }
  group('coat', bow(2.3, 'rose', { tails: 0.8 }), bod.at(0, 70.6, 1.5)).userData.at = 'fine';
  for (const y of [60, 63.6, 67.2]) add('coat', bod.piece(y, y + 1.1, { nu: 8, nv: 1, out: 0.9, a0: -0.5, a1: 0.5 }), 'rose', { shadow: false, tone: 1, at: 'dot' });
  for (const s of 'LR') {
    const pts = [J['sh' + s], J['el' + s], J['wr' + s]], id = newId(), c = curveOf(pts), front = rig.front['arm' + s], sleeve = (radius, o, mat, m) => mesh('coat', limb(pts, radius, { ...o, front }), mat, m);
    const puff = (t, a) => keyed([[0, 3.2], [0.05, 4.9], [0.17, 5.9], [0.29, 5.1], [0.36, 3.2]], t)[0] * (1 + 0.05 * Math.cos(9 * a));
    sleeve(puff, { t1: 0.36, nu: 72, capStart: true }, 'velvet', { id });
    sleeve((t, a) => lerp(3.4, 4.9, (t - 0.35) / 0.09) * (1 + 0.07 * Math.sin(12 * a)), { t0: 0.35, t1: 0.44, nu: 90, nv: 5 }, 'lace', { back: 'lace' });
    sleeve(() => 3.75, { t0: 0.335, t1: 0.372, nu: 28, nv: 3 }, 'rose');
    sleeve(t => lerp(3, 2.8, t), { t0: 0.36, t1: 0.74, nu: 24 }, 'velvet');
    // trumpet cuffs: lace, velvet over it
    const wave = (n, k) => (t, a) => k(t) * (1 + 0.075 * Math.sin(n * a) * smooth(0.7, 0.9, t));
    sleeve(wave(10, t => keyed([[0.66, 2.7], [0.74, 3.2], [0.82, 4.8], [0.9, 6.4]], t)[0]), { t0: 0.68, t1: 0.89, nu: 90, nv: 14 }, 'lace', { back: 'lace' });
    const vid = newId(), vel = t => keyed([[0.6, 2.9], [0.68, 3.3], [0.77, 4.6], [0.85, 6]], t)[0];
    sleeve(wave(10, vel), { t0: 0.62, t1: 0.81, nu: 90, nv: 14 }, 'velvet', { back: 'rose', id: vid });
    sleeve(wave(10, t => vel(t) + 0.3), { t0: 0.775, t1: 0.798, nu: 90, nv: 2 }, 'rose', { back: 'rose', id: vid });
    const out = V(s === 'L' ? -0.8 : 0.8, 0.1, 0.6).normalize();
    const b = bow(2.4, 'rose', { tails: 0.7 }); b.position.copy(c.getPoint(0.61).addScaledVector(out, 3.4)); b.rotation.set(0, Math.atan2(out.x, out.z), 0); P.coat.add(b);
  }

  // ==== waist (belt): sash and the bat-wing bow
  add('belt', shell(grow(1.5)).piece(55.6, 59.4, { nu: 48, nv: 5 }), 'rose');
  const wing = new THREE.Group(); wing.position.copy(bod.at(PI, 59, 2.2)); rig.ride('torso', wing); P.belt.add(wing);
  for (const s of [-1, 1]) {
    const bones = [0.36, 0.7, 1], top = u => 2.2 + 13 * Math.sin(Math.min(1, u * 1.2) * PI * 0.5) ** 1.1 - 7 * smooth(0.55, 1, u), low = u => {
      const i = bones.findIndex(b => u <= b), a = i ? bones[i - 1] : 0, b = bones[i], k = (u - a) / (b - a); return lerp(-3, 6.5, u ** 1.4) - 3.6 * (1 - u * 0.45) * (1 - Math.sin(k * PI) ** 0.8) + 1;
    };
    const at = (u, v, f) => {
      const y = lerp(low(u), top(u), v), i = bones.findIndex(b => u <= b), a = i ? bones[i - 1] : 0, k = (u - a) / (bones[i] - a);
      const puffy = 2.1 * Math.sin(k * PI) ** 0.7 * Math.sin(PI * v) ** 0.6 * (1 - 0.5 * u) + 0.25;
      return V(s * (1 + 35 * u), y, -1 - 5 * u * u - 3 * (1 - v) * u + f * puffy).addScaledVector(rig.drag.wing, u * u);
    };
    const id = newId();
    for (const f of [1, -1]) wing.add(cloth(surface((u, v) => at(u, v, f), 60, 16), 'velvet', { back: 'velvet', id }));
    // bones and a rose edge
    const bone = (pts, r, mat, o = {}) => wing.add(cloth(new THREE.TubeGeometry(curveOf(pts), 24, r, 6), mat, o));
    bone([0, 0.2, 0.4, 0.6, 0.8, 0.94, 1].map(u => at(u, 1, 0)), 0.95, 'rose');
    for (const b of [0.36, 0.7]) bone([1, 0.75, 0.5, 0.25, 0].map(v => at(lerp(b, b * 0.86, v), v, 0)), 0.7, 'rose');
    const claw = cloth(new THREE.ConeGeometry(1.1, 4.4, 8), 'gold'); claw.position.copy(at(0.62, 1, 0)).add(V(0, 2, 0)); claw.rotation.z = -s * 0.25; wing.add(claw);
  }
  const knot = cloth(new THREE.SphereGeometry(3, 16, 12), 'rose'); knot.scale.set(1, 1.25, 0.85); wing.add(knot);
  for (const s of [-1, 1]) {                // long tails on the skirt behind
    const a = PI + s * 0.24, id = newId();
    mesh('belt', rig.ride('skirt', surface((u, v) => { const y = lerp(57, 30, v), w = lerp(0.09, 0.2, v) , x = lerp(-1, 1, u); return over.at(a + s * v * 0.16 + x * w, y + (v > 0.94 ? (1 - Math.abs(x)) * 2.6 : 0), 1.6 + 0.7 * Math.sin(v * 9 + x)); }, 8, 30)), 'rose', { back: 'rose', id });
  }

  // ==== neck: standing lace collar, ribbon and a moon brooch
  const ruff = shell([[73, 4.2, 3.6, 3.7, 0, 0.6, 0.6], [75.4, 3.4, 3.2, 3.4, 0, 0.4, 0.4], [78.4, 4.8, 4.7, 4.9, 0, 0.3, 0.3]], { fold: (a, y) => 0.07 * smooth(75, 78, y) * Math.sin(14 * a) });
  add('neck', ruff.piece(73, 78.2, { nu: 140, nv: 12 }), 'lace', { back: 'lace' });
  add('neck', ruff.piece(74.4, 76, { nu: 50, nv: 3, out: 0.4 }), 'rose');
  group('neck', bow(4.6, 'rose', { knot: 'gold', tails: 0.85 }), V(0.8, 74.4, 5.4), [-0.12, 0, 0]);

  // ==== hair, on the turned head: straight fringe, side locks, twin drills
  const head = part => { const g = new THREE.Group(); g.position.copy(rig.head.at); g.rotation.y = rig.head.turn; (P[part] ||= new THREE.Group()).add(g); return g; };
  const away = Math.max(0, rig.head.look);  // a head that looks away draws its hair back from the near eye, the near ear and the chin
  const hair = head('hair'), hid = newId(), H = (geo, mat = 'hair', o = {}) => { const m = cloth(geo, mat, { id: hid, ...o }); hair.add(m); return m; };
  H(surface((u, v) => { const a = u * PI * 2, y = lerp(1.5, 8.6, v), k = Math.sqrt(Math.max(0, 1 - (y / 8.7) ** 2)); return V(Math.sin(a) * 7.5 * k, y, Math.cos(a) * 7.8 * k - 0.3); }, 40, 14, true));
  H(surface((u, v) => { const a = lerp(rad(62 + 0.7 * away), rad(298 - 0.7 * away), u), y = lerp(-7.5, 2, v), k = lerp(0.86, 1, v); return V(Math.sin(a) * 7.4 * k, y, Math.cos(a) * 7.7 * k - 0.3); }, 30, 10, false, true));
  const lock = (pts, r, id = hid) => H(limb(pts.map(p => V(...p)), t => r * Math.max(0.03, Math.sin(PI * (0.36 + 0.64 * t)) ** 0.7), { nu: 12, nv: 18 }), 'hair', { id });
  for (let i = 0; i < 7; i++) {             // fringe: seven locks, cut straight above the eyes
    const a = lerp(-0.98, 0.98, i / 6), o = r => [Math.sin(a) * r, 0, Math.cos(a) * r], q = 0.45 * ((i * 7) % 3 - 1);
    lock([[o(5.6)[0], 6.8, o(5.4)[2]], [o(7.2)[0], 3.8, o(7.3)[2]], [o(7.1)[0] + 0.3, 2.5 + q * 0.5 - Math.abs(a) * 0.5, o(7.2)[2]]], 1.5);
  }
  for (let i = 0; i < 6; i++) {             // the nape: locks over the collar
    const a = PI + lerp(-1.05, 1.05 - rad(away), i / 5), o = (r, y) => [Math.sin(a) * r, y, Math.cos(a) * r - 0.3];
    lock([o(6.6, 3), o(7.6, -3), o(7.3, -9.6 + (i % 2) * 1.4)], 1.95);
  }
  for (const s of [-1, 1]) {
    lock([[s * 6.8, 4, -0.6], [s * 7.8, -2, -1.2], [s * 7.2, -9.6, -0.8]].map(([x, y, z], i) => [x, y, s < 0 ? z : [1.8, 1.5, 2][i] - 0.12 * away]), 1.6, newId());
    // a drill: one thick strand turning round a hanging axis
    const pts = [V(s * 7.4, 5, -4 + s), V(s * 12, 4.6, -6 + s * 3), V(s * 14.2, -4, -6.6 + s * 4.6), V(s * 13.8, -13, -6.4 + s * 4.6), V(s * 15.6, -22, -7 + s * 4.6)].map((p, i) => p.addScaledVector(rig.drag.hair, [0, 0.1, 0.4, 0.75, 1][i]).add(V(0, 0, s < 0 && i ? -0.1 * away : 0)));
    H(limb(pts, (t, a) => keyed([[0, 1.6], [0.12, 3], [0.3, 4.6], [0.6, 4], [0.85, 2.5], [1, 0.3]], t)[0] * (1 + 0.24 * Math.sin(a * s + t * 30)), { nu: 30, nv: 120 }), 'hair', { id: newId() });
    const b = bow(4.6, 'velvet', { knot: 'gold', tails: 0.8, back: 'rose' }); b.position.set(s * 9.2, 5.6, -1.2); b.rotation.set(-0.1, s * 0.6, s * -0.25); hair.add(b);
  }

  // ==== cap: a tiny top hat, tilted
  const cap = head('cap'), hat = new THREE.Group(); hat.position.set(-2.6, 7.6, 1.6); hat.rotation.set(0.16, 0, 0.3); cap.add(hat);
  const T = (geo, mat, y = 0, o = {}) => { const m = cloth(geo, mat, o); m.position.y = y; hat.add(m); return m; }, tid = newId();
  T(surface((u, v) => { const a = u * PI * 2, r = lerp(4, 7.4, v) * (1 + 0.06 * v * Math.sin(14 * a)); return V(Math.sin(a) * r, -0.5 - 0.5 * v + 0.3 * v * Math.cos(14 * a), Math.cos(a) * r); }, 140, 4, true), 'lace', 0, { back: 'lace' });
  T(surface((u, v) => { const a = u * PI * 2, r = [0, 6.2, 6.4, 6.2, 0][Math.round(v * 4)], y = [0.9, 0.9, 0.45, 0, 0][Math.round(v * 4)]; return V(Math.sin(a) * r, y + 0.09 * r * Math.abs(Math.sin(a)) ** 2, Math.cos(a) * r); }, 40, 4, true), 'velvet', 0, { id: tid });
  T(new THREE.CylinderGeometry(4.9, 3.9, 7, 32), 'velvet', 4.3, { id: newId() });
  T(new THREE.CylinderGeometry(4.32, 4.05, 1.9, 32, 1, true), 'rose', 1.9);
  const m = T(slab(moon(2.5), 0.6), 'gold', 5, { tone: null }); m.position.z = 4.9; m.rotation.x = 0.1;
  const r1 = rose(2.1, 'rose'); r1.position.set(4.6, 1.9, 2.8); r1.rotation.set(0.9, 0, -0.5); hat.add(r1);
  const r2 = rose(1.5, 'lace'); r2.position.set(3, 1.7, 4.8); r2.rotation.set(1.1, 0, -0.2); hat.add(r2);

  weapon(P, rig);
  return P;
}

// ------------------------------------------------------------ a closed parasol used as a staff
function weapon(P, rig) {
  const g = new THREE.Group(); P.weapon = g;
  const grip0 = near(rig.rest.wrL, rig.rest.haL, 0.62).add(V(-1, 0, 2.2)), tip = V(grip0.x - 5, 0.6, grip0.z - 13), L = grip0.distanceTo(tip);
  const shift = rig.J.haL.clone().sub(rig.rest.haL), grip = grip0.clone().add(shift), d = tip.clone().add(shift).add(rig.move(rig.pose.weapon)).sub(grip).normalize();
  g.position.copy(grip); g.quaternion.setFromUnitVectors(V(0, -1, 0), d);
  const add = (geo, mat, y = 0, o = {}) => { const m = cloth(geo, mat, o); m.position.y = y; g.add(m); return m; };
  add(new THREE.CylinderGeometry(0.75, 0.75, 12, 10), 'gold', -1.6);
  const tid = newId(), prof = [[-5.5, 0.9], [-7, 1.6], [-11, 3.3], [-20, 3.1], [-30, 1.8], [-L + 4.6, 0.9]];
  add(surface((u, v) => { const a = u * PI * 2, y = lerp(-L + 4.6, -7, v), r = keyed(prof.map(p => [p[0], p[1]]).sort((p, q) => p[0] - q[0]), y)[0]; const k = 1 + 0.2 * Math.sin(5 * a + y * 0.22); return V(Math.sin(a) * r * k, y, Math.cos(a) * r * k); }, 80, 40, true), 'velvet', 0, { id: tid });
  for (const [y, r, mat] of [[-7.6, 4.6, 'lace'], [-9, 4, 'rose']]) add(surface((u, v) => { const a = u * PI * 2, k = lerp(1.2, r, v) * (1 + 0.1 * v * Math.sin(9 * a)); return V(Math.sin(a) * k, y + 3.4 * v - 1.2, Math.cos(a) * k); }, 100, 6, true), mat, 0, { back: mat, light: 0.25 });
  add(new THREE.CylinderGeometry(2.9, 2.7, 1.5, 16), 'rose', -20); const b = bow(3.6, 'rose', { knot: 'gold', tails: 0.9 }); b.position.set(-1.2, -19.6, 3); b.rotation.y = -0.5; g.add(b);
  add(new THREE.ConeGeometry(0.9, 5, 10), 'gold', -L + 2.4).rotation.x = PI;
  const m = add(slab(moon(3.1, 0.66, 24), 1.1), 'gold', 7.4), q = add(new THREE.SphereGeometry(1, 12, 10), 'rose', 7.8, { light: 0.1 }); m.rotation.y = -0.75; q.position.x = 0.9; q.position.z = 0.6;
}
