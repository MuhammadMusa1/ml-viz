"""Б 06 «Логика: and, or, not»: примеры, задания игры и «Напиши сам». Собирает tools/build_base.py."""
PAGE = 'base-logic'

# Свои проверки признаков; подписи chk_<ключ> / ban_<ключ> — в STR страницы (и у проекта «Билет в кино»)
CHECKS = {
    'logAnd': r'\band\b', 'logOr': r'\bor\b',
    'chainCmp': r'\w\s*<=?\s*\w+\s*<=?\s*\w',          # двойное сравнение 0 <= s <= 100
    'orBare': r'\bor\s+(\d+|"[^"\n]*"|\'[^\'\n]*\')\s*:',   # ловушка из игры: day == 6 or 7: — всегда истина
}

DEMOS = [
    dict(id='l6x', code='''
age = 14
has_ticket = True
print(age >= 12 and has_ticket)
print(age >= 16 or has_ticket)
print(not has_ticket)
'''),
    dict(id='l6y', code='''
score = 73
if 0 <= score <= 100:
    if score >= 50:
        print("Сдал")
    else:
        print("Не сдал")
else:
    print("Нет такой оценки")
'''),
    dict(id='l6z', code='''
day = 3
print(day == 6 or day == 7)
print(day == 6 or 7)
if day == 6 or 7:
    print("Выходной?")
'''),
]

TASKS = [
    # Повторение: Б 05 — elif проверяет по порядку; Б 03 — скобки и порядок действий; Б 04 — деление на ноль
    dict(id='r6a', type='out', topic='-', recap='base-if', code='''
t = 25
if t > 30:
    print("жарко")
elif t > 20:
    print("тепло")
elif t > 10:
    print("прохладно")
else:
    print("холодно")
''', wrong=['тепло\nпрохладно', 'прохладно', 'холодно']),
    dict(id='r6b', type='out', topic='-', recap='base-arith', code='''
print(2 + 3 * 4, (2 + 3) * 4)
''', wrong=['20 20', '14 14', '20 14']),
    dict(id='r6c', type='errname', topic='-', recap='base-errors', code='''
total = 100
people = 0
print(total / people)
''', wrong=['ValueError', 'TypeError', 'NameError']),
    dict(id='l6a', type='out', topic='andor', code='''
print(5 > 3 and 2 > 4, not 5 > 3)
''', wrong=['True False', 'False True', 'True True']),
    dict(id='l6b', type='out', topic='chain', code='''
t = 25
print(18 <= t <= 24)
''', wrong=['True', '24', 't']),
    dict(id='l6c', type='out', topic='trap', code='''
color = "синий"
if color == "красный" or "зелёный":
    print("стоп")
else:
    print("иди")
''', wrong=['иди', 'стоп иди', 'зелёный']),
    dict(id='l6d', type='out', topic='andvsor', code='''
age = 70
if age < 7 and age > 65:
    print("бесплатно")
else:
    print("платно")
''', wrong=['бесплатно', 'бесплатно платно', '70']),
    dict(id='l6e', type='out', topic='nested', code='''
money = 300
age = 15
if money >= 250:
    if age >= 16:
        print("фильм 16+")
    else:
        print("мультфильм")
else:
    print("домой")
''', wrong=['фильм 16+', 'домой', 'мультфильм домой']),
    dict(id='l6f', type='bug', topic='err', code='''
age = 14
if age >= 12 and <= 18:
    print("подросток")
'''),
    dict(id='l6g', type='errname', topic='err', code='''
rain = True
if rain and not umbrella:
    print("Промокнешь")
''', wrong=['SyntaxError', 'TypeError', 'ValueError']),
    dict(id='l6h', type='parsons', topic='andor', code='''
age = 15
student = True
if age < 18 or student:
    print("скидка")
else:
    print("полная цена")
'''),
    dict(id='l6t', type='trace', topic='andor', code='''
age = 14
ticket = True
ok = age >= 12 and ticket
vip = not ok
both = ok or vip
print(ok, vip, both)
'''),
]

