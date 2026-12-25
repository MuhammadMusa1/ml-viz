/* Лаборатория ML — общие функции для всех страниц.
   Подключается обычным <script src>, без модулей и сборки: так страницы открываются и с file:// (флешка в классе). */
(function () {
  'use strict';

  // ---------- Язык ----------
  // Сейчас только 'ru'. Таджикский ('tg') добавляется словарями в тех же объектах STR — разметку трогать не нужно.
  var LANGS = ['ru', 'tg'];    // таджикский — перевод из i18n/tg (tools/i18n.js)
  var LANG_NAMES = { ru: 'Рус', tg: 'Тоҷ' };

  function readLang() {
    var fromUrl = new URLSearchParams(location.search).get('lang');
    if (fromUrl && LANGS.indexOf(fromUrl) !== -1) {
      // Язык из ссылки запоминаем: иначе на следующем уроке (ссылки в шапке без ?lang) он сбросился бы
      try { localStorage.setItem('mlviz.lang', fromUrl); } catch (e) {}
      return fromUrl;
    }
    try {
      var saved = localStorage.getItem('mlviz.lang');
      if (saved && LANGS.indexOf(saved) !== -1) return saved;
    } catch (e) { /* file:// или приватный режим — просто русский */ }
    return 'ru';
  }
  var lang = readLang();

  // ---------- Режим проектора ----------
  // Класс .projector на <html>: шрифты крупнее, текст светлее (токены в style.css). Выбор запоминается в этом
  // браузере — учитель включает его один раз на компьютере у проектора. Ставим сразу, до отрисовки страницы.
  var PROJ_KEY = 'mlviz.projector';
  function isProjector() { return document.documentElement.classList.contains('projector'); }
  try { if (localStorage.getItem(PROJ_KEY) === '1') document.documentElement.classList.add('projector'); } catch (e) {}
  function setProjector(on) {
    document.documentElement.classList.toggle('projector', on);
    try { localStorage.setItem(PROJ_KEY, on ? '1' : '0'); } catch (e) {}
    document.querySelectorAll('.proj-btn').forEach(function (b) { b.setAttribute('aria-pressed', on ? 'true' : 'false'); });
    // Графики перерисовываются по resize: так они подхватят новую ширину колонки и крупный шрифт
    window.dispatchEvent(new Event('resize'));
  }

  // Встроенный Lato грузится не сразу (font-display: swap). Canvas, нарисованный до загрузки, остался бы
  // с запасным шрифтом — поэтому, когда шрифты готовы, ещё раз шлём resize и графики перерисовываются.
  if (document.fonts && document.fonts.load) {
    Promise.all([document.fonts.load('16px Lato'), document.fonts.load('bold 16px Lato')])
      .then(function (f) { if (f[0].length || f[1].length) window.dispatchEvent(new Event('resize')); })
      .catch(function () { /* шрифт не загрузился — остаётся запасной из стека */ });
  }

  // t(STR, 'key', {n: 5}) -> строка на текущем языке, с запасным русским вариантом и подстановкой {n}
  function t(dict, key, vars) {
    var s = (dict[lang] && dict[lang][key]) || (dict.ru && dict.ru[key]) || key;
    if (vars) s = s.replace(/\{(\w+)\}/g, function (_, k) { return vars[k] != null ? vars[k] : ''; });
    return s;
  }

  // Заполняет все элементы с data-i18n="key" (текст) и data-i18n-html="key" (разметка)
  function applyI18n(dict, root) {
    root = root || document;
    root.querySelectorAll('[data-i18n]').forEach(function (el) { el.textContent = t(dict, el.dataset.i18n); });
    root.querySelectorAll('[data-i18n-html]').forEach(function (el) { el.innerHTML = t(dict, el.dataset.i18nHtml); });
    // Страницы «Для профи» пока только на русском — так их и читает программа экранного доступа
    document.documentElement.lang = isProItem(currentItem()) ? 'ru' : lang;
    // Название вкладки браузера: в HTML оно русское, на другом языке берём заголовок страницы из перевода
    if (root === document && lang !== 'ru' && dict[lang] && dict[lang].title) {
      document.title = (dict[lang].title + ' · ' + t(UI, 'brand')).replace(/<[^>]+>/g, '');
    }
    if (root === document) { decorateTerms(); markColab(); fillRevisit(); }
  }

  function setLang(l) {
    try { localStorage.setItem('mlviz.lang', l); } catch (e) {}
    var u = new URL(location.href); u.searchParams.set('lang', l); location.href = u.toString();
  }

  // ---------- Шапка ----------
  var UI = {
    ru: { all: 'Все уроки', brand: 'Лаборатория <b>ML</b>', lesson: 'Урок {n}', lessonShort: 'Урок {n} ({k}/{m})',
          lessonPart: 'Урок {n} · часть {k} из {m}', prev: 'Предыдущий урок: {t}', next: 'Следующий урок: {t}', home: 'Лаборатория ML — на главную',
          mythsTitle: 'Типичные ошибки новичка', mythSeems: 'Кажется:', mythTruth: 'На самом деле:',
          howLink: 'Как это работает',
          nextTitle: 'Что дальше', nextGo: 'Дальше: {l} · {t} ›', toHome: 'На главную ›',
          doneYes: '✓ Урок пройден: игра доиграна до конца. Отметка видна на главной.',
          doneNo: 'Доиграй игру на этой странице до конца — что нужно для зачёта, написано в её итоге. Тогда урок отметится как пройденный на главной.',
          passNeed: 'Урок отметится как пройденный, когда {rule}. Сыграй ещё!',
          passNeedPage: 'Страница отметится на главной, когда {rule}. Сыграй ещё!',
          passRight: 'верных будет хотя бы {need} из {n} (сейчас {s})', passPoints: 'наберёшь хотя бы {need} из {max} очков (сейчас {s})',
          warmupNext: 'Сначала Python-разминка к уроку {n}',
          routeGo: 'Дальше по маршруту: {l} · {t} ›', routeHere: 'Кнопка «Дальше по маршруту» ведёт к следующему шагу маршрута из теста «С чего начать».',
          pyFirst: 'Не программировал? Сначала «Python с нуля» (Py 01)',
          mythStep: 'Последний вопрос: правда или миф?', mythTrue: 'Правда', mythFalse: 'Миф',
          mythOk: '<b>Верно.</b> ', mythNo: '<b>Неверно.</b> ',
          mythIsMyth: 'Это миф — так думают многие новички. На самом деле: {t}', mythIsTrue: 'Это правда. {t}',
          mythWin: 'Вопрос «правда или миф»: {r}. В счёт игры он не входит.', mythRight: 'верно', mythWrong: 'неверно',
          cardTitle: 'Карточка урока · {m} минут', cardNote: 'Откройте до урока, а не на проекторе: здесь ответы на вопросы классу.',
          cardIdea: 'Главная мысль', cardPlan: 'План урока', cardMin: 'Минуты', cardDo: 'Что делаем', cardQA: 'Вопросы классу — с ответами',
          cardPit: 'Где ученики ошибаются', cardWrap: 'Выходной вопрос', cardHome: 'Дома', cardBook: 'Глава {n} и ноутбук',
          cardRev: 'Повторить в начале урока (2–3 минуты)', cardRevNote: 'Понятия прошлых уроков, на которые опирается эта страница. Спросите класс, ответ — после тире.',
          cardRevQ: 'Что такое «{t}»?', cardRevL: 'урок {n}',
          needNet: '(нужен интернет)', nbFile: 'Файл ноутбука (.ipynb)',
          offTitle: 'Если в классе нет интернета.', offLead: 'Интерактив на этой странице работает с флешки. Для практики:',
          offJupyter: 'Скачайте ноутбук кнопкой «Файл ноутбука (.ipynb)» и откройте в Jupyter или VS Code — если на компьютерах заранее установлены Python и библиотеки (pandas, scikit-learn, matplotlib).',
          offCsv: 'Этот ноутбук скачивает таблицу пингвинов по ссылке. Положите рядом с ноутбуком файл <code>data/penguins.csv</code> с флешки и в ячейке с адресом прочитайте таблицу из файла: <code>pd.read_csv("penguins.csv")</code>.',
          offNeeds: 'Этому ноутбуку ещё нужно: {x}.',
          offNoPython: 'Если Python не установлен — разберите код вместе с классом по главе учебника (она открывается с флешки), а запуск перенесите на дом или на урок с интернетом.',
          menuOpen: 'Открыть меню', menuClose: 'Закрыть меню', menu: 'Меню', langLabel: 'Язык', warmups: 'Python-разминки', olympiads: 'Олимпиады', projExit: 'Выйти из проектора', brandPlain: 'Лаборатория ML',
          book: 'Учебник', readChapter: 'Глава {n} учебника', colab: 'Открыть ноутбук в Colab', practice: 'Практика в Colab: задания с проверкой', warmup: 'Python-разминка к уроку',
          bookLinksTitle: 'К этой главе', vizLink: 'Интерактив: {l} · {t}', copy: 'Скопировать', copied: 'Скопировано ✓',
          projector: 'Проектор', projectorTip: 'Режим проектора: всё крупнее и контрастнее', less: 'Меньше', more: 'Больше', roadmap: 'Что учить дальше: дорога в ML-инженеры ›',
          proLabel: 'П {n}', proEyebrow: 'П {n} · Для профи', proPrev: 'Предыдущая страница: {t}', proNext: 'Следующая страница: {t}',
          proDone: 'Страница пройдена: игра доиграна до конца. Отметка видна на главной.', proNotDone: 'Доиграй игру на этой странице до конца (что нужно для зачёта — в её итоге) — страница отметится на главной в разделе «Для профи».',
          proOnlyRu: 'Этот раздел пока доступен только на русском', proHome: 'К разделу «Для профи» на главной ›',
          mathLabel: 'М {n}', mathEyebrow: 'М {n} · Математика для ML', mathHome: 'К разделу «Математика для ML» на главной ›', mathHomeQuiet: 'К разделу «Математика для ML» на главной',
          mathDone: 'Страница пройдена: игра доиграна до конца. Отметка видна на главной.', mathNotDone: 'Доиграй игру на этой странице до конца (что нужно для зачёта — в её итоге) — страница отметится на главной в разделе «Математика для ML».',
          mathFor: 'Математика к уроку: {t}', forLesson: 'К уроку: {l} · {t}',
          aiPractice: 'AI-инженер: практика', ownProject: 'Свой проект после урока', ownFinal: 'Финальный проект: данные и идеи',
          mathBack: 'Вернуться к уроку: {l} · {t} ›', mathToLesson: 'К уроку: {l} · {t} ›', mathNext: 'Следующая тема: {l} · {t}',
          mathWhen: 'Страницы математики не нужно проходить подряд: открывай следующую, когда её тема встретится на уроке.', proBase: 'Основа из курса: {l} · {t}',
          pyLabel: 'Py {n}', pyEyebrow: 'Py {n} · Python с нуля', pyHome: 'К разделу «Python с нуля» на главной ›',
          pyDone: 'Страница пройдена: игра доиграна до конца. Отметка видна на главной.', pyNotDone: 'Доиграй игру на этой странице до конца (что нужно для зачёта — в её итоге) — страница отметится на главной в разделе «Python с нуля».',
          baseLabel: 'Б {n}', baseEyebrow: 'Б {n} · Основы Python', baseTest_entry: 'Входной тест', baseDeeper: 'Подробно: {l} · {t}', baseReport: 'Отчёт для учителя', baseTest_exam: 'Экзамен', baseTrack: 'Основы Python', projLabel: 'Проект {n}', projEyebrow: 'Проект {n} · Основы Python', baseHome: 'К треку «Основы Python» на главной ›',
          baseDone: 'Урок пройден: игра доиграна до конца. Отметка видна на главной.', baseNotDone: 'Доиграй игру на этой странице до конца (что нужно для зачёта — в её итоге) — урок отметится на главной в треке «Основы Python». Задачи «Напиши сам» — главная практика урока: решай их все.',
          baseProjDone: 'Проект сделан: все шаги сверены с настоящим Python. Отметка видна на главной.', baseProjNotDone: 'Проект отметится на главной, когда вывод каждого шага совпадёт с выводом настоящего Python.',
          pyFor: 'Python к уроку: {t}', pyBefore: 'Сначала Py {n} · {t}', scrollHint: '← Таблица шире экрана: листай её вбок →', nbCaution: 'В ноутбуке урока осторожно:' },
    tg: {"all":"Ҳамаи дарсҳо","brand":"Лабораторияи <b>ML</b>","lesson":"Дарси {n}","lessonShort":"Дарси {n} ({k}/{m})","lessonPart":"Дарси {n} · қисми {k} аз {m}","prev":"Дарси гузашта: {t}","next":"Дарси оянда: {t}","home":"Лабораторияи ML — ба саҳифаи асосӣ","mythsTitle":"Хатоҳои маъмули навкор","mythSeems":"Ба назар мерасад:","mythTruth":"Дар асл:","nextTitle":"Баъд чӣ?","nextGo":"Баъд: {l} · {t} ›","toHome":"Ба саҳифаи асосӣ ›","doneYes":"✓ Дарс гузашта шуд: ту бозиро то охир бозидӣ. Нишона дар саҳифаи асосӣ намоён аст.","doneNo":"Бозии ин саҳифаро то охир бозӣ кун — он гоҳ дарс дар саҳифаи асосӣ ҳамчун гузашташуда қайд мешавад.","book":"Китоби дарсӣ","readChapter":"Боби {n}-и китоби дарсӣ","colab":"Кушодани дафтар дар Colab","warmup":"Машқи гармкунии Python пеш аз дарс","bookLinksTitle":"Ба ин боб","vizLink":"Интерактив: {l} · {t}","copy":"Нусхабардорӣ","copied":"Нусхабардорӣ шуд ✓","projector":"Проектор","projectorTip":"Реҷаи проектор: ҳама калонтар ва равшантар","less":"Камтар","more":"Бештар"}
  };

  // Номер страницы в уроке: на один урок курса бывает несколько страниц (урок 17 — три).
  // Возвращает {n, k, m}: урок n, страница k из m. Считается по каталогу, руками номера не пишем.
  function lessonPart(it) {
    var same = [];
    (window.CATALOG || []).forEach(function (ph) { ph.items.forEach(function (x) { if (x.lesson === it.lesson) same.push(x.id); }); });
    return { n: it.lesson, k: same.indexOf(it.id) + 1, m: same.length };
  }
  // «Урок 5» или «Урок 17 · часть 1 из 3» (short — коротко для кнопок шапки: «Урок 17 (1/3)»)
  function lessonLabel(it, short) {
    if (isProItem(it)) return t(UI, 'proLabel', { n: pad2(it.pro) });   // раздел «Для профи»: «П 03»
    if (isMathItem(it)) return t(UI, 'mathLabel', { n: pad2(it.math) });   // раздел «Математика для ML»: «М 02»
    if (isPyItem(it)) return t(UI, 'pyLabel', { n: pad2(it.py) });   // раздел «Python с нуля»: «Py 03»
    if (isBaseItem(it)) return it.test ? t(UI, 'baseTest_' + it.test) : it.proj ? t(UI, 'projLabel', { n: it.proj }) : t(UI, 'baseLabel', { n: pad2(it.base) });   // трек «Основы Python»: «Б 03»
    var p = lessonPart(it);
    return p.m > 1 ? t(UI, short ? 'lessonShort' : 'lessonPart', p) : t(UI, 'lesson', p);
  }

  // Соседние готовые уроки по каталогу (если catalog.js подключён) — учителю удобно листать на проекторе
  // id страницы урока из адреса. Ищем именно папку /viz/<id>/: на GitHub Pages сайт лежит в /ml-viz/,
  // и «viz/» встречается раньше нужного места (то же на флешке, если папка называется ml-viz)
  // Страница раздела «Для профи»: у неё есть номер pro (0, 1, 2…). Проверяем именно наличие поля, потому что П 00 — это pro: 0
  function isProItem(it) { return !!it && it.pro != null && it.pro !== false; }
  // Страница раздела «Математика для ML» (math: 1, 2, 3…) — школьная математика к урокам курса
  function isMathItem(it) { return !!it && it.math != null && it.math !== false; }
  // Раздел страницы: основной курс, «Для профи» или «Математика». Листание, прогресс и бирки — внутри раздела
  // Страница раздела «Python с нуля» (py: 1, 2, 3…) — основы Python для тех, кто ни разу не программировал
  function isPyItem(it) { return !!it && it.py != null && it.py !== false; }
  // Отдельный раздел, а не урок курса: «Для профи», «Математика», «Python с нуля»
  // Трек «Основы Python» (base: 1, 2, 3…) — глубокая база Python до курса ML: циклы, функции, коллекции, решение задач (PYTRACK.md)
  function isBaseItem(it) { return !!it && it.base != null && it.base !== false; }
  function isExtraItem(it) { return isProItem(it) || isMathItem(it) || isPyItem(it) || isBaseItem(it); }
  function sectionOf(it) { return isProItem(it) ? 'pro' : isMathItem(it) ? 'math' : isPyItem(it) ? 'py' : isBaseItem(it) ? 'base' : 'main'; }
  function pageId() {
    var m = location.pathname.match(/\/viz\/([^\/]+)\//);
    return m ? m[1] : null;
  }
  function readyItems() {
    var ready = [];
    (window.CATALOG || []).forEach(function (ph) { ph.items.forEach(function (it) { if (it.status === 'ready') ready.push(it); }); });
    return ready;
  }
  // Листаем только внутри своего раздела: основной курс (24 урока) отдельно, «Для профи» отдельно.
  // Так Demo Day по-прежнему ведёт на «Дорогу в ML-инженеры», а П8 — не в урок 1.
  function sectionItems(id) {
    var all = readyItems(), cur = null;
    all.forEach(function (it) { if (it.id === id) cur = it; });
    var sec = sectionOf(cur);
    return all.filter(function (it) { return sectionOf(it) === sec; });
  }
  function currentItem() {
    var id = pageId(), cur = null;
    readyItems().forEach(function (it) { if (it.id === id) cur = it; });
    return cur;
  }
  function tx(o) { return (o && (o[lang] || o.ru)) || ''; }
  // Фаза урока без номера: «Фаза 2 · Классические алгоритмы» → «Классические алгоритмы»
  function phaseName(it) {
    var name = '';
    (window.CATALOG || []).forEach(function (ph) { if (ph.items.indexOf(it) !== -1) name = tx(ph.phase); });
    return name.split(' · ').slice(1).join(' · ');
  }
  // Данные в атрибут title="…": кавычка в названии урока иначе обрежет атрибут
  function attr(s) { return String(s).replace(/&/g, '&amp;').replace(/"/g, '&quot;').replace(/</g, '&lt;'); }

  // ---------- Прогресс ученика ----------
  // Урок «пройден», когда ученик доиграл игру страницы до конца. Хранится только в этом браузере (localStorage);
  // в приватном режиме или с запретом хранения просто ничего не отмечается — страница работает как обычно.
  var DONE_KEY = 'mlviz.done';
  function doneList() {
    try { var v = JSON.parse(localStorage.getItem(DONE_KEY) || '[]'); return Array.isArray(v) ? v : []; }
    catch (e) { return []; }
  }
  // На проекторе играет учитель для всего класса — это показ, а не прохождение (REVIEW3 C11): не отмечаем
  function markDone(id) {
    if (!id || isProjector()) return;
    var d = doneList();
    if (d.indexOf(id) === -1) { d.push(id); try { localStorage.setItem(DONE_KEY, JSON.stringify(d)); } catch (e) {} count('done/' + id, true); }
    updateDoneNote();
  }
  function resetDone() { try { localStorage.removeItem(DONE_KEY); } catch (e) {} }

  // ---------- Счётчик посещений (GoatCounter) ----------
  // Только на опубликованном сайте (github.io): с флешки (file://) и с localhost запросов нет — офлайн ничего не ломается.
  // Без чужого JavaScript и cookies: одна невидимая картинка с адресом страницы. Имён, ответов и прогресса ученика не шлём.
  // Пустое имя — счётчик выключен.
  var STATS = 'mlviz';   // имя сайта на goatcounter.com: https://<STATS>.goatcounter.com
  function statsOn() {
    if (!STATS || !/\.github\.io$/.test(location.hostname)) return false;
    return navigator.doNotTrack !== '1' && window.doNotTrack !== '1';   // запрет на отслеживание уважаем
  }
  // path — адрес страницы или событие ('done/knn' — урок пройден); event — это событие, а не посещение
  function count(path, event) {
    if (!statsOn()) return;
    var q = 'p=' + encodeURIComponent(path) + (event ? '&e=true' : '&t=' + encodeURIComponent(document.title)) +
      (!event && document.referrer ? '&r=' + encodeURIComponent(document.referrer) : '') + '&rnd=' + Math.random().toString(36).slice(2);
    new Image().src = 'https://' + STATS + '.goatcounter.com/count?' + q;
  }
  // Адрес без имени репозитория (/ml-viz/viz/knn/ → /viz/knn/). Из ?… оставляем только ?lesson=N — по нему различаются
  // разминки; ?from=knn и прочее одну страницу на несколько строк статистики не дробят
  if (statsOn()) {
    var les = location.search.match(/[?&]lesson=(\d+)/);
    count(location.pathname.replace(/^\/ml-viz/, '') + (les ? '?lesson=' + les[1] : ''));
  }
  // Общий компьютер в классе (C11): всё, что оставил ученик, — отметки, маршрут из теста, питч, README, чек-лист,
  // дорога, последняя разминка. Язык и режим проектора — настройки класса, их не трогаем
  var KEEP_KEYS = ['mlviz.lang', PROJ_KEY];
  function studentKeys() {
    var out = [];
    try {
      for (var i = 0; i < localStorage.length; i++) {
        var k = localStorage.key(i);
        if (k && k.indexOf('mlviz.') === 0 && KEEP_KEYS.indexOf(k) === -1) out.push(k);
      }
    } catch (e) {}
    return out;
  }
  function resetAll() { studentKeys().forEach(function (k) { try { localStorage.removeItem(k); } catch (e) {} }); }
  function updateDoneNote() {
    var n = document.getElementById('doneNote'), id = pageId();
    var sec = sectionOf(currentItem()), yes = doneList().indexOf(id) !== -1;
    var proj = currentItem() && currentItem().proj ? 'Proj' : '';   // проект трека «Основы Python» засчитывается по шагам, а не по игре
    if (n && id) n.textContent = t(UI, sec === 'main' ? (yes ? 'doneYes' : 'doneNo') : sec + proj + (yes ? 'Done' : 'NotDone'));
  }

  // ---------- Значки ----------
  // Линейные значки (как lucide): одна толщина, цвет текста. Эмодзи в интерфейсе не используем:
  // на старых Windows они чёрно-белые или квадратики, и каждый «кричит» своим цветом.
  var ICONS = {
    book: '<path d="M12 7v14"/><path d="M3 18a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1h5a4 4 0 0 1 4 4 4 4 0 0 1 4-4h5a1 1 0 0 1 1 1v13a1 1 0 0 1-1 1h-6a3 3 0 0 0-3 3 3 3 0 0 0-3-3z"/>',
    code: '<path d="m16 18 6-6-6-6"/><path d="m8 6-6 6 6 6"/>',
    external: '<path d="M15 3h6v6"/><path d="M10 14 21 3"/><path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/>',
    flask: '<path d="M10 2v7.5L4.5 19A2 2 0 0 0 6.2 22h11.6a2 2 0 0 0 1.7-3L14 9.5V2"/><path d="M8.5 2h7"/><path d="M7 16h10"/>',
    arrow: '<path d="M5 12h14"/><path d="m12 5 7 7-7 7"/>',
    back: '<path d="M19 12H5"/><path d="m11 6-6 6 6 6"/>',
    retry: '<path d="M20 11a8 8 0 1 0-2.3 5.7"/><path d="M20 5v6h-6"/>',
    monitor: '<rect width="20" height="14" x="2" y="3" rx="2"/><path d="M8 21h8"/><path d="M12 17v4"/>',
    menu: '<path d="M4 7h16"/><path d="M4 12h16"/><path d="M4 17h16"/>',
    close: '<path d="M6 6l12 12"/><path d="M18 6 6 18"/>',
    chevron: '<path d="m9 6 6 6-6 6"/>',
    check: '<path d="M5 12.5 9.5 17 19 7"/>',
    clock: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    globe: '<circle cx="12" cy="12" r="9"/><path d="M3 12h18"/><path d="M12 3a14 14 0 0 1 0 18a14 14 0 0 1 0-18"/>',
    home: '<path d="M3 11 12 4l9 7"/><path d="M5 10v10h14V10"/>',
    map: '<path d="M14.1 5.9 9 3.3a2 2 0 0 0-1.8 0L3.6 5.1A1 1 0 0 0 3 6v13.4a1 1 0 0 0 1.4.9l3.7-1.9a2 2 0 0 1 1.8 0l5.1 2.6a2 2 0 0 0 1.8 0l3.6-1.8a1 1 0 0 0 .6-.9V4.9a1 1 0 0 0-1.4-.9l-3.7 1.9a2 2 0 0 1-1.8 0z"/><path d="M15 5.8v15"/><path d="M9 3.2v15"/>'
  };
  function icon(name) { return '<svg class="ic" viewBox="0 0 24 24" aria-hidden="true">' + ICONS[name] + '</svg>'; }

  // ---------- Учебник и Colab ----------
  // Глава N книги «Машинное обучение для начинающих» = урок N курса; ноутбук главы — notebooks/chNN.ipynb.
  function pad2(n) { return (n < 10 ? '0' : '') + n; }
  function chapterUrl(root, n) { return root + 'book/ml/ch' + pad2(n) + '.html'; }
  // Python-разминка к уроку (warmup/index.html) — для уроков из списка COURSE.warmup
  function hasWarmup(n) { return !!(window.COURSE && window.COURSE.warmup && window.COURSE.warmup.indexOf(n) !== -1); }
  function colabUrl(n) { return window.COURSE && window.COURSE.colab ? window.COURSE.colab + 'ch' + pad2(n) + '.ipynb' : ''; }

  // На странице главы: какие интерактивы к ней есть и кнопка Colab
  function renderBook() {
    var main = document.querySelector('main[data-chapter]'), box = document.getElementById('bookLinks');
    if (main && box && main.dataset.book === 'ml') {
      var n = +main.dataset.chapter, links = [];
      readyItems().forEach(function (it) {
        if (it.lesson === n) links.push('<a class="btn" href="../../viz/' + it.id + '/index.html">' + icon('flask') + t(UI, 'vizLink', { l: lessonLabel(it), t: tx(it.title) }) + '</a>');
      });
      var c = colabUrl(n);
      if (c) links.push('<a class="btn" href="' + c + '" target="_blank" rel="noopener">' + icon('external') + t(UI, 'colab') + ' ' + t(UI, 'needNet') + '</a>' + notebookFile('../../', n));
      if (links.length) box.innerHTML = '<div class="book-links"><span class="sub">' + t(UI, 'bookLinksTitle') + '</span><div class="row">' + links.join('') + '</div></div>';
    }
    // Кнопка «Скопировать» у каждого блока кода: код из книги вставляют в Colab
    document.querySelectorAll('.book-text pre').forEach(function (pre) {
      var b = document.createElement('button');
      b.type = 'button'; b.className = 'copy-code'; b.textContent = t(UI, 'copy');
      b.addEventListener('click', function () {
        var code = pre.querySelector('code').textContent;
        var done = function () { b.textContent = t(UI, 'copied'); setTimeout(function () { b.textContent = t(UI, 'copy'); }, 1500); };
        if (navigator.clipboard && window.isSecureContext) navigator.clipboard.writeText(code).then(done, function () {});
        else {   // file:// — буфер обмена через выделение текста
          var r = document.createRange(); r.selectNodeContents(pre.querySelector('code'));
          var sel = window.getSelection(); sel.removeAllRanges(); sel.addRange(r);
          try { document.execCommand('copy'); done(); } catch (e) {}
          sel.removeAllRanges();
        }
      });
      pre.appendChild(b);
    });
  }

  // ---------- «Типичные ошибки новичка» и «Что дальше» ----------
  // Тексты лежат в catalog.js (myths, bridge), а не в каждой странице: так их удобно писать и переводить одним списком.
  // Ошибки встают перед «Для любопытных», «Что дальше» — в самый конец страницы.
  // Полоса проектора: бирка (урок, задание) и строка рядом. Без бирки — просто «Лаборатория ML»
  function setBar(tag, text) {
    var tg = document.getElementById('pbarTag'), tt = document.getElementById('pbarText');
    if (!tg) return;
    tg.hidden = !tag; tg.textContent = tag || '';
    tt.textContent = text != null ? text : t(UI, 'brandPlain');
    tt.classList.toggle('plain', !tag);
  }
  function renderLessonExtras(root) {
    var id = pageId(), main = document.querySelector('main');
    if (!id || !main) return;
    var ready = sectionItems(id), i = ready.map(function (it) { return it.id; }).indexOf(id);
    if (i === -1) return;
    var it = ready[i], next = ready[i + 1];
    // «Урок 5 · Классические алгоритмы» — из каталога, чтобы номер и фаза не расходились со страницами
    var eb = main.querySelector('.eyebrow');
    var lbl = isProItem(it) ? t(UI, 'proEyebrow', { n: pad2(it.pro) }) : isMathItem(it) ? t(UI, 'mathEyebrow', { n: pad2(it.math) }) : isPyItem(it) ? t(UI, 'pyEyebrow', { n: pad2(it.py) }) : isBaseItem(it) ? (it.test ? t(UI, 'baseTest_' + it.test) + ' · ' + t(UI, 'baseTrack') : it.proj ? t(UI, 'projEyebrow', { n: it.proj }) : t(UI, 'baseEyebrow', { n: pad2(it.base) })) : lessonLabel(it) + ' · ' + phaseName(it);
    setBar(lbl, tx(it.title));
    if (eb) eb.textContent = lbl;
    // Перевода мифов может не быть (пары из undefined) — тогда показываем русские
    var myths = it.myths && it.myths[lang] && it.myths[lang][0] && it.myths[lang][0][0] ? it.myths[lang] : it.myths && it.myths.ru;
    if (myths && myths.length) {
      var sec = document.createElement('section');
      sec.className = 'section myths';
      var k = function (key) { return t(UI, key).replace(/:\s*$/, ''); };
      sec.innerHTML = '<h2>' + t(UI, 'mythsTitle') + '</h2><div class="myth-list">' + myths.map(function (m) {
        return '<div class="myth"><div class="seems"><span class="k">' + k('mythSeems') + '</span>' + m[0] + '</div>' +
          '<div class="really"><span class="k">' + k('mythTruth') + '</span>' + m[1] + '</div></div>';
      }).join('') + '</div>';
      var firstDetails = main.querySelector(':scope > details');
      main.insertBefore(sec, firstDetails || null);
    }
    // Маршрут из теста «С чего начать» важнее обычного порядка: со страницы маршрута — к следующему его шагу (REVIEW5 S1)
    var rs = routeStep(it);
    var br = document.createElement('section'), back = rs || (isMathItem(it) ? mathBack(it) : pyToLesson(it));
    br.className = 'section bridge';
    br.innerHTML = '<h2>' + t(UI, 'nextTitle') + '</h2>' +
      (it.bridge ? '<p>' + tx(it.bridge) + '</p>' : '') +
      (isMathItem(it) && !rs ? '<p class="note">' + t(UI, 'mathWhen') + '</p>' : '') +
      (rs ? '<p class="note">' + t(UI, 'routeHere') + '</p>' : '') +
      // Главная кнопка — первой, тихие за ней (REVIEW5 X4): на телефоне ряд переносится, и главная не должна оказаться в самом низу
      '<div class="row next-row">' + (back
        ? '<a class="btn primary" href="' + root + 'viz/' + back.it.id + '/index.html">' + t(UI, back.key, { l: lessonLabel(back.it), t: tx(back.it.title) }) + '</a>'
        : next
        ? '<a class="btn primary" href="' + root + 'viz/' + next.id + '/index.html">' + t(UI, 'nextGo', { l: lessonLabel(next), t: tx(next.title) }) + '</a>'
        : isProItem(it)
          ? '<a class="btn primary" href="' + root + 'index.html#pro">' + t(UI, 'proHome') + '</a>'
          : isMathItem(it)
          ? '<a class="btn primary" href="' + root + 'index.html#math">' + t(UI, 'mathHome') + '</a>'
          : isPyItem(it)
          ? '<a class="btn primary" href="' + root + 'index.html#python">' + t(UI, 'pyHome') + '</a>'
          : isBaseItem(it)
          ? '<a class="btn primary" href="' + root + 'index.html#base">' + t(UI, 'baseHome') + '</a>'
          : '<a class="btn primary" href="' + root + 'roadmap/index.html">' + icon('map') + t(UI, 'roadmap') + '</a>') +
      '<div class="row">' +
        // После Demo Day и последней страницы «Для профи» — ветка практики (ai/index.html, AITRACK.md)
        (!next && !back && (isProItem(it) || it.lesson >= 1) ? '<a class="btn" href="' + root + 'ai/index.html">' + icon('code') + t(UI, 'aiPractice') + '</a>' : '') +
        // Урок 0 без маршрута: тому, кто не программировал, сначала «Python с нуля», а не разминка с if (REVIEW5 S1)
        (it.lesson === 0 && !rs && byId('py-print') ? '<a class="btn" href="' + root + 'viz/py-print/index.html">' + icon('code') + t(UI, 'pyFirst') + '</a>' : '') +
        // Страница «Python с нуля», которая впервые нужна на следующем уроке, — перед его разминкой:
        // разминка 9 спрашивает про словари, а Py 07 до неё нигде не предлагался (REVIEW5 S4)
        (!isExtraItem(it) && it.lesson >= 1 && next && next.lesson !== it.lesson ? pyBefore(next.lesson, root) : '') +
        // Разминка идёт перед уроком (REVIEW4 N1): у кнопки «Дальше» — разминка следующего урока, а не этого
        (!isExtraItem(it) && next && next.lesson !== it.lesson && hasWarmup(next.lesson)
          ? '<a class="btn" href="' + root + 'warmup/index.html?lesson=' + next.lesson + '">' + icon('code') + t(UI, 'warmupNext', { n: next.lesson }) + '</a>' : '') +
        // Главы учебника и ноутбуки Colab — к урокам 1–24; у урока 0 (подготовка) их нет
        (it.lesson >= 1 ? '<a class="btn" href="' + chapterUrl(root, it.lesson) + '">' + icon('book') + t(UI, 'readChapter', { n: it.lesson }) + '</a>' : '') +
        practiceLink(it) +
        (it.lesson >= 1 && colabUrl(it.lesson) ? '<a class="btn" href="' + colabUrl(it.lesson) + '" target="_blank" rel="noopener">' + icon('external') + t(UI, 'colab') + ' ' + t(UI, 'needNet') + '</a>' + notebookFile(root, it.lesson) : '') +
        // Свой проект после урока (projects/index.html): список уроков — COURSE.projects в catalog.js
        (!isExtraItem(it) && window.COURSE && (window.COURSE.projects || []).indexOf(it.lesson) !== -1 && lessonPart(it).k === 1
          ? '<a class="btn" href="' + root + 'projects/index.html#after-' + it.lesson + '">' + icon('flask') + t(UI, 'ownProject') + '</a>' : '') +
        (!isExtraItem(it) && window.COURSE && window.COURSE.finalProject === it.lesson && lessonPart(it).k === 1
          ? '<a class="btn" href="' + root + 'projects/index.html#final">' + icon('flask') + t(UI, 'ownFinal') + '</a>' : '') +
        mathLinks(it, root, back ? back.it.lesson : null) +
        // На странице математики следующая тема — тихая кнопка, главная — назад к уроку
        (back ? (next ? '<a class="btn" href="' + root + 'viz/' + next.id + '/index.html">' + t(UI, 'mathNext', { l: lessonLabel(next), t: tx(next.title) }) + '</a>'
                      : '<a class="btn" href="' + root + 'index.html#math">' + t(UI, 'mathHomeQuiet') + '</a>') : '') +
      '</div>' + nbCaution(it) + '</div>' +
      '<p class="note" id="doneNote"></p>';
    main.appendChild(br);
    updateDoneNote();
    lessonCard(main, it);
    var cl = document.getElementById('colabLink');
    if (cl && it.lesson >= 1 && colabUrl(it.lesson)) {
      cl.href = colabUrl(it.lesson); cl.hidden = false;
      markColab();
      cl.insertAdjacentHTML('afterend', notebookFile(root, it.lesson));
      // Класс без интернета: что делать с практикой (общий план + особенности ноутбука этого урока)
      var td = cl.closest('details');
      if (td) td.insertAdjacentHTML('beforeend', offlinePlan(it.lesson));
    }
  }
  // Карточка урока на 45 минут (поле card в catalog.js) — сверху блока «Для учителя»:
  // (у страниц «Математики» карточка короче: поле min, по умолчанию 45 минут)
  // главная мысль, план по минутам, вопросы классу с ответами, типичные ошибки, выходной вопрос и задание домой
  function lessonCard(main, it) {
    var c = it.card && (it.card[lang] || it.card.ru);
    var sum = main.querySelector('details.box summary[data-i18n="teacherTitle"]');
    if (!c || !sum || main.querySelector('.lesson-card')) return;
    var html = '<div class="lesson-card"><h3>' + t(UI, 'cardTitle', { m: c.min || 45 }) + '</h3><p class="note">' + t(UI, 'cardNote') + '</p>' +
      '<p><b>' + t(UI, 'cardIdea') + ':</b> ' + c.idea + '</p>' +
      '<p class="sub">' + t(UI, 'cardPlan') + '</p><div class="tbl-wrap"><table class="ptab"><thead><tr><th class="n">' + t(UI, 'cardMin') + '</th><th>' + t(UI, 'cardDo') + '</th></tr></thead><tbody>' +
        c.plan.map(function (p) { return '<tr><td class="n">' + p[0] + '</td><td>' + p[1] + '</td></tr>'; }).join('') + '</tbody></table></div>' +
      '<div class="card-rev"></div>' +   // заполняет fillRevisit, когда страница вставила свои тексты
      '<p class="sub">' + t(UI, 'cardQA') + '</p><ol class="card-qa">' +
        c.qa.map(function (q) { return '<li><b>' + q[0] + '</b><br>' + q[1] + '</li>'; }).join('') + '</ol>' +
      '<p class="sub">' + t(UI, 'cardPit') + '</p><ul>' + c.pitfalls.map(function (x) { return '<li>' + x + '</li>'; }).join('') + '</ul>' +
      '<p><b>' + t(UI, 'cardWrap') + ':</b> ' + c.wrap + '</p>' +
      '<p><b>' + t(UI, 'cardHome') + ':</b> ' + c.home + '</p>' +
      (it.nb ? '<p><b>' + t(UI, 'cardBook', { n: it.lesson }) + ':</b> ' + tx(it.nb) + '</p>' : '') + '</div>';
    sum.insertAdjacentHTML('afterend', html);
    fillRevisit();
  }
  // «Повторить в начале урока»: понятия, которые страница называет, а ввели их минимум два урока назад
  // (карта понятий window.CONCEPTS в catalog.js; самые основы урока 0–1 не повторяем — они на каждом уроке).
  // Вопрос — «Что такое …?», ответ — определение из словаря. Самые давние — первыми, не больше трёх
  function fillRevisit() {
    var box = document.querySelector('.lesson-card .card-rev'), it = currentItem();
    if (box && it) box.innerHTML = revisit(document.querySelector('main'), it);
  }
  function revisit(main, it) {
    var C = window.CONCEPTS, G = window.GLOSSARY;
    if (!C || !G || !C[it.id]) return '';
    var at = {};
    (window.CATALOG || []).forEach(function (ph) { ph.items.forEach(function (x) {
      if (C[x.id]) C[x.id].intro.forEach(function (cid) { at[cid] = x.lesson; });
    }); });
    var text = '';
    main.querySelectorAll('.analogy-box, .section, details.box').forEach(function (r) {
      if (!r.querySelector('summary[data-i18n="teacherTitle"]')) text += ' ' + r.textContent;
    });
    var seen = {}, out = [];
    G.forEach(function (g) {
      var cid = g.id, n = at[cid];
      if (!cid || g.pro || seen[cid] || n == null || n < 2 || n > it.lesson - 2 || C[it.id].intro.indexOf(cid) !== -1) return;
      var stem = lang === 'ru' ? g.re : g['re_' + lang];
      if (!stem || !new RegExp('(^|[^\\p{L}\\p{N}_])(' + stem + ')(?![\\p{L}\\p{N}_])', 'iu').test(text)) return;
      seen[cid] = 1; out.push({ g: g, n: n });
    });
    out.sort(function (a, b) { return a.n - b.n; });
    out = out.slice(0, 3);
    if (!out.length) return '';
    return '<p class="sub">' + t(UI, 'cardRev') + '</p><p class="note">' + t(UI, 'cardRevNote') + '</p><ul>' + out.map(function (o) {
      return '<li><b>' + t(UI, 'cardRevQ', { t: tx(o.g.term) }) + '</b> (' + t(UI, 'cardRevL', { n: o.n }) + ') — ' + tx(o.g.def) + '</li>';
    }).join('') + '</ul>';
  }
  // Кнопка Colab в «Для учителя»: страница ставит её текст из своего STR, пометку дописываем после этого
  function markColab() {
    var cl = document.getElementById('colabLink'), m = t(UI, 'needNet');
    if (cl && !cl.hidden && cl.textContent.indexOf(m) === -1) cl.textContent += ' ' + m;
  }
  // Практическая работа урока (notebooks/prNN.ipynb): список уроков — COURSE.practice в catalog.js
  function practiceLink(it) {
    var c = window.COURSE || {};
    if (isExtraItem(it) || !c.colab || (c.practice || []).indexOf(it.lesson) === -1 || lessonPart(it).k !== 1) return '';
    return '<a class="btn" href="' + c.colab + 'pr' + pad2(it.lesson) + '.ipynb" target="_blank" rel="noopener">' + icon('external') + t(UI, 'practice') + ' ' + t(UI, 'needNet') + '</a>';
  }
  // Ноутбук лежит на флешке рядом с сайтом: notebooks/chNN.ipynb
  // Что в ноутбуке урока сломается или научит нечестному (COURSE.nbCaution в catalog.js) — ученику, а не только «Для учителя»
  function nbCaution(it) {
    var c = window.COURSE && window.COURSE.nbCaution, x = c && !isExtraItem(it) && it.lesson >= 1 && lessonPart(it).k === 1 ? c[it.lesson] : '';
    return x ? '<p class="note nb-caution"><b>' + t(UI, 'nbCaution') + '</b> ' + x + '</p>' : '';
  }
  function notebookFile(root, n) {
    return '<a class="btn" href="' + root + 'notebooks/ch' + pad2(n) + '.ipynb" download>' + icon('code') + t(UI, 'nbFile') + '</a>';
  }
  function offlinePlan(n) {
    var o = (window.COURSE && window.COURSE.offline) || {}, extra = '';
    if (o.csv && o.csv.indexOf(n) !== -1) extra += '<li>' + t(UI, 'offCsv') + '</li>';
    if (o.needs && o.needs[n]) extra += '<li>' + t(UI, 'offNeeds', { x: o.needs[n] }) + '</li>';
    if (o.tips && o.tips[n]) extra += '<li>' + o.tips[n] + '</li>';
    return '<div class="offline-plan"><p><b>' + t(UI, 'offTitle') + '</b> ' + t(UI, 'offLead') + '</p><ul>' +
      '<li>' + t(UI, 'offJupyter') + '</li>' + extra + '<li>' + t(UI, 'offNoPython') + '</li></ul></div>';
  }

  // ---------- Словарь терминов ----------
  // Первое упоминание термина на странице (в аналогии и текстовых разделах) становится кнопкой с подсказкой.
  // Кнопка, а не наведение мышью: на телефоне и проекторе наведения нет.
  var termPop = null, termBtn = null;
  function closeTerm(focusBack) {
    if (!termPop || termPop.hidden) return;
    termPop.hidden = true;
    if (termBtn) { termBtn.setAttribute('aria-expanded', 'false'); termBtn.removeAttribute('aria-describedby'); if (focusBack) termBtn.focus(); }
    termBtn = null;
  }
  function openTerm(btn) {
    var g = window.GLOSSARY[+btn.dataset.g];
    if (!termPop) {
      termPop = document.createElement('div');
      termPop.className = 'term-pop'; termPop.id = 'termPop'; termPop.setAttribute('role', 'tooltip'); termPop.hidden = true;
      document.body.appendChild(termPop);
    }
    closeTerm(false);
    termPop.innerHTML = '<b>' + tx(g.term) + '</b><br>' + tx(g.def);
    termPop.hidden = false;
    var r = btn.getBoundingClientRect(), w = termPop.offsetWidth;
    termPop.style.left = Math.max(8, Math.min(window.innerWidth - w - 8, r.left)) + window.scrollX + 'px';
    termPop.style.top = r.bottom + window.scrollY + 6 + 'px';
    termBtn = btn; btn.setAttribute('aria-expanded', 'true'); btn.setAttribute('aria-describedby', 'termPop');
  }
  function decorateTerms() {
    var G = window.GLOSSARY;
    if (!G || document.body.hasAttribute('data-terms')) return;
    document.body.setAttribute('data-terms', '');
    // «Для учителя» ученик не открывает: первое упоминание там «съедало» подсказку в тексте для ученика (REVIEW4 M8)
    function forTeacher(e) { return e.tagName === 'DETAILS' && (e.classList.contains('teacher') || !!e.querySelector(':scope > summary[data-i18n="teacherTitle"]')); }
    var roots = [].filter.call(document.querySelectorAll('main .analogy-box, main .section, main details.box'), function (r) { return !forTeacher(r); });
    var SKIP = /^(CODE|A|BUTTON|H1|H2|H3|SUMMARY|SCRIPT|STYLE)$/;
    function skipped(node, root) {
      for (var e = node.parentElement; e && e !== root; e = e.parentElement) if (SKIP.test(e.tagName) || forTeacher(e)) return true;
      return false;
    }
    G.forEach(function (g, gi) {
      // Границы слова для кириллицы: \b в JS понимает только латиницу
      // На другом языке — своя основа слова (re_tg из перевода каталога); нет её — термин на этом языке не ищем
      // Термины раздела «Для профи» — только на его страницах. Там текст пока всегда русский,
      // поэтому и основу слова берём русскую при любом языке
      var proPage = isProItem(currentItem());
      if (g.pro && !proPage) return;
      // nopro — простое определение для уроков; в разделе «Для профи» у того же слова свой, более строгий термин
      if (g.nopro && proPage) return;
      var stem = lang === 'ru' || proPage ? g.re : g['re_' + lang];
      if (!stem) return;
      var re = new RegExp('(^|[^\\p{L}\\p{N}_])(' + stem + ')(?![\\p{L}\\p{N}_])', 'iu');
      for (var k = 0; k < roots.length; k++) {
        var w = document.createTreeWalker(roots[k], NodeFilter.SHOW_TEXT), node, m;
        while ((node = w.nextNode())) {
          if (skipped(node, roots[k]) || !(m = re.exec(node.data))) continue;
          var word = node.splitText(m.index + m[1].length);
          word.splitText(m[2].length);
          var b = document.createElement('button');
          b.type = 'button'; b.className = 'term'; b.dataset.g = gi; b.setAttribute('aria-expanded', 'false');
          b.textContent = word.data;
          word.parentNode.replaceChild(b, word);
          return;
        }
      }
    });
    document.addEventListener('click', function (e) {
      var b = e.target.closest && e.target.closest('button.term');
      if (b) { if (b === termBtn) closeTerm(false); else openTerm(b); return; }
      if (termPop && !termPop.contains(e.target)) closeTerm(false);
    });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape') closeTerm(true); });
    window.addEventListener('resize', function () { closeTerm(false); });
  }

  // Связь уроков и математики: на уроке — кнопки «Математика к уроку», на странице математики — «К уроку N».
    // Берётся из каталога (поле forLessons у страниц математики), страницы уроков не правим.
  // На П-страницах то же поле даёт «Основа из курса: Урок N» — с чего начать, если тема новая
  function mathLinks(it, root, skip) {
    // То же для «Python с нуля»: на уроке — «Python к уроку», на странице раздела — «К уроку N»
    // skip — урок, к которому уже ведёт главная кнопка (на странице математики), второй раз его не ставим
    var out = '', helper = isMathItem(it) || isPyItem(it) || isProItem(it);
    readyItems().forEach(function (x) {
      if (helper && x.lesson != null && x.lesson !== skip && !isExtraItem(x) && (it.forLessons || []).indexOf(x.lesson) !== -1 && isLessonTarget(it, x))
        out += '<a class="btn" href="' + root + 'viz/' + x.id + '/index.html">' + icon('arrow') + t(UI, isProItem(it) ? 'proBase' : 'forLesson', { l: lessonLabel(x), t: tx(x.title) }) + '</a>';
      // ?from= — с какого урока пришли: с file:// браузер не передаёт referrer, а «Вернуться к уроку» без него не работает
      if (!isExtraItem(it) && (isMathItem(x) || isPyItem(x)) && (x.forLessons || []).indexOf(it.lesson) !== -1)
        out += '<a class="btn" href="' + root + 'viz/' + x.id + '/index.html' + (isMathItem(x) ? '?from=' + it.id : '') + '">' + icon(isPyItem(x) ? 'code' : 'flask') + t(UI, isPyItem(x) ? 'pyFor' : 'mathFor', { t: tx(x.title) }) + '</a>';
    });
    // Py 01–05 — короткий мостик; глубже та же тема — в треке «Основы Python» (поле deeper в catalog.js)
    (it.deeper || []).forEach(function (id) {
      var x = byId(id);
      if (x) out += '<a class="btn" href="' + root + 'viz/' + x.id + '/index.html">' + icon('book') + t(UI, 'baseDeeper', { l: lessonLabel(x), t: tx(x.title) }) + '</a>';
    });
    // Экзамен и последний проект трека — отчёт для учителя (report/): что пройдено, что сверено, где ошибки
    if (isBaseItem(it) && (it.test === 'exam' || it.proj === 5))
      out += '<a class="btn" href="' + root + 'report/index.html">' + icon('book') + t(UI, 'baseReport') + '</a>';
    return out;
  }
  // Какую страницу урока x показывать со страницы-помощника it: по умолчанию первую часть урока,
  // а поле forPages (catalog.js) выбирает нужную часть: М 05 — «Как учится сеть», а не «Нейрон» (REVIEW4 N4)
  function isLessonTarget(it, x) {
    var fp = it.forPages || [], same = readyItems().filter(function (y) { return y.lesson === x.lesson && fp.indexOf(y.id) !== -1; });
    return same.length ? fp.indexOf(x.id) !== -1 : lessonPart(x).k === 1;
  }
  // Математика — «открывай, когда понадобится» (REVIEW3 E13): главная кнопка ведёт обратно к уроку.
  // Если пришли со страницы урока из forLessons — к ней («Вернуться»), иначе к первому уроку из forLessons
  function mathBack(it) {
    var fl = it.forLessons || [], from = null, first = null;
    var q = /[?&]from=([\w-]+)/.exec(location.search), m = /\/viz\/([^\/?#]+)\//.exec(document.referrer || '');
    var src = q ? q[1] : m ? m[1] : null;
    readyItems().forEach(function (x) {
      if (x.lesson == null || isExtraItem(x) || fl.indexOf(x.lesson) === -1) return;
      if (x.id === src) from = x;
      if (isLessonTarget(it, x) && (!first || fl.indexOf(x.lesson) < fl.indexOf(first.lesson))) first = x;
    });
    return from ? { it: from, key: 'mathBack' } : first ? { it: first, key: 'mathToLesson' } : null;
  }
  // Py-страница, после которой пора к уроку (поле toLesson в catalog.js, Py 06 → урок 1, REVIEW4 P3):
  // главная кнопка — «К уроку», следующая Py — тихая кнопка, как на странице математики
  function pyToLesson(it) {
    if (!isPyItem(it) || it.toLesson == null) return null;
    var to = null;
    readyItems().forEach(function (x) { if (!to && x.lesson === it.toLesson && !isExtraItem(x) && lessonPart(x).k === 1) to = x; });
    return to ? { it: to, key: 'mathToLesson' } : null;
  }
  // Следующий непройденный шаг маршрута из теста (start/, localStorage mlviz.route), если эта страница в нём есть
  function routeStep(it) {
    var r = null;
    try { r = JSON.parse(localStorage.getItem('mlviz.route') || 'null'); } catch (e) {}
    var ids = r && r.now || [], k = ids.indexOf(it.id), done = [];
    if (k === -1) return null;
    try { done = JSON.parse(localStorage.getItem('mlviz.done') || '[]'); } catch (e) {}
    for (var j = k + 1; j < ids.length; j++) if (done.indexOf(ids[j]) === -1 && byId(ids[j])) return { it: byId(ids[j]), key: 'routeGo' };
    return null;
  }
  // Py-страницы, которые впервые нужны на уроке n (первый номер в forLessons) и ещё не пройдены
  function pyBefore(n, root) {
    var done = [];
    try { done = JSON.parse(localStorage.getItem('mlviz.done') || '[]'); } catch (e) {}
    return readyItems().filter(function (x) { return isPyItem(x) && (x.forLessons || [])[0] === n && done.indexOf(x.id) === -1; })
      .map(function (x) { return '<a class="btn" href="' + root + 'viz/' + x.id + '/index.html">' + icon('code') + t(UI, 'pyBefore', { n: pad2(x.py), t: tx(x.title) }) + '</a>'; }).join('');
  }
  function byId(id) { var f = null; readyItems().forEach(function (x) { if (x.id === id) f = x; }); return f; }
  function lessonNav(root) {
    var id = pageId();
    if (!id || !window.CATALOG) return '';
    var ready = sectionItems(id);
    var i = ready.map(function (it) { return it.id; }).indexOf(id);
    if (i === -1) return '';
    var pro = sectionOf(ready[i]) !== 'main';   // в разделах — «страница», а не «урок»
    function link(it, cls, label, tipKey) {
      if (pro) tipKey = tipKey === 'prev' ? 'proPrev' : 'proNext';
      var tip = attr(t(UI, tipKey, { t: tx(it.title) || it.id }));
      return '<a class="lesson-step ' + cls + '" href="' + root + 'viz/' + it.id + '/index.html" title="' +
        tip + '" aria-label="' + tip + '">' + label + '</a>';
    }
    return (i > 0 ? link(ready[i - 1], 'prev', '‹ ' + lessonLabel(ready[i - 1], true), 'prev') : '') +
           (i < ready.length - 1 ? link(ready[i + 1], 'next', lessonLabel(ready[i + 1], true) + ' ›', 'next') : '');
  }

  // Логотип: пингвин — герой всего курса (датасет Palmer Penguins). Рисунок в SVG, чтобы работал офлайн
  var LOGO_SVG =
    '<svg class="logo" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" aria-hidden="true">' +
      '<rect x="1" y="1" width="30" height="30" rx="9" fill="#261F4A" stroke="#3A3168"/>' +
      '<ellipse cx="16" cy="17.2" rx="8.6" ry="10.2" fill="#0F0C22" stroke="#818CF8" stroke-width="1.3"/>' +
      '<path d="M8.2 17 Q5.6 20.5 7.4 24.2" fill="none" stroke="#818CF8" stroke-width="1.3" stroke-linecap="round"/>' +
      '<path d="M23.8 17 Q26.4 20.5 24.6 24.2" fill="none" stroke="#818CF8" stroke-width="1.3" stroke-linecap="round"/>' +
      '<ellipse cx="16" cy="20.3" rx="5.6" ry="6.6" fill="#EEEAFB"/>' +
      '<circle cx="13.2" cy="12.4" r="1.55" fill="#EEEAFB"/><circle cx="13.5" cy="12.6" r=".75" fill="#0F0C22"/>' +
      '<circle cx="18.8" cy="12.4" r="1.55" fill="#EEEAFB"/><circle cx="18.5" cy="12.6" r=".75" fill="#0F0C22"/>' +
      '<path d="M14.3 14.9 L17.7 14.9 L16 17.3 Z" fill="#FBBF24"/>' +
      '<ellipse cx="13" cy="27.4" rx="2.3" ry="1.05" fill="#FBBF24"/><ellipse cx="19" cy="27.4" rx="2.3" ry="1.05" fill="#FBBF24"/>' +
    '</svg>';
  var LOGO = LOGO_SVG;

  // Тот же пингвин — значком вкладки браузера (data-URL: без отдельного файла и без сети)
  function setFavicon() {
    if (document.querySelector('link[rel="icon"]')) return;
    var l = document.createElement('link');
    l.rel = 'icon'; l.type = 'image/svg+xml';
    l.href = 'data:image/svg+xml,' + encodeURIComponent(LOGO_SVG.replace(' class="logo"', '').replace(' aria-hidden="true"', ''));
    document.head.appendChild(l);
  }

  // root — относительный путь до корня сайта ('' для главной, '../../' для viz/xxx/)
  function renderHeader(root) {
    var h = document.getElementById('site-header');
    if (!h) return;
    // «Для учителя» с ответами на вопросы прячем в режиме проектора, чтобы класс их не увидел (REVIEW3 C12)
    Array.prototype.forEach.call(document.querySelectorAll('summary[data-i18n="teacherTitle"]'), function (sm) {
      var d = sm.closest('details'); if (d) d.classList.add('teacher');
    });
    var langBtns = LANGS.length > 1
      ? '<div class="lang-switch">' + LANGS.map(function (l) {
          return '<button type="button" data-lang="' + l + '" aria-pressed="' + (l === lang) + '">' + LANG_NAMES[l] + '</button>';
        }).join('') + '</div>'
      : '';
    setFavicon();
    // На странице урока в шапке ещё кнопки «‹ Урок N · Урок N ›»: на телефоне там остаётся только пингвин
    h.className = 'site-header' + (root ? ' sub-page' : '') + (pageId() ? ' in-lesson' : '');
    // Меню телефона (≤ 600 px): шапка в одну строку «логотип + бургер», остальное — в выпадающем списке.
    // Пункты те же, что в шапке: учебник, разминки, олимпиады, все уроки, соседние уроки, язык (и проектор, если он включён — чтобы выключить)
    function mItem(href, ic, label, cls) {
      return '<a class="mitem' + (cls ? ' ' + cls : '') + '" href="' + href + '">' + icon(ic) + '<span>' + label + '</span>' +
        '<span class="mchev">' + icon('chevron') + '</span></a>';
    }
    var lnav = root ? lessonNav(root) : '';
    var menu =
      '<div class="mmenu" id="mmenu" role="navigation" aria-label="' + attr(t(UI, 'menu')) + '" hidden>' +
        (lnav ? '<div class="mrow mlessons">' + lnav + '</div>' : '') +
        mItem(root + 'book/index.html', 'book', t(UI, 'book')) +
        mItem(root + 'warmup/index.html', 'code', t(UI, 'warmups')) +
        mItem(root + 'olympiad/index.html', 'flask', t(UI, 'olympiads')) +
        (root ? mItem(root + 'index.html', 'home', t(UI, 'all')) : '') +
        '<button type="button" class="mitem proj-btn" aria-pressed="' + isProjector() + '">' + icon('monitor') + '<span>' + t(UI, 'projector') + '</span></button>' +
        (langBtns ? '<div class="mrow"><span class="mlabel">' + icon('globe') + t(UI, 'langLabel') + '</span>' + langBtns + '</div>' : '') +
      '</div>';
    h.innerHTML =
      '<div class="wrap">' +
        '<a class="brand" href="' + root + 'index.html" aria-label="' + t(UI, 'home') + '">' + LOGO + '<span>' + t(UI, 'brand') + '</span></a>' +
        '<nav><a class="book-link" href="' + root + 'book/index.html">' + t(UI, 'book') + '</a>' +
          '<a class="warmup-link" href="' + root + 'warmup/index.html">' + t(UI, 'warmups') + '</a>' +
          '<a class="olymp-link" href="' + root + 'olympiad/index.html">' + t(UI, 'olympiads') + '</a>' +
          (root ? '<a class="all-link" href="' + root + 'index.html">' + t(UI, 'all') + '</a>' + lnav : '') + '</nav>' +
        '<button type="button" class="proj-btn" aria-pressed="' + isProjector() + '" title="' + t(UI, 'projectorTip') + '">' +
          icon('monitor') + '<span>' + t(UI, 'projector') + '</span></button>' +
        langBtns +
        '<button type="button" class="burger" aria-expanded="false" aria-controls="mmenu" aria-label="' + attr(t(UI, 'menuOpen')) + '">' +
          '<span class="i-open">' + icon('menu') + '</span><span class="i-close">' + icon('close') + '</span></button>' +
      '</div>' + menu +
      // Проектор: вместо шапки — одна полоса «бирка урока · ‹ › · Выйти из проектора». Класс видит урок, а не меню сайта
      '<div class="pbar"><div class="wrap">' +
        '<a class="pbar-home" href="' + root + 'index.html" aria-label="' + attr(t(UI, 'home')) + '">' + LOGO + '</a>' +
        '<span class="pbar-tag" id="pbarTag" hidden></span><span class="pbar-text" id="pbarText">' + t(UI, 'brandPlain') + '</span>' +
        '<span class="pbar-space"></span>' + (lnav ? '<nav class="pbar-nav">' + lnav + '</nav>' : '') +
        '<button type="button" class="proj-exit">' + icon('close') + '<span>' + t(UI, 'projExit') + '</span></button>' +
      '</div></div>';
    // После переключения фокус — на кнопке, которая осталась видна (полоса проектора ↔ шапка)
    h.querySelectorAll('.proj-btn').forEach(function (b) {
      b.addEventListener('click', function () {
        setProjector(!isProjector());
        if (isProjector()) h.querySelector('.proj-exit').focus();
      });
    });
    h.querySelector('.proj-exit').addEventListener('click', function () {
      setProjector(false);
      var pb = h.querySelector('.wrap > .proj-btn');
      if (pb && pb.offsetParent) pb.focus(); else h.querySelector('.burger').focus();
    });
    h.querySelectorAll('[data-lang]').forEach(function (b) {
      b.addEventListener('click', function () { setLang(b.dataset.lang); });
    });
    initMenu(h);
    if (root) renderLessonExtras(root);
    // Высота шапки → переменная CSS: при переходе по Tab браузер прокручивает так, чтобы липкая шапка
    // не закрывала элемент с фокусом (scroll-padding-top в style.css). Шапка растёт на проекторе и при переносе строк
    function headerH() { document.documentElement.style.setProperty('--header-h', h.offsetHeight + 'px'); }
    headerH();
    window.addEventListener('resize', headerH);
    // Раздел «Для профи» пока только на русском: на другом языке говорим об этом одной строкой под шапкой
    if (lang !== 'ru' && isProItem(currentItem()) && !document.getElementById('langNote')) {
      var ln = document.createElement('p');
      ln.id = 'langNote'; ln.className = 'lang-note'; ln.setAttribute('role', 'note'); ln.lang = 'ru';
      ln.innerHTML = '<span class="wrap">' + t(UI, 'proOnlyRu') + '</span>';
      h.parentNode.insertBefore(ln, h.nextSibling);
    }
    addSteppers();
  }

  // Бургер: открывает меню поверх страницы. Закрывается крестиком, Esc, нажатием на пункт,
  // кликом мимо меню и при расширении окна (на широком экране меню не нужно — всё в шапке)
  function initMenu(h) {
    var btn = h.querySelector('.burger'), m = h.querySelector('.mmenu');
    if (!btn || !m) return;
    function set(open, focusBack) {
      m.hidden = !open;
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
      btn.setAttribute('aria-label', t(UI, open ? 'menuClose' : 'menuOpen'));
      h.classList.toggle('menu-open', open);
      if (open) { var f = m.querySelector('a, button'); if (f) f.focus(); }
      else if (focusBack) btn.focus();
    }
    btn.addEventListener('click', function () { set(m.hidden, false); });
    m.addEventListener('click', function (e) { if (e.target.closest('a')) set(false, false); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && !m.hidden) set(false, true); });
    document.addEventListener('click', function (e) { if (!m.hidden && !h.contains(e.target)) set(false, false); });
    window.addEventListener('resize', function () { if (!m.hidden && window.innerWidth > 600) set(false, false); });
  }

  // Кнопки «−» и «+» рядом с каждым ползунком страницы: шаг ползунка, событие input — как при движении мышью
  function addSteppers() {
    document.querySelectorAll('main input[type="range"]').forEach(function (r) {
      if (r.closest('.stepper-row')) return;
      var row = document.createElement('div');
      row.className = 'stepper-row';
      r.parentNode.insertBefore(row, r);
      function btn(sign) {
        var b = document.createElement('button');
        b.type = 'button'; b.className = 'step-btn'; b.textContent = sign > 0 ? '+' : '−';
        b.setAttribute('aria-label', t(UI, sign > 0 ? 'more' : 'less'));
        b.addEventListener('click', function () {
          if (r.disabled) return;   // страница заблокировала ползунок (идёт спуск, экзамен сдан…) — кнопки тоже молчат
          var before = r.value;
          if (sign > 0) r.stepUp(); else r.stepDown();
          if (r.value === before) return;
          r.dispatchEvent(new Event('input', { bubbles: true }));
          r.dispatchEvent(new Event('change', { bubbles: true }));
        });
        return b;
      }
      var minus = btn(-1), plus = btn(1);
      row.appendChild(minus); row.appendChild(r); row.appendChild(plus);
      // Кнопки выглядят выключенными вместе с ползунком: страницы ставят r.disabled сами, следим за этим
      function sync() { minus.disabled = plus.disabled = r.disabled; }
      sync();
      if (window.MutationObserver) new MutationObserver(sync).observe(r, { attributes: true, attributeFilter: ['disabled'] });
    });
  }

  // ---------- Canvas ----------
  // Подгоняет canvas под ширину контейнера и плотность пикселей экрана (чётко на проекторе и телефоне).
  // На проекторе график «приближается» целиком: точки, линии и подписи крупнее в одинаковой пропорции.
  // Страница рисует в своих координатах (w, h из fitCanvas), увеличение делает преобразование холста.
  function zoom() { return isProjector() ? 1.35 : 1; }
  function fitCanvas(canvas, aspect) {
    var dpr = window.devicePixelRatio || 1, z = zoom();
    var w = canvas.parentElement.clientWidth - 20; // минус padding .stage
    var h = Math.round(w * aspect);
    // data-fill: на проекторе график занимает всю высоту экрана под полосой (точечные графики с осями — им
    // всё равно, какая пропорция). Не выше 0.9 ширины, чтобы на узком окне не вытягивался в столб
    if (canvas.hasAttribute('data-fill') && isProjector() && window.innerWidth > 900) {
      // Сколько места в блоке графика занимает всё, кроме самого canvas: отступы, легенда, подсказка
      var stage = canvas.parentElement, cs = getComputedStyle(stage);
      var rest = parseFloat(cs.paddingTop) + parseFloat(cs.paddingBottom) + parseFloat(cs.borderTopWidth) + parseFloat(cs.borderBottomWidth);
      Array.prototype.forEach.call(stage.children, function (c) {
        if (c === canvas) return;
        var ccs = getComputedStyle(c);
        if (ccs.display === 'none' || ccs.position === 'absolute' || ccs.position === 'fixed') return;
        rest += c.getBoundingClientRect().height + parseFloat(ccs.marginTop) + parseFloat(ccs.marginBottom);
      });
      var hh = parseFloat(document.documentElement.style.getPropertyValue('--header-h')) || 80;
      h = Math.round(Math.max(h, Math.min(window.innerHeight - hh - rest - 24, w * 0.9)));
    }
    canvas.style.height = h + 'px';
    canvas.width = Math.round(w * dpr);
    canvas.height = Math.round(h * dpr);
    canvas._zoom = z;   // нужно MLViz.pointer: клик переводим в координаты страницы
    // Картинка для программ экранного доступа: без роли многие из них не читают aria-label у canvas
    if (!canvas.hasAttribute('role')) canvas.setAttribute('role', 'img');
    var ctx = canvas.getContext('2d');
    ctx.setTransform(dpr * z, 0, 0, dpr * z, 0, 0);
    return { ctx: ctx, w: w / z, h: h / z };
  }

  // Линейная шкала: данные -> пиксели и обратно
  function scale(d0, d1, r0, r1) {
    var f = function (v) { return r0 + (v - d0) / (d1 - d0) * (r1 - r0); };
    f.invert = function (p) { return d0 + (p - r0) / (r1 - r0) * (d1 - d0); };
    return f;
  }

  // Координаты указателя внутри canvas в CSS-пикселях (мышь и тач)
  function pointer(canvas, ev) {
    var r = canvas.getBoundingClientRect(), z = canvas._zoom || 1;
    return { x: (ev.clientX - r.left) / z, y: (ev.clientY - r.top) / z };
  }

  // Детерминированный генератор случайных чисел (аналог random_state=42)
  function rng(seed) {
    var a = seed >>> 0;
    return function () {
      a = (a + 0x6D2B79F5) >>> 0;
      var x = Math.imul(a ^ (a >>> 15), 1 | a);
      x = (x + Math.imul(x ^ (x >>> 7), 61 | x)) ^ x;
      return ((x ^ (x >>> 14)) >>> 0) / 4294967296;
    };
  }

  function shuffle(arr, rand) {
    var a = arr.slice();
    for (var i = a.length - 1; i > 0; i--) {
      var j = Math.floor(rand() * (i + 1)); var tmp = a[i]; a[i] = a[j]; a[j] = tmp;
    }
    return a;
  }

  function cssVar(name) { return getComputedStyle(document.documentElement).getPropertyValue(name).trim(); }

  // ---------- Оси графиков (общие для всех страниц) ----------
  // Размер шрифта растёт с шириной графика: на проекторе 15–16 px, на телефоне не меньше 13 px.
  function fontPx(w) { return Math.round(Math.max(13, Math.min(16, w / 50))); }
  function range(a, b, step) {
    var r = [];
    for (var v = a; v <= b + 1e-9; v += step) r.push(Math.round(v * 1e6) / 1e6);
    return r;
  }
  // o: {w, h, pad, sx, sy, xTicks, yTicks, xLabel, yLabel, xGrid (по умолчанию true), xFmt, yFmt}
  function drawAxes(ctx, o) {
    var fs = fontPx(o.w), pad = o.pad;
    // Минус в делениях — «−», как в тексте, а не дефис (REVIEW5 X6); свой формат страницы тоже приводим
    function minus(f) { return function (v) { return String(f(v)).replace(/^-/, '−'); }; }
    var fx = minus(o.xFmt || String), fy = minus(o.yFmt || String);
    ctx.save();
    ctx.strokeStyle = 'rgba(169,162,204,.16)'; ctx.fillStyle = '#C9C3E6'; ctx.lineWidth = 1;
    ctx.font = fs + 'px Lato, Calibri, system-ui, sans-serif';
    ctx.textAlign = 'center'; ctx.textBaseline = 'top';
    o.xTicks.forEach(function (x) {
      if (o.xGrid !== false) { ctx.beginPath(); ctx.moveTo(o.sx(x), pad.t); ctx.lineTo(o.sx(x), o.h - pad.b); ctx.stroke(); }
      ctx.fillText(fx(x), o.sx(x), o.h - pad.b + 6);
    });
    ctx.textAlign = 'right'; ctx.textBaseline = 'middle';
    o.yTicks.forEach(function (y) {
      ctx.beginPath(); ctx.moveTo(pad.l, o.sy(y)); ctx.lineTo(o.w - pad.r, o.sy(y)); ctx.stroke();
      ctx.fillText(fy(y), pad.l - 8, o.sy(y));
    });
    // Названия осей — ярче и жирнее делений, чтобы их было видно с задней парты
    ctx.fillStyle = '#EEEAFB'; ctx.font = 'bold ' + fs + 'px Lato, Calibri, system-ui, sans-serif';
    ctx.textAlign = 'center'; ctx.textBaseline = 'bottom';
    ctx.fillText(o.xLabel, (pad.l + o.w - pad.r) / 2, o.h - 2);
    ctx.translate(fs * 0.75, (pad.t + o.h - pad.b) / 2); ctx.rotate(-Math.PI / 2);
    ctx.textBaseline = 'middle'; ctx.fillText(o.yLabel, 0, 0);
    ctx.restore();
  }
  // Отступы графика под крупный шрифт: слева место для делений (yChars — сколько символов в самом длинном)
  function plotPad(w, yChars) {
    var fs = fontPx(w);
    return { l: Math.round(fs * (1.6 + 0.6 * (yChars || 2))) + 8, r: 14, t: 14, b: Math.round(fs * 2.6) + 8 };
  }

  // ---------- Переключатели (режимы, виды) ----------
  // Выбранный пункт отмечается aria-pressed: так его видно и глазами, и программе экранного доступа
  // Полоски сравнения точности: модель (main — полоса акцента) и «ленивая» модель (lazy — тихая).
  // rows: [{ label, c (верных), n (всего), main, lazy }]
  function compare(box, rows) {
    if (!box) return;
    box.innerHTML = (rows || []).map(function (r) {
      var p = Math.round(100 * r.c / r.n);
      return '<div class="compare-row' + (r.main ? ' main' : '') + (r.lazy ? ' lazy' : '') + '"><span>' + r.label + '</span><b>' + p + '%</b>' +
        '<div class="track"><div class="fill" style="width:' + p + '%"></div></div></div>';
    }).join('');
  }

  function setPressed(container, isOn) {
    container.querySelectorAll('button').forEach(function (b) { b.setAttribute('aria-pressed', isOn(b) ? 'true' : 'false'); });
  }

  // ---------- Игра (общая для всех страниц) ----------
  // Игра — это N раундов. Экзамен «подбери и сдай один раз» — игра из одного раунда.
  // В каждом раунде страница задаёт вопрос (round), ученик отвечает, страница вызывает q.answer(очки, html).
  // Компонент сам ведёт счёт, заголовок «Раунд i из n», кнопку «Дальше» / «Итог» / «Сыграть ещё» и итог.
  //
  // o.box     — блок игры в панели; внутри ищутся (или создаются) #gameStep, #gameResult (role=status), #nextBtn
  // o.rounds  — число раундов (или функция, которая его возвращает)
  // o.text    — { step(q) → заголовок раунда, next, finish (текст кнопки перед итогом), finishTitle, again, final(q) → html итога }
  //             Без final итог не показывается отдельно: после ответа на последний раунд сразу «Сыграть ещё» (для экзаменов).
  // o.start(q) — сброс перед новой игрой (по желанию)
  // o.round(q) — подготовить раунд q.i (0, 1, …): показать вопрос, кнопки ответа
  // o.onEnd(q) — после показа итога (по желанию)
  // o.onMyth(q) — перед вопросом «правда или миф»: убрать с графика последний раунд (по желанию, REVIEW4 L13)
  function quiz(o) {
    var box = o.box;
    function part(id, tag, first) {
      var e = document.getElementById(id);
      if (!e) {
        e = document.createElement(tag); e.id = id;
        if (first) box.insertBefore(e, box.firstChild); else box.appendChild(e);
      }
      return e;
    }
    var step = part('gameStep', 'h2', true), result = part('gameResult', 'p'), next = part('nextBtn', 'button');
    result.setAttribute('role', 'status');
    next.type = 'button'; next.classList.add('primary');
    // Полоса прогресса раундов под биркой «Раунд i из n» (у игры-экзамена из одного раунда её нет)
    var bar = document.createElement('div');
    bar.className = 'game-progress'; bar.setAttribute('aria-hidden', 'true'); bar.innerHTML = '<span></span>';
    step.insertAdjacentElement('afterend', bar);
    var win = null;   // итог игры — отдельный блок над графиком (дизайн-система v2)
    var q = { i: 0, n: 0, score: 0, over: false, answered: false, data: {}, extra: 0, myth: null };
    // E12: o.myths — после раундов игры ещё один вопрос «правда или миф» по мифам урока из catalog.js.
    // В счёт игры он не входит (q.score, q.n и правило «пройдено» — только по раундам страницы)
    function pageMyths() {
      var it = currentItem();
      var m = it && it.myths && (it.myths[lang] && it.myths[lang][0] && it.myths[lang][0][0] ? it.myths[lang] : it.myths.ru);
      return m && m.length ? m : null;
    }
    var mythBox = null;
    function mythOff() {
      box.classList.remove('myth-on');
      if (mythBox) { mythBox.remove(); mythBox = null; }
    }
    // Одно утверждение: либо миф урока («кажется…»), либо первая фраза правды. Ученик выбирает «Правда» или «Миф».
    // Так верный ответ не угадать по длине варианта (правда в каталоге длиннее мифа)
    function mythRound() {
      var list = pageMyths(), m = list[Math.floor(Math.random() * list.length)];
      // Правда как утверждение — первая фраза (две, если первая короче 40 знаков). Фраза-ответ на миф
      // («Тогда…», «Смотря…») без мифа непонятна — тогда показываем сам миф
      var sent = [], rest = m[1], cut;
      while ((cut = rest.search(/[.!?](\s|$)/)) !== -1) { sent.push(rest.slice(0, cut + 1)); rest = rest.slice(cut + 1).trim(); if (!rest) break; }
      if (!sent.length) sent = [m[1]];
      var fact = sent[0].length < 40 && sent[1] ? sent[0] + ' ' + sent[1] : sent[0];
      var isMyth = Math.random() < 0.5 || /^(Тогда|Смотря|Это|Так|Нет|Да)[\s,]/.test(fact);
      var claim = isMyth ? m[0] : fact.trim();
      q.myth = { ok: null };
      box.classList.add('myth-on');
      if (o.onMyth) o.onMyth(q);
      mythBox = document.createElement('div');
      mythBox.className = 'myth-round';
      mythBox.innerHTML = '<p class="mb-0"><b>«' + claim + '»</b></p><div class="choices mt-2"></div>';
      bar.insertAdjacentElement('afterend', mythBox);
      q.choices(mythBox.querySelector('.choices'), [t(UI, 'mythTrue'), t(UI, 'mythFalse')],
        function (j) { return (j === 1) === isMyth; },
        function (j, ok) {
          q.myth.ok = ok;
          q.answer(0, t(UI, ok ? 'mythOk' : 'mythNo') + t(UI, isMyth ? 'mythIsMyth' : 'mythIsTrue', { t: isMyth || m[1].indexOf(fact) !== 0 ? m[1] : m[1].slice(fact.length).trim() }));
        });
    }

    function total() { return typeof o.rounds === 'function' ? o.rounds(q) : o.rounds; }
    function showStep() {
      if (q.i >= q.n) { step.textContent = t(UI, 'mythStep'); bar.hidden = false; bar.firstChild.style.width = '100%'; return; }
      step.textContent = o.text.step(q);
      bar.hidden = q.n < 2;
      bar.firstChild.style.width = (100 * Math.min(q.i + 1, q.n) / Math.max(q.n, 1)) + '%';
    }
    // Итог: блок на всю ширину перед .viz-layout — счёт, вывод, «Сыграть ещё» (главная) и «Как это работает».
    // В панели в это время остаётся только заголовок «Итог»: главная кнопка на экране одна
    function showWin() {
      var host = box.closest('.viz-layout') || box;
      var how = document.querySelector('main .section');
      if (how && !how.id) how.id = 'how';
      win = document.createElement('section');
      win.className = 'game-win'; win.setAttribute('role', 'status'); win.tabIndex = -1;
      // o.text.actions(q) — свои кнопки итога вместо «Сыграть ещё / Как это работает» ('' — кнопки уже внутри final).
      // Кнопка с классом again (если есть) начинает игру заново
      // Урок засчитан — главная кнопка итога ведёт дальше, туда же, куда главная в «Что дальше», а «Сыграть ещё» тихая (REVIEW5 X3).
      // Иконка у кнопки уже есть — «↺» из текста убираем, чтобы не было двух значков
      var go = q.passed() && pageId() ? document.querySelector('.bridge .btn.primary') : null;
      var againTxt = String(o.text.again).replace(/\s*↺\s*$/, '');
      var acts = o.text.actions ? o.text.actions(q)
        : (go ? '<a class="btn primary" href="' + go.getAttribute('href') + '">' + go.innerHTML + '</a>' : '') +
          '<button type="button" class="' + (go ? 'btn' : 'primary') + ' again">' + icon('arrow') + againTxt + '</button>' +
          (how ? '<a class="btn" href="#' + how.id + '">' + t(UI, 'howLink') + '</a>' : '');
      win.innerHTML = '<p class="game-win-label">' + (o.text.finishTitle || '') + '</p>' +
        '<div class="game-win-body">' + o.text.final(q) + '</div>' +
        (q.passed() || !pageId() ? '' : '<p class="note pass-need">' + passNote(q) + '</p>') +
        (q.myth && q.myth.ok !== null ? '<p class="note">' + t(UI, 'mythWin', { r: t(UI, q.myth.ok ? 'mythRight' : 'mythWrong') }) + '</p>' : '') +
        (acts ? '<div class="row game-win-actions">' + acts + '</div>' : '');
      // Без .viz-layout (разминки, «Python с нуля») итог встаёт в начало блока игры — там его стили
      if (host === box) box.insertBefore(win, box.firstChild); else host.parentNode.insertBefore(win, host);
      // Через #nextBtn: страницы вешают на него свои действия при новой игре
      var again = win.querySelector('.again');
      if (again) again.addEventListener('click', function () { next.click(); });
      result.innerHTML = ''; next.hidden = true;
      win.scrollIntoView({ block: 'start' });
      win.focus({ preventScroll: true });
    }
    // Ученик ушёл в «Исследуй» — итог игры над графиком больше не нужен
    document.addEventListener('click', function (e) {
      if (win && e.target.closest && e.target.closest('.seg.modes')) { win.remove(); win = null; }
    });
    function begin() {
      if (win) { win.remove(); win = null; }
      q.answered = false;
      // Телефон и планшет: панель стоит под графиком, к новому раунду график уже уехал вверх.
      // Возвращаем его в начало экрана (отступ под шапку даёт scroll-padding-top)
      if (q.i > 0 && window.innerWidth <= 900) {
        var stage = document.querySelector('main .viz-layout .stage');
        if (stage) stage.scrollIntoView({ block: 'start' });
      }
      choiceBox = null;   // клавиши 1–9 — только для вариантов этого раунда
      result.innerHTML = '';
      next.hidden = true;
      mythOff();
      showStep();
      if (q.i >= q.n) mythRound(); else o.round(q);
    }
    // Урок отмечается, если верна хотя бы половина (E10). o.pass(q) — своё правило; o.maxPoints — очки за раунд (по умолчанию 1).
    // Игра из одного раунда (экзамен, проект) засчитывается всегда: там проигрыш — тоже нормальный итог урока
    // Что нужно, чтобы засчитали, — числом (REVIEW4 N3): o.passRule(q) — своё правило словами
    function passNote(q) {
      var mp = o.maxPoints || 1, need = Math.ceil(q.n * mp / 2);
      var rule = o.passRule ? o.passRule(q)
        : t(UI, o.maxPoints ? 'passPoints' : 'passRight', { need: need, n: q.n, max: q.n * mp, s: q.score });
      var cur = null;
      readyItems().forEach(function (x) { if (x.id === pageId()) cur = x; });
      return t(UI, isExtraItem(cur) ? 'passNeedPage' : 'passNeed', { rule: rule });
    }
    q.passed = function () {
      if (o.pass) return !!o.pass(q);
      return q.n <= 1 || q.score >= q.n * (o.maxPoints || 1) / 2;
    };
    q.start = function () {
      q.i = 0; q.score = 0; q.over = false; q.data = {};
      q.n = total();
      q.myth = null;
      q.extra = o.myths && o.text.final && q.n > 1 && pageMyths() ? 1 : 0;
      if (o.start) o.start(q);
      begin();
    };
    // Ответ на раунд: очки и текст результата. Повторный ответ в том же раунде не считается.
    q.answer = function (points, html) {
      if (q.answered || q.over) return;
      q.answered = true;
      q.score += points || 0;
      result.innerHTML = html || '';
      showStep();
      next.hidden = false;
      // Без отдельного итога (игра-экзамен из одного раунда) — сразу «Сыграть ещё»
      if (q.i === q.n - 1 && !o.text.final) {
        q.over = true;
        markDone(pageId());   // доиграл до конца — урок пройден
        if (o.text.finishTitle) step.textContent = o.text.finishTitle;
        next.textContent = o.text.again;
        if (o.onEnd) o.onEnd(q);
        next.focus({ preventScroll: true });
        return;
      }
      next.textContent = q.i === q.n - 1 + q.extra ? o.text.finish : o.text.next;
      // Нажатые варианты стали disabled — фокус переносим на «Дальше», иначе он падает на body
      // и программа экранного доступа теряет место (WCAG 2.4.3)
      next.focus({ preventScroll: true });
    };
    // Кнопки-варианты ответа: верные отмечаются ✓, выбранный неверный — ✕ (классы right / wrong из style.css)
    q.choices = function (container, labels, isRight, onPick) {
      container.innerHTML = '';
      labels.forEach(function (label, k) {
        var b = document.createElement('button');
        b.type = 'button'; b.innerHTML = label;
        if (labels.length <= 9) b.insertAdjacentHTML('beforeend', '<span class="key" aria-hidden="true">' + (k + 1) + '</span>');
        b.addEventListener('click', function () {
          if (q.answered || q.over) return;
          var ok = isRight(k);
          container.querySelectorAll('button').forEach(function (x, j) {
            x.disabled = true;
            if (isRight(j)) x.classList.add('right');
          });
          if (!ok) b.classList.add('wrong');
          onPick(k, ok);
        });
        container.appendChild(b);
      });
      choiceBox = container;
    };
    var choiceBox = null;
    document.addEventListener('keydown', function (e) {
      if (!choiceBox || q.answered || q.over || e.ctrlKey || e.altKey || e.metaKey) return;
      if (/^(INPUT|TEXTAREA|SELECT)$/.test((e.target.tagName || '')) || !box.offsetParent) return;
      var k = '123456789'.indexOf(e.key);
      var btns = choiceBox.querySelectorAll(':scope > button');
      if (k === -1 || k >= btns.length || btns[k].disabled) return;
      e.preventDefault();
      btns[k].click();
    });
    next.addEventListener('click', function () {
      if (q.over) { q.start(); return; }
      if (q.i < q.n - 1 + q.extra) { q.i++; begin(); return; }
      q.over = true;
      mythOff();
      if (q.passed()) markDone(pageId());   // доиграл до конца и верна хотя бы половина — урок пройден
      step.textContent = o.text.finishTitle;
      bar.firstChild.style.width = '100%';
      next.textContent = o.text.again;
      showWin();   // до onEnd: страница может искать кнопки внутри итога
      if (o.onEnd) o.onEnd(q);
    });
    return q;
  }

  // Полоса разделов под шапкой — для длинных страниц (главная, уроки Python): ссылки на разделы, не уезжает при
  // прокрутке, текущий раздел подсвечен. items — [{ id, label }]; элементы ищутся по id при каждой прокрутке
  // (главная перерисовывает каталог). На проекторе полосы нет: там экран нужен графику и коду
  function secbar(items, aria) {
    var bar = document.createElement('nav'), root = document.documentElement, cur = null, raf = 0;
    bar.className = 'secbar'; bar.setAttribute('aria-label', aria);
    bar.innerHTML = '<div class="wrap">' + items.map(function (x) { return '<a href="#' + x.id + '" data-id="' + x.id + '">' + x.label + '</a>'; }).join('') + '</div>';
    document.getElementById('site-header').insertAdjacentElement('afterend', bar);
    root.classList.add('has-secbar');
    var row = bar.firstChild;
    function spy() {
      raf = 0;
      root.style.setProperty('--secbar-h', bar.offsetHeight + 'px');
      var line = (parseFloat(root.style.getPropertyValue('--header-h')) || 64) + bar.offsetHeight + 24, on = null;
      items.forEach(function (x) { var e = document.getElementById(x.id); if (e && e.getBoundingClientRect().top <= line) on = x.id; });
      if (on === cur) return;
      cur = on;
      [].forEach.call(row.children, function (a) {
        var y = a.getAttribute('data-id') === on;
        a.classList.toggle('is-on', y);
        if (y) a.setAttribute('aria-current', 'location'); else a.removeAttribute('aria-current');
        // на телефоне полоса листается вбок: текущая ссылка должна быть видна (без прокрутки страницы)
        if (y && (a.offsetLeft < row.scrollLeft || a.offsetLeft + a.offsetWidth > row.scrollLeft + row.clientWidth)) row.scrollLeft = a.offsetLeft - 16;
      });
    }
    function later() { if (!raf) raf = requestAnimationFrame(spy); }
    window.addEventListener('scroll', later, { passive: true });
    window.addEventListener('resize', later);
    spy();
    return { label: function (id, text) { var a = row.querySelector('[data-id="' + id + '"]'); if (a) a.textContent = text; }, update: later };
  }

  // Таблица шире экрана (REVIEW5 D5): под ней подсказка «← листай таблицу →», пока что-то спрятано за краем.
  // wrap — блок с overflow-x: auto вокруг таблицы; звать после каждой перерисовки и при resize
  function scrollHint(wrap) {
    if (!wrap) return;
    var n = wrap.nextElementSibling;
    if (!n || !n.classList.contains('scroll-hint')) {
      n = document.createElement('p'); n.className = 'note scroll-hint'; n.textContent = t(UI, 'scrollHint');
      wrap.insertAdjacentElement('afterend', n);
    }
    n.hidden = wrap.scrollWidth <= wrap.clientWidth + 2;
  }
  window.MLViz = {
    lang: lang, t: t, applyI18n: applyI18n, renderHeader: renderHeader, setBar: setBar, lessonLabel: lessonLabel, icon: icon, lessonPart: lessonPart, doneList: doneList, resetDone: resetDone, resetAll: resetAll, hasStudentData: function () { return studentKeys().length > 0; }, renderBook: renderBook,
    isPro: function () { return isProItem(currentItem()); }, isProItem: isProItem, isMathItem: isMathItem, isPyItem: isPyItem, isBaseItem: isBaseItem, markDone: markDone, addSteppers: addSteppers, pad2: pad2,
    fitCanvas: fitCanvas, scale: scale, pointer: pointer, rng: rng, shuffle: shuffle, cssVar: cssVar,
    fontPx: fontPx, isProjector: isProjector, zoom: zoom, range: range, drawAxes: drawAxes, plotPad: plotPad, setPressed: setPressed, compare: compare, quiz: quiz, scrollHint: scrollHint, secbar: secbar
  };
})();
