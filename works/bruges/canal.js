// Reference model of a canal in Bruges on a slow afternoon. `dot.py model canal.js` builds it, paint.py draws it and lets the water move.
// The world: x to the right, y up, z toward the viewer; the water is y = 0. The houses stand at z = -460, where one dot of the picture is two units.
import * as THREE from 'three';
import { Solid, boxes, rnd, sub, dot, unit } from 'solid';
import { lady, gentleman, sitter, rower } from './people.js';
import { group, place, deep } from 'scene';

const UP = [[1, 0, 0], [0, 0, 1], [0, 1, 0]], ROUND = [[1, 0, 0], [0, 1, 0], [0, 0, 1]], BANK = 12;
const eye = () => deep(352, 180, { left: -176, bottom: -12, eye: 94, far: 460, x: 0 });          // 24 dots more on either side than the picture shows: room for the camera to move
const X = (dot) => (dot-160)*2, box = (x0, x1, y0, y1, z, d = 4) => ({ c: [(x0+x1)/2, (y0+y1)/2, z-d/2], h: [Math.abs(x1-x0)/2, (y1-y0)/2, d/2] });

// ---- the far side: houses, a bridge, the belfry ----
/** One house, in dots of the picture: left edge, width, height of the wall, steps of the gable */
function house(G, k, wall, { at, w, high, steps = 5, cols = 3, rows = 3, door = false }) {
  const Z = -460, D = 2, x = (d) => X(at+d), y = (d) => d*D, W = [], P = [], F = [], S = [], part = (n, m, L, o) => L.length && G.part(n+' '+k, m, boxes(L), o);
  W.push(box(x(0), x(w), 0, y(high), Z, 30));
  const tread = w/2/(steps+.8), rise = 4;                                  // the stepped gable: each step a dot of pale stone on top
  for (let i = 0; i < steps; i++) { const a = tread*(i+.35); W.push(box(x(a), x(w-a), y(high+i*rise), y(high+(i+1)*rise), Z, 30)); for (const [p, q] of [[a, a+tread], [w-a-tread, w-a]]) S.push(box(x(p)-.6, x(q)+.6, y(high+(i+1)*rise)-.4, y(high+(i+1)*rise)+1.7, Z+1.2, 12)); }
  const top = high+steps*rise; W.push(box(x(w/2-2), x(w/2+2), y(top), y(top+4), Z, 20)); S.push(box(x(w/2-3), x(w/2+3), y(top+4), y(top+5), Z+1, 14));
  const win = (cx, cy, ww, hh) => { P.push(box(x(cx-ww/2), x(cx+ww/2), y(cy), y(cy+hh), Z+.6, 2)); F.push(box(x(cx-.5), x(cx+.5), y(cy), y(cy+hh), Z+1.4, 1)); F.push(box(x(cx-ww/2), x(cx+ww/2), y(cy+hh*.6)-1, y(cy+hh*.6)+1, Z+1.4, 1)); S.push(box(x(cx-ww/2-1), x(cx+ww/2+1), y(cy-1), y(cy), Z+2, 3)); };
  const gap = w/cols, floor = (high-8)/rows;
  for (let j = 0; j < rows; j++) for (let i = 0; i < cols; i++) if (!(door && !j && i === cols-1)) win(Math.round((i+.5)*gap)+.5, Math.round(9+j*floor), 5, Math.round(floor*.62));
  win(Math.round(w/2)+.5, high+2, 5, 6); if (top-high > 16) win(Math.round(w/2)+.5, high+11, 3, 4);
  if (door) { const cx = Math.round((cols-.5)*gap)+.5; P.push(box(x(cx-3), x(cx+3), 0, y(9), Z+.8, 2)); S.push(box(x(cx-4), x(cx+4), y(9), y(10), Z+2, 3)); }
  part('wall', wall, W); part('panes', 'PANE', P); part('bars', 'LIME', F); part('sills', 'LIME', S);
}
function town() {
  const G = group(), { part } = G;
  house(G, 1, 'ROSE', { at: -6, w: 31, high: 42, steps: 5, rows: 3 });
  house(G, 2, 'CREAM', { at: 26, w: 27, high: 50, steps: 4, rows: 4, door: true });
  house(G, 3, 'BRICK', { at: 54, w: 35, high: 40, steps: 6, rows: 3, cols: 4 });
  house(G, 4, 'OCHRE', { at: 90, w: 24, high: 34, steps: 4, rows: 3, cols: 2, door: true });
  part('quay', 'STONE', boxes([box(X(-10), X(116), 0, 10, -456, 8)])); part('quay top', 'LIME', boxes([box(X(-10), X(116), 10, 12, -454, 12)]));
  // roofs behind the gables
  const roof = (a, b, y0, y1, z) => { const S = new THREE.BufferGeometry(), x0 = X(a), x1 = X(b); S.setAttribute('position', new THREE.Float32BufferAttribute([x0, y0, z, x1, y0, z, x1-8, y1, z-40, x0+8, y1, z-40], 3)); S.setIndex([0, 1, 2, 0, 2, 3]); S.computeVertexNormals(); return S; };
  part('roof a', 'TILE', roof(112, 134, 66, 104, -520)); part('house a', 'CREAM', boxes([box(X(113), X(133), 0, 66, -520, 20)]));
  part('panes a', 'PANE', boxes([117, 123, 129].map((d) => box(X(d)-3, X(d)+3, 40, 54, -519, 2))));
  // the bridge: two round arches under a hump
  const z = -430, x0 = X(110), x1 = X(222), mid = (x0+x1)/2, S = new Solid(.5).own([mid, 20, z], 130, (x, y, q) => Math.max(y-(44-((x-mid)/112)**2*17), -y-30, Math.abs(q-z)-9, Math.abs(x-mid)-112), .5);
  for (const s of [-1, 1]) S.cut(new Solid().drum([mid+s*37, -1, z], ROUND, 27, 40, .2), .4);
  part('bridge', 'STONE', S, { step: 1.5 });
  const cap = new Solid(.5).own([mid, 30, z], 130, (x, y, q) => { const t = 44-((x-mid)/112)**2*17; return Math.max(y-t-2.4, t-1.6-y, Math.abs(q-z)-11, Math.abs(x-mid)-114); }, .5); part('coping', 'LIME', cap, { step: 1.2 });
  const ringS = new Solid(.3); for (const s of [-1, 1]) for (let i = 0; i <= 12; i++) { const a = Math.PI*i/12; ringS.box([mid+s*37+Math.cos(a)*29.5, -1+Math.sin(a)*29.5, z+9], [[Math.cos(a), Math.sin(a), 0], [-Math.sin(a), Math.cos(a), 0], [0, 0, 1]], [2.4, 3.6, 1.4], .3); }
  part('voussoirs', 'LIME', ringS, { step: 1 });
  return G;
}
function tower() {
  const G = group(), { part } = G;
  // the belfry: two square stages and an eight-sided lantern with small spires
  const bx = 34, bz = -800, T = [], L = [], Q = [], t = (a, b, y0, y1, d = 0) => box(bx+a, bx+b, y0, y1, bz+d, 40);
  T.push(t(-32, 32, 0, 150), t(-25, 25, 150, 222)); L.push(t(-34, 34, 148, 154, 2), t(-27, 27, 220, 226, 2));
  for (const s of [-1, 1]) { T.push(t(s*31-3, s*31+3, 150, 172, 1), t(s*24-2.6, s*24+2.6, 222, 242, 1)); Q.push(t(s*12-4.5, s*12+4.5, 166, 208, 1.5), t(s*15-3.5, s*15+3.5, 92, 126, 1.5)); }
  Q.push(t(-3.5, 3.5, 92, 126, 1.5));
  part('belfry', 'TOWER', boxes(T)); part('belfry bands', 'LIME', boxes(L)); part('belfry openings', 'PANE', boxes(Q));
  part('lantern', 'TOWER', new Solid(.4).drum([bx, 252, bz-20], UP, 16, 28, .4).drum([bx, 284, bz-20], UP, (h) => 12-h*.7, 6, .4)); part('lantern openings', 'PANE', boxes([-8, 0, 8].map((d) => box(bx+d-2.4, bx+d+2.4, 238, 268, bz-3, 2))));
  // the town behind: low roofs
  part('far roofs', 'TILE', boxes([box(-60, -4, 0, 78, -700, 20)]));
  return G;
}

