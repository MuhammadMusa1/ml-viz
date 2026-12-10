"""Б 15 «Словари глубже»: примеры, задания игры и «Напиши сам». Собирает tools/build_base.py.

Словарь помнит порядок, в котором добавляли ключи, поэтому его можно печатать целиком — вывод одинаковый при каждом запуске.
"""
PAGE = 'base-dict'

# Свои проверки урока (префикс b15_); подписи chk_ / ban_ — в STR страницы
CHECKS = {
    'b15_get': r'\.get\s*\(',
    'b15_getCount': r'\.get\s*\(\s*\w+\s*,\s*0\s*\)',          # подсчёт: d.get(k, 0) + 1
    'b15_items': r'\.items\s*\(\s*\)',
    'b15_update': r'^\s*\w+\[\s*\w+\s*\]\s*=[^=]',              # d[k] = ... — записать или обновить
    'b15_inDict': r'\bif\s+\w+\s+(not\s+)?in\s+\w+',
}

DEMOS = [
    dict(id='d15x', code='''
prices = {"хлеб": 5, "молоко": 12, "сыр": 40}
print(prices["молоко"])
print(prices.get("чай", 0))
prices["хлеб"] = 6
prices["чай"] = 15
print(len(prices))
'''),
    dict(id='d15y', code='''
stock = {"яблоки": 3, "груши": 0, "сливы": 5}
for name in stock:
    print(name)
for name, n in stock.items():
    if n > 0:
        print(name, n)
'''),
    dict(id='d15z', code='''
counts = {}
for ch in "абваб":
    counts[ch] = counts.get(ch, 0) + 1
print(counts)
'''),
]

TASKS = [
    # Повторение: Б 14 (множество), Б 13 (два имени одного списка), Б 12 (индекс строки)
    dict(id='r15a', type='out', topic='-', recap='base-tuple-set', code='''
a = {3, 1, 3, 2}
print(len(a))
''', wrong=['4', '2', '6']),
    dict(id='r15b', type='out', topic='-', recap='base-list', code='''
a = [1, 2]
b = a
b.append(3)
print(a)
''', wrong=['[1, 2]', '[1, 2, 3, 3]', '[3]']),
    dict(id='r15c', type='bug', topic='-', recap='base-str', code='''
s = "кот"
for i in range(4):
    print(s[i])
'''),
    dict(id='d15a', type='out', topic='dict', code='''
ages = {"Аня": 14, "Олим": 15}
ages["Аня"] = 15
ages["Ника"] = 13
print(len(ages), ages["Аня"])
''', wrong=['3 14', '2 15', '4 15']),
    dict(id='d15b', type='out', topic='loop', code='''
marks = {"алгебра": 5, "химия": 4}
for x in marks:
    print(x)
''', wrong=['5\n4', 'алгебра 5\nхимия 4', "('алгебра', 5)\n('химия', 4)"]),
    dict(id='d15c', type='out', topic='get', code='''
stock = {"ручка": 10}
print(stock.get("ручка", 0), stock.get("тетрадь", 0))
''', wrong=['10 None', '10 тетрадь', '0 0']),
    dict(id='d15d', type='out', topic='count', code='''
counts = {}
for ch in "мама":
    counts[ch] = counts.get(ch, 0) + 1
print(counts)
''', wrong=["{'м': 1, 'а': 1}", "{'а': 2, 'м': 2}", "{'м': 1, 'а': 1, 'м': 2, 'а': 2}"]),
    dict(id='d15e', type='out', topic='loop', code='''
cart = {"хлеб": 5, "сок": 9, "сыр": 40}
total = 0
for p in cart.values():
    total = total + p
print(total)
''', wrong=['3', '40', '0']),
    dict(id='d15f', type='errname', topic='count', code='''
counts = {}
for ch in "ага":
    counts[ch] += 1
print(counts)
''', wrong=['NameError', 'TypeError', 'IndexError']),
    dict(id='d15g', type='bug', topic='loop', code='''
prices = {"хлеб": 5, "сок": 9}
for name, p in prices:
    print(name, p)
'''),
    dict(id='d15h', type='out', topic='loop', code='''
temps = {"пн": 18, "вт": 25, "ср": 21}
for day, t in temps.items():
    if t > 20:
        print(day)
''', wrong=['вт', '25\n21', 'пн\nвт\nср']),
    dict(id='d15i', type='parsons', topic='count', code='''
counts = {}
for w in "да нет да".split():
    counts[w] = counts.get(w, 0) + 1
print(counts["да"])
'''),
    # Значения словаря в клетке таблицы — короткие (ключ из одной буквы), иначе на телефоне клетка обрезается
    dict(id='d15t', type='trace', topic='count', code='''
c = {"а": 1}
c["а"] = c["а"] + 1
n = c.get("б", 0)
k = len(c)
print(c["а"], n, k)
'''),
]

