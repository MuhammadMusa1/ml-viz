"""Раздел «Python с нуля» (viz/py-*): примеры и задания -> data/pystart.js.

Как и в разминках (tools/build_warmup.py), ответы руками не пишем: каждую программу запускает настоящий Python.
  • Пошаговые примеры: sys.settrace записывает перед каждой строкой, что лежит в переменных и что уже напечатано.
    Страница показывает это кнопками «Шаг» / «Назад» — как отладчик, но без установки программ.
  • Задания (out / bug / parsons): вывод, строку ошибки и все верные порядки строк считает build() из build_warmup.py.
Руками пишутся только неверные варианты — скрипт проверяет, что они действительно неверные.
  • files страницы (Py 08, Py 09) — папка программы: перед каждым запуском создаётся заново во временной папке;
    свой модуль из неё (import api) после запуска выгружается.

Запуск:  pip install pandas numpy matplotlib   (страницы py-pandas, py-csv, py-numpy, py-plot)
         python tools/build_pystart.py
Тексты (ex_<id> подпись примера, exb_<id> кнопка примера, x_<id>, g_<id>, topic_<тема>, w_<id> условие «Напиши сам»)
— в STR страницы viz/<page>/index.html.
  • «Напиши сам» (WRITES): эталон решения запускает настоящий Python; его вывод страница показывает для сверки,
    а проверки need / ban (CHECKS) скрипт сначала прогоняет на самом эталоне.
"""
import ast
import contextlib
import inspect
import io
import json
import os
import pathlib
import re
import shutil
import sys
import tempfile
import types

import base64
import hashlib

import matplotlib
matplotlib.use('Agg')                     # рисуем в файл, без окна
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_warmup  # noqa: E402
from build_warmup import build  # noqa: E402  (тот же проверенный сборщик заданий)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ---------- Графики (Py 13) ----------
# plt.show() в программе ученика = картинка в выводе, как в Colab. Сборка сохраняет её в PNG и печатает
# в вывод метку [[img:хеш]]; страница ставит на её место картинку. Раз картинка — часть вывода,
# «Собери программу» сверяет и её: порядок строк верный, только если график вышел тот же.
plt.rcParams.update({'figure.figsize': (4.8, 3.2), 'font.size': 12, 'savefig.dpi': 120})
IMGS = {}


def _show(*args, **kw):
    buf = io.BytesIO()
    plt.gcf().savefig(buf, format='png', bbox_inches='tight', metadata={'Software': None})
    plt.close('all')
    png = buf.getvalue()
    h = hashlib.md5(png).hexdigest()[:10]
    IMGS[h] = png
    print(f'[[img:{h}]]')


plt.show = _show
IMG_RE = re.compile(r'\[\[img:([0-9a-f]{10})\]\]')
_run0 = build_warmup.run


def run(src):
    """Как build_warmup.run, но с чистым листом: незакрытый рисунок прошлой программы не попадёт в следующую."""
    plt.close('all')
    return _run0(src)


build_warmup.run = run                    # build() из разминок тоже запускает программы через чистый лист

# Py 11: 8 пингвинов из data/penguins.csv (настоящие строки, 5 столбцов; у четвёртого замеров нет — как в полной таблице)
CSV_MINI = '''species,island,bill_length_mm,flipper_length_mm,body_mass_g
Adelie,Torgersen,39.1,181,3750
Adelie,Torgersen,39.5,186,3800
Adelie,Torgersen,40.3,195,3250
Adelie,Torgersen,,,
Gentoo,Biscoe,46.1,211,4500
Gentoo,Biscoe,50.0,230,5700
Chinstrap,Dream,46.5,192,3500
Chinstrap,Dream,50.0,196,3900
'''

TABLE = '''import pandas as pd
df = pd.DataFrame({
    "species": ["Adelie", "Gentoo", "Adelie"],
    "mass": [3000, 5000, 4000],
})
'''

# Py 09: учебный «сервер нейросети» (страница показывает этот файл как есть)
API_PY = '''# api.py — учебный «сервер нейросети»: без интернета, но ведёт себя как настоящий.
# Думает 3 секунды, ответ присылает текстом JSON, на пустой вопрос — ошибка 400.
import json

ANSWERS = {"пингвин": "Птица, которая плавает.", "gentoo": "Самый тяжёлый вид."}


def ask(question, timeout=10):
    if timeout < 3:
        raise TimeoutError("сервер не ответил за " + str(timeout) + " с")
    if question == "":
        return json.dumps({"status": 400, "error": "пустой вопрос"}, ensure_ascii=False)
    text = ANSWERS.get(question.lower(), "Не знаю.")
    return json.dumps({"status": 200, "answer": {"text": text}}, ensure_ascii=False)
'''

