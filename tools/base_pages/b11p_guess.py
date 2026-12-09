"""Проект 2 «Угадай число» + тренажёр таблицы умножения (после Б 11): только шаги «Напиши сам». Собирает tools/build_base.py.

Чтобы вывод можно было сверить, загаданное число в шагах читается через input() первым числом («загадывает друг»),
а числа тренажёра — тоже из ввода. На странице сказано, как в конце заменить их на random.randint для настоящей игры.
"""
PAGE = 'base-proj-guess'
PROJECT = True

# Свои проверки проекта (ключи с префиксом p2_); подписи chk_<ключ> — в STR страницы
CHECKS = {
    'p2_count': r'(\b\w+\s*=\s*\w+\s*\+\s*1\b|\+=\s*1\b)',     # счётчик: tries = tries + 1
}

DEMOS = []
TASKS = []

WRITES = [
    dict(id='wg1', need=['intInput', 'if', 'elif', 'else', 'print'], starter='secret = int(input())\nguess = int(input())\n',
         runs=[['50', '30'], ['50', '70'], ['50', '50']], solution='''
secret = int(input())
guess = int(input())
if guess < secret:
    print("Больше")
elif guess > secret:
    print("Меньше")
else:
    print("Угадано!")
''', wrong=['''
secret = int(input())
guess = int(input())
if guess < secret:
    print("Меньше")
elif guess > secret:
    print("Больше")
else:
    print("Угадано!")
''', '''
secret = int(input())
guess = int(input())
if guess <= secret:
    print("Больше")
elif guess > secret:
    print("Меньше")
else:
    print("Угадано!")
''']),
    dict(id='wg2', need=['intInput', 'while', 'p2_count', 'print'], starter='secret = int(input())\ntries = 0\n',
         runs=[['50', '30', '70', '50'], ['7', '7'], ['40', '60', '20', '45', '30', '40']], solution='''
secret = int(input())
tries = 0
guess = int(input())
tries = tries + 1
while guess != secret:
    if guess < secret:
        print("Больше")
    else:
        print("Меньше")
    guess = int(input())
    tries = tries + 1
print("Угадано! Попыток:", tries)
''', wrong=['''
secret = int(input())
tries = 0
guess = int(input())
while guess != secret:
    if guess < secret:
        print("Больше")
    else:
        print("Меньше")
    guess = int(input())
    tries = tries + 1
print("Угадано! Попыток:", tries)
''', '''
secret = int(input())
tries = 0
guess = int(input())
tries = tries + 1
while guess != secret:
    if guess < secret:
        print("Больше")
    else:
        print("Меньше")
    guess = int(input())
    tries = tries + 1
    print("Угадано! Попыток:", tries)
''', '''
secret = int(input())
tries = 0
guess = int(input())
tries = tries + 1
while guess != secret:
    if guess > secret:
        print("Больше")
    else:
        print("Меньше")
    guess = int(input())
    tries = tries + 1
print("Угадано! Попыток:", tries)
''']),
    dict(id='wg3', need=['intInput', 'while', 'p2_count', 'print'], starter='secret = int(input())\ntries = 0\nfound = False\n',
         runs=[['50', '30', '60', '50'], ['50', '10', '90', '20', '80', '30', '70', '50'],
               ['50', '10', '90', '20', '80', '30', '70', '40'], ['9', '9']], solution='''
secret = int(input())
tries = 0
found = False
while tries < 7 and not found:
    guess = int(input())
    tries = tries + 1
    if guess < secret:
        print("Больше")
    elif guess > secret:
        print("Меньше")
    else:
        found = True
if found:
    print("Угадано! Попыток:", tries)
else:
    print("Попытки кончились. Было число", secret)
''', wrong=['''
secret = int(input())
tries = 0
found = False
while tries <= 7 and not found:
    guess = int(input())
    tries = tries + 1
    if guess < secret:
        print("Больше")
    elif guess > secret:
        print("Меньше")
    else:
        found = True
if found:
    print("Угадано! Попыток:", tries)
else:
    print("Попытки кончились. Было число", secret)
''', '''
secret = int(input())
tries = 0
found = False
while tries < 7 and not found:
    guess = int(input())
    tries = tries + 1
    if guess < secret:
        print("Больше")
    elif guess > secret:
        print("Меньше")
    else:
        found = True
print("Угадано! Попыток:", tries)
''', '''
secret = int(input())
tries = 0
found = False
while tries < 6 and not found:
    guess = int(input())
    tries = tries + 1
    if guess < secret:
        print("Больше")
    elif guess > secret:
        print("Меньше")
    else:
        found = True
if found:
    print("Угадано! Попыток:", tries)
else:
    print("Попытки кончились. Было число", secret)
''']),
    dict(id='wg4', need=['intInput', 'for', 'range', 'if', 'p2_count', 'print'], starter='n = int(input())\nright = 0\n',
         runs=[['2', '3', '4', '12', '5', '6', '30'], ['3', '7', '8', '54', '6', '6', '36', '9', '3', '27'], ['1', '4', '4', '15']], solution='''
n = int(input())
right = 0
for k in range(n):
    a = int(input())
    b = int(input())
    answer = int(input())
    if answer == a * b:
        print("Верно")
        right = right + 1
    else:
        print("Неверно, будет", a * b)
print("Верно", right, "из", n)
''', wrong=['''
n = int(input())
right = 0
for k in range(n):
    a = int(input())
    b = int(input())
    answer = int(input())
    if answer == a * b:
        print("Верно")
        right = right + 1
    else:
        print("Неверно, будет", a * b)
    print("Верно", right, "из", n)
''', '''
n = int(input())
right = 0
for k in range(n):
    a = int(input())
    b = int(input())
    answer = int(input())
    right = 0
    if answer == a * b:
        print("Верно")
        right = right + 1
    else:
        print("Неверно, будет", a * b)
print("Верно", right, "из", n)
''', '''
n = int(input())
right = 0
for k in range(n):
    a = int(input())
    b = int(input())
    answer = int(input())
    if answer == a * b:
        print("Верно")
        right = right + 1
    else:
        print("Неверно, будет", answer)
print("Верно", right, "из", n)
''']),
]
