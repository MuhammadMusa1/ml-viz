"""Б 10 «Шаблоны циклов»: примеры, задания игры и «Напиши сам». Собирает tools/build_base.py."""
PAGE = 'base-patterns'

# Свои проверки урока (префикс b10_); подписи chk_ / ban_ — в STR страницы
CHECKS = {
    'b10_maxCall': r'\b(max|min)\s*\(',                              # максимум — своим циклом, без готовых max / min
    'b10_swap': r'^\s*(\w+)\s*,\s*(\w+)\s*=\s*\2\s*,\s*\1\s*(#.*)?$',   # обмен: a, b = b, a
}

DEMOS = [
    dict(id='a10x', code='''
total = 0
count = 0
for ch in "4705":
    x = int(ch)
    total = total + x
    if x > 0:
        count = count + 1
print("сумма", total, "не нулей", count)
'''),
    dict(id='a10y', code='''
best = -1
pos = 0
k = 0
for ch in "3829":
    k = k + 1
    x = int(ch)
    if x > best:
        best = x
        pos = k
print("максимум", best, "на месте", pos)
'''),
    dict(id='a10z', code='''
found = False
for ch in "2468":
    if int(ch) % 2 == 1:
        found = True
print("есть нечётная?", found)
a = 3
b = 7
a, b = b, a
print(a, b)
'''),
]

TASKS = [
    # Повторение прошлых уроков трека (сначала — предыдущий)
    dict(id='r10a', type='out', topic='-', recap='base-while', code='''
n = 10
while n > 0:
    n = n - 3
print(n)
''', wrong=['1', '0', '-3']),
    dict(id='r10b', type='bug', topic='-', recap='base-for', code='''
total = 0
for i in range(3)
    total = total + i
print(total)
'''),
    dict(id='r10c', type='out', topic='-', recap='base-arith', code='''
print(17 // 5, 17 % 5)
''', wrong=['3.4 2', '2 3', '3 0.4']),
    dict(id='a10a', type='out', topic='sum', code='''
total = 0
for i in range(1, 4):
    total = total + i
print(total)
''', wrong=['3', '1\n3\n6', '0']),
    dict(id='a10b', type='out', topic='sum', code='''
for i in range(1, 4):
    total = 0
    total = total + i
print(total)
''', wrong=['6', '0', '1']),
    dict(id='a10c', type='out', topic='count', code='''
count = 0
for ch in "3948":
    if int(ch) > 5:
        count = count + 1
print(count)
''', wrong=['1', '3', '17']),
    dict(id='a10d', type='out', topic='max', code='''
best = 0
for x in range(-5, -1):
    if x > best:
        best = x
print(best)
''', wrong=['-2', '-5', '-1']),
    dict(id='a10e', type='out', topic='flag', code='''
for ch in "157":
    found = False
    if ch == "5":
        found = True
print(found)
''', wrong=['True', '5', 'None']),
    dict(id='a10f', type='out', topic='swap', code='''
a = 1
b = 2
a = b
b = a
print(a, b)
''', wrong=['2 1', '1 2', '1 1']),
    dict(id='a10g', type='bug', topic='sum', code='''
for ch in "123":
    x = int(ch)
    total = total + x
print(total)
'''),
    dict(id='a10h', type='errname', topic='count', code='''
count = 0
for ch in "12a":
    count = count + int(ch)
print(count)
''', wrong=['TypeError', 'NameError', 'SyntaxError']),
    dict(id='a10i', type='parsons', topic='count', code='''
count = 0
for n in range(1, 7):
    if n % 2 == 0:
        count = count + 1
print(count)
'''),
    dict(id='a10t', type='trace', topic='sum', code='''
total = 0
for ch in "352":
    x = int(ch)
    total = total + x
print(total)
'''),
]

