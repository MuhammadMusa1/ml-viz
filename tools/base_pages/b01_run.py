"""Б 01 «Как запускать Python»: примеры, задания игры и «Напиши сам». Собирает tools/build_base.py."""
PAGE = 'base-run'

# Свои проверки признаков (ключ -> регулярное выражение); подписи — chk_<ключ> / ban_<ключ> в STR страницы
CHECKS = {
    'runSum': r',\s*\d+\s*\+\s*\d+',                          # сумму считает Python: после запятой — выражение без кавычек
    'runMul': r'\d\s*\*\s*\d',                                # произведение считает Python
    'runMulSum': r'\d\s*\*\s*\d+\s*\+\s*\d+\s*\*\s*\d',       # «всего» — одним выражением из двух произведений
    'runPrintCap': r'\bPrint\s*\(',                           # Print с большой буквы — Python такого не знает
}

DEMOS = [
    dict(id='a1x', code='''
print("Привет!")
print("Первая программа")
print(2 + 3)
'''),
    dict(id='a1y', code='''
print("2 + 3")
print(2 + 3)
print("Сумма:", 2 + 3)
print("Цена", 120, "сомони")
'''),
    dict(id='a1z', code='''
print("Купить хлеб")
print("Купить молоко")
print("Идти домой")
print("Покупок:", 1 + 1)
'''),
]

TASKS = [
    dict(id='a1a', type='out', topic='quotes', code='''
print("5 + 5")
''', wrong=['10', '"5 + 5"', '55']),
    dict(id='a1b', type='out', topic='quotes', code='''
print(5 + 5)
''', wrong=['5 + 5', '55', '5 5']),
    dict(id='a1c', type='out', topic='comma', code='''
print("Мне", 13, "лет")
''', wrong=['Мне13лет', 'Мне, 13, лет', '"Мне" 13 "лет"']),
    dict(id='a1d', type='out', topic='order', code='''
print("раз")
print("два")
print("три")
''', wrong=['раз два три', 'три\nдва\nраз', 'раздватри']),
    dict(id='a1e', type='out', topic='comma', code='''
print("Итого:", 2 * 3)
''', wrong=['Итого: 2 * 3', 'Итого:6', '"Итого:" 6']),
    dict(id='a1f', type='bug', topic='syntax', code='''
print("Привет")
print("Как дела?)
print("Пока")
'''),
    dict(id='a1g', type='bug', topic='name', code='''
print("Начало")
Print("Середина")
print("Конец")
'''),
    dict(id='a1h', type='parsons', topic='order', code='''
print("Будильник")
print("Зарядка")
print("Завтрак")
print("В школу")
'''),
    dict(id='a1t', type='trace', topic='order', code='''
print("Цена:", 100)
print("Скидка:", 20)
print("Итого:", 100 - 20)
print("Конец")
'''),
]

# level — ★ по образцу / ★★ сообразить / ★★★ сначала на бумаге; runs=[[]] — программа без ввода, сверяется один вывод
WRITES = [
    dict(id='w1a', level=1, need=['print', 'manyprint'], starter='print("Привет")\n', runs=[[]], solution='''
print("Привет")
print("Я учу Python")
print("Пока")
''', wrong=['''
print("Привет", "Я учу Python", "Пока")
''', '''
print("Привет")
print("Пока")
print("Я учу Python")
''']),
    dict(id='w1b', level=1, need=['print', 'runSum'], starter='', runs=[[]], solution='''
print("7 + 8 =", 7 + 8)
''', wrong=['''
print("7 + 8 = 15")
''', '''
print("7 + 8 =", "7 + 8")
''', '''
print("7 + 8 =", 7 + 9)
''']),
    dict(id='w1c', level=2, need=['print', 'manyprint', 'runSum'], starter='print("Хлеб", 5)\n', runs=[[]], solution='''
print("Хлеб", 5)
print("Молоко", 12)
print("Итого", 5 + 12)
''', wrong=['''
print("Хлеб", 5)
print("Молоко", 12)
print("Итого", 17)
''', '''
print("Хлеб", 5)
print("Молоко", 12)
print("Итого", 5 + 21)
''', '''
print("Хлеб", 5, "Молоко", 12, "Итого", 5 + 12)
''']),
    dict(id='w1d', level=2, need=['print', 'manyprint'], ban=['runPrintCap'],
         starter='print("Задача 1")\nprint("Задача 2"\nPrint("Задача 3")\n', runs=[[]], solution='''
print("Задача 1")
print("Задача 2")
print("Задача 3")
''', wrong=['''
print("Задача 1")
print("Задача 2"
Print("Задача 3")
''', '''
print("Задача 1")
print("Задача 2")
Print("Задача 3")
''', '''
print("Задача 1")
print("Задача 2")
''']),
    dict(id='w1e', level=3, need=['print', 'manyprint', 'runMul', 'runMulSum'], starter='', runs=[[]], solution='''
print("Тетради:", 3 * 4)
print("Ручки:", 2 * 3)
print("Всего:", 3 * 4 + 2 * 3)
''', wrong=['''
print("Тетради:", 12)
print("Ручки:", 6)
print("Всего:", 18)
''', '''
print("Тетради:", 3 * 4)
print("Ручки:", 2 * 3)
print("Всего:", 3 * 4 + 2 + 3)
''', '''
print("Тетради:", 3 * 4)
print("Ручки:", 2 * 3)
print("Всего:", 3 + 4 * 2 * 3)
''']),
    dict(id='w1f', level=3, need=['print', 'manyprint'], ban=['runPrintCap'],
         starter='print("Шаг 1: открыть Thonny)\nprint("Шаг 3: нажать F5")\nPrint("Шаг 2: написать программу")\nprint("Готово!"\n',
         runs=[[]], solution='''
print("Шаг 1: открыть Thonny")
print("Шаг 2: написать программу")
print("Шаг 3: нажать F5")
print("Готово!")
''', wrong=['''
print("Шаг 1: открыть Thonny")
print("Шаг 3: нажать F5")
print("Шаг 2: написать программу")
print("Готово!")
''', '''
print("Шаг 1: открыть Thonny)
print("Шаг 2: написать программу")
print("Шаг 3: нажать F5")
print("Готово!")
''', '''
print("Шаг 1: открыть Thonny")
print("Шаг 2: написать программу")
print("Шаг 3: нажать F5")
''']),
]
