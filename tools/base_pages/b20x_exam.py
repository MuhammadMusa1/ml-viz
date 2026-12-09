"""Итоговый экзамен трека «Основы Python»: 20 заданий по всем блокам и 3 задачи «Напиши сам». Собирает tools/build_base.py."""
PAGE = 'base-exam'
KIND = 'exam'

# Свои проверки экзамена (префикс ex_); подписи chk_ / ban_ — в STR страницы
CHECKS = {
    'ex_split': r'\.split\s*\(',
    'ex_fmt2': r':\.2f',
    'ex_dictSet': r'^\s*\w+\s*\[[^\]\n]+\]\s*=[^=]',                     # prices[name] = ...
    'ex_printInDef': r'^def\s[^\n]*:[ \t]*\n(?:[ \t]+[^\n]*\n|[ \t]*\n)*?[ \t]+print\s*\(',
}

DEMOS = []

TASKS = [
    # ---- блок 1: типы, арифметика, ошибки ----
    dict(id='x01', type='out', topic='arith', code='''
print(17 // 5 * 5 + 17 % 5)
''', wrong=['20', '3', '15']),
    dict(id='x02', type='out', topic='types', code='''
print(int("7") + int(3.9))
''', wrong=['11', '10.9', '73']),
    dict(id='x03', type='errname', topic='errors', code='''
total = 5
print("Итого: " + total)
''', wrong=['ValueError', 'SyntaxError', 'NameError']),

    # ---- блок 2: условия и логика ----
    dict(id='x04', type='out', topic='if', code='''
t = 25
if t > 30:
    print("жарко")
elif t > 20:
    print("тепло")
elif t > 10:
    print("прохладно")
else:
    print("холодно")
''', wrong=['тепло\nпрохладно', 'прохладно', 'жарко']),
    dict(id='x05', type='out', topic='logic', code='''
a = 5
print(a > 3 and a < 5, not a == 5 or a > 4)
''', wrong=['True True', 'False False', 'True False']),
    dict(id='x06', type='bug', topic='if', code='''
x = 3
if x = 3:
    print("три")
'''),

    # ---- блок 3: циклы ----
    dict(id='x07', type='out', topic='loops', code='''
for i in range(10, 0, -3):
    print(i)
''', wrong=['10\n7\n4', '10\n7\n4\n1\n-2', '9\n6\n3']),
    dict(id='x08', type='trace', topic='patterns', code='''
total = 0
count = 0
for x in [12, 8]:
    if x > 10:
        total = total + x
        count = count + 1
print(total, count)
'''),
    dict(id='x09', type='out', topic='loops', code='''
n = 1
while n < 50:
    n = n * 3
print(n)
''', wrong=['27', '50', '243']),
    dict(id='x10', type='out', topic='nested', code='''
c = 0
for i in range(3):
    for j in range(i):
        c = c + 1
print(c)
''', wrong=['9', '6', '2']),

    # ---- блок 4: строки ----
    dict(id='x11', type='out', topic='str', code='''
s = "мама мыла раму"
print(s.count("ма"), s.split()[1].upper())
''', wrong=['3 МЫЛА', '2 мыла', '2 МАМА']),
    dict(id='x12', type='errname', topic='str', code='''
w = "кот"
w[0] = "р"
print(w)
''', wrong=['IndexError', 'ValueError', 'NameError']),

    # ---- блок 5: коллекции ----
    dict(id='x13', type='out', topic='list', code='''
a = [3, 1, 2]
b = a.copy()
a.sort()
print(a, b)
''', wrong=['[1, 2, 3] [1, 2, 3]', '[3, 1, 2] [3, 1, 2]', 'None [3, 1, 2]']),
    dict(id='x14', type='out', topic='dict', code='''
counts = {}
for ch in "abcab":
    counts[ch] = counts.get(ch, 0) + 1
print(counts["a"], len(counts))
''', wrong=['2 5', '1 3', '3 2']),
    dict(id='x15', type='trace', topic='dict', code='''
prices = {"чай": 5, "хлеб": 3}
prices["чай"] = 6
n = len(prices)
s = prices["чай"] + prices["хлеб"]
print(n, s)
'''),
    dict(id='x16', type='out', topic='nest', code='''
t = [[1, 2], [3, 4]]
print(t[1][0] + t[0][1])
''', wrong=['3', '4', '6']),

    # ---- блок 6: функции и модули ----
    dict(id='x17', type='out', topic='func', code='''
def f(a, b=2):
    return a * b
print(f(3), f(3, 3), f(b=1, a=5))
''', wrong=['6 9 3', '5 9 6', '3 9 5']),
    dict(id='x18', type='errname', topic='func', code='''
def area(w, h):
    return w * h
print(area(4))
''', wrong=['NameError', 'ValueError', 'SyntaxError']),
    dict(id='x19', type='parsons', topic='func', code='''
def evens(n):
    c = 0
    for i in range(n):
        if i % 2 == 0:
            c = c + 1
    return c
print(evens(5))
'''),
    dict(id='x20', type='out', topic='modules', code='''
import math
print(math.ceil(7 / 2), math.floor(-1.5))
''', wrong=['3 -1', '4 -1', '3 -2']),
]

