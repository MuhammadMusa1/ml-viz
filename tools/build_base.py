"""Трек «Основы Python» (viz/base-*, план — PYTRACK.md): примеры и задания -> data/base.js.

Как в «Python с нуля» (tools/build_pystart.py), ответы руками не пишем — всё считает настоящий Python:
  • Пошаговые примеры: шаги записывает sys.settrace (trace() из build_pystart.py).
  • Задания игры out / bug / parsons — build() из build_warmup.py.
  • Трассировка (type='trace'): таблица «что в переменных после каждой строки» — из тех же шагов.
    Клетка, где переменная получила простое число (a = 23), заполнена заранее; остальные изменённые — ученик вписывает.
  • «Напиши сам» с наборами входных данных (runs): эталон запускается с каждым набором (input() читает числа по одному).
    Неверные решения (wrong) обязаны попасться: либо на проверке признаков в коде (need / ban — как на странице),
    либо хотя бы на одном запуске вывод не совпадёт с эталоном. Так проверяем, что наборы данных ловят типичные ошибки.

Запуск:  python tools/build_base.py
Тексты (ex_/exb_ примеры, x_/g_ задания, topic_<тема>, w_<id> условие «Напиши сам») — в STR.ru страницы viz/<page>/index.html.
"""
import ast
import contextlib
import glob
import importlib
import io
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_warmup import build, run                # noqa: E402  задания out / bug / parsons
from build_pystart import trace, in_folder, CHECKS as PY_CHECKS  # noqa: E402  шаги примеров и проверки «Напиши сам»

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAX_LINES = 200000   # предел выполненных строк в одном запуске «Напиши сам» (защита от бесконечного цикла)

# Проверки признаков решения: общие с «Python с нуля» + общие для трека; свои проверки урока — CHECKS в его модуле.
# Подписи — chk_<ключ> / ban_<ключ> в UI pytasks.js или в STR страницы
CHECKS = dict(PY_CHECKS, **{
    'input': r'\binput\s*\(', 'intInput': r'\bint\s*\(\s*input\s*\(',
    # циклы (блок 3): общие для уроков Б 08–Б 11 и проекта 2
    'while': r'^\s*while\b', 'break': r'^\s*break\b', 'continue': r'^\s*continue\b',
    'forIn': r'^\s*for\s+\w+\s+in\b',
    'nestedFor': r'^([ \t]*)for\b[^\n]*:[ \t]*\n(?:\1[ \t]+[^\n]*\n|[ \t]*\n)*?\1[ \t]+for\b',   # for в теле for
    'random': r'\brandom\.randint\s*\(',
})

# Уроки трека — модули tools/base_pages/bNN_*.py: PAGE (id страницы), DEMOS, TASKS, WRITES, CHECKS.
# Каждый урок в своём файле: так уроки можно писать и править независимо
PAGES, WRITES = {}, {}
for _f in sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base_pages', 'b*.py'))):
    _m = importlib.import_module('base_pages.' + os.path.basename(_f)[:-3])
    assert _m.PAGE not in PAGES, f'страница {_m.PAGE} в двух модулях'
    # KIND: 'lesson' (урок), 'exam' (итоговый экзамен), 'entry' (входной тест); PROJECT = True — проект
    PAGES[_m.PAGE] = dict(demos=getattr(_m, 'DEMOS', []), tasks=getattr(_m, 'TASKS', []), project=getattr(_m, 'PROJECT', False),
                          kind=getattr(_m, 'KIND', 'lesson'), entry=getattr(_m, 'ENTRY', None))
    WRITES[_m.PAGE] = _m.WRITES
    for _k, _v in getattr(_m, 'CHECKS', {}).items():
        assert CHECKS.get(_k, _v) == _v, f'проверка {_k} в {_f} отличается от уже заданной'
        CHECKS[_k] = _v