PAGES = {
    # ---------- Py 01: print и переменные ----------
    'py-print': dict(
        demos=[
            dict(id='p1x', code='''
print("Привет, пингвин!")
print(2 + 3)
print("2 + 3")
'''),
            dict(id='p1y', code='''
name = "Adelie"
mass = 3750
print(name, mass)
mass = mass + 250
print(mass)
'''),
            dict(id='p1z', code='''
a = 7
b = 2
print(a + b, a - b, a * b)
print(a / b)
c = a * 2 + 1
print(c)
'''),
        ],
        tasks=[
            dict(id='p1a', type='out', topic='print', code='''
print(10 + 5)
''', wrong=['10 + 5', '105', '!err']),
            dict(id='p1b', type='out', topic='str', code='''
print("10" + "5")
''', wrong=['15', '10 + 5', '!err']),
            dict(id='p1c', type='out', topic='var', code='''
x = 4
x = x * 2
print(x)
''', wrong=['4', 'x * 2', '16']),
            dict(id='p1d', type='out', topic='str', code='''
name = "Gentoo"
print("name")
''', wrong=['Gentoo', '"name"', '!err']),
            dict(id='p1e', type='out', topic='math', code='''
print(7 / 2)
''', wrong=['3', '3.0', '4']),
            dict(id='p1f', type='bug', topic='str', code='''
a = 5
print(a)
print("Привет)
'''),
            dict(id='p1g', type='bug', topic='str', code='''
age = 13
print("Мне лет: " + age)
'''),
            dict(id='p1h', type='parsons', topic='var', code='''
a = 3
b = 4
s = a + b
print(s)
'''),
        ]),
    # ---------- Py 02: условия ----------
    'py-if': dict(
        demos=[
            dict(id='i2x', code='''
mass = 5000
if mass > 4500:
    print("большой пингвин")
print("конец")
'''),
            dict(id='i2y', code='''
flipper = 190
if flipper > 206:
    print("Gentoo")
else:
    print("не Gentoo")
'''),
            dict(id='i2z', code='''
bill = 45
if bill < 40:
    print("Adelie")
elif bill < 48:
    print("Chinstrap")
else:
    print("Gentoo")
'''),
        ],
        tasks=[
            dict(id='i2a', type='out', topic='if', code='''
x = 7
if x > 5:
    print("да")
else:
    print("нет")
''', wrong=['нет', 'да\nнет', '!err']),
            dict(id='i2b', type='out', topic='cmp', code='''
x = 5
if x > 5:
    print("больше")
else:
    print("не больше")
''', wrong=['больше', 'больше\nне больше', '!err']),
            dict(id='i2c', type='out', topic='indent', code='''
x = 3
if x == 3:
    print("три")
print("готово")
''', wrong=['три', 'готово', '!err']),
            dict(id='i2d', type='out', topic='indent', code='''
x = 2
if x > 5:
    print("A")
print("B")
''', wrong=['A\nB', 'A', '!err']),
            dict(id='i2e', type='out', topic='elif', code='''
m = 4000
if m > 4500:
    print("Gentoo")
elif m > 3500:
    print("Chinstrap")
else:
    print("Adelie")
''', wrong=['Gentoo', 'Adelie', 'Chinstrap\nAdelie']),
            dict(id='i2f', type='bug', topic='cmp', code='''
x = 10
if x = 10:
    print("десять")
'''),
            dict(id='i2g', type='bug', topic='indent', code='''
x = 1
if x > 0:
print("плюс")
'''),
            dict(id='i2h', type='parsons', topic='if', code='''
age = 15
if age >= 13:
    print("можно")
else:
    print("рано")
'''),
        ]),
    # ---------- Py 03: списки ----------
    'py-list': dict(
        demos=[
            dict(id='s3x', code='''
masses = [3750, 3800, 3250]
print(masses[0])
print(masses[2])
print(len(masses))
'''),
            dict(id='s3y', code='''
species = ["Adelie", "Gentoo"]
species.append("Chinstrap")
print(species)
print(species[-1])
'''),
            dict(id='s3z', code='''
masses = [3750, 3800, 3250]
print(sum(masses))
print(min(masses), max(masses))
masses[1] = 4000
print(masses)
'''),
        ],
        tasks=[
            dict(id='s3a', type='out', topic='index', code='''
a = [10, 20, 30]
print(a[1])
''', wrong=['10', '30', '!err']),
            dict(id='s3b', type='out', topic='list', code='''
a = [10, 20, 30]
print(len(a))
''', wrong=['2', '30', '60']),
            dict(id='s3c', type='out', topic='index', code='''
a = [10, 20, 30]
print(a[-1])
''', wrong=['10', '20', '!err']),
            dict(id='s3d', type='out', topic='list', code='''
a = [1, 2]
a.append(5)
print(a)
''', wrong=['[5, 1, 2]', '[1, 2]', '3']),
            dict(id='s3e', type='out', topic='list', code='''
a = [4, 1, 3]
print(sum(a), max(a))
''', wrong=['8', '4 8', '3 4']),
            dict(id='s3f', type='bug', topic='index', code='''
a = [5, 6]
print(a[0])
print(a[2])
'''),
            dict(id='s3g', type='bug', topic='list', code='''
a = [1, 2, 3
print(a)
'''),
            dict(id='s3h', type='parsons', topic='list', code='''
birds = ["Adelie"]
birds.append("Gentoo")
print(len(birds))
'''),
        ]),
    # ---------- Py 04: цикл for ----------
    'py-for': dict(
        demos=[
            dict(id='f4x', code='''
for name in ["Adelie", "Chinstrap", "Gentoo"]:
    print(name)
for i in range(1, 4):
    print("шаг", i)
print("конец")
'''),
            dict(id='f4y', code='''
total = 0
for m in [3000, 4000, 5000]:
    total = total + m
print(total)
print(total / 3)
'''),
            dict(id='f4z', code='''
count = 0
for m in [3750, 5000, 4800, 3200]:
    if m > 4500:
        count = count + 1
print(count)
'''),
        ],
        tasks=[
            dict(id='f4a', type='out', topic='loop', code='''
for x in [1, 2, 3]:
    print(x * 2)
''', wrong=['6', '1\n2\n3', '2 4 6']),
            dict(id='f4b', type='out', topic='range', code='''
for i in range(3):
    print(i)
''', wrong=['1\n2\n3', '0\n1\n2\n3', '3']),
            dict(id='f4c', type='out', topic='sum', code='''
s = 0
for x in [5, 5, 5]:
    s = s + x
print(s)
''', wrong=['5\n10\n15', '5', '0']),
            dict(id='f4d', type='out', topic='sum', code='''
s = 0
for x in [5, 5, 5]:
    s = s + x
    print(s)
''', wrong=['15', '5\n5\n5', '!err']),
            dict(id='f4e', type='out', topic='count', code='''
n = 0
for m in [3000, 5000, 4800]:
    if m > 4500:
        n = n + 1
print(n)
''', wrong=['3', '1', '0']),
            dict(id='f4f', type='bug', topic='loop', code='''
for x in [1, 2]
    print(x)
'''),
            dict(id='f4g', type='bug', topic='sum', code='''
total = 0
for x in [1, 2]:
    total = total + y
print(total)
'''),
            dict(id='f4h', type='parsons', topic='sum', code='''
s = 0
for x in [2, 4, 6]:
    s = s + x
print(s / 3)
'''),
        ]),
    # ---------- Py 05: функции ----------
    'py-func': dict(
        demos=[
            dict(id='u5x', code='''
def hello(name):
    print("Привет,", name)

hello("Аня")
hello("Тимур")
'''),
            dict(id='u5y', code='''
def double(x):
    return x * 2

a = double(5)
print(a)
print(double(a))
'''),
            dict(id='u5z', code='''
def kind(mass):
    if mass > 4500:
        return "Gentoo"
    return "не Gentoo"

print(kind(5000))
print(kind(3500))
'''),
        ],
        tasks=[
            dict(id='u5a', type='out', topic='func', code='''
def add(a, b):
    return a + b
print(add(2, 3))
''', wrong=['23', 'add(2, 3)', '!err']),
            dict(id='u5b', type='out', topic='return', code='''
def f(x):
    return x + 1
print(f(f(1)))
''', wrong=['2', '1', '!err']),
            dict(id='u5c', type='out', topic='func', code='''
def show(x):
    print(x * 10)
show(2)
show(3)
''', wrong=['50', '20', '2\n3']),
            dict(id='u5d', type='out', topic='return', code='''
def g(x):
    print(x)
r = g(5)
print(r)
''', wrong=['5\n5', '5', 'None']),
            dict(id='u5e', type='out', topic='return', code='''
def area(w, h):
    return w * h
print(area(3, 4) + 1)
''', wrong=['12', '8', '!err']),
            dict(id='u5f', type='bug', topic='func', code='''
print(square(3))
def square(x):
    return x * x
'''),
            dict(id='u5g', type='bug', topic='func', code='''
def half(x):
    return x / 2
print(half())
'''),
            dict(id='u5h', type='parsons', topic='return', code='''
def triple(x):
    return x * 3
print(triple(4))
'''),
        ]),
    # ---------- Py 06: таблица pandas ----------
    'py-pandas': dict(
        demos=[
            dict(id='d6x', code=TABLE + '''print(df)
print(len(df))
'''),
            dict(id='d6y', code=TABLE + '''print(df["mass"])
print(df["mass"].mean())
print(df["mass"].max())
'''),
            dict(id='d6z', code=TABLE + '''big = df[df["mass"] > 3500]
print(big)
print(df["species"].value_counts())
'''),
        ],
        tasks=[
            dict(id='d6a', type='out', topic='df', code=TABLE + '''print(len(df))
''', wrong=['2', '6', '!err']),
            dict(id='d6b', type='out', topic='col', code=TABLE + '''print(df["mass"].mean())
''', wrong=['4000', '12000', '3000.0']),
            dict(id='d6c', type='out', topic='col', code=TABLE + '''print(df["species"][1])
''', wrong=['Adelie', 'species', '!err']),
            dict(id='d6d', type='out', topic='filter', code=TABLE + '''big = df[df["mass"] > 3500]
print(len(big))
''', wrong=['1', '3', '0']),
            dict(id='d6e', type='out', topic='col', code=TABLE + '''print(df["mass"].max() - df["mass"].min())
''', wrong=['5000', '3000', '8000']),
            dict(id='d6f', type='bug', topic='col', code=TABLE + '''print(df["Mass"].mean())
'''),
            dict(id='d6g', type='bug', topic='df', code='''df = pd.DataFrame({
    "mass": [3000, 5000],
})
print(df)
'''),
            dict(id='d6h', type='parsons', topic='col', code='''
import pandas as pd
df = pd.DataFrame({"mass": [3000, 5000]})
m = df["mass"].mean()
print(m)
'''),
        ]),
    # ---------- Py 07: словари и JSON ----------
    'py-dict': dict(
        demos=[
            dict(id='j7x', code='''
penguin = {"species": "Adelie", "mass": 3750}
print(penguin["species"])
penguin["mass"] = 3800
penguin["island"] = "Torgersen"
print(len(penguin))
print(penguin.get("sex", "неизвестно"))
'''),
            dict(id='j7y', code='''
birds = ["Adelie", "Gentoo", "Adelie", "Chinstrap", "Adelie"]
counts = {}
for b in birds:
    counts[b] = counts.get(b, 0) + 1
for name, n in counts.items():
    print(name, n)
'''),
            dict(id='j7z', code='''
import json
text = '{"answer": {"species": "Gentoo", "score": 0.75}}'
reply = json.loads(text)
print(reply["answer"]["species"])
print(reply["answer"]["score"] * 100)
check = {"species": "Gentoo", "ok": True}
print(json.dumps(check))
'''),
        ],
        tasks=[
            dict(id='j7a', type='out', topic='dict', code='''
p = {"name": "Пин", "mass": 3700}
print(p["mass"])
''', wrong=['mass', 'Пин', '!err']),
            dict(id='j7b', type='out', topic='dict', code='''
p = {"mass": 3700}
p["mass"] = 4000
print(p)
''', wrong=["{'mass': 3700}", "{'mass': 3700, 'mass': 4000}", '!err']),
            dict(id='j7c', type='out', topic='get', code='''
p = {"species": "Gentoo"}
print(p.get("island", "?"))
''', wrong=['None', 'island', '!err']),
            dict(id='j7d', type='out', topic='get', code='''
votes = {}
for v in ["Adelie", "Gentoo", "Adelie"]:
    votes[v] = votes.get(v, 0) + 1
print(votes["Adelie"])
''', wrong=['1', '3', '!err']),
            dict(id='j7e', type='out', topic='items', code='''
scores = {"Аня": 5, "Тимур": 4}
for name, s in scores.items():
    print(name, s)
''', wrong=['Аня\nТимур', '5\n4', "('Аня', 5)\n('Тимур', 4)"]),
            dict(id='j7f', type='bug', topic='dict', code='''
p = {"species": "Adelie", "mass": 3750}
print(p["species"])
print(p["Mass"])
'''),
            dict(id='j7g', type='bug', topic='json', code='''
import json
reply = json.loads('{"answer": {"species": "Gentoo"}}')
print(reply["answer"])
print(reply["species"])
'''),
            dict(id='j7h', type='parsons', topic='json', code='''
import json
text = '{"species": "Chinstrap", "mass": 3500}'
p = json.loads(text)
print(p["species"])
'''),
        ]),
    # ---------- Py 08: файлы и пути ----------
    # files — папка программы: перед каждым запуском build создаёт эти файлы заново (None — картинка, пустой файл)
    'py-files': dict(
        files={
            'penguins.csv': 'species,island,mass\nAdelie,Torgersen,3750\nGentoo,Biscoe,5000\nChinstrap,Dream,3500\nAdelie,Dream,3400\n',
            'config.json': '{\n  "model": "knn",\n  "k": 5,\n  "scale": true\n}\n',
            'notes.txt': 'Урок 8: прямая\nУрок 9: лес\nУрок 10: конвейер\n',
            'photos/cat1.jpg': None, 'photos/cat2.jpg': None, 'photos/dog1.jpg': None,
            'photos/readme.txt': 'Фото для урока 16\n',
        },
        demos=[
            dict(id='f8x', code='''
with open("notes.txt", encoding="utf-8") as f:
    text = f.read()
lines = text.splitlines()
print(len(lines))
print(lines[-1])
with open("result.txt", "w", encoding="utf-8") as f:
    f.write("готово")
'''),
            dict(id='f8y', code='''
import json
import pandas as pd
df = pd.read_csv("penguins.csv")
print(len(df), df["mass"].mean())
with open("config.json", encoding="utf-8") as f:
    cfg = json.load(f)
print(cfg["model"], cfg["k"])
'''),
            dict(id='f8z', code='''
from pathlib import Path
folder = Path("photos")
pics = sorted(folder.glob("*.jpg"))
print(len(pics))
for p in pics:
    print(p.name, p.stem.startswith("cat"))
'''),
        ],
        tasks=[
            dict(id='f8a', type='out', topic='text', code='''
with open("notes.txt", encoding="utf-8") as f:
    lines = f.readlines()
print(len(lines))
''', wrong=['1', '4', '!err']),
            dict(id='f8b', type='out', topic='csv', code='''
import pandas as pd
df = pd.read_csv("penguins.csv")
print(df["island"][1])
''', wrong=['Torgersen', 'island', '!err']),
            dict(id='f8c', type='out', topic='json', code='''
import json
with open("config.json", encoding="utf-8") as f:
    cfg = json.load(f)
print(cfg["k"] * 2)
''', wrong=['55', 'k * 2', '!err']),
            dict(id='f8d', type='out', topic='write', code='''
with open("log.txt", "w", encoding="utf-8") as f:
    f.write("раз")
with open("log.txt", "w", encoding="utf-8") as f:
    f.write("два")
with open("log.txt", encoding="utf-8") as f:
    print(f.read())
''', wrong=['раз', 'раздва', 'раз\nдва']),
            dict(id='f8e', type='out', topic='path', code='''
from pathlib import Path
pics = sorted(Path("photos").glob("*.jpg"))
print(len(pics))
''', wrong=['4', '0', '!err']),
            dict(id='f8f', type='bug', topic='csv', code='''
import pandas as pd
df = pd.read_csv("penguin.csv")
print(len(df))
'''),
            dict(id='f8g', type='bug', topic='text', code='''
with open("notes.txt", encoding="utf-8") as f:
    text = f.read()
print(text["Урок 8"])
'''),
            dict(id='f8h', type='parsons', topic='json', code='''
import json
with open("config.json", encoding="utf-8") as f:
    cfg = json.load(f)
print(cfg["model"])
'''),
        ]),
    # ---------- Py 09: ошибки и API ----------
    # «Сервер» — файл api.py в папке программы: без интернета, но с тайм-аутом, кодом ответа и JSON
    'py-api': dict(
        files={'api.py': API_PY},
        demos=[
            dict(id='d9x', code='''
answers = ["5", "семь", "3"]
total = 0
for a in answers:
    try:
        total = total + int(a)
    except ValueError:
        print("не число:", a)
print(total)
'''),
            dict(id='d9y', code='''
import json
import api
text = api.ask("пингвин")
reply = json.loads(text)
if reply["status"] == 200:
    print(reply["answer"]["text"])
else:
    print("ошибка:", reply["error"])
'''),
            dict(id='d9z', code='''
import json
import api
for t in [1, 2, 4]:
    try:
        text = api.ask("gentoo", timeout=t)
        print("ответ за", t, "с")
        break
    except TimeoutError as e:
        print(e)
print(json.loads(text)["answer"]["text"])
'''),
        ],
        tasks=[
            dict(id='g9a', type='out', topic='try', code='''
try:
    x = int("12")
    print(x + 1)
except ValueError:
    print("ошибка")
''', wrong=['ошибка', '121', '!err']),
            dict(id='g9b', type='out', topic='try', code='''
try:
    x = int("двенадцать")
    print("готово")
except ValueError:
    print("не число")
''', wrong=['готово', 'готово\nне число', '!err']),
            dict(id='g9c', type='out', topic='api', code='''
import json
import api
reply = json.loads(api.ask(""))
print(reply["status"])
''', wrong=['200', 'пустой вопрос', '!err']),
            dict(id='g9d', type='out', topic='retry', code='''
import api
for t in [2, 5]:
    try:
        api.ask("пингвин", timeout=t)
        print("ok", t)
    except TimeoutError:
        print("медленно", t)
''', wrong=['ok 2\nok 5', 'медленно 2', 'ok 5']),
            dict(id='g9e', type='out', topic='raise', code='''
def check(mass):
    if mass <= 0:
        raise ValueError("масса должна быть больше 0")
    return mass

try:
    check(-5)
except ValueError as e:
    print(e)
''', wrong=['-5', 'ValueError', '!err']),
            dict(id='g9f', type='bug', topic='try', code='''
try:
    p = {"mass": 3700}
    print(p["Mass"])
except ValueError:
    print("нет ключа")
'''),
            dict(id='g9g', type='bug', topic='api', code='''
import json
import api
reply = json.loads(api.ask(""))
print(reply["answer"]["text"])
'''),
            dict(id='g9h', type='parsons', topic='try', code='''
try:
    n = int("7")
except ValueError:
    n = 0
print(n * 2)
'''),
        ]),
    # ---------- Py 10: классы ----------
    'py-class': dict(
        demos=[
            dict(id='c10x', code='''
class Penguin:
    def __init__(self, name, mass):
        self.name = name
        self.mass = mass

    def grow(self, grams):
        self.mass = self.mass + grams

pin = Penguin("Пин", 3700)
pon = Penguin("Пон", 4100)
pin.grow(300)
print(pin.name, pin.mass)
print(pon.name, pon.mass)
'''),
            dict(id='c10y', code='''
class Lazy:
    def fit(self, y):
        self.answer = max(y, key=y.count)

    def predict(self, n):
        return [self.answer] * n

model = Lazy()
model.fit(["Adelie", "Gentoo", "Adelie"])
print(model.answer)
print(model.predict(2))
'''),
            dict(id='c10z', code='''
from sklearn.dummy import DummyClassifier
X = [[1], [2], [3]]
y = ["Adelie", "Gentoo", "Adelie"]
model = DummyClassifier(strategy="most_frequent")
model.fit(X, y)
print(model.predict([[5], [6]]))
'''),
        ],
        tasks=[
            dict(id='k10a', type='out', topic='init', code='''
class Box:
    def __init__(self, n):
        self.n = n

b = Box(5)
print(b.n + 1)
''', wrong=['5', 'n + 1', '!err']),
            dict(id='k10b', type='out', topic='object', code='''
class Counter:
    def __init__(self):
        self.count = 0

    def add(self):
        self.count = self.count + 1

a = Counter()
b = Counter()
a.add()
a.add()
b.add()
print(a.count, b.count)
''', wrong=['3 3', '2 2', '1 1']),
            dict(id='k10c', type='out', topic='method', code='''
class Penguin:
    def __init__(self, mass):
        self.mass = mass

    def heavy(self):
        return self.mass > 4500

p = Penguin(5000)
print(p.heavy())
''', wrong=['False', '5000', '!err']),
            dict(id='k10d', type='out', topic='object', code='''
class Model:
    def __init__(self, k):
        self.k = k

    def describe(self):
        return "KNN, K = " + str(self.k)

m = Model(5)
m.k = 7
print(m.describe())
''', wrong=['KNN, K = 5', 'KNN, K = k', '!err']),
            dict(id='k10e', type='out', topic='fitpredict', code='''
class Lazy:
    def fit(self, y):
        self.answer = max(y, key=y.count)

    def predict(self, n):
        return [self.answer] * n

m = Lazy()
m.fit(["Gentoo", "Adelie", "Gentoo"])
print(m.predict(1))
''', wrong=["['Adelie']", 'Gentoo', "['Gentoo', 'Adelie', 'Gentoo']"]),
            dict(id='k10f', type='bug', topic='method', code='''
class Penguin:
    def __init__(self, mass):
        self.mass = mass

    def show():
        print(self.mass)

p = Penguin(3700)
p.show()
'''),
            dict(id='k10g', type='bug', topic='fitpredict', code='''
class Lazy:
    def fit(self, y):
        self.answer = y[0]

    def predict(self):
        return self.answer

m = Lazy()
print(m.predict())
'''),
            dict(id='k10h', type='parsons', topic='init', code='''
class Dog:
    def __init__(self, name):
        self.name = name
d = Dog("Рекс")
print(d.name)
'''),
        ]),
    # ---------- Py 11: pandas — таблица из файла ----------
    'py-csv': dict(
        files={'penguins.csv': CSV_MINI},
        demos=[
            dict(id='c11x', code='''
import pandas as pd
df = pd.read_csv("penguins.csv")
print(df.shape)
print(df.head(3))
'''),
            dict(id='c11y', code='''
import pandas as pd
df = pd.read_csv("penguins.csv")
print(df.isnull().sum())
df = df.dropna()
print(df.shape)
'''),
            dict(id='c11z', code='''
import pandas as pd
df = pd.read_csv("penguins.csv").dropna()
X = df[["bill_length_mm", "flipper_length_mm"]]
y = df["species"]
print(X.shape, y.shape)
print(df.groupby("species")["body_mass_g"].mean())
'''),
        ],
        tasks=[
            dict(id='c11a', type='out', topic='csv', code='''
import pandas as pd
df = pd.read_csv("penguins.csv")
print(df.shape)
''', wrong=['(5, 8)', '8', '40']),
            dict(id='c11b', type='out', topic='nan', code='''
import pandas as pd
df = pd.read_csv("penguins.csv")
print(df["body_mass_g"].isnull().sum())
''', wrong=['0', '8', 'True']),
            dict(id='c11c', type='out', topic='nan', code='''
import pandas as pd
df = pd.read_csv("penguins.csv")
df.dropna()
print(len(df))
''', wrong=['7', '1', '!err']),
            dict(id='c11d', type='out', topic='cols', code='''
import pandas as pd
df = pd.read_csv("penguins.csv")
X = df[["bill_length_mm", "body_mass_g"]]
print(X.shape)
''', wrong=['(2, 8)', '(8, 5)', '!err']),
            dict(id='c11e', type='out', topic='group', code='''
import pandas as pd
df = pd.read_csv("penguins.csv")
m = df.groupby("species")["body_mass_g"].max()
print(m["Gentoo"])
''', wrong=['5700', '5100.0', '!err']),
            dict(id='c11f', type='bug', topic='cols', code='''
import pandas as pd
df = pd.read_csv("penguins.csv")
X = df["bill_length_mm", "body_mass_g"]
print(X.shape)
'''),
            dict(id='c11g', type='bug', topic='csv', code='''
import pandas as pd
df = pd.read_csv(penguins.csv)
print(df.shape)
'''),
            dict(id='c11h', type='parsons', topic='cols', code='''
import pandas as pd
df = pd.read_csv("penguins.csv")
df = df.dropna()
X = df[["bill_length_mm", "flipper_length_mm"]]
print(X.shape)
'''),
        ]),
    # ---------- Py 12: numpy — массивы ----------
    'py-numpy': dict(
        demos=[
            dict(id='n12x', code='''
import numpy as np
a = np.array([3750, 3800, 3250])
print(a * 2)
print(a / 1000)
print(a.mean(), a.max())
'''),
            dict(id='n12y', code='''
import numpy as np
X = np.array([[39.1, 181], [46.1, 211], [46.5, 192]])
print(X.shape)
print(X[0])
print(X[:, 1])
hours = np.array([1, 2, 3]).reshape(-1, 1)
print(hours.shape)
'''),
            dict(id='n12z', code='''
import numpy as np
probs = np.array([0.1, 0.7, 0.2])
names = ["Adelie", "Chinstrap", "Gentoo"]
k = probs.argmax()
print(k, names[k])
print(probs > 0.15)
'''),
        ],
        tasks=[
            dict(id='n12a', type='out', topic='arr', code='''
import numpy as np
a = np.array([1, 2, 3])
print(a * 2)
''', wrong=['[1, 2, 3, 1, 2, 3]', '[2, 4, 6]', '12']),
            dict(id='n12b', type='out', topic='list', code='''
a = [1, 2, 3]
print(a * 2)
''', wrong=['[2 4 6]', '[2, 4, 6]', '!err']),
            dict(id='n12c', type='out', topic='shape', code='''
import numpy as np
a = np.array([10, 20, 30, 40])
col = a.reshape(-1, 1)
print(col.shape)
''', wrong=['(1, 4)', '(4,)', '(-1, 1)']),
            dict(id='n12d', type='out', topic='argmax', code='''
import numpy as np
p = np.array([0.2, 0.5, 0.3])
print(p.argmax())
''', wrong=['0.5', '2', '0']),
            dict(id='n12e', type='out', topic='shape', code='''
import numpy as np
x = np.array([5, 6, 7])
batch = np.expand_dims(x, 0)
print(batch.shape)
''', wrong=['(3,)', '(3, 1)', '(1,)']),
            dict(id='n12f', type='bug', topic='shape', code='''
import numpy as np
X = np.array([[1, 2], [3, 4]])
print(X[1])
print(X[2])
'''),
            dict(id='n12g', type='bug', topic='arr', code='''
import numpy as np
a = np.array([1, 2, 3])
b = np.array([10, 20])
print(a + b)
'''),
            dict(id='n12h', type='parsons', topic='argmax', code='''
import numpy as np
names = ["Adelie", "Chinstrap", "Gentoo"]
probs = np.array([0.2, 0.1, 0.7])
k = probs.argmax()
print(names[k])
'''),
        ]),
    # ---------- Py 13: matplotlib — графики ----------
    # Тип plot — «Какой график нарисует программа?»: верный — картинка самой программы,
    # неверные — картинки программ из wrong (их ученик не видит, только рисунки)
    'py-plot': dict(
        files={'penguins.csv': CSV_MINI},
        demos=[
            dict(id='g13x', code='''
import matplotlib.pyplot as plt
x = [0, 1, 2, 3, 4, 5]
y = [0, 1, 4, 9, 16, 25]
plt.plot(x, y)
plt.xlabel("x")
plt.ylabel("y = x · x")
plt.show()
'''),
            dict(id='g13y', code='''
import matplotlib.pyplot as plt
bill = [39.1, 39.5, 40.3, 46.1, 50.0, 48.7]
flipper = [181, 186, 195, 211, 230, 210]
plt.scatter(bill, flipper)
plt.title("Пингвины")
plt.xlabel("длина клюва, мм")
plt.ylabel("длина крыла, мм")
plt.show()
'''),
            dict(id='g13z', code='''
import matplotlib.pyplot as plt
plt.scatter([39.1, 39.5, 40.3], [181, 186, 195], label="Adelie")
plt.scatter([46.1, 50.0, 48.7], [211, 230, 210], label="Gentoo")
plt.xlabel("длина клюва, мм")
plt.ylabel("длина крыла, мм")
plt.legend()
plt.show()
'''),
            dict(id='g13w', code='''
import pandas as pd
import matplotlib.pyplot as plt
df = pd.read_csv("penguins.csv")
df["flipper_length_mm"].hist(bins=4)
plt.xlabel("длина крыла, мм")
plt.ylabel("сколько пингвинов")
plt.show()
df.plot.scatter(x="bill_length_mm", y="flipper_length_mm")
plt.show()
'''),
        ],
        tasks=[
            dict(id='g13a', type='plot', topic='kind', code='''
import matplotlib.pyplot as plt
plt.plot([1, 2, 3], [1, 4, 9])
plt.show()
''', wrong=['''
import matplotlib.pyplot as plt
plt.plot([1, 2, 3], [9, 4, 1])
plt.show()
''', '''
import matplotlib.pyplot as plt
plt.scatter([1, 2, 3], [1, 4, 9])
plt.show()
''']),
            dict(id='g13b', type='plot', topic='kind', code='''
import matplotlib.pyplot as plt
plt.scatter([1, 2, 3, 4], [3, 1, 4, 2])
plt.show()
''', wrong=['''
import matplotlib.pyplot as plt
plt.plot([1, 2, 3, 4], [3, 1, 4, 2])
plt.show()
''', '''
import matplotlib.pyplot as plt
plt.scatter([3, 1, 4, 2], [1, 2, 3, 4])
plt.show()
''']),
            dict(id='g13c', type='plot', topic='labels', code='''
import matplotlib.pyplot as plt
plt.scatter([39, 46, 50], [181, 211, 230])
plt.xlabel("клюв")
plt.ylabel("крыло")
plt.show()
''', wrong=['''
import matplotlib.pyplot as plt
plt.scatter([39, 46, 50], [181, 211, 230])
plt.xlabel("крыло")
plt.ylabel("клюв")
plt.show()
''', '''
import matplotlib.pyplot as plt
plt.scatter([39, 46, 50], [181, 211, 230])
plt.title("клюв")
plt.ylabel("крыло")
plt.show()
''']),
            dict(id='g13d', type='plot', topic='kind', code='''
import matplotlib.pyplot as plt
x = [1, 2, 3]
plt.plot(x, [1, 2, 3])
plt.plot(x, [3, 2, 1])
plt.show()
''', wrong=['''
import matplotlib.pyplot as plt
x = [1, 2, 3]
plt.plot(x, [3, 2, 1])
plt.show()
''', '''
import matplotlib.pyplot as plt
plt.plot([1, 2, 3, 3, 2, 1])
plt.show()
''']),
            dict(id='g13e', type='plot', topic='labels', code='''
import matplotlib.pyplot as plt
plt.scatter([39, 40], [181, 186], label="Adelie")
plt.scatter([46, 50], [211, 230], label="Gentoo")
plt.legend()
plt.show()
''', wrong=['''
import matplotlib.pyplot as plt
plt.scatter([39, 40], [181, 186], label="Adelie")
plt.scatter([46, 50], [211, 230], label="Gentoo")
plt.show()
''', '''
import matplotlib.pyplot as plt
plt.scatter([39, 40], [181, 186], label="Gentoo")
plt.scatter([46, 50], [211, 230], label="Adelie")
plt.legend()
plt.show()
''']),
            dict(id='g13f', type='bug', topic='data', code='''
import matplotlib.pyplot as plt
bill = [39.1, 46.1, 50.0]
plt.scatter(bill)
plt.show()
'''),
            dict(id='g13g', type='bug', topic='data', code='''
import matplotlib.pyplot as plt
x = [1, 2, 3]
y = [5, 7]
plt.plot(x, y)
plt.show()
'''),
            dict(id='g13h', type='parsons', topic='labels', code='''
import matplotlib.pyplot as plt
x = [1, 2, 3, 4]
y = [1, 4, 9, 16]
plt.plot(x, y)
plt.title("y = x · x")
plt.show()
'''),
        ]),
}


