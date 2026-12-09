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
import io
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_warmup import build                     # noqa: E402  задания out / bug / parsons
from build_pystart import trace, CHECKS as PY_CHECKS  # noqa: E402  шаги примеров и проверки «Напиши сам»

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Проверки признаков решения: общие с «Python с нуля» + свои. Подписи — chk_<ключ> / ban_<ключ> в UI pytasks.js
CHECKS = dict(PY_CHECKS, **{
    'input': r'\binput\s*\(', 'intInput': r'\bint\s*\(\s*input\s*\(',
    'floordiv': r'//', 'mod': r'%', 'round': r'\bround\s*\(',
    'strDigits': r'\bstr\s*\(',          # цифры числа — арифметикой, а не через текст
})

PAGES = {
    # ---------- Б 03: арифметика ----------
    'base-arith': dict(
        demos=[
            dict(id='a3x', code='''
a = 17
b = 5
print(a / b)
print(a // b)
print(a % b)
print(b * (a // b) + a % b)
'''),
            dict(id='a3y', code='''
minutes = 135
hours = minutes // 60
rest = minutes % 60
print(hours, "ч", rest, "мин")
'''),
            dict(id='a3z', code='''
n = 472
last = n % 10
n = n // 10
middle = n % 10
first = n // 10
print(first, middle, last)
print(first + middle + last)
'''),
        ],
        tasks=[
            dict(id='a3a', type='out', topic='floordiv', code='''
print(17 // 5, 17 % 5)
''', wrong=['3.4 2', '3 0.4', '2 3']),
            dict(id='a3b', type='out', topic='div', code='''
print(10 / 2)
''', wrong=['5', '5,0', '2']),
            dict(id='a3c', type='out', topic='order', code='''
print(2 + 3 * 4)
''', wrong=['20', '24', '9']),
            dict(id='a3d', type='out', topic='pow', code='''
x = 2 ** 3
print(x)
''', wrong=['6', '9', '23']),
            dict(id='a3e', type='out', topic='round', code='''
print(round(7 / 3, 2))
''', wrong=['2.3', '2.333', '2']),
            dict(id='a3f', type='bug', topic='err', code='''
apples = 10
kids = 0
each = apples // kids
print(each)
'''),
            dict(id='a3g', type='bug', topic='err', code='''
price = 120
count = 3
total = price * count
print("Итого:", total
'''),
            dict(id='a3h', type='parsons', topic='floordiv', code='''
minutes = 200
hours = minutes // 60
rest = minutes % 60
print(hours, rest)
'''),
            dict(id='a3t', type='trace', topic='mod', code='''
a = 23
b = a // 5
c = a % 5
a = b * 5 + c
print(a, b, c)
'''),
        ]),
}