# Уроки трека по порядку (без теста, экзамена и проектов) — из catalog.js: повторение только по прошлым урокам
with open(os.path.join(ROOT, 'assets', 'catalog.js'), encoding='utf-8') as _f:
    LESSONS = re.findall(r"id: '(base-[a-z0-9-]+)', lesson: null, base: \d+, status", _f.read())
# BASE_ONLY=base-run,base-types — собрать и проверить только эти уроки (файл данных не пишется): так уроки проверяют по одному
ONLY = [x for x in os.environ.get('BASE_ONLY', '').split(',') if x]
if ONLY:
    PAGES = {k: v for k, v in PAGES.items() if k in ONLY}
    WRITES = {k: v for k, v in WRITES.items() if k in ONLY}


# ---------- трассировка ----------
def build_trace(t):
    code = t['code'].strip('\n')
    lines = code.split('\n')
    # Функции (блок 6): в таблице только строки основной программы — вызов функции = одна строка,
    # её результат виден в переменной слева от «=», а напечатанное внутри — в выводе этой строки
    steps = [s for s in trace(code) if not s.get('local') and 'ret' not in s]
    for s in steps:
        s['vars'] = [v for v in s['vars'] if v[2] not in ('function', 'module', 'type', 'builtin_function_or_method')]
    tree = ast.parse(code)
    defs = {n.lineno for n in tree.body if isinstance(n, (ast.FunctionDef, ast.Import, ast.ImportFrom))}
    # Строка «имя = число» — простое присваивание: такую клетку даём заполненной (это не вычисление)
    # «имя = готовое значение» (число, текст, список / кортеж / словарь из готовых значений) — клетка заполнена заранее
    def literal(v):
        try:
            ast.literal_eval(v)
            return True
        except (ValueError, TypeError, SyntaxError, RecursionError):
            return False
    # только «имя = …»: у d["k"] = 1 или a[0] = 5 клетка — это вопрос, а не подсказка
    given_lines = {n.lineno for n in tree.body if isinstance(n, ast.Assign) and literal(n.value)
                   and all(isinstance(tg, ast.Name) for tg in n.targets)}
    # Какие переменные строка присваивает (a = …, a += …): такая клетка — для ученика, даже если значение не поменялось
    assigned = {}
    for n in ast.walk(tree):
        if isinstance(n, (ast.Assign, ast.AugAssign)):
            for tg in (n.targets if isinstance(n, ast.Assign) else [n.target]):
                for x in ast.walk(tg):
                    if isinstance(x, ast.Name):
                        assigned.setdefault(n.lineno, set()).add(x.id)
    # Строка for присваивает переменной цикла очередное значение, только когда дальше идёт тело (а не выход из цикла)
    loops = {}
    for n in ast.walk(tree):
        if isinstance(n, ast.For):
            loops[n.lineno] = ({x.id for x in ast.walk(n.target) if isinstance(x, ast.Name)},
                               n.body[0].lineno, max(getattr(b, 'end_lineno', b.lineno) for b in n.body))
    names = []
    for st in steps:
        for v in st['vars']:
            if v[0] not in names:
                names.append(v[0])
    rows, printed = [], False
    for k in range(len(steps) - 1):
        before, after = steps[k], steps[k + 1]
        if before['line'] in defs:
            continue                 # строка def / import: Python только запоминает функцию или модуль — в таблице её нет
        b = {v[0]: v[1] for v in before['vars']}
        a = {v[0]: v[1] for v in after['vars']}
        line = before['line']
        cells = []
        for nm in names:
            loop = loops.get(line)
            into_body = loop and nm in loop[0] and loop[1] <= after['line'] <= loop[2]
            if nm in a and (b.get(nm) != a[nm] or nm in assigned.get(line, ()) or into_body):
                cells.append(dict(v=a[nm], given=line in given_lines))
            else:
                cells.append(None)
        new_out = after['out'][len(before['out']):].rstrip('\n')
        assert '\n' not in new_out, f"{t['id']}: строка {line} печатает несколько строк — в таблице одна клетка"
        if new_out:
            printed = True
        rows.append(dict(line=line, cells=cells, out=dict(v=new_out, given=False) if new_out else None))
    blanks = sum(1 for r in rows for c in r['cells'] + [r['out']] if c and not c['given'])
    assert blanks >= 3, f"{t['id']}: в таблице мало клеток для ученика ({blanks})"
    return dict(id=t['id'], type='trace', topic=t['topic'], code=code, vars=names, rows=rows, printed=printed)


