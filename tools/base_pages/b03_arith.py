"""Б 03 «Арифметика»: примеры, задания игры и «Напиши сам». Собирает tools/build_base.py."""
PAGE = 'base-arith'

# Свои проверки признаков (ключ -> регулярное выражение); подпись — chk_<ключ> / ban_<ключ> в UI pytasks.js или в STR страницы
CHECKS = {
    'floordiv': r'//', 'mod': r'%', 'round': r'\bround\s*\(',
    'strDigits': r'\bstr\s*\(',          # цифры числа — арифметикой, а не через текст
}

DEMOS = [
    dict(id='a3x', code='''
a = 17
b = 5
print(a / b)
print(a // b)
print(a % b)
print(b * (a // b) + a % b)
'''),
    dict(id='a3y', code='''
minutes = 135
hours = minutes // 60
rest = minutes % 60
print(hours, "ч", rest, "мин")
'''),
    dict(id='a3z', code='''
n = 472
last = n % 10
n = n // 10
middle = n % 10
first = n // 10
print(first, middle, last)
print(first + middle + last)
'''),
]

TASKS = [
    # Повторение: Б 02 — текст * число; Б 01 — имя без кавычек, запятая в print
    dict(id='r3a', type='out', topic='-', recap='base-types', code='''
a = "5"
b = 2
print(a * b)
''', wrong=['10', '5 5', '52']),
    dict(id='r3b', type='bug', topic='-', recap='base-run', code='''
print("Сумма:", 2 + 3)
print(Сумма)
'''),
    dict(id='r3c', type='out', topic='-', recap='base-run', code='''
print("2 + 2 =", 2 + 2)
''', wrong=['4 = 4', '2 + 2 = 2 + 2', '2 + 2 =4']),
    dict(id='a3a', type='out', topic='floordiv', code='''
print(17 // 5, 17 % 5)
''', wrong=['3.4 2', '3 0.4', '2 3']),
    dict(id='a3b', type='out', topic='div', code='''
print(10 / 2)
''', wrong=['5', '5,0', '2']),
    dict(id='a3c', type='out', topic='order', code='''
print(2 + 3 * 4)
''', wrong=['20', '24', '9']),
    dict(id='a3d', type='out', topic='pow', code='''
x = 2 ** 3
print(x)
''', wrong=['6', '9', '23']),
    dict(id='a3e', type='out', topic='round', code='''
print(round(7 / 3, 2))
''', wrong=['2.3', '2.333', '2']),
    dict(id='a3f', type='bug', topic='err', code='''
apples = 10
kids = 0
each = apples // kids
print(each)
'''),
    dict(id='a3g', type='bug', topic='err', code='''
price = 120
count = 3
total = price * count
print("Итого:", total
'''),
    dict(id='a3h', type='parsons', topic='floordiv', code='''
minutes = 200
hours = minutes // 60
rest = minutes % 60
print(hours, rest)
'''),
    dict(id='a3t', type='trace', topic='mod', code='''
a = 23
b = a // 5
c = a % 5
a = b * 5 + c
print(a, b, c)
'''),
]

# level — ★ по образцу / ★★ сообразить / ★★★ сначала на бумаге; runs — наборы входных чисел; wrong — типичные неверные решения
WRITES = [
    dict(id='w3a', level=1, need=['intInput', 'floordiv', 'mod', 'print'], starter='pieces = int(input())\npeople = int(input())\n',
         runs=[['8', '3'], ['12', '4'], ['7', '10']], solution='''
pieces = int(input())
people = int(input())
print(pieces // people, pieces % people)
''', wrong=['''
pieces = int(input())
people = int(input())
print(pieces / people, pieces % people)
''', '''
pieces = int(input())
people = int(input())
print(pieces % people, pieces // people)
''']),
    dict(id='w3b', level=1, need=['intInput', 'print'], starter='a = int(input())\nb = int(input())\n',
         runs=[['3', '4'], ['5', '5'], ['10', '1']], solution='''
a = int(input())
b = int(input())
print(a * b, 2 * (a + b))
''', wrong=['''
a = int(input())
b = int(input())
print(a * b, 2 * a + b)
''', '''
a = int(input())
b = int(input())
print(a * b, a + b)
''']),
    dict(id='w3c', level=2, need=['intInput', 'mod', 'print'], starter='n = int(input())\n',
         runs=[['2024'], ['77'], ['5']], solution='''
n = int(input())
print(n % 10, n % 2)
''', wrong=['''
n = int(input())
print(n // 10, n % 2)
''', '''
n = int(input())
print(n % 10, n // 2)
''']),
    dict(id='w3d', level=2, need=['intInput', 'round', 'print'], starter='price = int(input())\npercent = int(input())\n',
         runs=[['1000', '15'], ['250', '10'], ['99', '50']], solution='''
price = int(input())
percent = int(input())
print(round(price * (100 - percent) / 100, 2))
''', wrong=['''
price = int(input())
percent = int(input())
print(round(price - percent, 2))
''', '''
price = int(input())
percent = int(input())
print(round(price * percent / 100, 2))
''']),
    dict(id='w3e', level=3, need=['intInput', 'floordiv', 'mod', 'print'], ban=['strDigits'], starter='n = int(input())\n',
         runs=[['472'], ['100'], ['999']], solution='''
n = int(input())
a = n // 100
b = n // 10 % 10
c = n % 10
print(a + b + c)
''', wrong=['''
n = int(input())
print(n // 100 + n // 10 + n % 10)
''', '''
n = int(input())
print(n % 100 + n % 10)
''']),
    dict(id='w3f', level=3, need=['intInput', 'floordiv', 'mod', 'print'], starter='s = int(input())\n',
         runs=[['380'], ['90'], ['1000'], ['170']], solution='''
s = int(input())
n100 = s // 100
s = s % 100
n50 = s // 50
s = s % 50
n10 = s // 10
print(n100, n50, n10)
''', wrong=['''
s = int(input())
print(s // 100, s // 50, s // 10)
''', '''
s = int(input())
print(s // 100, s % 100 // 50, s % 100 // 10)
''']),
]
