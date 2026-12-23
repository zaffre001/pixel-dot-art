// Runs in the browser that `dot.py model` opens: builds each view of a model file, reads it off dot by dot, and hands the numbers back.
import * as THREE from 'three';
import { meshes, studio, clay } from 'scene';

const SS = 4;                                                         // every dot is looked at in 4 x 4 places
const data = (id, two) => new THREE.ShaderMaterial({ side: two ? THREE.DoubleSide : THREE.FrontSide, uniforms: { id: { value: id } },
  vertexShader: 'varying vec3 n; varying float z; void main(){ n = normalMatrix*normal; vec4 p = modelViewMatrix*vec4(position,1.); z = p.z; gl_Position = projectionMatrix*p; }',
  fragmentShader: 'varying vec3 n; varying float z; uniform float id; void main(){ vec3 m = normalize(n); if(!gl_FrontFacing) m = -m; gl_FragColor = vec4(m.xy, id, z); }' });

/** facing, part and depth of every place, as floats */
function look(R, S, root, cam, w, h) {
  const T = new THREE.WebGLRenderTarget(w*SS, h*SS, { type: THREE.FloatType, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter }), A = new Float32Array(w*SS*h*SS*4);
  root.children.forEach((m, i) => { m.material = data(i+1, m.userData.two); });
  R.setRenderTarget(T); R.setClearColor(0, 0); R.clear(); R.render(S, cam); R.readRenderTargetPixels(T, 0, 0, w*SS, h*SS, A); R.setRenderTarget(null); T.dispose(); return A;
}
/** one part to a dot: the one that fills most of it. Its mean facing and nearness, and how sharply its surface folds there (< 0: inward) */
function gather(A, w, h, parts) {
  const w4 = w*SS, h4 = h*SS, n = w*h, id = new Uint8Array(n), nx = new Int8Array(n), ny = new Int8Array(n), z = new Float32Array(n), fold = new Int8Array(n), at = (o) => Math.round(A[o*4+2]);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const got = new Map(); let full = 0;
    for (let b = 0; b < SS; b++) for (let a = 0; a < SS; a++) { const o = (h4-1-(y*SS+b))*w4+x*SS+a, k = at(o); if (k) { full++; got.has(k) ? got.get(k).push(o) : got.set(k, [o]); } }
    if (full < SS*SS/2) continue;
    let best = 0, most = 0; for (const [k, L] of got) { const c = L.length*parts[k-1].weight; if (c > most) { most = c; best = k; } }
    const L = got.get(best), i = y*w+x; let p = 0, q = 0, r = 0, d = 0; for (const o of L) { const a = A[o*4], b = A[o*4+1]; p += a; q -= b; r += Math.sqrt(Math.max(0, 1-a*a-b*b)); d += A[o*4+3]; }
    const l = Math.hypot(p, q, r) || 1; id[i] = best; nx[i] = Math.round(p/l*127); ny[i] = Math.round(q/l*127); z[i] = d/L.length;
    const o0 = (h4-1-y*SS-SS/2)*w4+x*SS+SS/2; let t = 0, c = 0;
    for (const [a, b] of [[-1, -1], [1, -1], [-1, 1], [1, 1], [0, 0]]) {
      const o = o0+a+b*w4, e = o+2, f = o-2, g = o+2*w4, m = o-2*w4; if (m < 0 || g >= w4*h4 || [e, f, g, m].some((v) => at(v) !== best)) continue;
      c++; t += A[e*4]-A[f*4]+A[g*4+1]-A[m*4+1]; if (Math.max(Math.abs(A[e*4+3]-A[f*4+3]), Math.abs(A[g*4+3]-A[m*4+3])) > 1.6) t -= .6;
    }
    if (c >= 3) fold[i] = Math.max(-127, Math.min(127, Math.round(t/c*50)));
  }
  let lo = 1e9, hi = -1e9; for (let i = 0; i < n; i++) if (id[i]) { lo = Math.min(lo, z[i]); hi = Math.max(hi, z[i]); }
  const near = new Uint16Array(n); for (let i = 0; i < n; i++) if (id[i]) near[i] = Math.round((z[i]-lo)*32);
  return { planes: [id, nx, ny, near, fold], lo };
}
const b64 = (list) => list.map((f) => { const u = new Uint8Array(f.buffer); let s = ''; for (let i = 0; i < u.length; i += 32768) s += String.fromCharCode(...u.subarray(i, i+32768)); return btoa(s); });

