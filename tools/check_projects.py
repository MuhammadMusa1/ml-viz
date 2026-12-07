"""Сверка страницы «Проекты для самостоятельной работы» (projects/index.html) с настоящим Python.

Примеры загрузки данных лежат в странице между метками /* data:start */ … /* data:end */ (строгий JSON).
- Каждый пример запускается (Colab-only `files.upload` — только компилируется):
  ссылка на пингвинов курса подменяется локальным data/penguins.csv, CSV «из русского Excel»
  (разделитель «;», cp1251, запятая в дробях) сверка создаёт сама. Вывод сверяется с полем out.
- «Первый взгляд» (look) запускается после загрузки пингвинов.
- Числа в тексте страницы: вина 178 строк / 3 сорта, опухоли 569 строк / 2 класса.
- Уроки проектов «после урока N» совпадают с COURSE.projects в catalog.js (по ним уроки ставят кнопку),
  страницы-опоры проектов есть в каталоге, ключи STR p<n>_* и load_<id> есть.

Запуск: python tools/check_projects.py
"""
import contextlib
import io
import json
import os
import re
import sys
import tempfile
from pathlib import Path

from sklearn.datasets import load_breast_cancer, load_wine

sys.path.insert(0, str(Path(__file__).parent))
from expect import done, expect  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
page = (ROOT / 'projects' / 'index.html').read_text(encoding='utf-8')
catalog = (ROOT / 'assets' / 'catalog.js').read_text(encoding='utf-8')
D = json.loads(page.split('/* data:start */')[1].split('/* data:end */')[0])
keys = set(re.findall(r"^\s*(\w+):", page, re.M)) | set(re.findall(r",\s*(\w+):\s*'", page))
COURSE_CSV = 'https://raw.githubusercontent.com/MuhammadMusa1/ml-viz/main/data/penguins.csv'


def run(code, env):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        exec(compile(code, '<example>', 'exec'), env)
    return buf.getvalue().strip()


errors = []
code = {c['id']: c for c in D['code']}
tmp = tempfile.mkdtemp()
cwd = os.getcwd()
os.chdir(tmp)
try:
    # CSV, как его сохраняет русский Excel: «;», cp1251, запятая в дробях
    with open('opros.csv', 'w', encoding='cp1251', newline='') as f:
        f.write('класс;сон_часов;оценка\n7А;7,5;4\n7А;8;5\n7Б;7;4\n')
    shared = {}
    for c in D['code']:
        src = c['code']
        if 'google.colab' in src:
            compile(src, c['id'], 'exec')       # в Colab: окно выбора файла, здесь только синтаксис
            continue
        if c['id'] == 'url':
            assert COURSE_CSV in src, 'ссылка на пингвинов курса поменялась'
            src = src.replace(COURSE_CSV, str(ROOT / 'data' / 'penguins.csv').replace('\\', '/'))
        env = shared if c['id'] in ('url', 'look') else {}
        out = run(src, env)
        print(f'--- {c["id"]}\n{out}')
        want = c.get('out', c.get('test_out'))
        if want is not None and out != want:
            errors.append(f'{c["id"]}: вывод {out!r}, на странице {want!r}')
finally:
    os.chdir(cwd)

# Числа из таблицы «Где взять данные»
w, b = load_wine(), load_breast_cancer()
expect('вина: 178 строк, 3 сорта', (len(w.target), len(set(w.target))), (178, 3))
expect('опухоли: 569 строк, 2 класса', (len(b.target), len(set(b.target))), (569, 2))
for txt in ['Вина (178 строк, 3 сорта)', 'опухоли (569 строк, 2 класса)']:
    if txt not in page:
        errors.append(f'в тексте нет «{txt}» — поправь сверку или текст')

# Проекты ↔ каталог
m = re.search(r'projects:\s*\[([\d,\s]+)\]', catalog)
course = [int(x) for x in m.group(1).split(',')] if m else []
after = [p['lesson'] for p in D['projects'] if p['id'].startswith('after-')]
if course != after:
    errors.append(f'COURSE.projects в catalog.js {course}, а на странице «после урока» {after}')
ids = set(re.findall(r"id:\s*'([\w-]+)'", catalog))
for p in D['projects']:
    for pg in p['pages']:
        if pg not in ids:
            errors.append(f'проект {p["n"]}: страницы {pg} нет в catalog.js')
    for k in ['title', 'time', 'link', 'learn', 'done']:
        if f'p{p["n"]}_{k}' not in keys:
            errors.append(f'нет ключа STR p{p["n"]}_{k}')
for c in D['code']:
    for k in [f'load_{c["id"]}'] + ([c['note']] if 'note' in c else []):
        if k not in keys:
            errors.append(f'нет ключа STR {k}')

print(f'\nПримеров кода: {len(D["code"])}, проектов: {len(D["projects"])}')
if errors:
    print('ОШИБКИ:')
    for e in errors:
        print('  x', e)
    sys.exit(1)
done()