def build_plot(t):
    """«Какой график нарисует программа?»: каждую программу рисует настоящий matplotlib; картинки должны различаться."""
    def picture(src):
        out, err = run(src.strip('\n'))
        assert err is None, f"{t['id']}: программа падает: {err}"
        hs = IMG_RE.findall(out)
        assert len(hs) == 1 and IMG_RE.sub('', out).strip() == '', f"{t['id']}: нужна ровно одна картинка и без текста"
        return hs[0]
    code = t['code'].strip('\n')
    choices = [picture(code)] + [picture(w) for w in t['wrong']]
    assert len(set(choices)) == len(choices), f"{t['id']}: неверный рисунок совпадает с другим"
    return dict(id=t['id'], type='plot', topic=t['topic'], code=code, choices=choices)


def build_task(t):
    return build_plot(t) if t['type'] == 'plot' else build(t)


def value(v):
    """(показ, тип) для переменной; None — не показывать (модули)."""
    if isinstance(v, type):                        # свой класс (Py 10) — «чертёж»; чужой (from pathlib import Path) — не показываем
        return ['', 'class'] if v.__module__ == '__demo__' else None
    if isinstance(v, (types.ModuleType, types.BuiltinFunctionType)):   # from math import sqrt — инструмент, а не значение
        return None
    if isinstance(v, BaseException):              # except … as e: Python сам стирает e после блока, в коробках его не показываем
        return None
    if type(v).__module__ == '__demo__':          # объект своего класса: имя класса и атрибуты, без адреса в памяти
        attrs = ', '.join(k + '=' + (value(x) or [repr(x)])[0] for k, x in vars(v).items())
        return [f'{type(v).__name__}({attrs})', 'object']
    if type(v).__module__.startswith('sklearn'):  # модель sklearn: её repr — как строка создания
        return [repr(v), 'object']
    if isinstance(v, types.FunctionType):
        return ['', 'function']
    if isinstance(v, np.generic):                 # число numpy (k = probs.argmax()) — как обычное: 1, а не np.int64(1)
        v = v.item()
    if isinstance(v, np.ndarray):                 # массив — так, как его печатает print, строки в одну
        s = ' '.join(str(v).split('\n'))
        return [s if len(s) <= 60 else s[:57] + '…', 'ndarray']
    t = type(v).__name__
    if t == 'DataFrame':
        return [f'{v.shape[0]} × {v.shape[1]}', 'DataFrame']
    if t == 'Series':
        return [str(len(v)), 'Series']
    if isinstance(v, io.TextIOWrapper):
        return [repr(v.name), 'file']
    if isinstance(v, pathlib.PurePath):
        return [f"Path('{v.as_posix()}')", 'Path']
    r = re.sub(r"(?:Windows|Posix)Path\('([^']*)'\)", lambda m: "Path('" + m.group(1).replace('\\', '/') + "')", repr(v))
    lim = 90 if isinstance(v, (dict, str)) else 40   # словарь и JSON-строку видно целиком, коробка сама переносит
    return [r if len(r) <= lim else r[:lim - 3] + '…', t]


