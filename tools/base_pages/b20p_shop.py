"""Проект 5 «Магазин» (итог трека, после экзамена): только шаги «Напиши сам». Собирает tools/build_base.py.

Ввод — строки-команды до слова «стоп»: «добавить хлеб 2», «убрать хлеб». Каталог — словарь «товар → цена»,
корзина — словарь «товар → количество». Каждая часть — своя функция с return, печатает только основная программа.
Каждый шаг дописывает прошлый; к шагу 4 выходит программа на 50+ строк.
"""
PAGE = 'base-proj-shop'
PROJECT = True

# Свои проверки проекта (префикс p5_); подписи chk_<ключ> — в STR страницы
CHECKS = {
    'p5_split': r'\.split\s*\(',
    'p5_get': r'\.get\s*\(',
    'p5_fmt2': r':\.2f\}',
    'p5_defs3': r'^\s*def\b[\s\S]*^\s*def\b[\s\S]*^\s*def\b',
    'p5_defs4': r'^\s*def\b[\s\S]*^\s*def\b[\s\S]*^\s*def\b[\s\S]*^\s*def\b',
    'p5_defs5': r'^\s*def\b[\s\S]*^\s*def\b[\s\S]*^\s*def\b[\s\S]*^\s*def\b[\s\S]*^\s*def\b',
    'p5_items': r'\.items\s*\(',
    'p5_floordiv': r'//',
}

DEMOS = []
TASKS = []

PRICES = 'PRICES = {"хлеб": 5, "молоко": 12, "сыр": 60, "чай": 25, "торт": 150}\n\n\n'

ADD = '''def add(cart, name, count):
    cart[name] = cart.get(name, 0) + count
    return cart


'''

TOTAL = '''def total(cart):
    s = 0
    for name, count in cart.items():
        s = s + PRICES[name] * count
    return s


'''

REMOVE = '''def remove(cart, name):
    if name in cart:
        cart.pop(name)
        return "Убрано: " + name
    return "Нет в корзине: " + name


'''

DISCOUNT = '''def discount(cart):
    d = 0
    for name, count in cart.items():
        d = d + (count // 3) * PRICES[name] / 2
    rest = total(cart) - d
    if rest >= 500:
        d = d + rest * 0.05
    return d


'''

RECEIPT = '''def receipt(cart):
    lines = []
    for name, count in cart.items():
        lines.append(f"{name} {count} шт = {PRICES[name] * count:.2f}")
    return lines


'''

LOOP1 = '''cart = {}
while True:
    line = input()
    if line == "стоп":
        break
    parts = line.split()
    if parts[0] == "добавить":
        cart = add(cart, parts[1], int(parts[2]))
'''

LOOP2 = '''cart = {}
while True:
    line = input()
    if line == "стоп":
        break
    parts = line.split()
    if parts[0] == "добавить":
        if parts[1] in PRICES:
            cart = add(cart, parts[1], int(parts[2]))
        else:
            print("Нет в каталоге: " + parts[1])
    elif parts[0] == "убрать":
        print(remove(cart, parts[1]))
'''

LOOP4 = LOOP2 + '''    else:
        print("Нет такой команды")
'''

END1 = 'print(f"Итого: {total(cart):.2f}")\n'
END3 = '''s = total(cart)
d = discount(cart)
print(f"Сумма: {s:.2f}")
print(f"Скидка: {d:.2f}")
print(f"Итого: {s - d:.2f}")
'''
END4 = '''if cart:
    for row in receipt(cart):
        print(row)
    s = total(cart)
    d = discount(cart)
    print(f"Сумма: {s:.2f}")
    print(f"Скидка: {d:.2f}")
    print(f"Итого: {s - d:.2f}")
else:
    print("Корзина пуста")
'''

S1 = PRICES + ADD + TOTAL + LOOP1 + END1
S2 = PRICES + ADD + TOTAL + REMOVE + LOOP2 + END1
S3 = PRICES + ADD + TOTAL + REMOVE + DISCOUNT + LOOP2 + END3
S4 = PRICES + ADD + TOTAL + REMOVE + DISCOUNT + RECEIPT + LOOP4 + END4

