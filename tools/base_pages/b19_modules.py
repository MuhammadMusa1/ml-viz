"""Б 19 «Модули»: примеры, задания игры и «Напиши сам». Собирает tools/build_base.py.

random — только с random.seed(...): одинаковое зерно даёт одинаковые числа на любом компьютере, поэтому вывод можно сверить.
Свой модуль (shop.py, school.py) лежит в поле files задачи: сборщик кладёт его рядом с программой при каждом запуске,
ученик видит его текст в условии w_<id> и создаёт такой же файл у себя. Игра свой модуль импортировать не может.
"""
PAGE = 'base-modules'

# Свои проверки урока (префикс b19_); подписи chk_ / ban_ — в STR страницы
CHECKS = {
    'b19_importMath': r'^\s*(import\s+math\b|from\s+math\s+import\b)',
    'b19_sqrt': r'\bsqrt\s*\(',
    'b19_ceil': r'\bceil\s*\(',
    'b19_importRandom': r'^\s*import\s+random\b',
    'b19_seed': r'\brandom\.seed\s*\(',
    'b19_importShop': r'^\s*(import\s+shop\b|from\s+shop\s+import\b)',
    'b19_importSchool': r'^\s*(import\s+school\b|from\s+school\s+import\b)',
    'b19_noDict': r'\{\s*"',                      # прайс-лист не переписывать в программу — он в модуле
    'b19_noDef': r'^\s*def\b',                    # функцию mark не писать заново — она в модуле
    'b19_fmt': r'\{[^{}\n]*:\.2f\}',
}

DEMOS = [
    dict(id='m19x', code='''
import math
area = 49
side = math.sqrt(area)
buses = math.ceil(23 / 10)
print(side, buses, math.floor(7.8))
print(round(math.pi, 2))
'''),
    dict(id='m19y', code='''
import random
random.seed(7)
dice = random.randint(1, 6)
fruit = random.choice(["яблоко", "груша", "слива"])
print(dice, fruit)
random.seed(7)
print(random.randint(1, 6))
'''),
    dict(id='m19z', code='''
from math import pi
import math as m
r = 3
area = pi * r ** 2
print(round(area, 1))
print(m.sqrt(49))
'''),
]

TASKS = [
    # Повторение: Б 18 (значение по умолчанию), Б 15 (get), Б 06 (and)
    dict(id='r19a', type='out', topic='-', recap='base-func2', code='''
def greet(name, text="Привет"):
    return text + ", " + name

print(greet("Али", "Салом"))
''', wrong=['Привет, Али', 'Али, Салом', 'Салом Али']),
    dict(id='r19b', type='out', topic='-', recap='base-dict', code='''
d = {"a": 1}
d["a"] += 1
d["b"] = d.get("b", 0) + 1
print(d)
''', wrong=["{'a': 1, 'b': 1}", "{'a': 2, 'b': 0}", "{'a': 2}"]),
    dict(id='r19c', type='out', topic='-', recap='base-logic', code='''
x = 7
print(x > 5 and x % 2 == 0)
''', wrong=['True', '7', '1']),
    dict(id='m19a', type='out', topic='math', code='''
import math
print(math.sqrt(25), math.floor(3.9))
''', wrong=['5 3', '5.0 4', '5 4']),
    dict(id='m19b', type='out', topic='math', code='''
import math
people = 23
seats = 5
print(math.ceil(people / seats))
''', wrong=['4', '4.6', '5.0']),
    dict(id='m19c', type='out', topic='random', code='''
import random
random.seed(3)
a = random.randint(1, 100)
random.seed(3)
b = random.randint(1, 100)
print(a == b)
''', wrong=['False', 'None', 'каждый раз по-разному']),
    dict(id='m19d', type='errname', topic='errors', code='''
import maht
print(maht.sqrt(4))
''', wrong=['NameError', 'SyntaxError', 'AttributeError']),
    dict(id='m19e', type='errname', topic='errors', code='''
import math
print(math.squareroot(16))
''', wrong=['NameError', 'ModuleNotFoundError', 'TypeError']),
    dict(id='m19f', type='bug', topic='import', code='''
from math import sqrt
side = sqrt(16)
area = pi * side
print(area)
'''),
    dict(id='m19g', type='out', topic='import', code='''
import math as m
print(m.floor(-2.5))
''', wrong=['-2', '-2.5', '2']),
    dict(id='m19h', type='out', topic='import', code='''
from math import pi
print(round(pi, 3))
''', wrong=['3.14', '3.141', 'pi']),
    dict(id='m19i', type='parsons', topic='random', code='''
import random
random.seed(5)
dice = random.randint(1, 6)
print("Выпало:", dice)
'''),
    dict(id='m19t', type='trace', topic='math', code='''
import math
a = 10
b = math.sqrt(a + 6)
c = math.ceil(a / 4)
print(b + c)
'''),
]

SHOP = '''PRICES = {"хлеб": 5, "молоко": 12, "сыр": 40}


def price(name):
    return PRICES.get(name, 0)
'''

SCHOOL = '''def mark(score):
    if score >= 85:
        return 5
    if score >= 70:
        return 4
    if score >= 50:
        return 3
    return 2
'''

