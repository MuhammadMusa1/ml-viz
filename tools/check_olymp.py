# -*- coding: utf-8 -*-
"""Сверка страницы olympiad/index.html («Олимпиады по ИИ: подготовка»).

- шаблон тренировки на время запускается настоящим Python, вывод = «Что должно получиться» (out);
- страницы-опоры недель есть в каталоге и готовы, главы учебника существуют;
- у каждой олимпиады и недели есть тексты, у блоков — заголовки;
- расчёт «Сколько у тебя времени» (window.OLYMP.advise) — в Chromium с file:// на граничных датах:
  12 недель — полный план, 6–11 — сжатый, меньше 6 — олимпиадный режим, прошедшая дата — «прошла».

Запуск: python tools/check_olymp.py
"""
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')
ROOT = Path(__file__).resolve().parent.parent
PAGE = ROOT / 'olympiad' / 'index.html'
errors = []


def fail(msg):
    errors.append(msg)
    print('  ОШИБКА:', msg)


html = PAGE.read_text(encoding='utf-8')
data = json.loads(re.search(r'/\* data:start \*/(.*?)/\* data:end \*/', html, re.S).group(1))
cat = (ROOT / 'assets' / 'catalog.js').read_text(encoding='utf-8')
ready = set(re.findall(r"\{ id: '([a-z0-9-]+)',[^\n]*?status: 'ready'", cat))

print('Тексты и ссылки')
for o in data['olympiads']:
    for k in ('name', 'where', 'who'):
        if not re.search(r"\bo_%s_%s:" % (o['id'], k), html):
            fail('нет текста o_%s_%s' % (o['id'], k))
for w in data['weeks']:
    for k in ('title', 'learn', 'done'):
        if not re.search(r"\bw%d_%s:" % (w['n'], k), html):
            fail('нет текста w%d_%s' % (w['n'], k))
    for pid in w['pages']:
        if pid not in ready:
            fail('неделя %d: страницы %s нет в каталоге или она не готова' % (w['n'], pid))
    for b, _ in w.get('book', []):
        if not (ROOT / 'book' / 'ml' / (b + '.html')).exists():
            fail('неделя %d: нет главы book/ml/%s.html' % (w['n'], b))
for pid in data['express']:
    if pid not in ready:
        fail('экспресс: страницы %s нет в каталоге или она не готова' % pid)
for b in sorted({w['block'] for w in data['weeks']}):
    if not re.search(r"\bb%d_title:" % b, html):
        fail('нет заголовка блока b%d_title' % b)
if [w['n'] for w in data['weeks']] != list(range(1, 13)):
    fail('недели должны идти 1…12')
print('  олимпиад: %d, недель: %d' % (len(data['olympiads']), len(data['weeks'])))

print('Шаблон тренировки')
with tempfile.TemporaryDirectory() as tmp:
    r = subprocess.run([sys.executable, '-c', data['code']], cwd=tmp, capture_output=True, text=True, encoding='utf-8',
                       env=dict(os.environ, PYTHONIOENCODING='utf-8'))
    got = r.stdout.strip()
    if r.returncode != 0:
        fail('шаблон падает: ' + r.stderr.strip().splitlines()[-1])
    elif got != data['out']:
        fail('вывод шаблона %r ≠ out %r' % (got, data['out']))
    else:
        print('  вывод совпадает:', got.replace('\n', ' · '))
    if not (Path(tmp) / 'submission.csv').exists():
        fail('шаблон не записал submission.csv')

print('Шпаргалка')
CS = ROOT / 'olympiad' / 'cheatsheet.html'
cs_html = CS.read_text(encoding='utf-8')
cs = json.loads(re.search(r'/\* data:start \*/(.*?)/\* data:end \*/', cs_html, re.S).group(1))
for blk in cs['blocks']:
    for k in ('', '_note'):
        if not re.search(r"\bcs_%s%s:" % (blk['id'], k), cs_html):
            fail('шпаргалка: нет текста cs_%s%s' % (blk['id'], k))