# level — ★ по образцу / ★★ сообразить / ★★★ сначала на бумаге; runs — наборы входных чисел; wrong — типичные неверные решения
WRITES = [
    dict(id='w6a', level=1, need=['intInput', 'if', 'logAnd', 'print'], starter='price = int(input())\nday = int(input())\n',
         runs=[['200', '3'], ['200', '6'], ['50', '2'], ['100', '5']], solution='''
price = int(input())
day = int(input())
if price >= 100 and day <= 5:
    price = price - price // 10
print(price)
''', wrong=['''
price = int(input())
day = int(input())
if price >= 100 or day <= 5:
    price = price - price // 10
print(price)
''', '''
price = int(input())
day = int(input())
if price > 100 and day <= 5:
    price = price - price // 10
print(price)
''']),
    dict(id='w6b', level=1, need=['intInput', 'if', 'logOr', 'print'], ban=['orBare'], starter='hour = int(input())\nkm = int(input())\n',
         runs=[['23', '10'], ['12', '10'], ['22', '3'], ['6', '7']], solution='''
hour = int(input())
km = int(input())
if hour < 6 or hour >= 22:
    rate = 8
else:
    rate = 5
print(km * rate)
''', wrong=['''
hour = int(input())
km = int(input())
if hour < 6 and hour >= 22:
    rate = 8
else:
    rate = 5
print(km * rate)
''', '''
hour = int(input())
km = int(input())
if hour <= 6 or hour > 22:
    rate = 8
else:
    rate = 5
print(km * rate)
''', '''
hour = int(input())
km = int(input())
if hour < 6 or 22:
    rate = 8
else:
    rate = 5
print(km * rate)
''']),
    dict(id='w6c', level=2, need=['intInput', 'chainCmp', 'if', 'elif', 'else', 'print'], starter='s = int(input())\n',
         runs=[['120'], ['90'], ['70'], ['49']], solution='''
s = int(input())
if not 0 <= s <= 100:
    print("ошибка")
elif s >= 85:
    print(5)
elif s >= 70:
    print(4)
elif s >= 50:
    print(3)
else:
    print(2)
''', wrong=['''
s = int(input())
if s >= 85:
    print(5)
elif s >= 70:
    print(4)
elif s >= 50:
    print(3)
elif 0 <= s <= 100:
    print(2)
else:
    print("ошибка")
''', '''
s = int(input())
if not 0 <= s <= 100:
    print("ошибка")
elif s >= 85:
    print(5)
elif s > 70:
    print(4)
elif s >= 50:
    print(3)
else:
    print(2)
''']),
    dict(id='w6d', level=2, need=['intInput', 'if', 'else', 'print'], starter='order = int(input())\nkm = int(input())\n',
         runs=[['500', '10'], ['300', '3'], ['300', '8'], ['499', '5']], solution='''
order = int(input())
km = int(input())
if order >= 500:
    delivery = 0
else:
    if km <= 5:
        delivery = 20
    else:
        delivery = 20 + 3 * (km - 5)
print(order + delivery)
''', wrong=['''
order = int(input())
km = int(input())
if order > 500:
    delivery = 0
else:
    if km <= 5:
        delivery = 20
    else:
        delivery = 20 + 3 * (km - 5)
print(order + delivery)
''', '''
order = int(input())
km = int(input())
if order >= 500:
    delivery = 0
else:
    if km <= 5:
        delivery = 20
    else:
        delivery = 20 + 3 * km
print(order + delivery)
''']),
    dict(id='w6e', level=3, need=['intInput', 'logAnd', 'if', 'elif', 'else', 'print'], starter='a = int(input())\nb = int(input())\nc = int(input())\n',
         runs=[['3', '3', '3'], ['5', '8', '5'], ['3', '4', '5'], ['10', '1', '2']], solution='''
a = int(input())
b = int(input())
c = int(input())
if not (a + b > c and a + c > b and b + c > a):
    print("не треугольник")
elif a == b and b == c:
    print("равносторонний")
elif a == b or b == c or a == c:
    print("равнобедренный")
else:
    print("разносторонний")
''', wrong=['''
a = int(input())
b = int(input())
c = int(input())
if not (a + b > c and a + c > b and b + c > a):
    print("не треугольник")
elif a == b and b == c:
    print("равносторонний")
elif a == b:
    print("равнобедренный")
else:
    print("разносторонний")
''', '''
a = int(input())
b = int(input())
c = int(input())
if not (a + b > c):
    print("не треугольник")
elif a == b and b == c:
    print("равносторонний")
elif a == b or b == c or a == c:
    print("равнобедренный")
else:
    print("разносторонний")
''', '''
a = int(input())
b = int(input())
c = int(input())
if a + b > c or a + c > b or b + c > a:
    if a == b and b == c:
        print("равносторонний")
    elif a == b or b == c or a == c:
        print("равнобедренный")
    else:
        print("разносторонний")
else:
    print("не треугольник")
''']),
    dict(id='w6f', level=3, need=['intInput', 'mod', 'logAnd', 'logOr', 'print'], starter='year = int(input())\n',
         runs=[['2024'], ['2023'], ['1900'], ['2000']], solution='''
year = int(input())
if year % 4 == 0 and year % 100 != 0 or year % 400 == 0:
    days = 366
else:
    days = 365
print(year, days)
''', wrong=['''
year = int(input())
if year % 4 == 0 or year % 100 != 0 and year % 400 == 0:
    days = 366
else:
    days = 365
print(year, days)
''', '''
year = int(input())
if year % 4 == 0 and year % 100 != 0 or year % 4 == 0:
    days = 366
else:
    days = 365
print(year, days)
''', '''
year = int(input())
if year % 4 == 0 and year % 100 != 0 and year % 400 == 0:
    days = 366
else:
    days = 365
print(year, days)
''']),
]
