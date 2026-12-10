"""Б 09 «while, break, continue»: примеры, задания игры и «Напиши сам». Собирает tools/build_base.py."""
PAGE = 'base-while'

# Свои проверки урока (префикс b9_); подписи chk_ / ban_ — в STR страницы
CHECKS = {
    'b9_noFor': r'^\s*for\b',                      # урок про while: обратный отсчёт — без for
    'b9_noStr': r'\b(str|len)\s*\(',               # цифры числа — арифметикой, а не через текст
}

DEMOS = [
    dict(id='a9x', code='''
money = 0
week = 0
while money < 100:
    money = money + 30
    week = week + 1
print("недель:", week, "денег:", money)
'''),
    dict(id='a9y', code='''
n = 50
while True:
    if n % 7 == 0:
        break
    n = n + 1
print("первое кратное 7:", n)
'''),
    dict(id='a9z', code='''
import random
random.seed(4)
dice = 0
throws = 0
while dice != 6:
    dice = random.randint(1, 6)
    throws = throws + 1
print("шестёрка на броске", throws)
'''),
]

TASKS = [
    # Повторение прошлых уроков трека (сначала — предыдущий)
    dict(id='r9a', type='out', topic='-', recap='base-for', code='''
total = 0
for i in range(1, 5):
    total = total + i
print(total)
''', wrong=['15', '6', '4']),
    dict(id='r9b', type='out', topic='-', recap='base-if', code='''
t = 30
if t > 10:
    print("тепло")
elif t > 25:
    print("жарко")
else:
    print("холодно")
''', wrong=['жарко', 'тепло\nжарко', 'холодно']),
    dict(id='r9c', type='errname', topic='-', recap='base-types', code='''
print("Лет: " + 15)
''', wrong=['ValueError', 'NameError', 'SyntaxError']),
    dict(id='a9a', type='out', topic='cond', code='''
n = 1
while n < 10:
    n = n * 2
print(n)
''', wrong=['8', '10', '2\n4\n8\n16']),
    dict(id='a9b', type='out', topic='cond', code='''
count = 0
n = 10
while n > 0:
    n = n - 3
    count = count + 1
print(count, n)
''', wrong=['3 1', '4 1', '3 -2']),
    dict(id='a9c', type='out', topic='never', code='''
n = 10
while n < 5:
    n = n + 1
print(n)
''', wrong=['5', '11', '4']),
    dict(id='a9d', type='out', topic='break', code='''
n = 1
while n < 100:
    if n > 20:
        break
    n = n * 3
print(n)
''', wrong=['81', '20', '9']),
    dict(id='a9e', type='out', topic='continue', code='''
n = 0
while n < 6:
    n = n + 1
    if n % 2 == 0:
        continue
    print(n)
''', wrong=['2\n4\n6', '1\n3', '1\n2\n3\n4\n5\n6']),
    dict(id='a9f', type='bug', topic='syntax', code='''
n = 3
while n > 0
    print(n)
    n = n - 1
'''),
    dict(id='a9g', type='bug', topic='break', code='''
n = 3
if n > 2:
    break
print(n)
'''),
    dict(id='a9h', type='errname', topic='random', code='''
dice = random.randint(1, 6)
print(dice)
''', wrong=['ImportError', 'ValueError', 'TypeError']),
    dict(id='a9i', type='parsons', topic='cond', code='''
n = 3
while n > 0:
    print(n)
    n = n - 1
print("Старт!")
'''),
    dict(id='a9t', type='trace', topic='cond', code='''
money = 50
week = 0
while money < 200:
    money = money * 2
    week = week + 1
print(week, money)
'''),
]

