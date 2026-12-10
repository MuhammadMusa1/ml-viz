"""Б 07 «Как решать задачу»: примеры, задания игры и «Напиши сам». Собирает tools/build_base.py."""
PAGE = 'base-solve'

# Свои проверки: делить «/» там, где нужны целые часы, нельзя. Подписи — в STR страницы
CHECKS = {
    'b7_slash': r'(?<![/])/(?![/])',          # одна черта — деление с дробью
}

DEMOS = [
    dict(id='s7x', code='''
students = 50
seats = 20
buses = students // seats
if students % seats > 0:
    buses = buses + 1
print("автобусов:", buses)
'''),
    dict(id='s7y', code='''
total = 135
h = total // 60
m = total % 60
print(h, "ч", m, "мин")
'''),
    dict(id='s7z', code='''
a = 120
b = 150
c = 130
total = a + b + c
if total <= 400:
    print("поедем")
else:
    print("перегруз", total - 400)
'''),
]

TASKS = [
    # Повторение: Б 06 — and; Б 05 — два отдельных if; Б 03 — цифра десятков
    dict(id='r7a', type='out', topic='-', recap='base-logic', code='''
age = 15
print(age > 12 and age < 14)
''', wrong=['True', '15', 'true']),
    dict(id='r7b', type='out', topic='-', recap='base-if', code='''
x = 15
if x > 10:
    print("A")
if x > 5:
    print("B")
else:
    print("C")
''', wrong=['A', 'A\nC', 'B']),
    dict(id='r7c', type='out', topic='-', recap='base-arith', code='''
n = 472
print(n // 10 % 10)
''', wrong=['2', '47', '4']),
    dict(id='s7a', type='out', topic='edge', code='''
students = 40
seats = 20
buses = students // seats
if students % seats > 0:
    buses = buses + 1
print(buses)
''', wrong=['3', '2.0', '1']),
    dict(id='s7b', type='out', topic='edge', code='''
students = 40
seats = 20
buses = students // seats + 1
print(buses)
''', wrong=['2', '2.0', '1']),
    dict(id='s7c', type='out', topic='steps', code='''
total = 125
print(total // 60, total % 60)
''', wrong=['2 05', '2.08', '5 2']),
    dict(id='s7d', type='out', topic='edge', code='''
total = 150 + 150 + 100
if total < 400:
    print("поедем")
else:
    print("перегруз")
''', wrong=['поедем', 'поедем\nперегруз', 'перегруз 0']),
    dict(id='s7e', type='out', topic='steps', code='''
students = 41
seats = 20
print((students + seats - 1) // seats)
''', wrong=['2', '3.05', '2.05']),
    dict(id='s7f', type='bug', topic='types', code='''
text = "250"
count = 3
total = text * count + 10
print(total)
'''),
    dict(id='s7g', type='bug', topic='edge', code='''
total = 0
count = 0
average = total / count
print(average)
'''),
    dict(id='s7h', type='errname', topic='types', code='''
price = 20
print("Итого: " + price * 5)
''', wrong=['ValueError', 'SyntaxError', 'NameError']),
    dict(id='s7i', type='parsons', topic='steps', code='''
price = 250
count = 4
total = price * count
if total >= 1000:
    total = total - 100
print(total)
'''),
    dict(id='s7t', type='trace', topic='steps', code='''
total = 165
h = total // 60
m = total % 60
if m >= 30:
    h = h + 1
print(h)
'''),
]

WRITES = [
    dict(id='w7a', level=1, need=['intInput', 'floordiv', 'mod', 'print'], ban=['b7_slash'], starter='minutes = int(input())\n',
         runs=[['135'], ['60'], ['59']], solution='''
minutes = int(input())
h = minutes // 60
m = minutes % 60
print(h, "ч", m, "мин")
''', wrong=['''
minutes = int(input())
h = minutes / 60
m = minutes % 60
print(h, "ч", m, "мин")
''', '''
minutes = int(input())
h = minutes % 60
m = minutes // 60
print(h, "ч", m, "мин")
''']),
    dict(id='w7b', level=1, need=['intInput', 'round', 'print'], starter='a = int(input())\nb = int(input())\nc = int(input())\n',
         runs=[['5', '4', '4'], ['5', '5', '5'], ['3', '4', '4']], solution='''
a = int(input())
b = int(input())
c = int(input())
print(round((a + b + c) / 3, 1))
''', wrong=['''
a = int(input())
b = int(input())
c = int(input())
print(round(a + b + c / 3, 1))
''', '''
a = int(input())
b = int(input())
c = int(input())
print(round((a + b + c) / 3))
''']),
    dict(id='w7c', level=2, need=['intInput', 'print'], starter='students = int(input())\nseats = int(input())\n',
         runs=[['40', '20'], ['41', '20'], ['5', '20'], ['100', '30']], solution='''
students = int(input())
seats = int(input())
buses = students // seats
if students % seats > 0:
    buses = buses + 1
print(buses)
''', wrong=['''
students = int(input())
seats = int(input())
print(students // seats + 1)
''', '''
students = int(input())
seats = int(input())
print(students // seats)
''', '''
students = int(input())
seats = int(input())
print(round(students / seats))
''']),
    dict(id='w7d', level=2, need=['intInput', 'if', 'else', 'print'], starter='a = int(input())\nb = int(input())\nc = int(input())\n',
         runs=[['120', '150', '130'], ['150', '150', '101'], ['50', '60', '70']], solution='''
a = int(input())
b = int(input())
c = int(input())
total = a + b + c
if total <= 400:
    print(total, "поедем")
else:
    print(total, "перегруз", total - 400)
''', wrong=['''
a = int(input())
b = int(input())
c = int(input())
total = a + b + c
if total < 400:
    print(total, "поедем")
else:
    print(total, "перегруз", total - 400)
''', '''
a = int(input())
b = int(input())
c = int(input())
total = a + b + c
if total <= 400:
    print(total, "поедем")
else:
    print(total, "перегруз", 400 - total)
''']),
    dict(id='w7e', level=3, need=['intInput', 'floordiv', 'mod', 'print'], starter='h = int(input())\nm = int(input())\nd = int(input())\n',
         runs=[['9', '50', '45'], ['8', '0', '45'], ['23', '30', '45'], ['11', '15', '165']], solution='''
h = int(input())
m = int(input())
d = int(input())
total = h * 60 + m + d
print(total // 60 % 24, total % 60)
''', wrong=['''
h = int(input())
m = int(input())
d = int(input())
total = h * 60 + m + d
print(total // 60, total % 60)
''', '''
h = int(input())
m = int(input())
d = int(input())
print(h + d // 60, m + d % 60)
''']),
    dict(id='w7f', level=3, need=['intInput', 'if', 'else', 'print'], starter='m = int(input())\n',
         runs=[['60'], ['120'], ['121'], ['200']], solution='''
m = int(input())
if m <= 60:
    cost = 0
else:
    extra = m - 60
    hours = extra // 60
    if extra % 60 > 0:
        hours = hours + 1
    cost = hours * 20
print(cost)
''', wrong=['''
m = int(input())
if m <= 60:
    cost = 0
else:
    cost = (m - 60) // 60 * 20
print(cost)
''', '''
m = int(input())
if m <= 60:
    cost = 0
else:
    cost = ((m - 60) // 60 + 1) * 20
print(cost)
''', '''
m = int(input())
hours = m // 60
if m % 60 > 0:
    hours = hours + 1
cost = hours * 20
print(cost)
''']),
]
