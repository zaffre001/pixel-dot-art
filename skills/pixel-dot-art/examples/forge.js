// Reference model of a workshop with the smith at work: the reference picture of the lit style. `dot.py model forge.js` builds it, forge.py draws it.
// The room is built in the world: x to the right, y up, z toward the viewer, in dots at the smith's distance; the floor is y = 0.
import * as THREE from 'three';
import { Solid, boxes, courses, rnd } from 'solid';
import { group, place, deep } from 'scene';
import { smith, anvil } from './things.js';

const UP = [[1, 0, 0], [0, 0, 1], [0, 1, 0]], ROUND = [[1, 0, 0], [0, 1, 0], [0, 0, 1]];      // axes for upright drums, and for blocks

export function room() {
  const G = group(), { part, marks } = G, Zb = -78;                                          // Zb: the back wall
  // floor: flags that run away from us; the open joints lie across our view and keep it flat
  const flags = [];
  for (let z = 90, j = 0; z > Zb; j++) {
    const d = 15+rnd(j, 2)*7;
    for (let x = -230-rnd(j, 5)*20, i = 0; x < 250; i++) { const w = 22+rnd(i, j, 4)*20; flags.push({ c: [x+w/2, -2+rnd(i, j, 9)*.5, z-d/2], h: [w/2-.6, 2, d/2-1.9], r: [(rnd(i, j, 1)-.5)*.02, 0, (rnd(i, j, 2)-.5)*.02] }); x += w; }
    z -= d;
  }
  part('flags', 'STONE', boxes(flags), { weight: .8 }); part('soil', 'SOIL', boxes([{ c: [0, -2.2, 0], h: [260, 1, 100] }]), { weight: 1.9 });

  // back wall: a stone foot, plaster between timbers, a window
  const [x0, x1, y0, y1] = [-132, -84, 66, 116], beam = (ax, ay, bx, by, w, z = Zb+.5, d = 2.6) => ({ c: [(ax+bx)/2, (ay+by)/2, z], h: [Math.hypot(bx-ax, by-ay)/2, w/2, d], r: [0, 0, Math.atan2(by-ay, bx-ax)] });
  part('mortar', 'SOIL', boxes([{ c: [0, 14, Zb-4], h: [240, 16, 1.4] }]), { weight: 1.9 }); part('foot', 'STONE', boxes(courses(-240, 240, 0, 29, Zb, 17, 9.4, { seed: 3, jut: 1.4 })));
  part('plaster', 'PLASTER', boxes([[-240, x0, 29, 200], [x1, 240, 29, 200], [x0, x1, 29, y0], [x0, x1, y1, 200]].map(([a, b, c, d]) => ({ c: [(a+b)/2, (c+d)/2, Zb-3], h: [(b-a)/2, (d-c)/2, 1.5] }))));
  part('timbers', 'TIMBER', boxes([beam(-240, 31, 240, 31, 7), beam(-66, 34, -66, 200, 9), beam(-150, 34, -150, 200, 9), beam(56, 34, 56, 200, 9), beam(-62, 128, -20, 160, 6), beam(-240, 140, 240, 140, 9, Zb+1.5, 4)]));
  part('sash', 'TIMBER', boxes([beam(x0-3, y0-2.5, x1+3, y0-2.5, 5, Zb+2, 5), beam(x0-3, y1+2, x1+3, y1+2, 4), beam(x0-1.5, y0, x0-1.5, y1, 4), beam(x1+1.5, y0, x1+1.5, y1, 4), beam(-108, y0, -108, y1, 2, Zb-1, 1), beam(x0, 92, x1, 92, 2, Zb-1, 1)]));
  part('sky', 'SKY', boxes([{ c: [-108, 91, Zb-40], h: [60, 60, 1] }])); part('hills', 'HILL', new Solid(6).egg([-128, 50, Zb-34], [40, 30, 2], ROUND).egg([-86, 44, Zb-33], [34, 30, 2], ROUND));

  // hearth: brick with an arched mouth, a hood that narrows into the chimney
  const X0 = 66, X1 = 150, Zf = -24, mx = 106, my = 44, mr = 21, open = (x, y, a) => (y > 30-a && y < my && Math.abs(x-mx) < mr+a) || (y >= my && Math.hypot(x-mx, y-my) < mr+a), arch = [], block = (cx, cy, w, h) => ({ c: [cx, cy, Zf-32], h: [w, h, 30] });
  const bricks = courses(X0, X1, 0, 74, Zf, 11.5, 5.6, { seed: 11, jut: 1.1, keep: (x, y, w) => !open(x, y, 4+w*.35) });
  for (let j = 0; j < 13; j++) for (let i = 0; i < 5; i++) bricks.push({ c: [X0-1+rnd(i, j)*.6, 2.8+j*5.7, Zf-4-i*11-(j%2)*5], h: [2, 2.3, 5], r: [0, (rnd(j, i, 2)-.5)*.1, 0] });
  part('bricks', 'BRICK', boxes(bricks)); part('core', 'SOOT', boxes([block((X0+mx-mr)/2+1, 37, (mx-mr-X0)/2-1, 37), block((X1+mx+mr)/2, 37, (X1-mx-mr)/2, 37), block(mx, 70, mr+4, 5), block(mx, 14, mr+4, 14), { c: [mx, 50, Zf-50], h: [mr+4, 24, 2] }]), { weight: 1.9 });
  for (let i = 0; i < 13; i++) { const a = Math.PI*(i+.5)/13; arch.push({ c: [mx+Math.cos(a)*(mr+3.4), my+Math.sin(a)*(mr+3.4), Zf-1+rnd(i, 4)*.8], h: [4, 2.35, 2.6], r: [0, 0, a] }); }
  for (let j = 0; j < 2; j++) for (const s of [-1, 1]) arch.push({ c: [mx+s*(mr+3.4), 33.6+j*7, Zf-.6], h: [4, 3, 2.6] });
  part('arch', 'KEYSTONE', boxes(arch)); part('sill', 'STONE', boxes([{ c: [mx, 28, Zf+2.5], h: [34, 2.8, 7] }]));
  const hood = new THREE.CylinderGeometry(20, 47, 46, 4, 1).rotateY(Math.PI/4).scale(1.28, 1, .95).translate(108, 100, Zf-26).toNonIndexed(); hood.computeVertexNormals(); hood.setIndex([...Array(hood.attributes.position.count).keys()]);
  part('hood', 'IRON', hood); part('hoodrim', 'IRON', boxes([{ c: [108, 77, Zf-26], h: [45, 2.6, 33] }]));
  part('chimney', 'BRICK', boxes(courses(88, 128, 122, 200, Zf-12, 11.5, 5.6, { seed: 21, jut: .8 }))); part('flue', 'SOOT', boxes([{ c: [108, 160, Zf-20], h: [19.5, 40, 6] }]), { weight: 1.9 });
  // coals and flames
  const coals = new Solid(.8), fire = (k, seed, z) => { const S = new Solid(2.4); for (const [x, h, r] of [[-10, 15, 4.6], [-3, 25, 6], [5, 20, 5.6], [12, 12, 4]]) S.path([[mx+x, 33, z], [mx+x+(rnd(x, seed)-.5)*4, 33+h*.45*k, z], [mx+x+(rnd(x, seed, 2)-.5)*7, 33+h*k, z]], r*k, .5); return S; };
  for (let i = 0; i < 34; i++) coals.egg([mx+(rnd(i, 1)-.5)*36, 32+rnd(i, 2)*3.6, Zf-14+(rnd(i, 3)-.5)*18], 2.2+rnd(i, 4)*1.4);
  part('coals', 'COAL', coals, { step: .8 }); part('flame', 'FIRE', fire(1, 1, Zf-12)); part('flame core', 'FIRE2', fire(.62, 2, Zf-6)); marks.fire = [mx, 44, Zf+3];

  // water butt: staves that swell in the middle, two hoops, tongs left to cool
  const bx = -118, bz = 22, stave = (y) => 17.5+3.2*(1-(y/19)**2), butt = new Solid(.3).drum([bx, 19, bz], UP, stave, 19, .6).cut(new Solid().drum([bx, 38, bz], UP, 15.6, 5, .2), .3), hoops = new Solid(.2);
  butt.relief((x, y, z) => { const a = Math.atan2(z-bz, x-bx)/(2*Math.PI)*18; return Math.hypot(x-bx, z-bz) > 15.8 && Math.abs(a-Math.round(a)) < .08 ? .8 : 0; }); for (const y of [-12, 11]) hoops.drum([bx, 19+y, bz], UP, stave(y)+.6, 1.6, .3);
  part('butt', 'WOOD', butt, { step: .7 }); part('hoops', 'IRON', hoops); part('water', 'WATER', new Solid(.2).drum([bx, 34.4, bz], UP, 15.7, .6, .1));
  part('cooling tongs', 'STEEL', new Solid(.3).path([[bx+4, 30, bz-3], [bx+15, 58, bz-7]], .9).path([[bx+6, 30, bz-3], [bx+18, 57, bz-7]], .9), { step: .5, weight: 1.5 });

  // a bench under the window
  const by = 40, bench = [{ c: [-108, by, -56], h: [40, 2.2, 14] }, { c: [-108, 12, -56], h: [36, 1.4, 10] }]; for (const x of [-142, -74]) for (const z of [-46, -66]) bench.push({ c: [x, by/2, z], h: [2.6, by/2, 2.6] });
  part('bench', 'WOOD', boxes(bench)); part('crate', 'WOOD', boxes([0, 1, 2].map((j) => ({ c: [-104, 15.8+j*4, -46], h: [17, 1.7, 1] })).concat([{ c: [-104, 18, -57], h: [16.6, 5, 9] }])));
  part('jug', 'CLAY', new Solid(1.4).egg([-128, by+9, -52], [6.4, 7, 6.4], ROUND).drum([-128, by+17, -52], UP, (h) => 3+Math.max(0, h)*.5, 3, .5).path([[-122.6, by+16, -52], [-118.6, by+13, -52], [-121, by+7, -52]], 1.1));
  part('ingots', 'STEEL', boxes([[-98, 0], [-88, 0], [-93, 1]].map(([x, k]) => ({ c: [x, by+4.2+k*4, -50], h: [4.4, 1.9, 6], r: [0, k ? -.12 : .12, 0] }))));

  // tools on the wall
  const tools = new Solid(.3).path([...Array(11)].map((_, i) => { const a = Math.PI*(1.3-i*.16); return [27+Math.cos(a)*5.6, 97+Math.sin(a)*6.6, Zb+3.4]; }), 1.25);
  for (const [x, l] of [[-8, 26], [40, 24]]) for (const s of [-1, 1]) tools.path([[x+s*1.4, 105, Zb+4], [x+s*.4, 105-l*.6, Zb+4], [x+s*2.4, 105-l*.8, Zb+4], [x+s*.6, 105-l, Zb+4]], .85);
  part('rail', 'TIMBER', boxes([{ c: [16, 106, Zb+1], h: [32, 2, 1.4] }])); part('hung tools', 'STEEL', tools, { step: .5, weight: 1.8 });
  part('hung haft', 'WOOD', new Solid(.3).bone([10, 104, Zb+4], [10, 80, Zb+4], 1.2), { weight: 1.6 }); part('hung hammer', 'IRON', new Solid(.3).box([10, 101, Zb+5], ROUND, [6, 3, 2.6], .6), { step: .5 });

  // near us: a beam overhead, and a lantern on a chain
  const lx = 61, lz = 18, frame = new Solid(.3).drum([lx, 136, lz], UP, (h) => 4.6-h*1.6, 1.8, .3).drum([lx, 119, lz], UP, 4.8, 1.2, .3); for (const s of [-1, 1]) for (const t of [-1, 1]) frame.bone([lx+s*3.8, 119, lz+t*3], [lx+s*3.8, 135, lz+t*3], .55);
  part('lintel', 'TIMBER', boxes([{ c: [0, 158, 24], h: [260, 7, 6] }])); part('chain', 'IRON', new Solid(.2).bone([lx, 156, lz], [lx, 138, lz], .7), { step: .5, weight: 1.3 });
  part('lantern', 'IRON', frame, { step: .5 }); part('glass', 'GLASS', new Solid(.3).drum([lx, 127, lz], UP, 3.4, 6.4, .5), { step: .5 }); marks.lamp = [lx, 127, lz];
  return G;
}