WRITES = [
    dict(id='w9a', level=1, need=['intInput', 'while', 'print'], ban=['b9_noFor'], starter='n = int(input())\n',
         runs=[['3'], ['1'], ['5']], solution='''
n = int(input())
while n > 0:
    print(n)
    n = n - 1
print("Старт!")
''', wrong=['''
n = int(input())
while n > 1:
    print(n)
    n = n - 1
print("Старт!")
''', '''
n = int(input())
while n > 0:
    n = n - 1
    print(n)
print("Старт!")
''', '''
n = int(input())
while n >= 0:
    print(n)
    n = n - 1
print("Старт!")
''']),
    dict(id='w9b', level=1, need=['intInput', 'while', 'print'], starter='goal = int(input())\nweekly = int(input())\n',
         runs=[['100', '30'], ['90', '30'], ['10', '50'], ['50', '7']], solution='''
goal = int(input())
weekly = int(input())
money = 0
weeks = 0
while money < goal:
    money = money + weekly
    weeks = weeks + 1
print(weeks)
''', wrong=['''
goal = int(input())
weekly = int(input())
money = 0
weeks = 0
while money <= goal:
    money = money + weekly
    weeks = weeks + 1
print(weeks)
''', '''
goal = int(input())
weekly = int(input())
print(goal // weekly)
''', '''
goal = int(input())
weekly = int(input())
money = 0
weeks = 0
while money < goal:
    money = money + weekly
    weeks = weeks + 1
    print(weeks)
''']),
    dict(id='w9c', level=2, need=['intInput', 'while', 'print'], starter='total = 0\n',
         runs=[['5', '3', '0'], ['0'], ['10', '-4', '7', '0']], solution='''
total = 0
while True:
    x = int(input())
    if x == 0:
        break
    total = total + x
print(total)
''', wrong=['''
total = 0
x = int(input())
while x != 0:
    x = int(input())
    total = total + x
print(total)
''', '''
total = 0
while True:
    x = int(input())
    if x == 0:
        break
    total = total + x
    print(total)
''', '''
total = 0
while True:
    x = int(input())
    total = 0
    if x == 0:
        break
    total = total + x
print(total)
''']),
    dict(id='w9d', level=2, need=['intInput', 'while', 'print'], starter='',
         runs=[['1111', '1234'], ['1234'], ['0', '5', '9', '1234']], solution='''
tries = 0
pin = 0
while pin != 1234:
    pin = int(input())
    tries = tries + 1
print("попыток:", tries)
''', wrong=['''
tries = 0
pin = int(input())
while pin != 1234:
    pin = int(input())
    tries = tries + 1
print("попыток:", tries)
''', '''
tries = 1
pin = 0
while pin != 1234:
    pin = int(input())
    tries = tries + 1
print("попыток:", tries)
''']),
    dict(id='w9e', level=3, need=['intInput', 'while', 'break', 'print'], starter='',
         runs=[['1234'], ['5', '1234'], ['1', '2', '3'], ['1', '2', '1234']], solution='''
tries = 0
ok = False
while tries < 3:
    pin = int(input())
    tries = tries + 1
    if pin == 1234:
        ok = True
        break
if ok:
    print("вход с попытки", tries)
else:
    print("карта заблокирована")
''', wrong=['''
tries = 0
ok = False
while tries <= 3:
    pin = int(input())
    tries = tries + 1
    if pin == 1234:
        ok = True
        break
if ok:
    print("вход с попытки", tries)
else:
    print("карта заблокирована")
''', '''
tries = 0
while tries < 3:
    pin = int(input())
    tries = tries + 1
    if pin == 1234:
        print("вход с попытки", tries)
        break
print("карта заблокирована")
''', '''
tries = 0
ok = False
while tries < 3:
    pin = int(input())
    tries = tries + 1
    ok = False
    if pin == 1234:
        ok = True
if ok:
    print("вход с попытки", tries)
else:
    print("карта заблокирована")
''']),
    dict(id='w9f', level=3, need=['intInput', 'while', 'mod', 'floordiv', 'print'], ban=['b9_noStr'], starter='n = int(input())\n',
         runs=[['5'], ['907'], ['123456'], ['10']], solution='''
n = int(input())
count = 0
total = 0
while n > 0:
    total = total + n % 10
    count = count + 1
    n = n // 10
print(count, total)
''', wrong=['''
n = int(input())
count = 0
total = 0
while n > 9:
    total = total + n % 10
    count = count + 1
    n = n // 10
print(count, total)
''', '''
n = int(input())
count = 0
total = 0
while n > 0:
    total = total + n % 10
    count = count + 1
    n = n / 10
print(count, total)
''', '''
n = int(input())
count = 0
total = 0
while n > 0:
    total = total + n // 10
    count = count + 1
    n = n % 10
print(count, total)
''']),
]
