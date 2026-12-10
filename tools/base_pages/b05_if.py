"""Б 05 «if / elif / else»: примеры, задания игры и «Напиши сам». Собирает tools/build_base.py."""
PAGE = 'base-if'

# Свои проверки признаков нужны только для запрета; подписи ban_<ключ> — в STR страницы
CHECKS = {}

DEMOS = [
    dict(id='a5x', code='''
temp = 28
if temp > 25:
    print("жарко")
else:
    print("не жарко")
print("конец")
'''),
    dict(id='a5y', code='''
score = 73
if score >= 90:
    mark = 5
elif score >= 70:
    mark = 4
elif score >= 50:
    mark = 3
else:
    mark = 2
print("оценка", mark)
'''),
    dict(id='a5z', code='''
total = 1200
if total >= 1000:
    total = total - 100
    print("скидка 100")
print("к оплате", total)
'''),
]

TASKS = [
    # Повторение: Б 04 — ValueError; Б 03 — / и //; Б 02 — текст + число
    dict(id='r5a', type='errname', topic='-', recap='base-errors', code='''
x = int("пять")
print(x + 1)
''', wrong=['NameError', 'TypeError', 'SyntaxError']),
    dict(id='r5b', type='out', topic='-', recap='base-arith', code='''
print(7 / 2, 7 // 2)
''', wrong=['3 3', '3.5 3.5', '3 1']),
    dict(id='r5c', type='bug', topic='-', recap='base-types', code='''
price = 50
print("Цена: " + price)
print("сомони")
'''),
    dict(id='a5a', type='out', topic='always', code='''
x = 7
if x > 5:
    print("A")
print("B")
''', wrong=['A', 'B', 'B\nA']),
    dict(id='a5b', type='out', topic='order', code='''
score = 95
if score >= 50:
    print(3)
elif score >= 90:
    print(5)
else:
    print(2)
''', wrong=['5', '3\n5', '2']),
    dict(id='a5c', type='out', topic='always', code='''
x = 3
if x > 5:
    print("большое")
print("готово")
''', wrong=['большое\nготово', 'большое', 'готово\nбольшое']),
    dict(id='a5d', type='out', topic='compare', code='''
print(5 == 5.0, 3 != 3, 10 >= 10)
''', wrong=['True True True', 'False False True', 'True False False']),
    dict(id='a5e', type='bug', topic='syntax', code='''
x = 5
if x = 5:
    print("пять")
'''),
    dict(id='a5f', type='bug', topic='syntax', code='''
age = 15
if age >= 14:
print("можно")
'''),
    dict(id='a5g', type='bug', topic='syntax', code='''
t = 30
if t > 25:
    print("жарко")
else:
    print("тепло")
elif t < 0:
    print("мороз")
'''),
    dict(id='a5h', type='parsons', topic='branch', code='''
n = 14
if n % 2 == 0:
    print("чётное")
else:
    print("нечётное")
'''),
    dict(id='a5i', type='errname', topic='compare', code='''
age = "15"
if age > 14:
    print("можно")
''', wrong=['ValueError', 'SyntaxError', 'NameError']),
    dict(id='a5t', type='trace', topic='branch', code='''
price = 500
count = 3
total = price * count
if total > 1000:
    total = total - 200
else:
    total = total + 50
print(total)
'''),
]

WRITES = [
    dict(id='w5a', level=1, need=['intInput', 'if', 'else', 'mod', 'print'], starter='n = int(input())\n',
         runs=[['4'], ['7'], ['10']], solution='''
n = int(input())
if n % 2 == 0:
    print(n, "чётное")
else:
    print(n, "нечётное")
''', wrong=['''
n = int(input())
if n % 2 == 1:
    print(n, "чётное")
else:
    print(n, "нечётное")
''', '''
n = int(input())
if n // 2 == 0:
    print(n, "чётное")
else:
    print(n, "нечётное")
''']),
    dict(id='w5b', level=1, need=['intInput', 'if', 'else', 'print'], ban=['max'], starter='a = int(input())\nb = int(input())\n',
         runs=[['3', '8'], ['9', '2'], ['5', '5']], solution='''
a = int(input())
b = int(input())
if a > b:
    print(a)
else:
    print(b)
''', wrong=['''
a = int(input())
b = int(input())
if a > b:
    print(b)
else:
    print(a)
''', '''
a = int(input())
b = int(input())
print(max(a, b))
''']),
    dict(id='w5c', level=2, need=['intInput', 'if', 'elif', 'else', 'print'], starter='score = int(input())\n',
         runs=[['90'], ['75'], ['50'], ['30']], solution='''
score = int(input())
if score >= 90:
    print(5)
elif score >= 70:
    print(4)
elif score >= 50:
    print(3)
else:
    print(2)
''', wrong=['''
score = int(input())
if score >= 50:
    print(3)
elif score >= 70:
    print(4)
elif score >= 90:
    print(5)
else:
    print(2)
''', '''
score = int(input())
if score > 90:
    print(5)
elif score > 70:
    print(4)
elif score > 50:
    print(3)
else:
    print(2)
''']),
    dict(id='w5d', level=2, need=['intInput', 'if', 'floordiv', 'print'], starter='total = int(input())\n',
         runs=[['1500'], ['1000'], ['400']], solution='''
total = int(input())
if total >= 1000:
    total = total - total // 10
print(total)
''', wrong=['''
total = int(input())
if total > 1000:
    total = total - total // 10
print(total)
''', '''
total = int(input())
if total >= 1000:
    total = total - total // 10
    print(total)
''']),
    dict(id='w5e', level=3, need=['intInput', 'if', 'else', 'print'], starter='v = int(input())\n',
         runs=[['8'], ['10'], ['14']], solution='''
v = int(input())
if v <= 10:
    print(v * 3)
else:
    print(10 * 3 + (v - 10) * 5)
''', wrong=['''
v = int(input())
if v <= 10:
    print(v * 3)
else:
    print(v * 5)
''', '''
v = int(input())
if v <= 10:
    print(v * 3)
else:
    print(30 + v * 5)
''']),
    dict(id='w5f', level=3, need=['intInput', 'if', 'elif', 'else', 'print'], starter='price = int(input())\npaid = int(input())\n',
         runs=[['70', '100'], ['50', '50'], ['80', '60']], solution='''
price = int(input())
paid = int(input())
if paid > price:
    print("сдача", paid - price)
elif paid == price:
    print("без сдачи")
else:
    print("не хватает", price - paid)
''', wrong=['''
price = int(input())
paid = int(input())
if paid >= price:
    print("сдача", paid - price)
elif paid == price:
    print("без сдачи")
else:
    print("не хватает", price - paid)
''', '''
price = int(input())
paid = int(input())
if paid > price:
    print("сдача", paid - price)
elif paid == price:
    print("без сдачи")
else:
    print("не хватает", paid - price)
''']),
]
