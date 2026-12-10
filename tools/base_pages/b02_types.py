"""Б 02 «Переменные и типы»: примеры, задания игры и «Напиши сам». Собирает tools/build_base.py."""
PAGE = 'base-types'

# Свои проверки признаков (ключ -> регулярное выражение); подписи — chk_<ключ> / ban_<ключ> в STR страницы
CHECKS = {
    'floatInput': r'\bfloat\s*\(\s*input\s*\(',
    'strConv': r'\bstr\s*\(',
    'intCall': r'\bint\s*\(',
}

DEMOS = [
    dict(id='a2x', code='''
age = 13
height = 1.62
name = "Ника"
student = True
print(type(age))
print(type(height))
print(type(name))
print(type(student))
'''),
    dict(id='a2y', code='''
a = "5"
b = "5"
print(a + b)
x = int(a)
y = int(b)
print(x + y)
'''),
    dict(id='a2z', code='''
text = "12"
print(type(text))
n = int(text)
print(n * 2)
price = float("2.5")
print(price * 2)
print("Тебе " + str(n) + " лет")
'''),
]

TASKS = [
    # Повторение: Б 01 — запятая в print и порядок строк
    dict(id='r2a', type='out', topic='-', recap='base-run', code='''
print("Итого:", 2 + 3, "шт")
''', wrong=['Итого: 2 + 3 шт', 'Итого:5шт', 'Итого: 23 шт']),
    dict(id='r2b', type='bug', topic='-', recap='base-run', code='''
print("Привет")
print("Как дела?)
print("Пока")
'''),
    dict(id='a2a', type='out', topic='concat', code='''
print("3" + "4")
''', wrong=['7', '3 4', '"34"']),
    dict(id='a2b', type='out', topic='convert', code='''
print(int("3") + int("4"))
''', wrong=['34', '3 4', '"7"']),
    dict(id='a2c', type='out', topic='type', code='''
print(type(2.5))
''', wrong=["<class 'int'>", "<class 'str'>", '2.5']),
    dict(id='a2d', type='out', topic='type', code='''
x = "15"
print(type(x))
''', wrong=["<class 'int'>", "<class 'float'>", '15']),
    dict(id='a2e', type='out', topic='bool', code='''
print(5 > 3)
''', wrong=['False', '5 > 3', 'true']),
    dict(id='a2f', type='out', topic='concat', code='''
print("ха" * 3)
''', wrong=['ха3', 'ха ха ха', 'ха']),
    dict(id='a2g', type='bug', topic='convert', code='''
age = 13
text = "Возраст: " + age
print(text)
'''),
    dict(id='a2h', type='bug', topic='convert', code='''
a = int("12")
b = int("7.5")
print(a + b)
'''),
    dict(id='a2i', type='errname', topic='convert', code='''
price = "120"
total = price * 1.5
print(total)
''', wrong=['ValueError', 'NameError', 'SyntaxError']),
    dict(id='a2j', type='parsons', topic='input', code='''
text = "8"
n = int(text)
total = n * 3
print(total)
'''),
    dict(id='a2t', type='trace', topic='convert', code='''
a = "4"
b = int(a)
c = a + a
d = b + b
e = int(c) - d
print(e)
'''),
]

# level — ★ по образцу / ★★ сообразить / ★★★ сначала на бумаге; runs — наборы ввода; wrong — типичные неверные решения
WRITES = [
    dict(id='w2a', level=1, need=['intInput', 'print'], starter='a = int(input())\n',
         runs=[['5', '7'], ['10', '20'], ['3', '0']], solution='''
a = int(input())
b = int(input())
print(a + b)
''', wrong=['''
a = input()
b = input()
print(a + b)
''', '''
a = int(input())
b = int(input())
print(a, b)
''']),
    dict(id='w2b', level=1, need=['intInput', 'print'], starter='age = int(input())\n',
         runs=[['13'], ['7'], ['40']], solution='''
age = int(input())
print("Через 5 лет:", age + 5)
''', wrong=['''
age = input()
print("Через 5 лет:", age + 5)
''', '''
age = int(input())
print("Через 5 лет:", age, 5)
''', '''
age = int(input())
print("Через 5 лет:", "age + 5")
''']),
    dict(id='w2c', level=2, need=['floatInput', 'intInput', 'print'], starter='price = float(input())\n',
         runs=[['2.5', '4'], ['1.25', '3'], ['10', '2']], solution='''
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
    dict(id='w2d', level=2, need=['input', 'intInput', 'strConv', 'print'], starter='name = input()\nage = int(input())\n',
         runs=[['Ника', '13'], ['Тимур', '9'], ['Аня', '15']], solution='''
name = input()
age = int(input())
print(name + ", через год: " + str(age + 1))
''', wrong=['''
name = input()
age = int(input())
print(name + ", через год: " + age + 1)
''', '''
name = input()
age = int(input())
print(name + ", через год: " + str(age) + "1")
''', '''
name = input()
age = int(input())
print(name, ", через год:", age + 1)
''']),
    dict(id='w2e', level=3, need=['input', 'intCall', 'print'], starter='a = input()\nb = input()\n',
         runs=[['12', '34'], ['5', '5'], ['100', '1']], solution='''
a = input()
b = input()
print(a + b, int(a) + int(b))
''', wrong=['''
a = input()
b = input()
print(a + b, a + b)
''', '''
a = int(input())
b = int(input())
print(a + b, a + b)
''', '''
a = input()
b = input()
print(int(a) + int(b), a + b)
''']),
    dict(id='w2f', level=3, need=['floatInput', 'intInput', 'print'], starter='price = float(input())\ncount = int(input())\npaid = int(input())\n',
         runs=[['2.5', '4', '20'], ['1.25', '2', '5'], ['3', '3', '10']], solution='''
price = float(input())
count = int(input())
paid = int(input())
cost = price * count
print(cost, paid - cost)
''', wrong=['''
price = float(input())
count = int(input())
paid = int(input())
print(price * count, paid - price)
''', '''
price = int(input())
count = int(input())
paid = int(input())
cost = price * count
print(cost, paid - cost)
''', '''
price = float(input())
count = int(input())
paid = int(input())
cost = price * count
print(cost, cost - paid)
''']),
]
