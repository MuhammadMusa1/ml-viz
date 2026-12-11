"""Код «Для любопытных» запускается: берёт со страниц блоки кода и выполняет их настоящим Python.

Ученик копирует этот код в Colab целиком (правило из CLAUDE.md), поэтому опечатка, забытый импорт
или устаревший вызов sklearn — это ошибка страницы. Сверка:
  - открывает в Playwright каждую страницу viz/*, раскрывает все <details>;
  - берёт многострочные блоки кода с print или import (кроме «Для разработчика»);
  - строки «!pip install …» (команды Colab) выкидывает;
  - «скопируй сюда учебный текст» подменяет настоящим текстом из data/lm_corpus.js и data/tok_corpus.js;
  - для Py 09 (URL сервера) поднимает учебный сервер на этом компьютере;
  - приложение Gradio не запускает: demo.launch(...) (в Colab — с share=True) заменяет проверкой,
    что интерфейс собрался. Иначе launch ждёт до таймаута и открывает публичную ссылку gradio.live;
  - запускает каждый блок в пустой временной папке с таймаутом, предупреждения FutureWarning и
    DeprecationWarning из кода страницы считает ошибкой (в Colab ученик увидит их красным).
Блок, которому нужен пакет, которого здесь нет (tensorflow, transformers, tiktoken), — «пропущен», не ошибка.
Ничего не сравнивает с числами на странице: числа сверяют остальные check_*.py, здесь — что код работает.

Запуск:  python tools/check_curious.py            — все страницы
         python tools/check_curious.py knn tree   — только эти
Нужен Playwright: pip install playwright && playwright install chromium
"""
import importlib.util
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from playwright.sync_api import sync_playwright

sys.stdout.reconfigure(encoding='utf-8')
ROOT = Path(__file__).resolve().parent.parent
COURSE_CSV = 'https://raw.githubusercontent.com/MuhammadMusa1/ml-viz/main/data/penguins.csv'

# Блоки, которые здесь не запустить в принципе (а не из-за нехватки пакета), — с причиной
SKIP = {
    'my-images': 'нужна папка со своими фото ученика и скачивание весов MobileNetV2',
}

# Код выбирается из DOM: блок <pre> или многострочный <code> (у уроков код — <p><code> с <br>)
# Решения «Напиши сам» (details.write-sol) не берём: в них номера строк, а эталоны прогоняет build_pystart.py
JS = r"""(() => { document.querySelectorAll('details').forEach(d => d.open = true);
  return [...document.querySelectorAll('details pre, details code')]
    .filter(c => !c.closest('details.dev') && !c.closest('details.write-sol') && !(c.tagName === 'CODE' && c.closest('pre')))
    .map(c => c.innerText.replace(/ /g, ' '))
    .filter(t => t.includes('\n') && /print|import/.test(t)); })()"""


def corpus(name):
    s = (ROOT / 'data' / name).read_text(encoding='utf-8')
    return json.loads(s[s.index('{'):s.rindex('}') + 1])['text']


TEXTS = {'«Учебный текст мини-модели»': corpus('lm_corpus.js'),
         '«Учебный текст токенизатора»': corpus('tok_corpus.js')}

# Учебный сервер для Py 09: отвечает на POST {"question": …} как страница описывает
SERVER = '''import json as _json, threading as _th
from http.server import BaseHTTPRequestHandler as _H, HTTPServer as _S
class _A(_H):
    def do_POST(self):
        n = int(self.headers['Content-Length']); q = _json.loads(self.rfile.read(n))['question']
        body = _json.dumps({'answer': 'про ' + q}).encode()
        self.send_response(200); self.send_header('Content-Type', 'application/json'); self.end_headers()
        self.wfile.write(body)
    def log_message(self, *a): pass
_srv = _S(('127.0.0.1', 0), _A); _th.Thread(target=_srv.serve_forever, daemon=True).start()
URL = f'http://127.0.0.1:{_srv.server_port}/ask'
'''


