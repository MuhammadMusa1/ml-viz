"""Б 08 «Цикл for и range»: примеры, задания игры и «Напиши сам». Собирает tools/build_base.py."""
PAGE = 'base-for'

# Свои проверки урока; подписи chk_ / ban_ — в STR страницы
CHECKS = {
    'b8_count': r'\.count\s*\(',                     # буквы считаем циклом, а не готовым методом
    'b8_totalZero': r'^total\s*=\s*0\s*(#.*)?$',     # копилка — до цикла, без отступа
}

DEMOS = [
    dict(id='f8x', code='''
for i in range(1, 4):
    print("круг", i)
print("финиш")
'''),
    dict(id='f8y', code='''
total = 0
for price in range(10, 40, 10):
    total = total + price
print("всего", total)
'''),
    dict(id='f8z', code='''
for n in range(3, 0, -1):
    print(n)
print("Старт!")
'''),
]

TASKS = [
    # Повторение: Б 07 — сколько коробок (вверх); Б 06 — or "ага" всегда истина; Б 04 — IndentationError
    dict(id='r8a', type='out', topic='-', recap='base-solve', code='''
eggs = 25
box = 10
boxes = eggs // box
if eggs % box > 0:
    boxes = boxes + 1
print(boxes)
''', wrong=['2', '2.5', '5']),
    dict(id='r8b', type='out', topic='-', recap='base-logic', code='''
answer = "нет"
if answer == "да" or "ага":
    print("согласен")
else:
    print("отказ")
''', wrong=['отказ', 'согласен\nотказ', 'нет']),
    dict(id='r8c', type='errname', topic='-', recap='base-errors', code='''
x = 5
if x > 3:
print("больше")
''', wrong=['SyntaxError', 'NameError', 'TypeError']),
    dict(id='f8a', type='out', topic='range', code='''
for i in range(1, 5):
    print(i)
''', wrong=['1\n2\n3\n4\n5', '0\n1\n2\n3\n4', '1 2 3 4']),
    dict(id='f8b', type='out', topic='step', code='''
for i in range(0, 10, 3):
    print(i)
''', wrong=['0\n3\n6', '3\n6\n9', '0\n3\n6\n9\n12']),
    dict(id='f8c', type='out', topic='step', code='''
for n in range(5, 0, -2):
    print(n)
''', wrong=['5\n3\n1\n-1', '5\n3', '1\n3\n5']),
    dict(id='f8d', type='out', topic='body', code='''
total = 0
for k in range(1, 4):
    total = total + k
    print(total)
''', wrong=['6', '1\n2\n3', '3\n6']),
    dict(id='f8e', type='out', topic='str', code='''
for ch in "дом":
    print(ch)
''', wrong=['дом', 'д о м', 'м\nо\nд']),
    dict(id='f8f', type='out', topic='str', code='''
count = 0
for ch in "банан":
    if ch == "а":
        count = count + 1
print(count)
''', wrong=['3', '1', '5']),
    dict(id='f8g', type='bug', topic='syntax', code='''
for i in range(3):
print(i)
'''),
    dict(id='f8h', type='bug', topic='types', code='''
n = "5"
for i in range(n):
    print(i)
'''),
    dict(id='f8i', type='errname', topic='types', code='''
for i in range(2.5):
    print(i)
''', wrong=['ValueError', 'SyntaxError', 'NameError']),
    dict(id='f8j', type='parsons', topic='body', code='''
total = 0
for i in range(1, 4):
    total = total + i
print(total)
'''),
    dict(id='f8t', type='trace', topic='body', code='''
total = 0
for x in range(2, 7, 2):
    total = total + x
print(total)
'''),
]

WRITES = [
    dict(id='w8a', level=1, need=['intInput', 'for', 'range', 'print'], starter='n = int(input())\n',
         runs=[['3'], ['5'], ['1']], solution='''
n = int(input())
for i in range(n, 0, -1):
    print(i)
print("Старт!")
''', wrong=['''
n = int(input())
for i in range(n, 0):
    print(i)
print("Старт!")
''', '''
n = int(input())
for i in range(n, 1, -1):
    print(i)
print("Старт!")
''', '''
n = int(input())
for i in range(n, 0, -1):
    print(i)
    print("Старт!")
''']),
    dict(id='w8b', level=1, need=['intInput', 'for', 'range', 'print'], starter='n = int(input())\n',
         runs=[['2'], ['7'], ['10']], solution='''
n = int(input())
for i in range(1, 6):
    print(n, "x", i, "=", n * i)
''', wrong=['''
n = int(input())
for i in range(1, 5):
    print(n, "x", i, "=", n * i)
''', '''
n = int(input())
for i in range(5):
    print(n, "x", i, "=", n * i)
''']),
    dict(id='w8c', level=2, need=['intInput', 'for', 'range', 'print', 'b8_totalZero'], ban=['sum'], starter='n = int(input())\n',
         runs=[['1'], ['4'], ['10']], solution='''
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
for i in range(1, n + 1):
    total = total + i
    print(total)
''', '''
n = int(input())
for i in range(1, n + 1):
    total = 0
    total = total + i
print(total)
''']),
    dict(id='w8d', level=2, need=['intInput', 'for', 'range', 'print'], starter='a = int(input())\nstep = int(input())\nn = int(input())\n',
         runs=[['10', '5', '4'], ['20', '0', '3'], ['5', '10', '1'], ['1', '1', '10']], solution='''
a = int(input())
step = int(input())
n = int(input())
total = 0
money = a
for week in range(n):
    total = total + money
    money = money + step
print(total)
''', wrong=['''
a = int(input())
step = int(input())
n = int(input())
total = 0
money = a
for week in range(n):
    money = money + step
    total = total + money
print(total)
''', '''
a = int(input())
step = int(input())
n = int(input())
total = 0
for week in range(1, n):
    total = total + a + step * week
print(total)
''']),
    dict(id='w8e', level=3, need=['input', 'forIn', 'if', 'print'], ban=['b8_count'], starter='word = input()\nletter = input()\n',
         runs=[['банан', 'а'], ['молоко', 'о'], ['кот', 'а']], solution='''
word = input()
letter = input()
count = 0
for ch in word:
    if ch == letter:
        count = count + 1
print(count)
''', wrong=['''
word = input()
letter = input()
count = 1
for ch in word:
    if ch == letter:
        count = count + 1
print(count)
''', '''
word = input()
letter = input()
count = 0
for ch in word:
    if ch == letter:
        count = 1
print(count)
''', '''
word = input()
letter = input()
print(word.count(letter))
''']),
    dict(id='w8f', level=3, need=['intInput', 'for', 'range', 'if', 'mod', 'print'], starter='a = int(input())\nb = int(input())\n',
         runs=[['1', '10'], ['2', '8'], ['3', '3'], ['4', '4']], solution='''
a = int(input())
b = int(input())
total = 0
for x in range(a, b + 1):
    if x % 2 == 0:
        total = total + x
print(total)
''', wrong=['''
a = int(input())
b = int(input())
total = 0
for x in range(a, b):
    if x % 2 == 0:
        total = total + x
print(total)
''', '''
a = int(input())
b = int(input())
total = 0
for x in range(a, b + 1, 2):
    total = total + x
print(total)
''']),
]
