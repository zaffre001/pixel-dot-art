// Five flat tones per material, cast shadows, and an outline drawn where one thing stands in front of another.
import * as THREE from 'three';
export const rgb = h => new THREE.Vector3(parseInt(h.slice(1, 3), 16) / 255, parseInt(h.slice(3, 5), 16) / 255, parseInt(h.slice(5, 7), 16) / 255);
export const ramps = {};                 // material name -> { value: [5 x Vector3] }, shared by every mesh that wears it
export function setRamps(table) {
  for (const [k, v] of Object.entries(table)) (ramps[k] ||= { value: [] }).value = v.map(rgb);
}
let count = 0;
const masking = { value: 0 };             // 1 while a mask is painted: then a piece without a lining (a bow, a brooch) has no inside
export const newId = () => 1 + (count++ % 126);          // an id fits in 7 bits; the 8th tells front from back
export function cloth(geometry, material, { back = null, metal = false, id = null, flat = false, light = 0, shadow = true, tone = null, shade = true } = {}) {
  const m = new THREE.MeshLambertMaterial({ color: 0xffffff, side: THREE.DoubleSide, flatShading: flat });
  m.onBeforeCompile = s => {
    s.uniforms.uRamp = ramps[material]; s.uniforms.uBack = ramps[back || material];
    s.uniforms.uMetal = { value: metal ? 1 : 0 }; s.uniforms.uLight = { value: light }; s.uniforms.uTone = { value: tone ?? -1 };
    s.fragmentShader = s.fragmentShader.replace('void main() {', `uniform vec3 uRamp[5]; uniform vec3 uBack[5]; uniform float uMetal; uniform float uLight; uniform int uTone;\nvoid main() {`)
      .replace('#include <opaque_fragment>', `
        float I = outgoingLight.r + 0.1 * max(0.0, dot(normal, normalize(vec3(0.5, -0.8, 0.25)))) + uLight;
        int k = I < 0.26 ? 0 : I < 0.50 ? 1 : I < 0.76 ? 2 : I < 0.935 ? 3 : 4;
        if (uMetal > 0.5) {               // dark, then light again on the far side
          float a = dot(normal, normalize(vec3(-0.62, 0.62, 0.0)));
          k = a > 0.72 ? 2 : a > 0.42 ? 4 : a > 0.12 ? 3 : a > -0.18 ? 2 : a > -0.55 ? 0 : a > -0.8 ? 2 : 1;
          if (I < 0.36) k = max(0, k - 1);
        }
        if (uTone >= 0) k = uTone;
        vec3 tone = gl_FrontFacing ? uRamp[k] : uBack[max(0, k - 1)];
        gl_FragColor = vec4(tone, 1.0);`)
      .replace('#include <tonemapping_fragment>', '').replace('#include <colorspace_fragment>', '');
  };
  m.customProgramCacheKey = () => 'cel' + (flat ? 1 : 0);
  const mesh = new THREE.Mesh(geometry, m);
  mesh.castShadow = shadow; mesh.receiveShadow = shade;
  const n = id ?? newId();
  const flatMat = new THREE.ShaderMaterial({
    side: THREE.DoubleSide, uniforms: { uRamp: ramps[material], uBack: ramps[back || material], uId: { value: n }, uLined: { value: back ? 1 : 0 }, uMasking: masking },
    vertexShader: 'void main(){ gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: 'uniform vec3 uRamp[5]; uniform vec3 uBack[5]; uniform float uId, uLined, uMasking; void main(){ gl_FragColor = vec4(gl_FrontFacing ? uRamp[0] : uBack[0], (uId + (gl_FrontFacing || uMasking > uLined ? 0.0 : 128.0)) / 255.0); }',
  });
  mesh.userData = { cel: m, id: flatMat };
  return mesh;
}