# Учебная задача: вина + id + текстовый столбец + пропуски, ответа в test нет
PREP = '''
import numpy as np, pandas as pd
from sklearn.datasets import load_wine
from sklearn.model_selection import train_test_split
df = load_wine(as_frame=True).frame
df.insert(0, 'id', range(1, len(df) + 1))
df['region'] = np.where(df['alcohol'] > 13, 'north', 'south')
df.loc[df.index % 17 == 0, 'magnesium'] = np.nan
tr, te = train_test_split(df, test_size=0.3, random_state=42)
tr.to_csv('train.csv', index=False)
te.drop(columns='target').to_csv('test.csv', index=False)
'''
with tempfile.TemporaryDirectory() as tmp:
    env = dict(os.environ, PYTHONIOENCODING='utf-8')
    subprocess.run([sys.executable, '-c', PREP], cwd=tmp, check=True, env=env)
    prog = '\n'.join(b['code'] for b in cs['blocks'])
    r = subprocess.run([sys.executable, '-W', 'error::FutureWarning', '-c', prog], cwd=tmp, capture_output=True, text=True, encoding='utf-8', env=env)
    if r.returncode != 0:
        fail('код шпаргалки падает: ' + (r.stderr.strip().splitlines() or ['?'])[-1])
    else:
        import csv
        rows = list(csv.reader(open(Path(tmp) / 'submission.csv', encoding='utf-8')))
        if rows[0] != ['id', 'target'] or len(rows) - 1 != 54:
            fail('шпаргалка: файл ответа %s, строк %d' % (rows[0], len(rows) - 1))
        else:
            print('  %d блоков выполнены подряд, submission.csv: %d строк' % (len(cs['blocks']), len(rows) - 1))

print('Расчёт «Сколько у тебя времени»')
try:
    from playwright.sync_api import sync_playwright
except ImportError:
    fail('нужен playwright: pip install playwright && playwright install chromium')
else:
    # [год, месяц(0…11), день] олимпиады, «сегодня» → вид плана, недель
    cases = [
        ([2027, 2, 16], [2026, 11, 10], 'full', 13),    # AI.BY от 10.12.2026: 96 дней
        ([2027, 2, 16], [2026, 11, 22], 'full', 12),    # ровно 84 дня — ещё полный
        ([2027, 2, 16], [2026, 11, 23], 'short', 11),
        ([2027, 2, 16], [2027, 1, 2], 'short', 6),      # 42 дня
        ([2027, 2, 16], [2027, 1, 3], 'sprint', 5),
        ([2027, 2, 16], [2027, 2, 9], 'sprint', 1),     # ровно неделя
        ([2027, 2, 16], [2027, 2, 10], 'express', 0),   # 6 дней — «Если осталось 2–3 дня»
        ([2027, 2, 16], [2027, 2, 16], 'express', 0),   # в день олимпиады
        ([2027, 2, 16], [2027, 2, 17], 'past', None),
        ([2027, 3, 1], [2027, 2, 1], 'sprint', 4),      # через переход на летнее время — дни целые
    ]
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page()
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(PAGE.as_uri())
        pg.wait_for_timeout(300)
        for day, now, kind, weeks in cases:
            a = pg.evaluate('([d, n]) => { const r = OLYMP.advise(new Date(d[0], d[1], d[2]), new Date(n[0], n[1], n[2]));'
                            ' return r.past ? {kind: "past"} : {kind: r.kind, weeks: r.weeks}; }', [day, now])
            ok = a['kind'] == kind and (weeks is None or a.get('weeks') == weeks)
            print('  %s %s → %s' % ('✓' if ok else '✕', now, a))
            if not ok:
                fail('advise(%s, %s) = %s, ожидалось %s %s' % (day, now, a, kind, weeks))
        forms = pg.evaluate('[1, 2, 5, 11, 12, 21, 22, 25].map(n => n + " " + OLYMP.plural(n, "неделя", "недели", "недель"))')
        if forms != ['1 неделя', '2 недели', '5 недель', '11 недель', '12 недель', '21 неделя', '22 недели', '25 недель']:
            fail('окончания: %s' % forms)
        # Выбор AI.BY в списке ставит дату и рисует совет
        pg.select_option('#olyPick', 'aiby')
        pg.wait_for_timeout(100)
        if pg.input_value('#olyDate') != '2027-03-16' or 'До олимпиады' not in pg.inner_text('#whenOut'):
            fail('выбор AI.BY не поставил дату или не показал совет')
        if errs:
            fail('ошибки на странице: %s' % errs)
        b.close()

print('Ошибок нет' if not errors else 'Ошибок: %d' % len(errors))
sys.exit(1 if errors else 0)
