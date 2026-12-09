"""Проект 4 «Банкомат» (после Б 19): только шаги «Напиши сам». Собирает tools/build_base.py.

Ввод — числа по строкам: первое — деньги на карте, дальше команды меню (1 — баланс, 2 — пополнить, 3 — снять,
4 — история, 0 — выход); после 2 и 3 — сумма. Программа читает до 0. Каждая операция — своя функция с return.
Каждый шаг дописывает прошлый.
"""
PAGE = 'base-proj-atm'
PROJECT = True

# Свои проверки проекта (префикс p4_); подписи chk_<ключ> — в STR страницы
CHECKS = {
    'p4_defs2': r'^\s*def\b[\s\S]*^\s*def\b',                         # хотя бы две функции
    'p4_defs3': r'^\s*def\b[\s\S]*^\s*def\b[\s\S]*^\s*def\b',          # хотя бы три
    'p4_whileTrue': r'^\s*while\s+True\s*:',
    'p4_fmt': r'\bf"[^"\n]*\{',                                       # f-строка
}

DEMOS = []
TASKS = []

DEPOSIT = '''def deposit(balance, amount):
    return balance + amount


'''

CHECK = '''def check(balance, amount):
    if amount <= 0:
        return "Ошибка: сумма"
    if amount % 10 != 0:
        return "Ошибка: нужно кратно 10"
    if amount > balance:
        return "Ошибка: мало денег"
    return "ок"


'''

HIST = '''def history_text(history):
    if history:
        return "История: " + " ".join(history)
    return "История: пусто"


'''

HEAD1 = '''balance = int(input())
while True:
    cmd = int(input())
'''
HEAD3 = '''balance = int(input())
history = []
while True:
    cmd = int(input())
'''

EXIT = '''    if cmd == 0:
        print("До свидания")
        break
'''
EXIT4 = '''    if cmd == 0:
        print(f"Итог: баланс {balance}, операций {len(history)}")
        print("До свидания")
        break
'''
SHOW = '''    elif cmd == 1:
        print("Баланс:", balance)
'''
DEP1 = '''    elif cmd == 2:
        amount = int(input())
        balance = deposit(balance, amount)
        print("Пополнено:", amount)
'''
DEP3 = '''    elif cmd == 2:
        amount = int(input())
        balance = deposit(balance, amount)
        history.append("+" + str(amount))
        print("Пополнено:", amount)
'''
WD2 = '''    elif cmd == 3:
        amount = int(input())
        msg = check(balance, amount)
        if msg == "ок":
            balance = balance - amount
            print("Выдано:", amount)
        else:
            print(msg)
'''
WD3 = '''    elif cmd == 3:
        amount = int(input())
        msg = check(balance, amount)
        if msg == "ок":
            balance = balance - amount
            history.append("-" + str(amount))
            print("Выдано:", amount)
        else:
            print(msg)
'''
H4 = '''    elif cmd == 4:
        print(history_text(history))
'''
OTHER = '''    else:
        print("Нет такой команды")
'''

S1 = DEPOSIT + HEAD1 + EXIT + SHOW + DEP1
S2 = DEPOSIT + CHECK + HEAD1 + EXIT + SHOW + DEP1 + WD2
S3 = DEPOSIT + CHECK + HIST + HEAD3 + EXIT + SHOW + DEP3 + WD3 + H4
S4 = DEPOSIT + CHECK + HIST + HEAD3 + EXIT4 + SHOW + DEP3 + WD3 + H4 + OTHER

STARTER = 'def deposit(balance, amount):\n    return balance + amount\n\n\nbalance = int(input())\n'

WRITES = [
    dict(id='wa1', need=['def', 'return', 'intInput', 'p4_whileTrue', 'break', 'if', 'print'], starter=STARTER,
         runs=[['100', '1', '2', '50', '1', '0'], ['0', '1', '0'], ['20', '2', '30', '2', '5', '1', '0']], solution=S1, wrong=[
             S1.replace('        balance = deposit(balance, amount)\n', '        deposit(balance, amount)\n'),
             S1.replace('return balance + amount', 'return balance - amount'),
             S1.replace('        break\n', ''),
         ]),
    dict(id='wa2', need=['def', 'p4_defs2', 'return', 'intInput', 'p4_whileTrue', 'break', 'if', 'print'], starter=STARTER,
         runs=[['100', '3', '30', '3', '155', '1', '0'], ['100', '3', '100', '1', '0'], ['50', '3', '-10', '3', '60', '3', '0', '1', '0']],
         solution=S2, wrong=[
             # проверки в другом порядке: 155 при балансе 70 — «мало денег», а не «кратно 10»
             S2.replace(CHECK, '''def check(balance, amount):
    if amount <= 0:
        return "Ошибка: сумма"
    if amount > balance:
        return "Ошибка: мало денег"
    if amount % 10 != 0:
        return "Ошибка: нужно кратно 10"
    return "ок"


'''),
             S2.replace('if amount > balance:', 'if amount >= balance:'),
             S2.replace('if amount <= 0:', 'if amount < 0:'),
             S2.replace('            balance = balance - amount\n', ''),
         ]),
    dict(id='wa3', need=['def', 'p4_defs3', 'return', 'intInput', 'p4_whileTrue', 'break', 'append', 'print'], starter=STARTER,
         runs=[['100', '4', '2', '50', '3', '30', '3', '35', '4', '0'], ['10', '3', '20', '4', '0'], ['0', '2', '40', '4', '1', '0']],
         solution=S3, wrong=[
             # история пишется и при ошибке
             S3.replace(WD3, '''    elif cmd == 3:
        amount = int(input())
        msg = check(balance, amount)
        history.append("-" + str(amount))
        if msg == "ок":
            balance = balance - amount
            print("Выдано:", amount)
        else:
            print(msg)
'''),
             S3.replace('        return "История: " + " ".join(history)\n', '        return "История: " + str(history)\n'),
             S3.replace('        history.append("+" + str(amount))\n', ''),
         ]),
    dict(id='wa4', need=['def', 'p4_defs3', 'return', 'intInput', 'p4_whileTrue', 'break', 'append', 'else', 'p4_fmt', 'print'], starter=STARTER,
         runs=[['100', '7', '2', '50', '3', '40', '0'], ['5', '3', '10', '0'], ['0', '5', '4', '0']],
         solution=S4, wrong=[
             S4.replace(OTHER, ''),
             # операции считаются отдельным счётчиком — вместе с ошибками
             S4.replace('операций {len(history)}', 'операций {ops}').replace('history = []\n', 'history = []\nops = 0\n')
               .replace('        amount = int(input())\n', '        amount = int(input())\n        ops = ops + 1\n'),
             S4.replace('        print(f"Итог: баланс {balance}, операций {len(history)}")\n        print("До свидания")\n',
                        '        print("До свидания")\n        print(f"Итог: баланс {balance}, операций {len(history)}")\n'),
         ]),
]
