// Занятие 1 (урок 0 + урок 1) — PowerPoint через pptxgenjs. Как собрать — README.md рядом. Тексты — из презентации-артефакта и карточек уроков catalog.js.
const pptxgen = require('pptxgenjs');
const path = require('path');
const { applyTheme } = require('./vendor/apply_theme.js');   // пишет цвета курса в тему (pptxgenjs этого не умеет)
const ROOT = path.resolve(__dirname, '../..');   // корень репозитория
const SHOTS = ROOT + '/presentation-ppt/shots/';
const OUT = process.env.OUT || ROOT + '/presentation-ppt/Занятие 1 — компьютер и машинное обучение.pptx';
const HEX = { bg: '17132E', surface: '231C45', line: '3D3470', text: 'F4F2FF', muted: 'B4AED6', teal: '2DD4BF', tealText: '5EEAD4',
  adelie: 'A78BFA', chin: '22D3EE', gentoo: 'FBBF24', paper: 'F5F0E4', ink: '1A1530', inkSoft: '3D3757', tealInk: '06231F', pink: 'F472B6' };
const THEME = { name: 'Лаборатория ML', headFontFace: 'Calibri', bodyFontFace: 'Calibri',
  colors: { dk1: HEX.bg, lt1: HEX.text, dk2: HEX.surface, lt2: HEX.muted, accent1: HEX.teal, accent2: HEX.adelie, accent3: HEX.chin,
    accent4: HEX.gentoo, accent5: HEX.paper, accent6: HEX.ink, hlink: HEX.tealText, folHlink: HEX.adelie } };
const pres = new pptxgen();
pres.layout = 'LAYOUT_WIDE';
pres.title = 'Занятие 1: компьютер и машинное обучение';
pres.author = 'Лаборатория ML';
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
const C = pres.SchemeColor;
const BG = C.text1, SURF = C.text2, TEXT = C.background1, MUTED = C.background2, TEAL = C.accent1, PAPER = C.accent5, INK = C.accent6;
const W = 13.333, MX = 0.65, CW = W - 2 * MX;

pres.defineSlideMaster({ title: 'COVER', background: { color: BG }, objects: [
  { placeholder: { options: { name: 'title', type: 'title', x: MX, y: 1.6, w: 7.2, h: 2.2, fontSize: 60, bold: true, color: TEXT, align: 'left', valign: 'top', margin: 0 }, text: '' } },
  { placeholder: { options: { name: 'body', type: 'body', x: MX, y: 4.0, w: 7.2, h: 1.2, fontSize: 24, color: MUTED, align: 'left', valign: 'top', margin: 0 }, text: '' } } ] });
pres.defineSlideMaster({ title: 'CONTENT', background: { color: BG }, objects: [
  { placeholder: { options: { name: 'title', type: 'title', x: MX, y: 0.55, w: CW, h: 1.0, fontSize: 36, bold: true, color: TEXT, align: 'left', valign: 'top', margin: 0 }, text: '' } },
  { text: { text: 'Лаборатория ML · Занятие 1', options: { x: MX, y: 7.0, w: 4, h: 0.3, fontSize: 11, color: MUTED, margin: 0 } } } ],
  slideNumber: { x: W - MX - 0.6, y: 7.0, w: 0.6, h: 0.3, fontSize: 11, color: MUTED, align: 'right' } });
pres.defineSlideMaster({ title: 'PAPER', background: { color: PAPER }, objects: [
  { placeholder: { options: { name: 'title', type: 'title', x: MX, y: 2.1, w: CW, h: 2.0, fontSize: 54, bold: true, color: INK, align: 'left', valign: 'top', margin: 0 }, text: '' } },
  { placeholder: { options: { name: 'body', type: 'body', x: MX, y: 4.3, w: 10.5, h: 1.4, fontSize: 24, color: INK, align: 'left', valign: 'top', margin: 0 }, text: '' } } ],
  slideNumber: { x: W - MX - 0.6, y: 7.0, w: 0.6, h: 0.3, fontSize: 11, color: INK, align: 'right' } });
pres.defineSlideMaster({ title: 'ACCENT', background: { color: TEAL }, objects: [
  { placeholder: { options: { name: 'title', type: 'title', x: MX, y: 1.3, w: CW, h: 1.9, fontSize: 52, bold: true, color: BG, align: 'left', valign: 'top', margin: 0 }, text: '' } } ],
  slideNumber: { x: W - MX - 0.6, y: 7.0, w: 0.6, h: 0.3, fontSize: 11, color: BG, align: 'right' } });


