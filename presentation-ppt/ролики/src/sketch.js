// Карандаш на тетрадном листе: дрожащие линии, штриховка, рукописный текст, камера
var W = 1920, H = 1080;
var cv = document.getElementById('cv'); cv.width = W; cv.height = H;
var ctx = cv.getContext('2d');
var INK = '#2E2D3B', INK2 = '#5B5970', PAPER = '#F5F0E3';
var PEN = { teal: '#1FA897', yellow: '#E2A91F', brown: '#9A6A3A', blue: '#6E9CC4', pink: '#E0849A', purple: '#8A73C4', note: '#F6DE8E', skin: '#F1C9A0' };
function clamp(x, a, b) { return x < a ? a : x > b ? b : x; }
function ease(x) { x = clamp(x, 0, 1); return (1 - Math.cos(Math.PI * x)) / 2; }
function seg(t, a, b) { return clamp((t - a) / (b - a), 0, 1); }
function eseg(t, a, b) { return ease((t - a) / (b - a)); }
function win(t, a, b, f) { f = f || 0.35; return Math.min(eseg(t, a, a + f), 1 - eseg(t, b - f, b)); }
function lerp(a, b, k) { return a + (b - a) * k; }
function rng(a) { return function () { a |= 0; a = a + 0x6D2B79F5 | 0; var t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
// «Кипение» линий: три варианта дрожи по кругу, 8 раз в секунду — как в рисованном мультфильме
var BOIL = 0;
function setBoil(t) { BOIL = Math.floor(t * 8) % 3; }
function R(seed) { return rng(seed * 7919 + BOIL * 104729 + 13); }

// Линия по точкам: дробим на шаги, сдвигаем поперёк плавной дрожью, рисуем двумя проходами
function stroke(pts, o) {
  o = o || {}; var p = o.p == null ? 1 : o.p; if (p <= 0) return;
  var r = R(o.seed || 1), wob = o.wob == null ? 1.6 : o.wob, out = [];
  for (var i = 0; i < pts.length - 1; i++) {
    var a = pts[i], b = pts[i + 1], dx = b[0] - a[0], dy = b[1] - a[1], L = Math.hypot(dx, dy), n = Math.max(2, Math.ceil(L / 12));
    var nx = -dy / (L || 1), ny = dx / (L || 1), ph = r() * 6.28, amp = wob * (0.6 + r() * 0.8), bow = (r() - 0.5) * wob * 2.2;
    for (var k = 0; k < n; k++) {
      var s = k / n, off = Math.sin(s * 5 + ph) * amp * 0.5 + Math.sin(Math.PI * s) * bow;
      out.push([a[0] + dx * s + nx * off, a[1] + dy * s + ny * off]);
    }
  }
  out.push(pts[pts.length - 1]);
  var lens = [0]; for (var j = 1; j < out.length; j++) lens.push(lens[j - 1] + Math.hypot(out[j][0] - out[j - 1][0], out[j][1] - out[j - 1][1]));
  var stop = lens[lens.length - 1] * p;
  ctx.save(); ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.strokeStyle = o.color || INK;
  [[o.w || 3.4, 0.9, 0], [(o.w || 3.4) * 0.55, 0.35, 1.3]].forEach(function (ps) {
    ctx.globalAlpha *= 1; ctx.lineWidth = ps[0];
    ctx.save(); ctx.globalAlpha *= ps[1] * (o.alpha == null ? 1 : o.alpha);
    ctx.beginPath(); ctx.moveTo(out[0][0] + ps[2], out[0][1] - ps[2] * 0.5);
    for (var q = 1; q < out.length && lens[q] <= stop; q++) ctx.lineTo(out[q][0] + ps[2], out[q][1] - ps[2] * 0.5);
    if (q < out.length) { var f = (stop - lens[q - 1]) / (lens[q] - lens[q - 1] || 1); ctx.lineTo(lerp(out[q - 1][0], out[q][0], f) + ps[2], lerp(out[q - 1][1], out[q][1], f) - ps[2] * 0.5); }
    ctx.stroke(); ctx.restore();
  });
  ctx.restore();
}
function line(x1, y1, x2, y2, o) { stroke([[x1, y1], [x2, y2]], o); }
function rect(x, y, w, h, o) { stroke([[x, y], [x + w, y], [x + w, y + h], [x, y + h], [x + 3, y - 2]], o); }
function poly(pts, o) { stroke(pts.concat([[pts[0][0] + 3, pts[0][1] - 2]]), o); }
function ellipse(cx, cy, rx, ry, o) {
  o = o || {}; var r = R((o.seed || 1) + 5), a0 = r() * 6.28, pts = [], n = 36;
  for (var i = 0; i <= n + 3; i++) { var a = a0 + i / n * 6.283, k = 1 + (r() - 0.5) * 0.04; pts.push([cx + Math.cos(a) * rx * k, cy + Math.sin(a) * ry * k]); }
  stroke(pts, Object.assign({ wob: 0.8 }, o));
}
// Штриховка цветным карандашом внутри формы: лёгкая заливка + наклонные штрихи
function shade(path, box, o) {
  o = o || {}; var p = o.p == null ? 1 : o.p; if (p <= 0) return;
  ctx.save(); path(); ctx.clip();
  ctx.globalAlpha *= 0.22 * p; ctx.fillStyle = o.color; ctx.fillRect(box[0] - 5, box[1] - 5, box[2] + 10, box[3] + 10);
  ctx.globalAlpha /= (0.22 * p) || 1;
  var r = R((o.seed || 1) + 9), gap = o.gap || 13, ang = o.ang == null ? -0.9 : o.ang, ca = Math.cos(ang), sa = Math.sin(ang);
  var cx = box[0] + box[2] / 2, cy = box[1] + box[3] / 2, D = Math.hypot(box[2], box[3]) / 2 + 10, n = Math.ceil(2 * D / gap), shown = n * p;
  ctx.strokeStyle = o.color; ctx.lineCap = 'round';
  for (var i = 0; i < shown; i++) {
    var d = -D + i * gap + (r() - 0.5) * 3, ext = (i + 1 > shown) ? (shown - i) : 1;
    var x1 = cx + ca * -D - sa * d, y1 = cy + sa * -D + ca * d, x2 = cx + ca * (-D + 2 * D * ext) - sa * d, y2 = cy + sa * (-D + 2 * D * ext) + ca * d;
    ctx.lineWidth = 2 + r() * 1.2; ctx.globalAlpha = (o.alpha || 0.55) * (0.7 + r() * 0.3);
    ctx.beginPath(); ctx.moveTo(x1, y1); ctx.quadraticCurveTo((x1 + x2) / 2 + (r() - 0.5) * 6, (y1 + y2) / 2 + (r() - 0.5) * 6, x2, y2); ctx.stroke();
  }
  ctx.restore();
}
function pathPoly(pts) { return function () { ctx.beginPath(); ctx.moveTo(pts[0][0], pts[0][1]); pts.slice(1).forEach(function (q) { ctx.lineTo(q[0], q[1]); }); ctx.closePath(); }; }
function pathRect(x, y, w, h) { return pathPoly([[x, y], [x + w, y], [x + w, y + h], [x, y + h]]); }
function pathEll(cx, cy, rx, ry) { return function () { ctx.beginPath(); ctx.ellipse(cx, cy, rx, ry, 0, 0, 7); }; }
function fill(path, color, a) { ctx.save(); path(); ctx.globalAlpha *= a == null ? 1 : a; ctx.fillStyle = color; ctx.fill(); ctx.restore(); }

// Рукописный текст: появляется слева направо, как будто его пишут
function font(px, bold) { return (bold ? 'bold ' : '') + px + 'px Hand'; }
function hand(s, x, y, o) {
  o = o || {}; var p = o.p == null ? 1 : o.p; if (p <= 0) return 0;
  ctx.save(); ctx.font = font(o.px || 44, o.bold); var w = ctx.measureText(s).width;
  var x0 = o.align === 'center' ? x - w / 2 : o.align === 'right' ? x - w : x;
  ctx.translate(x0, y); ctx.rotate(o.rot || 0);
  ctx.beginPath(); ctx.rect(-10, -(o.px || 44) * 1.4, (w + 20) * p, (o.px || 44) * 2.2); ctx.clip();
  ctx.globalAlpha *= o.alpha == null ? 1 : o.alpha; ctx.fillStyle = o.color || INK; ctx.textBaseline = 'alphabetic';
  ctx.fillText(s, 0, 0); ctx.restore();
  return w;
}
function tw(s, px, bold) { ctx.font = font(px, bold); return ctx.measureText(s).width; }

// Тетрадный лист: клетка, поля, зерно бумаги — рисуется один раз
// Лист можно сдвинуть вверх: window.PAPER_Y0 / PAPER_H задаёт страница до подключения sketch.js
var PAPERIMG = document.createElement('canvas'), PX0 = -400, PY0 = window.PAPER_Y0 || -1400, PW = 2720, PH = window.PAPER_H || 2900;
(function () {
  PAPERIMG.width = PW; PAPERIMG.height = PH; var g = PAPERIMG.getContext('2d'), r = rng(42);
  g.fillStyle = PAPER; g.fillRect(0, 0, PW, PH);
  g.strokeStyle = 'rgba(110,150,200,0.22)'; g.lineWidth = 1.5;
  for (var x = 0; x < PW; x += 48) { g.beginPath(); g.moveTo(x + 0.5, 0); g.lineTo(x + 0.5, PH); g.stroke(); }
  for (var y = 0; y < PH; y += 48) { g.beginPath(); g.moveTo(0, y + 0.5); g.lineTo(PW, y + 0.5); g.stroke(); }
  g.strokeStyle = 'rgba(214,110,120,0.45)'; g.lineWidth = 2.5; g.beginPath(); g.moveTo(400 + 70, 0); g.lineTo(400 + 70, PH); g.stroke();
  for (var i = 0; i < 60000; i++) { g.fillStyle = 'rgba(90,70,40,' + (0.02 + r() * 0.05) + ')'; g.fillRect(r() * PW, r() * PH, 1 + r() * 1.5, 1 + r() * 1.5); }
})();
function paper() { ctx.drawImage(PAPERIMG, PX0, PY0); }
function vignette() {
  var g = ctx.createRadialGradient(W / 2, H / 2, H * 0.45, W / 2, H / 2, H * 1.05);
  g.addColorStop(0, 'rgba(60,40,20,0)'); g.addColorStop(1, 'rgba(60,40,20,0.28)');
  ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
}
// Камера: [время, x, y, zoom] — плавно между ключами
function camAt(t, keys) {
  if (t <= keys[0][0]) return keys[0];
  for (var i = 1; i < keys.length; i++) if (t < keys[i][0]) {
    var a = keys[i - 1], b = keys[i], k = ease((t - a[0]) / (b[0] - a[0]));
    if (b[4]) k = a[1] === b[1] && a[2] === b[2] && a[3] === b[3] ? 0 : k;
    return [t, lerp(a[1], b[1], k), lerp(a[2], b[2], k), lerp(a[3], b[3], k)];
  }
  return keys[keys.length - 1];
}
function applyCam(c) { ctx.setTransform(c[3], 0, 0, c[3], W / 2 - c[1] * c[3], H / 2 - c[2] * c[3]); }
// Подпись на полоске бумажного скотча внизу кадра
function caption(s, a) {
  if (a <= 0) return; var px = 44, w = tw(s, px, true) + 90, x = W / 2 - w / 2, y = 960, h = 86;
  ctx.save(); ctx.globalAlpha = a; ctx.translate(W / 2, y + h / 2); ctx.rotate(-0.008); ctx.translate(-W / 2, -(y + h / 2));
  var r = rng(s.length * 31), pts = [];
  for (var i = 0; i <= 24; i++) pts.push([x + w * i / 24, y + (i % 2 ? 4 : 0) + r() * 3]);
  for (var j = 0; j <= 4; j++) pts.push([x + w + (j % 2 ? 6 : 0), y + h * j / 4]);
  for (var k = 24; k >= 0; k--) pts.push([x + w * k / 24, y + h - (k % 2 ? 4 : 0) - r() * 3]);
  for (var m = 4; m >= 0; m--) pts.push([x - (m % 2 ? 6 : 0), y + h * m / 4]);
  ctx.beginPath(); ctx.moveTo(pts[0][0], pts[0][1]); pts.forEach(function (q) { ctx.lineTo(q[0], q[1]); }); ctx.closePath();
  ctx.shadowColor = 'rgba(60,40,20,0.25)'; ctx.shadowBlur = 10; ctx.shadowOffsetY = 3;
  ctx.fillStyle = 'rgba(236,226,196,0.94)'; ctx.fill(); ctx.shadowColor = 'transparent';
  ctx.font = font(px, true); ctx.fillStyle = INK; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  ctx.fillText(s, W / 2, y + h / 2 + 3); ctx.restore();
}
function captions(t, list) { list.forEach(function (c) { caption(c[2], win(t, c[0], c[1], 0.3)); }); }
