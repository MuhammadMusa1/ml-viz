"""Сверка трека «Основы Python»: data/base.js совпадает с тем, что сейчас пишет tools/build_base.py.

build_base.py запускает все программы настоящим Python, прогоняет задачи «Напиши сам» со всеми наборами входных чисел
и проверяет, что неверные решения ловятся. Здесь он делает то же самое, но файл не пишет, а сравнивает.
Запуск:  python tools/check_base.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_base  # noqa: E402

path = os.path.join(build_base.ROOT, 'data', 'base.js')
fresh = build_base.main(write=False)
old = open(path, encoding='utf-8').read()
if fresh != old:
    print('data/base.js устарел: запусти python tools/build_base.py')
    sys.exit(1)
n = len(build_base.PAGES)
w = sum(len(x) for x in build_base.WRITES.values())
print(f'Основы Python: {n} урок(ов), задач «Напиши сам» {w} — всё сходится с настоящим Python')
