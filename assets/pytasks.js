/* Задания с кодом Python: «Что выведет?», «В какой строке ошибка?», «Собери программу».
   Общий движок для Python-разминок (warmup/) и раздела «Python с нуля» (viz/py-*).
   Сами задания и ответы считает настоящий Python (tools/build_warmup.py, tools/build_pystart.py),
   страница даёт только список заданий и тексты x_<id> (объяснение), g_<id> (условие «собери»), topic_<тема>.

   Разметка на странице (внутри одного блока с классом pytask):
     <div class="pytask" id="game">
       <div class="task-head"><h3 id="gameStep"></h3><h2 id="ask"></h2></div>
       <p class="task-hint" id="hint"></p>
       <div class="task-grid" id="taskGrid"><pre class="code" id="code"></pre>
         <div><p class="sub" id="answerLabel"></p><div id="answer"></div></div></div>
       <div id="gameResult"></div><button type="button" id="nextBtn" hidden></button>
     </div>
*/
(function () {
  'use strict';
  // Подписи движка (одни на всех страницах с заданиями)
  var UI = {
    ru: {
      codeAria: 'Код программы с номерами строк',
      step: 'Задание {i} из {n}', next: 'Дальше', finish: 'Итог', finishTitle: 'Итог', again: 'Сыграть ещё',
      askOut: 'Что выведет программа?', askBug: 'В какой строке ошибка?', askParsons: 'Собери программу', askTrace: 'Заполни таблицу: что в переменных после каждой строки?',
      hintTrace: 'Выполни программу сам, строка за строкой. Пустая клетка — на этой строке переменной присвоили значение (новое или то же самое): впиши его. «—» — на этой строке переменная не менялась. Отдельный текст пиши без кавычек; список или словарь — как в Python. Enter — следующая клетка.',
      traceLabel: 'Таблица значений', askErr: 'Какую ошибку напишет Python?', hintErr: 'Найди строку, на которой Python остановится, и подумай, что там не так. Типы ошибок — в «Как это работает».', traceLine: '№', traceOut: 'Вывод', traceAria: 'Строка {line}: {v}', askRecap: 'Вспомни прошлые уроки', recapOf: 'Вопрос по уроку {n}',
      hintRecap: 'Вопрос по уроку {n}. Сначала вспомни, потом выбирай.',
      hintOut: 'Сначала подумай, потом выбирай.', keysOut: 'Можно нажать A–{last} на клавиатуре, Enter — проверить.',
      markRight: 'Правильно', markYours: 'Твой ответ', hintVote: 'Голосуйте руками: {l}?', or: 'или',
      hintBug: 'Python остановится на одной из строк. Нажми на неё прямо в коде — или «Ошибки нет».',
      hintParsons: '{g} Нажимай строки по порядку.',
      answerLabel: 'Выбери ответ', bugLabel: 'Или', errChoice: 'Ошибка — программа не запустится',
      lineN: 'Строка {n}', noBug: 'Ошибки нет', bugIs: 'Ошибка в строке {n}. Python напишет <code>{err}</code>.',
      poolLabel: 'Строки (нажми, чтобы добавить)', slot: '— нажми строку —', undo: '← Убрать последнюю', check: 'Проверить',
      rightOrder: 'Правильная программа:', right: 'Верно', wrong: 'Не так',
      finalScore: '<b>{s}</b> из {n}',
      recapTag: 'Повторение', recapType: 'повторение', repeatItem: 'Задание {i}', repeatLinks: 'Тема-ссылка открывает страницу, где её объясняют.', tip: 'Новый приём:', okTopics: 'Верно: {t}.', retry: 'Пройти ошибки ещё раз',
      // Пошаговый показ («Python с нуля»)
      stepStart: 'Python ещё ничего не выполнил. Стрелка ▶ — строка, которую он выполнит следующей.',
      stepNext: 'Шаг {k} из {n}. Следующей Python выполнит строку {line}.',
      stepRet: 'Шаг {k} из {n}. Функция <code>{fn}</code> закончила работу и возвращает <b>{ret}</b>.',
      stepEnd: 'Программа закончилась. Шагов: {n}.',
      varsTitle: 'Переменные', varsEmpty: 'Пока ни одной переменной.', localTitle: 'Внутри функции {fn}()',
      outTitle: 'Вывод (что напечатал print)', outEmpty: 'Пока ничего не напечатано.',
      changed: 'изменилась', appeared: 'появилась',
      panelNote: 'Перед каждым «Шагом» угадай: какая коробка изменится и что напечатается?',
      demoTitle: 'Пример', back: '← Назад', stepBtn: 'Шаг →', reset: 'Сначала', end: 'До конца',
      gameTitle: 'Игра: прочитай код раньше Python',
      gameRules: '8 заданий: «что выведет?», «где ошибка?», «собери программу». За верный ответ — 1 очко, попытка одна. После ответа — объяснение, в конце — итог и темы, которые стоит повторить.',
      pyFinish: 'Итог игры',
      pyAll: 'Все {n} — отлично! Эта тема у тебя в кармане.',
      pySome: 'Неплохо. Пройди ошибки ещё раз или вернись к примерам выше и пошагай их.',
      pyFew: 'Ничего страшного: вернись к примерам выше, пошагай каждый и угадывай следующую строку, прежде чем нажать «Шаг».',
      type_int: 'целое число', type_float: 'дробное число', type_str: 'текст (строка)', type_list: 'список', type_bool: 'да / нет',
      type_NoneType: 'пусто (None)', type_dict: 'словарь', type_function: 'функция', type_DataFrame: 'таблица: строк × столбцов',
      type_Series: 'столбец: сколько значений', type_tuple: 'кортеж', type_file: 'открытый файл', type_Path: 'путь к файлу (Path)',
      type_class: 'класс — чертёж объектов', type_object: 'объект: класс и его атрибуты', type_ndarray: 'массив numpy',
      askPlot: 'Какой график нарисует программа?', hintPlot: 'Представь лист: что по оси x, что по оси y, точки или линия, есть ли подписи. Потом выбирай.',
      plotAlt: 'График, который нарисовал Python', plotChoice: 'Вариант {l}: {alt}',
      writeLooks: 'Мой график такой же', writeLooksDone: '✓ Отмечено: график совпал. Задание решено!', writeLooksNote: 'Картинку в поле не вставить — сравни сам: те же точки или линия, те же подписи осей? Цвета и размер могут немного отличаться.',
      writeOkPlot: 'Похоже на решение! Теперь главная проверка: запусти код в Thonny или Colab. Python должен нарисовать:',
      filesTitle: 'Папка программы', filesNote: 'Эти файлы лежат рядом с программой — так же, как файл рядом с ноутбуком в Colab. Примеры и задания читают их.',
      fileFolder: 'папка {name}', fileImage: 'картинка',
      // «Напиши сам» (H6)
      writeTitle: 'Напиши сам',
      writeRules: 'Здесь код пишешь ты. Сайт не запускает Python, поэтому проверяет похожие ошибки и нужные части программы, а настоящую проверку делает твой Python: запусти код в Thonny или Colab и сравни вывод с тем, что напечатал Python у нас. Thonny — простая программа для Python на компьютере (thonny.org, ставится один раз, работает без интернета); Colab — Python прямо в браузере (нужны интернет и Google-аккаунт).',
      writeTag: 'Задание {i} из {n}', writeOpen: 'Решать', writeGoOn: 'Продолжить', writeAgain: 'Открыть', writeClose: 'Свернуть', writeDone: 'Сверено',
      tocAria: 'Разделы страницы', tocDemo: 'Пример', tocHow: 'Объяснение', tocGame: 'Игра', tocWrite: 'Напиши сам', tocWriteN: 'Напиши сам {d}/{n}',
      writeLevel: 'Уровень', writeLevelNote: '★ — по образцу из урока, ★★ — нужно сообразить, ★★★ — сначала реши на бумаге: что на входе, что на выходе, какие шаги.',
      writeRunsOk: 'Похоже на решение! Теперь главная проверка: запусти программу в Thonny или Colab {n} раза — с каждым набором чисел ниже (вводи их по одному, после каждого — Enter) — и вставь, что напечатал Python. Строки с тем, что ты вводил, можно не стирать: сайт сравнит последние строки.',
      writeRun: 'Запуск {i}: введи {inp}', writeRunWant: 'Python должен напечатать:', writeRunsAll: '✓ Все {n} запуска совпали с настоящим Python. Задание решено!',
      writeRunsOut: 'Вывод эталона (записан настоящим Python) для каждого набора чисел:', writeRunIn: 'Ввод: {inp}', writeCheck: 'Проверить', writeCopy: 'Скопировать код', writeCopied: 'Скопировано',
      writeHint: 'Подсказка: как решать', writeSolution: 'Показать решение', writeSolutionNote: 'Сначала попробуй сам — так запоминается лучше.',
      writeKeys: 'Отступ — 4 пробела. После строки с двоеточием Enter сам ставит отступ, а чтобы выйти из блока (например, к <code>else</code>), нажми Backspace — он уберёт все 4 пробела. Tab — отступ; Esc, потом Tab — выйти из поля.', writeAria: 'Твой код, задание {i}',
      writeEmpty: 'Поле пустое — напиши программу.',
      writeSyntax: 'Строка {n}: {msg}', writeNeedTitle: 'Что должно быть в программе',
      writeOk: 'Похоже на решение! Теперь главная проверка: запусти код в Thonny или Colab. Python должен напечатать:',
      writeNotYet: 'Пока не всё. Поправь отмеченное и нажми «Проверить» ещё раз.',
      writePaste: 'Вставь сюда, что напечатал твой Python', writeCompare: 'Сравнить',
      writeSame: '✓ Совпало с выводом настоящего Python. Задание решено!',
      writeDiff: 'Не совпало в строке {n}: ожидалось «{a}», у тебя «{b}».', writeDiffLen: 'Не совпало: строк должно быть {a}, у тебя {b}.',
      writeOut: 'Вывод эталона (записан настоящим Python):',
      syn_colon: 'в конце этой строки нужно двоеточие <code>:</code>',
      syn_indent: 'после строки с двоеточием следующая строка должна начинаться с отступа (4 пробела)',
      syn_align: '<code>{kw}</code> стоит не под своим <code>{op}</code>: пиши его ровно под <code>{op}</code>, с тем же отступом (Backspace убирает 4 пробела)',
      syn_extra: 'лишний отступ: строка сдвинута вправо, хотя строка выше не кончается двоеточием',
      syn_afterReturn: 'после <code>return</code> функция уже закончила работу — эта строка не выполнится. Если она должна идти после функции, убери у неё отступ',
      syn_case: 'Python различает большие и маленькие буквы: пиши <code>{w}</code>, а не <code>{W}</code>',
      syn_eq: 'в условии сравнивают двумя знаками <code>==</code>, один <code>=</code> — это «положить в переменную»',
      syn_printParen: 'у <code>print</code> скобки обязательны: <code>print(...)</code>',
      syn_quotes: 'кавычки “ ” из Word или мессенджера Python не понимает — набери обычные <code>"</code>',
      syn_open: 'не хватает закрывающей скобки <code>{c}</code>', syn_close: 'лишняя закрывающая скобка <code>{c}</code>',
      syn_string: 'текст в кавычках не закрыт',
      syn_name: 'имени <code>{w}</code> Python не знает: опечатка, забыты кавычки (<code>"{w}"</code>) или переменная заводится только ниже',
      syn_bool: 'пиши <code>{W}</code> с большой буквы: <code>True</code>, <code>False</code>, <code>None</code>',
      syn_self: 'внутри метода пиши <code>self.{w}</code>: просто <code>{w}</code> здесь — новая переменная, которой ещё нет',
      chk_assign: 'переменная: <code>имя = значение</code>', chk_print: 'печать: <code>print(...)</code>', chk_plus: 'сложение <code>+</code>',
      chk_if: 'условие <code>if ...:</code>', chk_elif: 'ещё одно условие <code>elif ...:</code>', chk_else: 'ветка <code>else:</code>',
      chk_list: 'список в квадратных скобках', chk_len: '<code>len(...)</code> — сколько элементов', chk_max: '<code>max(...)</code> — самое большое',
      chk_append: '<code>.append(...)</code> — добавить в конец', chk_for: 'цикл <code>for ... in ...:</code>', chk_range: '<code>range(...)</code>',
      chk_def: 'функция <code>def имя(...):</code>', chk_return: '<code>return</code> внутри функции',
      chk_pandas: '<code>import pandas as pd</code>', chk_frame: 'таблица <code>pd.DataFrame(...)</code>', chk_mean: '<code>.mean()</code> — среднее',
      chk_dict: 'словарь <code>{"ключ": значение}</code>', chk_key: 'значение по ключу <code>p["ключ"]</code>',
      chk_open: '<code>open(...)</code>', chk_utf8: '<code>encoding="utf-8"</code>', chk_jsonload: '<code>json.load(...)</code>',
      chk_try: '<code>try:</code>', chk_except: '<code>except ...:</code>',
      chk_class: 'класс <code>class Имя:</code>', chk_init: '<code>def __init__(self, ...)</code>', chk_self: 'атрибут <code>self.имя = ...</code>',
      ban_sum: 'без готовой <code>sum()</code> — посчитай циклом', ban_manyprint: 'один <code>print</code> внутри цикла, а не пять',
      ban_literal: 'ответ посчитан, а не напечатан готовым текстом',
      chk_while: 'цикл <code>while ...:</code>', chk_break: '<code>break</code> — выйти из цикла', ban_break: 'без <code>break</code>', chk_continue: '<code>continue</code> — к следующему шагу цикла', chk_forIn: 'цикл <code>for ... in ...:</code>', chk_nestedFor: 'цикл внутри цикла: <code>for</code> в теле <code>for</code>', ban_nestedFor: 'без цикла внутри цикла', chk_random: 'случайное число: <code>random.randint(...)</code>', ban_while: 'без <code>while</code> — здесь нужен <code>for</code>',
      chk_input: 'ввод: <code>input()</code>', chk_intInput: 'число из ввода: <code>int(input())</code> — <code>input</code> всегда даёт текст',
      chk_floordiv: 'целая часть от деления: <code>//</code>', chk_mod: 'остаток: <code>%</code>', chk_round: '<code>round(...)</code>',
      ban_strDigits: 'цифры — арифметикой (<code>//</code> и <code>%</code>), а не через текст <code>str(...)</code>',
      chk_text: 'текст — в кавычках: <code>name = "Gentoo"</code>', chk_range2: '<code>range(1, 6)</code> — два числа: с чего начать и где остановиться (не включая)',
      ban_printInLoop: '<code>print(total)</code> — после цикла, без отступа: иначе он напечатает сумму на каждом шаге',
      chk_range16: '<code>range(1, 6)</code>: с 1 до 6, сама 6 не входит — так напечатается и 5',
      ban_totalInLoop: 'копилка <code>total = 0</code> — до цикла: внутри она обнуляется на каждом шаге',
      chk_printTotal: 'после цикла, без отступа, — <code>print(total)</code>: печатаем копилку, а не последнюю массу',
      ban_quotedName: 'имя переменной в <code>print</code> — без кавычек: <code>print("name")</code> напечатает слово name',
      ban_objInClass: 'объект и <code>print</code> — после класса, без отступа: иначе они окажутся внутри класса'
    }
  };
  function U(k, v) { return MLViz.t(UI, k, v); }
  function el(id) { return document.getElementById(id); }
  function esc(s) { return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'); }

  // Подсветка Python: ключевые слова, строки, числа, встроенные функции, комментарии.
  // Цвета пастельные и только внутри кода — интерфейс и данные ими не красим
  var HL = /(f?"[^"]*"|'[^']*')|(#.*$)|\b(def|return|if|elif|else|for|in|while|not|is|and|or|None|True|False|import|from|as|try|except|finally|raise|with|break|continue)\b|\b(print|len|abs|sorted|sum|range|min|max|round|float|int|str|list|zip|type|input)\b(?=\()|\b(\d+(?:\.\d+)?)\b/g;
  function hl(line) {
    var out = '', last = 0, m;
    HL.lastIndex = 0;
    while ((m = HL.exec(line))) {
      out += esc(line.slice(last, m.index));
      var cls = m[1] ? 's' : m[2] ? 'c' : m[3] ? 'k' : m[4] ? 'f' : 'n';
      out += '<span class="tok-' + cls + '">' + esc(m[0]) + '</span>';
      last = m.index + m[0].length;
    }
    return out + esc(line.slice(last));
  }
  function lineHtml(text, i) { return '<span class="no">' + (i + 1) + '</span><span>' + hl(text) + '</span>'; }
  // Код с номерами строк: в заданиях «найди ошибку» номер строки — это ответ
  function codeHtml(code) {
    return code.split('\n').map(function (l, i) { return '<span class="ln">' + lineHtml(l, i) + '</span>'; }).join('');
  }
  // Вывод программы: текст + картинки графиков. Метку [[img:хеш]] сборка печатает там, где программа вызвала plt.show();
  // сами PNG — в data/pyimgs.js (window.PYIMGS[страница])
  var IMG_LINE = /^\[\[img:([0-9a-f]{10})\]\]$/;
  function imgSrc(imgs, h) { return 'data:image/png;base64,' + ((imgs || {})[h] || ''); }
  function outHtml(text, imgs) {
    return String(text).replace(/\n$/, '').split('\n').map(function (l) {
      var m = IMG_LINE.exec(l);
      return m ? '<img class="py-plot" src="' + imgSrc(imgs, m[1]) + '" alt="' + U('plotAlt') + '">' : esc(l);
    }).join('\n').replace(/\n?(<img[^>]*>)\n?/g, '$1');
  }
  function onlyPictures(text) { var a = String(text).trim().split('\n'); return a.length > 0 && a.every(function (l) { return IMG_LINE.test(l); }); }
  function verdict(ok, body) {
    return '<div class="verdict ' + (ok ? 'ok' : 'no') + '"><span class="mark" aria-hidden="true">' + (ok ? '✓' : '✕') + '</span>' +
      '<div><b class="v">' + U(ok ? 'right' : 'wrong') + '</b>' + body + '</div></div>';
  }

  // o.T(k, v)        — тексты страницы (x_<id>, g_<id>, topic_<тема>)
  // o.list()         — все задания текущего набора (урока или страницы)
  // o.rand           — генератор случайных чисел (MLViz.rng)
  // o.finalMsg(q)    — фраза под счётом в итоге
  // o.finalLink()    — { href, text } ссылки в итоге (например, «К уроку 5») или null, по желанию
  // o.topicHref(t)   — адрес страницы, где повторить тему задания t, или '' (кружки «Повтори» в итоге), по желанию
  // o.subtitle()     — строка под вопросом («Python-разминка · Урок 5»), по желанию
  // o.finishTitle    — заголовок итога, по желанию
  function game(o) {
    var T = o.T, rand = o.rand, retryIdx = null, pendingRetry = false;
    var pick = null;   // «Что выведет?» текущего задания: выбор клавишами A–D, Enter — проверить
    el('code').setAttribute('aria-label', U('codeAria'));
    function tasks() {
      var all = o.list();
      return retryIdx ? retryIdx.map(function (i) { return all[i]; }) : all;
    }
    // Вопрос-повторение (трек «Основы Python», поле recap): тема — его урок, «Повтори» ведёт на него
    function recapItem(t) {
      return t.recap ? (window.CATALOG || []).reduce(function (f, ph) { return f || ph.items.filter(function (x) { return x.id === t.recap; })[0]; }, null) : null;
    }
    function topicName(t) {
      var it = recapItem(t);
      return it ? MLViz.lessonLabel(it) + ' · ' + (it.title[MLViz.lang] || it.title.ru) : T('topic_' + t.topic);
    }
    function topicsOf(list) {
      var seen = [], names = [];
      list.forEach(function (t) { if (seen.indexOf(t.topic) === -1) { seen.push(t.topic); names.push(topicName(t)); } });
      return names.join(', ');
    }
    function layout() { el('taskGrid').classList.remove('wide', 'plots-row'); el('code').hidden = false; pick = null; }

    // «Что выведет?»: код слева, варианты справа. Сначала выбор (рамка .is-selected), потом «Проверить» —
    // ответ не засчитывается от случайного касания. Клавиши: A–D выбрать, Enter проверить
    var LETTERS = 'ABCDEFGHI';
    // Тот же выбор — и для вопроса по прошлому уроку (type 'recap'): кода нет, вопрос и варианты — тексты страницы
    function roundOut(q, t) {
      layout();
      var recap = t.type === 'recap';
      var errq = t.type === 'errname';   // варианты — названия ошибок
      var plot = t.type === 'plot';       // варианты — картинки графиков (нарисовал matplotlib)
      el('ask').textContent = recap ? T('q_' + t.id) : U(errq ? 'askErr' : plot ? 'askPlot' : 'askOut');
      el('answerLabel').textContent = U('answerLabel');
      el('code').innerHTML = recap ? '' : codeHtml(t.code);
      if (recap) { el('code').hidden = true; el('taskGrid').classList.add('wide'); }
      if (plot) el('taskGrid').classList.add('plots-row');   // на проекторе — код сверху, картинки в ряд на всю ширину
      var choices = recap ? T('c_' + t.id).split('|') : t.choices;
      var opts = MLViz.shuffle(choices.map(function (c, k) { return { v: c, ok: k === 0 }; }), rand);
      var box = el('answer');
      box.className = 'out-answer';
      // Про клавиши говорим только там, где есть клавиатура
      var keys = !window.matchMedia('(pointer: coarse)').matches;
      // На проекторе отвечает класс: «Голосуйте руками: A, B, C или D?», учитель выбирает вариант большинства
      var ls = LETTERS.slice(0, opts.length).split('');
      el('hint').innerHTML = tipHtml(t) + esc(MLViz.isProjector() ? U('hintVote', { l: ls.slice(0, -1).join(', ') + ' ' + U('or') + ' ' + ls[ls.length - 1] }) :
        recap ? U('hintRecap', { n: t.lesson }) : U(errq ? 'hintErr' : plot ? 'hintPlot' : 'hintOut'));
      box.innerHTML = '<div class="choices mono' + (recap ? ' prose' : '') + (plot ? ' plots' : '') + '"></div>' +
        '<div class="row check-row"><button type="button" class="primary" id="checkBtn" disabled>' + U('check') + '</button></div>' +
        (keys ? '<p class="note keys-note">' + U('keysOut', { last: LETTERS[opts.length - 1] }) + '</p>' : '');
      var list = box.firstChild, checkBtn = el('checkBtn'), picked = -1, done = false;
      var btns = opts.map(function (x, k) {
        var b = document.createElement('button');
        b.type = 'button'; b.setAttribute('aria-pressed', 'false');
        // подпись картинки — a_<id>_<номер варианта до перемешивания> в STR страницы
        var alt = plot ? T('a_' + t.id + '_' + choices.indexOf(x.v)) : '';
        if (plot) b.setAttribute('aria-label', U('plotChoice', { l: LETTERS[k], alt: alt }));
        b.innerHTML = '<span class="lbl">' + (plot ? '<img class="py-plot" src="' + imgSrc(o.imgs, x.v) + '" alt="">' : x.v === '!err' ? esc(U('errChoice')) : esc(x.v).replace(/\n/g, '<br>')) + '</span>' +
          '<span class="key" aria-hidden="true">' + LETTERS[k] + '</span>';
        b.addEventListener('click', function () { select(k); });
        list.appendChild(b);
        return b;
      });
      function select(k) {
        if (done) return;
        picked = k;
        btns.forEach(function (b, j) { b.classList.toggle('is-selected', j === k); b.setAttribute('aria-pressed', j === k ? 'true' : 'false'); });
        checkBtn.disabled = false;
      }
      function check() {
        if (done || picked < 0) return;
        done = true;
        var ok = opts[picked].ok;
        btns.forEach(function (b, j) {
          b.disabled = true; b.classList.remove('is-selected'); b.removeAttribute('aria-pressed');
          var m = opts[j].ok ? 'markRight' : j === picked ? 'markYours' : '';
          if (!m) return;
          b.classList.add(opts[j].ok ? 'right' : 'wrong');
          b.querySelector('.key').outerHTML = '<span class="mark">' + MLViz.icon(opts[j].ok ? 'check' : 'close') + U(m) + '</span>';
        });
        checkBtn.parentNode.hidden = true;   // после ответа главная кнопка — «Дальше»
        var kn = box.querySelector('.keys-note'); if (kn) kn.hidden = true;
        q.data.res[q.i] = ok;
        q.answer(ok ? 1 : 0, verdict(ok, T('x_' + t.id)));
      }
      checkBtn.addEventListener('click', check);
      pick = { select: select, check: check, n: opts.length, btns: btns, done: function () { return done; } };
    }
    document.addEventListener('keydown', function (e) {
      if (!pick || pick.done() || e.ctrlKey || e.altKey || e.metaKey) return;
      if (/^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName || '') || !el('game').offsetParent) return;
      if (e.key === 'Enter') {
        // Enter на «Дальше» или ссылке работает как обычно; на варианте или вне кнопок — проверить
        if (e.target.closest && e.target.closest('a, button') && pick.btns.indexOf(e.target) === -1) return;
        e.preventDefault(); pick.check(); return;
      }
      // По коду клавиши, а не по букве: на русской раскладке A — это «ф»
      var k = /^Key[A-I]$/.test(e.code) ? LETTERS.indexOf(e.code.slice(3)) : '123456789'.indexOf(e.key);
      if (k < 0 || k >= pick.n) return;
      e.preventDefault(); pick.select(k);
    });
    // «Новый приём: …» — приём, которого не было на страницах «Python с нуля» (REVIEW5 S6).
    // Текст — tip_<id> в STR страницы, по желанию; нет ключа — нет строки
    function tipHtml(t) {
      var k = 'tip_' + t.id, s = T(k);
      var rc = recapItem(t) ? '<span class="task-tip"><b>' + U('recapTag') + '</b> ' + esc(topicName(t)) + '</span>' : '';
      return rc + (s && s !== k ? '<span class="task-tip"><b>' + U('tip') + '</b> ' + s + '</span>' : '');
    }
    // «Трассировка» (трек «Основы Python»): ученик сам заполняет таблицу — что лежит в переменных после каждой строки.
    // Строки таблицы и значения записал настоящий Python (tools/build_base.py). Пустая клетка — переменная изменилась
    // на этой строке (впиши новое значение), «—» — не изменилась; часть клеток (простое присваивание числа) уже заполнена
    function traceNorm(s) { return String(s).trim().replace(/^(['"])(.*)\1$/, '$2').replace(/\s+/g, ' '); }
    function roundTrace(q, t) {
      layout();
      el('ask').textContent = T('askTrace') !== 'askTrace' ? T('askTrace') : U('askTrace');   // свой вопрос страницы (Б 01: переменных нет)
      el('hint').innerHTML = tipHtml(t) + (T('hintTrace') !== 'hintTrace' ? T('hintTrace') : U('hintTrace'));
      el('answerLabel').textContent = U('traceLabel');
      el('code').innerHTML = codeHtml(t.code);
      var box = el('answer'), done = false, inputs = [];
      box.className = 'trace-answer';
      var head = '<tr><th scope="col">' + U('traceLine') + '</th>' + t.vars.map(function (v) { return '<th scope="col"><code>' + esc(v) + '</code></th>'; }).join('') +
        (t.printed ? '<th scope="col">' + U('traceOut') + '</th>' : '') + '</tr>';
      // Ширина поля — по самому длинному значению столбца: список или словарь не прячется за краем клетки (на телефоне таблица листается вбок)
      var widths = [];
      t.rows.forEach(function (r) { r.cells.concat(t.printed ? [r.out] : []).forEach(function (c, ci) { if (c) widths[ci] = Math.max(widths[ci] || 0, traceNorm(c.v).length); }); });
      var body = t.rows.map(function (r, ri) {
        var cells = r.cells.concat(t.printed ? [r.out] : []);
        return '<tr><th scope="row">' + r.line + '</th>' + cells.map(function (c, ci) {
          if (c == null) return '<td class="same">—</td>';
          if (c.given) return '<td class="given">' + esc(traceNorm(c.v)) + '</td>';
          var name = ci < t.vars.length ? t.vars[ci] : U('traceOut');
          return '<td><input type="text" class="trace-in"' + (widths[ci] > 4 ? ' style="min-width: calc(' + (widths[ci] + 1) + 'ch + 16px)"' : '') + ' data-r="' + ri + '" data-c="' + ci + '" autocomplete="off" autocapitalize="off" spellcheck="false" aria-label="' +
            U('traceAria', { line: r.line, v: esc(name) }) + '"></td>';
        }).join('') + '</tr>';
      }).join('');
      box.innerHTML = '<div class="tbl-wrap"><table class="trace-tbl"><thead>' + head + '</thead><tbody>' + body + '</tbody></table></div>' +
        '<div class="row check-row"><button type="button" class="primary" id="checkBtn">' + U('check') + '</button></div>';
      inputs = [].slice.call(box.querySelectorAll('.trace-in'));
      if (MLViz.scrollHint) MLViz.scrollHint(box.querySelector('.tbl-wrap'));   // «листай её вбок», если таблица шире экрана
      function want(inp) { var r = t.rows[+inp.dataset.r], c = +inp.dataset.c; return c < t.vars.length ? r.cells[c].v : r.out.v; }
      function check() {
        if (done) return;
        done = true;
        var ok = true;
        inputs.forEach(function (inp) {
          // Сравнение терпит пробелы у запятых и скобок и вид кавычек: [1,2] = [1, 2], ["а"] = ['а'] (списки, блок 5)
          var cmpNorm = function (s) { return traceNorm(s).replace(/"/g, "'").replace(/\s*([,:\[\]\(\)\{\}])\s*/g, '$1'); };
          var w = cmpNorm(want(inp)), good = cmpNorm(inp.value) === w;
          if (!good) ok = false;
          inp.disabled = true;
          var td = inp.parentNode;
          td.classList.add(good ? 'right' : 'wrong');
          if (!good) td.insertAdjacentHTML('beforeend', '<span class="trace-want">' + MLViz.icon('check') + esc(traceNorm(want(inp))) + '</span>');
        });
        el('checkBtn').parentNode.hidden = true;   // после ответа главная кнопка — «Дальше»
        q.data.res[q.i] = ok;
        q.answer(ok ? 1 : 0, verdict(ok, T('x_' + t.id)));
      }
      el('checkBtn').addEventListener('click', check);
      // Enter в клетке — к следующей клетке, в последней — проверить
      inputs.forEach(function (inp, k) {
        inp.addEventListener('keydown', function (e) {
          if (e.key !== 'Enter') return;
          e.preventDefault();
          if (k < inputs.length - 1) inputs[k + 1].focus(); else check();
        });
      });
    }
    // «В какой строке ошибка?»: строки кода — сами кнопки
    function roundBug(q, t) {
      layout();
      el('ask').textContent = U('askBug');
      el('hint').innerHTML = tipHtml(t) + esc(U('hintBug'));
      el('answerLabel').textContent = U('bugLabel');
      var code = el('code'), lines = t.code.split('\n'), done = false, noBtn;
      code.innerHTML = '';
      function finish(pickedLine) {
        if (done) return;
        done = true;
        var ok = pickedLine === t.line;
        code.querySelectorAll('button.ln').forEach(function (b) {
          b.disabled = true;
          if (+b.dataset.n === t.line) b.classList.add('is-right');
          else if (+b.dataset.n === pickedLine) b.classList.add('is-wrong');
        });
        noBtn.disabled = true;
        if (pickedLine === 0) noBtn.classList.add('wrong');
        q.data.res[q.i] = ok;
        q.answer(ok ? 1 : 0, verdict(ok, U('bugIs', { n: t.line, err: t.err }) + ' ' + T('x_' + t.id)));
      }
      lines.forEach(function (l, i) {
        if (!l.trim()) { code.insertAdjacentHTML('beforeend', '<span class="ln">' + lineHtml('', i) + '</span>'); return; }
        var b = document.createElement('button');
        b.type = 'button'; b.className = 'ln'; b.dataset.n = i + 1;
        b.setAttribute('aria-label', U('lineN', { n: i + 1 }) + ': ' + l.trim());
        b.innerHTML = lineHtml(l, i);
        b.addEventListener('click', function () { finish(i + 1); });
        code.appendChild(b);
      });
      var box = el('answer');
      box.className = '';
      box.innerHTML = '';
      noBtn = document.createElement('button');
      noBtn.type = 'button'; noBtn.textContent = U('noBug');
      noBtn.addEventListener('click', function () { finish(0); });
      box.appendChild(noBtn);
    }
    // «Собери программу»: слева — нумерованные строки программы, справа — строки, которые нажимают по порядку
    function roundParsons(q, t) {
      layout();
      el('ask').textContent = U('askParsons');
      el('hint').innerHTML = tipHtml(t) + U('hintParsons', { g: T('g_' + t.id) });
      el('answerLabel').textContent = U('poolLabel');
      var n = t.lines.length, built = [], pool, done = false;
      function isValid(order) { return t.orders.some(function (x) { return x.join() === order.join(); }); }
      // Перемешиваем так, чтобы строки не стояли сразу в верном порядке
      do { pool = MLViz.shuffle(MLViz.range(0, n - 1, 1), rand); } while (isValid(pool));
      var box = el('answer');
      box.className = 'parsons';
      box.innerHTML = '<div class="lines" id="pool"></div>' +
        '<div class="row check-row"><button type="button" id="undoBtn">' + U('undo') + '</button>' +
        '<button type="button" class="primary" id="checkBtn" disabled>' + U('check') + '</button></div>';
      function draw() {
        var code = el('code'), pEl = el('pool');
        code.innerHTML = ''; pEl.innerHTML = '';
        for (var i = 0; i < n; i++) {
          if (i < built.length) {
            var b = document.createElement('button');
            b.type = 'button'; b.className = 'ln'; b.disabled = done;
            b.innerHTML = lineHtml(t.lines[built[i]], i);
            b.addEventListener('click', (function (pos) { return function () { built.splice(pos, 1); draw(); }; })(i));
            code.appendChild(b);
          } else {
            code.insertAdjacentHTML('beforeend', '<span class="ln slot"><span class="no">' + (i + 1) + '</span><span>' + U('slot') + '</span></span>');
          }
        }
        pool.forEach(function (k) {
          if (built.indexOf(k) !== -1) return;
          var b = document.createElement('button');
          b.type = 'button'; b.textContent = t.lines[k]; b.disabled = done;
          b.addEventListener('click', function () { built.push(k); draw(); });
          pEl.appendChild(b);
        });
        el('checkBtn').disabled = done || built.length < n;
        el('undoBtn').disabled = done || !built.length;
        el('checkBtn').parentNode.hidden = done;   // после ответа главная кнопка — «Дальше»
      }
      el('undoBtn').addEventListener('click', function () { built.pop(); draw(); });
      el('checkBtn').addEventListener('click', function () {
        if (built.length < n) return;
        var ok = isValid(built);
        done = true; draw();
        q.data.res[q.i] = ok;
        q.answer(ok ? 1 : 0, verdict(ok, (ok ? '' : U('rightOrder') + '<pre class="code">' + codeHtml(t.lines.join('\n')) + '</pre>') + T('x_' + t.id)));
      });
      draw();
    }

    // Итог: счёт, «Повтори» с заданиями, где ошибся, и кнопки. Главная кнопка одна:
    // есть ошибки — «Пройти ошибки ещё раз», нет — «К уроку N» (или «Сыграть ещё», если урока нет)
    function typeLabel(t) {
      if (t.recap) return U('recapType');
      return t.type === 'recap' ? U('recapOf', { n: t.lesson }) : U(t.type === 'out' ? 'askOut' : t.type === 'plot' ? 'askPlot' : t.type === 'errname' ? 'askErr' : t.type === 'bug' ? 'askBug' : t.type === 'trace' ? 'traceLabel' : 'askParsons');
    }
    function finalHtml(q) {
      var list = tasks(), all = o.list(), missed = [], good = [], links = 0;
      var items = list.map(function (t, i) {
        if (q.data.res[i]) { good.push(t); return ''; }
        missed.push(i);
        // o.topicHref(t) — куда идти повторять тему (разминка: страница «Python с нуля» или урок); нет — просто название
        var href = recapItem(t) ? '../' + t.recap + '/index.html' : o.topicHref ? o.topicHref(t) : '', name = esc(topicName(t));
        if (href) links++;
        return '<li><span class="n">' + missed.length + '</span><div><b>' + (href ? '<a href="' + href + '">' + name + '</a>' : name) + '</b>' +
          '<small>' + U('repeatItem', { i: i + 1 }) + ' · ' + typeLabel(t) + '</small></div></li>';
      }).join('');
      q.data.missed = missed.map(function (i) { return all.indexOf(list[i]); });
      // «Верно» — только темы, где не было ни одной ошибки (иначе тема окажется и в «Повтори», и в «Верно»)
      var missedTopics = missed.map(function (i) { return list[i].topic; });
      // Итог полной игры (не «Пройти ошибки ещё раз») — для отчёта учителю: счёт и названия тем с ошибками
      if (o.onResult && !retryIdx) o.onResult({ s: q.score, n: q.n, miss: missed.map(function (i) { return list[i]; }).filter(function (t, j, a) { return a.map(function (x) { return x.topic; }).indexOf(t.topic) === j; }).map(topicName) });
      var goodOnly = good.filter(function (t) { return missedTopics.indexOf(t.topic) === -1; });
      var link = o.finalLink ? o.finalLink(q) : null;
      var linkHtml = function (cls) { return '<a class="btn' + cls + '" href="' + link.href + '">' + esc(link.text) + '</a>'; };
      var again = function (cls) { return '<button type="button" class="again' + cls + '">' + MLViz.icon('retry') + U('again') + '</button>'; };
      var acts = missed.length && link && o.linkFirst
        ? linkHtml(' primary') + '<button type="button" id="retryBtn">' + MLViz.icon('retry') + U('retry') + '</button>'
        : missed.length
        ? '<button type="button" class="primary" id="retryBtn">' + MLViz.icon('retry') + U('retry') + '</button>' + (link ? linkHtml('') : again(''))
        : link ? linkHtml(' primary') + again('') : again(' primary');
      return '<div class="final"><div class="final-main">' +
          '<div class="score">' + U('finalScore', { s: q.score, n: q.n }) + '</div><p class="final-msg">' + o.finalMsg(q) + '</p>' +
          (o.subtitle ? '<p class="note">' + o.subtitle() + '</p>' : '') +
          '<div class="row final-actions">' + acts + '</div>' +
        '</div>' + (missed.length || goodOnly.length ? '<div>' +
          (missed.length ? '<h3 class="repeat-title">' + U('repeatTitle') + '</h3><ol class="repeat-list">' + items + '</ol>' +
            (links ? '<p class="note">' + U('repeatLinks') + '</p>' : '') : '') +
          (goodOnly.length ? '<p class="note">' + U('okTopics', { t: topicsOf(goodOnly) }) + '</p>' : '') +
        '</div>' : '') + '</div>';
    }

    var g = MLViz.quiz({
      box: el('game'), pass: o.pass, passRule: o.passRule,
      rounds: function () { return tasks().length; },
      text: {
        step: function (q) { return U('step', { i: q.i + 1, n: q.n }); },
        next: U('next'), finish: U('finish'), again: U('again'), finishTitle: o.finishTitle || U('finishTitle'),
        final: finalHtml,
        actions: function () { return ''; }   // кнопки итога — внутри finalHtml, рядом со счётом
      },
      start: function (q) {
        if (!pendingRetry) retryIdx = null;
        pendingRetry = false;
        q.data.res = [];
      },
      round: function (q) {
        var t = tasks()[q.i];
        // Проектор: «Задание 3 из 8» и «Python-разминка · Урок 5» — в полосе вместо шапки
        if (o.subtitle) MLViz.setBar(U('step', { i: q.i + 1, n: q.n }), o.subtitle());
        if (t.type === 'out' || t.type === 'recap' || t.type === 'errname' || t.type === 'plot') roundOut(q, t);
        else if (t.type === 'bug') roundBug(q, t);
        else if (t.type === 'trace') roundTrace(q, t);
        else roundParsons(q, t);
      },
      onEnd: function (q) {
        pick = null;
        if (o.subtitle) MLViz.setBar(o.finishTitle || U('finishTitle'), o.subtitle());
        // В итоге остаётся только блок итога: бирка «Итог» в нём, повторять её в шапке задания не нужно
        head.hidden = true; el('hint').textContent = '';
        el('taskGrid').hidden = true;
        var rb = el('retryBtn');
        if (rb) rb.addEventListener('click', function () {
          retryIdx = q.data.missed; pendingRetry = true;
          g.start();
        });
      }
    });
    // Шапка задания: бирка «Задание 3 из 8» и полоса прогресса в одной строке, под ними вопрос и подпись
    var head = el('ask').parentNode, tagRow = document.createElement('div');
    tagRow.className = 'task-tagrow';
    head.insertBefore(tagRow, head.firstChild);
    tagRow.appendChild(el('gameStep'));
    tagRow.appendChild(head.querySelector('.game-progress'));
    if (o.subtitle) {
      el('game').classList.add('has-bar');
      var sub = document.createElement('p');
      sub.className = 'task-sub'; sub.textContent = o.subtitle();
      head.appendChild(sub);
    }
    function show() { head.hidden = false; el('taskGrid').hidden = false; }
    // Новый раунд или новая игра — шапка и сетка задания снова видны
    el('nextBtn').addEventListener('click', show, true);
    var start0 = g.start;
    g.start = function () { show(); start0(); };
    g.topicsOf = topicsOf;
    return g;
  }

  // ---------- Пошаговый показ программы: как отладчик, но шаги заранее записал настоящий Python ----------
  // Шаг = состояние ПЕРЕД строкой steps[i].line: переменные, напечатанное; последний шаг (line 0) — итог.
  // Шаг с ret — функция закончила работу и возвращает значение.
  function stepper(o) {
    var demo = null, i = 0, T = o.T;
    function varsHtml(list, prev) {
      if (!list.length) return '<p class="note">' + U('varsEmpty') + '</p>';
      return '<ul class="py-vars">' + list.map(function (v) {
        var old = null;
        (prev || []).forEach(function (p) { if (p[0] === v[0]) old = p; });
        var ch = prev && (!old || old[1] !== v[1]);
        return '<li' + (ch ? ' class="changed"' : '') + '><span class="name">' + esc(v[0]) + '</span>' +
          '<span class="val">' + (v[2] === 'function' ? '' : esc(v[1])) + '</span>' +
          '<span class="type">' + U('type_' + v[2]) + (ch ? ' · ' + U(old ? 'changed' : 'appeared') : '') + '</span></li>';
      }).join('') + '</ul>';
    }
    function draw() {
      var st = demo.steps[i], prev = i > 0 ? demo.steps[i - 1] : null, n = demo.steps.length - 1;
      var cur = st.line, was = prev && !prev.ret ? prev.line : 0;
      el('demoCode').innerHTML = demo.code.split('\n').map(function (l, k) {
        var ln = k + 1, cls = ln === cur ? ' cur' : ln === was ? ' was' : '';
        return '<span class="ln' + cls + '"><span class="no">' + (ln === cur ? '▶ ' : '') + ln + '</span><span>' + hl(l) + '</span></span>';
      }).join('');
      el('stepInfo').innerHTML = i === 0 ? U('stepStart')
        : st.line === 0 ? U('stepEnd', { n: n })
        : st.ret != null ? U('stepRet', { k: i, n: n, fn: esc(st.local.fn), ret: esc(st.ret) })
        : U('stepNext', { k: i, n: n, line: st.line });
      // Подсветка «изменилась» — только для одной и той же области (снаружи / внутри функции)
      var pl = prev && prev.local && st.local && prev.local.fn === st.local.fn ? prev.local.vars : null;
      el('vars').innerHTML = varsHtml(st.vars, prev ? prev.vars : null) +
        (st.local ? '<p class="sub py-local">' + U('localTitle', { fn: esc(st.local.fn) }) + '</p>' + varsHtml(st.local.vars, pl) : '');
      var out = el('out');
      if (st.out) out.innerHTML = outHtml(st.out, o.imgs); else out.textContent = U('outEmpty');
      out.classList.toggle('empty', !st.out);
      el('backBtn').disabled = i === 0;
      el('stepBtn').disabled = el('endBtn').disabled = i === n;
      el('resetBtn').disabled = i === 0;
    }
    function pick(k) {
      demo = o.demos[k]; i = 0;
      MLViz.setPressed(el('demoSeg'), function (b) { return +b.dataset.k === k; });
      el('demoCap').innerHTML = T('ex_' + demo.id);
      draw();
    }
    o.demos.forEach(function (d, k) {
      var b = document.createElement('button');
      b.type = 'button'; b.dataset.k = k; b.textContent = T('exb_' + d.id);
      b.addEventListener('click', function () { pick(k); });
      el('demoSeg').appendChild(b);
    });
    el('stepBtn').addEventListener('click', function () { if (i < demo.steps.length - 1) { i++; draw(); } });
    el('backBtn').addEventListener('click', function () { if (i > 0) { i--; draw(); } });
    el('resetBtn').addEventListener('click', function () { i = 0; draw(); });
    el('endBtn').addEventListener('click', function () { i = demo.steps.length - 1; draw(); });
    el('varsTitle').textContent = U('varsTitle');
    el('outTitle').textContent = T('outTitle') !== 'outTitle' ? T('outTitle') : U('outTitle');   // страница с графиками — своя подпись
    // Телефон и планшет: кнопки «Назад / Шаг» — сразу под кодом. Иначе панель стоит под кодом,
    // и после «Шаг» стрелка ▶ в коде уходит за экран. На широком экране кнопки — в панели
    var btnRow = el('stepBtn').parentNode, home = btnRow.parentNode, homeNext = btnRow.nextSibling, codeStage = el('demoCode').parentNode;
    function placeButtons() {
      if (window.innerWidth <= 900) { if (btnRow.parentNode !== codeStage) codeStage.appendChild(btnRow); }
      else if (btnRow.parentNode !== home) home.insertBefore(btnRow, homeNext);
    }
    placeButtons();
    window.addEventListener('resize', placeButtons);
    pick(0);
    return { pick: pick, state: function () { return { demo: demo.id, i: i }; } };
  }

  // Папка программы (страница «Файлы и пути»): файлы в корне — карточкой с содержимым,
  // подпапка — одной карточкой со списком имён (картинки пустые, их содержимое не показываем)
  function filesBox(files) {
    var root = [], dirs = {};
    files.forEach(function (f) {
      var k = f[0].indexOf('/');
      if (k < 0) root.push(f);
      else (dirs[f[0].slice(0, k)] = dirs[f[0].slice(0, k)] || []).push([f[0].slice(k + 1), f[1]]);
    });
    el('filesTitle').textContent = U('filesTitle');
    el('filesNote').textContent = U('filesNote');
    el('files').innerHTML = root.map(function (f) {
      var text = f[1].replace(/\n$/, ''), py = /\.py$/.test(f[0]);   // свой модуль (api.py) — на всю ширину и с подсветкой
      return '<div class="file' + (py ? ' wide' : '') + '"><span class="fname">' + esc(f[0]) + '</span><pre>' +
        (py ? text.split('\n').map(hl).join('\n') : esc(text)) + '</pre></div>';
    }).join('') + Object.keys(dirs).map(function (d) {
      return '<div class="file"><span class="fname">' + U('fileFolder', { name: esc(d + '/') }) + '</span><pre>' +
        dirs[d].map(function (f) { return esc(f[0]) + (f[1] == null ? '   # ' + U('fileImage') : ''); }).join('\n') + '</pre></div>';
    }).join('');
  }

  // «Напиши сам» (H6): Python в браузере нет, поэтому код ученика не запускаем.
  // 1) Ищем частые ошибки новичка (двоеточие, отступ, = вместо ==, print без скобок, скобки, кавычки из Word).
  // 2) Проверяем признаки решения из data: need (что должно быть), ban (чего не должно), literal (ответ текстом).
  //    Скрипт сборки прогнал эти проверки на эталоне — эталон их проходит.
  // 3) Главная проверка — Python ученика: он запускает код в Thonny / Colab и сравнивает вывод с выводом эталона.
  function stripStrings(line) {   // строки и комментарий не мешают искать скобки и двоеточия
    return line.replace(/("[^"]*"|'[^']*')/g, '""').replace(/#.*$/, '');
  }
  // Ветка, которая продолжает блок: под каким словом она должна стоять (с тем же отступом)
  var OPENS = { 'else': /^(if|elif|for|while|try|except)\b/, 'elif': /^(if|elif)\b/, 'except': /^(try|except)\b/, 'finally': /^(try|except|else)\b/ };
  var KEYWORDS = ['print', 'if', 'elif', 'else', 'for', 'while', 'def', 'return', 'class', 'import', 'from', 'try', 'except', 'in', 'len', 'range'];
  // Имя, которого Python не знает (REVIEW5 W1): print(name, mas), prnt(...), print(крупный), return true, p[species],
  // mass = mass + grams в методе без self. Код вне функций выполняется сразу — имя должно быть задано выше.
  // В функции: параметр или переменная, заданная в ней раньше; если функция имя не задаёт — имя программы
  // (функцию вызывают позже, поэтому порядок там не важен).
  var KNOWN = ('print len max min sum range int float str list dict set tuple bool abs round sorted reversed enumerate zip open input type ' +
    'isinstance map filter any all super object id hash format repr chr ord pow divmod iter next vars dir help exit ' +
    'True False None Exception ValueError TypeError KeyError IndexError ZeroDivisionError FileNotFoundError NameError AttributeError ' +
    'RuntimeError StopIteration ImportError ModuleNotFoundError OSError ConnectionError TimeoutError __name__ __file__ ' +
    'and or not in is if elif else for while def return class import from as try except finally with pass break continue lambda ' +
    'global nonlocal yield del assert raise async await').split(' ');
  var ID = '[A-Za-z_\\u0400-\\u04FF][\\w\\u0400-\\u04FF]*';
  function namesOf(list) {   // «a, (b, c)» / «x as y» / «b=2» / «*args» → имена
    return list.split(',').map(function (x) {
      x = x.replace(/[()*]/g, '').split('=')[0].split(':')[0].trim();
      var m = /\bas\s+(\S+)$/.exec(x);
      return m ? m[1] : x.split('.')[0].trim();
    }).filter(function (x) { return new RegExp('^' + ID + '$').test(x); });
  }
  function nameIssues(code) {
    var lines = code.split('\n').map(function (raw) {
      var s = stripStrings(raw), ind = raw.match(/^\s*/)[0].length, t = s.trim(), defs = [], bind = [], uses = [], m;
      var L = { ind: ind, code: !!t, defs: defs, bind: bind, uses: uses, fn: null, params: [], glob: [], loop: /^(for|while)\b/.test(t) };
      if (!t) return L;
      if ((m = /^def\s+(\w+)\s*\(([^)]*)\)?/.exec(t))) { defs.push(m[1]); L.fn = m[1]; L.params = namesOf(m[2] || ''); return L; }
      if ((m = /^class\s+(\w+)/.exec(t))) { defs.push(m[1]); return L; }
      if ((m = /^import\s+(.+)$/.exec(t))) { namesOf(m[1]).forEach(function (x) { defs.push(x); }); return L; }
      if ((m = /^from\s+\S+\s+import\s+(.+)$/.exec(t))) { namesOf(m[1]).forEach(function (x) { defs.push(x); }); return L; }
      if ((m = /^(global|nonlocal)\s+(.+)$/.exec(t))) { L.glob = namesOf(m[2]); return L; }
      // for / with … as / except … as / lambda — имя задаётся в этой же строке (и в генераторе списка)
      var re = /\bfor\s+(.+?)\s+in\b/g;
      while ((m = re.exec(t))) namesOf(m[1]).forEach(function (x) { bind.push(x); });
      re = new RegExp('\\bas\\s+(' + ID + ')', 'g');
      while ((m = re.exec(t))) bind.push(m[1]);
      re = /\blambda\s*([^:]*):/g;
      while ((m = re.exec(t))) namesOf(m[1]).forEach(function (x) { bind.push(x); });
      var body = t, a = new RegExp('^((?:' + ID + ')(?:\\s*,\\s*' + ID + ')*)\\s*(?::[^=]*)?=(?!=)').exec(t);
      if (a) { namesOf(a[1]).forEach(function (x) { defs.push(x); }); body = t.slice(a[0].length); }
      re = new RegExp(ID, 'g');
      while ((m = re.exec(body))) {
        var before = body.charAt(m.index - 1), after = body.slice(m.index + m[0].length);
        if (/[\wЀ-ӿ.]/.test(before)) continue;              // атрибут .mean, часть числа 1e3
        if (/^["']/.test(after) || /^\s*=(?!=)/.test(after)) continue;  // f"…", именованный аргумент sep=""
        uses.push(m[0]);
      }
      return L;
    });
    // Тело функции — строки ниже def с отступом больше; что функция задаёт сама — её локальные имена
    var fns = [];
    lines.forEach(function (L, i) {
      if (!L.fn) return;
      var f = { from: i + 1, to: i, ind: L.ind, params: L.params, locals: {}, seen: {}, glob: {}, method: L.params[0] === 'self' };
      for (var j = i + 1; j < lines.length; j++) { if (!lines[j].code) continue; if (lines[j].ind <= L.ind) break; f.to = j; }
      for (j = f.from; j <= f.to; j++) lines[j].glob.forEach(function (x) { f.glob[x] = 1; });
      for (j = f.from; j <= f.to; j++) lines[j].defs.concat(lines[j].bind).forEach(function (x) { if (!f.glob[x]) f.locals[x] = 1; });
      fns.push(f);
    });
    function fnAt(i) { var r = null; fns.forEach(function (f) { if (i >= f.from && i <= f.to && (!r || f.ind > r.ind)) r = f; }); return r; }
    var globals = {};
    lines.forEach(function (L, i) { if (!fnAt(i)) L.defs.concat(L.bind).forEach(function (x) { globals[x] = 1; }); });
    // Внутри цикла имя может получить значение ниже по тексту, но на прошлом круге: if i == 0 or t > best: best = t (Б 20)
    var loops = [];
    lines.forEach(function (L, i) {
      if (!L.loop) return;
      var g = { from: i, to: i };
      for (var j = i + 1; j < lines.length; j++) { if (!lines[j].code) continue; if (lines[j].ind <= L.ind) break; g.to = j; }
      loops.push(g);
    });
    function laterInLoop(w, i) {
      return loops.some(function (g) {
        if (i < g.from || i > g.to) return false;
        for (var j = i + 1; j <= g.to; j++) if (lines[j].defs.indexOf(w) !== -1 || lines[j].bind.indexOf(w) !== -1) return true;
        return false;
      });
    }
    var top = {}, out = [], told = {};
    lines.forEach(function (L, i) {
      var f = fnAt(i), here = {};
      L.bind.forEach(function (x) { here[x] = 1; });
      L.uses.forEach(function (w) {
        if (told[w] || here[w] || KNOWN.indexOf(w) !== -1) return;
        var ok;
        if (!f) ok = !!top[w];
        else if (f.params.indexOf(w) !== -1 || f.seen[w]) ok = true;
        else if (f.locals[w]) ok = false;   // задана в функции, но ниже — Python считает её локальной (UnboundLocalError)
        else ok = !!globals[w] || fns.some(function (g) { return g !== f && i >= g.from && i <= g.to && (g.params.indexOf(w) !== -1 || g.locals[w]); });
        if (ok || laterInLoop(w, i)) return;
        told[w] = 1;
        var low = { 'true': 'True', 'false': 'False', 'none': 'None' }[w];
        out.push({ n: i + 1, key: low ? 'bool' : f && f.method && f.locals[w] ? 'self' : 'name', v: { w: w, W: low || w } });
      });
      L.defs.concat(L.bind).forEach(function (x) { if (f) f.seen[x] = 1; else top[x] = 1; });
      if (L.fn && f) f.seen[L.fn] = 1;
    });
    return out;
  }
  function syntaxIssues(code) {
    var lines = code.split('\n'), out = [], stack = [], pairs = { ')': '(', ']': '[', '}': '{' }, close = { '(': ')', '[': ']', '{': '}' };
    function add(n, key, v) { out.push(U('writeSyntax', { n: n, msg: U('syn_' + key, v) })); }
    function indentOf(k) { return lines[k].match(/^\s*/)[0].length; }
    function code_(k) { return stripStrings(lines[k]).trim(); }   // пустая строка или только комментарий — не код
    function prevCode(k) { for (var j = k - 1; j >= 0; j--) if (code_(j)) return j; return -1; }
    lines.forEach(function (raw, i) {
      var n = i + 1, line = stripStrings(raw), s = line.trim();
      if (!s) return;
      var ind = indentOf(i), p = prevCode(i);
      // Print, If… — Python различает регистр (REVIEW4 W6)
      var cap = /^([A-Z][a-z]+)\b/.exec(s);
      if (cap && KEYWORDS.indexOf(cap[1].toLowerCase()) !== -1) add(n, 'case', { w: cap[1].toLowerCase(), W: cap[1] });
      // else / elif / except — ровно под своим if / try (REVIEW4 W1, W5: Enter держит отступ, и else уходил внутрь ветки)
      var kw = /^(else|elif|except|finally)\b/.exec(s);
      if (kw) {
        var ok = false;
        for (var j = i - 1; j >= 0; j--) {
          if (!code_(j) || indentOf(j) > ind) continue;
          ok = indentOf(j) === ind && OPENS[kw[1]].test(code_(j));
          break;
        }
        if (!ok) add(n, 'align', { kw: kw[1], op: kw[1] === 'except' || kw[1] === 'finally' ? 'try' : 'if' });
      } else if (p >= 0 && !stack.length && ind > indentOf(p) && !/:$/.test(code_(p))) add(n, 'extra');   // «лесенка» отступов
      // Строка в той же функции после return не выполнится (Enter оставил вызов внутри функции)
      if (p >= 0 && /^return\b/.test(code_(p)) && ind === indentOf(p) && !kw) add(n, 'afterReturn');
      if (/[“”„]/.test(raw)) add(n, 'quotes');
      if ((raw.replace(/\\./g, '').match(/"/g) || []).length % 2 || (raw.replace(/\\./g, '').replace(/"[^"]*"/g, '').match(/'/g) || []).length % 2) add(n, 'string');
      if (/^print\s+[^(\s=]/.test(s)) add(n, 'printParen');
      if (/^(if|elif|else|for|while|def|class|try|except|finally|with)\b/.test(s) && !/:$/.test(s) && !/[(\[{,]$/.test(s)) add(n, 'colon');
      if (/^(if|elif|while)\b/.test(s) && /[^=!<>]=[^=]/.test(s.replace(/\s/g, ' '))) add(n, 'eq');
      if (/:$/.test(s) && !stack.length) {   // следующая непустая строка — с отступом больше
        var ind = raw.match(/^\s*/)[0].length;
        for (var j = i + 1; j < lines.length; j++) {
          if (!lines[j].trim()) continue;
          if (lines[j].match(/^\s*/)[0].length <= ind) add(j + 1, 'indent');
          break;
        }
      }
      line.split('').forEach(function (ch) {
        if (close[ch]) stack.push({ c: ch, n: n });
        else if (pairs[ch]) {
          if (stack.length && stack[stack.length - 1].c === pairs[ch]) stack.pop();
          else add(n, 'close', { c: ch });
        }
      });
    });
    stack.forEach(function (x) { add(x.n, 'open', { c: close[x.c] }); });
    // Неизвестные имена ищем, только когда скобки и кавычки в порядке: иначе разбор строк ненадёжен
    if (!out.length) nameIssues(code).forEach(function (x) { add(x.n, x.key, x.v); });
    return out;
  }
  function copyText(text, btn) {
    var done = function () { btn.textContent = U('writeCopied'); setTimeout(function () { btn.textContent = U('writeCopy'); }, 1500); };
    if (navigator.clipboard && window.isSecureContext) { navigator.clipboard.writeText(text).then(done, function () {}); return; }
    var ta = document.createElement('textarea');   // file:// — через скрытое поле и execCommand
    ta.value = text; ta.style.position = 'fixed'; ta.style.opacity = '0';
    document.body.appendChild(ta); ta.select();
    try { document.execCommand('copy'); done(); } catch (e) {}
    ta.remove();
  }
  // Набор входных данных запуска: «8, потом 3»
  function runInp(r) { return r.inp.map(function (x) { return '<code>' + esc(x) + '</code>'; }).join(', '); }
  // Строки вывода без пробелов в конце и без пустых строк по краям
  function outLines(s) {
    var a = String(s).replace(/\r/g, '').split('\n').map(function (l) { return l.replace(/\s+$/, ''); });
    while (a.length && !a[a.length - 1]) a.pop();
    while (a.length && !a[0]) a.shift();
    return a;
  }
  // after — блок, за которым встаёт «Напиши сам»; onSolved(id) — задача сверена с настоящим Python
  function writer(T, list, after, onSolved, imgs) {
    var L = function (k, v) { return T(k) !== k ? T(k, v) : U(k, v); };   // своя подпись страницы, иначе общая
    var box = document.createElement('div');
    box.className = 'py-game py-write'; box.id = 'write';
    box.innerHTML = '<h2>' + L('writeTitle') + '</h2><p class="note">' + L('writeRules') + '</p>' +
      (list.some(function (w) { return w.level; }) ? '<p class="note">' + U('writeLevelNote') + '</p>' : '');
    after.insertAdjacentElement('afterend', box);
    // Задачи свёрнуты: видно условие и уровень, поле кода открывает «Решать» — так 6 задач не занимают полстраницы.
    // Сверенная задача (mlviz.wsolved) — с отметкой «Сверено»
    var done = [];
    try { done = JSON.parse(localStorage.getItem('mlviz.wsolved') || '[]') || []; } catch (e) {}
    list.forEach(function (w, i) {
      var key = 'mlviz.write.' + w.id, saved = null;
      try { saved = localStorage.getItem(key); } catch (e) {}
      var card = document.createElement('div');
      card.className = 'write-task';
      var lvl = w.level ? ' <span class="write-level" title="' + U('writeLevel') + '">' + new Array(w.level + 1).join('★') + '</span>' : '';
      card.innerHTML = '<div class="write-head"><p class="task-tag">' + L('writeTag', { i: i + 1, n: list.length }) + lvl + '</p>' +
        '<span class="write-done" hidden>' + MLViz.icon('check') + U('writeDone') + '</span></div>' +
        '<p class="write-goal">' + T('w_' + w.id) + '</p>' +
        '<button type="button" class="w-open" aria-expanded="false" aria-controls="wb_' + w.id + '"></button>' +
        '<div class="write-body" id="wb_' + w.id + '" hidden>' +
        (T('h_' + w.id) !== 'h_' + w.id ? '<details class="write-hint"><summary>' + U('writeHint') + '</summary><div class="write-hint-body">' + T('h_' + w.id) + '</div></details>' : '') +
        '<textarea class="write-code" rows="7" spellcheck="false" autocapitalize="off" autocomplete="off" aria-label="' + U('writeAria', { i: i + 1 }) + '"></textarea>' +
        '<p class="note mt-2">' + U('writeKeys') + '</p>' +
        '<div class="row mt-2"><button type="button" class="w-check">' + U('writeCheck') + '</button><button type="button" class="w-copy">' + U('writeCopy') + '</button></div>' +
        '<div class="write-result" role="status"></div>' +
        '<details class="write-sol mt-3"><summary>' + U('writeSolution') + '</summary><p class="note">' + U('writeSolutionNote') + '</p>' +
        '<pre class="code">' + codeHtml(w.solution) + '</pre>' + (w.runs
          ? '<p class="sub mt-3">' + U('writeRunsOut') + '</p>' + w.runs.map(function (r) { return '<p class="note">' + U('writeRunIn', { inp: runInp(r) }) + '</p><pre class="py-out">' + esc(r.out) + '</pre>'; }).join('')
          : '<p class="sub mt-3">' + U('writeOut') + '</p><pre class="py-out">' + outHtml(w.out, imgs) + '</pre>') + '</details></div>';
      box.appendChild(card);
      var body = card.querySelector('.write-body'), open = card.querySelector('.w-open');
      var draft = saved != null && saved !== w.starter;
      function openLabel() {
        open.textContent = !body.hidden ? U('writeClose') : U(card.classList.contains('is-solved') ? 'writeAgain' : draft ? 'writeGoOn' : 'writeOpen');
      }
      function solvedMark() { card.classList.add('is-solved'); card.querySelector('.write-done').hidden = false; }
      if (done.indexOf(w.id) !== -1) solvedMark();
      open.addEventListener('click', function () {
        body.hidden = !body.hidden;
        open.setAttribute('aria-expanded', String(!body.hidden));
        openLabel();
        if (!body.hidden) card.querySelector('textarea').focus({ preventScroll: true });
      });
      openLabel();
      var solvedNow = function (wid) { solvedMark(); box.dispatchEvent(new Event('change')); if (onSolved) onSolved(wid); };
      var ta = card.querySelector('textarea'), res = card.querySelector('.write-result'), escNext = false;
      ta.value = saved != null ? saved : w.starter;
      ta.addEventListener('input', function () { try { localStorage.setItem(key, ta.value); } catch (e) {} });
      // Tab — отступ (в коде он нужен постоянно); Esc, потом Tab — обычный переход фокуса (без ловушки клавиатуры).
      // Enter после строки с двоеточием сам ставит отступ на 4 пробела больше
      ta.addEventListener('keydown', function (e) {
        if (e.key === 'Escape') { escNext = true; return; }
        var a = ta.selectionStart, b = ta.selectionEnd, v = ta.value;
        if (e.key === 'Tab' && !escNext && !e.shiftKey) {
          e.preventDefault(); ta.setRangeText('    ', a, b, 'end');
        } else if (e.key === 'Enter' && !e.shiftKey && !e.ctrlKey) {
          var line = v.slice(v.lastIndexOf('\n', a - 1) + 1, a), ind = line.match(/^\s*/)[0] + (/:\s*$/.test(line) ? '    ' : '');
          if (ind) { e.preventDefault(); ta.setRangeText('\n' + ind, a, b, 'end'); }
        } else if (e.key === 'Backspace' && a === b && a > 0) {
          // В отступе Backspace убирает до предыдущей ступени (4 пробела), а не 1 пробел: так выходят из блока к else
          var before = v.slice(v.lastIndexOf('\n', a - 1) + 1, a);
          if (/^ +$/.test(before)) {
            e.preventDefault();
            var cut = before.length % 4 || 4;
            ta.setRangeText('', a - cut, a, 'end'); ta.dispatchEvent(new Event('input'));
          }
        }
        escNext = false;
        if (e.key === 'Tab' || e.key === 'Enter') ta.dispatchEvent(new Event('input'));
      });
      card.querySelector('.w-copy').addEventListener('click', function () { copyText(ta.value, this); });
      card.querySelector('.w-check').addEventListener('click', function () {
        var code = ta.value.replace(/\t/g, '    ').replace(/\s+$/, '');
        if (!code.trim()) { res.innerHTML = '<p>' + U('writeEmpty') + '</p>'; return; }
        var syn = syntaxIssues(code);
        var checks = w.need.map(function (c) { return { ok: new RegExp(c[1], 'm').test(code), label: L('chk_' + c[0]) }; })
          .concat(w.ban.map(function (c) { return { ok: !new RegExp(c[1], 'm').test(code), label: L('ban_' + c[0]) }; }));
        if (w.literal) checks.push({ ok: !new RegExp(w.literal).test(code), label: U('ban_literal') });
        var allOk = !syn.length && checks.every(function (c) { return c.ok; });
        var html = (syn.length ? '<ul class="write-syn">' + syn.map(function (s) { return '<li>' + s + '</li>'; }).join('') + '</ul>' : '') +
          '<p class="sub mt-2">' + U('writeNeedTitle') + '</p><ul class="write-checks">' + checks.map(function (c) {
            return '<li class="' + (c.ok ? 'ok' : 'no') + '"><span aria-hidden="true">' + (c.ok ? '✓' : '✕') + '</span> ' + c.label + '</li>';
          }).join('') + '</ul>';
        if (allOk && w.runs) html += '<p class="mt-3">' + U('writeRunsOk', { n: w.runs.length }) + '</p>' + w.runs.map(function (r, k) {
            return '<div class="write-run"><p class="sub mt-3">' + U('writeRun', { i: k + 1, inp: runInp(r) }) + '</p><p class="note">' + U('writeRunWant') + '</p><pre class="py-out">' + esc(r.out) + '</pre>' +
              '<label class="sub mt-2" for="paste_' + w.id + '_' + k + '">' + U('writePaste') + '</label>' +
              '<textarea class="write-paste mt-2" id="paste_' + w.id + '_' + k + '" data-k="' + k + '" rows="3" spellcheck="false"></textarea></div>';
          }).join('') + '<div class="row mt-2"><button type="button" class="w-compare">' + U('writeCompare') + '</button></div><div class="write-cmp"></div>';
        // Вывод — только график: вставить его в поле нельзя, ученик сравнивает картинку сам
        else if (allOk && onlyPictures(w.out)) html += '<p class="mt-3">' + U('writeOkPlot') + '</p><pre class="py-out">' + outHtml(w.out, imgs) + '</pre>' +
          '<p class="note mt-2">' + U('writeLooksNote') + '</p><div class="row mt-2"><button type="button" class="w-looks">' + U('writeLooks') + '</button></div>';
        else if (allOk) html += '<p class="mt-3">' + U('writeOk') + '</p><pre class="py-out">' + esc(w.out) + '</pre>' +
          '<label class="sub mt-3" for="paste_' + w.id + '">' + U('writePaste') + '</label>' +
          '<textarea class="write-paste mt-2" id="paste_' + w.id + '" rows="3" spellcheck="false"></textarea>' +
          '<div class="row mt-2"><button type="button" class="w-compare">' + U('writeCompare') + '</button></div><p class="write-cmp"></p>';
        else html += '<p class="mt-3">' + U('writeNotYet') + '</p>';
        res.innerHTML = html;
        var looks = res.querySelector('.w-looks');
        if (looks) looks.addEventListener('click', function () { looks.disabled = true; looks.insertAdjacentHTML('afterend', '<p class="write-cmp">' + U('writeLooksDone') + '</p>'); solvedNow(w.id); });
        var cmp = res.querySelector('.w-compare');
        if (cmp && w.runs) cmp.addEventListener('click', function () {
          // Сравниваем последние строки: выше в окне Thonny — числа, которые ученик вводил
          var msgs = [], all = true;
          w.runs.forEach(function (r, k) {
            var want = outLines(r.out), got = outLines(res.querySelector('textarea[data-k="' + k + '"]').value), m = null;
            if (got.length < want.length) m = U('writeDiffLen', { a: want.length, b: got.length });
            else { got = got.slice(got.length - want.length); for (var j = 0; j < want.length; j++) if (want[j] !== got[j]) { m = U('writeDiff', { n: j + 1, a: esc(want[j]), b: esc(got[j]) }); break; } }
            if (m) { all = false; msgs.push('<li>' + U('writeRun', { i: k + 1, inp: runInp(r) }) + ': ' + m + '</li>'); }
          });
          res.querySelector('.write-cmp').innerHTML = all ? '<p>' + U('writeRunsAll', { n: w.runs.length }) + '</p>' : '<ul class="write-syn">' + msgs.join('') + '</ul>';
          if (all) solvedNow(w.id);
        });
        if (cmp && !w.runs) cmp.addEventListener('click', function () {
          var norm = function (s) { return s.replace(/\r/g, '').split('\n').map(function (l) { return l.replace(/\s+$/, ''); }).filter(function (l, k, all) { return l || k < all.length - 1; }); };
          var want = norm(w.out), got = norm(res.querySelector('.write-paste').value.replace(/\s+$/, '')), msg = U('writeSame');
          if (want.length !== got.length) msg = U('writeDiffLen', { a: want.length, b: got.length });
          else for (var k = 0; k < want.length; k++) if (want[k] !== got[k]) { msg = U('writeDiff', { n: k + 1, a: esc(want[k]), b: esc(got[k]) }); break; }
          res.querySelector('.write-cmp').innerHTML = msg;
          if (msg === U('writeSame')) solvedNow(w.id);
        });
      });
    });
  }

  // Страница раздела «Python с нуля»: пошаговые примеры + игра из 8 заданий. Данные — window.PYSTART[id страницы]

  function pystart(STR) {
    MLViz.renderHeader('../../');
    MLViz.applyI18n(STR);
    var T = function (k, v) { return MLViz.t(STR, k, v); };
    var id = (location.pathname.match(/\/viz\/([^\/]+)\//) || [])[1];
    var data = (window.PYBASE || {})[id] || window.PYSTART[id];   // трек «Основы Python» — data/base.js
    // Подписи кнопок и игры — общие для всех страниц раздела
    [['demoTitle', 'demoTitle'], ['backBtn', 'back'], ['stepBtn', 'stepBtn'], ['resetBtn', 'reset'], ['endBtn', 'end'],
      ['gameTitle', 'gameTitle'], ['gameRules', 'gameRules'], ['panelNote', 'panelNote']].forEach(function (x) { if (el(x[0])) el(x[0]).textContent = U(x[1]); });   // у проекта трека примеров и игры нет
    // Своё описание игры (в треке «Основы Python» есть трассировка) — gameRules в STR страницы
    if (T('gameRules') !== 'gameRules' && el('gameRules')) el('gameRules').textContent = T('gameRules');
    if (data.files && el('files')) filesBox(data.files);
    var imgs = (window.PYIMGS || {})[id];   // картинки графиков (Py 13)
    var st = data.demos.length ? stepper({ T: T, demos: data.demos, imgs: imgs }) : null;
    // Входной тест (data.entry): тема задания = блок трека; первый по порядку блок с ошибкой — урок, с которого начинать
    var entry = data.entry, item = function (pid) { return (window.CATALOG || []).reduce(function (f, ph) { return f || ph.items.filter(function (x) { return x.id === pid; })[0]; }, null); };
    function entryPage(q) {
      var bad = {};
      data.tasks.forEach(function (t, i) { if (!q.data.res[i]) bad[t.topic] = true; });
      for (var k = 0; k < entry.order.length; k++) if (bad[entry.order[k]]) return entry.pages[entry.order[k]];
      return entry.all;
    }
    var g = data.tasks.length ? game({
      T: T, rand: MLViz.rng(Date.now()), finishTitle: U('pyFinish'), imgs: imgs,
      list: function () { return data.tasks; },
      finalMsg: entry ? function (q) {
        var it = item(entryPage(q));
        return T(q.score === q.n ? 'entryAll' : 'entryStart', { l: it ? MLViz.lessonLabel(it) : '', t: it ? it.title.ru : '' });
      } : function (q) {
        var k = q.score === q.n ? 'pyAll' : q.score >= q.n / 2 ? 'pySome' : 'pyFew';   // «Все 5» после «Пройти ошибки ещё раз» (REVIEW5 X8)
        return T(k) !== k ? T(k, { n: q.n }) : U(k, { n: q.n });   // экзамен — свои слова в STR страницы
      },
      linkFirst: !!entry,
      onResult: (window.PYBASE || {})[id] ? function (r) {   // трек «Основы Python»: итог игры — в mlviz.base.res (страница report/)
        var all = {};
        try { all = JSON.parse(localStorage.getItem('mlviz.base.res') || '{}') || {}; } catch (e) {}
        var prev = all[id] || {};
        all[id] = { s: r.s, n: r.n, best: Math.max(r.s, prev.best || 0), tries: (prev.tries || 0) + 1, miss: r.miss, t: Date.now() };
        try { localStorage.setItem('mlviz.base.res', JSON.stringify(all)); } catch (e) {}
      } : null,
      pass: entry ? function () { return true; } : null,   // входной тест — не оценка: засчитан, как только пройден
      passRule: entry ? function () { return T('entryPass'); } : null,
      // главная кнопка итога теста — на рекомендованный урок; темы с ошибками ведут на первый урок своего блока
      finalLink: entry ? function (q) { var it = item(entryPage(q)); return it ? { href: '../' + it.id + '/index.html', text: T('entryGo', { l: MLViz.lessonLabel(it) }) } : null; } : null,
      topicHref: entry ? function (t) { return '../' + entry.pages[t.topic] + '/index.html'; } : null
    }) : null;
    if (g) g.start();
    // Сверенные задачи помним (mlviz.wsolved): у проекта без игры урок засчитывается, когда сверены все его шаги
    function solved(wid) {
      var s = [];
      try { s = JSON.parse(localStorage.getItem('mlviz.wsolved') || '[]'); } catch (e) {}
      if (s.indexOf(wid) === -1) { s.push(wid); try { localStorage.setItem('mlviz.wsolved', JSON.stringify(s)); } catch (e) {} }
      if (!g && data.writes.every(function (w) { return s.indexOf(w.id) !== -1; })) MLViz.markDone(id);
    }
    if (data.writes && data.writes.length) writer(T, data.writes, el('game') || el('writeAnchor'), solved, imgs);
    toc();
    // Оглавление под заголовком: длинная страница урока — «Пример · Объяснение · Игра · Напиши сам 2/6».
    // Порядок — как разделы стоят на странице; меньше трёх разделов (проект) — без оглавления
    function toc() {
      var how = document.querySelector('[data-i18n="howTitle"]'), layout = el('demoCode') && el('demoCode').closest('.viz-layout');
      var parts = [[layout, 'tocDemo', 'demo'], [how && how.closest('section'), 'tocHow', 'how'], [el('game'), 'tocGame', 'game'], [el('write'), 'tocWrite', 'write']]
        .filter(function (x) { return x[0]; });
      if (parts.length < 3) return;
      parts.sort(function (a, b) { return a[0].compareDocumentPosition(b[0]) & 4 ? -1 : 1; });
      // Полоса под шапкой (MLViz.secbar): не уезжает при прокрутке, текущий раздел подсвечен
      var bar = MLViz.secbar(parts.map(function (x) { if (!x[0].id) x[0].id = x[2]; return { id: x[0].id, label: U(x[1]) }; }), U('tocAria'));
      function count() {
        var n = el('write').querySelectorAll('.write-task').length, d = el('write').querySelectorAll('.write-task.is-solved').length;
        bar.label('write', U('tocWriteN', { d: d, n: n }));
      }
      if (el('write')) { count(); el('write').addEventListener('change', count); }
    }
    window.PY_PAGE = { data: data, stepper: st, game: g };   // для проверки в браузере
  }

  window.MLPyTasks = { esc: esc, hl: hl, lineHtml: lineHtml, codeHtml: codeHtml, game: game, stepper: stepper, pystart: pystart, UI: UI };
})();