def prepare(pid, code):
    """Код как в Colab → код для этого компьютера. Возвращает (код, причина пропуска или None)."""
    lines = [ln for ln in code.splitlines() if not ln.lstrip().startswith('!')]
    code = '\n'.join(lines) + '\n'
    code = code.replace(COURSE_CSV, (ROOT / 'data' / 'penguins.csv').as_posix())
    for k, text in TEXTS.items():
        code = re.sub(r'"""скопируй сюда ' + k + r'[^"]*"""', lambda m: repr(text), code)
    if 'скопируй сюда' in code:
        return code, None, 'в коде осталась заглушка «скопируй сюда» — нечем подменить'
    # «import os, shutil, psutil» — три модуля; «from x import y» — один (x)
    mods = {m.split('.')[0] for m in re.findall(r'^\s*from\s+([\w.]+)\s+import\b', code, re.M)}
    for names in re.findall(r'^\s*import\s+([\w.]+(?:\s+as\s+\w+)?(?:\s*,\s*[\w.]+(?:\s+as\s+\w+)?)*)', code, re.M):
        mods |= {n.split()[0].split('.')[0] for n in names.split(',')}
    missing = sorted(m for m in mods if importlib.util.find_spec(m) is None)
    if missing:
        return code, 'нет пакета ' + ', '.join(missing), None
    code = re.sub(r'^(\s*)(\w+)\.launch\(.*\)\s*$', lambda m: f'{m[1]}print("launch пропущен:", type({m[2]}).__name__)', code, flags=re.M)
    if '.launch(' in code:
        return code, None, 'launch(...) не в одну строку — сверка не может его безопасно заменить'
    if re.search(r'\bURL\b', code) and 'URL =' not in code:
        code = SERVER + code
    return code, None, None


def run(code):
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        f = Path(tmp) / 'curious.py'
        f.write_text(code, encoding='utf-8')
        # Предупреждения — ошибка, но только из кода страницы (module=__main__), не из глубины библиотек
        cmd = [sys.executable, '-W', 'error::FutureWarning:__main__', '-W', 'error::DeprecationWarning:__main__', str(f)]
        try:
            r = subprocess.run(cmd, cwd=tmp, capture_output=True, text=True, encoding='utf-8', timeout=300,
                               env={**__import__('os').environ, 'PYTHONIOENCODING': 'utf-8', 'MPLBACKEND': 'Agg'})
        except subprocess.TimeoutExpired:
            return False, 'дольше 300 с'
    out = (r.stdout + r.stderr).strip()
    bad = r.returncode != 0 or re.search(r'(FutureWarning|DeprecationWarning)', r.stderr)
    return not bad, out


def main():
    want = sys.argv[1:]
    pages = sorted(p.parent.name for p in (ROOT / 'viz').glob('*/index.html'))
    pages = [p for p in pages if not want or p in want]
    ok = skipped = 0
    failed = []
    with sync_playwright() as p:
        b = p.chromium.launch()
        for pid in pages:
            pg = b.new_page()
            pg.goto((ROOT / 'viz' / pid / 'index.html').as_uri())
            codes = pg.evaluate(JS)
            pg.close()
            for i, code in enumerate(codes, 1):
                name = pid + (f' #{i}' if len(codes) > 1 else '')
                if pid in SKIP:
                    skipped += 1; print(f'skip {name}: {SKIP[pid]}'); continue
                code, skip, err = prepare(pid, code)
                if skip:
                    skipped += 1; print(f'skip {name}: {skip}'); continue
                good, out = (False, err) if err else run(code)
                if good:
                    ok += 1
                    first = (out.splitlines() or [''])[0]
                    print(f'ok   {name}: {first[:70]}')
                else:
                    failed.append(name)
                    print(f'FAIL {name}')
                    print('\n'.join('       ' + ln for ln in out.splitlines()[-8:]))
        b.close()
    print(f'\nКод «Для любопытных»: работает {ok}, пропущено {skipped} (нет пакета или данных ученика)'
          + (f', ошибки: {", ".join(failed)}' if failed else ''))
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()
