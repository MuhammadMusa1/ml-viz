"""Б 20 «Отладка»: примеры, задания игры и «Напиши сам». Собирает tools/build_base.py.

Программа не падает, но ответ неверный: таблица значений руками, print для отладки, пошаговый режим Thonny,
маленький пример и граничные случаи. Задачи «Напиши сам» — найти и исправить логическую ошибку.
"""
PAGE = 'base-debug'

# Свои проверки урока (префикс b20_); подписи chk_ / ban_ — в STR страницы
CHECKS = {
    'b20_zeroInLoop': r'^[ \t]+total\s*=\s*0\b',      # копилку обнуляют внутри цикла
    'b20_bestZero': r'^best\s*=\s*0\b',                # максимум начинается с 0 — неверно при отрицательных
    'b20_debugLeft': r'отладка',                       # отладочный print забыли убрать
}

DEMOS = [
    dict(id='d20x', code='''
total = 0
for i in range(1, 5):
    print("отладка:", i, total)
    total = total + i
print("Сумма от 1 до 5:", total)
'''),
    dict(id='d20y', code='''
prices = [30, 50, 20]
for p in prices:
    total = 0
    total = total + p
print("Итого:", total)
'''),
    dict(id='d20z', code='''
def first_two(marks):
    for i in range(len(marks)):
        if marks[i] == 2:
            return i + 1
        return 0
print(first_two([5, 2, 4]))
'''),
]

TASKS = [
    # Повторение: Б 19 (функция модуля и тип), Б 05 (elif), Б 17 (функция без return)
    dict(id='r20a', type='errname', topic='-', recap='base-modules', code='''
import math
print(math.sqrt("16"))
''', wrong=['ValueError', 'NameError', 'AttributeError']),
    dict(id='r20b', type='out', topic='-', recap='base-if', code='''
t = 25
if t > 20:
    print("тепло")
elif t > 10:
    print("прохладно")
else:
    print("холодно")
''', wrong=['тепло\nпрохладно', 'прохладно', 'тепло\nпрохладно\nхолодно']),
    dict(id='r20c', type='bug', topic='-', recap='base-func', code='''
def area(w, h):
    s = w * h

print(area(3, 4) + 1)
'''),
    dict(id='a20a', type='out', topic='range', code='''
n = 5
total = 0
for i in range(1, n):
    total = total + i
print(total)
''', wrong=['15', '14', '5']),
    dict(id='a20b', type='out', topic='textnum', code='''
a = "9"
b = "10"
if a > b:
    print("больше", a)
else:
    print("больше", b)
''', wrong=['больше 10', 'TypeError', 'больше 9\nбольше 10']),
    dict(id='a20c', type='out', topic='maxzero', code='''
temps = [-5, -2, -8]
best = 0
for t in temps:
    if t > best:
        best = t
print(best)
''', wrong=['-2', '-8', '-5']),
    dict(id='a20d', type='out', topic='retloop', code='''
def total(nums):
    s = 0
    for x in nums:
        s = s + x
        return s
print(total([4, 5, 6]))
''', wrong=['15', '9', 'None']),
    dict(id='a20e', type='out', topic='edge', code='''
age = 12
if age < 12:
    print("детский")
else:
    print("взрослый")
''', wrong=['детский', 'детский\nвзрослый', '12']),
    dict(id='a20f', type='errname', topic='debugprint', code='''
total = 15
print("отладка: total = " + total)
''', wrong=['NameError', 'ValueError', 'SyntaxError']),
    dict(id='a20g', type='bug', topic='edge', code='''
marks = []
total = 0
for m in marks:
    total = total + m
print(total / len(marks))
'''),
    dict(id='a20h', type='bug', topic='range', code='''
names = ["Аня", "Олим", "Зоя"]
for i in range(1, len(names) + 1):
    print(names[i])
'''),
    dict(id='a20i', type='parsons', topic='reset', code='''
total = 0
for i in range(1, 6):
    total = total + i
print(total)
'''),
    dict(id='a20t', type='trace', topic='trace', code='''
a = 3
b = 4
a = b
b = a
print(a, b)
'''),
]