# ---------- «Какую ошибку напишет Python?» (type='errname') ----------
def build_errname(t):
    """Варианты — названия ошибок; верное — то, что напишет настоящий Python. wrong — правдоподобные другие ошибки."""
    code = t['code'].strip('\n')
    out, err = run(code)
    assert err is not None, f"{t['id']}: программа не падает"
    assert err[1] not in t['wrong'] and len(set(t['wrong'])) == len(t['wrong']), f"{t['id']}: неверные варианты"
    return dict(id=t['id'], type='errname', topic=t['topic'], code=code, choices=[err[1]] + t['wrong'], line=err[0])


# ---------- «Напиши сам» с наборами входных данных ----------
def run_io(src, inp):
    """Запускает программу; input() по очереди отдаёт числа набора. Возвращает вывод."""
    it = iter(inp)

    def fake_input(prompt=''):
        try:
            return next(it)
        except StopIteration:
            raise AssertionError('программа просит больше чисел, чем в наборе')
    out = io.StringIO()
    # Неверное решение с циклом может не остановиться: после MAX_LINES выполненных строк — ошибка (= «попалось»)
    left = [MAX_LINES]

    def guard(frame, event, arg):
        if frame.f_code.co_filename != '<write>':
            return None
        if event == 'line':
            left[0] -= 1
            if left[0] < 0:
                raise AssertionError('бесконечный цикл')
        return guard
    sys.settrace(guard)
    try:
        with contextlib.redirect_stdout(out):
            exec(compile(src, '<write>', 'exec'), {'__name__': '__base__', 'input': fake_input})
    finally:
        sys.settrace(None)
    rest = list(it)
    assert not rest, f'программа не прочитала числа {rest}'
    return out.getvalue().rstrip('\n')


def passes_checks(w, code):
    return (all(re.search(CHECKS[k], code, re.M) for k in w['need']) and
            not any(re.search(CHECKS[k], code, re.M) for k in w.get('ban', [])))


def build_write(w):
    code = w['solution'].strip('\n')
    assert passes_checks(w, code), f"{w['id']}: эталон не проходит проверки need / ban"
    runs = []
    for inp in w['runs']:
        try:
            out = in_folder(w.get('files'), run_io, code, inp)   # files — свой модуль рядом с программой (Б 19)
        except Exception as e:
            raise AssertionError(f"{w['id']}: эталон падает на {inp}: {e!r}")
        runs.append(dict(inp=inp, out=out))
    outs = [r['out'] for r in runs]
    assert len(set(outs)) == len(outs), f"{w['id']}: у двух наборов одинаковый вывод — набор ничего не добавляет"
    # Каждое неверное решение должно попасться: на проверке признаков или на одном из запусков
    for k, bad in enumerate(w.get('wrong', [])):
        bad = bad.strip('\n')
        if not passes_checks(w, bad):
            continue
        caught = False
        for r in runs:
            try:
                caught = caught or in_folder(w.get('files'), run_io, bad, r['inp']) != r['out']
            except Exception:
                caught = True
        assert caught, f"{w['id']}: неверное решение {k + 1} проходит все проверки и все запуски"
    assert w.get('wrong'), f"{w['id']}: нужны неверные решения — без них не видно, что наборы что-то ловят"
    r = dict(id=w['id'], level=w.get('level'), starter=w.get('starter', ''), solution=code, runs=runs,
             need=[[k, CHECKS[k]] for k in w['need']], ban=[[k, CHECKS[k]] for k in w.get('ban', [])], literal='')
    if w['runs'] == [[]]:          # без ввода: один запуск, страница сверяет один вывод
        r['out'] = runs[0]['out']
        del r['runs']
    return r


