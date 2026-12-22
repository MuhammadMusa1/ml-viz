// Общая часть роликов: холст 1920×1080, цвета курса, плавность, подписи
var W = 1920, H = 1080;
var cv = document.getElementById('cv'); cv.width = W; cv.height = H;
var ctx = cv.getContext('2d');
var C = { bg: '#17132E', s1: '#1D1838', s2: '#241F43', s3: '#2D2751', line: '#3A3363', line2: '#4D4579',
  t1: '#F2F0F9', t2: '#DAD6EC', t3: '#BAB4D6', muted: '#958DBA', paper: '#F5F0E4', ink: '#1A1530',
  acc: '#2DD4BF', accT: '#5EEAD4', accInk: '#06231F', ad: '#A78BFA', ch: '#22D3EE', ge: '#FBBF24' };
function clamp(x, a, b) { return x < a ? a : x > b ? b : x; }
function ease(x) { x = clamp(x, 0, 1); return (1 - Math.cos(Math.PI * x)) / 2; }
function seg(t, a, b) { return ease((t - a) / (b - a)); }
// Видимость отрезка [a, b] с плавным появлением и исчезновением
function win(t, a, b, f) { f = f || 0.4; return Math.min(seg(t, a, a + f), 1 - seg(t, b - f, b)); }
function lerp(a, b, k) { return a + (b - a) * k; }
function font(px, bold) { return (bold ? 'bold ' : '') + px + 'px Lato, Calibri, sans-serif'; }
function text(s, x, y, o) {
  o = o || {};
  ctx.save(); ctx.globalAlpha *= (o.alpha == null ? 1 : o.alpha);
  ctx.font = font(o.px || 40, o.bold); ctx.fillStyle = o.color || C.t2;
  ctx.textAlign = o.align || 'left'; ctx.textBaseline = o.base || 'alphabetic';
  ctx.fillText(s, x, y); ctx.restore();
}
function tw(s, px, bold) { ctx.font = font(px, bold); return ctx.measureText(s).width; }
function rr(x, y, w, h, r) { ctx.beginPath(); ctx.roundRect(x, y, w, h, r); }
function box(x, y, w, h, o) {
  o = o || {};
  ctx.save(); ctx.globalAlpha *= (o.alpha == null ? 1 : o.alpha);
  rr(x, y, w, h, o.r == null ? 18 : o.r);
  if (o.fill) { ctx.fillStyle = o.fill; ctx.fill(); }
  if (o.stroke) { ctx.lineWidth = o.lw || 3; ctx.strokeStyle = o.stroke; if (o.dash) ctx.setLineDash(o.dash); ctx.stroke(); }
  ctx.restore();
}
// Бирка на бумаге (как .eyebrow на сайте)
function tag(s, x, y, o) {
  o = o || {}; var px = o.px || 30, w = tw(s, px, true) + 36, h = px + 22;
  if (o.align === 'center') x -= w / 2;
  box(x, y, w, h, { fill: o.fill || C.paper, r: 10, alpha: o.alpha });
  text(s, x + 18, y + h / 2 + 2, { px: px, bold: true, color: o.color || C.ink, base: 'middle', alpha: o.alpha });
  return w;
}
// Подпись внизу кадра (текст говорит учитель, подпись — опора для класса)
function caption(s, a) {
  if (a <= 0) return;
  var px = 46, w = tw(s, px) + 80;
  box(W / 2 - w / 2, 965, w, 84, { fill: C.s2, r: 16, alpha: a });
  text(s, W / 2, 1007 + 2, { px: px, color: C.t1, align: 'center', base: 'middle', alpha: a });
}
// Подписи по расписанию: [[от, до, текст], ...]
function captions(t, list) { list.forEach(function (c) { caption(c[2], win(t, c[0], c[1], 0.35)); }); }
function titleCard(t, a, b, eyebrow, title, sub) {
  var al = win(t, a, b, 0.6); if (al <= 0) return;
  var dy = (1 - seg(t, a, a + 0.9)) * 30;
  tag(eyebrow, W / 2, 360 + dy, { align: 'center', alpha: al });
  text(title, W / 2, 530 + dy, { px: 96, bold: true, color: C.t1, align: 'center', alpha: al });
  if (sub) text(sub, W / 2, 620 + dy, { px: 44, color: C.t3, align: 'center', alpha: al });
}
function clear() { ctx.globalAlpha = 1; ctx.fillStyle = C.bg; ctx.fillRect(0, 0, W, H); }
function arrow(x1, y1, x2, y2, k, color, lw) {
  if (k <= 0) return;
  var x = lerp(x1, x2, k), y = lerp(y1, y2, k), a = Math.atan2(y2 - y1, x2 - x1), hs = 22;
  ctx.save(); ctx.strokeStyle = color; ctx.lineWidth = lw || 6; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(x, y); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(x - hs * Math.cos(a - 0.5), y - hs * Math.sin(a - 0.5)); ctx.lineTo(x, y);
  ctx.lineTo(x - hs * Math.cos(a + 0.5), y - hs * Math.sin(a + 0.5)); ctx.stroke(); ctx.restore();
}
// Ждём шрифт Lato, иначе первые кадры будут другим шрифтом
// Паузы кадра под голос (window.HOLDS из voice-<ролик>.js): draw(реальное время) рисует сцену в её времени
function unwarp(st) { var add = 0; (window.HOLDS || []).forEach(function (h) { if (st > h[0]) add += h[1]; }); return st + add; }
function installHolds() {
  var HS = window.HOLDS || []; if (!HS.length) return;
  var scene = draw; DURATION += HS.reduce(function (a, h) { return a + h[1]; }, 0);
  draw = function (rt) {
    var t = rt;
    for (var i = 0; i < HS.length; i++) { if (t <= HS[i][0]) break; t = Math.max(HS[i][0], t - HS[i][1]); }
    scene(t);
  };
}
Promise.all([document.fonts.load(font(40)), document.fonts.load(font(40, true))]).then(function () {
  installHolds(); draw(0); window.READY = true;
});
