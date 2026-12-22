// Kapağın 3D yazısı ve oku (three.js, saydam PNG 2560x1440): node kapak3d_yazi.mjs V3D(node_modules/three) FONT.woff OUT [A,B]
import {createRequire} from 'module'; import http from 'http'; import fs from 'fs'; import path from 'path';
const {chromium} = createRequire('/opt/node22/lib/node_modules/')('playwright');
const [, , V, FONT, O, only = 'A,B'] = process.argv;
const js = 'const EN = ' + (+process.env.GEN || 1) + ';' + String.raw`
import * as T from 'three'; import {TTFLoader} from 'three/addons/loaders/TTFLoader.js'; import {Font} from 'three/addons/loaders/FontLoader.js'; import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
const W = 1280, H = 720, D = 1350, font = new Font(new TTFLoader().parse(await (await fetch('/font')).arrayBuffer()));
const R = new T.WebGLRenderer({antialias: true, alpha: true, preserveDrawingBuffer: true}); R.setSize(W * 2, H * 2, false); R.toneMapping = T.LinearToneMapping; R.toneMappingExposure = 1; R.shadowMap.enabled = true; R.shadowMap.type = T.PCFSoftShadowMap;
document.body.append(R.domElement); const env = new T.PMREMGenerator(R).fromScene(new RoomEnvironment(), .03).texture;
// ince aşınma dokusu (pürüzlülük + hafif renk)
const doku = (() => { const c = document.createElement('canvas'); c.width = c.height = 512; const x = c.getContext('2d'); let s = 7; const r = () => (s = s * 16807 % 2147483647) / 2147483647; x.fillStyle = '#f2f2f2'; x.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 70; i++) { const a = r() * 512, b = r() * 512, q = 30 + r() * 90, g = x.createRadialGradient(a, b, 0, a, b, q); g.addColorStop(0, 'rgba(95,92,88,.20)'); g.addColorStop(1, 'rgba(95,92,88,0)'); x.fillStyle = g; x.fillRect(a - q, b - q, 2 * q, 2 * q); }
  for (let i = 0; i < 9000; i++) { const v = 90 + r() * 165; x.fillStyle = 'rgba(' + v + ',' + v + ',' + v + ',.24)'; x.fillRect(r() * 512, r() * 512, 1 + r() * 5, 1 + r() * 2); }
  for (let i = 0; i < 190; i++) { x.strokeStyle = 'rgba(60,58,56,' + (.10 + r() * .35) + ')'; x.lineWidth = .5 + r(); x.beginPath(); const a = r() * 512, b = r() * 512; x.moveTo(a, b); x.lineTo(a + r() * 90 - 20, b + r() * 40 - 20); x.stroke(); }
  const t = new T.CanvasTexture(c); t.wrapS = t.wrapT = T.RepeatWrapping; t.repeat.set(1 / 260, 1 / 260); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; return t; })();
const M = (c, o) => new T.MeshPhysicalMaterial({color: c, map: doku, roughness: .42, metalness: .1, envMapIntensity: .32, vertexColors: true, ...o});
const on = M('#e9e6db', {metalness: .3}), yan = M('#2a2927', {metalness: .55, roughness: .4, envMapIntensity: .4});
const kir = M('#a80b06', {roughness: .6, specularIntensity: .3, envMapIntensity: .14, emissive: '#a00000', emissiveIntensity: .07}), kirY = M('#160605', {roughness: .35, metalness: .4, envMapIntensity: .4});
const mesh = (sh, d, b, m, dip = .66) => { const g = new T.ExtrudeGeometry(sh, {depth: d, bevelEnabled: true, bevelThickness: b, bevelSize: b * .8, bevelSegments: 5, curveSegments: 16}); (() => { g.computeBoundingBox(); const {min, max} = g.boundingBox, P = g.attributes.position, C = new Float32Array(P.count * 3); for (let i = 0; i < P.count; i++) C.fill(dip + (1 - dip) * (P.getY(i) - min.y) / (max.y - min.y), i * 3, i * 3 + 3); g.setAttribute('color', new T.BufferAttribute(C, 3)); })(); const q = new T.Mesh(g, m); q.castShadow = q.receiveShadow = true; return q; };
// satır: sol x, taban y (piksel, y yukarı), genişliğe sığdır
const satir = (s, x, y, w, h, d, b, m) => { const sh = font.generateShapes(s, 100), bb = new T.Box3().setFromObject(new T.Mesh(new T.ShapeGeometry(sh))); const cap = font.generateShapes('H', 100).reduce((a, q) => Math.max(a, ...q.getPoints().map(v => v.y)), 0), en = bb.max.x - bb.min.x, kx = Math.min(w / en, h / cap * EN), k = Math.min(h / cap, kx * 1.12), q = mesh(sh, d / k, b / k, m); q.scale.set(kx, k, k); q.position.set(x - bb.min.x * kx, y + (h - cap * k) / 2, -d); q.userData.h = cap * k; q.userData.w = en * kx; return q; };
const kutu = (x, y, w, h, r) => { const s = new T.Shape(); s.moveTo(x + r, y); s.lineTo(x + w - r, y); s.quadraticCurveTo(x + w, y, x + w, y + r); s.lineTo(x + w, y + h - r); s.quadraticCurveTo(x + w, y + h, x + w - r, y + h); s.lineTo(x + r, y + h); s.quadraticCurveTo(x, y + h, x, y + h - r); s.lineTo(x, y + r); s.quadraticCurveTo(x, y, x + r, y); return s; };
const okS = (p, w0, w1, hb, hl) => { const c = new T.CubicBezierCurve(...p.map(q => new T.Vector2(q[0], H - q[1]))), L = c.getLength(), n = 70, a = [], b = [], son = 1 - hl * .86 / L; for (let i = 0; i <= n; i++) { const u = i / n * son, q = c.getPointAt(u), t = c.getTangentAt(u), w = (w0 + (w1 - w0) * i / n) / 2; a.push([q.x - t.y * w, q.y + t.x * w]); b.push([q.x + t.y * w, q.y - t.x * w]); }
  const e = c.getPointAt(1), t = e.clone().sub(c.getPointAt(son)).normalize(), z = c.getPointAt(1 - hl * 1.06 / L), pts = [...a, [z.x - t.y * hb / 2, z.y + t.x * hb / 2], [e.x, e.y], [z.x + t.y * hb / 2, z.y - t.x * hb / 2], ...b.reverse()]; return new T.Shape(pts.map(q => new T.Vector2(q[0], q[1]))); };
window.ciz = v => {
  const sc = new T.Scene(); sc.environment = env; const cam = new T.PerspectiveCamera(2 * Math.atan(H / 2 / D) * 180 / Math.PI, W / H, 10, 5000); cam.position.set(W / 2, H / 2, D); cam.lookAt(W / 2, H / 2, 0);
  const key = new T.DirectionalLight('#fff6ea', 2.75); key.position.set(1050, 1500, 1300); key.target.position.set(900, 350, 0); key.castShadow = true; key.shadow.mapSize.set(4096, 4096); Object.assign(key.shadow.camera, {left: -700, right: 700, top: 600, bottom: -600, near: 100, far: 4000}); key.shadow.bias = -.0006; key.shadow.radius = 5; sc.add(key, key.target);
  const alt = new T.DirectionalLight('#ff6a30', 5); alt.position.set(-200, -900, 350); alt.target.position.set(900, 350, 0); sc.add(alt, alt.target); const sol = new T.DirectionalLight('#a9c8ff', 2.2); sol.position.set(-900, 500, 300); sol.target.position.set(900, 350, 0); sc.add(sol, sol.target);
  const g = new T.Group(), px = 960, py = 440; g.position.set(px, py, 0); g.rotation.set(-.17, .15, .05); const ic = new T.Group(); ic.position.set(-px, -py, 0); g.add(ic); sc.add(g);
  const Y = [on, yan];
  let sag;                                                                        // satırlar: genişlik ve yükseklik sınırı, kutu yazıya göre
  const kutulu = (t, y, h, pay) => { const q = satir(t, 736, y + pay, 480, h, 26, 4, Y); q.position.z = 2; const w = q.userData.w + 68, bos = (h - q.userData.h) / 2, b = (q.position.y += bos / 2, 0) || mesh(kutu(702, y + bos, w, h + 2 * pay - bos, 8), 46, 6, [kir, kirY], .62); b.position.z = -52; ic.add(b, q); sag = 702 + w; };
  if (v == 'A') { ic.add(satir('WAS', 706, 548, 520, 138, 58, 4.5, Y), satir('BEDEUTET', 706, 416, 525, 112, 58, 4, Y)); kutulu('DAS?', 212, 138, 24); }
  else { ic.add(satir('WAS BEDEUTEN', 706, 582, 520, 92, 50, 3.4, Y), satir('DIESE', 706, 430, 500, 128, 58, 4.5, Y)); kutulu('STREIFEN?', 250, 108, 24); }
  const bx = Math.min(1010, sag - 46), kay = bx - 1010;
  const o = mesh(okS(v == 'A' ? [[bx, 455], [1072 + kay * .5, 690], [850, 735], [650, 622]] : [[bx, 430], [1072 + kay * .5, 690], [850, 735], [650, 622]], 27, 40, 104, 84), 30, 6, [kir, kirY], .8);
  const p = o.geometry.attributes.position; for (let i = 0; i < p.count; i++) { const u = Math.max(0, Math.min(1, (bx - p.getX(i)) / (bx - 650))); p.setZ(i, p.getZ(i) + 70 * u * u); } o.geometry.computeVertexNormals(); o.position.z = -95; sc.add(o);
  R.setClearColor(0, 0); R.render(sc, cam); return R.domElement.toDataURL('image/png').split(',')[1]; };
window.ok = 1;`;
const html = '<body><script type=importmap>{"imports":{"three":"/n/build/three.module.js","three/addons/":"/n/examples/jsm/"}}</script><script type=module src=/k.js></script>';
const sv = http.createServer((q, r) => { const u = q.url; try { if (u === '/') { r.setHeader('content-type', 'text/html'); return r.end(html); } if (u === '/font') return r.end(fs.readFileSync(FONT)); r.setHeader('content-type', 'text/javascript'); r.end(u === '/k.js' ? js : fs.readFileSync(path.join(V, u.slice(3)))); } catch (e) { r.statusCode = 404; r.end(); } }).listen(0);
const b = await chromium.launch({args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--force-color-profile=srgb']}), p = await b.newPage();
p.on('pageerror', e => console.log('PE', e.message)); p.on('console', m => /GPU stall/.test(m.text()) || console.log(m.text().slice(0, 300)));
await p.goto(`http://localhost:${sv.address().port}/`); await p.waitForFunction('window.ok', null, {timeout: 40000});
for (const v of only.split(',')) fs.writeFileSync(`${O}/yazi3d_${v}${process.env.EK || ''}.png`, Buffer.from(await p.evaluate(`ciz('${v}')`), 'base64'));
await b.close(); sv.close();