def snapshot(names):
    out = []
    for k, v in names.items():
        if k.startswith('__'):
            continue
        s = value(v)
        if s is not None:
            out.append([k] + s)
    return out


def trace(src):
    """Шаги программы: перед каждой строкой — номер строки, переменные, напечатанное; в конце — итог."""
    code = compile(src, '<demo>', 'exec')
    # Python 3.12 останавливается и на строках внутри многострочного выражения (словарь для DataFrame);
    # показываем шаги только на строках, где начинается команда
    starts = {n.lineno for n in ast.walk(ast.parse(src)) if isinstance(n, ast.stmt)}
    g = {'__name__': '__demo__'}
    out, steps = io.StringIO(), []

    def step(frame, **extra):
        local = None
        if frame.f_code.co_name != '<module>':
            local = {'fn': frame.f_code.co_name, 'vars': snapshot(frame.f_locals)}
        st = dict(line=frame.f_lineno, vars=snapshot(g), local=local, out=out.getvalue(), **extra)
        if steps and steps[-1] == st:
            return                           # та же строка ещё раз (после многострочного выражения) — шаг не нужен
        steps.append(st)

    def tr(frame, event, arg):
        if frame.f_code.co_filename != '<demo>':
            return None                      # внутрь pandas и встроенных функций не заходим
        if event == 'call' and frame.f_code.co_name != '<module>' and not frame.f_code.co_flags & inspect.CO_OPTIMIZED:
            return None                      # тело class: Python только запоминает методы — шагать по нему незачем
        if event == 'line' and frame.f_lineno in starts:
            step(frame)
        elif event == 'return' and frame.f_code.co_name == '__init__':
            pass                             # __init__ всегда возвращает None — отдельный шаг «вернула None» только путает
        elif event == 'return' and frame.f_code.co_name != '<module>':
            r = value(arg)
            step(frame, ret=r[0] if r and r[1] != 'function' else repr(arg))
        return tr

    plt.close('all')
    sys.settrace(tr)
    try:
        with contextlib.redirect_stdout(out):
            exec(code, g)
    finally:
        sys.settrace(None)
    steps.append(dict(line=0, vars=snapshot(g), local=None, out=out.getvalue()))
    return steps


