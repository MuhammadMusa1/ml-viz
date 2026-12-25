// Занятие 2 (урок 2 «Из чего состоит датасет»). Как собрать — README.md рядом. Тексты — из карточки урока в catalog.js и страницы viz/dataset.
// Числа и графики считаются здесь же по data/penguins.csv — той же таблице, что на сайте и в ноутбуке.
const fs = require('fs');
const D = require('./deck.js')('Занятие 2: из чего состоит датасет', 'Лаборатория ML · Занятие 2');
const { pres, C, HEX, ROOT, BG, SURF, TEXT, MUTED, TEAL, PAPER, INK, W, MX, CW, nm, txt, box, tag, card, table, shot, video, chartOpts, save } = D;
const OUT = process.env.OUT || ROOT + '/presentation-ppt/Занятие 2 — из чего состоит датасет.pptx';

const [hd, ...lines] = fs.readFileSync(ROOT + '/data/penguins.csv', 'utf8').trim().split(/\r?\n/).map((l) => l.split(','));
const ALL = lines.map((r) => Object.fromEntries(hd.map((k, i) => [k, r[i]])));
const ROWS = ALL.filter((r) => r.body_mass_g !== '');      // 342 — без двух пингвинов без измерений
const SP = ['Adelie', 'Chinstrap', 'Gentoo'], SPC = [C.accent2, C.accent3, C.accent4];
const count = (f) => ROWS.filter(f).length;
const mean = (sp) => { const v = ROWS.filter((r) => r.species === sp).map((r) => +r.body_mass_g); return Math.round(v.reduce((a, b) => a + b) / v.length); };
const maxOf = (k) => Math.max(...ROWS.map((r) => +r[k]));
const hist = (k, from, step, bins) => ({ labels: Array.from({ length: bins }, (_, i) => String(from + i * step)),
  data: SP.map((sp) => Array.from({ length: bins }, (_, i) => count((r) => r.species === sp && Math.min(bins - 1, Math.floor((r[k] - from) / step)) === i))) });
// Тексты ниже называют эти числа: изменится таблица — сборка остановится
const must = (ok, what) => { if (!ok) throw new Error('Число в тексте не совпало с таблицей: ' + what); };
must(ALL.length === 344 && ROWS.length === 342, '344 и 342');
must(['Biscoe', 'Dream', 'Torgersen'].map((i) => count((r) => r.island === i)).join() === '167,124,51', 'острова');
must(maxOf('body_mass_g') === 6300 && maxOf('bill_length_mm') === 59.6, 'максимумы');
must(count((r) => +r.body_mass_g > 4800 && r.species !== 'Gentoo') === 0, 'тяжелее 4800 г только Gentoo');
must(count((r) => +r.bill_length_mm > 46 && r.species === 'Adelie') === 0, 'клюв Adelie не длиннее 46 мм');
must(ALL.filter((r) => r.body_mass_g !== '' && +r.body_mass_g < 3500).length === 71, '71 лёгкий');
must(SP.map(mean).join() === '3701,3733,5076', 'средняя масса');

const content = (title) => { const s = pres.addSlide({ masterName: 'CONTENT' }); s.addText(title, { placeholder: 'title' }); return s; };
const stacked = (s, labels, data, x, y, w, h, o) => s.addChart(pres.charts.BAR, SP.map((name, i) => ({ name, labels, values: data[i] })),
  chartOpts(Object.assign({ x, y, w, h, barDir: 'col', barGrouping: 'stacked', chartColors: SPC, showLegend: true, legendPos: 't', showValAxisTitle: true, valAxisTitle: 'Пингвинов', showCatAxisTitle: true }, o)));

