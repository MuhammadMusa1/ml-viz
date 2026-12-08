"""Общая часть сверок tools/check_*.py: числа, на которых держатся тексты.

Страницы, карточки урока и мифы в catalog.js цитируют конкретные числа («68 из 69», «−832 г»).
Сверка печатает расчёт sklearn / numpy, а expect() сравнивает его с числами из текстов.
Разошлось (поменялись данные, разбиение или версия библиотеки) — done() перечисляет расхождения
и завершает скрипт с кодом 1: значит, надо переписать тексты, а не подгонять числа.
Все сверки разом: python tools/check_all.py

page_js() — то же, но для расчёта самой страницы: открывает viz/<id>/index.html с file:// в Chromium
(Playwright) и вызывает её функции из window.LESSON. Так сверка видит не только числа в текстах,
но и то, что страница посчитает ученику на экране.
"""
import atexit
import sys
from pathlib import Path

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


_pw = _browser = None
_pages = {}


def page_js(pid, expr):
    """Значение JS-выражения на странице viz/<pid> (обычно вызов window.LESSON.*)."""
    global _pw, _browser
    if pid not in _pages:
        if _browser is None:
            from playwright.sync_api import sync_playwright
            _pw = sync_playwright().start()
            _browser = _pw.chromium.launch()
            atexit.register(lambda: (_browser.close(), _pw.stop()))
        pg = _browser.new_page()
        errors = []
        pg.on('pageerror', lambda e: errors.append(str(e)))
        pg.goto((Path(__file__).resolve().parent.parent / 'viz' / pid / 'index.html').as_uri())
        pg.wait_for_function('window.LESSON')
        if errors:
            raise RuntimeError(f'viz/{pid}: ошибка JS: {errors[0]}')
        _pages[pid] = pg
    return _pages[pid].evaluate(expr)
