"""Общая часть сверок tools/check_*.py: числа, на которых держатся тексты.

Страницы, карточки урока и мифы в catalog.js цитируют конкретные числа («68 из 69», «−832 г»).
Сверка печатает расчёт sklearn / numpy, а expect() сравнивает его с числами из текстов.
Разошлось (поменялись данные, разбиение или версия библиотеки) — done() перечисляет расхождения
и завершает скрипт с кодом 1: значит, надо переписать тексты, а не подгонять числа.
Все сверки разом: python tools/check_all.py
"""
import sys

_fails = []
_count = 0


def expect(what, got, want, tol=None):
    """what — где это число в текстах; tol — допуск для дробных чисел."""
    global _count
    _count += 1
    ok = abs(got - want) <= tol if tol is not None else got == want
    if not ok:
        _fails.append(f'{what}: расчёт {got!r}, в текстах {want!r}')


def done():
    if _fails:
        print(f'\nРАСХОЖДЕНИЯ С ТЕКСТАМИ: {len(_fails)} из {_count}')
        for f in _fails:
            print('  x', f)
        sys.exit(1)
    print(f'\nСверка с текстами: совпало {_count} из {_count}')