# «Напиши сам»: level — ★ по образцу / ★★ сообразить / ★★★ сначала на бумаге.
# runs — наборы входных данных (числа, которые ученик вводит по одному); wrong — типичные неверные решения
WRITES = {
    'base-arith': [
        dict(id='w3a', level=1, need=['intInput', 'floordiv', 'mod', 'print'], starter='pieces = int(input())\npeople = int(input())\n',
             runs=[['8', '3'], ['12', '4'], ['7', '10']], solution='''
pieces = int(input())
people = int(input())
print(pieces // people, pieces % people)
''', wrong=['''
pieces = int(input())
people = int(input())
print(pieces / people, pieces % people)
''', '''
pieces = int(input())
people = int(input())
print(pieces % people, pieces // people)
''']),
        dict(id='w3b', level=1, need=['intInput', 'print'], starter='a = int(input())\nb = int(input())\n',
             runs=[['3', '4'], ['5', '5'], ['10', '1']], solution='''
a = int(input())
b = int(input())
print(a * b, 2 * (a + b))
''', wrong=['''
a = int(input())
b = int(input())
print(a * b, 2 * a + b)
''', '''
a = int(input())
b = int(input())
print(a * b, a + b)
''']),
        dict(id='w3c', level=2, need=['intInput', 'mod', 'print'], starter='n = int(input())\n',
             runs=[['2024'], ['77'], ['5']], solution='''
n = int(input())
print(n % 10, n % 2)
''', wrong=['''
n = int(input())
print(n // 10, n % 2)
''', '''
n = int(input())
print(n % 10, n // 2)
''']),
        dict(id='w3d', level=2, need=['intInput', 'round', 'print'], starter='price = int(input())\npercent = int(input())\n',
             runs=[['1000', '15'], ['250', '10'], ['99', '50']], solution='''
price = int(input())
percent = int(input())
print(round(price * (100 - percent) / 100, 2))
''', wrong=['''
price = int(input())
percent = int(input())
print(round(price - percent, 2))
''', '''
price = int(input())
percent = int(input())
print(round(price * percent / 100, 2))
''']),
        dict(id='w3e', level=3, need=['intInput', 'floordiv', 'mod', 'print'], ban=['strDigits'], starter='n = int(input())\n',
             runs=[['472'], ['100'], ['999']], solution='''
n = int(input())
a = n // 100
b = n // 10 % 10
c = n % 10
print(a + b + c)
''', wrong=['''
n = int(input())
print(n // 100 + n // 10 + n % 10)
''', '''
n = int(input())
print(n % 100 + n % 10)
''']),
        dict(id='w3f', level=3, need=['intInput', 'floordiv', 'mod', 'print'], starter='s = int(input())\n',
             runs=[['380'], ['90'], ['1000'], ['170']], solution='''
s = int(input())
n100 = s // 100
s = s % 100
n50 = s // 50
s = s % 50
n10 = s // 10
print(n100, n50, n10)
''', wrong=['''
s = int(input())
print(s // 100, s // 50, s // 10)
''', '''
s = int(input())
print(s // 100, s % 100 // 50, s % 100 // 10)
''']),
    ],
}


# ---------- трассировка ----------
def build_trace(t):
    code = t['code'].strip('\n')
    lines = code.split('\n')
    steps = trace(code)
    tree = ast.parse(code)
    # Строка «имя = число» — простое присваивание: такую клетку даём заполненной (это не вычисление)
    given_lines = {n.lineno for n in tree.body if isinstance(n, ast.Assign) and isinstance(n.value, ast.Constant)}
    # Какие переменные строка присваивает (a = …, a += …): такая клетка — для ученика, даже если значение не поменялось
    assigned = {}
    for n in ast.walk(tree):
        if isinstance(n, (ast.Assign, ast.AugAssign)):
            for tg in (n.targets if isinstance(n, ast.Assign) else [n.target]):
                for x in ast.walk(tg):
                    if isinstance(x, ast.Name):
                        assigned.setdefault(n.lineno, set()).add(x.id)
    names = []
    for st in steps:
        for v in st['vars']:
            if v[0] not in names:
                names.append(v[0])
    rows, printed = [], False
    for k in range(len(steps) - 1):
        before, after = steps[k], steps[k + 1]
        assert not after.get('ret') and not before.get('local'), f"{t['id']}: трассировка пока только без функций"
        b = {v[0]: v[1] for v in before['vars']}
        a = {v[0]: v[1] for v in after['vars']}
        line = before['line']
        cells = []
        for nm in names:
            if nm in a and (b.get(nm) != a[nm] or nm in assigned.get(line, ())):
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
    with contextlib.redirect_stdout(out):
        exec(compile(src, '<write>', 'exec'), {'__name__': '__base__', 'input': fake_input})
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
            out = run_io(code, inp)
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
                caught = caught or run_io(bad, r['inp']) != r['out']
            except Exception:
                caught = True
        assert caught, f"{w['id']}: неверное решение {k + 1} проходит все проверки и все запуски"
    assert w.get('wrong'), f"{w['id']}: нужны неверные решения — без них не видно, что наборы что-то ловят"
    return dict(id=w['id'], level=w['level'], starter=w.get('starter', ''), solution=code, runs=runs,
                need=[[k, CHECKS[k]] for k in w['need']], ban=[[k, CHECKS[k]] for k in w.get('ban', [])], literal='')


