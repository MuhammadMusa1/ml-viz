"""Б 11 «Вложенные циклы»: примеры, задания игры и «Напиши сам». Собирает tools/build_base.py."""
PAGE = 'base-nested'

# Свои проверки урока (ключи с префиксом b11_); подписи chk_<ключ> — в STR страницы
CHECKS = {
    'b11_end': r'\bend\s*=',          # печать без перехода на новую строку
}

DEMOS = [
    dict(id='n1x', code='''
for i in range(1, 4):
    for j in range(1, 4):
        print(i, "x", j, "=", i * j)
'''),
    dict(id='n1y', code='''
for i in range(1, 4):
    for j in range(i):
        print("*", end="")
    print()
'''),
    dict(id='n1z', code='''
count = 0
for a in range(1, 4):
    for b in range(a, 4):
        count = count + 1
        print(a, b)
print("пар:", count)
'''),
]

TASKS = [
    # Повторение прошлых уроков трека (сначала — предыдущий)
    dict(id='r11a', type='out', topic='-', recap='base-patterns', code='''
count = 0
for n in range(1, 11):
    if n % 3 == 0:
        count = count + 1
print(count)
''', wrong=['4', '10', '18']),
    dict(id='r11b', type='out', topic='-', recap='base-while', code='''
n = 0
while True:
    n = n + 2
    if n > 7:
        break
print(n)
''', wrong=['7', '6', '10']),
    dict(id='r11c', type='out', topic='-', recap='base-logic', code='''
x = 5
print(x > 3 and x < 5, x > 3 or x < 5)
''', wrong=['True True', 'True False', 'False False']),
    dict(id='n1a', type='out', topic='order', code='''
for i in range(1, 3):
    for j in range(1, 3):
        print(i * j)
''', wrong=['1\n2\n3\n4', '1\n4', '1\n2\n4']),
    dict(id='n1b', type='out', topic='count', code='''
count = 0
for i in range(3):
    for j in range(4):
        count = count + 1
print(count)
''', wrong=['7', '4', '3']),
    dict(id='n1c', type='out', topic='newline', code='''
for i in range(2):
    for j in range(3):
        print("*", end="")
    print()
''', wrong=['******', '**\n**\n**', '*\n*\n*\n*\n*\n*']),
    dict(id='n1d', type='out', topic='range', code='''
for i in range(1, 4):
    for j in range(i):
        print(i, end="")
    print()
''', wrong=['123', '1\n2\n3', '111\n222\n333']),
    dict(id='n1e', type='out', topic='vars', code='''
n = 0
for i in range(2):
    for i in range(3):
        n = n + 1
print(n, i)
''', wrong=['6 1', '3 2', '4 2']),
    dict(id='n1f', type='bug', topic='syntax', code='''
for i in range(3):
    for j in range(3):
    print(i, j)
'''),
    dict(id='n1g', type='bug', topic='syntax', code='''
for i in range(1, 4):
    for j in range(1, 4)
        print(i * j)
'''),
    dict(id='n1h', type='errname', topic='range', code='''
for i in range(3):
    for j in range("3"):
        print(i, j)
''', wrong=['ValueError', 'NameError', 'SyntaxError']),
    dict(id='n1i', type='parsons', topic='newline', code='''
for i in range(1, 4):
    for j in range(1, 4):
        print(i * j, end=" ")
    print()
'''),
    dict(id='n1t', type='trace', topic='range', code='''
for i in range(1, 3):
    for j in range(3 - i):
        print(i, j)
'''),
]

