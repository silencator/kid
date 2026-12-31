// Materials: puppet skin, cloth, leather, clay hair (soft light, no outlines) and the baked places.
import * as T from 'three';
export { T };
export const V = (x, y, z = 0) => new T.Vector3(x, y, z), clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, k) => a + (b - a) * k, sm = (k) => (k = clamp(k), k * k * (3 - 2 * k)), seg = (t, a, b) => clamp((t - a) / (b - a)), E = (t, a, b) => sm(seg(t, a, b)), hash = (n) => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
export const cv = (w, h, f, srgb = true) => { const c = Object.assign(document.createElement('canvas'), { width: w, height: h }); f(c.getContext('2d'), w, h); const t = new T.CanvasTexture(c); if (srgb) t.colorSpace = T.SRGBColorSpace; t.anisotropy = 4; return t; };
// height tiles for the small surface detail
const tile = (kind) => { const n = 256, d = new Uint8Array(n * n * 4), R = (i) => hash(i + kind.length * 77); const G = {}; const noise = (x, y, f) => { const g = (a, b) => R(((a % f) + f) % f * 57 + ((b % f) + f) % f * 131 + f * 9), X = x / n * f, Y = y / n * f, a = Math.floor(X), b = Math.floor(Y), u = sm(X - a), v = sm(Y - b); return lerp(lerp(g(a, b), g(a + 1, b), u), lerp(g(a, b + 1), g(a + 1, b + 1), u), v); };
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { let h; if (kind === 'weave') { const k = 16, a = x / n * k, b = y / n * k, o = (Math.floor(a) + Math.floor(b)) % 2, u = Math.abs((a % 1) - .5) * 2, v = Math.abs((b % 1) - .5) * 2; h = (o ? 1 - u * u * .9 : 1 - v * v * .9) * .75 + noise(x, y, 32) * .25; } else if (kind === 'knit') { const k = 8, a = x / n * k, b = y / n * k, u = (a % 1), l = u < .5 ? u * 2 : (1 - u) * 2, q = ((b + l * .55) % 1 + 1) % 1; h = Math.sin(Math.PI * q) ** .7 * (.35 + .65 * Math.sin(Math.PI * ((u * 2) % 1)) ** .6) * .9 + noise(x, y, 64) * .1; } else if (kind === 'clay') h = noise(x, y, 8) * .5 + noise(x, y, 24) * .3 + noise(x, y, 64) * .2; else h = noise(x, y, 32) * .4 + noise(x, y, 90) * .6; d.set([h * 255, noise(x, y, 6) * 255, 0, 255], (y * n + x) * 4); }
  const t = new T.DataTexture(d, n, n); t.wrapS = t.wrapT = T.RepeatWrapping; t.minFilter = T.LinearMipmapLinearFilter; t.magFilter = T.LinearFilter; t.generateMipmaps = true; t.anisotropy = 4; t.needsUpdate = true; return t; };
