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
      askOut: 'Что выведет программа?', askBug: 'В какой строке ошибка?', askParsons: 'Собери программу',
      hintOut: 'Сначала подумай, потом выбирай.', keysOut: 'Можно нажать A–{last} на клавиатуре, Enter — проверить.',
      markRight: 'Правильно', markYours: 'Твой ответ', hintVote: 'Голосуйте руками: {l}?', or: 'или',
      hintBug: 'Python остановится на одной из строк. Нажми на неё прямо в коде — или «Ошибки нет».',
      hintParsons: '{g} Нажимай строки по порядку.',
      answerLabel: 'Выбери ответ', bugLabel: 'Или', errChoice: 'Ошибка — программа не запустится',
      lineN: 'Строка {n}', noBug: 'Ошибки нет', bugIs: 'Ошибка в строке {n}. Python напишет <code>{err}</code>.',
      poolLabel: 'Строки (нажми, чтобы добавить)', slot: '— нажми строку —', undo: '← Убрать последнюю', check: 'Проверить',
      rightOrder: 'Правильная программа:', right: 'Верно', wrong: 'Не так',
      finalScore: '<b>{s}</b> из {n}',
      repeatTitle: 'Повтори', repeatItem: 'Задание {i}', okTopics: 'Верно: {t}.', retry: 'Пройти ошибки ещё раз',
      // Пошаговый показ («Python с нуля»)
      stepStart: 'Python ещё ничего не выполнил. Стрелка ▶ — строка, которую он выполнит следующей.',
      stepNext: 'Шаг {k} из {n}. Следующей Python выполнит строку {line}.',
      stepRet: 'Шаг {k} из {n}. Функция <code>{fn}</code> закончила работу и возвращает <b>{ret}</b>.',
      stepEnd: 'Программа закончилась. Шагов: {n}.',
      varsTitle: 'Переменные', varsEmpty: 'Пока ни одной переменной.', localTitle: 'Внутри функции {fn}()',
      outTitle: 'Вывод (что напечатал print)', outEmpty: 'Пока ничего не напечатано.',
      changed: 'изменилась',
      panelNote: 'Перед каждым «Шагом» угадай: какая коробка изменится и что напечатается?',
      demoTitle: 'Пример', back: '← Назад', stepBtn: 'Шаг →', reset: 'Сначала', end: 'До конца',
      gameTitle: 'Игра: прочитай код раньше Python',
      gameRules: '8 заданий: «что выведет?», «где ошибка?», «собери программу». За верный ответ — 1 очко, попытка одна. После ответа — объяснение, в конце — итог и темы, которые стоит повторить.',
      pyFinish: 'Итог игры',
      pyAll: 'Все 8 — отлично! Эта тема у тебя в кармане.',
      pySome: 'Неплохо. Пройди ошибки ещё раз или вернись к примерам выше и пошагай их.',
      pyFew: 'Ничего страшного: вернись к примерам выше, пошагай каждый и угадывай следующую строку, прежде чем нажать «Шаг».',
      type_int: 'целое число', type_float: 'дробное число', type_str: 'текст (строка)', type_list: 'список', type_bool: 'да / нет',
      type_NoneType: 'пусто (None)', type_dict: 'словарь', type_function: 'функция', type_DataFrame: 'таблица: строк × столбцов',
      type_Series: 'столбец: сколько значений', type_tuple: 'кортеж', type_file: 'открытый файл', type_Path: 'путь к файлу (Path)',
      type_class: 'класс — чертёж объектов', type_object: 'объект: класс и его атрибуты',
      filesTitle: 'Папка программы', filesNote: 'Эти файлы лежат рядом с программой — так же, как файл рядом с ноутбуком в Colab. Примеры и задания читают их.',
      fileFolder: 'папка {name}', fileImage: 'картинка'
    }
  };
  function U(k, v) { return MLViz.t(UI, k, v); }
  function el(id) { return document.getElementById(id); }
  function esc(s) { return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'); }

  // Подсветка Python: ключевые слова, строки, числа, встроенные функции, комментарии.
  // Цвета пастельные и только внутри кода — интерфейс и данные ими не красим
  var HL = /(f?"[^"]*"|'[^']*')|(#.*$)|\b(def|return|if|elif|else|for|in|while|not|is|and|or|None|True|False|import|from|as|try|except|finally|raise|with|break|continue)\b|\b(print|len|abs|sorted|sum|range|min|max|round|float|int|str|list|zip|type)\b(?=\()|\b(\d+(?:\.\d+)?)\b/g;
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
  function verdict(ok, body) {
    return '<div class="verdict ' + (ok ? 'ok' : 'no') + '"><span class="mark" aria-hidden="true">' + (ok ? '✓' : '✕') + '</span>' +
      '<div><b class="v">' + U(ok ? 'right' : 'wrong') + '</b>' + body + '</div></div>';
  }

  // o.T(k, v)        — тексты страницы (x_<id>, g_<id>, topic_<тема>)
  // o.list()         — все задания текущего набора (урока или страницы)
  // o.rand           — генератор случайных чисел (MLViz.rng)
  // o.finalMsg(q)    — фраза под счётом в итоге
  // o.finalLink()    — { href, text } ссылки в итоге (например, «К уроку 5») или null, по желанию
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
    function topicsOf(list) {
      var seen = [];
      list.forEach(function (t) { if (seen.indexOf(t.topic) === -1) seen.push(t.topic); });
      return seen.map(function (k) { return T('topic_' + k); }).join(', ');
    }
    function layout() { el('taskGrid').classList.remove('wide'); el('code').hidden = false; pick = null; }

    // «Что выведет?»: код слева, варианты справа. Сначала выбор (рамка .is-selected), потом «Проверить» —
    // ответ не засчитывается от случайного касания. Клавиши: A–D выбрать, Enter проверить
    var LETTERS = 'ABCDEFGHI';
    function roundOut(q, t) {
      layout();
      el('ask').textContent = U('askOut');
      el('answerLabel').textContent = U('answerLabel');
      el('code').innerHTML = codeHtml(t.code);
      var opts = MLViz.shuffle(t.choices.map(function (c, k) { return { v: c, ok: k === 0 }; }), rand);
      var box = el('answer');
      box.className = 'out-answer';
      // Про клавиши говорим только там, где есть клавиатура
      var keys = !window.matchMedia('(pointer: coarse)').matches;
      // На проекторе отвечает класс: «Голосуйте руками: A, B, C или D?», учитель выбирает вариант большинства
      var ls = LETTERS.slice(0, opts.length).split('');
      el('hint').textContent = MLViz.isProjector() ? U('hintVote', { l: ls.slice(0, -1).join(', ') + ' ' + U('or') + ' ' + ls[ls.length - 1] }) : U('hintOut');
      box.innerHTML = '<div class="choices mono"></div>' +
        '<div class="row check-row"><button type="button" class="primary" id="checkBtn" disabled>' + U('check') + '</button></div>' +
        (keys ? '<p class="note keys-note">' + U('keysOut', { last: LETTERS[opts.length - 1] }) + '</p>' : '');
      var list = box.firstChild, checkBtn = el('checkBtn'), picked = -1, done = false;
      var btns = opts.map(function (x, k) {
        var b = document.createElement('button');
        b.type = 'button'; b.setAttribute('aria-pressed', 'false');
        b.innerHTML = '<span class="lbl">' + (x.v === '!err' ? esc(U('errChoice')) : esc(x.v).replace(/\n/g, '<br>')) + '</span>' +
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
    // «В какой строке ошибка?»: строки кода — сами кнопки
    function roundBug(q, t) {
      layout();
      el('ask').textContent = U('askBug');
      el('hint').textContent = U('hintBug');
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
      el('hint').innerHTML = U('hintParsons', { g: T('g_' + t.id) });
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
    function finalHtml(q) {
      var list = tasks(), all = o.list(), missed = [], good = [];
      var items = list.map(function (t, i) {
        if (q.data.res[i]) { good.push(t); return ''; }
        missed.push(i);
        return '<li><span class="n">' + missed.length + '</span><div><b>' + T('topic_' + t.topic) + '</b>' +
          '<small>' + U('repeatItem', { i: i + 1 }) + ' · ' + U(t.type === 'out' ? 'askOut' : t.type === 'bug' ? 'askBug' : 'askParsons') + '</small></div></li>';
      }).join('');
      q.data.missed = missed.map(function (i) { return all.indexOf(list[i]); });
      // «Верно» — только темы, где не было ни одной ошибки (иначе тема окажется и в «Повтори», и в «Верно»)
      var missedTopics = missed.map(function (i) { return list[i].topic; });
      var goodOnly = good.filter(function (t) { return missedTopics.indexOf(t.topic) === -1; });
      var link = o.finalLink ? o.finalLink(q) : null;
      var linkHtml = function (cls) { return '<a class="btn' + cls + '" href="' + link.href + '">' + esc(link.text) + '</a>'; };
      var again = function (cls) { return '<button type="button" class="again' + cls + '">' + MLViz.icon('retry') + U('again') + '</button>'; };
      var acts = missed.length
        ? '<button type="button" class="primary" id="retryBtn">' + MLViz.icon('retry') + U('retry') + '</button>' + (link ? linkHtml('') : again(''))
        : link ? linkHtml(' primary') + again('') : again(' primary');
      return '<div class="final"><div class="final-main">' +
          '<div class="score">' + U('finalScore', { s: q.score, n: q.n }) + '</div><p class="final-msg">' + o.finalMsg(q) + '</p>' +
          (o.subtitle ? '<p class="note">' + o.subtitle() + '</p>' : '') +
          '<div class="row final-actions">' + acts + '</div>' +
        '</div>' + (missed.length || goodOnly.length ? '<div>' +
          (missed.length ? '<h3 class="repeat-title">' + U('repeatTitle') + '</h3><ol class="repeat-list">' + items + '</ol>' : '') +
          (goodOnly.length ? '<p class="note">' + U('okTopics', { t: topicsOf(goodOnly) }) + '</p>' : '') +
        '</div>' : '') + '</div>';
    }

    var g = MLViz.quiz({
      box: el('game'),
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
        if (t.type === 'out') roundOut(q, t);
        else if (t.type === 'bug') roundBug(q, t);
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
          '<span class="type">' + U('type_' + v[2]) + (ch ? ' · ' + U('changed') : '') + '</span></li>';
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
      out.textContent = st.out ? st.out.replace(/\n$/, '') : U('outEmpty');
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
    el('outTitle').textContent = U('outTitle');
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

  // Страница раздела «Python с нуля»: пошаговые примеры + игра из 8 заданий. Данные — window.PYSTART[id страницы]

  function pystart(STR) {
    MLViz.renderHeader('../../');
    MLViz.applyI18n(STR);
    var T = function (k, v) { return MLViz.t(STR, k, v); };
    var id = (location.pathname.match(/\/viz\/([^\/]+)\//) || [])[1];
    var data = window.PYSTART[id];
    // Подписи кнопок и игры — общие для всех страниц раздела
    [['demoTitle', 'demoTitle'], ['backBtn', 'back'], ['stepBtn', 'stepBtn'], ['resetBtn', 'reset'], ['endBtn', 'end'],
      ['gameTitle', 'gameTitle'], ['gameRules', 'gameRules'], ['panelNote', 'panelNote']].forEach(function (x) { el(x[0]).textContent = U(x[1]); });
    if (data.files && el('files')) filesBox(data.files);
    var st = stepper({ T: T, demos: data.demos });
    var g = game({
      T: T, rand: MLViz.rng(Date.now()), finishTitle: U('pyFinish'),
      list: function () { return data.tasks; },
      finalMsg: function (q) { return U(q.score === q.n ? 'pyAll' : q.score >= q.n / 2 ? 'pySome' : 'pyFew'); }
    });
    g.start();
    window.PY_PAGE = { data: data, stepper: st, game: g };   // для проверки в браузере
  }

  window.MLPyTasks = { esc: esc, hl: hl, lineHtml: lineHtml, codeHtml: codeHtml, game: game, stepper: stepper, pystart: pystart, UI: UI };
})();
