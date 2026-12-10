"""Б 17 «Функции»: примеры, задания игры и «Напиши сам». Собирает tools/build_base.py.

Главная ловушка урока — print вместо return: функция печатает, а её результат — None.
"""
PAGE = 'base-func'

# Свои проверки урока (префикс b17_); подписи chk_ / ban_ — в STR страницы
CHECKS = {
    # print в теле функции, объявленной с начала строки (тело — строки с отступом сразу после def)
    'b17_printInDef': r'^def\s[^\n]*:[ \t]*\n(?:[ \t]+[^\n]*\n|[ \t]*\n)*?[ \t]+print\s*\(',
    'b17_max': r'\bmax\s*\(',
    'b17_lower': r'\.lower\s*\(\s*\)',
}

DEMOS = [
    dict(id='d17x', code='''
def hello(name):
    print("Привет,", name)
hello("Аня")
hello("Олим")
'''),
    dict(id='d17y', code='''
def sale(price):
    return price - price // 10
a = sale(200)
b = sale(50)
print(a, b, a + b)
'''),
    dict(id='d17z', code='''
def double_print(x):
    print(x * 2)
def double_return(x):
    return x * 2
a = double_print(5)
b = double_return(5)
print(a, b)
'''),
]

TASKS = [
    # Повторение: Б 16 (словарь со списками), Б 12 (срез), Б 10 (копилка внутри цикла)
    dict(id='r17a', type='out', topic='-', recap='base-nested-data', code='''
marks = {"Али": [5, 4], "Зара": [3]}
print(len(marks["Али"]) + len(marks))
''', wrong=['3', '5', '6']),
    dict(id='r17b', type='out', topic='-', recap='base-str', code='''
s = "Python"
print(s[1:4])
''', wrong=['Pyt', 'ytho', 'Pyth']),
    dict(id='r17c', type='out', topic='-', recap='base-patterns', code='''
total = 0
for x in range(1, 4):
    total = 0
    total += x
print(total)
''', wrong=['6', '0', '1']),
    dict(id='f17a', type='out', topic='return', code='''
def square(n):
    return n * n
print(square(3) + square(4))
''', wrong=['9 16', '7', '49']),
    dict(id='f17b', type='out', topic='none', code='''
def add(a, b):
    print(a + b)
x = add(2, 3)
print(x)
''', wrong=['5\n5', 'None', '5']),
    dict(id='f17c', type='out', topic='def', code='''
def greet():
    print("Привет")
print("Пока")
''', wrong=['Привет\nПока', 'Пока\nПривет', 'Привет']),
    dict(id='f17d', type='out', topic='return', code='''
def check(age):
    if age >= 14:
        return "можно"
    return "нельзя"
print(check(15), check(12))
''', wrong=['можно можно', 'можно\nнельзя', 'нельзя можно']),
    dict(id='f17e', type='out', topic='return', code='''
def total(price, count):
    return price * count
s = total(5, 3)
s = s + total(10, 2)
print(s)
''', wrong=['15', '20', '50']),
    dict(id='f17f', type='errname', topic='def', code='''
print(area(3, 4))
def area(w, h):
    return w * h
''', wrong=['SyntaxError', 'TypeError', 'ValueError']),
    dict(id='f17g', type='bug', topic='args', code='''
def tax(price, percent):
    return price * percent // 100
print(tax(200))
'''),
    dict(id='f17h', type='bug', topic='def', code='''
def half(x):
return x / 2
print(half(8))
'''),
    dict(id='f17i', type='out', topic='return', code='''
def stars(n):
    return "*" * n
for i in range(1, 4):
    print(stars(i))
''', wrong=['***\n**\n*', '*\n**', '***']),
    dict(id='f17j', type='parsons', topic='def', code='''
def average(a, b):
    return (a + b) / 2
x = average(4, 5)
print(x)
'''),
    dict(id='f17t', type='trace', topic='return', code='''
def sale(p):
    return p - p // 10
a = 300
b = sale(a)
a = sale(b)
c = sale(50) + b
print(a, b, c)
'''),
]