def main(write=True):
    """Собирает data/base.js; write=False — только вернуть текст файла (сверка tools/check_base.py)."""
    data = {}
    for page, spec in PAGES.items():
        demos = [dict(id=d['id'], code=d['code'].strip('\n'), steps=trace(d['code'].strip('\n'))) for d in spec['demos']]
        tasks = [build_trace(t) if t['type'] == 'trace' else build_errname(t) if t['type'] == 'errname' else build(t) for t in spec['tasks']]
        # Повторение (PYTRACK.md, «Как устроен урок» п. 6): задание с полем recap='base-…' — по прошлому уроку трека.
        # Своя тема (topic_<…>) ему не нужна: в «Повтори» оно называет свой урок и ведёт на него
        for t, src in zip(tasks, spec['tasks']):
            if src.get('recap'):
                t['recap'] = t['topic'] = src['recap']
        # Устройство урока (PYTRACK.md): 3 примера, игра из 8 заданий + трассировка, 6 задач ★★ ★★ ★★★.
        # Проект (PROJECT = True) — только шаги «Напиши сам», не меньше трёх
        ws = WRITES.get(page, [])
        if spec['project']:
            assert not spec['demos'] and not spec['tasks'] and len(ws) >= 3, f'{page}: у проекта только шаги, не меньше 3'
        elif spec['kind'] == 'exam':
            # экзамен: без примеров, 20 заданий по всем блокам (трассировка тоже) и 3 задачи «Напиши сам»
            assert not spec['demos'] and len(tasks) >= 20 and len(ws) == 3, f'{page}: экзамен — 20 заданий и 3 задачи'
        elif spec['kind'] == 'entry':
            # входной тест: тема задания = блок трека; первый блок с ошибкой — урок, с которого начинать
            e = spec['entry']
            assert not spec['demos'] and not ws and 12 <= len(tasks) <= 20, f'{page}: входной тест — 12–20 заданий, без задач'
            assert {t['topic'] for t in tasks} <= set(e['order']) and set(e['pages']) == set(e['order']), f'{page}: темы теста = блоки ENTRY'
        else:
            assert len(spec['demos']) == 3, f'{page}: примеров должно быть 3'
            assert len(tasks) >= 9 and any(t['type'] == 'trace' for t in tasks), f'{page}: игра — 8 заданий + трассировка'
            assert [w.get('level') for w in ws] == [1, 1, 2, 2, 3, 3], f'{page}: 6 задач уровней 1, 1, 2, 2, 3, 3'
            # С Б 02 игра начинается с 2–3 вопросов-повторений по прошлым урокам трека (не по этому и не по проектам)
            rc = [t for t in tasks if t.get('recap')]
            if LESSONS.index(page) > 0:
                assert 2 <= len(rc) <= 3 and tasks[:len(rc)] == rc, f'{page}: в начале игры 2–3 вопроса-повторения'
                assert len(tasks) - len(rc) >= 9, f'{page}: кроме повторения — 8 заданий + трассировка'
            for t in rc:
                assert t['type'] in ('out', 'bug', 'errname'), f"{t['id']}: повторение — «что выведет?», «где ошибка?» или «какую ошибку»"
                assert t['recap'] in LESSONS and LESSONS.index(t['recap']) < LESSONS.index(page), f"{t['id']}: recap — прошлый урок трека"
        data[page] = dict(demos=demos, tasks=tasks, writes=[build_write(w) for w in WRITES.get(page, [])])
        if spec['entry']:
            data[page]['entry'] = spec['entry']

    ids = [d['id'] for s in PAGES.values() for d in s['demos'] + s['tasks']] + [w['id'] for ws in WRITES.values() for w in ws]
    assert len(ids) == len(set(ids)), 'повтор id'
    assert set(WRITES) <= set(PAGES)

    # Страницы трека в каталоге (поле base) = страницы с заданиями
    cat = open(os.path.join(ROOT, 'assets', 'catalog.js'), encoding='utf-8').read()
    listed = re.findall(r"id:\s*'(base-[a-z0-9-]+)'", cat)
    assert ONLY or sorted(listed) == sorted(PAGES), f'в catalog.js страницы {listed}, а заданий — к {sorted(PAGES)}'
    assert set(PAGES) <= set(listed), f'страниц {sorted(set(PAGES) - set(listed))} нет в catalog.js'

    # Все тексты есть в STR.ru страниц; подписи проверок — в UI движка
    ui = open(os.path.join(ROOT, 'assets', 'pytasks.js'), encoding='utf-8').read()
    for page, spec in PAGES.items():
        src = open(os.path.join(ROOT, 'viz', page, 'index.html'), encoding='utf-8').read()
        ru = src[src.index('ru: {'):]
        need = []
        for d in spec['demos']:
            need += ['ex_' + d['id'], 'exb_' + d['id']]
        for t in spec['tasks']:
            need += ['x_' + t['id']] + ([] if t.get('recap') else ['topic_' + t['topic']]) + (['g_' + t['id']] if t['type'] == 'parsons' else [])
        need += ['w_' + w['id'] for w in WRITES.get(page, [])]
        # Подсказка по запросу (h_<id>, схема Б 07): у задач ★★★ уроков и у каждого шага проекта
        need += ['h_' + w['id'] for w in WRITES.get(page, []) if spec['project'] or (spec['kind'] == 'lesson' and w.get('level') == 3)]
        for k in need:
            assert re.search(r'\b' + k + r':', ru), f'в STR.ru страницы {page} нет ключа {k}'
        for w in WRITES.get(page, []):
            for k in w['need']:
                assert 'chk_' + k + ':' in ui or re.search(r'\bchk_' + k + r':', ru), f'нет подписи chk_{k} (UI pytasks.js или STR {page})'
            for k in w.get('ban', []):
                assert 'ban_' + k + ':' in ui or re.search(r'\bban_' + k + r':', ru), f'нет подписи ban_{k} (UI pytasks.js или STR {page})'

    js = ('/* Трек «Основы Python»: пошаговые примеры, задания, трассировка и «Напиши сам» с наборами входных данных.\n'
          '   Сгенерировано tools/build_base.py — руками не править. Все ответы записал настоящий Python. */\n'
          'window.PYBASE = ' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';\n')
    if not write or ONLY:          # BASE_ONLY — проверка одного урока: файл данных не пишем
        if ONLY:
            print('BASE_ONLY: проверено', ', '.join(sorted(PAGES)), '— data/base.js не записан')
        return js
    with open(os.path.join(ROOT, 'data', 'base.js'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(js)
    for page, d in data.items():
        info = [f"{x['id']} шагов {len(x['steps'])}" for x in d['demos']]
        for t in d['tasks']:
            info.append(f"{t['id']} строка {t['line']} {t['err']}" if t['type'] == 'bug'
                        else f"{t['id']} порядков {len(t['orders'])}" if t['type'] == 'parsons'
                        else f"{t['id']} строк таблицы {len(t['rows'])}" if t['type'] == 'trace'
                        else f"{t['id']} ошибка {t['choices'][0]} (строка {t['line']})" if t['type'] == 'errname'
                        else f"{t['id']} = {t['choices'][0]!r}")
        info += [f"{w['id']} {'★' * (w['level'] or 0)} " + (' | '.join(r['out'].replace('\n', '/') for r in w['runs']) if 'runs' in w else w['out'].replace('\n', '/'))
                 for w in d['writes']]
        print(page + ':\n  ' + '\n  '.join(info))
    print(f'data/base.js записан ({len(js) // 1024} КБ)')


if __name__ == '__main__':
    main()