// ---- trees ----
const lump = (x, y, z) => Math.sin(x*.42+Math.sin(z*.3))*Math.sin(y*.5+x*.13)*Math.sin(z*.4+y*.2);
function crown(c, r, n, seed, size = .46) {
  const S = new Solid(r*.12); for (let i = 0; i < n; i++) { const a = rnd(i, seed)*6.283, b = Math.acos(1-1.7*rnd(i, seed, 2)), q = .72; S.egg([c[0]+Math.cos(a)*Math.sin(b)*r*q, c[1]+Math.cos(b)*r*q*.86, c[2]+Math.sin(a)*Math.sin(b)*r*q], r*size*(.8+rnd(i, seed, 3)*.45)); }
  const k = 9/r; return S.egg(c, r*.72).relief((x, y, z) => lump(x*k, y*k, z*k)*r*.05);
}
function groves() {
  const G = group(), { part } = G;
  // behind the bridge and along the far end of the bank: low, so that heads and shoulders stand before the light
  [[92, 30, -560, 24], [140, 22, -600, 26], [190, 27, -540, 25], [244, 22, -500, 27], [300, 31, -470, 30], [352, 44, -470, 34]].forEach(([x, y, z, r], i) => part('grove '+i, 'FOLIAGE', crown([x, y, z], r, 16, i+3), { step: 2.4 }));
  return G;
}
function row() {
  const G = group(), { part } = G;
  // a row on the bank, their stems like bars in front of the light
  [[183, -300, 6], [226, -190, 6.6]].forEach(([x, z, r], i) => { part('stem '+i, 'BARK', new Solid(1).path([[x, BANK-2, z], [x-2, 60, z], [x+3, 130, z]], r, r*.6)); part('crown '+i, 'FOLIAGE', crown([x+4, 156-i*2, z], 48, 22, 11+i), { step: 2.4 }); });
  return G;
}
function near() {
  const G = group(), { part } = G, z = 62;
  part('trunk', 'BARK', new Solid(3).path([[146, 0, z], [141, 60, z], [143, 120, z], [152, 190, z]], 9.5, 7).path([[142, 116, z], [120, 142, z+4], [84, 158, z+6]], 4.6, 2.4).bone([146, 2, z], [128, -2, z+8], 6, 2.5).relief((x, y, q) => Math.sin(y*.16+Math.sin(x*.5)*1.4)*.35+Math.sin(x*1.1+y*.05)*.5), { step: 1.1 });
  const L = new Solid(1.6); [[150, 158, 20], [124, 163, 17], [100, 166, 16], [78, 168, 15], [56, 171, 13], [34, 173, 11], [14, 175, 8], [132, 148, 11], [108, 152, 9.5], [84, 155, 9], [62, 160, 8], [44, 164, 6]].forEach(([x, y, r], i) => { for (let j = 0; j < 6; j++) L.egg([x+(rnd(i, j)-.5)*r*1.7, y+(rnd(i, j, 2)-.5)*r*1.3, z+6+(rnd(i, j, 3)-.5)*r], r*(.42+rnd(i, j, 4)*.2)); });
  part('leaves', 'FOLIAGE', L.relief((x, y, q) => lump(x, y, q)*1.3), { step: 1.2 });
  return G;
}