/** The near plane, for the simple way only: the doorway through which we look in. It stands at the edges and leaves the work free. */
export function front() {
  const G = group(), { part } = G, z = 118;                                                 // so near, a dot of the picture is three quarters of one here
  G.marks.lamp = [61, 127, 18];                                                              // the lantern of the room: by this point the two views are laid over each other
  // an old post and beam, hewn with the axe: no edge of them is ruled
  const post = new Solid(1).box([-122.5, 80, z], ROUND, [8, 78, 7], 1.2), beam = new Solid(1).box([0, 151, z+4], ROUND, [170, 10.5, 7], 1.2);
  for (let i = 0, y = 2; y < 128; i++) { const l = 4+rnd(i, 3)*9; post.cut(new Solid().egg([-114+rnd(i, 4)*1.6, y+l, z+3], [2.6, l, 9], ROUND), 1); y += 2*l+3+rnd(i, 5)*16; }
  for (let i = 0, x = -96; x < 130; i++) { const l = 3+rnd(i, 6)*13; beam.cut(new Solid().egg([x+l, 140.6-rnd(i, 7)*1.8, z+4], [l, 1.6+rnd(i, 8)*2.4, 10], ROUND), 1); x += 2*l+4+rnd(i, 9)*34; }
  // splits along the grain, and iron straps
  const split = (list) => (u, v) => { for (const [a, b, at, bend] of list) if (u > a && u < b && Math.abs(v-at-Math.sin(u*.09+at)*bend) < .55) return .9; return 0; };
  const along = split([[-88, -30, 147, .9], [6, 64, 144.6, .8], [30, 52, 150.5, .5], [88, 130, 148, .8]]), up = split([[6, 34, -122, .7], [48, 92, -118.6, .6], [70, 84, -125, .4]]);
  beam.relief((x, y, zz) => (zz > z+9 ? along(x, y) : 0)); post.relief((x, y, zz) => (zz > z+5 ? up(y, x) : 0));
  part('front post', 'TIMBER', post, { step: 1 }); part('front beam', 'TIMBER', beam, { step: 1 });
  part('front brace', 'TIMBER', new Solid(.8).box([-104, 130, z+1], [[.72, .69, 0], [-.69, .72, 0], [0, 0, 1]], [21, 3.8, 4], 1), { step: .8 });
  part('front iron', 'IRON', new Solid(.3).box([-122.5, 103, z+7], ROUND, [9.4, 2.4, 1.6], .4).box([-122.5, 40, z+7], ROUND, [9.4, 2.4, 1.6], .4).box([-22, 151, z+11], ROUND, [3, 11.6, 1.6], .4).box([76, 151, z+11], ROUND, [3, 11.6, 1.6], .4), { step: .7 });
  // what hangs there: a bunch of horseshoes and a long chain with its hook
  const shoe = (S, x, y, r, tilt, d) => S.path([...Array(9)].map((_, i) => { const a = Math.PI*(1.28-i*.195)+tilt; return [x+Math.cos(a)*r, y+Math.sin(a)*r*1.12, d]; }), 1.4);
  const shoes = new Solid(.3); shoe(shoes, -103, 101, 6.4, .1, z+4); shoe(shoes, -99, 94, 6.4, -.45, z+7); shoe(shoes, -106, 90, 5.8, .55, z+9);
  part('front shoes', 'IRON', shoes, { step: .6, weight: 1.6 }); part('front thong', 'DARK', new Solid(.2).path([[-104, 131, z+5], [-103, 118, z+5], [-102.6, 106, z+6]], 1), { step: .5, weight: 1.5 });
  const chain = new Solid(.15), cx = 98; for (let i = 0; i < 6; i++) chain.path(i % 2 ? [[cx, 141-i*4.6, z+4], [cx, 136-i*4.6, z+4]] : [[cx-1.4, 141-i*4.6, z+4], [cx, 142-i*4.6, z+4], [cx+1.4, 141-i*4.6, z+4], [cx+1.4, 137-i*4.6, z+4], [cx, 136-i*4.6, z+4], [cx-1.4, 137-i*4.6, z+4], [cx-1.4, 141-i*4.6, z+4]], .85);
  chain.path([[cx, 112, z+4], [cx, 107, z+4], [cx+3.6, 103, z+4], [cx+2.4, 98.4, z+4], [cx-2, 98, z+4], [cx-4.2, 101.4, z+4]], 1.5, .8); part('front chain', 'IRON', chain, { step: .5, weight: 1.5 });
  // a keg in the corner with bars of iron and a finished sword standing in it
  const kx = 105, kz = 112, stave = (y) => 16.4+2.4*(1-(y/24)**2), keg = new Solid(.3).drum([kx, 20, kz], UP, stave, 24, .8).cut(new Solid().drum([kx, 43, kz], UP, 14.8, 5, .3), .3);
  keg.relief((x, y, z) => { const a = Math.atan2(z-kz, x-kx)/(2*Math.PI)*16; return Math.hypot(x-kx, z-kz) > 15 && Math.abs(a-Math.round(a)) < .07 ? .8 : 0; });
  part('front keg', 'TIMBER', keg, { step: .8 }); part('front hoops', 'IRON', new Solid(.3).drum([kx, 36, kz], UP, 19, 1.9, .4).drum([kx, 14, kz], UP, 20.2, 1.9, .4), { step: .7 });
  const bars = new Solid(.2); for (const [x, d, tx, ty, r] of [[-10, 3, -13, 60, 1.3], [-3, -6, -1, 74, 1.1], [7, -4, 9, 66, 1.4]]) bars.bone([kx+x, 38, kz+d], [kx+tx, ty, kz+d-4], r);
  part('front bars', 'IRON', bars, { step: .5, weight: 1.6 });
  const T = [[.98, .2, 0], [-.2, .98, 0], [0, 0, 1]];
  part('front blade', 'STEEL', new Solid(.2).box([kx-3, 56, kz+7], T, [2.4, 18, .7], .3), { step: .5, weight: 1.6 }); part('front guard', 'IRON', new Solid(.3).box([kx-7, 74, kz+7], T, [6.4, 1.3, 1.4], .4).bone([kx-7, 74, kz+7], [kx-9, 83, kz+7], 1.3).egg([kx-9.4, 85, kz+7], [2, 2, 2], ROUND), { step: .5, weight: 1.5 });
  return G;
}

let built;
const eye = () => deep(320, 180, { left: -160, bottom: -24, eye: 122, far: 460, x: -10 });
const scene = (what) => () => ({ size: [320, 180], eye: eye(), groups: [built ??= room(), place(smith(what), [-22, 0, 0], 40), place(anvil(), [-22, 0, 0], 40)] });
export const views = { lift: scene('lift'), blow: scene('blow'), front: () => ({ size: [320, 180], eye: eye(), groups: [front()] }) };