def in_folder(files, fn, *args):
    """Запускает fn в новой временной папке с файлами страницы — как папка рядом с ноутбуком в Colab.
    Папка создаётся заново на каждый запуск, чтобы запись файла в одном задании не влияла на другое."""
    if not files:
        return fn(*args)
    old, tmp = os.getcwd(), tempfile.mkdtemp(prefix='pystart_')
    try:
        for name, text in files.items():
            path = os.path.join(tmp, *name.split('/'))
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, 'w', encoding='utf-8', newline='\n') as f:
                f.write(text or '')
        os.chdir(tmp)
        sys.path.insert(0, tmp)
        return fn(*args)
    finally:
        sys.path.remove(tmp)
        for name in [m for m in files if m.endswith('.py')]:
            sys.modules.pop(name[:-3], None)
        os.chdir(old)
        shutil.rmtree(tmp, ignore_errors=True)


# ---------- «Напиши сам» (H6): код пишет ученик ----------
# В браузере нет Python, поэтому страница не запускает код ученика. Она проверяет признаки решения
# (need — что должно быть в коде, ban — чего быть не должно), показывает вывод эталона, записанный
# настоящим Python, и даёт сверить его с тем, что напечатал Python ученика (Thonny / Colab).
# Ключ проверки -> регулярное выражение (флаг m). Подпись — chk_<ключ> в UI pytasks.js.
CHECKS = {
    'assign': r'^\s*[A-Za-z_]\w*\s*=[^=]', 'print': r'\bprint\s*\(', 'plus': r'\+',
    'if': r'^\s*if\b.*:\s*$', 'elif': r'^\s*elif\b.*:\s*$', 'else': r'^\s*else\s*:\s*$',
    'list': r'\[[^\]]*,', 'len': r'\blen\s*\(', 'max': r'\bmax\s*\(', 'append': r'\.append\s*\(',
    'for': r'^\s*for\s+\w+\s+in\b.*:\s*$', 'range': r'\brange\s*\(',
    'def': r'^\s*def\s+\w+\s*\(.*\)\s*:\s*$', 'return': r'^\s+return\b',
    'pandas': r'^\s*import\s+pandas\s+as\s+pd\s*$', 'frame': r'\bpd\.DataFrame\s*\(', 'mean': r'\.mean\s*\(',
    'dict': r'\{\s*["\']', 'key': r'\[\s*["\']\w+["\']\s*\]',
    'open': r'\bopen\s*\(', 'utf8': r'encoding\s*=\s*["\']utf-8["\']', 'jsonload': r'\bjson\.load\s*\(',
    'try': r'^\s*try\s*:\s*$', 'except': r'^\s*except\b.*:\s*$',
    'class': r'^\s*class\s+\w+.*:\s*$', 'init': r'def\s+__init__\s*\(\s*self', 'self': r'\bself\.\w+\s*=',
    'sum': r'\bsum\s*\(', 'manyprint': r'print[\s\S]*\bprint\b',
    # REVIEW4: текст в кавычках (name = Gentoo — NameError), range с двумя числами, итог печатают после цикла
    'text': r'^\s*\w+\s*=\s*["\']', 'range2': r'\brange\s*\(\s*[^,()]+,', 'printInLoop': r'^[ \t]+print\s*\(\s*total\b',
    # REVIEW5 W2, W3: ровно ошибки из игр тех же страниц
    'range16': r'\brange\s*\(\s*1\s*,\s*6\s*\)',                      # от 1 до 5: второе число — 6, оно не входит
    'totalInLoop': r'^[ \t]+total\s*=\s*0\s*(#.*)?$',                  # копилку обнуляют на каждом шаге
    'printTotal': r'^print\s*\(\s*total\s*\)',                          # печатают копилку, а не последнюю массу
    'quotedName': r'print\s*\([^)\n]*["\'](name|mass)["\']',              # print("name") печатает слово, а не значение
    'objInClass': r'^[ \t]+(\w+\s*=\s*Penguin\s*\(|print\s*\()',        # программа осталась внутри класса
    # Py 11–13 (подписи chk_ / ban_ — в STR своих страниц)
    'readcsv': r'\bpd\.read_csv\s*\(', 'dropna': r'\.dropna\s*\(', 'groupby': r'\.groupby\s*\(',
    'dropnaLost': r'^\s*\w+\.dropna\s*\(\s*\)\s*(#.*)?$',                # df.dropna() без «df =» — таблица не меняется
    'numpy': r'^\s*import\s+numpy\s+as\s+np\s*$', 'nparray': r'\bnp\.array\s*\(', 'divide': r'/',
    'pltImport': r'^\s*import\s+matplotlib\.pyplot\s+as\s+plt\s*$', 'scatter': r'\bplt\.scatter\s*\(',
    'xlabel': r'\bplt\.xlabel\s*\(', 'ylabel': r'\bplt\.ylabel\s*\(', 'show': r'\bplt\.show\s*\(\s*\)',
}
WRITES = {
    'py-print': [
        dict(id='w1a', literal=False, need=['assign', 'text', 'print'], ban=['quotedName'], starter='# заведи переменные name и mass\n', solution='''
name = "Gentoo"
mass = 5000
print(name, mass)
'''),
        dict(id='w1b', need=['assign', 'plus', 'print'], starter='mass = 3700\n', solution='''
mass = 3700
mass = mass + 450
print(mass)
'''),
    ],
    'py-if': [
        dict(id='w2a', literal=False, need=['if', 'else', 'print'], starter='mass = 5000\n', solution='''
mass = 5000
if mass > 4500:
    print("крупный")
else:
    print("обычный")
'''),
        dict(id='w2b', literal=False, need=['if', 'elif', 'else'], starter='score = 80\n', solution='''
score = 80
if score >= 90:
    print(5)
elif score >= 75:
    print(4)
else:
    print(3)
'''),
    ],
    'py-list': [
        dict(id='w3a', need=['list', 'len', 'max', 'print'], starter='', solution='''
masses = [3750, 3800, 3250]
print(len(masses), max(masses))
'''),
        dict(id='w3b', need=['append', 'print'], starter='species = ["Adelie", "Gentoo"]\n', solution='''
species = ["Adelie", "Gentoo"]
species.append("Chinstrap")
print(species)
'''),
    ],
    'py-for': [
        dict(id='w4a', need=['for', 'range16', 'print'], ban=['manyprint'], starter='', solution='''
for i in range(1, 6):
    print(i)
'''),
        dict(id='w4b', need=['for', 'plus', 'printTotal'], ban=['sum', 'printInLoop', 'totalInLoop'], starter='masses = [3750, 3800, 3250]\n', solution='''
masses = [3750, 3800, 3250]
total = 0
for m in masses:
    total = total + m
print(total)
'''),
    ],
    'py-func': [
        dict(id='w5a', need=['def', 'return', 'print'], starter='def to_kg(grams):\n', solution='''
def to_kg(grams):
    return grams / 1000

print(to_kg(3750))
'''),
        dict(id='w5b', need=['def', 'return', 'print'], starter='', solution='''
def is_heavy(mass):
    return mass > 4500

print(is_heavy(5000))
print(is_heavy(3000))
'''),
    ],
    'py-pandas': [
        dict(id='w6a', need=['pandas', 'frame', 'mean', 'print'], starter='import pandas as pd\n', solution='''
import pandas as pd
df = pd.DataFrame({
    "species": ["Adelie", "Gentoo", "Adelie"],
    "mass": [3000, 5000, 4000],
})
print(df["mass"].mean())
'''),
    ],
    'py-dict': [
        dict(id='w7a', need=['dict', 'key', 'print'], starter='', solution='''
p = {"name": "Пингу", "species": "Adelie", "mass": 3750}
print(p["species"])
p["mass"] = 4000
print(p["mass"])
'''),
    ],
    'py-files': [
        dict(id='w8a', need=['open', 'utf8', 'jsonload', 'print'], starter='import json\n', solution='''
import json
with open("config.json", encoding="utf-8") as f:
    config = json.load(f)
print(config["k"])
'''),
    ],
    'py-api': [
        dict(id='w9a', need=['for', 'try', 'except', 'print'], ban=['printInLoop'], starter='answers = ["4", "пять", "6"]\n', solution='''
answers = ["4", "пять", "6"]
total = 0
for a in answers:
    try:
        total = total + int(a)
    except ValueError:
        print("пропускаю:", a)
print(total)
'''),
    ],
    'py-class': [
        dict(id='w10a', need=['class', 'init', 'self', 'def', 'print'], ban=['objInClass'], starter='class Penguin:\n', solution='''
class Penguin:
    def __init__(self, name, mass):
        self.name = name
        self.mass = mass

    def grow(self, grams):
        self.mass = self.mass + grams

p = Penguin("Пингу", 3750)
p.grow(200)
print(p.name, p.mass)
'''),
    ],
    'py-csv': [
        dict(id='w11a', need=['pandas', 'readcsv', 'dropna', 'groupby', 'mean', 'print'], ban=['dropnaLost'], starter='import pandas as pd\n', solution='''
import pandas as pd
df = pd.read_csv("penguins.csv")
df = df.dropna()
print(len(df))
print(df.groupby("species")["flipper_length_mm"].mean())
'''),
    ],
    'py-numpy': [
        dict(id='w12a', need=['numpy', 'nparray', 'divide', 'mean', 'print'], ban=['for'], starter='import numpy as np\n', solution='''
import numpy as np
masses = np.array([3750, 3800, 3250, 4500])
print(masses / 1000)
print(masses.mean())
'''),
    ],
    'py-plot': [
        dict(id='w13a', need=['pltImport', 'scatter', 'xlabel', 'ylabel', 'show'], starter='import matplotlib.pyplot as plt\n', solution='''
import matplotlib.pyplot as plt
bill = [39.1, 46.1, 46.5, 50.0]
mass = [3750, 4500, 3500, 5700]
plt.scatter(bill, mass)
plt.xlabel("длина клюва, мм")
plt.ylabel("масса, г")
plt.show()
'''),
    ],
}


