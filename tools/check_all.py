"""Все сверки разом: запускает каждый tools/check_*.py и показывает, какие прошли.

Запуск:  python tools/check_all.py            — все сверки
         python tools/check_all.py knn tree   — только эти (имя без check_ и .py)
Сверка «не прошла», если скрипт упал или нашёл расхождение с текстами (код выхода не 0).
check_pro.py открывает страницы в Playwright — ему нужен `pip install playwright` и `playwright install chromium`.
Перед тем как сказать «готово», после правки данных, моделей или текстов с числами — прогнать этот скрипт.
"""
import os
import subprocess
import sys
import time
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')   # иначе на Windows кириллица в выводе в файл или трубу ломается
HERE = Path(__file__).parent
names = sys.argv[1:]
scripts = sorted(HERE.glob('check_*.py'))
scripts = [s for s in scripts if s.name != 'check_all.py' and (not names or s.stem[6:] in names)]

env = dict(os.environ, PYTHONUTF8='1', PYTHONIOENCODING='utf-8')
failed = []
for s in scripts:
    t = time.time()
    r = subprocess.run([sys.executable, str(s)], capture_output=True, text=True, encoding='utf-8', env=env)
    last = (r.stdout.strip().splitlines() or [''])[-1]
    ok = r.returncode == 0
    print(f'{"ok  " if ok else "FAIL"} {s.stem[6:]:12s} {time.time() - t:5.1f} с  {last[:90] if ok else ""}')
    if not ok:
        failed.append(s.stem)
        tail = (r.stdout + r.stderr).strip().splitlines()[-12:]
        print('\n'.join('       ' + line for line in tail))

print(f'\nПрошли {len(scripts) - len(failed)} из {len(scripts)}' + (f'; не прошли: {", ".join(failed)}' if failed else ''))
sys.exit(1 if failed else 0)
