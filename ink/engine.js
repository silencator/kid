// Ink engine: flat colours, one hard shadow, ink lines found from ids + depth. Everything is drawn at 2x and made smaller.
import * as T from 'three';
T.ColorManagement.enabled = false;
export { T };
export const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, k) => a + (b - a) * k;
export const E = (t, a, b) => { const k = clamp((t - a) / (b - a)); return k * k * (3 - 2 * k); };
// smooth keys without overshoot: [[t, v...], ...]
export const kf = (K, t) => { const n = K.length; if (t <= K[0][0]) return K[0].slice(1); if (t >= K[n - 1][0]) return K[n - 1].slice(1); let i = 0; while (t > K[i + 1][0]) i++; const a = K[i], b = K[i + 1], h = b[0] - a[0], u = (t - a[0]) / h, sl = (p, q, j) => (q[j] - p[j]) / (q[0] - p[0]), m = (k, j) => { if (k <= 0 || k >= n - 1) return 0; const s0 = sl(K[k - 1], K[k], j), s1 = sl(K[k], K[k + 1], j); return s0 * s1 <= 0 ? 0 : 2 * s0 * s1 / (s0 + s1); };
  return a.slice(1).map((_, q) => { const j = q + 1, u2 = u * u, u3 = u2 * u; return (2 * u3 - 3 * u2 + 1) * a[j] + (u3 - 2 * u2 + u) * h * m(i, j) + (3 * u2 - 2 * u3) * b[j] + (u3 - u2) * h * m(i + 1, j); }); };