def build_write(w):
    """Эталон запускает настоящий Python; проверки сайта обязаны пропускать эталон."""
    code = w['solution'].strip('\n')
    out, err = run(code)
    assert err is None, f"{w['id']}: эталон падает: {err}"
    for k in w['need']:
        assert re.search(CHECKS[k], code, re.M), f"{w['id']}: эталон не проходит проверку {k}"
    for k in w.get('ban', []):
        assert not re.search(CHECKS[k], code, re.M), f"{w['id']}: эталон нарушает запрет {k}"
    # Готовый ответ текстом в print — «решение» без вычисления: ловим print("5000") / print(4150)
    lines = [ln for ln in out.rstrip('\n').split('\n') if ln.strip()]
    # (в заданиях на if печатать готовое слово — и есть решение: там literal=False)
    literal = r'print\s*\(\s*["\']?(' + '|'.join(re.escape(ln) for ln in lines) + r')["\']?\s*\)' if w.get('literal', True) else ''
    assert not literal or not re.search(literal, code), f"{w['id']}: эталон печатает ответ текстом"
    return dict(id=w['id'], starter=w.get('starter', ''), solution=code, out=out.rstrip('\n'),
                need=[[k, CHECKS[k]] for k in w['need']], ban=[[k, CHECKS[k]] for k in w.get('ban', [])],
                literal=literal)