export class Painter {
  constructor(canvas) {
    this.r = new THREE.WebGLRenderer({ canvas, antialias: false, alpha: false, preserveDrawingBuffer: true });
    this.r.outputColorSpace = THREE.LinearSRGBColorSpace;
    this.r.shadowMap.enabled = true; this.r.shadowMap.type = THREE.PCFShadowMap;
    const t = () => new THREE.WebGLRenderTarget(4, 4, { minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, type: THREE.UnsignedByteType });
    this.color = t(); this.ids = t(); this.ids.depthTexture = new THREE.DepthTexture(4, 4, THREE.UnsignedIntType);
    this.quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({
      uniforms: { tC: { value: this.color.texture }, tI: { value: this.ids.texture }, tD: { value: this.ids.depthTexture }, px: { value: new THREE.Vector2() }, reach: { value: 1 }, range: { value: 1 }, ground: { value: new THREE.Vector3() }, sub: { value: 1 }, mask: { value: 0 } },
      vertexShader: 'varying vec2 v; void main(){ v = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }',
      fragmentShader: `varying vec2 v; uniform sampler2D tC, tI, tD; uniform vec2 px; uniform int reach; uniform float range; uniform vec3 ground; uniform int sub; uniform float mask;
        float idOf(vec2 p){ return floor(texture2D(tI, p).a * 255.0 + 0.5); }
        // the sample that stands for a dot: from the most common color among its samples
        vec2 pick(vec2 g){
          if (sub == 1) return g;
          vec2 best = g; float top = -1.0;
          for (int i = 0; i < 25; i++) {
            vec2 p = g + (vec2(float(i % 5), float(i / 5)) - 2.0) / 5.0 * px; vec4 a = texture2D(tC, p); float n = 0.0;
            for (int j = 0; j < 25; j++) { vec4 b = texture2D(tC, g + (vec2(float(j % 5), float(j / 5)) - 2.0) / 5.0 * px); if (distance(a, b) < 0.01) n += 1.0; }
            if (n > top) { top = n; best = p; }
          }
          return best;
        }
        void main(){
          vec2 cell = (floor(v / px) + 0.5) * px, g = pick(cell);
          vec4 me = texture2D(tI, g); float d = texture2D(tD, g).r * range; float id = floor(me.a * 255.0 + 0.5);
          vec4 c = texture2D(tC, g); vec3 line = vec3(0.0); float best = 1e9;
          for (int i = 0; i < 4; i++) for (int k = 1; k <= 6; k++) {
            if (k > reach) break;
            vec2 o = (i == 0 ? vec2(1,0) : i == 1 ? vec2(-1,0) : i == 2 ? vec2(0,1) : vec2(0,-1)) * float(k) * px;
            vec2 q = sub == 1 ? g + o : pick(cell + o); vec4 n = texture2D(tI, q); float e = texture2D(tD, q).r * range, nid = floor(n.a * 255.0 + 0.5);
            if (nid < 0.5) continue;
            bool other = nid != id && e < d - (sub == 1 ? 0.35 : 2.2), self = nid == id && e < d - 4.0;
            if ((other || self) && e < best) { best = e; line = n.rgb; }
          }
          if (mask > 0.5) gl_FragColor = vec4(best < 1e8 || (id > 0.5 && id < 128.0) ? 1.0 : 0.0, id > 0.5 || best < 1e8 ? 1.0 : 0.0, best < 1e8 ? 1.0 : 0.0, 1.0);
          else if (best < 1e8) gl_FragColor = vec4(line, 1.0);
          else gl_FragColor = id < 0.5 ? vec4(c.a > 0.5 ? c.rgb : ground, 1.0) : vec4(c.rgb, 1.0);
        }`,
    }));
    this.flat = new THREE.Scene(); this.flat.add(this.quad); this.eye = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
  }
  // dot: screen pixels per dot (0: as sharp as the screen)
  // mask: paint red where cloth turns its outer side to the viewer, green where there is anything, blue on lines
  paint(scene, camera, w, h, dot, unit, ground, { mask = false, lines = true } = {}) {
    this.r.setSize(w, h, false);
    const W = dot ? Math.max(1, Math.floor(w / dot)) : w, H = dot ? Math.max(1, Math.floor(h / dot)) : h, S = dot ? 5 : 1;
    this.color.setSize(W * S, H * S); this.ids.setSize(W * S, H * S);
    const u = this.quad.material.uniforms;
    u.px.value.set(1 / W, 1 / H); u.sub.value = S; u.reach.value = !lines ? 0 : dot ? 1 : Math.max(1, Math.min(6, Math.round(unit * 0.42))); u.range.value = camera.far - camera.near;
    u.ground.value.copy(ground); u.mask.value = masking.value = mask ? 1 : 0;
    const guides = [];
    scene.traverse(o => { if (o.isLine) guides.push([o, o.visible]); });
    this.r.setClearColor(0x000000, 0);
    this.r.setRenderTarget(this.color); this.r.clear(); this.r.render(scene, camera);
    guides.forEach(([o]) => { o.visible = false; });
    scene.traverse(o => { if (o.isMesh && o.userData.id) o.material = o.userData.id; });
    const sm = this.r.shadowMap.enabled; this.r.shadowMap.enabled = false;
    this.r.setRenderTarget(this.ids); this.r.clear(); this.r.render(scene, camera);
    this.r.shadowMap.enabled = sm;
    scene.traverse(o => { if (o.isMesh && o.userData.cel) o.material = o.userData.cel; });
    guides.forEach(([o, v]) => { o.visible = v; });
    this.r.setRenderTarget(null); this.r.render(this.flat, this.eye);
  }
}