/** clay and black figures, to judge the form before any colour */
function sheet(R, S, root, cam, w, h) {
  const k = Math.max(2, Math.floor(Math.min(960/w, 900/h))), C = document.createElement('canvas'), g = C.getContext('2d'), box = new THREE.Box3().setFromObject(root), t = box.getCenter(new THREE.Vector3()); C.width = w*k*2+8; C.height = h*k;
  g.fillStyle = '#fff'; g.fillRect(0, 0, C.width, C.height); R.setPixelRatio(1); R.setSize(w*k, h*k, false); R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFSoftShadowMap; R.setClearColor(0xd8e2e8, 1);
  studio(S, cam, t, box.getSize(new THREE.Vector3()).length()*.6+10); const ink = new THREE.MeshBasicMaterial({ color: 0x101018, side: THREE.DoubleSide }), pale = new THREE.MeshBasicMaterial({ color: 0xe9eef1 });
  root.children.forEach((m) => { m.material = clay(m.userData.two); }); R.render(S, cam); g.drawImage(R.domElement, 0, 0);
  root.children.forEach((m) => { m.material = m.userData.figure ? ink : pale; }); R.render(S, cam); g.drawImage(R.domElement, w*k+8, 0); return C.toDataURL().split(',')[1];
}
const send = (path, o) => fetch(path, { method: 'POST', body: JSON.stringify(o) });
export async function run(model, only) {
  const views = (await import(model)).views; if (!views) throw new Error('the model file has no `export const views = { name: () => ({ size, eye, groups }) }`');
  const R = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); if (!R.extensions.get('EXT_color_buffer_float')) throw new Error('this browser cannot draw into float pictures (WebGL2 with EXT_color_buffer_float)');
  for (const name of Object.keys(views)) {
    if (only && only !== name) continue;
    const t0 = performance.now(), V = views[name](), [w, h] = V.size, S = new THREE.Scene(), root = meshes(V.groups), t1 = performance.now(); S.add(root); if (root.children.length > 255) throw new Error('more than 255 parts in one view');
    const parts = root.children.map((m) => m.userData), { planes, lo } = gather(look(R, S, root, V.eye, w, h), w, h, parts), marks = {};
    const put = (o, spot) => { if (!Array.isArray(o)) return Object.fromEntries(Object.entries(o).map(([k, v]) => [k, put(v, spot)])); if (typeof o[0] !== 'number') return o.map((v) => put(v, spot));
      const v = new THREE.Vector3(...o); if (spot) v.applyMatrix4(spot); v.applyMatrix4(V.eye.matrixWorldInverse); const z = v.z-lo; v.applyMatrix4(V.eye.projectionMatrix); return [(v.x+1)/2*w, (1-v.y)/2*h, z].map((c) => Math.round(c*100)/100); };
    for (const G of V.groups) for (const k in G.marks) marks[G.name ? G.name+'/'+k : k] = put(G.marks[k], G.spot);
    await send('view', { name, w, h, parts: parts.map((p) => [p.name, p.mat, p.figure]), marks, planes: b64(planes), sheet: sheet(R, S, root, V.eye, w, h), ms: [t1-t0, performance.now()-t1].map(Math.round), faces: root.children.reduce((a, m) => a+m.geometry.index.count/3, 0) });
  }
  await send('done', {});
}
