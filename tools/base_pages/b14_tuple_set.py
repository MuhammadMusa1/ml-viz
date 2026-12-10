"""Б 14 «Кортежи и множества»: примеры, задания игры и «Напиши сам». Собирает tools/build_base.py.

Сборка должна быть одинаковой при каждом запуске, а порядок множества из строк меняется от запуска к запуску.
Поэтому множества строк не печатаем и не перебираем — только sorted(...), len и in; в примерах и трассировке — числа.
"""
PAGE = 'base-tuple-set'

# Свои проверки урока (префикс b14_); подписи chk_ / ban_ — в STR страницы
CHECKS = {
    'b14_unpack': r'^\s*\w+\s*,\s*\w+(\s*,\s*\w+)*\s*=[^=]',   # распаковка: a, b = ...
    'b14_set': r'\bset\s*\(',
    'b14_setEmpty': r'\bset\s*\(\s*\)',                       # пустое множество — set(), а не {}
    'b14_add': r'\.add\s*\(',
    'b14_and': r'&',
    'b14_sorted': r'\bsorted\s*\(',
    'b14_inCheck': r'\bif\s+\w+\s+(not\s+)?in\b',
}

DEMOS = [
    dict(id='t14x', code='''
point = (3, 4)
x, y = point
print(x, y)
a = 5
b = 9
a, b = b, a
print(a, b)
'''),
    dict(id='t14y', code='''
marks = [5, 4, 5, 3, 4, 5]
diff = set(marks)
print(len(marks), len(diff))
print(sorted(diff))
diff.add(2)
print(2 in diff, 1 in diff)
'''),
    dict(id='t14z', code='''
chess = {1, 4, 7, 9}
music = {2, 4, 9}
both = chess & music
anyone = chess | music
print(sorted(both))
print(len(anyone))
'''),
]

TASKS = [
    # Повторение прошлых уроков трека (сначала — предыдущий)
    dict(id='r14a', type='out', topic='-', recap='base-list', code='''
nums = [3, 1, 2]
nums.append(5)
print(nums[1:3], len(nums))
''', wrong=['[1, 2, 5] 4', '[3, 1] 4', '[1, 2] 3']),
    dict(id='r14b', type='bug', topic='-', recap='base-str', code='''
name = "Али"
print(name.upper())
print(name + 5)
'''),
    dict(id='r14c', type='out', topic='-', recap='base-patterns', code='''
total = 0
count = 0
for n in range(1, 6):
    total = total + n
    count = count + 1
print(total / count)
''', wrong=['3', '15', '2.5']),
    dict(id='t14a', type='out', topic='unpack', code='''
a, b = 10, 20
a, b = b, a + b
print(a, b)
''', wrong=['20 40', '10 30', '20 20']),
    dict(id='t14b', type='out', topic='set', code='''
nums = [3, 1, 3, 2, 1, 3]
print(len(set(nums)))
''', wrong=['6', '2', '1']),
    dict(id='t14c', type='out', topic='set', code='''
s = {5, 1, 5, 3}
s.add(3)
s.add(7)
print(len(s))
''', wrong=['6', '5', '3']),
    dict(id='t14d', type='out', topic='setops', code='''
a = {1, 2, 3, 4}
b = {3, 4, 5}
print(sorted(a & b), sorted(a | b))
''', wrong=['[1, 2, 5] [1, 2, 3, 4, 5]', '[3, 4] [1, 2, 3, 4, 3, 4, 5]', '[1, 2, 3, 4, 5] [3, 4]']),
    dict(id='t14e', type='out', topic='tuple', code='''
day = (12, 5, 2025)
d, m, y = day
print(m, len(day))
''', wrong=['12 3', '5 2025', '(12, 5, 2025) 3']),
    dict(id='t14f', type='errname', topic='tuple', code='''
size = (40, 30)
size[0] = 50
print(size)
''', wrong=['IndexError', 'NameError', 'ValueError']),
    dict(id='t14g', type='bug', topic='unpack', code='''
point = (3, 4, 5)
x, y = point
print(x + y)
'''),
    dict(id='t14h', type='out', topic='set', code='''
nums = {1, 2, 3}
print(2 in nums, "2" in nums)
''', wrong=['True True', 'False False', 'True']),
    dict(id='t14i', type='parsons', topic='unpack', code='''
a = 3
b = 8
a, b = b, a
print(a, b)
'''),
    dict(id='t14t', type='trace', topic='unpack', code='''
a = 2
b = 7
a, b = b, a
p = (a, b)
c = a + b
print(p, c)
'''),
]