WRITES = [
    dict(id='w11a', level=1, need=['intInput', 'nestedFor', 'b11_end', 'print'], starter='h = int(input())\nw = int(input())\n',
         runs=[['2', '3'], ['3', '1'], ['1', '4']], solution='''
h = int(input())
w = int(input())
for i in range(h):
    for j in range(w):
        print("*", end="")
    print()
''', wrong=['''
h = int(input())
w = int(input())
for i in range(w):
    for j in range(h):
        print("*", end="")
    print()
''', '''
h = int(input())
w = int(input())
for i in range(h):
    for j in range(w):
        print("*", end="")
        print()
''']),
    dict(id='w11b', level=1, need=['intInput', 'nestedFor', 'print'], starter='rows = int(input())\nseats = int(input())\n',
         runs=[['2', '3'], ['3', '1'], ['1', '2']], solution='''
rows = int(input())
seats = int(input())
for r in range(1, rows + 1):
    for s in range(1, seats + 1):
        print(r, s)
''', wrong=['''
rows = int(input())
seats = int(input())
for r in range(rows):
    for s in range(seats):
        print(r, s)
''', '''
rows = int(input())
seats = int(input())
for s in range(1, seats + 1):
    for r in range(1, rows + 1):
        print(r, s)
''', '''
rows = int(input())
seats = int(input())
for r in range(1, rows):
    for s in range(1, seats):
        print(r, s)
''']),
    dict(id='w11c', level=2, need=['intInput', 'nestedFor', 'b11_end', 'print'], starter='n = int(input())\n',
         runs=[['3'], ['2'], ['4']], solution='''
n = int(input())
for i in range(1, n + 1):
    for j in range(1, n + 1):
        print(i * j, end=" ")
    print()
''', wrong=['''
n = int(input())
for i in range(1, n + 1):
    for j in range(1, n + 1):
        print(i * j, end=" ")
        print()
''', '''
n = int(input())
for i in range(n):
    for j in range(n):
        print(i * j, end=" ")
    print()
''', '''
n = int(input())
for i in range(1, n + 1):
    for j in range(1, n + 1):
        print(i + j, end=" ")
    print()
''']),
    dict(id='w11d', level=2, need=['intInput', 'nestedFor', 'b11_end', 'print'], starter='n = int(input())\n',
         runs=[['3'], ['1'], ['4']], solution='''
n = int(input())
for i in range(1, n + 1):
    for j in range(i):
        print("*", end="")
    print()
''', wrong=['''
n = int(input())
for i in range(n):
    for j in range(i):
        print("*", end="")
    print()
''', '''
n = int(input())
for i in range(1, n + 1):
    for j in range(n):
        print("*", end="")
    print()
''']),
    dict(id='w11e', level=3, need=['intInput', 'nestedFor', 'if', 'print'], starter='n = int(input())\ns = int(input())\n',
         runs=[['6', '7'], ['5', '4'], ['3', '10'], ['4', '8']], solution='''
n = int(input())
s = int(input())
count = 0
for a in range(1, n + 1):
    for b in range(a, n + 1):
        if a + b == s:
            print(a, b)
            count = count + 1
print("пар:", count)
''', wrong=['''
n = int(input())
s = int(input())
count = 0
for a in range(1, n + 1):
    for b in range(1, n + 1):
        if a + b == s:
            print(a, b)
            count = count + 1
print("пар:", count)
''', '''
n = int(input())
s = int(input())
count = 0
for a in range(1, n + 1):
    for b in range(a + 1, n + 1):
        if a + b == s:
            print(a, b)
            count = count + 1
print("пар:", count)
''', '''
n = int(input())
s = int(input())
count = 0
for a in range(1, n + 1):
    for b in range(a, n + 1):
        if a + b == s:
            print(a, b)
            count = count + 1
        print("пар:", count)
''']),
    dict(id='w11f', level=3, need=['intInput', 'nestedFor', 'if', 'print'], starter='m = int(input())\n',
         runs=[['15'], ['16'], ['7'], ['30']], solution='''
m = int(input())
count = 0
for a in range(m // 3 + 1):
    for b in range(m // 5 + 1):
        if 3 * a + 5 * b == m:
            print(a, b)
            count = count + 1
print("вариантов:", count)
''', wrong=['''
m = int(input())
count = 0
for a in range(m // 3):
    for b in range(m // 5):
        if 3 * a + 5 * b == m:
            print(a, b)
            count = count + 1
print("вариантов:", count)
''', '''
m = int(input())
count = 0
for a in range(1, m // 3 + 1):
    for b in range(1, m // 5 + 1):
        if 3 * a + 5 * b == m:
            print(a, b)
            count = count + 1
print("вариантов:", count)
''']),
]