// ---- what stands before everything: a dark frame at the edges of the picture ----
function frame() {
  const G = group(), { part } = G, z = 62, b = -90, Q = [];
  for (let i = 0; i < 22; i++) { const w = i%2 ? 28.6 : 26; Q.push({ c: [-146+w/2-6, i*8.4, z], h: [w/2+6, 4, 8] }); }          // the corner of a house, its stones long and short in turn
  part('pier', 'STONE', boxes(Q));
  const I = new Solid(.4).bone([-126, 144, z], [b+5, 144, z], 1, .8).path([[-126, 120, z], [-118, 121, z], [-110, 127, z], [-105, 136, z], [-99, 142, z], [-93, 143, z]], .8, .6).path([[-118, 143, z], [-113, 139, z], [-114, 134, z], [-118, 134, z], [-118.6, 137.4, z]], .7, .5).egg([b+6, 144, z], [1.6, 1.6, 1.6]).bone([b, 144, z], [b, 138, z], .6);
  I.drum([b, 135, z], UP, (h) => 4-h*.95, 3, .3).egg([b, 138.6, z], [1.3, 1.6, 1.3]).drum([b, 118.6, z], UP, 4.6, .9, .3).bone([b, 118, z], [b, 114.6, z], 1.5, .4);
  for (let i = 0; i < 6; i++) { const a = i*Math.PI/3+.2; I.bone([b+Math.cos(a)*5.6, 132, z+Math.sin(a)*5.6], [b+Math.cos(a)*4.1, 119, z+Math.sin(a)*4.1], .5); }
  part('iron', 'COAT', I, { step: .6 }); part('glass', 'STRAW', new Solid(.3).drum([b, 125.5, z], UP, (h) => 4.4+h*.11, 6.2, .3), { step: .6 });
  return G;
}