WRITES = [
    dict(id='w17a', level=1, need=['def', 'return', 'intInput', 'print'], ban=['b17_printInDef'],
         starter='def perimeter(a, b):\n    \n\na = int(input())\nb = int(input())\n',
         runs=[['3', '4'], ['10', '2'], ['1', '1']], solution='''
def perimeter(a, b):
    return 2 * (a + b)

a = int(input())
b = int(input())
print(perimeter(a, b))
''', wrong=['''
def perimeter(a, b):
    return a + b

a = int(input())
b = int(input())
print(perimeter(a, b))
''', '''
def perimeter(a, b):
    return 2 * a + b

a = int(input())
b = int(input())
print(perimeter(a, b))
''', '''
def perimeter(a, b):
    print(2 * (a + b))

a = int(input())
b = int(input())
print(perimeter(a, b))
''']),
    dict(id='w17b', level=1, need=['def', 'return', 'intInput', 'print'], ban=['b17_printInDef'],
         starter='def parity(n):\n    \n\nn = int(input())\n',
         runs=[['4'], ['7'], ['0']], solution='''
def parity(n):
    if n % 2 == 0:
        return "чётное"
    return "нечётное"

n = int(input())
print(n, parity(n))
''', wrong=['''
def parity(n):
    if n % 2 == 1:
        return "чётное"
    return "нечётное"

n = int(input())
print(n, parity(n))
''', '''
def parity(n):
    if n % 2:
        return "чётное"
    return "нечётное"

n = int(input())
print(n, parity(n))
''', '''
def parity(n):
    if n % 2 == 0:
        return "чётное"

n = int(input())
print(n, parity(n))
''']),
    dict(id='w17c', level=2, need=['def', 'return', 'intInput', 'for', 'print'], ban=['b17_printInDef'],
         starter='def grade(score):\n    \n\nn = int(input())\n',
         runs=[['3', '95', '70', '49'], ['1', '50'], ['4', '89', '90', '69', '100']], solution='''
def grade(score):
    if score >= 90:
        return 5
    elif score >= 70:
        return 4
    elif score >= 50:
        return 3
    return 2

n = int(input())
for i in range(n):
    s = int(input())
    print(grade(s))
''', wrong=['''
def grade(score):
    if score >= 50:
        return 3
    elif score >= 70:
        return 4
    elif score >= 90:
        return 5
    return 2

n = int(input())
for i in range(n):
    s = int(input())
    print(grade(s))
''', '''
def grade(score):
    if score > 90:
        return 5
    elif score > 70:
        return 4
    elif score > 50:
        return 3
    return 2

n = int(input())
for i in range(n):
    s = int(input())
    print(grade(s))
''', '''
def grade(score):
    if score >= 90:
        return 5
    elif score >= 70:
        return 4
    elif score >= 50:
        return 3
    return 2

n = int(input())
for i in range(n):
    s = int(input())
print(grade(s))
''']),
    dict(id='w17d', level=2, need=['def', 'return', 'for', 'b17_lower', 'print'], ban=['b17_printInDef'],
         starter='def vowels(word):\n    \n\nword = input()\n',
         runs=[['молоко'], ['Аня'], ['стриж']], solution='''
def vowels(word):
    count = 0
    for ch in word.lower():
        if ch in "аеёиоуыэюя":
            count = count + 1
    return count

word = input()
print(word, vowels(word))
''', wrong=['''
def vowels(word):
    count = 0
    for ch in word:
        if ch in "аеёиоуыэюя":
            count = count + 1
    return count

word = input()
print(word, vowels(word))
''', '''
def vowels(word):
    count = 0
    for ch in word.lower():
        if ch in "аеиоу":
            count = count + 1
    return count

word = input()
print(word, vowels(word))
''', '''
def vowels(word):
    count = 0
    for ch in word.lower():
        if ch in "аеёиоуыэюя":
            count = count + 1
        return count

word = input()
print(word, vowels(word))
''']),
    dict(id='w17e', level=3, need=['def', 'return', 'for', 'print'], ban=['b17_printInDef', 'b17_max'],
         starter='def biggest(nums):\n    \n\nnums = []\nfor x in input().split():\n    nums.append(int(x))\n',
         runs=[['3 9 2'], ['-5 -2 -8'], ['7']], solution='''
def biggest(nums):
    best = nums[0]
    for x in nums:
        if x > best:
            best = x
    return best

nums = []
for x in input().split():
    nums.append(int(x))
print(biggest(nums))
''', wrong=['''
def biggest(nums):
    best = 0
    for x in nums:
        if x > best:
            best = x
    return best

nums = []
for x in input().split():
    nums.append(int(x))
print(biggest(nums))
''', '''
def biggest(nums):
    best = nums[0]
    for x in nums:
        if x > best:
            best = x
        return best

nums = []
for x in input().split():
    nums.append(int(x))
print(biggest(nums))
''', '''
def biggest(nums):
    best = nums[0]
    for x in nums:
        if x < best:
            best = x
    return best

nums = []
for x in input().split():
    nums.append(int(x))
print(biggest(nums))
''']),
    dict(id='w17f', level=3, need=['def', 'return', 'for', 'print'], ban=['b17_printInDef'],
         starter='def total(prices):\n    \n\ndef delivery(s):\n    \n\nprices = []\nfor x in input().split():\n    prices.append(int(x))\n',
         runs=[['100 200'], ['250 250'], ['600'], ['10 20 30']], solution='''
def total(prices):
    s = 0
    for p in prices:
        s = s + p
    return s

def delivery(s):
    if s >= 500:
        return 0
    return 50

prices = []
for x in input().split():
    prices.append(int(x))
t = total(prices)
d = delivery(t)
print(t, d, t + d)
''', wrong=['''
def total(prices):
    s = 0
    for p in prices:
        s = s + p
    return s

def delivery(s):
    if s > 500:
        return 0
    return 50

prices = []
for x in input().split():
    prices.append(int(x))
t = total(prices)
d = delivery(t)
print(t, d, t + d)
''', '''
def total(prices):
    s = 0
    for p in prices:
        s = p
    return s

def delivery(s):
    if s >= 500:
        return 0
    return 50

prices = []
for x in input().split():
    prices.append(int(x))
t = total(prices)
d = delivery(t)
print(t, d, t + d)
''', '''
def total(prices):
    s = 0
    for p in prices:
        s = s + p
    return s

def delivery(s):
    if s >= 500:
        return 0
    return 50

prices = []
for x in input().split():
    prices.append(int(x))
t = total(prices)
d = delivery(prices[0])
print(t, d, t + d)
''']),
]