WRITES = [
    dict(id='w20a', level=1, need=['for', 'range', 'intInput', 'print'],
         starter='n = int(input())\ntotal = 0\nfor i in range(1, n):\n    total = total + i\nprint(total)\n',
         runs=[['5'], ['1'], ['10']], solution='''
n = int(input())
total = 0
for i in range(1, n + 1):
    total = total + i
print(total)
''', wrong=['''
n = int(input())
total = 0
for i in range(1, n):
    total = total + i
print(total)
''', '''
n = int(input())
total = 0
for i in range(n):
    total = total + i
print(total)
''']),
    dict(id='w20b', level=1, need=['for', 'intInput', 'print'], ban=['b20_zeroInLoop', 'b20_debugLeft'],
         starter='n = int(input())\nfor i in range(n):\n    total = 0\n    price = int(input())\n    total = total + price\nprint(total)\n',
         runs=[['3', '10', '20', '5'], ['1', '7'], ['2', '0', '100']], solution='''
n = int(input())
total = 0
for i in range(n):
    price = int(input())
    total = total + price
print(total)
''', wrong=['''
n = int(input())
for i in range(n):
    total = 0
    price = int(input())
    total = total + price
print(total)
''', '''
n = int(input())
total = 0
for i in range(n):
    price = int(input())
    total = total + price
    print(total)
''']),
    dict(id='w20c', level=2, need=['if', 'intInput', 'print'],
         starter='total = int(input())\nif total > 1000:\n    total = total - total // 10\nprint(total)\n',
         runs=[['1000'], ['999'], ['2000']], solution='''
total = int(input())
if total >= 1000:
    total = total - total // 10
print(total)
''', wrong=['''
total = int(input())
if total > 1000:
    total = total - total // 10
print(total)
''', '''
total = int(input())
if total >= 1000:
    total = total // 10
print(total)
''']),
    dict(id='w20d', level=2, need=['if', 'intInput', 'print'],
         starter='a = input()\nb = input()\nif a > b:\n    print(a)\nelse:\n    print(b)\n',
         runs=[['9', '10'], ['25', '7'], ['3', '3']], solution='''
a = int(input())
b = int(input())
if a > b:
    print(a)
else:
    print(b)
''', wrong=['''
a = input()
b = input()
if a > b:
    print(a)
else:
    print(b)
''', '''
a = int(input())
b = input()
if a > b:
    print(a)
else:
    print(b)
''']),
    dict(id='w20e', level=3, need=['def', 'return', 'for', 'print'], ban=['b20_debugLeft'],
         starter=('def first_two(marks):\n    for i in range(len(marks)):\n        if marks[i] == 2:\n            return i + 1\n        return 0\n\n'
                  'marks = []\nfor x in input().split():\n    marks.append(int(x))\nk = first_two(marks)\nif k == 0:\n    print("двоек нет")\nelse:\n    print("Первая двойка:", k)\n'),
         runs=[['5 2 4'], ['5 4 3'], ['2 5 2'], ['4 4 4 2']], solution='''
def first_two(marks):
    for i in range(len(marks)):
        if marks[i] == 2:
            return i + 1
    return 0

marks = []
for x in input().split():
    marks.append(int(x))
k = first_two(marks)
if k == 0:
    print("двоек нет")
else:
    print("Первая двойка:", k)
''', wrong=['''
def first_two(marks):
    for i in range(len(marks)):
        if marks[i] == 2:
            return i + 1
        return 0

marks = []
for x in input().split():
    marks.append(int(x))
k = first_two(marks)
if k == 0:
    print("двоек нет")
else:
    print("Первая двойка:", k)
''', '''
def first_two(marks):
    for i in range(len(marks)):
        if marks[i] == 2:
            return i
    return 0

marks = []
for x in input().split():
    marks.append(int(x))
k = first_two(marks)
if k == 0:
    print("двоек нет")
else:
    print("Первая двойка:", k)
''']),
    dict(id='w20f', level=3, need=['for', 'if', 'intInput', 'print'], ban=['b20_bestZero', 'b20_debugLeft', 'max'],
         starter=('n = int(input())\nbest = 0\nday = 0\nfor i in range(n):\n    t = int(input())\n    if t > best:\n'
                  '        best = t\n        day = i + 1\nprint(best, day)\n'),
         runs=[['3', '-5', '-2', '-8'], ['3', '4', '9', '9'], ['2', '-1', '5'], ['1', '-7']], solution='''
n = int(input())
best = int(input())
day = 1
for i in range(2, n + 1):
    t = int(input())
    if t > best:
        best = t
        day = i
print(best, day)
''', wrong=['''
n = int(input())
best = 0
day = 0
for i in range(n):
    t = int(input())
    if t > best:
        best = t
        day = i + 1
print(best, day)
''', '''
n = int(input())
best = int(input())
day = 1
for i in range(2, n + 1):
    t = int(input())
    if t >= best:
        best = t
        day = i
print(best, day)
''', '''
n = int(input())
best = int(input())
day = 1
for i in range(2, n + 1):
    t = int(input())
    if t > best:
        best = t
    day = i
print(best, day)
''', '''
n = int(input())
best = int(input())
day = 1
for i in range(n):
    t = int(input())
    if t > best:
        best = t
        day = i + 1
print(best, day)
''']),
]
