"""Б 16 «Вложенные структуры»: примеры, задания игры и «Напиши сам». Собирает tools/build_base.py."""
PAGE = 'base-nested-data'

# Свои проверки урока (префикс b16_); подписи chk_ / ban_ — в STR страницы
CHECKS = {
    'b16_split': r'\.split\s*\(',                                        # строка чисел → список
    'b16_grid': r'\w+\s*\[[^\]\n]+\]\s*\[[^\]\n]+\]',                    # два индекса: t[i][j]
    'b16_comp': r'\[[^\]\n]*\bfor\b[^\]\n]*\bin\b[^\]\n]*\]',           # генератор списка [x * x for x in a if ...]
    'b16_append': r'\.append\s*\(',                                      # (запрет) — список собирает генератор
    'b16_dictLit': r'\{\s*["\']\w+["\']\s*:',                            # запись-словарь {"name": ...}
}

DEMOS = [
    dict(id='a16x', code='''
marks = [[5, 4], [3, 5], [4, 4]]
print(marks[1][0])
for row in marks:
    print(row[0] + row[1])
'''),
    dict(id='a16y', code='''
books = [{"name": "Сказки", "pages": 120}, {"name": "Атлас", "pages": 80}]
total = 0
for b in books:
    total = total + b["pages"]
print(total)
big = [b["name"] for b in books if b["pages"] > 100]
print(big)
'''),
    dict(id='a16z', code='''
g = [[0] * 2] * 2
g[0][0] = 7
print(g)
h = [[0] * 2 for i in range(2)]
h[0][0] = 7
print(h)
'''),
]

TASKS = [
    # Повторение: Б 15 (нет ключа), Б 14 (обмен через кортеж), Б 09 (while)
    dict(id='r16a', type='errname', topic='-', recap='base-dict', code='''
prices = {"хлеб": 5}
print(prices["молоко"])
''', wrong=['IndexError', 'NameError', 'ValueError']),
    dict(id='r16b', type='out', topic='-', recap='base-tuple-set', code='''
x, y = 3, 5
x, y = y, x
print(x, y)
''', wrong=['3 5', '5 5', '3 3']),
    dict(id='r16c', type='out', topic='-', recap='base-while', code='''
n = 10
k = 0
while n > 1:
    n = n // 2
    k += 1
print(k)
''', wrong=['4', '5', '2']),
    dict(id='a16a', type='out', topic='grid', code='''
t = [[1, 2, 3], [4, 5, 6]]
print(t[1][0])
''', wrong=['2', '1', '5']),
    dict(id='a16b', type='out', topic='grid', code='''
t = [[1, 2, 3], [4, 5, 6]]
print(len(t), len(t[0]))
''', wrong=['3 2', '6', '2 2']),
    dict(id='a16c', type='out', topic='alias', code='''
g = [[0] * 3] * 2
g[0][1] = 5
print(g)
''', wrong=['[[0, 5, 0], [0, 0, 0]]', '[[5, 0, 0], [5, 0, 0]]', '[[0, 5, 0]]']),
    dict(id='a16d', type='out', topic='comp', code='''
a = [3, -1, 4, -2]
b = [x * 2 for x in a if x > 0]
print(b)
''', wrong=['[6, -2, 8, -4]', '[3, 4]', '[6, 8, 0, 0]']),
    dict(id='a16e', type='out', topic='records', code='''
people = [{"имя": "Ая", "лет": 13}, {"имя": "Бек", "лет": 15}]
for p in people:
    print(p["имя"], p["лет"])
''', wrong=['имя лет\nимя лет', 'Ая Бек\n13 15', 'Ая 13'], ),
    dict(id='a16f', type='out', topic='records', code='''
prices = {"хлеб": 5, "сыр": 30}
for k in prices:
    print(k)
''', wrong=['5\n30', 'хлеб 5\nсыр 30', 'хлеб: 5\nсыр: 30']),
    dict(id='a16g', type='out', topic='loops', code='''
t = [[1, 2], [3, 4]]
total = 0
for row in t:
    for x in row:
        total = total + x
print(total)
''', wrong=['4', '3', '[4, 6]']),
    dict(id='a16h', type='bug', topic='grid', code='''
t = [[1, 2], [3, 4]]
print(t[0][1])
print(t[2][0])
'''),
    dict(id='a16i', type='errname', topic='records', code='''
p = {"имя": "Ая", "лет": 13}
print(p["класс"])
''', wrong=['IndexError', 'NameError', 'TypeError']),
    dict(id='a16j', type='parsons', topic='loops', code='''
t = [[1, 2], [3, 4]]
for row in t:
    for x in row:
        print(x)
print("конец")
'''),
    dict(id='a16t', type='trace', topic='loops', code='''
t = [[1, 2], [3, 4]]
s = 0
for row in t:
    s = s + row[0]
print(s)
'''),
]