def main():
    data = {}
    imgs = {}
    for page, spec in PAGES.items():
        files = spec.get('files')
        demos = []
        for d in spec['demos']:
            code = d['code'].strip('\n')
            demos.append(dict(id=d['id'], code=code, steps=in_folder(files, trace, code)))
        data[page] = dict(demos=demos, tasks=[in_folder(files, build_task, t) for t in spec['tasks']])
        if page in WRITES:
            data[page]['writes'] = [in_folder(files, build_write, w) for w in WRITES[page]]
        if files:
            data[page]['files'] = [[name, text] for name, text in files.items()]
        # Картинки, на которые ссылается страница (вывод примеров, варианты, эталоны), — PNG в base64.
        # Рисунки неверных порядков из «Собери программу» сюда не попадают: на них никто не ссылается
        used = sorted(set(IMG_RE.findall(json.dumps(data[page], ensure_ascii=False)))
                      | {h for t in data[page]['tasks'] if t['type'] == 'plot' for h in t['choices']})
        if used:   # картинки — в свой файл data/pyimgs.js: его подключает только страница с графиками
            imgs[page] = {h: base64.b64encode(IMGS[h]).decode() for h in used}

    # Мини-таблица Py 11 — настоящие строки из data/penguins.csv (без столбцов bill_depth_mm и sex)
    import csv
    full = {tuple(r[k] for k in ('species', 'island', 'bill_length_mm', 'flipper_length_mm', 'body_mass_g'))
            for r in csv.DictReader(open(os.path.join(ROOT, 'data', 'penguins.csv'), encoding='utf-8'))}
    for row in list(csv.reader(io.StringIO(CSV_MINI)))[1:]:
        assert tuple(row) in full, f'строки {row} нет в data/penguins.csv'

    ids = [d['id'] for s in PAGES.values() for d in s['demos'] + s['tasks']] + [w['id'] for ws in WRITES.values() for w in ws]
    assert set(WRITES) <= set(PAGES), 'WRITES для страницы, которой нет в PAGES'
    assert len(ids) == len(set(ids)), 'повтор id'

    # Страницы раздела в каталоге (поле py) = страницы с заданиями
    cat = open(os.path.join(ROOT, 'assets', 'catalog.js'), encoding='utf-8').read()
    listed = re.findall(r"id:\s*'(py-[a-z]+)'", cat)
    assert sorted(listed) == sorted(PAGES), f'в catalog.js страницы {listed}, а заданий — к {sorted(PAGES)}'

    # Все тексты есть в STR.ru страниц
    for page, spec in PAGES.items():
        src = open(os.path.join(ROOT, 'viz', page, 'index.html'), encoding='utf-8').read()
        ru = src[src.index('ru: {'):]
        need = []
        for d in spec['demos']:
            need += ['ex_' + d['id'], 'exb_' + d['id']]
        for t in spec['tasks']:
            need += ['x_' + t['id'], 'topic_' + t['topic']] + (['g_' + t['id']] if t['type'] == 'parsons' else [])
            if t['type'] == 'plot':           # подпись каждой картинки для программ экранного доступа: a_<id>_0 — верная
                need += [f"a_{t['id']}_{k}" for k in range(len(t['wrong']) + 1)]
        need += ['w_' + w['id'] for w in WRITES.get(page, [])]
        for k in need:
            assert re.search(r'\b' + k + r':', ru), f'в STR.ru страницы {page} нет ключа {k}'

    js = ('/* Раздел «Python с нуля»: пошаговые примеры и задания. Сгенерировано tools/build_pystart.py — руками не править.\n'
          '   Шаги примеров записаны настоящим Python (sys.settrace), ответы заданий — тоже. */\n'
          'window.PYSTART = ' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';\n')
    with open(os.path.join(ROOT, 'data', 'pystart.js'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(js)
    js_img = ('/* Картинки графиков «Python с нуля» (PNG, base64): их нарисовал настоящий matplotlib.\n'
              '   Сгенерировано tools/build_pystart.py — руками не править. */\n'
              'window.PYIMGS = ' + json.dumps(imgs, separators=(',', ':')) + ';\n')
    with open(os.path.join(ROOT, 'data', 'pyimgs.js'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(js_img)
    for page in imgs:   # страница с картинками обязана подключать data/pyimgs.js
        src = open(os.path.join(ROOT, 'viz', page, 'index.html'), encoding='utf-8').read()
        assert '../../data/pyimgs.js' in src, f'страница {page} не подключает data/pyimgs.js'
    for page, d in data.items():
        info = [f"{x['id']} шагов {len(x['steps'])}" for x in d['demos']]
        for t in d['tasks']:
            info.append(f"{t['id']} строка {t['line']} {t['err']}" if t['type'] == 'bug'
                        else f"{t['id']} порядков {len(t['orders'])}" if t['type'] == 'parsons'
                        else f"{t['id']} картинок {len(t['choices'])}" if t['type'] == 'plot'
                        else f"{t['id']} = {t['choices'][0]!r}")
        print(page + ': ' + '; '.join(info))
    print(f'data/pystart.js записан ({len(js) // 1024} КБ), data/pyimgs.js — {len(js_img) // 1024} КБ')


if __name__ == '__main__':
    main()