const TL = {}; const tl = (k) => (TL[k] ||= tile(k));
// o: color, detail weave|clay|skin, ds detail size, bump, rough, spec, sss, decal (texture: left half front, right half back), box [x0,x1,y0,y1], col (use the painted colours)
export function mat(o) { const m = new T.MeshLambertMaterial({ color: o.color ? new T.Color(...o.color) : '#fff', side: o.side || T.FrontSide });
  const u = m.uu = { tD: { value: tl(o.detail || 'clay') }, uS: { value: new T.Vector4(o.ds || 6, o.bump ?? .5, o.spec ?? .15, o.gloss || 18) }, uSS: { value: o.sss || 0 }, tC: { value: o.decal || null }, uB: { value: new T.Vector4(...(o.box || [-.3, .3, -.1, .5])) } };
  m.onBeforeCompile = (s) => { Object.assign(s.uniforms, u);
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>
attribute vec4 aCol; ${o.rest ? 'attribute vec3 aRest;' : ''} varying vec4 vCol; varying vec3 vR, vRN;`).replace('#include <begin_vertex>', `#include <begin_vertex>
vCol = aCol; vR = ${o.rest ? 'aRest' : 'position'}; vRN = normal;`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
varying vec4 vCol; varying vec3 vR, vRN; uniform sampler2D tD, tC; uniform vec4 uS, uB; uniform float uSS;`)
      .replace('#include <lights_lambert_pars_fragment>', `#include <lights_lambert_pars_fragment>
float hAt(vec3 p, vec3 an) { vec3 q = p * uS.x; return texture2D(tD, q.zy).r * an.x + texture2D(tD, q.xz).r * an.y + texture2D(tD, q.xy).r * an.z; }
vec3 bumpN(vec3 N, vec2 dh, float k) { vec3 p = -vViewPosition, sx = dFdx(p), sy = dFdy(p); vec3 r1 = cross(sy, N), r2 = cross(N, sx); float d = dot(sx, r1); vec3 g = sign(d) * (dh.x * r1 + dh.y * r2); return normalize(abs(d) * N - k * g); }`)
      .replace('#include <map_fragment>', `vec3 an = abs(vRN); an = an * an * an; an /= an.x + an.y + an.z; vec2 dt = texture2D(tD, vR.zy * uS.x).rg * an.x + texture2D(tD, vR.xz * uS.x).rg * an.y + texture2D(tD, vR.xy * uS.x).rg * an.z; float hh = dt.x;
diffuseColor.rgb *= vCol.rgb * vCol.rgb * (.80 + .28 * dt.x) * (.93 + .14 * dt.y); float ao = vCol.a; float dec = 0.;
${o.glsl || ''} ${o.wrap ? `{ float A1 = atan(vR.x, vR.z) / 6.2831853; vec2 q = vec2(A1 * uB.y, (vR.y - uB.z) / (uB.w - uB.z)); vec2 gx = dFdx(vec2(fract(A1 + .5) * uB.y, q.y)), gy = dFdy(vec2(fract(A1 + .5) * uB.y, q.y)), hx = dFdx(q), hy = dFdy(q); if (abs(hx.x) + abs(hy.x) < abs(gx.x) + abs(gy.x)) { gx = hx; gy = hy; } vec4 c = textureGrad(tC, q, gx, gy); diffuseColor.rgb = mix(diffuseColor.rgb, c.rgb * (.92 + .1 * dt.x), c.a); }` : o.decal ? `{ vec2 q = vec2((vR.x - uB.x) / (uB.y - uB.x), (vR.y - uB.z) / (uB.w - uB.z)); if (vRN.z < 0.) q.x = 1. - q.x; q.x = clamp(q.x, .002, .998) * .5 + (vRN.z < 0. ? .5 : 0.); ${o.round ? 'q.x = .25;' : ''} vec4 c = texture2D(tC, q); float w = c.a${o.round ? '' : ' * smoothstep(.02, .18, abs(vRN.z))'}; diffuseColor.rgb = mix(diffuseColor.rgb, c.rgb * (.92 + .1 * dt.x), w); dec = w; }` : ''}`)
      .replace('#include <normal_fragment_maps>', `{ vec3 rx = dFdx(vR), ry = dFdy(vR); vec2 dh = vec2(hAt(vR + rx, an) - hAt(vR - rx, an), hAt(vR + ry, an) - hAt(vR - ry, an)) * .5 * (1. - .75 * dec)${o.decal ? ' + vec2(dFdx(dec), dFdy(dec)) * 1.6' : ''}; normal = bumpN(normal, dh, uS.y * .004); }`)
      .replace('#include <lights_fragment_end>', '#include <lights_fragment_end>\nreflectedLight.indirectDiffuse *= ao; reflectedLight.directDiffuse *= mix(1., ao, .55);')
      .replace('#include <opaque_fragment>', `vec3 Ve = normalize(vViewPosition); float fr = pow(1. - clamp(dot(normal, Ve), 0., 1.), 3.);
vec3 Lk = vec3(0.); 
#if NUM_DIR_LIGHTS > 0
{ vec3 H = normalize(directionalLights[0].direction + Ve); float lum = clamp(dot(reflectedLight.directDiffuse, vec3(.4)) / (dot(diffuseColor.rgb, vec3(.4)) + .02), 0., 1.2); Lk += directionalLights[0].color * pow(clamp(dot(normal, H), 0., 1.), uS.w) * uS.z * lum * .32; float wr = clamp(dot(normal, directionalLights[0].direction) * .5 + .5, 0., 1.); outgoingLight += uSS * diffuseColor.rgb * vec3(.55, .16, .07) * wr * wr * ao * dot(directionalLights[0].color, vec3(.33)) * .45; }
#endif
Lk += ambientLightColor * 0. + reflectedLight.indirectDiffuse * fr * (.35 + uS.z); outgoingLight += Lk;
#include <opaque_fragment>`); };
  m.customProgramCacheKey = () => 'pup' + (o.decal ? 1 : 0) + (o.round ? 'o' : '') + (o.rest ? 'r' : '') + (o.wrap ? 'w' : '') + (o.glsl || ''); return m; }
// places: light already baked in Blender. Moving things throw a real shadow on them.
export function baked(map, lm, o = {}) { return new T.ShaderMaterial({ lights: true, side: o.side || T.FrontSide, transparent: !!o.transparent, alphaTest: o.alphaTest || 0, uniforms: T.UniformsUtils.merge([T.UniformsLib.lights, { tM: { value: null }, tL: { value: null }, uK: { value: o.k || 1 }, uSh: { value: new T.Color(...(o.sh || [.50, .52, .62])) }, uT: { value: new T.Color(1, 1, 1) } }]),
  vertexShader: `#include <common>
#include <shadowmap_pars_vertex>
attribute vec2 uv1; varying vec2 a, b; varying vec3 vNw;
void main() { a = uv; b = uv1; 
#include <beginnormal_vertex>
#include <defaultnormal_vertex>
#include <begin_vertex>
#include <project_vertex>
#include <worldpos_vertex>
#include <shadowmap_vertex>
}`, fragmentShader: `#include <common>
#include <packing>
#include <lights_pars_begin>
#include <shadowmap_pars_fragment>
#include <shadowmask_pars_fragment>
uniform sampler2D tM, tL; uniform float uK; uniform vec3 uSh, uT; varying vec2 a, b;
void main() { vec4 c = texture2D(tM, a); ${o.alphaTest ? 'if (c.a < .5) discard;' : ''} vec3 l = texture2D(tL, b).rgb; l = l * l * ${(o.range || 4).toFixed(1)}; float lit = smoothstep(.25, 1.1, dot(l, vec3(.33))); vec3 s = mix(vec3(1.), uSh, (1. - getShadowMask()) * mix(.35, 1., lit)); gl_FragColor = vec4(c.rgb * uT * l * s * uK, c.a);
#include <colorspace_fragment>
}` }); }
export const setMaps = (m, map, lm) => { m.uniforms.tM.value = map; m.uniforms.tL.value = lm; return m; };