def main(write=True):
    """Собирает data/base.js; write=False — только вернуть текст файла (сверка tools/check_base.py)."""
    data = {}
    for page, spec in PAGES.items():
        demos = [dict(id=d['id'], code=d['code'].strip('\n'), steps=trace(d['code'].strip('\n'))) for d in spec['demos']]
        tasks = [build_trace(t) if t['type'] == 'trace' else build(t) for t in spec['tasks']]
        data[page] = dict(demos=demos, tasks=tasks, writes=[build_write(w) for w in WRITES.get(page, [])])

    ids = [d['id'] for s in PAGES.values() for d in s['demos'] + s['tasks']] + [w['id'] for ws in WRITES.values() for w in ws]
    assert len(ids) == len(set(ids)), 'повтор id'
    assert set(WRITES) <= set(PAGES)

    # Страницы трека в каталоге (поле base) = страницы с заданиями
    cat = open(os.path.join(ROOT, 'assets', 'catalog.js'), encoding='utf-8').read()
    listed = re.findall(r"id:\s*'(base-[a-z]+)'", cat)
    assert sorted(listed) == sorted(PAGES), f'в catalog.js страницы {listed}, а заданий — к {sorted(PAGES)}'

    # Все тексты есть в STR.ru страниц; подписи проверок — в UI движка
    ui = open(os.path.join(ROOT, 'assets', 'pytasks.js'), encoding='utf-8').read()
    for page, spec in PAGES.items():
        src = open(os.path.join(ROOT, 'viz', page, 'index.html'), encoding='utf-8').read()
        ru = src[src.index('ru: {'):]
        need = []
        for d in spec['demos']:
            need += ['ex_' + d['id'], 'exb_' + d['id']]
        for t in spec['tasks']:
            need += ['x_' + t['id'], 'topic_' + t['topic']] + (['g_' + t['id']] if t['type'] == 'parsons' else [])
        need += ['w_' + w['id'] for w in WRITES.get(page, [])]
        for k in need:
            assert re.search(r'\b' + k + r':', ru), f'в STR.ru страницы {page} нет ключа {k}'
        for w in WRITES.get(page, []):
            for k in w['need']:
                assert 'chk_' + k + ':' in ui, f'в UI pytasks.js нет подписи chk_{k}'
            for k in w.get('ban', []):
                assert 'ban_' + k + ':' in ui, f'в UI pytasks.js нет подписи ban_{k}'

    js = ('/* Трек «Основы Python»: пошаговые примеры, задания, трассировка и «Напиши сам» с наборами входных данных.\n'
          '   Сгенерировано tools/build_base.py — руками не править. Все ответы записал настоящий Python. */\n'
          'window.PYBASE = ' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';\n')
    if not write:
        return js
    with open(os.path.join(ROOT, 'data', 'base.js'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(js)
    for page, d in data.items():
        info = [f"{x['id']} шагов {len(x['steps'])}" for x in d['demos']]
        for t in d['tasks']:
            info.append(f"{t['id']} строка {t['line']} {t['err']}" if t['type'] == 'bug'
                        else f"{t['id']} порядков {len(t['orders'])}" if t['type'] == 'parsons'
                        else f"{t['id']} строк таблицы {len(t['rows'])}" if t['type'] == 'trace'
                        else f"{t['id']} = {t['choices'][0]!r}")
        info += [f"{w['id']} ★{w['level']} " + ' | '.join(r['out'].replace('\n', '/') for r in w['runs']) for w in d['writes']]
        print(page + ':\n  ' + '\n  '.join(info))
    print(f'data/base.js записан ({len(js) // 1024} КБ)')


if __name__ == '__main__':
    main()
