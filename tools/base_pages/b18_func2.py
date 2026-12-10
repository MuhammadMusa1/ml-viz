"""Б 18 «Функции глубже»: примеры, задания игры и «Напиши сам». Собирает tools/build_base.py.

Значения по умолчанию, именованные аргументы, return a, b, локальные переменные, программа из нескольких функций.
"""
PAGE = 'base-func2'

# Свои проверки урока (префикс b18_); подписи chk_ / ban_ — в STR страницы
CHECKS = {
    'b18_default': r'^\s*def\s+\w+\s*\([^)]*\w\s*=\s*[^=)]',          # параметр со значением по умолчанию
    'b18_returnTwo': r'^\s+return\s+[^,\n]+,',                       # return a, b
    'b18_unpack': r'^\s*\w+\s*,\s*\w+\s*=\s*\w+\s*\(',              # a, b = функция(...)
    'b18_twoDefs': r'^def\b[\s\S]*^def\b',                           # программа из двух и больше функций
    'b18_assignCall': r'^\s*(\w+)\s*=\s*\w+\s*\(\s*\1\s*,',          # bank = add(bank, ...) — результат сохранён
    'b18_printInDef': r'^def\s[^\n]*:[ \t]*\n(?:[ \t]+[^\n]*\n|[ \t]*\n)*?[ \t]+print\s*\(',
    'b18_global': r'^\s*global\b',
}

DEMOS = [
    dict(id='d18x', code='''
def price(cost, sale=0):
    return cost - cost * sale // 100
print(price(200))
print(price(200, 10))
print(price(sale=50, cost=80))
'''),
    dict(id='d18y', code='''
def min_max(a, b, c):
    small = min(a, b, c)
    big = max(a, b, c)
    return small, big
lo, hi = min_max(7, 2, 9)
print(lo, hi, hi - lo)
'''),
    dict(id='d18z', code='''
total = 100
def add_tax(x):
    total = x + x // 10
    return total
def receipt(x):
    return "Итого: " + str(add_tax(x))
print(receipt(50))
print(total)
'''),
]

TASKS = [
    # Повторение: Б 17 (print вместо return), Б 13 (sort), Б 04 (ValueError)
    dict(id='r18a', type='out', topic='-', recap='base-func', code='''
def double(x):
    print(x * 2)

r = double(4)
print(r)
''', wrong=['8\n8', '8', 'None']),
    dict(id='r18b', type='out', topic='-', recap='base-list', code='''
nums = [4, 1, 3]
nums.sort()
print(nums[-1])
''', wrong=['3', '1', '[1, 3, 4]']),
    dict(id='r18c', type='errname', topic='-', recap='base-errors', code='''
age = int("12.5")
print(age)
''', wrong=['TypeError', 'SyntaxError', 'NameError']),
    dict(id='g18a', type='out', topic='default', code='''
def greet(name, word="Привет"):
    return word + ", " + name
print(greet("Аня"))
print(greet("Олим", "Салом"))
''', wrong=['Привет, Аня\nПривет, Олим', 'Аня, Привет\nОлим, Салом', 'Привет, Аня\nСалом']),
    dict(id='g18b', type='out', topic='named', code='''
def box(w, h):
    return w * 10 + h
print(box(h=2, w=5))
''', wrong=['25', '7', '10']),
    dict(id='g18c', type='out', topic='two', code='''
def div_mod(a, b):
    return a // b, a % b
q, r = div_mod(17, 5)
print(q, r)
''', wrong=['3.4 2', '2 3', '(3, 2)']),
    dict(id='g18d', type='out', topic='two', code='''
def div_mod(a, b):
    return a // b, a % b
print(div_mod(17, 5))
''', wrong=['3 2', '3, 2', '[3, 2]']),
    dict(id='g18e', type='out', topic='local', code='''
x = 5
def change():
    x = 10
    return x
y = change()
print(x, y)
''', wrong=['10 10', '5 5', '10 5']),
    dict(id='g18f', type='errname', topic='local', code='''
count = 0
def add():
    count = count + 1
add()
print(count)
''', wrong=['ValueError', 'TypeError', 'SyntaxError']),
    dict(id='g18g', type='out', topic='calls', code='''
def double(x):
    return x * 2
def quad(x):
    return double(double(x))
print(quad(3))
''', wrong=['6', '9', '36']),
    dict(id='g18h', type='bug', topic='default', code='''
def price(sale=0, cost):
    return cost - sale
print(price(5, 100))
'''),
    dict(id='g18i', type='bug', topic='named', code='''
def area(w, h):
    return w * h
print(area(2, 3, 4))
'''),
    dict(id='g18j', type='parsons', topic='two', code='''
def stats(a, b):
    return a + b, (a + b) / 2
s, avg = stats(4, 5)
print(s, avg)
'''),
    dict(id='g18t', type='trace', topic='two', code='''
def split_bill(total, people=2):
    return total // people, total % people
a, b = split_bill(100)
c, d = split_bill(100, 3)
e = c * 3 + d
print(a, b, e)
'''),
]