WRITES = [
    dict(id='w16a', level=1, need=['intInput', 'b16_split', 'append', 'for', 'b16_grid', 'print'], starter='n = int(input())\nt = []\n',
         runs=[['2', '1 2 3', '4 5 6', '2', '3'], ['3', '7 8', '9 10', '11 12', '3', '1'], ['1', '5 6 7', '1', '3']], solution='''
n = int(input())
t = []
for i in range(n):
    row = [int(x) for x in input().split()]
    t.append(row)
r = int(input())
c = int(input())
print(t[r - 1][c - 1])
''', wrong=['''
n = int(input())
t = []
for i in range(n):
    row = [int(x) for x in input().split()]
    t.append(row)
r = int(input())
c = int(input())
print(t[c - 1][r - 1])
''', '''
n = int(input())
t = []
for i in range(n):
    row = [int(x) for x in input().split()]
    t.append(row)
r = int(input())
c = int(input())
print(t[r][c])
''']),
    dict(id='w16b', level=1, need=['b16_split', 'b16_comp', 'print'], ban=['b16_append'], starter='a = [int(x) for x in input().split()]\n',
         runs=[['3 -1 4 -2'], ['-5 -6'], ['1 2 0 5']], solution='''
a = [int(x) for x in input().split()]
b = [x * x for x in a if x > 0]
print(b)
''', wrong=['''
a = [int(x) for x in input().split()]
b = [x * x for x in a]
print(b)
''', '''
a = [int(x) for x in input().split()]
b = [x * 2 for x in a if x > 0]
print(b)
''', '''
a = [int(x) for x in input().split()]
b = [x * x for x in a if x >= 0]
print(b)
''']),
    dict(id='w16c', level=2, need=['intInput', 'b16_split', 'nestedFor', 'b16_grid', 'print'], ban=['sum'], starter='n = int(input())\nt = []\n',
         runs=[['2', '1 2 3', '4 5 6'], ['3', '1 1', '2 2', '3 4'], ['1', '10 20']], solution='''
n = int(input())
t = []
for i in range(n):
    t.append([int(x) for x in input().split()])
for j in range(len(t[0])):
    s = 0
    for i in range(n):
        s = s + t[i][j]
    print(s)
''', wrong=['''
n = int(input())
t = []
for i in range(n):
    t.append([int(x) for x in input().split()])
for i in range(n):
    s = 0
    for j in range(len(t[0])):
        s = s + t[i][j]
    print(s)
''', '''
n = int(input())
t = []
for i in range(n):
    t.append([int(x) for x in input().split()])
s = 0
for j in range(len(t[0])):
    for i in range(n):
        s = s + t[i][j]
    print(s)
''']),
    dict(id='w16d', level=2, need=['intInput', 'b16_split', 'b16_dictLit', 'append', 'for', 'if', 'print'], starter='n = int(input())\ngoods = []\n',
         runs=[['3', 'хлеб 5 3', 'сыр 30 2', 'чай 12 1'], ['2', 'ручка 10 5', 'тетрадь 25 2'], ['1', 'мяч 200 1']], solution='''
n = int(input())
goods = []
for i in range(n):
    name, price, count = input().split()
    goods.append({"name": name, "price": int(price), "count": int(count)})
total = 0
best = goods[0]
for g in goods:
    cost = g["price"] * g["count"]
    total = total + cost
    if cost > best["price"] * best["count"]:
        best = g
print("Итого:", total)
print("Дороже всего:", best["name"])
''', wrong=['''
n = int(input())
goods = []
for i in range(n):
    name, price, count = input().split()
    goods.append({"name": name, "price": int(price), "count": int(count)})
total = 0
best = goods[0]
for g in goods:
    cost = g["price"] * g["count"]
    total = total + cost
    if cost >= best["price"] * best["count"]:
        best = g
print("Итого:", total)
print("Дороже всего:", best["name"])
''', '''
n = int(input())
goods = []
for i in range(n):
    name, price, count = input().split()
    goods.append({"name": name, "price": int(price), "count": int(count)})
total = 0
best = goods[0]
for g in goods:
    total = total + g["price"]
    if g["price"] > best["price"]:
        best = g
print("Итого:", total)
print("Дороже всего:", best["name"])
''']),
    dict(id='w16e', level=3, need=['intInput', 'append', 'nestedFor', 'b16_grid', 'if', 'print'], starter='n = int(input())\nhall = []\n',
         runs=[['3', 'XX..X', 'X...X', '.....', '3'], ['2', 'X.X', '..X', '2'], ['2', 'X..', '.XX', '3'], ['1', 'X..X...', '3']], solution='''
n = int(input())
hall = []
for i in range(n):
    hall.append(input())
k = int(input())
found = False
for r in range(n):
    free = 0
    for c in range(len(hall[r])):
        if hall[r][c] == ".":
            free = free + 1
        else:
            free = 0
        if free == k and not found:
            print("ряд", r + 1, "место", c - k + 2)
            found = True
if not found:
    print("нет мест")
''', wrong=['''
n = int(input())
hall = []
for i in range(n):
    hall.append(input())
k = int(input())
found = False
for r in range(n):
    free = 0
    for c in range(len(hall[r])):
        if hall[r][c] == ".":
            free = free + 1
        if free == k and not found:
            print("ряд", r + 1, "место", c - k + 2)
            found = True
if not found:
    print("нет мест")
''', '''
n = int(input())
hall = []
for i in range(n):
    hall.append(input())
k = int(input())
found = False
for r in range(n):
    free = 0
    for c in range(len(hall[r])):
        if hall[r][c] == ".":
            free = free + 1
        else:
            free = 0
        if free == k and not found:
            print("ряд", r + 1, "место", c - k + 1)
            found = True
if not found:
    print("нет мест")
''', '''
n = int(input())
hall = []
for i in range(n):
    hall.append(input())
k = int(input())
found = False
free = 0
for r in range(n):
    for c in range(len(hall[r])):
        if hall[r][c] == ".":
            free = free + 1
        else:
            free = 0
        if free == k and not found:
            print("ряд", r + 1, "место", c - k + 2)
            found = True
if not found:
    print("нет мест")
''']),
    dict(id='w16f', level=3, need=['append', 'for', 'b16_grid', 'if', 'print'], starter='g = []\nfor i in range(3):\n    g.append(input())\n',
         runs=[['XXX', 'O.O', '...'], ['OX.', 'OX.', 'O.X'], ['..X', '.XO', 'X.O'], ['XOX', 'XOO', 'OXX']], solution='''
g = []
for i in range(3):
    g.append(input())
win = "нет"
for i in range(3):
    if g[i][0] == g[i][1] == g[i][2] != ".":
        win = g[i][0] + " строка"
    if g[0][i] == g[1][i] == g[2][i] != ".":
        win = g[0][i] + " столбец"
if g[0][0] == g[1][1] == g[2][2] != "." or g[0][2] == g[1][1] == g[2][0] != ".":
    win = g[1][1] + " диагональ"
print(win)
''', wrong=['''
g = []
for i in range(3):
    g.append(input())
win = "нет"
for i in range(3):
    if g[i][0] == g[i][1] == g[i][2] != ".":
        win = g[i][0] + " строка"
    if g[0][i] == g[1][i] == g[2][i] != ".":
        win = g[0][i] + " столбец"
if g[0][0] == g[1][1] == g[2][2] != ".":
    win = g[1][1] + " диагональ"
print(win)
''', '''
g = []
for i in range(3):
    g.append(input())
win = "нет"
for i in range(3):
    if g[i][0] == g[i][1] == g[i][2]:
        win = g[i][0] + " строка"
    if g[0][i] == g[1][i] == g[2][i]:
        win = g[0][i] + " столбец"
if g[0][0] == g[1][1] == g[2][2] or g[0][2] == g[1][1] == g[2][0]:
    win = g[1][1] + " диагональ"
print(win)
''', '''
g = []
for i in range(3):
    g.append(input())
win = "нет"
for i in range(3):
    if g[i][0] == g[i][1] == g[i][2] != ".":
        win = g[i][0] + " строка"
if g[0][0] == g[1][1] == g[2][2] != "." or g[0][2] == g[1][1] == g[2][0] != ".":
    win = g[1][1] + " диагональ"
print(win)
''']),
]
