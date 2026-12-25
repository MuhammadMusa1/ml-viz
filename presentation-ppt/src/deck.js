// Общее для презентаций уроков начиная с занятия 2: цвета курса, макеты слайдов, бирка, карточка, таблица, скриншот, ролик.
// Вид тот же, что у build-lesson1.js (там эти функции свои — готовый файл занятия 1 не трогаем).
const pptxgen = require('pptxgenjs');
const path = require('path');
const fs = require('fs');
const { applyTheme } = require('./vendor/apply_theme.js');
const ROOT = path.resolve(__dirname, '../..');
const HEX = { bg: '17132E', surface: '231C45', line: '3D3470', text: 'F4F2FF', muted: 'B4AED6', teal: '2DD4BF', tealText: '5EEAD4',
  adelie: 'A78BFA', chin: '22D3EE', gentoo: 'FBBF24', paper: 'F5F0E4', ink: '1A1530' };
const THEME = { name: 'Лаборатория ML', headFontFace: 'Calibri', bodyFontFace: 'Calibri',
  colors: { dk1: HEX.bg, lt1: HEX.text, dk2: HEX.surface, lt2: HEX.muted, accent1: HEX.teal, accent2: HEX.adelie, accent3: HEX.chin,
    accent4: HEX.gentoo, accent5: HEX.paper, accent6: HEX.ink, hlink: HEX.tealText, folHlink: HEX.adelie } };
const W = 13.333, MX = 0.65, CW = W - 2 * MX;