// --style=1080x1440 sets the size of the picture (big = 1080x1920)
const st = new URLSearchParams(location.search).get('style') || '720x1280', size = (st === 'big' ? '1080x1920' : st).split('x').map(Number); export const W = size[0], H = size[1], SS = 2, wide = W / H, scene = new T.Scene(), SUN = V(.55, .62, .42).normalize();
const white = new T.DataTexture(new Uint8Array([255, 255, 255, 255]), 1, 1); white.needsUpdate = true;
const G = { sunM: { value: new T.Matrix4() }, sunMap: { value: null }, sun: { value: SUN }, shade: { value: new T.Color('#5f76a0') }, tree: { value: 1 }, time: { value: 0 } };
const NOISE = `float h21(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);} float ns(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);} float fb(vec2 p){return ns(p)*.5+ns(p*2.1+3.)*.27+ns(p*4.3+7.)*.15+ns(p*9.+1.)*.08;}`;
let ID = 1; export const nid = () => ID++;
// o: color, shade (own shadow colour), id, map, flat (no light), side, ground, net, hi (light patch colour for hair and boots)
export const mat = (o = {}) => new T.ShaderMaterial({ glslVersion: T.GLSL3, side: o.side ?? T.DoubleSide, defines: { ...(o.ground ? { GROUND: 1 } : {}), ...(o.flat ? { FLAT: 1 } : {}), ...(o.net ? { NET: 1 } : {}), ...(o.hi ? { HI: 1 } : {}), ...(o.cut ? { CUT: 1 } : {}) },
  uniforms: { ...G, col: { value: new T.Color(o.color || '#fff') }, sh: { value: o.shade ? new T.Color(o.shade) : new T.Color(-1, 0, 0) }, hi: { value: new T.Color(o.hi || '#fff') }, map: { value: o.map || white }, id: { value: o.id ?? nid() }, rep: { value: new T.Vector2(...(o.rep || [1, 1])) } },
  vertexShader: `out vec3 wp,wn,vn;out vec2 vu;out float vz;void main(){vu=uv;vec4 w=modelMatrix*vec4(position,1.);wp=w.xyz;wn=mat3(modelMatrix)*normal;vn=normalMatrix*normal;vec4 m=viewMatrix*w;vz=-m.z;gl_Position=projectionMatrix*m;}`,
  fragmentShader: `precision highp float;in vec3 wp,wn,vn;in vec2 vu;in float vz;layout(location=0) out vec4 o0;layout(location=1) out vec4 o1;uniform vec3 col,sh,sun,shade,hi;uniform float id,tree,time;uniform sampler2D map,sunMap;uniform mat4 sunM;uniform vec2 rep;${NOISE}
  float lit1(ivec2 p,float z){return z-.0016<texelFetch(sunMap,p,0).r?1.:0.;}
  float sm(vec3 p){vec4 q=sunM*vec4(p,1.);vec3 c=q.xyz*.5+.5;if(c.x<.001||c.y<.001||c.x>.999||c.y>.999||c.z>1.)return 1.;vec2 u=c.xy*4096.-.5;ivec2 i=ivec2(floor(u));vec2 f=fract(u);float s=mix(mix(lit1(i,c.z),lit1(i+ivec2(1,0),c.z),f.x),mix(lit1(i+ivec2(0,1),c.z),lit1(i+ivec2(1,1),c.z),f.x),f.y);return smoothstep(.35,.65,s);}
  float trees(vec3 p){vec2 g=p.xz-sun.xz*p.y/sun.y;float w=max(smoothstep(1.6,4.8,g.y)*.80,smoothstep(-6.4,-9.,g.y)*.66);w=max(w,smoothstep(18.,21.,g.x)*.64);float n=fb(vec2(g.x*.33+time*.012,g.y*1.15+4.))*.75+fb(vec2(g.x*1.3,g.y*5.))*.25;return 1.-tree*smoothstep(.0,.018,w*.86-n-.05*(1.-w));}
  void main(){
  #ifdef NET
    vec2 q=abs(fract(vu*rep)-.5);float l=max(q.x,q.y),aw=fwidth(vu.x*rep.x)+fwidth(vu.y*rep.y);if(l<.5-.07-aw*.3)discard;o0=vec4(col,1.);o1=vec4(-1.,0.,0.,vz);return;
  #endif
    vec4 tx=texture(map,vu*rep);
  #ifdef CUT
    if(tx.a<.5)discard;
  #endif
    vec3 c=col*tx.rgb,n=normalize(wn);if(dot(n,cameraPosition-wp)<0.)n=-n;
  #ifdef GROUND
    float st=step(.5,fract(wp.x/4.4));c=mix(col,col*vec3(.90,.965,.72),st);float br=fb(vec2(wp.x*.7,wp.z*9.));c=mix(c,c*vec3(1.05,1.02,1.18),smoothstep(.56,.58,br)*.55);
    float pl=0.,aw=.012;
    #define LINE(d,w) pl=max(pl,1.-smoothstep(w-aw,w+aw,abs(d)))
    if(abs(wp.z)<9.){LINE(wp.x-17.,.06);} if(wp.x<17.05){if(abs(wp.z)<5.5)LINE(wp.x-5.,.06);if(wp.x>5.&&wp.x<17.){LINE(wp.z-5.5,.06);LINE(wp.z+5.5,.06);} LINE(wp.z-9.,.06);LINE(wp.z+9.,.06);}
    vec3 wl=vec3(.99,1.,.93);c=mix(c,wl,pl*step(.16,fb(wp.xz*14.)));
  #endif
  #ifndef FLAT
    float nl=dot(n,sun),L=smoothstep(.10,.14,nl);L*=sm(wp+n*.014);L=min(L,trees(wp));
    vec3 dk=sh.r<0.?c*shade:sh*tx.rgb;
    #ifdef GROUND
      dk=mix(sh,sh*vec3(.9,.97,1.),st);dk=mix(dk,vec3(.62,.80,.74),pl);
    #endif
    #ifdef HI
      float e=smoothstep(.62,.66,nl+ (fb(wp.xy*26.)-.5)*.5);c=mix(c,hi,e);
    #endif
    c=mix(dk,c,L);
  #endif
    o0=vec4(c,1.);o1=vec4(id,normalize(vn).xy,vz);}` });
