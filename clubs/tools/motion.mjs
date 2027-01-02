// Does everything move the way it should? Reads the real 3D positions, draws nothing.   node tools/motion.mjs [--fps=30]
//   BACKWARDS   a person moves against the way he faces          SIDEWAYS  slides sideways
//   JUMP        a person, hand or object is somewhere else one frame later (no cut in between)
//   SWITCH      the light range or the drawn nose line changes in the middle of a shot (looks like a pop): give the shot near: / nose:
//   GLIDE       moves over the floor with legs that stand still
// Must print "0 problems" before the final render. Anything left needs a reason (thrown, dropped, on a machine).
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import puppeteer from 'puppeteer-core';
const fps = +((process.argv.find((a) => a.startsWith('--fps=')) || '').split('=')[1] || 30), ROOT = path.resolve('.');
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.woff2': 'font/woff2', '.css': 'text/css', '.png': 'image/png' };
const ARG = (n, d) => +((process.argv.find((a) => a.startsWith('--' + n + '=')) || '').split('=')[1] || d), FROM = ARG('from', 0), TO = ARG('to', 1e9);   // run four parts at the same time: --from=0 --to=22 ...
const srv = http.createServer((q, r) => { const p = path.join(ROOT, decodeURIComponent(q.url.split('?')[0])); if (!p.startsWith(ROOT) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'Content-Type': MIME[path.extname(p)] || 'application/octet-stream' }); fs.createReadStream(p).pipe(r); });
await new Promise((r) => srv.listen(0, '127.0.0.1', r));
const b = await puppeteer.launch({ headless: true, executablePath: process.env.CHROME_PATH || '/opt/pw-browsers/chromium', protocolTimeout: 600000, args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--no-sandbox', '--ignore-gpu-blocklist'] });
const pg = await b.newPage(); pg.on('pageerror', (e) => console.log('[pageerror]', e.message));
await pg.goto(`http://127.0.0.1:${srv.address().port}/index.html?render=1`); await pg.waitForFunction('window.__ready === true', { timeout: 60000 });
const out = await pg.evaluate(async (fps, FROM, TO) => {
  for (const k of ['drawElements', 'drawArrays', 'drawElementsInstanced', 'drawArraysInstanced']) WebGL2RenderingContext.prototype[k] = () => {};
  const { everyone } = await import('./cast.js'), T = await import('three'), cuts = [0, ...window.__cuts], hits = [];
  const V = () => new T.Vector3(), shown = (o) => { for (; o; o = o.parent) if (!o.visible) return false; return true; };
  const shotOf = (t) => cuts.findLastIndex((c) => t >= c - 1e-6);
  let prev = null, cam = null, flags = ''; const up = T.PerspectiveCamera.prototype.updateProjectionMatrix; T.PerspectiveCamera.prototype.updateProjectionMatrix = function () { cam = this; return up.call(this); };
  // can the camera really see this spot? (inside the picture and nothing solid in front)
  const ray = new T.Raycaster(), seen = (w, sc, own) => { const n = w.clone().project(cam); if (Math.abs(n.x) > 1.15 || Math.abs(n.y) > 1.15 || n.z > 1) return false; const o = cam.getWorldPosition(V()), L = w.distanceTo(o); ray.set(o, w.clone().sub(o).normalize()); ray.far = L - .6;
    return !ray.intersectObject(sc, true).some((h) => { const mt = Array.isArray(h.object.material) ? h.object.material[0] : h.object.material; if (!shown(h.object) || mt.transparent || mt.side === T.BackSide) return false; for (let x = h.object; x; x = x.parent) if (x === own) return false; return true; }); }; const add = (kind, who, t, v) => { const h = hits.findLast((x) => x.kind === kind && x.who === who); if (h && t - h.to < .12) { h.to = t; h.n++; h.v = Math.max(h.v, v); } else hits.push({ kind, who, from: t, to: t, n: 1, v }); };
  for (let i = Math.floor(FROM * fps); i < Math.floor(Math.min(TO + 2 / fps, window.total) * fps); i++) {
    const t = i / fps; window.renderAt(t); const now = { shot: shotOf(t), o: new Map() }; if (prev && prev.shot === now.shot && window.__flags !== flags) hits.push({ kind: 'SWITCH', who: flags + ' > ' + window.__flags, from: t, to: t, n: 1, v: 0 }); flags = window.__flags; const ppl = everyone(); let sc = ppl[0].root; while (sc.parent) sc = sc.parent; const mine = new Set();
    for (const p of ppl) { p.root.traverse((x) => mine.add(x)); if (!shown(p.root)) continue; const f = V().set(0, 0, 1).transformDirection(p.root.matrixWorld);
      now.o.set('P ' + p.s?.id + ppl.indexOf(p), { p: p.root.getWorldPosition(V()), f, feet: p.legs.map((l) => p.root.worldToLocal(l.sh.getWorldPosition(V()))), hands: p.arms.map((a) => a.H.getWorldPosition(V())), elb: p.arms.map((a) => a.lo.getWorldPosition(V())), hq: p.arms.map((a) => a.H.getWorldQuaternion(new T.Quaternion())) }); }
    sc.traverse((x) => { if (mine.has(x) || x.isLight || !x.children.length || !shown(x)) return; now.o.set(x.id, { x, p: x.getWorldPosition(V()), name: x.name || (x.parent && x.parent.name) || 'object ' + x.id }); });
    if (prev && prev.shot === now.shot && t > cuts[now.shot] + 1 / fps) for (const [k, a] of now.o) { const q = prev.o.get(k); if (!q) continue; const d = a.p.clone().sub(q.p), sp = d.length() * fps;
      if (a.f) { const flat = V().set(d.x, 0, d.z), v = flat.length() * fps; const step = Math.max(...a.feet.map((f, j) => f.distanceTo(q.feet[j]))) * fps;
        if (v > .35 && v < 12) { const c = flat.normalize().dot(a.f); if (c < -.4) add('BACKWARDS', k, t, v); else if (c < .3) add('SIDEWAYS', k, t, v); if (step < .15) add('GLIDE', k, t, v); }
        if (sp > 14) add('JUMP', k, t, sp); a.hq.forEach((h, j) => { const g = h.angleTo(q.hq[j]) * 57.3 * fps / 60; if (g > 14) add('FLIP', k + ' hand' + j, t, g); const s = a.elb[j].distanceTo(q.elb[j]) * fps; if (s > 11) add('ELBOW', k + ' arm' + j, t, s); }); a.hands.forEach((h, j) => { const s = h.distanceTo(q.hands[j]) * fps; if (s > 17) add('JUMP', k + ' hand' + j, t, s); }); }
      else if (sp > 40 && (seen(a.p, sc, a.x) || seen(q.p, sc, a.x))) add('JUMP', a.name, t, sp); }
    prev = now; }
  return hits.filter((h) => h.kind !== 'GLIDE' || h.n >= fps * .2); }, fps, FROM, TO);   // a foot stands still for a moment between two steps: fine
for (const h of out) console.log(`${h.kind.padEnd(10)} ${h.who.padEnd(16)} ${h.from.toFixed(2)}-${h.to.toFixed(2)} s   ${h.n} frames, ${h.v.toFixed(1)} units/s`);
console.log(out.length, 'problems'); srv.close(); await Promise.race([b.close(), new Promise((r) => setTimeout(r, 4000))]); process.exit(0);