STARTER = PRICES + 'cart = {}\n'

WRITES = [
    dict(id='wp1', need=['def', 'return', 'input', 'while', 'break', 'p5_split', 'p5_get', 'p5_items', 'p5_fmt2', 'print'], starter=STARTER,
         runs=[['добавить хлеб 2', 'добавить молоко 1', 'стоп'],
               ['добавить сыр 1', 'добавить сыр 2', 'добавить чай 1', 'стоп'],
               ['стоп']],
         solution=S1, wrong=[
             # одинаковый товар второй раз затирает количество
             S1.replace('    cart[name] = cart.get(name, 0) + count\n', '    cart[name] = count\n'),
             # забыли умножить на количество
             S1.replace('        s = s + PRICES[name] * count\n', '        s = s + PRICES[name]\n'),
             # копилка внутри цикла
             S1.replace('    s = 0\n    for name, count in cart.items():\n', '    for name, count in cart.items():\n        s = 0\n'),
         ]),
    dict(id='wp2', need=['def', 'p5_defs3', 'return', 'input', 'while', 'break', 'p5_split', 'p5_get', 'p5_items', 'p5_fmt2', 'print'], starter=STARTER,
         runs=[['добавить хлеб 2', 'добавить сок 1', 'добавить чай 1', 'стоп'],
               ['добавить сыр 2', 'убрать сыр', 'убрать сыр', 'добавить молоко 3', 'стоп'],
               ['убрать торт', 'стоп']],
         solution=S2, wrong=[
             # нет проверки каталога — Python падает на «сок» (KeyError)
             S2.replace('''        if parts[1] in PRICES:
            cart = add(cart, parts[1], int(parts[2]))
        else:
            print("Нет в каталоге: " + parts[1])
''', '''        cart = add(cart, parts[1], int(parts[2]))
'''),
             # убрать без проверки — падает, если товара нет в корзине
             S2.replace(REMOVE, '''def remove(cart, name):
    cart.pop(name)
    return "Убрано: " + name


'''),
             # убрать — только одну штуку, а не товар целиком
             S2.replace('        cart.pop(name)\n', '        cart[name] = cart[name] - 1\n'),
         ]),
    dict(id='wp3', need=['def', 'p5_defs4', 'return', 'input', 'while', 'break', 'p5_split', 'p5_get', 'p5_items', 'p5_floordiv', 'p5_fmt2', 'print'],
         starter=STARTER,
         runs=[['добавить торт 2', 'добавить сыр 3', 'добавить чай 2', 'стоп'],
               ['добавить торт 2', 'добавить сыр 4', 'стоп'],
               ['добавить хлеб 7', 'добавить молоко 1', 'стоп'],
               ['добавить торт 3', 'убрать торт', 'добавить чай 1', 'стоп']],
         solution=S3, wrong=[
             # граница: «от 500» — значит 500 тоже со скидкой
             S3.replace('    if rest >= 500:\n', '    if rest > 500:\n'),
             # третья за полцены: деление без остатка забыто
             S3.replace('(count // 3)', '(count / 3)'),
             # 5% от суммы до скидки «третий за полцены»
             S3.replace('        d = d + rest * 0.05\n', '        d = d + total(cart) * 0.05\n'),
         ]),
    dict(id='wp4', need=['def', 'p5_defs5', 'return', 'input', 'while', 'break', 'p5_split', 'p5_get', 'p5_items', 'p5_floordiv', 'p5_fmt2',
                         'append', 'else', 'print'],
         starter=STARTER,
         runs=[['добавить хлеб 3', 'добавить чай 1', 'стоп'],
               ['купить хлеб 1', 'добавить сыр 1', 'стоп'],
               ['добавить молоко 2', 'убрать молоко', 'стоп'],
               ['добавить торт 3', 'добавить чай 2', 'добавить хлеб 1', 'стоп']],
         solution=S4, wrong=[
             # пустая корзина: печатает нули вместо «Корзина пуста»
             S4.replace(END4, END3),
             # строка чека без количества
             S4.replace('{name} {count} шт = ', '{name} = '),
             # неизвестная команда молча пропущена
             S4.replace(LOOP4, LOOP2),
         ]),
]