WRITES = [
    dict(id='w18a', level=1, need=['def', 'return', 'b18_default', 'intInput', 'print'], ban=['b18_printInDef'],
         starter='def price(cost, sale=0):\n    \n\ncost = int(input())\nsale = int(input())\n',
         runs=[['200', '10'], ['80', '50'], ['99', '0']], solution='''
def price(cost, sale=0):
    return cost - cost * sale // 100

cost = int(input())
sale = int(input())
print(price(cost), price(cost, sale))
''', wrong=['''
def price(cost, sale=10):
    return cost - cost * sale // 100

cost = int(input())
sale = int(input())
print(price(cost), price(cost, sale))
''', '''
def price(cost, sale=0):
    return cost * sale // 100

cost = int(input())
sale = int(input())
print(price(cost), price(cost, sale))
''']),
    dict(id='w18b', level=1, need=['def', 'b18_returnTwo', 'b18_unpack', 'intInput', 'print'], ban=['b18_printInDef'],
         starter='def time_parts(minutes):\n    \n\nm = int(input())\n',
         runs=[['135'], ['60'], ['59']], solution='''
def time_parts(minutes):
    return minutes // 60, minutes % 60

m = int(input())
h, rest = time_parts(m)
print(h, "ч", rest, "мин")
''', wrong=['''
def time_parts(minutes):
    return minutes % 60, minutes // 60

m = int(input())
h, rest = time_parts(m)
print(h, "ч", rest, "мин")
''', '''
def time_parts(minutes):
    return minutes / 60, minutes % 60

m = int(input())
h, rest = time_parts(m)
print(h, "ч", rest, "мин")
''']),
    dict(id='w18c', level=2, need=['def', 'return', 'b18_twoDefs', 'intInput', 'print'], ban=['b18_printInDef'],
         starter='def average(a, b, c):\n    \n\ndef mark(avg):\n    \n\na = int(input())\nb = int(input())\nc = int(input())\n',
         runs=[['5', '4', '5'], ['4', '4', '3'], ['3', '2', '3'], ['2', '2', '3']], solution='''
def average(a, b, c):
    return (a + b + c) / 3

def mark(avg):
    if avg >= 4.5:
        return 5
    elif avg >= 3.5:
        return 4
    elif avg >= 2.5:
        return 3
    return 2

a = int(input())
b = int(input())
c = int(input())
avg = average(a, b, c)
print(f"{avg:.2f}", mark(avg))
''', wrong=['''
def average(a, b, c):
    return (a + b + c) // 3

def mark(avg):
    if avg >= 4.5:
        return 5
    elif avg >= 3.5:
        return 4
    elif avg >= 2.5:
        return 3
    return 2

a = int(input())
b = int(input())
c = int(input())
avg = average(a, b, c)
print(f"{avg:.2f}", mark(avg))
''', '''
def average(a, b, c):
    return (a + b + c) / 3

def mark(avg):
    if avg >= 2.5:
        return 3
    elif avg >= 3.5:
        return 4
    elif avg >= 4.5:
        return 5
    return 2

a = int(input())
b = int(input())
c = int(input())
avg = average(a, b, c)
print(f"{avg:.2f}", mark(avg))
''', '''
def average(a, b, c):
    return a + b + c / 3

def mark(avg):
    if avg >= 4.5:
        return 5
    elif avg >= 3.5:
        return 4
    elif avg >= 2.5:
        return 3
    return 2

a = int(input())
b = int(input())
c = int(input())
avg = average(a, b, c)
print(f"{avg:.2f}", mark(avg))
''']),
    dict(id='w18d', level=2, need=['def', 'return', 'for', 'intInput', 'b18_assignCall', 'print'], ban=['b18_printInDef', 'b18_global'],
         starter='def add(bank, coins):\n    \n\nbank = 0\nn = int(input())\n',
         runs=[['3', '10', '20', '5'], ['1', '7'], ['2', '0', '100']], solution='''
def add(bank, coins):
    return bank + coins

bank = 0
n = int(input())
for i in range(n):
    c = int(input())
    bank = add(bank, c)
print(bank)
''', wrong=['''
def add(bank, coins):
    return bank + coins

bank = 0
n = int(input())
for i in range(n):
    c = int(input())
    bank = add(bank, c)
    print(bank)
''', '''
def add(bank, coins):
    return coins

bank = 0
n = int(input())
for i in range(n):
    c = int(input())
    bank = add(bank, c)
print(bank)
''', '''
def add(coins):
    bank = bank + coins
    return bank

bank = 0
n = int(input())
for i in range(n):
    c = int(input())
    bank = add(bank, c)
print(bank)
''']),
    dict(id='w18e', level=3, need=['def', 'return', 'b18_default', 'b18_twoDefs', 'for', 'print'], ban=['b18_printInDef'],
         starter='def average(nums):\n    \n\ndef count_good(nums, limit=4):\n    \n\nnums = []\nfor x in input().split():\n    nums.append(int(x))\n',
         runs=[['5 4 3 5'], ['2 3'], ['4 4 4'], ['5']], solution='''
def average(nums):
    s = 0
    for x in nums:
        s = s + x
    return s / len(nums)

def count_good(nums, limit=4):
    k = 0
    for x in nums:
        if x >= limit:
            k = k + 1
    return k

nums = []
for x in input().split():
    nums.append(int(x))
print(f"{average(nums):.2f}", count_good(nums), count_good(nums, 5))
''', wrong=['''
def average(nums):
    s = 0
    for x in nums:
        s = s + x
    return s / len(nums)

def count_good(nums, limit=4):
    k = 0
    for x in nums:
        if x > limit:
            k = k + 1
    return k

nums = []
for x in input().split():
    nums.append(int(x))
print(f"{average(nums):.2f}", count_good(nums), count_good(nums, 5))
''', '''
def average(nums):
    s = 0
    for x in nums:
        s = s + x
    return s / len(nums)

def count_good(nums, limit=5):
    k = 0
    for x in nums:
        if x >= limit:
            k = k + 1
    return k

nums = []
for x in input().split():
    nums.append(int(x))
print(f"{average(nums):.2f}", count_good(nums), count_good(nums, 5))
''', '''
def average(nums):
    s = 0
    for x in nums:
        s = s + x
    return s / 2

def count_good(nums, limit=4):
    k = 0
    for x in nums:
        if x >= limit:
            k = k + 1
    return k

nums = []
for x in input().split():
    nums.append(int(x))
print(f"{average(nums):.2f}", count_good(nums), count_good(nums, 5))
''']),
    dict(id='w18f', level=3, need=['def', 'return', 'b18_default', 'b18_twoDefs', 'for', 'intInput', 'print'], ban=['b18_printInDef'],
         starter='def item_cost(price, count):\n    \n\ndef apply_discount(total, percent=0):\n    \n\nn = int(input())\n',
         runs=[['2', '100 3', '50 2', '10'], ['1', '999 1', '0'], ['3', '10 1', '20 1', '30 1', '50']], solution='''
def item_cost(price, count):
    return price * count

def apply_discount(total, percent=0):
    return total - total * percent // 100

n = int(input())
total = 0
for i in range(n):
    price, count = input().split()
    total = total + item_cost(int(price), int(count))
percent = int(input())
print(total, apply_discount(total, percent))
''', wrong=['''
def item_cost(price, count):
    return price

def apply_discount(total, percent=0):
    return total - total * percent // 100

n = int(input())
total = 0
for i in range(n):
    price, count = input().split()
    total = total + item_cost(int(price), int(count))
percent = int(input())
print(total, apply_discount(total, percent))
''', '''
def item_cost(price, count):
    return price * count

def apply_discount(total, percent=0):
    return total * percent // 100

n = int(input())
total = 0
for i in range(n):
    price, count = input().split()
    total = total + item_cost(int(price), int(count))
percent = int(input())
print(total, apply_discount(total, percent))
''', '''
def item_cost(price, count):
    return price * count

def apply_discount(total, percent=0):
    return total - total * percent // 100

n = int(input())
for i in range(n):
    total = 0
    price, count = input().split()
    total = total + item_cost(int(price), int(count))
percent = int(input())
print(total, apply_discount(total, percent))
''']),
]