WRITES = [
    # ★★ чек: цикл, split, копилка, условие после цикла
    dict(id='wxa', level=2, need=['intInput', 'for', 'ex_split', 'print'],
         starter='n = int(input())\n',
         runs=[['2', 'хлеб 5 3', 'сыр 40 2'], ['1', 'торт 500 1'], ['3', 'чай 12 10', 'сахар 9 20', 'мёд 150 2'], ['1', 'вода 499 1']],
         solution='''
n = int(input())
total = 0
for i in range(n):
    name, price, count = input().split()
    cost = int(price) * int(count)
    total = total + cost
    print(name + ":", cost)
print("Итого:", total)
if total >= 500:
    print("Со скидкой:", total - total // 10)
''', wrong=['''
n = int(input())
total = 0
for i in range(n):
    name, price, count = input().split()
    cost = int(price) * int(count)
    total = total + cost
    print(name + ":", cost)
print("Итого:", total)
if total > 500:
    print("Со скидкой:", total - total // 10)
''', '''
n = int(input())
for i in range(n):
    total = 0
    name, price, count = input().split()
    cost = int(price) * int(count)
    total = total + cost
    print(name + ":", cost)
print("Итого:", total)
if total >= 500:
    print("Со скидкой:", total - total // 10)
''', '''
n = int(input())
total = 0
for i in range(n):
    name, price, count = input().split()
    cost = int(price) * int(count)
    total = total + cost
    print(name + ":", cost)
print("Итого:", total)
if total >= 500:
    print("Со скидкой:", total // 10)
''']),

    # ★★★ журнал: функция average, список оценок, лучший (первый при равенстве), счётчик
    dict(id='wxb', level=3, need=['def', 'return', 'intInput', 'for', 'ex_split', 'ex_fmt2'], ban=['ex_printInDef'],
         starter='def average(marks):\n    \n\nn = int(input())\n',
         runs=[['3', 'Ая 5 5 4', 'Бек 4 3', 'Вика 5 4 5'], ['2', 'Дима 3 3', 'Ева 5 5 5 5'], ['1', 'Зоя 2 3'], ['2', 'Илья 4 5', 'Катя 5 4']],
         solution='''
def average(marks):
    s = 0
    for m in marks:
        s = s + m
    return s / len(marks)

n = int(input())
best_name = ""
best = 0
good = 0
for i in range(n):
    parts = input().split()
    marks = []
    for x in parts[1:]:
        marks.append(int(x))
    avg = average(marks)
    print(f"{parts[0]}: {avg:.2f}")
    if avg > best:
        best = avg
        best_name = parts[0]
    if avg >= 4.5:
        good = good + 1
print("Лучший:", best_name)
print("Отличников:", good)
''', wrong=['''
def average(marks):
    s = 0
    for m in marks:
        s = s + m
    return s / len(marks)

n = int(input())
best_name = ""
best = 0
good = 0
for i in range(n):
    parts = input().split()
    marks = []
    for x in parts[1:]:
        marks.append(int(x))
    avg = average(marks)
    print(f"{parts[0]}: {avg:.2f}")
    if avg >= best:
        best = avg
        best_name = parts[0]
    if avg >= 4.5:
        good = good + 1
print("Лучший:", best_name)
print("Отличников:", good)
''', '''
def average(marks):
    s = 0
    for m in marks:
        s = s + m
    return s / len(marks)

n = int(input())
best_name = ""
best = 0
good = 0
for i in range(n):
    parts = input().split()
    marks = []
    for x in parts[1:]:
        marks.append(int(x))
    avg = average(marks)
    print(f"{parts[0]}: {avg:.2f}")
    if avg > best:
        best = avg
        best_name = parts[0]
    if avg > 4.5:
        good = good + 1
print("Лучший:", best_name)
print("Отличников:", good)
''', '''
def average(marks):
    s = 0
    for m in marks:
        s = s + m
    return s // len(marks)

n = int(input())
best_name = ""
best = 0
good = 0
for i in range(n):
    parts = input().split()
    marks = []
    for x in parts[1:]:
        marks.append(int(x))
    avg = average(marks)
    print(f"{parts[0]}: {avg:.2f}")
    if avg > best:
        best = avg
        best_name = parts[0]
    if avg >= 4.5:
        good = good + 1
print("Лучший:", best_name)
print("Отличников:", good)
''']),

    # ★★★ касса со словарём: прайс в словаре, функция стоимости, «нет в продаже»
    dict(id='wxc', level=3, need=['def', 'return', 'intInput', 'for', 'ex_split', 'ex_dictSet'], ban=['ex_printInDef'],
         starter='def line_cost(prices, name, count):\n    \n\nprices = {}\nn = int(input())\n',
         runs=[['2', 'чай 12', 'хлеб 5', '2', 'чай 3', 'хлеб 2'], ['1', 'сыр 40', '2', 'мёд 1', 'сыр 2'],
               ['2', 'вода 7', 'сок 9', '1', 'сок 10'], ['1', 'хлеб 5', '1', 'торт 1']],
         solution='''
def line_cost(prices, name, count):
    return prices[name] * count

prices = {}
n = int(input())
for i in range(n):
    name, price = input().split()
    prices[name] = int(price)
m = int(input())
total = 0
for i in range(m):
    name, count = input().split()
    if name not in prices:
        print(name + ": нет в продаже")
    else:
        c = line_cost(prices, name, int(count))
        print(name + ":", c)
        total = total + c
print("Итого:", total)
''', wrong=['''
def line_cost(prices, name, count):
    return prices[name] * count

prices = {}
n = int(input())
for i in range(n):
    name, price = input().split()
    prices[name] = int(price)
m = int(input())
total = 0
for i in range(m):
    name, count = input().split()
    c = line_cost(prices, name, int(count))
    print(name + ":", c)
    total = total + c
print("Итого:", total)
''', '''
def line_cost(prices, name, count):
    return prices[name] * count

prices = {}
n = int(input())
for i in range(n):
    name, price = input().split()
    prices[name] = price
m = int(input())
total = 0
for i in range(m):
    name, count = input().split()
    if name not in prices:
        print(name + ": нет в продаже")
    else:
        c = line_cost(prices, name, int(count))
        print(name + ":", c)
        total = total + int(c)
print("Итого:", total)
''', '''
def line_cost(prices, name, count):
    return prices[name] * count

prices = {}
n = int(input())
for i in range(n):
    name, price = input().split()
    prices[name] = int(price)
m = int(input())
for i in range(m):
    total = 0
    name, count = input().split()
    if name not in prices:
        print(name + ": нет в продаже")
    else:
        c = line_cost(prices, name, int(count))
        print(name + ":", c)
        total = total + c
print("Итого:", total)
''']),
]