WRITES = [
    dict(id='w15a', level=1, need=['b15_get', 'print'], starter='prices = {"хлеб": 5, "молоко": 12, "сыр": 40}\nname = input()\n',
         runs=[['молоко'], ['сыр'], ['чай']], solution='''
prices = {"хлеб": 5, "молоко": 12, "сыр": 40}
name = input()
print(prices.get(name, "нет в продаже"))
''', wrong=['''
prices = {"хлеб": 5, "молоко": 12, "сыр": 40}
name = input()
print(prices.get(name))
''', '''
prices = {"хлеб": 5, "молоко": 12, "сыр": 40}
name = input()
print(prices.get(name, 0))
''']),
    dict(id='w15b', level=1, need=['intInput', 'b15_update', 'print'], starter='stock = {"ручка": 20, "тетрадь": 15, "ластик": 8}\nname = input()\nn = int(input())\n',
         runs=[['ручка', '5'], ['ластик', '8'], ['тетрадь', '1']], solution='''
stock = {"ручка": 20, "тетрадь": 15, "ластик": 8}
name = input()
n = int(input())
stock[name] = stock[name] - n
print(name, stock[name])
''', wrong=['''
stock = {"ручка": 20, "тетрадь": 15, "ластик": 8}
name = input()
n = int(input())
stock[name] = n
print(name, stock[name])
''', '''
stock = {"ручка": 20, "тетрадь": 15, "ластик": 8}
name = input()
n = int(input())
stock[name] = stock[name] + n
print(name, stock[name])
''']),
    dict(id='w15c', level=2, need=['for', 'b15_getCount', 'b15_items', 'print'], starter='words = input().split()\ncounts = {}\n',
         runs=[['да нет да да'], ['кот'], ['а б а б в']], solution='''
words = input().split()
counts = {}
for w in words:
    counts[w] = counts.get(w, 0) + 1
for w, n in counts.items():
    print(w, n)
''', wrong=['''
words = input().split()
counts = {}
for w in words:
    counts[w] = 1
for w, n in counts.items():
    print(w, n)
''', '''
words = input().split()
counts = {}
for w in words:
    counts[w] = counts.get(w, 0) + 1
for w in counts.items():
    print(w)
''']),
    dict(id='w15d', level=2, need=['for', 'b15_get', 'append', 'print'], starter='dic = {"cat": "кот", "dog": "собака", "red": "красный"}\nwords = input().split()\n',
         runs=[['red cat'], ['dog big dog'], ['sun']], solution='''
dic = {"cat": "кот", "dog": "собака", "red": "красный"}
words = input().split()
out = []
for w in words:
    out.append(dic.get(w, "?"))
print(" ".join(out))
''', wrong=['''
dic = {"cat": "кот", "dog": "собака", "red": "красный"}
words = input().split()
out = []
for w in words:
    out.append(dic.get(w, w))
print(" ".join(out))
''', '''
dic = {"cat": "кот", "dog": "собака", "red": "красный"}
words = input().split()
out = []
for w in words:
    out.append(dic.get(w))
print(" ".join(out))
''', '''
dic = {"cat": "кот", "dog": "собака", "red": "красный"}
words = input().split()
out = []
for w in words:
    out.append(dic.get(w, "?"))
    print(" ".join(out))
''']),
    dict(id='w15e', level=3, need=['intInput', 'for', 'b15_update', 'b15_items', 'print'], starter='n = int(input())\nbest = {}\n',
         runs=[['4', 'Аня 70', 'Олим 85', 'Аня 90', 'Олим 60'], ['1', 'Ника 50'], ['3', 'Саша 40', 'Саша 40', 'Лола 100'],
               ['3', 'Тимур 95', 'Тимур 100', 'Дана 7']], solution='''
n = int(input())
best = {}
for i in range(n):
    name, score = input().split()
    score = int(score)
    if name not in best or score > best[name]:
        best[name] = score
for name, score in best.items():
    print(name, score)
''', wrong=['''
n = int(input())
best = {}
for i in range(n):
    name, score = input().split()
    score = int(score)
    best[name] = score
for name, score in best.items():
    print(name, score)
''', '''
n = int(input())
best = {}
for i in range(n):
    name, score = input().split()
    if name not in best or score > best[name]:
        best[name] = score
for name, score in best.items():
    print(name, score)
''', '''
n = int(input())
best = {}
for i in range(n):
    name, score = input().split()
    score = int(score)
    if score > best[name]:
        best[name] = score
for name, score in best.items():
    print(name, score)
''']),
    dict(id='w15f', level=3, need=['intInput', 'for', 'b15_inDict', 'print'], starter='prices = {"хлеб": 5, "молоко": 12, "сыр": 40}\nn = int(input())\n',
         runs=[['3', 'хлеб 2', 'сыр 1', 'чай 3'], ['2', 'молоко 3', 'хлеб 1'], ['1', 'торт 1']], solution='''
prices = {"хлеб": 5, "молоко": 12, "сыр": 40}
n = int(input())
total = 0
for i in range(n):
    name, k = input().split()
    if name in prices:
        total = total + prices[name] * int(k)
    else:
        print("нет:", name)
print("итого:", total)
''', wrong=['''
prices = {"хлеб": 5, "молоко": 12, "сыр": 40}
n = int(input())
total = 0
for i in range(n):
    name, k = input().split()
    total = total + prices[name] * int(k)
print("итого:", total)
''', '''
prices = {"хлеб": 5, "молоко": 12, "сыр": 40}
n = int(input())
total = 0
for i in range(n):
    name, k = input().split()
    if name in prices:
        total = total + prices[name] * k
    else:
        print("нет:", name)
print("итого:", total)
''', '''
prices = {"хлеб": 5, "молоко": 12, "сыр": 40}
n = int(input())
total = 0
for i in range(n):
    name, k = input().split()
    if name in prices:
        total = prices[name] * int(k)
    else:
        print("нет:", name)
print("итого:", total)
''']),
]