// ---- the bank ----
const SHORE = [[-46, 90], [-34, 44], [-22, 10], [2, -40], [24, -100], [52, -190], [88, -300], [118, -420], [128, -470]];
function sheet(rows, y) {                                                  // a level strip between pairs of points
  const pos = [], ix = []; rows.forEach(([x0, x1, z], i) => { pos.push(x0, y, z, x1, y, z); if (i) { const o = i*2; ix.push(o-2, o-1, o+1, o-2, o+1, o); } });
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(ix); g.computeVertexNormals(); return g;
}
/** the shadow of a crown on the grass: a long flat shape that points away from the sun */
const pool = (x, z, rx, rz, seed) => sheet([...Array(17)].map((_, i) => { const t = i/16*2-1, w = Math.sqrt(1-t*t)*rx*(1+.16*Math.sin(i*1.9+seed)); return [x-w+t*rx*.2, x+w*1.15+t*rx*.2, z-t*rz]; }), BANK+.2);
function bank() {
  const G = group(), { part } = G, side = new THREE.BufferGeometry(), pos = [], ix = [];
  part('grass', 'GRASS', sheet(SHORE.map(([x, z]) => [x, 460, z]), BANK));
  SHORE.forEach(([x, z], i) => { pos.push(x, BANK, z, x-3, -.5, z); if (i) { const o = i*2; ix.push(o-2, o, o+1, o-2, o+1, o-1); } });
  side.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); side.setIndex(ix); side.computeVertexNormals(); part('shore', 'EARTH', side, { two: true });
  // the wide shade in front, and the shadows of the row of trees
  part('shade front', 'GRASS', sheet([[-46, 460, 90], [-34, 460, 44], [-26, 460, 21], [-19.7, 460, 6], [20, 460, -3], [70, 460, 2], [71, 460, 1.8]].slice(0, 4).concat([[-8, 460, -18], [40, 460, -26]]), BANK+.15));
  part('shade 1', 'GRASS', pool(214, -196, 98, 26, 1)); part('shade 2', 'GRASS', pool(236, -306, 96, 26, 4)); part('shade 3', 'GRASS', pool(250, -430, 130, 24, 2));
  return G;
}

// ---- people (people.js), a dog and swans ----
function dog(name) {
  const G = group(name), S = new Solid(1.6).egg([0, 0, 10], [8, 4.4, 4.6]).egg([6, 0, 11], [4.4, 4.2, 5]).bone([7, 0, 13], [10, 0, 18], 3.6, 3).egg([11, 0, 19.4], [4, 3.4, 3.4]).bone([12, 0, 18.6], [16.4, 0, 17.8], 2.1, 1.5).path([[-7, 0, 12], [-10.6, 0, 15], [-10, 0, 19], [-7.4, 0, 19.4]], 1.5, 1.2);
  for (const [f, s] of [[7, 2.4], [5, -2.4], [-5, 2.6], [-7, -2.6]]) S.bone([f, s, 9], [f+.4, s, 1.4], 1.9, 1.4).egg([f+1.2, s, 1.2], [2, 1.5, 1.2]);
  for (const s of [-1, 1]) S.egg([8.6, s*3.2, 19.4], [1.6, 1, 3]); G.part('dog', 'BARK', S, { step: .6 }); G.marks.eye = [13, 3, 20.4]; G.marks.nose = [18, 0, 18.4]; return G;
}
function swan(name) {
  const G = group(name), { part, marks } = G;
  part('body', 'SWAN', new Solid(2).egg([0, 0, 3], [15, 8, 6.4]).bone([-10, 0, 6], [-19, 0, 10], 4, 1.2).keep((x, y, u) => u-.3)); for (const s of [1, -1]) part('wing'+s, 'SWAN', new Solid(2).egg([-2, s*5.4, 7.6], [12, 3.2, 5.6], [unit([1, 0, -.18]), [0, 1, 0], unit([.18, 0, 1])]).bone([-8, s*5, 9], [-17, s*3.6, 13], 3, .8).relief((x, y, u) => Math.max(0, Math.sin((x*.5+u)*1.1))*.5));
  part('neck', 'SWAN', new Solid(1).path([[11, 0, 5], [15, 0, 9], [15.6, 0, 14], [12.6, 0, 19], [11.4, 0, 24], [13.4, 0, 28], [16.4, 0, 29]], 3, 2).egg([17, 0, 28.8], [3.4, 2.4, 2.4]), { step: .6 }); part('bill', 'ORANGE', new Solid(.4).bone([19.6, 0, 28.4], [24, 0, 26.6], 1.4, 1), { step: .5, weight: 1.6 }); marks.eye = [18.6, 2, 29.4];
  return G;
}