module.exports = function deck(title, footer) {
  const pres = new pptxgen();
  pres.layout = 'LAYOUT_WIDE'; pres.title = title; pres.author = 'Лаборатория ML';
  pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
  const C = pres.SchemeColor;
  const BG = C.text1, SURF = C.text2, TEXT = C.background1, MUTED = C.background2, TEAL = C.accent1, PAPER = C.accent5, INK = C.accent6;
  const ph = (name, type, o) => ({ placeholder: { options: Object.assign({ name, type, align: 'left', valign: 'top', margin: 0 }, o), text: '' } });
  const num = (color) => ({ x: W - MX - 0.6, y: 7.0, w: 0.6, h: 0.3, fontSize: 11, color, align: 'right' });
  pres.defineSlideMaster({ title: 'COVER', background: { color: BG }, objects: [
    ph('title', 'title', { x: MX, y: 1.6, w: 5.6, h: 2.6, fontSize: 54, bold: true, color: TEXT }),
    ph('body', 'body', { x: MX, y: 4.4, w: 5.6, h: 1.2, fontSize: 24, color: MUTED })] });
  pres.defineSlideMaster({ title: 'CONTENT', background: { color: BG }, slideNumber: num(MUTED), objects: [
    ph('title', 'title', { x: MX, y: 0.55, w: CW, h: 0.8, fontSize: 36, bold: true, color: TEXT }),
    { text: { text: footer, options: { x: MX, y: 7.0, w: 4, h: 0.3, fontSize: 11, color: MUTED, margin: 0 } } }] });
  pres.defineSlideMaster({ title: 'PAPER', background: { color: PAPER }, slideNumber: num(INK), objects: [
    ph('title', 'title', { x: MX, y: 1.9, w: CW, h: 2.6, fontSize: 48, bold: true, color: INK }),
    ph('body', 'body', { x: MX, y: 4.7, w: 10.5, h: 1.2, fontSize: 24, color: INK })] });
  pres.defineSlideMaster({ title: 'ACCENT', background: { color: TEAL }, slideNumber: num(BG), objects: [
    ph('title', 'title', { x: MX, y: 1.3, w: CW, h: 1.9, fontSize: 52, bold: true, color: BG })] });
  pres.defineSlideMaster({ title: 'VIDEO', background: { color: BG }, objects: [] });

  let n = 0;
  const nm = (s) => `${s}-${++n}`;
  const txt = (s, text, o) => s.addText(text, Object.assign({ margin: 0, isTextBox: true, color: TEXT, fontSize: 18, valign: 'top', objectName: nm('text') }, o));
  const box = (s, x, y, w, h, fill, line, r = 0.12) => s.addShape(pres.shapes.ROUNDED_RECTANGLE,
    { x, y, w, h, fill: { color: fill }, line: line ? { color: line, width: 1.5 } : { type: 'none' }, rectRadius: r, objectName: nm('card') });
  const tag = (s, text, y = 0.6, dark = false) => {
    const w = 0.4 + text.length * 0.11;
    box(s, MX, y, w, 0.4, dark ? INK : PAPER, null, 0.06);
    txt(s, text, { x: MX, y, w, h: 0.4, fontSize: 14, bold: true, color: dark ? PAPER : INK, align: 'center', valign: 'middle' });
  };
  // Карточка «подпись + текст»
  const card = (s, x, y, w, h, label, text, o = {}) => {
    box(s, x, y, w, h, o.paper ? PAPER : SURF, o.line);
    txt(s, label, { x: x + 0.35, y: y + 0.28, w: w - 0.7, h: 0.4, fontSize: o.ls || 16, bold: true, color: o.paper ? INK : MUTED });
    txt(s, text, { x: x + 0.35, y: y + ((o.ls || 16) > 22 ? 1.0 : 0.8), w: w - 0.7, h: h - ((o.ls || 16) > 22 ? 1.15 : 1.0), fontSize: o.fs || 22, color: o.paper ? INK : TEXT });
  };
  const line = (pt) => [{ type: 'none' }, { type: 'none' }, { type: 'solid', pt, color: HEX.line }, { type: 'none' }];
  // Клетка таблицы: строка или { text, options } — чтобы выделить строку или столбец
  const table = (s, head, rows, y, colW, o = {}) => {
    const cell = (t, i, base) => {
      const c = typeof t === 'object' ? t : { text: t };
      return { text: c.text, options: Object.assign({}, base, i === 0 && o.keyCol && base.key ? { color: HEX.tealText, bold: true } : {}, c.options) };
    };
    const hc = { bold: true, fontSize: o.hs || 16, color: HEX.tealText, fill: { color: HEX.bg }, border: line(1.5), margin: [0.02, 0.1, 0.08, 0.1], valign: 'bottom' };
    const bc = { key: true, fontSize: o.fs || 20, color: HEX.text, fill: { color: HEX.bg }, border: line(0.75), margin: [0.08, 0.1, 0.08, 0.1], valign: 'middle' };
    s.addTable([head.map((t, i) => cell(t, i, hc)), ...rows.map((r) => r.map((t, i) => cell(t, i, bc)))],
      { x: o.x || MX, y, w: o.w || CW, colW, rowH: o.rowH || 0.62, objectName: nm('table') });
  };
  const shot = (s, file, alt, x, y, w, h, ratio) => {   // вписан в w×h
    let iw = w, ih = w / ratio; if (ih > h) { ih = h; iw = h * ratio; }
    const ix = x + (w - iw) / 2;
    box(s, ix - 0.06, y - 0.06, iw + 0.12, ih + 0.12, SURF, null, 0.1);
    s.addImage({ path: ROOT + '/presentation-ppt/shots/' + file, altText: alt, x: ix, y, w: iw, h: ih, objectName: nm('shot') });
  };
  const video = (file, cover, note) => {   // ролик на весь слайд; обложка — кадр из ролика
    const v = pres.addSlide({ masterName: 'VIDEO' });
    const b64 = fs.readFileSync(path.join(__dirname, 'covers', cover)).toString('base64');
    v.addMedia({ type: 'video', path: ROOT + '/presentation-ppt/ролики/' + file, cover: 'data:image/png;base64,' + b64, x: 0, y: 0, w: W, h: 7.5, objectName: 'video-' + cover });
    v.addNotes(note);
  };
  // Общий вид графиков: одинаковые подписи осей на всех слайдах
  const chartOpts = (o) => Object.assign({ catAxisLabelColor: HEX.text, valAxisLabelColor: HEX.muted, catAxisLabelFontSize: 16, valAxisLabelFontSize: 14,
    catAxisLabelFontFace: '+mn-lt', valAxisLabelFontFace: '+mn-lt', dataLabelFontFace: '+mn-lt', legendFontFace: '+mn-lt', legendFontSize: 16, legendColor: HEX.text,
    catAxisTitleFontFace: '+mn-lt', valAxisTitleFontFace: '+mn-lt', catAxisTitleColor: HEX.muted, valAxisTitleColor: HEX.muted, catAxisTitleFontSize: 14, valAxisTitleFontSize: 14,
    valGridLine: { color: HEX.line, size: 0.75 }, catGridLine: { style: 'none' }, objectName: nm('chart') }, o);
  const save = async (out) => { await pres.writeFile({ fileName: out }); await applyTheme(out, THEME); console.log('ok', out); };
  return { pres, C, HEX, ROOT, BG, SURF, TEXT, MUTED, TEAL, PAPER, INK, W, MX, CW, nm, txt, box, tag, card, table, shot, video, chartOpts, save };
};