(async () => {
  // 1. Обложка: таблица, где одна строка — пингвин, а последний столбец — ответ
  let s = pres.addSlide({ masterName: 'COVER' });
  tag(s, 'Лаборатория ML · Занятие 2', 0.9);
  s.addText('Из чего состоит датасет', { placeholder: 'title' });
  s.addText('Урок 2. Строки, признаки и ответ', { placeholder: 'body' });
  txt(s, 'muhammadmusa1.github.io/ml-viz', { x: MX, y: 6.6, w: 5, h: 0.35, fontSize: 14, color: MUTED });
  for (let r = 0; r < 6; r++) for (let c = 0; c < 4; c++) {
    const x = 7.1 + c * 1.42, y = 1.35 + r * 0.8;
    box(s, x, y, 1.3, 0.68, r === 0 ? HEX.line : r === 2 ? PAPER : SURF, null, 0.08);
    if (r > 0 && c === 3) s.addShape(pres.shapes.OVAL, { x: x + 0.51, y: y + 0.2, w: 0.28, h: 0.28, fill: { color: SPC[[0, 2, 1, 0, 2][r - 1]] }, line: { type: 'none' }, objectName: nm('dot') });
  }
  s.addNotes('Светлая строка на рисунке — один пингвин. Цветные точки в последнем столбце — ответ, вид пингвина. К концу урока ученики сами объяснят эту картинку.\nДо урока: Python-разминка к уроку 2 на сайте (5–7 минут), она начинается с вопроса по уроку 1.');

  // 2. План
  s = content('План урока на 45 минут');
  [['0–10', 10, 'Анкета класса', 0], ['10–25', 15, 'Таблица пингвинов и игра', 1], ['25–40', 15, 'Ноутбук: та же таблица в Python', 1], ['40–45', 5, 'Итог: своя задача', 0]].forEach(([t, m, what, on], i) => {
    const y = 2.0 + i * 1.0, bw = m * 0.3;
    txt(s, t, { x: MX, y, w: 1.2, h: 0.6, fontSize: 24, bold: true, color: TEAL, valign: 'middle' });
    box(s, MX + 1.4, y + 0.08, bw, 0.44, on ? TEAL : HEX.line, null, 0.08);
    txt(s, what, { x: MX + 1.65 + bw, y, w: 6, h: 0.6, fontSize: 24, valign: 'middle' });
  });
  txt(s, 'Длина полосы — сколько минут занимает блок', { x: MX, y: 6.3, w: 8, h: 0.35, fontSize: 14, color: MUTED });
  s.addNotes('Если занятие 90 минут: дайте больше времени на ноутбук и на «Описать свой датасет» (домашнее задание можно начать в классе).\nЕсли нет интернета: страница урока, игра и ролик работают с флешки, а команды из блока 25–40 разберите по слайдам и главе 2 учебника.');

  // 3. Анкета класса — таблица пустая, её можно заполнить прямо в PowerPoint
  s = content('Заполним анкету класса');
  table(s, ['Имя', 'Рост, см', 'Класс', 'Любимый предмет', 'Кошка или собака?'], Array.from({ length: 5 }, () => ['', '', '', '', '']), 1.6, [2.4, 1.8, 1.6, 3.2, CW - 9.0], { fs: 20, hs: 18, rowH: 0.62 });
  txt(s, 'Что здесь строка? Что столбец? Что можно было бы угадывать?', { x: MX, y: 5.85, w: CW, h: 0.6, fontSize: 26, bold: true });
  s.addNotes('0–10 минут. Заполните 5 строк на доске или прямо здесь (выйдите из показа, Esc). Рост — по желанию: можно заменить на «сколько минут идёшь до школы», это тоже число.\nОтветы: строка — один ученик, столбец — один вопрос анкеты. Угадывать можно любой столбец по остальным, например «кошка или собака».');

  // Ролик
  video('4. Таблица — это анкеты пингвинов (урок 2).mp4', '4.png', 'Ролик 76 секунд, с голосом. Проверьте колонки до урока. На вопросе «Стоп! Какой столбец модель будет угадывать?» (39-я секунда) остановите и выслушайте 2–3 версии. Ответ: обычно вид, но можно выбрать любой столбец.');

  // 4. Таблица пингвинов: строка и ответ выделены
  s = content('Датасет — это таблица');
  const pick = ['Adelie', 'Gentoo', 'Chinstrap', 'Adelie', 'Gentoo'].map((sp, i) => ROWS.filter((r) => r.species === sp)[i * 7]);
  table(s, ['Остров', 'Длина клюва, мм', 'Глубина клюва, мм', 'Длина крыла, мм', 'Масса, г', 'Вид — ответ'],
    pick.map((r, i) => {
      const v = [r.island, r.bill_length_mm, r.bill_depth_mm, r.flipper_length_mm, r.body_mass_g, r.species];
      return v.map((t, c) => ({ text: String(t), options: i === 1 ? { fill: { color: HEX.paper }, color: HEX.ink, bold: true } : c === 5 ? { color: [HEX.adelie, HEX.chin, HEX.gentoo][SP.indexOf(t)], bold: true } : {} }));
    }), 1.55, [1.9, 2.1, 2.1, 2.1, 1.7, CW - 9.9], { fs: 20, hs: 15, rowH: 0.52 });
  [['Строка', 'один пингвин'], ['Столбец', 'признак: что измерили'], ['Ответ y', 'что угадываем: вид']].forEach(([a, b], i) => {
    const w = (CW - 0.6) / 3; card(s, MX + i * (w + 0.3), 5.2, w, 1.45, a, b, { ls: 18, fs: 22, paper: i === 0 });
  });
  s.addNotes('Это пять настоящих строк из таблицы. Светлая строка — один пингвин Gentoo. Всего в таблице на сайте 342 строки.\nПопросите ученика прочитать светлую строку вслух целым предложением: «Пингвин живёт на острове Biscoe, клюв … мм, весит … г, вид — Gentoo».');

  // 5. X и y
  s = content('Признаки X и ответ y');
  box(s, MX, 1.7, 7.3, 2.9, SURF);
  txt(s, 'X', { x: MX + 0.4, y: 1.9, w: 1.4, h: 1.2, fontSize: 66, bold: true, color: TEAL });
  txt(s, 'Остров, длина и глубина клюва, длина крыла, масса', { x: MX + 1.9, y: 2.05, w: 5.1, h: 1.1, fontSize: 24 });
  txt(s, '342 строки × 5 признаков', { x: MX + 1.9, y: 3.6, w: 5.1, h: 0.5, fontSize: 20, color: MUTED });
  txt(s, '→', { x: MX + 7.3, y: 1.7, w: 1.0, h: 2.9, fontSize: 44, bold: true, color: TEAL, align: 'center', valign: 'middle' });
  box(s, MX + 8.3, 1.7, CW - 8.3, 2.9, PAPER);
  txt(s, 'y', { x: MX + 8.7, y: 1.9, w: 1.2, h: 1.2, fontSize: 66, bold: true, color: INK });
  txt(s, 'Вид', { x: MX + 9.9, y: 2.05, w: 1.9, h: 0.6, fontSize: 24, color: INK });
  txt(s, '342 ответа', { x: MX + 9.9, y: 3.6, w: 1.9, h: 0.5, fontSize: 20, color: INK });
  txt(s, 'Модель смотрит на X и учится называть y.', { x: MX, y: 5.15, w: CW, h: 0.55, fontSize: 28, bold: true });
  txt(s, 'Ответ нельзя класть в признаки: модель просто подсмотрит его.', { x: MX, y: 5.85, w: CW, h: 0.5, fontSize: 22, color: MUTED });
  s.addNotes('Вопрос классу: что будет, если вид тоже дать модели как признак? Ответ: она «угадает» всё верно, но ничему не научится — просто прочитает ответ. А у нового пингвина вид неизвестен.');

  // 6. Числа и категории
  s = content('Признаки бывают двух типов');
  const hw = (CW - 0.4) / 2;
  card(s, MX, 1.7, hw, 2.7, 'Число', 'Масса, длина крыла, длина клюва.\nМожно сравнить и посчитать среднее.', { ls: 26, fs: 23 });
  card(s, MX + hw + 0.4, 1.7, hw, 2.7, 'Категория', 'Остров, вид.\nЭто названия: их нельзя сложить.', { ls: 26, fs: 23 });
  txt(s, 'Обозначим острова числами: Biscoe — 1, Dream — 2, Torgersen — 3. Остров стал числом?', { x: MX, y: 5.0, w: CW, h: 1.2, fontSize: 28, bold: true });
  s.addNotes('Выслушайте версии. Ответ: нет. Числа 1, 2, 3 здесь просто наклейки: «средний остров» или «Dream больше Biscoe» не имеют смысла. Тип определяет смысл значения, а не то, как его записали.\nЕщё пример: номер телефона состоит из цифр, но это не число — средний номер телефона никому не нужен.');

  // 7. На сайте
  s = content('Исследуем таблицу на сайте');
  ['На каком острове больше всего пингвинов?', 'Какой вид самый тяжёлый?', 'У каких видов самый длинный клюв?'].forEach((q, i) => {
    const y = 1.9 + i * 1.3;
    s.addShape(pres.shapes.OVAL, { x: MX, y, w: 0.5, h: 0.5, fill: { color: TEAL }, line: { type: 'none' }, objectName: nm('qnum') });
    txt(s, String(i + 1), { x: MX, y, w: 0.5, h: 0.5, fontSize: 18, bold: true, color: BG, align: 'center', valign: 'middle' });
    txt(s, q, { x: MX + 0.75, y: y + 0.02, w: 3.8, h: 1.0, fontSize: 22 });
  });
  txt(s, 'Нажимай на заголовки столбцов', { x: MX, y: 6.2, w: 4.6, h: 0.4, fontSize: 16, color: MUTED });
  shot(s, 'dataset.png', 'Страница урока 2: таблица пингвинов и график выбранного столбца', 5.65, 1.75, W - MX - 5.65, 5.0, 1582 / 1150);
  s.addNotes('10–25 минут. Откройте страницу урока 2. Ученики работают в парах 5 минут: нажимают на заголовок столбца и смотрят график. Следующие три слайда — ответы.');

  // 8. Острова
  s = content('Больше всего пингвинов на острове Biscoe');
  const isl = ['Biscoe', 'Dream', 'Torgersen'];
  stacked(s, isl.map((i) => `${i}: ${count((r) => r.island === i)}`), SP.map((sp) => isl.map((i) => count((r) => r.species === sp && r.island === i))), MX, 1.5, 7.6, 5.3, { catAxisTitle: 'Остров: сколько пингвинов', barGapWidthPct: 60 });
  card(s, 8.7, 1.9, W - MX - 8.7, 3.9, 'Что ещё видно', 'Gentoo живут только на Biscoe.\nChinstrap — только на Dream.\nAdelie есть на всех трёх островах.', { fs: 24 });
  s.addNotes('Biscoe — 167, Dream — 124, Torgersen — 51. Вопрос: если пингвин живёт на Torgersen, какого он вида? Только Adelie. Значит, остров помогает угадать вид — это полезный признак.');

  // 9. Масса
  s = content('Самые тяжёлые — Gentoo');
  const hm = hist('body_mass_g', 2700, 300, 12);
  stacked(s, hm.labels, hm.data, MX, 1.5, 7.9, 5.3, { catAxisTitle: 'Масса, г (столбик — 300 г, подписано начало)', barGapWidthPct: 8, catAxisLabelFontSize: 14 });
  card(s, 8.9, 1.9, W - MX - 8.9, 3.9, 'Самый тяжёлый: 6300 г', 'Все пингвины тяжелее 4800 г — Gentoo.\nВ середине графика виды перемешаны.', { fs: 24 });
  s.addNotes('Спросите: можно ли по одной массе узнать вид? Тяжёлого — да, а в середине (примерно от 4000 до 4800 г) встречаются все виды. Голубая полоска в столбике «4800» — один Chinstrap ровно 4800 г. Поэтому одного признака мало.');

  // 10. Клюв
  s = content('Длинный клюв — у Gentoo и Chinstrap');
  const hb = hist('bill_length_mm', 30, 2.5, 12);
  stacked(s, hb.labels, hb.data, MX, 1.5, 7.9, 5.3, { catAxisTitle: 'Длина клюва, мм (столбик — 2.5 мм, подписано начало)', barGapWidthPct: 8, catAxisLabelFontSize: 14 });
  card(s, 8.9, 1.9, W - MX - 8.9, 3.9, 'Самый длинный: 59.6 мм', 'Это Gentoo.\nСправа рядом с Gentoo стоят и Chinstrap, а Adelie там нет.', { fs: 24 });
  s.addNotes('Клюв Adelie не длиннее 46 мм. Частая ошибка: ждут, что длинный клюв только у самых крупных Gentoo, и не замечают голубые столбики Chinstrap.');

  // 11. Тип задачи
  s = content('Тип задачи зависит от ответа');
  card(s, MX, 1.7, hw, 2.5, 'Классификация', 'Ответ — категория.\nКакой это вид? Спам или нет?', { ls: 28, fs: 26 });
  card(s, MX + hw + 0.4, 1.7, hw, 2.5, 'Регрессия', 'Ответ — число.\nСколько весит? Сколько стоит?', { ls: 28, fs: 26 });
  txt(s, 'Смотрим только на ответ, а не на признаки.', { x: MX, y: 4.85, w: CW, h: 0.6, fontSize: 28, bold: true });
  s.addNotes('Частая ошибка: «в таблице числа — значит регрессия». Нет: признаки могут быть одни и те же, решает тип ответа. Подробно: классификация — уроки 5–7, регрессия — урок 8.');

  // 12–13. Вопрос, затем ответ
  const swap = (ans) => {
    const t = content('Теперь угадываем массу, а не вид');
    if (!ans) {
      txt(t, 'Что изменится?', { x: MX, y: 1.7, w: CW, h: 0.8, fontSize: 34, bold: true, color: TEAL });
      ['Тип задачи', 'Число признаков', 'Число строк'].forEach((q, i) => { const w = (CW - 0.6) / 3; card(t, MX + i * (w + 0.3), 2.9, w, 2.2, q, '?', { ls: 20, fs: 44 }); });
      t.addNotes('Пусть класс проголосует по каждой карточке. Потом на странице урока выберите «Что модель будет угадывать» → «Масса, г» и откройте следующий слайд.');
    } else {
      [['Тип задачи', 'Стала регрессия: ответ — число'], ['Число признаков', 'Всё ещё 5: масса ушла в ответ, вид стал признаком'], ['Число строк', 'Те же 342: пингвины не изменились']].forEach(([q, a], i) => { const w = (CW - 0.6) / 3; card(t, MX + i * (w + 0.3), 1.8, w, 2.8, q, a, { ls: 20, fs: 26, paper: i === 0 }); });
      t.addNotes('Частая ошибка: ждут, что признаков станет 4 или 6, — забывают, что вид теперь тоже признак.');
    }
  };
  swap(false); swap(true);

  // 14. Игра
  s = pres.addSlide({ masterName: 'ACCENT' });
  tag(s, 'Игра · 5 минут', 0.75, true);
  s.addText('Найди ответ', { placeholder: 'title' });
  txt(s, '8 задач: цена квартиры, спам, дождь, такси…\nКакой столбец модель будет угадывать?', { x: MX, y: 3.0, w: 10.5, h: 1.4, fontSize: 30, color: BG });
  txt(s, 'На странице урока 2 → кнопка «Игра: найди ответ»', { x: MX, y: 6.2, w: 10, h: 0.45, fontSize: 20, color: BG });
  s.addNotes('В парах или всем классом на экране. После каждого ответа спрашивайте: это классификация или регрессия? Сайт покажет правильный тип.');

  // 15. Ноутбук
  s = content('Та же таблица в Python');
  table(s, ['Команда', 'Что покажет'], [['df.head()', 'Первые 5 строк'], ['df.shape', 'Размер: (344, 6) — строки и столбцы'], ['df.info()', 'Столбцы, их типы и сколько значений заполнено'], ['df.describe()', 'Минимум, максимум и среднее для чисел'],
    ['df[df["body_mass_g"] < 3500]', 'Только лёгкие пингвины — их 71']].map(([a, b]) => [{ text: a, options: { fontFace: 'Consolas', fontSize: 18 } }, b]), 1.55, [5.0, CW - 5.0], { keyCol: true, fs: 22, rowH: 0.7 });
  txt(s, 'На сайте 342 строки, а здесь 344: у двух пингвинов нет измерений. О пропусках — урок 4.', { x: MX, y: 6.1, w: CW, h: 0.5, fontSize: 18, color: MUTED });
  s.addNotes('25–40 минут. Кнопка Colab — на странице урока, раздел «Что дальше». Ячейки запускаем по порядку, Shift+Enter. Ученику нужен вход в аккаунт Google.\nСначала спросите, что покажет команда, и только потом запускайте. В последней строке таблицы — фильтр: оставить строки, где условие верно.\nЕсли увидят NaN в таблице — это пингвин без измерений.');

  // 16–17. groupby: вопрос, затем ответ
  const grp = (ans) => {
    const t = content(ans ? 'Gentoo тяжелее остальных' : 'У какого вида пингвины крупнее?');
    box(t, MX, 1.6, CW, 0.95, HEX.surface);
    txt(t, 'df.groupby("species")["body_mass_g"].mean()', { x: MX + 0.35, y: 1.6, w: CW - 0.7, h: 0.95, fontSize: 24, fontFace: 'Consolas', valign: 'middle' });
    if (!ans) {
      [['groupby("species")', 'разложить анкеты на стопки по видам'], ['["body_mass_g"]', 'взять из каждой стопки массу'], ['mean()', 'посчитать среднее']].forEach(([a, b], i) => {
        const y = 3.0 + i * 0.9;
        txt(t, a, { x: MX, y, w: 3.9, h: 0.6, fontSize: 20, fontFace: 'Consolas', color: HEX.tealText, valign: 'middle' });
        txt(t, b, { x: MX + 4.1, y, w: CW - 4.1, h: 0.6, fontSize: 24, valign: 'middle' });
      });
      t.addNotes('Сначала догадка класса, потом запуск. Удобно показать на анкетах: раскладываем бумажки на три стопки и считаем среднее в каждой.');
    } else {
      t.addChart(pres.charts.BAR, [{ name: 'Средняя масса, г', labels: SP, values: SP.map(mean) }], chartOpts({ x: MX, y: 2.8, w: CW, h: 3.9, barDir: 'bar', chartColors: [HEX.adelie, HEX.chin, HEX.gentoo], catAxisOrientation: 'maxMin',
        valAxisHidden: true, valAxisMinVal: 0, valGridLine: { style: 'none' }, showValue: true, dataLabelPosition: 'outEnd', dataLabelFormatCode: '0" г"', dataLabelColor: HEX.text, dataLabelFontSize: 20, catAxisLabelFontSize: 20, barGapWidthPct: 45, showLegend: false }));
      t.addNotes('Средняя масса: Adelie около 3701 г, Chinstrap 3733 г, Gentoo 5076 г. В ноутбуке числа с дробной частью: 3700.66, 3733.09, 5076.02.\nВторая команда в той же ячейке считает среднюю длину крыла по островам: Biscoe 209.7, Dream 193.1, Torgersen 191.2 мм. Почему Biscoe впереди? Там живут крупные Gentoo.');
    }
  };
  grp(false); grp(true);

  // 18. Ошибки
  s = content('Частые ошибки');
  table(s, ['Кажется', 'На самом деле'], [['Чем больше столбцов, тем лучше модель', 'Полезны признаки, связанные с ответом. Номер строки ничего не говорит о виде'],
    ['Ответ тоже можно дать как признак', 'Тогда модель подсмотрит ответ и ничему не научится'], ['В таблице числа — значит, регрессия', 'Смотрим на ответ: вид — категория, это классификация']], 1.6, [CW * 0.42, CW * 0.58], { fs: 22, hs: 18, rowH: 1.2 });
  s.addNotes('Открывайте по строке: прочитайте левую часть и спросите «правда или миф?», потом правую.');

  // 19. Итог
  s = pres.addSlide({ masterName: 'PAPER' });
  tag(s, 'Итог', 1.1, true);
  s.addText('Какую оценку ученик получит за контрольную?', { placeholder: 'title' });
  s.addText('Что здесь строка? Что признаки? Что ответ? Какой это тип задачи?', { placeholder: 'body' });
  s.addNotes('40–45 минут. Строка — ученик. Признаки — например, часы подготовки, часы сна, пропуски. Ответ — оценка: это число, значит регрессия. Если спросить «сдаст или не сдаст» — категория, классификация.\nПотом каждый придумывает свою задачу в том же виде.');

  // 20. Домашнее задание
  s = content('Домашнее задание');
  card(s, MX, 1.7, hw, 2.2, 'Всем', 'Глава 2 учебника, раздел «Задания»', { ls: 18, fs: 24 });
  card(s, MX + hw + 0.4, 1.7, hw, 2.2, 'Python', 'Не программировал — Py 03 «Списки» на сайте', { ls: 18, fs: 24 });
  card(s, MX, 4.2, CW, 2.2, 'Всем', 'Опиши свой датасет: класс, футбольная команда или плейлист. Напиши, что в нём строка, какие признаки, какой ответ и какой тип задачи.', { ls: 18, fs: 24, paper: true });
  s.addNotes('Светлая карточка — главное задание. Достаточно половины страницы в тетради. Пример: плейлист — строка: песня; признаки: жанр, длина, темп; ответ: понравится или нет; классификация.');

  // 21. Следующий урок
  s = pres.addSlide({ masterName: 'ACCENT' });
  tag(s, 'В следующий раз', 0.75, true);
  s.addText('Урок 3 · Корреляция', { placeholder: 'title' });
  txt(s, 'Если крыло длиннее, пингвин тяжелее? Узнаем, как признаки связаны друг с другом', { x: MX, y: 3.0, w: 10.5, h: 1.2, fontSize: 28, color: BG });
  txt(s, 'muhammadmusa1.github.io/ml-viz', { x: MX, y: 6.2, w: 6, h: 0.45, fontSize: 22, bold: true, color: BG, hyperlink: { url: 'https://muhammadmusa1.github.io/ml-viz/' } });
  s.addNotes('Следующее занятие начнём с Python-разминки к уроку 3.');

  await save(OUT);
})().catch((e) => { console.error(e); process.exit(1); });
