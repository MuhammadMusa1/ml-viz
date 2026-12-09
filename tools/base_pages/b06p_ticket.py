"""Проект 1 «Билет в кино» (после Б 06): только шаги «Напиши сам», каждый расширяет прошлый. Собирает tools/build_base.py.

Цены: до 7 лет — 0, с 7 до 17 — 25, с 18 — 40 сомони; выходные (день 6 и 7) — плюс 10;
утренний сеанс (час до 12) — минус 10. Бесплатный билет остаётся бесплатным.
"""
PAGE = 'base-proj-ticket'
PROJECT = True

# Те же проверки, что в Б 06 (сборщик требует, чтобы одинаковые ключи совпадали)
CHECKS = {
    'logAnd': r'\band\b', 'logOr': r'\bor\b',
    'orBare': r'\bor\s+(\d+|"[^"\n]*"|\'[^\'\n]*\')\s*:',
}

DEMOS = []
TASKS = []

WRITES = [
    dict(id='wt1', need=['intInput', 'if', 'elif', 'else', 'print'], starter='age = int(input())\n',
         runs=[['6'], ['7'], ['18']], solution='''
age = int(input())
if age < 7:
    price = 0
elif age < 18:
    price = 25
else:
    price = 40
print("Цена:", price)
''', wrong=['''
age = int(input())
if age <= 7:
    price = 0
elif age < 18:
    price = 25
else:
    price = 40
print("Цена:", price)
''', '''
age = int(input())
if age < 7:
    price = 0
elif age <= 18:
    price = 25
else:
    price = 40
print("Цена:", price)
''']),
    dict(id='wt2', need=['intInput', 'if', 'elif', 'else', 'print'], ban=['orBare'], starter='age = int(input())\nday = int(input())\n',
         runs=[['6', '6'], ['12', '3'], ['12', '6'], ['30', '7']], solution='''
age = int(input())
day = int(input())
if age < 7:
    price = 0
elif age < 18:
    price = 25
else:
    price = 40
if price > 0 and (day == 6 or day == 7):
    price = price + 10
print("Цена:", price)
''', wrong=['''
age = int(input())
day = int(input())
if age < 7:
    price = 0
elif age < 18:
    price = 25
else:
    price = 40
if day == 6 or day == 7:
    price = price + 10
print("Цена:", price)
''', '''
age = int(input())
day = int(input())
if age < 7:
    price = 0
elif age < 18:
    price = 25
else:
    price = 40
if price > 0 and day > 6:
    price = price + 10
print("Цена:", price)
''', '''
age = int(input())
day = int(input())
if age < 7:
    price = 0
elif age < 18:
    price = 25
else:
    price = 40
if price > 0 and day == 6 or 7:
    price = price + 10
print("Цена:", price)
''']),
    dict(id='wt3', need=['intInput', 'if', 'elif', 'else', 'print'], ban=['orBare'],
         starter='age = int(input())\nday = int(input())\nhour = int(input())\n',
         runs=[['6', '6', '10'], ['12', '3', '10'], ['30', '6', '11'], ['30', '7', '12']], solution='''
age = int(input())
day = int(input())
hour = int(input())
if age < 7:
    price = 0
elif age < 18:
    price = 25
else:
    price = 40
if price > 0 and (day == 6 or day == 7):
    price = price + 10
if price > 0 and hour < 12:
    price = price - 10
print("Цена:", price)
''', wrong=['''
age = int(input())
day = int(input())
hour = int(input())
if age < 7:
    price = 0
elif age < 18:
    price = 25
else:
    price = 40
if price > 0 and (day == 6 or day == 7):
    price = price + 10
if price > 0 and hour <= 12:
    price = price - 10
print("Цена:", price)
''', '''
age = int(input())
day = int(input())
hour = int(input())
if age < 7:
    price = 0
elif age < 18:
    price = 25
else:
    price = 40
if price > 0 and (day == 6 or day == 7):
    price = price + 10
if hour < 12:
    price = price - 10
print("Цена:", price)
''']),
    dict(id='wt4', need=['intInput', 'if', 'elif', 'else', 'print'], ban=['orBare'],
         starter='age = int(input())\nday = int(input())\nhour = int(input())\n',
         runs=[['-2', '3', '10'], ['30', '8', '10'], ['30', '3', '25'], ['12', '6', '10']], solution='''
age = int(input())
day = int(input())
hour = int(input())
if not 0 <= age <= 120:
    print("Ошибка: возраст")
elif not 1 <= day <= 7:
    print("Ошибка: день")
elif not 0 <= hour <= 23:
    print("Ошибка: время")
else:
    if age < 7:
        price = 0
    elif age < 18:
        price = 25
    else:
        price = 40
    if price > 0 and (day == 6 or day == 7):
        price = price + 10
    if price > 0 and hour < 12:
        price = price - 10
    print("Цена:", price)
''', wrong=['''
age = int(input())
day = int(input())
hour = int(input())
if age > 120:
    print("Ошибка: возраст")
elif not 1 <= day <= 7:
    print("Ошибка: день")
elif not 0 <= hour <= 23:
    print("Ошибка: время")
else:
    if age < 7:
        price = 0
    elif age < 18:
        price = 25
    else:
        price = 40
    if price > 0 and (day == 6 or day == 7):
        price = price + 10
    if price > 0 and hour < 12:
        price = price - 10
    print("Цена:", price)
''', '''
age = int(input())
day = int(input())
hour = int(input())
if not 0 <= age <= 120:
    print("Ошибка: возраст")
elif day < 1 and day > 7:
    print("Ошибка: день")
elif not 0 <= hour <= 23:
    print("Ошибка: время")
else:
    if age < 7:
        price = 0
    elif age < 18:
        price = 25
    else:
        price = 40
    if price > 0 and (day == 6 or day == 7):
        price = price + 10
    if price > 0 and hour < 12:
        price = price - 10
    print("Цена:", price)
''', '''
age = int(input())
day = int(input())
hour = int(input())
if not 0 <= age <= 120:
    print("Ошибка: возраст")
elif not 1 <= day <= 7:
    print("Ошибка: день")
if age < 7:
    price = 0
elif age < 18:
    price = 25
else:
    price = 40
if price > 0 and (day == 6 or day == 7):
    price = price + 10
if price > 0 and hour < 12:
    price = price - 10
print("Цена:", price)
''']),
]