const madam = (name, o) => lady(name, { hat: 'COAT', arms: { R: { hand: [14.5, -5, 66], pole: [-.5, -.7, -1], dir: [.2, .1, 1] }, L: { hand: [12, 7, 58], pole: [-1, .4, -.3], dir: [1, -.5, 0] } }, sun: [[14.8, -4.6, 68], [-.17, .02, 1], 45, 24, 'NIGHT'], ...o });
const angler = () => lady('angler', { dress: 'BLUE', arms: { R: { hand: [16, -2, 62], pole: [-.6, -.5, -1], dir: [.9, .2, .3] }, L: { hand: [21, 2, 65], pole: [-.5, .5, -1], dir: [.9, -.2, .3] } }, extra: (G) => { G.part('rod', 'WOOD', new Solid(.2).path([[10, -1, 60.5], [48, 0, 73.5], [84, 0, 81]], .9, .55), { step: .7, weight: 1.9 }); G.marks.tip = [84, 0, 81]; } });
const MAN = .76, WOMAN = .72;                                              // one height for everybody: who stands farther off is smaller only by the eye
// two pictures for the people, so that nobody is hidden by a neighbour: the camera shows what is behind
const folk = () => [place(madam('madam'), [86, BANK, 32], 172, WOMAN), place(sitter('sitter'), [66, BANK, -42], 168, WOMAN), place(rower('rower'), [2, BANK, 34], 173, MAN)];
const others = () => [place(gentleman('sir'), [124, BANK, 12], 172, MAN), place(dog('dog'), [44, BANK, 58], 178, .66), place(angler(), [54, BANK, -164], 174, WOMAN)];
const strollers = () => [
  place(madam('bridge lady', { dress: 'ROBE', hat: 'STRAW', sun: [[14.8, -4.6, 68], [-.17, .02, 1], 45, 24, 'PARASOL'] }), [-52, 39.5, -430], 176, .27), place(gentleman('bridge man'), [-39, 41, -430], 176, .285),
];
const swans = () => [place(swan('swan'), [-84, 0, -44], 172, .95), place(swan('mate'), [-52, 0, -150], 12, .9)];
/** the world upside down: what the still water shows */
const flip = (G) => ({ ...G, name: G.name || 'm', spot: new THREE.Matrix4().makeScale(1, -1, 1).multiply(G.spot ?? new THREE.Matrix4()) });
const S = (groups) => () => ({ size: [528, 270], eye: eye(), groups: groups() });
const water = () => { const G = group(); G.part('water', 'WATER', sheet([[-900, 900, 120], [-900, 900, -480]], 0)); return G; };
// every group is built once, however many pictures show it
const once = {}, get = (...f) => f.flatMap((g) => once[g.name] ??= [g()].flat());
/** A picture for each plane the camera moves apart from the others; `all` is the whole scene, for the shade they throw on each other. m...: the same planes in the water.
 *  The bank stands in the pictures of the trees and the people only to cover what is under the ground; paint.py leaves it out there. */
export const views = {
  all: S(() => get(town, tower, groves, row, bank, water, folk, others, strollers)), tower: S(() => get(tower, water)), town: S(() => get(town, groves, strollers, water)), ground: S(() => get(bank, water)), row: S(() => get(row, bank, water)),
  folk: S(() => get(folk, bank, water)), others: S(() => get(others, bank, water)), swans: S(() => get(water, swans)), front: S(() => get(water, near, frame)),
  mtower: S(() => get(tower).map(flip)), mtown: S(() => get(town, groves).map(flip)), mbank: S(() => get(row, bank, folk, others).map(flip)), mswans: S(() => get(swans).map(flip)) };