WRITES = [
    dict(id='w19a', level=1, need=['b19_importMath', 'intInput', 'b19_sqrt', 'print'], starter='area = int(input())\n',
         runs=[['49'], ['2'], ['100']], solution='''
import math
area = int(input())
print(math.sqrt(area))
''', wrong=['''
area = int(input())
print(area ** 2)
''', '''
import math
area = int(input())
print(area / 2)
''']),
    dict(id='w19b', level=1, need=['b19_importMath', 'intInput', 'b19_ceil', 'print'], starter='people = int(input())\nseats = int(input())\n',
         runs=[['23', '5'], ['20', '5'], ['1', '40']], solution='''
import math
people = int(input())
seats = int(input())
print(math.ceil(people / seats))
''', wrong=['''
import math
people = int(input())
seats = int(input())
print(people // seats)
''', '''
import math
people = int(input())
seats = int(input())
print(people // seats + 1)
''', '''
import math
people = int(input())
seats = int(input())
print(round(people / seats))
''']),
    dict(id='w19c', level=2, files={'shop.py': SHOP}, need=['b19_importShop', 'intInput', 'if', 'print'], ban=['b19_noDict'],
         starter='import shop\nname = input()\ncount = int(input())\n',
         runs=[['хлеб', '3'], ['сыр', '2'], ['чай', '1']], solution='''
import shop
name = input()
count = int(input())
p = shop.price(name)
if p == 0:
    print("нет в продаже")
else:
    print(p * count)
''', wrong=['''
import shop
name = input()
count = int(input())
print(shop.price(name) * count)
''', '''
import shop
name = input()
count = input()
p = shop.price(name)
if p == 0:
    print("нет в продаже")
else:
    print(p * count)
''']),
    dict(id='w19d', level=2, need=['b19_importRandom', 'b19_seed', 'random', 'for', 'print'], starter='import random\nseed = int(input())\nn = int(input())\n',
         runs=[['1', '3'], ['42', '4'], ['7', '2']], solution='''
import random
seed = int(input())
n = int(input())
random.seed(seed)
total = 0
for i in range(n):
    dice = random.randint(1, 6)
    print(dice)
    total = total + dice
print("сумма", total)
''', wrong=['''
import random
seed = int(input())
n = int(input())
total = 0
for i in range(n):
    random.seed(seed)
    dice = random.randint(1, 6)
    print(dice)
    total = total + dice
print("сумма", total)
''', '''
import random
seed = int(input())
n = int(input())
random.seed(seed)
total = 0
for i in range(n):
    dice = random.randint(1, 7)
    print(dice)
    total = total + dice
print("сумма", total)
''', '''
import random
seed = int(input())
n = int(input())
random.seed(seed)
total = 0
for i in range(n):
    dice = random.randint(1, 6)
    print(dice)
total = total + dice
print("сумма", total)
''']),
    dict(id='w19e', level=3, need=['b19_importMath', 'def', 'return', 'b19_ceil', 'intInput', 'print'],
         starter='import math\n\n\ndef cans(area, per_can):\n    ...\n\n\n',
         runs=[['5', '4', '3', '10'], ['3', '3', '2', '12'], ['6', '5', '3', '11']], solution='''
import math


def cans(area, per_can):
    return math.ceil(area / per_can)


length = int(input())
width = int(input())
height = int(input())
per_can = int(input())
area = 2 * (length + width) * height
print("стены:", area)
print("банок:", cans(area, per_can))
''', wrong=['''
import math


def cans(area, per_can):
    return round(area / per_can)


length = int(input())
width = int(input())
height = int(input())
per_can = int(input())
area = 2 * (length + width) * height
print("стены:", area)
print("банок:", cans(area, per_can))
''', '''
import math


def cans(area, per_can):
    return math.ceil(area / per_can)


length = int(input())
width = int(input())
height = int(input())
per_can = int(input())
area = (length + width) * height
print("стены:", area)
print("банок:", cans(area, per_can))
''', '''
import math


def cans(area, per_can):
    return math.floor(area / per_can)


length = int(input())
width = int(input())
height = int(input())
per_can = int(input())
area = 2 * (length + width) * height
print("стены:", area)
print("банок:", cans(area, per_can))
''']),
    dict(id='w19f', level=3, files={'school.py': SCHOOL}, need=['b19_importSchool', 'intInput', 'for', 'b19_fmt', 'print'], ban=['b19_noDef'],
         starter='import school\nn = int(input())\n',
         runs=[['3', '90', '72', '40'], ['2', '50', '85'], ['4', '69', '70', '84', '100']], solution='''
import school
n = int(input())
total = 0
for i in range(n):
    m = school.mark(int(input()))
    print(m)
    total = total + m
print(f"средняя оценка: {total / n:.2f}")
''', wrong=['''
import school
n = int(input())
total = 0
for i in range(n):
    score = int(input())
    print(school.mark(score))
    total = total + score
print(f"средняя оценка: {total / n:.2f}")
''', '''
import school
n = int(input())
total = 0
for i in range(n):
    m = school.mark(int(input()))
    print(m)
    total = total + m
print(f"средняя оценка: {total // n:.2f}")
''', '''
import school
n = int(input())
total = 0
for i in range(n):
    m = school.mark(int(input()))
    print(m)
    total = total + m
print(f"средняя оценка: {total / n:.1f}")
''']),
]
