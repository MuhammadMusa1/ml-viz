"""Проект 3 «Журнал оценок» (после Б 16): только шаги «Напиши сам». Собирает tools/build_base.py.

Ввод: n, потом n строк «Имя 5 4 3» (у разных учеников разное число оценок). Каждый шаг расширяет прошлый.
"""
PAGE = 'base-proj-grades'
PROJECT = True

# Свои проверки проекта (префикс p3_); подписи chk_<ключ> — в STR страницы
CHECKS = {
    'p3_split': r'\.split\s*\(',
    'p3_dict': r'(\{\s*\}|\bdict\s*\(\s*\))',                 # пустой словарь — журнал
    'p3_fmt': r'\{[^{}\n]*:\.2f\}',                            # f-строка с двумя знаками: {avg:.2f}
}

DEMOS = []
TASKS = []

# Общее начало всех шагов: собрать журнал «имя → список оценок»
READ = '''
n = int(input())
journal = {}
for i in range(n):
    parts = input().split()
    journal[parts[0]] = [int(x) for x in parts[1:]]
'''

AVG = '''for name, marks in journal.items():
    avg = sum(marks) / len(marks)
    print(f"{name}: {avg:.2f}")
'''

BEST = '''best = ""
best_avg = 0
for name, marks in journal.items():
    avg = sum(marks) / len(marks)
    if avg > best_avg:
        best = name
        best_avg = avg
print(f"Лучший: {best} {best_avg:.2f}")
'''

HELP = '''weak = []
for name, marks in journal.items():
    if 2 in marks or sum(marks) / len(marks) < 3.5:
        weak.append(name)
if weak:
    print("Нужна помощь:", ", ".join(weak))
else:
    print("Нужна помощь: нет")
'''

CLASS = '''all_marks = []
for marks in journal.values():
    all_marks = all_marks + marks
print(f"Средний по классу: {sum(all_marks) / len(all_marks):.2f}")
print("Пятёрок:", all_marks.count(5))
'''

R1 = ['3', 'Ая 5 4 5', 'Бек 3 4', 'Вика 5 5 4 4']
R2 = ['2', 'Дима 2 3 4', 'Ева 5']
R3 = ['4', 'Жора 4 3 3', 'Зоя 5 3', 'Илья 2 5 5', 'Катя 3 2 3']
R4 = ['1', 'Лиза 3']


def S(*parts):
    return READ + ''.join(parts)


WRITES = [
    dict(id='wj1', need=['intInput', 'p3_split', 'p3_dict', 'for', 'p3_fmt', 'print'], starter='n = int(input())\njournal = {}\n',
         runs=[R1, R2, R3], solution=S(AVG), wrong=[
             S(AVG.replace('sum(marks) / len(marks)', 'sum(marks) // len(marks)')),
             S(AVG.replace('sum(marks) / len(marks)', 'sum(marks) / 3')),
             S(AVG.replace(':.2f', ':.1f')),
         ]),
    dict(id='wj2', need=['intInput', 'p3_split', 'p3_dict', 'for', 'if', 'p3_fmt', 'print'], starter='n = int(input())\njournal = {}\n',
         runs=[R1, R2, R3, R4], solution=S(AVG, BEST), wrong=[
             S(AVG, BEST.replace('avg > best_avg', 'avg >= best_avg')),
             S(AVG, BEST.replace('        best_avg = avg\n', '')),
         ]),
    dict(id='wj3', need=['intInput', 'p3_split', 'p3_dict', 'for', 'if', 'append', 'p3_fmt', 'print'], starter='n = int(input())\njournal = {}\n',
         runs=[R1, R2, R3, R4], solution=S(AVG, BEST, HELP), wrong=[
             S(AVG, BEST, HELP.replace('2 in marks or ', '')),
             S(AVG, BEST, HELP.replace(' or sum(marks) / len(marks) < 3.5', '')),
             S(AVG, BEST, HELP.replace('        weak.append(name)\n', '        weak = [name]\n')),
         ]),
    dict(id='wj4', need=['intInput', 'p3_split', 'p3_dict', 'for', 'if', 'append', 'p3_fmt', 'print'], starter='n = int(input())\njournal = {}\n',
         runs=[R1, R2, R3, R4], solution=S(AVG, BEST, HELP, CLASS), wrong=[
             # среднее средних вместо среднего всех оценок
             S(AVG, BEST, HELP, '''total = 0
for marks in journal.values():
    total = total + sum(marks) / len(marks)
print(f"Средний по классу: {total / len(journal):.2f}")
all_marks = []
for marks in journal.values():
    all_marks = all_marks + marks
print("Пятёрок:", all_marks.count(5))
'''),
             S(AVG, BEST, HELP, CLASS.replace('all_marks.count(5)', 'len(all_marks)')),
         ]),
]
