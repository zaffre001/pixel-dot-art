// 봄 산책: a hoodie with short sleeves, shorts, a cap. The short example to start a new costume from.
import * as THREE from 'three';
import { V, cloth, newId, rad, lerp, smooth, keyed, curveOf, surface, shell, limb } from 'dot3d/kit';
import { foot } from 'dot3d/doll';
const PI = Math.PI;

export default function costume(rig) {
  const { J, trunk: BODY } = rig, P = {}, part = p => P[p] ||= new THREE.Group();
  const add = (p, geo, mat, o) => { const m = cloth(geo, mat, o); part(p).add(m); return m; };
  const torso = (p, geo, mat, o) => add(p, rig.ride('torso', geo, o), mat, o);                      // cut on the standing trunk
  const grow = (n, from = 0) => BODY.filter(r => r[0] >= from).map(r => [r[0], r[1] + n, r[2] + n, r[3] + n, ...r.slice(4)]);      // the trunk, n dots wider

  // ==== shorts: a seat and two legs
  const sid = newId();
  const hips = shell(grow(1.2).filter(r => r[0] > 45));      // loose cloth is cut from the hips, not from the wedge between the thighs
  torso('pants', hips.piece(42.5, 57, { nu: 48 }), 'navy', { id: sid });
  for (const s of 'LR') {
    const leg = [J['hi' + s], J['kn' + s], J['an' + s]], front = rig.front['leg' + s], id = newId();
    add('pants', limb(leg, t => keyed([[0, 5.4], [0.2, 5.6], [0.44, 5.2]], t)[0], { t1: 0.42, capStart: true, front }), 'navy', { back: 'navy', id });
    add('pants', limb(leg, () => 5.5, { t0: 0.385, t1: 0.425, nv: 3, front }), 'cream', { id });
    add('tights', limb(leg, t => keyed([[0.7, 3], [1, 2.2]], t)[0], { t0: 0.8, front }), 'cream');
    const F = rig.feet[s], side = V(F.dir.z, 0, -F.dir.x);
    add('shoes', F.go(foot(rig, s, 1.2, true)), 'coral');
    add('shoes', F.go(surface((u, v) => { const a = u * 2 * PI; return V(F.at.x, lerp(0, 2.2, v), F.at.z).addScaledVector(F.dir, 2.6 + Math.cos(a) * 7).addScaledVector(side, Math.sin(a) * 3.9); }, 32, 2, true)), 'cream');
  }

  // ==== hoodie: loose at the waist, ribbed hem, a pocket, short sleeves
  const loose = grow(1.8, 46).map(r => [r[0], r[1] + 1.6 * smooth(66, 52, r[0]), r[2] + 1.8 * smooth(66, 52, r[0]), r[3] + 1.6 * smooth(66, 52, r[0]), ...r.slice(4)]);
  const top = shell(loose, { fold: (a, y) => 0.035 * smooth(64, 52, y) * Math.sin(7 * a) }), id = newId();
  torso('coat', top.piece(51, 74, { nu: 80 }), 'mint', { id, back: 'mint' });
  torso('coat', top.piece(49.2, 52, { nu: 80, nv: 5, out: -0.5 }), 'cream', { back: 'cream' });
  torso('coat', top.piece(54, 60.5, { nu: 20, nv: 12, out: 0.8, a0: y => -lerp(0.75, 0.45, smooth(56, 60, y)), a1: y => lerp(0.75, 0.45, smooth(56, 60, y)) }), 'mint', { back: 'mint', light: 0.1 });
  for (const s of 'LR') {
    const arm = [J['sh' + s], J['el' + s], J['wr' + s]], front = rig.front['arm' + s], aid = newId();
    add('coat', limb(arm, t => keyed([[0, 3.6], [0.1, 4.4], [0.4, 4.5]], t)[0], { t1: 0.4, capStart: true, front }), 'mint', { id: aid, back: 'mint' });
    add('coat', limb(arm, () => 4.6, { t0: 0.36, t1: 0.41, nv: 3, front }), 'cream', { id: aid, back: 'cream' });
  }

  // ==== hood (neck): a thick roll round the neck that drops behind, and two strings
  const hood = surface((u, v) => {
    const a = u * 2 * PI, b = v * 2 * PI, back = 0.5 - 0.5 * Math.cos(a), r = lerp(1.5, 3.3, back), R = lerp(4, 6.2, back);
    return V(Math.sin(a) * (R + Math.cos(b) * r) + 0.8, lerp(72.6, 73.4, back) + Math.sin(b) * r * lerp(1, 1.15, back) - 1.6 * back, Math.cos(a) * (lerp(3.9, 5.2, back) + Math.cos(b) * r) + 0.6);
  }, 48, 16, true);
  torso('neck', hood, 'mint');
  for (const s of [-1, 1]) torso('neck', new THREE.TubeGeometry(curveOf([top.at(s * 0.3, 71, 1.4), top.at(s * 0.34, 67, 1), top.at(s * 0.3, 63.5, 1)]), 10, 0.55, 6), 'cream', { shadow: false });

  // ==== hair and cap sit on the turned head
  const head = p => { const g = new THREE.Group(); g.position.copy(rig.head.at); g.rotation.y = rig.head.turn; part(p).add(g); return (geo, mat, o) => { const m = cloth(geo, mat, o); g.add(m); return m; }; };
  const H = head('hair'), hid = newId(), at = (a, r, y) => V(Math.sin(a) * r, y, Math.cos(a) * r - 0.3), tail = i => rig.drag.hair.clone().multiplyScalar(i * 0.4);
  H(surface((u, v) => { const y = lerp(0, 8.4, v), k = Math.sqrt(Math.max(0, 1 - (y / 8.5) ** 2)); return at(u * 2 * PI, 7.4 * k, y); }, 40, 12, true), 'hair', { id: hid });
  const away = Math.max(0, rig.head.look) * 0.7;      // a head that looks away draws its hair back from the near eye
  H(surface((u, v) => at(lerp(rad(68 + away), rad(292 - away), u), lerp(7.7, 7.4, v), lerp(-6.8, 1, v)).add(tail(1 - v)), 30, 10, false, true), 'hair', { id: hid, back: 'hair' });
  const lock = (pts, r) => H(limb(pts, t => r * Math.max(0.03, Math.sin(PI * (0.36 + 0.64 * t)) ** 0.7), { nu: 12, nv: 16 }), 'hair', { id: hid });
  for (let i = 0; i < 6; i++) { const a = lerp(-0.95, 0.95, i / 5); lock([at(a, 5.8, 4.6), at(a, 7, 3.2), at(a + 0.05, 7.4, 2.6 - Math.abs(a))], 1.4); }
  for (const s of [-1, 1]) lock([at(s * (1.45 + rad(away)), 6.8, 4), at(s * (1.5 + rad(away)), 7.9, -1), at(s * (1.4 + rad(away)), 7.4, -7.4).add(tail(1))], 1.8);
  const C = head('cap'), cid = newId();
  C(surface((u, v) => { const y = lerp(3.4, 10.2, v), k = Math.sqrt(Math.max(0, 1 - ((y - 3.4) / 6.9) ** 2)); return at(u * 2 * PI, 8.5 * k, y); }, 40, 14, true), 'coral', { id: cid });
  C(surface((u, v) => at(u * 2 * PI, 8.65, lerp(3.2, 4.8, v)), 40, 2, true), 'cream');
  C(surface((u, v) => { const a = lerp(-1.05, 1.05, u), r = lerp(8.2, 12.6 - 2.4 * Math.abs(a) ** 1.7, v); return at(a, r, 4.2 + 0.12 * (r - 8.2) - 0.9 * a * a * v); }, 20, 8), 'coral', { back: 'coral', id: newId() });
  return P;
}