export const add = (p, g, m, pos, rot) => { const o = new T.Mesh(g, m); if (pos) o.position.set(...pos); if (rot) o.rotation.set(...rot); p.add(o); o.frustumCulled = false; return o; };
// a skin through rings {c, x, z, a, b}: rebuilt every frame
export class Loft { constructor(p, n, m, mat, caps = 1) { this.n = n; this.m = m; const g = this.g = new T.BufferGeometry(), N = n * (m + 1) + 2; this.P = new Float32Array(N * 3); const uv = new Float32Array(N * 2), ix = []; for (let i = 0; i < n; i++) for (let j = 0; j <= m; j++) { const k = i * (m + 1) + j; uv[k * 2] = j / m; uv[k * 2 + 1] = i / (n - 1); if (i < n - 1 && j < m) ix.push(k, k + 1, k + m + 1, k + 1, k + m + 2, k + m + 1); }
    if (caps) for (let j = 0; j < m; j++) { ix.push(N - 2, j + 1, j); const a = (n - 1) * (m + 1); ix.push(N - 1, a + j, a + j + 1); } uv[N * 2 - 1] = 1; g.setAttribute('position', new T.BufferAttribute(this.P, 3)); g.setAttribute('uv', new T.BufferAttribute(uv, 2)); g.setAttribute('normal', new T.BufferAttribute(new Float32Array(N * 3), 3)); g.setIndex(ix); this.mesh = add(p, g, mat); }
  set(R) { const { P, n, m } = this, put = (k, v) => { P[k * 3] = v.x; P[k * 3 + 1] = v.y; P[k * 3 + 2] = v.z; }, v = V(); for (let i = 0; i < n; i++) { const r = R[i], e = r.e || 1; for (let j = 0; j <= m; j++) { const t = j / m * 2 * Math.PI, c = Math.cos(t), s = Math.sin(t); put(i * (m + 1) + j, v.copy(r.c).addScaledVector(r.x, Math.sign(c) * Math.abs(c) ** e * r.a).addScaledVector(r.z, Math.sign(s) * Math.abs(s) ** e * r.b)); } } const q = n * (m + 1); put(q, R[0].c); put(q + 1, R[n - 1].c);
    this.g.attributes.position.needsUpdate = true; this.g.computeVertexNormals(); const A = this.g.attributes.normal.array; for (let i = 0; i < n; i++) { const a = i * (m + 1) * 3, b = a + m * 3, s = [0, 1, 2].map((k) => A[a + k] + A[b + k]), l = Math.hypot(...s) || 1; for (let k = 0; k < 3; k++) A[a + k] = A[b + k] = s[k] / l; } this.g.attributes.normal.needsUpdate = true; } }
// surface nets: an sdf becomes a smooth mesh
export const mesh = (f, lo, hi, s) => { const n = [0, 1, 2].map((i) => Math.ceil((hi[i] - lo[i]) / s) + 1), [X, Y, Z] = n, D = new Float32Array(X * Y * Z), at = (i, j, k) => i + X * (j + Y * k); for (let k = 0; k < Z; k++) for (let j = 0; j < Y; j++) for (let i = 0; i < X; i++) D[at(i, j, k)] = f(lo[0] + i * s, lo[1] + j * s, lo[2] + k * s);
  const I = new Int32Array(X * Y * Z).fill(-1), P = [], ix = [], ED = []; for (let a = 0; a < 8; a++) for (const b of [1, 2, 4]) if (!(a & b)) ED.push([a, a | b]);
  for (let k = 0; k < Z - 1; k++) for (let j = 0; j < Y - 1; j++) for (let i = 0; i < X - 1; i++) { const d = []; let neg = 0; for (let c = 0; c < 8; c++) { d[c] = D[at(i + (c & 1), j + (c >> 1 & 1), k + (c >> 2))]; if (d[c] < 0) neg++; } if (!neg || neg === 8) continue; let x = 0, y = 0, z = 0, m = 0; for (const [a, b] of ED) if ((d[a] < 0) !== (d[b] < 0)) { const t = d[a] / (d[a] - d[b]); x += (a & 1) + t * ((b & 1) - (a & 1)); y += (a >> 1 & 1) + t * ((b >> 1 & 1) - (a >> 1 & 1)); z += (a >> 2) + t * ((b >> 2) - (a >> 2)); m++; } I[at(i, j, k)] = P.length / 3; P.push(lo[0] + (i + x / m) * s, lo[1] + (j + y / m) * s, lo[2] + (k + z / m) * s); }
  for (let k = 1; k < Z - 1; k++) for (let j = 1; j < Y - 1; j++) for (let i = 1; i < X - 1; i++) { const a = D[at(i, j, k)] < 0, q = (b, p) => { if (a === b) return; const [r, s2, t, u] = a ? p : [p[3], p[2], p[1], p[0]]; ix.push(r, s2, t, r, t, u); }; q(D[at(i + 1, j, k)] < 0, [I[at(i, j - 1, k - 1)], I[at(i, j, k - 1)], I[at(i, j, k)], I[at(i, j - 1, k)]]); q(D[at(i, j + 1, k)] < 0, [I[at(i - 1, j, k - 1)], I[at(i - 1, j, k)], I[at(i, j, k)], I[at(i, j, k - 1)]]); q(D[at(i, j, k + 1)] < 0, [I[at(i - 1, j - 1, k)], I[at(i, j - 1, k)], I[at(i, j, k)], I[at(i - 1, j, k)]]); }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(new Float32Array(P.length / 3 * 2).fill(.5), 2)); g.setIndex(ix); g.computeVertexNormals(); return g; };