WRITES = [
    dict(id='w10a', level=1, need=['intInput', 'for', 'range', 'print'], ban=['sum', 'totalInLoop'], starter='n = int(input())\ntotal = 0\n',
         runs=[['3', '4', '5', '6'], ['1', '10'], ['4', '-2', '3', '0', '7']], solution='''
n = int(input())
total = 0
for i in range(n):
    x = int(input())
    total = total + x
print(total)
''', wrong=['''
n = int(input())
total = 0
for i in range(n):
    x = int(input())
    total = total + x
    print(total)
''', '''
n = int(input())
total = 0
for i in range(n):
    x = int(input())
    total = x
print(total)
''', '''
n = int(input())
total = 0
for i in range(n - 1):
    x = int(input())
    total = total + x
print(total)
''']),
    dict(id='w10b', level=1, need=['intInput', 'if', 'b10_swap', 'print'], ban=['b10_maxCall'], starter='a = int(input())\nb = int(input())\n',
         runs=[['9', '4'], ['2', '6'], ['5', '5']], solution='''
a = int(input())
b = int(input())
if a > b:
    a, b = b, a
print(a, b)
''', wrong=['''
a = int(input())
b = int(input())
a, b = b, a
print(a, b)
''', '''
a = int(input())
b = int(input())
if a > b:
    a = b
    b = a
print(a, b)
''']),
    dict(id='w10c', level=2, need=['intInput', 'for', 'range', 'if', 'print'], ban=['b10_maxCall'], starter='n = int(input())\n',
         runs=[['4', '-3', '-1', '-7', '-2'], ['3', '5', '9', '9'], ['1', '0'], ['5', '2', '8', '1', '8', '3']], solution='''
n = int(input())
best = int(input())
pos = 1
for k in range(2, n + 1):
    x = int(input())
    if x > best:
        best = x
        pos = k
print(best, pos)
''', wrong=['''
n = int(input())
best = 0
pos = 0
for k in range(1, n + 1):
    x = int(input())
    if x > best:
        best = x
        pos = k
print(best, pos)
''', '''
n = int(input())
best = int(input())
pos = 1
for k in range(2, n + 1):
    x = int(input())
    if x >= best:
        best = x
        pos = k
print(best, pos)
''', '''
n = int(input())
best = int(input())
pos = 1
for k in range(2, n + 1):
    x = int(input())
    if x > best:
        best = x
    pos = k
print(best, pos)
''']),
    dict(id='w10d', level=2, need=['intInput', 'for', 'range', 'if', 'print'], ban=['b10_maxCall'], starter='n = int(input())\n',
         runs=[['3', '50', '20', '80'], ['1', '7'], ['4', '-5', '10', '-20', '3'], ['3', '-5', '-2', '-9']], solution='''
n = int(input())
x = int(input())
high = x
low = x
for i in range(n - 1):
    x = int(input())
    if x > high:
        high = x
    if x < low:
        low = x
print(high - low)
''', wrong=['''
n = int(input())
high = 0
low = 0
for i in range(n):
    x = int(input())
    if x > high:
        high = x
    if x < low:
        low = x
print(high - low)
''', '''
n = int(input())
high = 0
low = 1000
for i in range(n):
    x = int(input())
    if x > high:
        high = x
    if x < low:
        low = x
print(high - low)
''', '''
n = int(input())
x = int(input())
high = x
low = x
for i in range(n - 1):
    x = int(input())
    if x > high:
        high = x
    elif x < high:
        low = x
print(high - low)
''']),
    dict(id='w10e', level=3, need=['intInput', 'for', 'range', 'if', 'print'], starter='n = int(input())\n',
         runs=[['4', '300', '1500', '200', '2000'], ['3', '100', '200', '300'], ['2', '1001', '5'], ['3', '1000', '999', '1200']], solution='''
n = int(input())
first = 0
for k in range(1, n + 1):
    price = int(input())
    if price > 1000 and first == 0:
        first = k
if first == 0:
    print("нет")
else:
    print(first)
''', wrong=['''
n = int(input())
first = 0
for k in range(1, n + 1):
    price = int(input())
    if price > 1000:
        first = k
if first == 0:
    print("нет")
else:
    print(first)
''', '''
n = int(input())
first = 0
for k in range(1, n + 1):
    price = int(input())
    if price >= 1000 and first == 0:
        first = k
if first == 0:
    print("нет")
else:
    print(first)
''', '''
n = int(input())
for k in range(1, n + 1):
    first = 0
    price = int(input())
    if price > 1000 and first == 0:
        first = k
if first == 0:
    print("нет")
else:
    print(first)
''']),
    dict(id='w10f', level=3, need=['intInput', 'for', 'range', 'if', 'mod', 'print'], starter='n = int(input())\n',
         runs=[['5', '3', '8', '10', '7', '2'], ['2', '1', '3'], ['3', '4', '4', '5']], solution='''
n = int(input())
count = 0
for i in range(n):
    x = int(input())
    if x % 2 == 0:
        print(x)
        count = count + 1
print("чётных:", count)
''', wrong=['''
n = int(input())
count = 0
for i in range(n):
    x = int(input())
    if x % 2 == 0:
        print(x)
        count = count + 1
    print("чётных:", count)
''', '''
n = int(input())
count = 0
for i in range(n):
    x = int(input())
    if x % 2 == 0:
        print(x)
        count = count + x
print("чётных:", count)
''', '''
n = int(input())
count = 0
for i in range(n):
    x = int(input())
    if x % 2 == 1:
        print(x)
        count = count + 1
print("чётных:", count)
''']),
]