// Ролик на весь слайд (16:9 = размер слайда); обложка — кадр с названием ролика
const VID = ROOT + '/presentation-ppt/ролики/';
pres.defineSlideMaster({ title: 'VIDEO', background: { color: BG }, objects: [] });
function video(file, cover, note) {
  const v = pres.addSlide({ masterName: 'VIDEO' });
  const b64 = require('fs').readFileSync(path.join(__dirname, 'covers', cover)).toString('base64');
  v.addMedia({ type: 'video', path: VID + file, cover: 'data:image/png;base64,' + b64, x: 0, y: 0, w: W, h: 7.5, objectName: 'video-' + cover });
  v.addNotes(note);
}

let n = 0; const nm = (s) => `${s}-${++n}`;
function txt(s, text, o) { s.addText(text, Object.assign({ margin: 0, isTextBox: true, color: TEXT, fontSize: 18, valign: 'top', objectName: nm('text') }, o)); }
function tag(s, text, y = 0.6, dark = false) {   // бирка на «бумаге», на бумажном фоне — тёмная
  const w = 0.4 + text.length * 0.11;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: MX, y, w, h: 0.4, fill: { color: dark ? INK : PAPER }, line: { type: 'none' }, rectRadius: 0.06, objectName: nm('tag') });
  txt(s, text, { x: MX, y, w, h: 0.4, fontSize: 14, bold: true, color: dark ? PAPER : INK, align: 'center', valign: 'middle' });
}
function card(s, x, y, w, h, o = {}) {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, fill: { color: o.fill || SURF }, line: { color: o.line || o.fill || SURF, width: o.line ? 1.5 : 0.75 }, rectRadius: 0.12, objectName: nm('card') });
}
function shot(s, file, x, y, w, h, ratio) {   // скриншот в рамке, вписан в w×h
  let iw = w, ih = w / ratio; if (ih > h) { ih = h; iw = h * ratio; }
  const ix = x + (w - iw) / 2;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: ix - 0.06, y: y - 0.06, w: iw + 0.12, h: ih + 0.12, fill: { color: SURF }, line: { color: SURF }, rectRadius: 0.1, objectName: nm('frame') });
  s.addImage({ path: SHOTS + file, altText: 'Скриншот страницы сайта «Лаборатория ML»', x: ix, y, w: iw, h: ih, objectName: nm('shot') });
}
function qnum(s, k, y = 0.5) {
  s.addShape(pres.shapes.OVAL, { x: MX, y, w: 0.5, h: 0.5, fill: { color: TEAL }, line: { type: 'none' }, objectName: nm('qnum') });
  txt(s, String(k), { x: MX, y, w: 0.5, h: 0.5, fontSize: 18, bold: true, color: BG, align: 'center', valign: 'middle' });
}
function answer(s, label, text, y, h, quiet = false) {
  card(s, MX, y, CW, h, quiet ? { fill: SURF, line: C.text2 } : { fill: PAPER });
  txt(s, label, { x: MX + 0.4, y: y + 0.25, w: CW - 0.8, h: 0.35, fontSize: 14, bold: true, color: quiet ? MUTED : C.text2 });
  txt(s, text, { x: MX + 0.4, y: y + 0.62, w: CW - 0.8, h: h - 0.8, fontSize: quiet ? 20 : 24, color: quiet ? TEXT : INK });
}
const T = { border: { type: 'solid', pt: 0.75, color: HEX.line } };
function table(s, head, rows, y, colW, o = {}) {
  const hc = { bold: true, fontSize: 15, color: HEX.tealText, fill: { color: HEX.bg }, border: [{ type: 'none' }, { type: 'none' }, { type: 'solid', pt: 1.5, color: HEX.line }, { type: 'none' }], margin: [0.02, 0.1, 0.08, 0] };
  const cell = (t, i) => ({ text: t, options: { fontSize: o.fs || 20, color: i === 0 && o.keyCol ? HEX.tealText : HEX.text, bold: i === 0 && !!o.keyCol, fill: { color: HEX.bg },
    border: [{ type: 'none' }, { type: 'none' }, { type: 'solid', pt: 0.75, color: HEX.line }, { type: 'none' }], margin: [0.08, 0.1, 0.08, 0], valign: 'middle' } });
  s.addTable([head.map((t) => ({ text: t, options: hc })), ...rows.map((r) => r.map(cell))], { x: MX, y, w: CW, colW, rowH: o.rowH || 0.62, objectName: nm('table') });
}

