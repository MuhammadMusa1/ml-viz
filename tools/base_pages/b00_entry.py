"""Входной тест трека «Основы Python»: с какого урока начинать. Собирает tools/build_base.py.

Тема задания = блок трека (blk1 … blk6). Движок находит первый по порядку блок, где есть ошибка,
и ведёт на первый урок этого блока; всё верно — на Б 20.
"""
PAGE = 'base-entry'
KIND = 'entry'

ENTRY = {
    'order': ['blk1', 'blk2', 'blk3', 'blk4', 'blk5', 'blk6'],
    'pages': {'blk1': 'base-run', 'blk2': 'base-if', 'blk3': 'base-solve',
              'blk4': 'base-str', 'blk5': 'base-list', 'blk6': 'base-func'},
    'all': 'base-debug',
}

DEMOS = []
WRITES = []

TASKS = [
    # ---- блок 1: типы, арифметика, ошибки (Б 01–Б 04) ----
    dict(id='e1a', type='out', topic='blk1', code='''
print(7 // 2, 7 % 2)
''', wrong=['3.5 1', '3 0.5', '1 3']),
    dict(id='e1b', type='out', topic='blk1', code='''
a = "5"
b = 3
print(a * b)
''', wrong=['15', '8', '5 5 5']),
    dict(id='e1c', type='errname', topic='blk1', code='''
age = int("12 лет")
print(age + 1)
''', wrong=['TypeError', 'NameError', 'SyntaxError']),

    # ---- блок 2: условия и логика (Б 05–Б 06) ----
    dict(id='e2a', type='out', topic='blk2', code='''
x = 15
if x > 10:
    print("A")
elif x > 5:
    print("B")
else:
    print("C")
''', wrong=['A\nB', 'B', 'C']),
    dict(id='e2b', type='out', topic='blk2', code='''
day = 3
if day == 6 or 7:
    print("выходной")
else:
    print("будни")
''', wrong=['будни', 'выходной\nбудни', '3']),
    dict(id='e2c', type='bug', topic='blk2', code='''
score = 72
if score >= 50
    print("зачёт")
'''),

    # ---- блок 3: циклы (Б 07–Б 11) ----
    dict(id='e3a', type='out', topic='blk3', code='''
s = 0
for i in range(1, 5):
    s = s + i
print(s)
''', wrong=['15', '6', '4']),
    dict(id='e3b', type='out', topic='blk3', code='''
n = 10
c = 0
while n > 1:
    n = n // 2
    c = c + 1
print(c)
''', wrong=['4', '2', '5']),
    dict(id='e3c', type='trace', topic='blk3', code='''
s = 0
for k in range(1, 4):
    s = s + k * k
print(s)
'''),

    # ---- блок 4: строки (Б 12) ----
    dict(id='e4a', type='out', topic='blk4', code='''
w = "Душанбе"
print(w[0], w[-1], len(w))
''', wrong=['Д б 7', 'Д е 6', 'Д е 8']),
    dict(id='e4b', type='out', topic='blk4', code='''
s = "  мир  "
print(s.strip().upper()[1:])
''', wrong=['МИР', 'ир', 'М']),

    # ---- блок 5: коллекции (Б 13–Б 16) ----
    dict(id='e5a', type='out', topic='blk5', code='''
a = [3, 1, 2]
b = a
b.append(5)
print(len(a))
''', wrong=['3', '5', '2']),
    dict(id='e5b', type='out', topic='blk5', code='''
d = {"a": 1}
d["b"] = d.get("b", 0) + 2
d["a"] += 1
print(d)
''', wrong=["{'a': 1, 'b': 2}", "{'a': 2}", "{'b': 2, 'a': 2}"]),
    dict(id='e5c', type='errname', topic='blk5', code='''
nums = [1, 2, 3]
print(nums[3])
''', wrong=['KeyError', 'ValueError', 'TypeError']),

    # ---- блок 6: функции и модули (Б 17–Б 19) ----
    dict(id='e6a', type='out', topic='blk6', code='''
def f(x):
    print(x * 2)
y = f(3)
print(y)
''', wrong=['6\n6', 'None', '6']),
    dict(id='e6b', type='parsons', topic='blk6', code='''
def total(prices):
    s = 0
    for p in prices:
        s = s + p
    return s
print(total([5, 10, 20]))
'''),
    dict(id='e6c', type='errname', topic='blk6', code='''
import math
print(math.squareroot(16))
''', wrong=['NameError', 'ModuleNotFoundError', 'TypeError']),
]
