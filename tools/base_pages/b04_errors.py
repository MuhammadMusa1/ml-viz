"""Б 04 «Как читать ошибки»: примеры, задания игры и «Напиши сам» (почини программу). Собирает tools/build_base.py."""
PAGE = 'base-errors'

# Свои проверки признаков; подписи chk_<ключ> — в STR страницы
CHECKS = {
    'floatInput': r'\bfloat\s*\(\s*input\s*\(',   # дробная цена: float(input()), а не int(input())
}

DEMOS = [
    dict(id='a4x', code='''
age = "14"
print(age * 2)
age = int(age)
print(age * 2)
'''),
    dict(id='a4y', code='''
a = 4
b = 5
wrong = a + b / 2
right = (a + b) / 2
print(wrong, right)
'''),
    dict(id='a4z', code='''
total = 0
price = 35
total = total + price
print("после хлеба:", total)
price = 12
total = total + price * 2
print("после молока:", total)
'''),
]

TASKS = [
    # Повторение: Б 03 — минуты в часы; Б 02 — текст и число; Б 01 — несколько print
    dict(id='r4a', type='out', topic='-', recap='base-arith', code='''
m = 135
print(m // 60, "ч", m % 60, "мин")
''', wrong=['2.25 ч 15 мин', '2 ч 25 мин', '15 ч 2 мин']),
    dict(id='r4b', type='out', topic='-', recap='base-types', code='''
x = "3"
print(x * 3, int(x) * 3)
''', wrong=['9 9', '333 333', '3 3 3 9']),
    dict(id='r4c', type='out', topic='-', recap='base-run', code='''
print("раз")
print("два", "три")
''', wrong=['раз два три', 'раз\nдватри', 'раздватри']),
    dict(id='a4a', type='errname', topic='syntax', code='''
print("Привет"
''', wrong=['NameError', 'TypeError', 'IndentationError']),
    dict(id='a4b', type='errname', topic='name', code='''
city = "Душанбе"
print(City)
''', wrong=['SyntaxError', 'TypeError', 'ValueError']),
    dict(id='a4c', type='errname', topic='type', code='''
age = 14
print("Мне " + age + " лет")
''', wrong=['ValueError', 'NameError', 'SyntaxError']),
    dict(id='a4d', type='errname', topic='value', code='''
price = int("12.5")
print(price)
''', wrong=['TypeError', 'SyntaxError', 'ZeroDivisionError']),
    dict(id='a4e', type='errname', topic='indent', code='''
price = 50
  count = 3
print(price * count)
''', wrong=['SyntaxError', 'NameError', 'TypeError']),
    dict(id='a4f', type='errname', topic='index', code='''
days = ["пн", "вт", "ср"]
print(days[3])
''', wrong=['KeyError', 'ValueError', 'NameError']),
    dict(id='a4g', type='errname', topic='key', code='''
prices = {"хлеб": 5, "молоко": 12}
print(prices["сыр"])
''', wrong=['IndexError', 'NameError', 'ValueError']),
    dict(id='a4h', type='bug', topic='zero', code='''
total = 300
people = 6
people = people - 6
print(total // people)
'''),
    dict(id='a4i', type='bug', topic='type', code='''
mark1 = 5
mark2 = 4
mark3 = "5"
total = mark1 + mark2 + mark3
print(total)
'''),
    dict(id='a4j', type='out', topic='silent', code='''
a = "5"
b = "3"
print(a + b)
''', wrong=['8', '5 3', 'TypeError']),
    dict(id='a4t', type='trace', topic='silent', code='''
a = "7"
b = int(a)
c = a * 2
b = b * 2
print(b, c)
'''),
]

# «Почини программу»: starter — сломанный код, ученик исправляет; первое неверное решение — сам starter
WRITES = [
    dict(id='w4a', level=1, need=['intInput', 'print'],
         starter='a = int(input())\nb = int(input())\nprint("Сумма:" a + b)\n',
         runs=[['3', '4'], ['10', '5'], ['0', '0']], solution='''
a = int(input())
b = int(input())
print("Сумма:", a + b)
''', wrong=['''
a = int(input())
b = int(input())
print("Сумма:" a + b)
''', '''
a = int(input())
b = int(input())
print("Сумма:", a, b)
''']),
    dict(id='w4b', level=1, need=['intInput', 'print'],
         starter='price = int(input())\ncount = int(input())\ntotal = price * Count\nprint(total)\n',
         runs=[['12', '3'], ['5', '10'], ['100', '1']], solution='''
price = int(input())
count = int(input())
total = price * count
print(total)
''', wrong=['''
price = int(input())
count = int(input())
total = price * Count
print(total)
''', '''
price = int(input())
count = int(input())
total = price + count
print(total)
''']),
    dict(id='w4c', level=2, need=['intInput', 'print'],
         starter='age = input()\nprint("Через год тебе будет", age + 1)\n',
         runs=[['14'], ['9'], ['16']], solution='''
age = int(input())
print("Через год тебе будет", age + 1)
''', wrong=['''
age = input()
print("Через год тебе будет", age + 1)
''', '''
age = int(input())
print("Через год тебе будет", age)
''']),
    dict(id='w4d', level=2, need=['floatInput', 'intInput', 'print'],
         starter='price = int(input())\ncount = int(input())\nprint(price * count)\n',
         runs=[['12.5', '2'], ['3', '4'], ['0.5', '5']], solution='''
price = float(input())
count = int(input())
print(price * count)
''', wrong=['''
price = int(input())
count = int(input())
print(price * count)
''', '''
price = float(input())
count = int(input())
print(price + count)
''']),
    dict(id='w4e', level=3, need=['intInput', 'round', 'print'],
         starter='a = int(input())\nb = int(input())\nc = int(input())\nprint(round(a + b + c / 3, 2))\n',
         runs=[['5', '4', '3'], ['5', '5', '5'], ['3', '4', '4']], solution='''
a = int(input())
b = int(input())
c = int(input())
print(round((a + b + c) / 3, 2))
''', wrong=['''
a = int(input())
b = int(input())
c = int(input())
print(round(a + b + c / 3, 2))
''', '''
a = int(input())
b = int(input())
c = int(input())
print(round((a + b + c) // 3, 2))
''']),
    dict(id='w4f', level=3, need=['intInput', 'round', 'print'],
         starter='total = int(input())\npeople = int(input())\npayers = people - 1\neach = total / payer\nprint("Каждый платит" round(each, 2))\n',
         runs=[['300', '4'], ['1000', '5'], ['90', '2']], solution='''
total = int(input())
people = int(input())
payers = people - 1
each = total / payers
print("Каждый платит", round(each, 2))
''', wrong=['''
total = int(input())
people = int(input())
payers = people - 1
each = total / payer
print("Каждый платит", round(each, 2))
''', '''
total = int(input())
people = int(input())
payers = people - 1
each = total / people
print("Каждый платит", round(each, 2))
''']),
]