WRITES = [
    dict(id='w14a', level=1, need=['b14_set', 'len', 'print'], starter='marks = input().split()\n',
         runs=[['5 4 5 3 4'], ['5 5 5'], ['2 3 4 5']], solution='''
marks = input().split()
print(len(set(marks)))
''', wrong=['''
marks = input().split()
print(len(marks))
''', '''
print(len(set(input())))
''']),
    dict(id='w14b', level=1, need=['intInput', 'b14_unpack', 'print'], starter='t = int(input())\n',
         runs=[['135'], ['59'], ['240']], solution='''
t = int(input())
h, m = t // 60, t % 60
print(h, m)
''', wrong=['''
t = int(input())
h, m = t % 60, t // 60
print(h, m)
''', '''
t = int(input())
h, m = t // 60, t - 60
print(h, m)
''']),
    dict(id='w14c', level=2, need=['b14_set', 'b14_and', 'b14_sorted', 'len', 'print'], starter='a = set(input().split())\nb = set(input().split())\n',
         runs=[['Аня Тимур Ника', 'Ника Аня Зарина'], ['Олим Саша', 'Саша'], ['Лола Дана', 'Рустам Фируз']], solution='''
a = set(input().split())
b = set(input().split())
common = a & b
print(len(common))
print(sorted(common))
''', wrong=['''
a = set(input().split())
b = set(input().split())
common = a | b
print(len(common))
print(sorted(common))
''', '''
a = set(input().split())
b = set(input().split())
common = a & b
print(len(a))
print(sorted(common))
''']),
    dict(id='w14d', level=2, need=['intInput', 'for', 'b14_setEmpty', 'b14_add', 'b14_inCheck', 'len', 'print'], starter='n = int(input())\nnames = set()\n',
         runs=[['4', 'Аня', 'Олим', 'Аня', 'Ника'], ['2', 'Саша', 'Саша'], ['3', 'Лола', 'Дана', 'Фируз']], solution='''
n = int(input())
names = set()
for i in range(n):
    name = input()
    if name in names:
        print("повтор:", name)
    else:
        names.add(name)
print("записано:", len(names))
''', wrong=['''
n = int(input())
names = set()
for i in range(n):
    name = input()
    names.add(name)
    if name in names:
        print("повтор:", name)
print("записано:", len(names))
''', '''
n = int(input())
names = set()
for i in range(n):
    name = input()
    if name in names:
        print("повтор:", name)
    else:
        names.add(name)
    print("записано:", len(names))
''', '''
n = int(input())
names = set()
for i in range(n):
    name = input()
    if name in names:
        print("повтор:", name)
    names.add(name)
print("записано:", n)
''']),
    dict(id='w14e', level=3, need=['for', 'b14_setEmpty', 'b14_add', 'b14_inCheck', 'append', 'len', 'print'], starter='words = input().split()\n',
         runs=[['кот дом кот лес дом'], ['да да да'], ['раз два три']], solution='''
words = input().split()
seen = set()
order = []
for w in words:
    if w not in seen:
        seen.add(w)
        order.append(w)
print(" ".join(order))
print(len(seen))
''', wrong=['''
words = input().split()
seen = set()
order = []
for w in words:
    if w not in seen:
        seen.add(w)
    order.append(w)
print(" ".join(order))
print(len(seen))
''', '''
words = input().split()
seen = set()
order = []
for w in words:
    if w not in seen:
        seen.add(w)
        order.append(w)
print(" ".join(sorted(order)))
print(len(seen))
''', '''
words = input().split()
seen = set()
order = []
for w in words:
    if w not in seen:
        seen.add(w)
        order.append(w)
print(" ".join(order))
print(len(words))
''']),
    dict(id='w14f', level=3, need=['for', 'b14_setEmpty', 'b14_add', 'b14_and', 'b14_sorted', 'if', 'print'], starter='mine = set()\n',
         runs=[['7 10 22 35 3', '3 10 7 41'], ['5 12 30', '12 40 50'], ['1 2 3', '4 5 6'], ['8 9 18', '9 8 18']], solution='''
mine = set()
for x in input().split():
    mine.add(int(x))
win = set()
for x in input().split():
    win.add(int(x))
match = sorted(mine & win)
print(match)
if len(match) >= 3:
    print("выигрыш")
else:
    print("без выигрыша")
''', wrong=['''
mine = set()
for x in input().split():
    mine.add(x)
win = set()
for x in input().split():
    win.add(x)
match = sorted(mine & win)
print(match)
if len(match) >= 3:
    print("выигрыш")
else:
    print("без выигрыша")
''', '''
mine = set()
for x in input().split():
    mine.add(int(x))
win = set()
for x in input().split():
    win.add(int(x))
match = sorted(mine & win)
print(match)
if len(match) > 3:
    print("выигрыш")
else:
    print("без выигрыша")
''', '''
mine = set()
for x in input().split():
    mine.add(int(x))
win = set()
for x in input().split():
    win.add(int(x))
match = sorted(mine | win)
print(match)
if len(match) >= 3:
    print("выигрыш")
else:
    print("без выигрыша")
''']),
]