export const sd = { ell: (x, y, z, a, b, c) => { const k = Math.hypot(x / a, y / b, z / c), l = Math.hypot(x / a / a, y / b / b, z / c / c); return l < 1e-9 ? -Math.min(a, b, c) : k * (k - 1) / l; }, cap: (x, y, z, A, B, r, r2 = r) => { const b = [B[0] - A[0], B[1] - A[1], B[2] - A[2]], p = [x - A[0], y - A[1], z - A[2]], h = clamp((p[0] * b[0] + p[1] * b[1] + p[2] * b[2]) / (b[0] ** 2 + b[1] ** 2 + b[2] ** 2)); return Math.hypot(p[0] - b[0] * h, p[1] - b[1] * h, p[2] - b[2] * h) - lerp(r, r2, h); }, u: (a, b, k) => { const h = Math.max(k - Math.abs(a - b), 0) / k; return Math.min(a, b) - h * h * k / 4; }, s: (a, b, k) => -sd.u(-a, b, k) };
// ---- the picture ----
const gl = document.createElement('canvas'), R = new T.WebGLRenderer({ canvas: gl, antialias: false, preserveDrawingBuffer: true }); R.setSize(W, H, false); R.outputColorSpace = T.LinearSRGBColorSpace; T.ColorManagement.enabled = false;
const rt = new T.WebGLRenderTarget(W * SS, H * SS, { count: 2, type: T.HalfFloatType, minFilter: T.NearestFilter, magFilter: T.NearestFilter }), sunT = new T.WebGLRenderTarget(4096, 4096, { type: T.FloatType, format: T.RedFormat, minFilter: T.NearestFilter, magFilter: T.NearestFilter }); G.sunMap.value = sunT.texture;
const line = new T.WebGLRenderTarget(W, H, { type: T.HalfFloatType, minFilter: T.LinearFilter, magFilter: T.LinearFilter }), b1 = new T.WebGLRenderTarget(W / 4, H / 4, { type: T.HalfFloatType }), b2 = b1.clone();
const depthM = new T.ShaderMaterial({ side: T.DoubleSide, vertexShader: 'void main(){gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'void main(){gl_FragColor=vec4(gl_FragCoord.z,0.,0.,1.);}' });
const sunC = new T.OrthographicCamera(-5, 5, 5, -5, .1, 80), fsq = new T.Mesh(new T.PlaneGeometry(2, 2)), fs = new T.Scene(), fc = new T.Camera(); fsq.frustumCulled = false; fs.add(fsq);
const pass = (u, f) => new T.ShaderMaterial({ uniforms: u, depthTest: false, depthWrite: false, vertexShader: 'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: 'varying vec2 v;' + f });
const inkM = pass({ a: { value: rt.textures[0] }, d: { value: rt.textures[1] }, w: { value: 1 }, px: { value: new T.Vector2(W * SS, H * SS) }, ink: { value: new T.Color('#0d1a22') }, seed: { value: 0 } }, `uniform sampler2D a,d;uniform float w,seed;uniform vec2 px;uniform vec3 ink;${NOISE}
  float edge(vec2 p){vec4 c=texture2D(d,p/px);float e=0.;bool nt=c.r<-.5&&c.r>-1.5;if(c.r<0.&&!nt)return 0.;float r=w*(.72+.75*ns(p/95.+seed))*(nt?.34:clamp(13./max(c.a,1.),.34,1.25));for(int i=0;i<8;i++){float t=float(i)*.785398;vec4 q=texture2D(d,(p+r*vec2(cos(t),sin(t)))/px);bool qn=q.r<-.5&&q.r>-1.5;if(nt){if(q.r>1.5&&q.a<c.a-.25)e=1.;continue;}if(qn){if(c.r>1.5&&c.a<q.a-.25)e=1.;continue;}if(q.r<0.)continue;float near=min(c.a,q.a);if(abs(c.r-q.r)>.5){if(near<70.)e=1.;}else if(c.r>1.5){if(abs(c.a-q.a)>.05+near*.004)e=1.;}}return e;}
  void main(){vec3 s=vec3(0.);for(int y=0;y<2;y++)for(int x=0;x<2;x++){vec2 p=floor(v*px/2.)*2.+vec2(x,y)+.5;vec3 c=texture2D(a,p/px).rgb;s+=mix(c,ink,edge(p)*.94);}gl_FragColor=vec4(s/4.,1.);}`);
const blur = pass({ a: { value: null }, s: { value: new T.Vector2() }, cut: { value: 0 } }, `uniform sampler2D a;uniform vec2 s;uniform float cut;void main(){vec3 c=vec3(0.);float w=0.;for(int i=-7;i<=7;i++){float g=exp(-float(i*i)/22.);vec3 q=texture2D(a,v+s*float(i)).rgb;if(cut>0.)q=max(q-cut,0.);c+=q*g;w+=g;}gl_FragColor=vec4(c/w,1.);}`);
const end = pass({ a: { value: line.texture }, b: { value: b1.texture }, glow: { value: 1 }, seed: { value: 0 } }, `uniform sampler2D a,b;uniform float seed,glow;${NOISE}void main(){vec3 c=texture2D(a,v).rgb,g=texture2D(b,v).rgb;c=c+g*.55*glow*(1.-c*.6);c=mix(c,c*c*(3.-2.*c),.18);float r=distance(v,vec2(.5,.52));c*=1.-.16*smoothstep(.42,.85,r);c+=(h21(gl_FragCoord.xy+seed*17.)-.5)*.016;gl_FragColor=vec4(c,1.);}`);
const quad = (m, t) => { fsq.material = m; R.setRenderTarget(t); R.render(fs, fc); };
export const cam = new T.PerspectiveCamera(24, W / H, .1, 300);
export const draw = (o = {}) => { const c = o.center || [0, 0, 0], a = o.area || 5; G.time.value = o.t || 0; G.tree.value = o.tree ?? 1; Object.assign(sunC, { left: -a, right: a, top: a, bottom: -a }); sunC.position.set(...c).addScaledVector(SUN, 30); sunC.lookAt(...c); sunC.updateProjectionMatrix(); sunC.updateMatrixWorld(); G.sunM.value.multiplyMatrices(sunC.projectionMatrix, sunC.matrixWorldInverse);
  const hid = []; scene.traverse((x) => { if (x.userData.noShadow && x.visible) { x.visible = false; hid.push(x); } }); scene.overrideMaterial = depthM; R.setClearColor('#ffffff', 1); R.setRenderTarget(sunT); R.clear(); R.render(scene, sunC); scene.overrideMaterial = null; hid.forEach((x) => (x.visible = true));
  cam.updateProjectionMatrix(); cam.updateMatrixWorld(); R.setClearColor('#58c3cf', 1); R.setRenderTarget(rt); R.clear(); R.render(scene, cam);
  inkM.uniforms.w.value = (o.w || 1.9) * SS * Math.min(W, H) / 1080; inkM.uniforms.seed.value = Math.floor((o.t || 0) * 8) * 3.7; end.uniforms.seed.value = Math.floor((o.t || 0) * 12) % 97; end.uniforms.glow.value = o.glow ?? 1; quad(inkM, line); blur.uniforms.a.value = line.texture; blur.uniforms.cut.value = .62; blur.uniforms.s.value.set(4 / W * 1.4, 0); quad(blur, b2); blur.uniforms.a.value = b2.texture; blur.uniforms.cut.value = 0; blur.uniforms.s.value.set(0, 4 / H * 1.4); quad(blur, b1); quad(end, null); return gl; };
export const tex = (w, h, f) => { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d'), w, h); const t = new T.CanvasTexture(c); t.wrapS = t.wrapT = T.RepeatWrapping; t.anisotropy = 8; t.colorSpace = T.NoColorSpace; return t; };