(async () => {
  // 1. Обложка: точки — пингвины трёх видов, пунктир — граница
  let s = pres.addSlide({ masterName: 'COVER' });
  tag(s, 'Лаборатория ML · Занятие 1', 0.9);
  s.addText('Как компьютер учится сам', { placeholder: 'title' });
  s.addText('Урок 0. Как устроен компьютер\nУрок 1. Что такое машинное обучение', { placeholder: 'body' });
  txt(s, 'muhammadmusa1.github.io/ml-viz', { x: MX, y: 6.6, w: 5, h: 0.35, fontSize: 14, color: MUTED });
  const dots = [[HEX.chin, [[0.3, 1.0], [0.8, 0.75], [1.1, 1.3], [0.65, 1.55], [1.35, 0.55]]], [HEX.adelie, [[0.1, 2.3], [0.45, 2.0], [0.35, 2.7], [0.85, 2.4], [0.7, 3.05], [1.2, 2.8]]],
    [HEX.gentoo, [[2.2, 0.8], [2.65, 1.2], [2.35, 1.65], [2.95, 1.85], [2.55, 2.3], [3.05, 2.65], [2.15, 2.85]]]];
  dots.forEach(([col, pts]) => pts.forEach(([dx, dy]) => s.addShape(pres.shapes.OVAL, { x: 8.7 + dx, y: 1.3 + dy, w: 0.28, h: 0.28, fill: { color: col }, line: { type: 'none' }, objectName: nm('dot') })));
  s.addShape(pres.shapes.LINE, { x: 10.55, y: 1.25, w: 0, h: 3.6, line: { color: HEX.paper, width: 2.5, dashType: 'dash' }, objectName: nm('boundary') });
  s.addNotes('Поздоровайтесь, представьтесь. Сегодня 90 минут: сначала разберёмся, как устроен компьютер, потом — как компьютер сам находит правило по примерам. Точки справа — пингвины трёх видов, с ними мы будем работать весь курс.');

  // 2. План
  s = pres.addSlide({ masterName: 'CONTENT' });
  s.addText('План на 90 минут', { placeholder: 'title' });
  [['0–10', 10, 'Знакомство и демо', 0], ['10–30', 20, 'Урок 0 · Как устроен компьютер', 1], ['30–35', 5, 'Перерыв', 0], ['35–40', 5, 'Машинное обучение простыми словами', 0],
   ['40–80', 40, 'Урок 1 · Что такое ML', 1], ['80–90', 10, 'Итог и домашнее задание', 0]].forEach(([t, m, what, on], i) => {
    const y = 1.85 + i * 0.75, bw = m * 0.15;
    txt(s, t, { x: MX, y, w: 1.1, h: 0.5, fontSize: 20, bold: true, color: TEAL, valign: 'middle' });
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: MX + 1.3, y: y + 0.07, w: bw, h: 0.36, fill: { color: on ? TEAL : SURF }, line: { type: 'none' }, rectRadius: 0.08, objectName: nm('bar') });
    txt(s, what, { x: MX + 1.5 + bw, y, w: 6.5, h: 0.5, fontSize: 20, valign: 'middle' });
  });
  txt(s, 'Длина полосы — сколько минут занимает блок', { x: MX, y: 6.45, w: 8, h: 0.35, fontSize: 13, color: MUTED });
  s.addNotes('Бирюзовым выделены два урока. Python-разминку и Colab переносим на следующее занятие.');

  // 3. О курсе
  s = pres.addSlide({ masterName: 'CONTENT' });
  s.addText('О курсе за минуту', { placeholder: 'title' });
  [['24 урока', 'по 2 занятия в неделю', true], ['Путь', 'данные → алгоритмы → нейросети → языковые модели', false], ['Финал', 'Demo Day: свой проект и его защита', false]].forEach(([a, b, big], i) => {
    const y = 1.75 + i * 1.6; card(s, MX, y, 4.6, 1.4);
    txt(s, a, { x: MX + 0.35, y: y + 0.2, w: 4, h: 0.6, fontSize: big ? 36 : 14, bold: true, color: big ? TEAL : MUTED, valign: big ? 'top' : 'top' });
    txt(s, b, { x: MX + 0.35, y: y + (big ? 0.85 : 0.5), w: 4, h: 0.8, fontSize: 18 });
  });
  shot(s, 'home.png', 5.7, 1.75, 6.95, 4.6, 2880 / 2000);
  s.addNotes('Покажите сайт: на каждом уроке своя интерактивная страница — двигаем точки, крутим ползунки, играем. К уроку есть глава учебника и ноутбук Colab с настоящим кодом. Перед уроком — короткая Python-разминка. Можно сразу открыть демо «Как машина учится думать» (кнопка на главной).');

  // 4. Урок 0
  s = pres.addSlide({ masterName: 'PAPER' });
  tag(s, 'Урок 0', 1.5, true);
  s.addText('Как устроен компьютер', { placeholder: 'title' });
  s.addText('Где компьютер держит данные, почему он тормозит и зачем нажимать «Сохранить»', { placeholder: 'body' });
  s.addNotes('20 минут. Главная мысль: процессор считает, оперативная память — рабочий стол, диск — хранилище. Всё несохранённое живёт только в памяти и пропадает при выключении.');

  // 5. Кухня
  s = pres.addSlide({ masterName: 'CONTENT' });
  s.addText('Компьютер — это кухня', { placeholder: 'title' });
  [['Процессор', 'повар', 'Считает и выполняет команды — то, что делается прямо сейчас'], ['Оперативная память', 'стол', 'То, с чем работаем, пока компьютер включён. Выключили — стол пустой'],
   ['Диск', 'холодильник', 'Хранит файлы надолго, даже без питания. Достать оттуда — дольше']].forEach(([l, big, d], i) => {
    const w = (CW - 0.6) / 3, x = MX + i * (w + 0.3), y = 1.8; card(s, x, y, w, 3.6);
    txt(s, l, { x: x + 0.35, y: y + 0.35, w: w - 0.7, h: 0.4, fontSize: 15, bold: true, color: MUTED });
    txt(s, big, { x: x + 0.35, y: y + 0.85, w: w - 0.7, h: 0.9, fontSize: 34, bold: true, color: TEAL });
    txt(s, d, { x: x + 0.35, y: y + 1.9, w: w - 0.7, h: 1.5, fontSize: 19 });
  });
  txt(s, 'Повар — сейчас, стол — пока работаем, холодильник — надолго', { x: MX, y: 5.8, w: CW, h: 0.45, fontSize: 20, color: MUTED });
  s.addNotes('Раздел «Как это работает» на странице урока 0. Попросите класс достроить аналогию: что будет, если стол маленький, а продуктов много? (Повар всё время бегает к холодильнику — компьютер тормозит.)');

  video('1. Компьютер — это кухня (бумага, со звуком).mp4', '1.png', 'Ролик 65 секунд, с голосом (озвучка читает подписи), тихой музыкой и звуками карандаша. Проверьте колонки до урока. Остановите на «Ctrl + S» и спросите: что будет с рисунком, если сейчас выключить компьютер? (Пропадёт: он только на столе.)');

  // 6. Диспетчер задач
  s = pres.addSlide({ masterName: 'CONTENT' });
  qnum(s, 1, 0.45); txt(s, 'Посмотрим на свой компьютер', { x: MX, y: 1.15, w: CW, h: 0.8, fontSize: 36, bold: true });
  txt(s, [{ text: 'Нажмите ' }, { text: 'Ctrl + Shift + Esc', options: { bold: true, color: TEAL } }, { text: ', затем вкладку «Производительность»' }], { x: MX, y: 2.3, w: 5.6, h: 1.3, fontSize: 26 });
  txt(s, 'Сколько оперативной памяти занято прямо сейчас? А сколько всего?', { x: MX, y: 3.8, w: 5.6, h: 1.0, fontSize: 20, color: MUTED });
  card(s, 6.8, 2.3, W - MX - 6.8, 2.6, { fill: PAPER });
  txt(s, 'Вопрос', { x: 7.2, y: 2.55, w: 5, h: 0.35, fontSize: 14, bold: true, color: C.text2 });
  txt(s, 'В компьютере 4 ГБ памяти, а программа «Игра» просит 6 ГБ. Почему она запускается так долго?', { x: 7.2, y: 3.0, w: W - MX - 7.6, h: 1.7, fontSize: 24, color: INK });
  s.addNotes('Ответ: на столе не помещается — компьютер убирает часть на диск и всё время ждёт, пока достанет её обратно. Это страница урока 0, «Попробуй сам» 1–3: мало памяти, много программ сразу, медленный диск.');

  // 7–8. Почему тормозит: вопрос, затем ответ
  const slow = (withAns) => {
    const t = pres.addSlide({ masterName: 'CONTENT' });
    qnum(t, 2, 0.45); txt(t, 'Почему старый компьютер «тормозит», если открыть много вкладок?', { x: MX, y: 1.15, w: CW, h: 1.3, fontSize: 36, bold: true });
    if (withAns) {
      answer(t, 'Ответ', 'Стол (память) переполнен. Компьютер убирает часть на диск, а потом ждёт, пока вернёт её обратно.', 2.75, 1.65);
      answer(t, 'А что купить для скорости — диск побольше или памяти побольше?', 'Памяти (и быстрый SSD). Размер диска на скорость не влияет: это только место для хранения.', 4.7, 1.55, true);
    } else txt(t, 'Сначала выслушаем 2–3 версии', { x: MX, y: 3.0, w: CW, h: 0.5, fontSize: 22, color: MUTED });
    t.addNotes(withAns ? 'Ответы. Потом игра «Где это хранится?» в парах на странице урока 0 (около 7 минут).' : 'Выслушайте 2–3 версии из класса, потом следующий слайд с ответом.');
  };
  slow(false); slow(true);

  // 9. Клавиши
  s = pres.addSlide({ masterName: 'CONTENT' });
  s.addText('Пять сочетаний клавиш на каждый день', { placeholder: 'title' });
  table(s, ['Клавиши', 'Что делают'], [['Ctrl + C, Ctrl + V', 'Копировать и вставить'], ['Ctrl + Z', 'Отменить последнее действие'], ['Ctrl + S', 'Сохранить: перенести со «стола» в «холодильник»'],
    ['Alt + Tab', 'Переключиться на другое окно'], ['Win + E', 'Открыть папки и файлы (Проводник)']], 1.75, [3.6, CW - 3.6], { keyCol: true, fs: 22, rowH: 0.75 });
  s.addNotes('Ученики пробуют на своих компьютерах (3 минуты). Частая ошибка: думают, что закрытая программа сама всё сохранила. Сохраняет только Ctrl+S или автосохранение.');

  // 10. Мостик к ML
  s = pres.addSlide({ masterName: 'PAPER' });
  tag(s, 'Связь с машинным обучением', 1.3, true);
  s.addText('Модель считает только то, что лежит в памяти', { placeholder: 'title', y: 1.9 });
  s.addText('Поэтому в Colab сначала загружают данные — копируют их с диска или из интернета на «стол», — а потом обучают модель.', { placeholder: 'body', y: 4.1 });
  txt(s, 'Вопрос для итога: что пропадёт при выключении компьютера и почему?', { x: MX, y: 6.2, w: CW, h: 0.45, fontSize: 18, bold: true, color: INK });
  s.addNotes('Ответ на вопрос: пропадёт всё несохранённое, потому что оно было только в оперативной памяти. Дальше — перерыв 5 минут.');

  // 11. Урок 1
  s = pres.addSlide({ masterName: 'PAPER' });
  tag(s, 'Урок 1', 1.5, true);
  s.addText('Что такое машинное обучение', { placeholder: 'title' });
  s.addText('Компьютер впервые сам найдёт правило по примерам', { placeholder: 'body' });
  s.addNotes('После перерыва. Сначала 5 минут простыми словами (следующие слайды), потом страница урока 1 на сайте.');

  // 12. Главная разница
  s = pres.addSlide({ masterName: 'ACCENT' });
  txt(s, 'Главная разница', { x: MX, y: 0.6, w: CW, h: 0.9, fontSize: 40, bold: true, color: BG });
  const flow = (y, who, boxes) => {
    txt(s, who, { x: MX, y, w: 3.0, h: 0.95, fontSize: 22, bold: true, color: BG, valign: 'middle' });
    let x = 3.8;
    boxes.forEach((b, i) => {
      const last = i === 2, w = 2.3;
      s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h: 0.95, fill: { color: last ? PAPER : BG }, line: { type: 'none' }, rectRadius: 0.1, objectName: nm('flow') });
      txt(s, b, { x, y, w, h: 0.95, fontSize: 26, bold: true, color: last ? BG : PAPER, align: 'center', valign: 'middle' });
      x += w;
      if (i < 2) { txt(s, i === 0 ? '+' : '→', { x, y, w: 0.7, h: 0.95, fontSize: 32, bold: true, color: BG, align: 'center', valign: 'middle' }); x += 0.7; }
    });
  };
  flow(2.0, 'Обычная программа', ['Правило', 'Данные', 'Ответ']);
  flow(3.4, 'Машинное обучение', ['Данные', 'Ответы', 'Правило']);
  txt(s, 'В обычной программе правило пишет человек. В машинном обучении компьютер находит его сам — по примерам, где ответ уже известен.', { x: MX, y: 5.3, w: 11, h: 1.0, fontSize: 22, color: BG });
  s.addNotes('Запишите эти две строки на доске. Пример обычной программы: «если крыло длиннее 206 мм — это Gentoo» — правило придумал человек. В ML мы даём компьютеру пингвинов с известным видом, и он сам находит, где провести границу.');

  video('2. Кто пишет правило.mp4', '2.png', 'Ролик 47 секунд, с голосом. Правило «210 мм» в верхней строке — догадка человека. Граница 207.5 мм внизу настоящая: её нашёл компьютер по 273 пингвинам учёбы, так же считает страница урока 1.');

  // 13. Кошка и собака
  s = pres.addSlide({ masterName: 'CONTENT' });
  s.addText('Как ребёнок учится отличать кошку от собаки', { placeholder: 'title' });
  [['1 · Примеры', 'Ему много раз показывают кошек и собак'], ['2 · Ответы', 'И каждый раз говорят, кто есть кто'], ['3 · Правило', 'Потом он сам узнаёт животное, которого раньше не видел']].forEach(([l, d], i) => {
    const w = (CW - 0.6) / 3, x = MX + i * (w + 0.3), y = 1.8; card(s, x, y, w, 2.6);
    txt(s, l, { x: x + 0.35, y: y + 0.35, w: w - 0.7, h: 0.4, fontSize: 15, bold: true, color: MUTED });
    txt(s, d, { x: x + 0.35, y: y + 0.9, w: w - 0.7, h: 1.6, fontSize: 24 });
  });
  txt(s, 'Правил про уши и хвост ему никто не объяснял. Компьютер учится так же — только по числам.', { x: MX, y: 5.0, w: CW, h: 1.0, fontSize: 24 });
  s.addNotes('Спросите: а как бы вы объяснили правилами, чем кошка отличается от собаки? Обычно быстро выясняется, что это очень трудно — проще показать примеры.');

  // 14. Пять слов
  s = pres.addSlide({ masterName: 'CONTENT' });
  s.addText('Пять главных слов', { placeholder: 'title' });
  table(s, ['Слово', 'Что значит', 'У нас на уроке'], [['Пример', 'Один объект, про который знаем ответ', 'Один пингвин'], ['Признак', 'Что про него измерили', 'Длина крыла, масса'],
    ['Ответ', 'Что хотим научиться угадывать', 'Вид пингвина'], ['Обучение', 'Поиск правила по примерам', 'Компьютер двигает границу'], ['Модель', 'Найденное правило', 'Граница по длине крыла']],
    1.75, [2.4, 5.2, CW - 7.6], { keyCol: true, fs: 21, rowH: 0.75 });
  s.addNotes('Эти слова будут на каждом уроке. На уроке 2 разберём их подробно на таблице пингвинов: строка — пример, столбец — признак, один столбец — ответ.');

  // 15. Учёба и экзамен
  s = pres.addSlide({ masterName: 'CONTENT' });
  s.addText('Учёба и экзамен', { placeholder: 'title' });
  [['Учёба · train', 'Примеры, на которых компьютер ищет правило', C.accent2], ['Экзамен · test', 'Новые примеры. Их прячут и открывают только для проверки', PAPER]].forEach(([l, d], i) => {
    const w = (CW - 0.4) / 2, x = MX + i * (w + 0.4), y = 1.8;
    card(s, x, y, w, 2.3, { fill: SURF, line: i === 0 ? C.accent2 : PAPER });
    txt(s, l, { x: x + 0.4, y: y + 0.35, w: w - 0.8, h: 0.4, fontSize: 15, bold: true, color: MUTED });
    txt(s, d, { x: x + 0.4, y: y + 0.85, w: w - 0.8, h: 1.3, fontSize: 26 });
  });
  txt(s, 'Как в школе: выучить ответы к задачам из учебника — не значит понять тему. Поэтому проверяют на новых задачах.', { x: MX, y: 4.7, w: CW, h: 1.0, fontSize: 24 });
  s.addNotes('Вопрос классу: почему правило проверяют на новых пингвинах, а не на тех, по которым учили? Ответ: ответы примеров можно просто запомнить. Работает ли правило, видно только на новых пингвинах.');

  // 16. Голосование
  s = pres.addSlide({ masterName: 'CONTENT' });
  tag(s, 'На сайте · урок 1', 0.6);
  txt(s, 'Где провести границу для Gentoo?', { x: MX, y: 1.25, w: 5.3, h: 1.4, fontSize: 34, bold: true });
  txt(s, 'Голосуем по длине крыла:', { x: MX, y: 2.85, w: 5.3, h: 0.5, fontSize: 22 });
  ['200', '210', '220'].forEach((v, i) => { const x = MX + i * 1.75; card(s, x, 3.5, 1.55, 1.0); txt(s, v, { x, y: 3.5, w: 1.55, h: 1.0, fontSize: 36, bold: true, color: TEAL, align: 'center', valign: 'middle' }); });
  txt(s, 'мм — потом проверим на новых пингвинах', { x: MX, y: 4.7, w: 5.3, h: 0.4, fontSize: 15, color: MUTED });
  shot(s, 'what-is-ml.png', 6.3, 0.6, W - MX - 6.3, 6.1, 1580 / 1388);
  s.addNotes('Откройте страницу урока 1. Поставьте белую линию по выбору класса и только потом нажмите «Проверить на новых пингвинах». Затем ползунок «Сколько примеров видел компьютер» от 1 до 273: почему граница прыгает на 13–14 примерах и успокаивается, когда примеров много? Переключите признаки: по какому Gentoo отличить проще?');

  // 17–18. Новые примеры: вопрос, затем ответ
  const ex = (withAns) => {
    const t = pres.addSlide({ masterName: 'CONTENT' });
    qnum(t, 3, 0.45); txt(t, 'Что дают компьютеру новые примеры?', { x: MX, y: 1.15, w: CW, h: 0.8, fontSize: 36, bold: true });
    if (withAns) {
      answer(t, 'Ответ', 'Граница перестаёт прыгать: правило становится устойчивее. Когда примеров мало, оно шатается.', 2.3, 1.65);
      answer(t, 'Почему «ленивая» модель здесь угадывает 46 из 69?', 'Задача — «Gentoo или нет». Самый частый ответ здесь «не Gentoo»: так ответить можно 46 пингвинам из 69.', 4.25, 1.6, true);
    } else txt(t, 'Подвигайте ползунок «Сколько примеров видел компьютер» от 1 до 273', { x: MX, y: 2.4, w: CW, h: 0.5, fontSize: 22, color: MUTED });
    t.addNotes(withAns ? '«Ленивая» модель всегда называет самый частый ответ — это точка отсчёта: модель должна быть лучше неё.' : 'Покажите на ползунке: при 1–14 примерах граница скачет, при 273 стоит на месте. Потом следующий слайд с ответом.');
  };
  ex(false); ex(true);
  video('3. Как компьютер ищет границу.mp4', '3.png', 'Ролик 66 секунд, с голосом. Если в классе нет интернета, покажите его вместо ползунка на странице урока 1. Остановите на 13 примерах (граница прыгнула на 210 мм) и спросите, почему. В конце экзамен: 68 из 69, единственная ошибка — Gentoo с крылом 207 мм у самой границы. «Ленивая» модель — 46 из 69.');

  // 19. Игра
  s = pres.addSlide({ masterName: 'ACCENT' });
  tag(s, 'Игра · 10 минут', 0.75, true);
  s.addText('Правило по 8 примерам', { placeholder: 'title' });
  txt(s, 'Играем в парах. Кто точнее, когда примеров мало, — человек или компьютер?', { x: MX, y: 3.3, w: 10.5, h: 1.2, fontSize: 28, color: BG });
  txt(s, 'На странице урока 1 → кнопка «Игра»', { x: MX, y: 6.2, w: 8, h: 0.4, fontSize: 18, color: BG });
  s.addNotes('Игра на странице урока 1. После игры — «Попробуй сам» и обсуждение; ответы есть в блоке «Для учителя» внизу страницы (в режиме проектора он скрыт).');

  // 20. ML вокруг нас
  s = pres.addSlide({ masterName: 'CONTENT' });
  s.addText('Машинное обучение уже вокруг нас', { placeholder: 'title' });
  table(s, ['Где', 'Примеры', 'Ответ'], [['Рекомендации видео', 'Что ты уже смотрел', 'Что покажут дальше'], ['Фильтр спама', 'Письма, отмеченные как спам', 'Спам или нет'],
    ['Разблокировка по лицу', 'Фото твоего лица', 'Ты или не ты'], ['Клавиатура телефона', 'Тексты, которые люди писали', 'Следующее слово']], 1.75, [3.9, 4.5, CW - 8.4], { keyCol: true, fs: 21, rowH: 0.75 });
  txt(s, 'Чего ML не умеет: он не «понимает» мир, а находит правило по числам — и ошибается, если примеров мало или они плохие.', { x: MX, y: 5.75, w: CW, h: 0.8, fontSize: 18, color: MUTED });
  s.addNotes('Попросите класс назвать ещё примеры и для каждого сказать: что здесь примеры и что ответ. Это и есть выходной вопрос урока.');

  // 21. Частые ошибки
  s = pres.addSlide({ masterName: 'CONTENT' });
  s.addText('Частые ошибки', { placeholder: 'title' });
  table(s, ['Кажется', 'На самом деле'], [['Компьютер понимает, что такое пингвин', 'Он нашёл только правило по числам из примеров'], ['ML — это обычная программа «если…, то…»', 'Разница в том, кто находит правило: человек или алгоритм'],
    ['«Мало памяти на телефоне» — это про оперативную память', 'Обычно это про место на диске: стол и холодильник — разные вещи']], 1.75, [CW / 2, CW / 2], { fs: 21, rowH: 1.0 });
  s.addNotes('Первые две ошибки — из урока 1, третья — из урока 0. Можно спросить класс, кто из них так думал раньше.');

  // 22. Итог
  s = pres.addSlide({ masterName: 'PAPER' });
  tag(s, 'Итог', 1.3, true);
  s.addText('Чем машинное обучение отличается от обычной программы?', { placeholder: 'title', y: 1.9 });
  s.addText('Каждый отвечает одной фразой', { placeholder: 'body', y: 4.3 });
  txt(s, 'Запасной вопрос: что пропадёт при выключении компьютера и почему?', { x: MX, y: 6.2, w: CW, h: 0.45, fontSize: 18, color: C.accent6 });
  s.addNotes('Ожидаемый ответ: в обычной программе правило пишет человек, в ML компьютер находит его сам по примерам с ответами. Проверяют правило на новых примерах.');

  // 23. Домашнее задание
  s = pres.addSlide({ masterName: 'CONTENT' });
  s.addText('Домашнее задание', { placeholder: 'title' });
  [['Всем', 'Глава 1 учебника, раздел «Задания»'], ['Всем', 'Найти три примера ML вокруг себя: что там примеры и что ответ'],
   ['К уроку 0', 'Сколько оперативной памяти и места на диске дома? Записать два числа в ГБ'], ['Python', 'Не программировал — Py 01 и Py 02 на сайте. Программировал — ноутбук главы 1 в Colab']].forEach(([l, d], i) => {
    const w = (CW - 0.4) / 2, x = MX + (i % 2) * (w + 0.4), y = 1.75 + Math.floor(i / 2) * 2.25; card(s, x, y, w, 2.0);
    txt(s, l, { x: x + 0.35, y: y + 0.3, w: w - 0.7, h: 0.4, fontSize: 15, bold: true, color: MUTED });
    txt(s, d, { x: x + 0.35, y: y + 0.8, w: w - 0.7, h: 1.1, fontSize: 22 });
  });
  s.addNotes('Число памяти можно посмотреть в «Диспетчере задач» или в «Об устройстве» на телефоне. Py 01 — print и переменные, Py 02 — условия.');

  // 24. Следующий урок
  s = pres.addSlide({ masterName: 'ACCENT' });
  tag(s, 'В следующий раз', 0.75, true);
  s.addText('Урок 2 · Из чего состоит датасет', { placeholder: 'title' });
  txt(s, 'Признаки, ответ, строки — и первая настоящая таблица с данными', { x: MX, y: 3.4, w: 10.5, h: 1.0, fontSize: 28, color: BG });
  txt(s, 'muhammadmusa1.github.io/ml-viz', { x: MX, y: 6.2, w: 6, h: 0.45, fontSize: 22, bold: true, color: BG, hyperlink: { url: 'https://muhammadmusa1.github.io/ml-viz/' } });
  s.addNotes('Следующее занятие начнём с Python-разминки к уроку 1 (5 минут), затем урок 2.');

  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log('ok', OUT);
})().catch((e) => { console.error(e); process.exit(1); });
