# -*- coding: utf-8 -*-
"""Сверка ветки «AI-инженер: практика» (ai/index.html, notebooks/aiNN.ipynb, AITRACK.md).

Без флагов (входит в check_all):
  - шаги страницы с полем nb ↔ ноутбуки сборщика tools/build_ai.py, файлы notebooks/ не устарели;
  - страницы-опоры и «Перед веткой» есть в каталоге и готовы;
  - у каждого шага есть тексты s<n>_title / _time / _learn / _done;
  - код каждой ячейки компилируется (строки «!команда» — команды Colab, их пропускаем);
  - ячейки без меток (обычный Python) выполняются.

С --live: ноутбуки целиком выполняются на локальной Ollama (ячейки setup пропускаются,
server — тоже, если сервер уже работает). Модель — из AI_MODEL, иначе как в ноутбуке.
Если библиотеки ollama нет, вместо неё подставляется прослойка через HTTP API Ollama (тот же chat()).

Запуск: python tools/check_ai.py [--live]
"""
import json
import os
import re
import sys
import types
import urllib.request

sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import build_ai  # noqa: E402

errors = []


def fail(msg):
    errors.append(msg)
    print('  ОШИБКА:', msg)


def page_data():
    html = open(os.path.join(ROOT, 'ai', 'index.html'), encoding='utf-8').read()
    m = re.search(r'/\* data:start \*/(.*?)/\* data:end \*/', html, re.S)
    return html, json.loads(m.group(1))


def ready_pages():
    cat = open(os.path.join(ROOT, 'assets', 'catalog.js'), encoding='utf-8').read()
    return set(re.findall(r"\{ id: '([a-z0-9-]+)',[^\n]*?status: 'ready'", cat))


def code_of(cell):
    return ''.join(cell['source'])


def python_only(src):
    # «!pip …» — команда Colab, не Python: заменяем на pass, чтобы номера строк не съехали
    return '\n'.join('pass' if l.lstrip().startswith(('!', '%')) else l for l in src.split('\n'))


def check_static():
    print('Страница и ноутбуки')
    html, data = page_data()
    ready = ready_pages()
    built = build_ai.NOTEBOOKS
    with_nb = {s['nb'] for s in data['steps'] if s.get('nb')}
    if with_nb != set(built):
        fail('шаги с ноутбуком на странице %s ≠ ноутбуки сборщика %s' % (sorted(with_nb), sorted(built)))
    for s in data['steps']:
        for k in ('title', 'time', 'learn', 'done'):
            if not re.search(r"\bs%d_%s:" % (s['n'], k), html):
                fail('нет текста s%d_%s' % (s['n'], k))
        if s.get('nb') and s['nb'] != 'ai%02d' % s['n']:
            fail('шаг %d: ноутбук %s, ожидался ai%02d' % (s['n'], s['nb'], s['n']))
    for pid in sorted({p for s in data['steps'] for p in s['pages']} | set(data['before'])):
        if pid not in ready:
            fail('страницы %s нет в каталоге или она не готова' % pid)

    for name, cells in built.items():
        path = os.path.join(ROOT, 'notebooks', name + '.ipynb')
        want = json.dumps(build_ai.to_ipynb(cells), ensure_ascii=False, indent=1) + '\n'
        have = open(path, encoding='utf-8').read() if os.path.exists(path) else ''
        if have != want:
            fail('%s устарел — запусти python tools/build_ai.py' % os.path.relpath(path, ROOT))
        nb = build_ai.to_ipynb(cells)
        ns = {}
        n_code = 0
        for c in nb['cells']:
            if c['cell_type'] != 'code':
                continue
            n_code += 1
            src = code_of(c)
            try:
                compile(python_only(src), '%s:%s' % (name, c['id']), 'exec')
            except SyntaxError as e:
                fail('%s, ячейка %s: %s' % (name, c['id'], e))
                continue
            if not c['metadata'].get('tags'):
                try:
                    exec(compile(src, '%s:%s' % (name, c['id']), 'exec'), ns)
                except Exception as e:
                    fail('%s, ячейка %s падает: %r' % (name, c['id'], e))
        print('  %s: %d ячеек кода, компилируются' % (name, n_code))


# ---------------- Живой прогон на локальной Ollama ----------------
OLLAMA = 'http://localhost:11434'


def server_up():
    try:
        urllib.request.urlopen(OLLAMA, timeout=2)
        return True
    except Exception:
        return False


def http_ollama():
    """Прослойка вместо библиотеки ollama: тот же ollama.chat(model, messages, options) → словарь ответа."""
    mod = types.ModuleType('ollama')

    def chat(model, messages, options=None, **kw):
        body = {'model': model, 'messages': messages, 'stream': False}
        if options:
            body['options'] = options
        body.update(kw)
        req = urllib.request.Request(OLLAMA + '/api/chat', data=json.dumps(body).encode('utf-8'),
                                     headers={'Content-Type': 'application/json'})
        with urllib.request.urlopen(req, timeout=600) as r:
            return json.loads(r.read().decode('utf-8'))
    mod.chat = chat
    return mod


# Что должно получиться (то же, что обещает текст ноутбука). Ключ — ноутбук, значение — проверки над его переменными.
LIVE_EXPECT = {
    'ai01': [
        ('температура 0: один разный ответ из 3', lambda ns: ns['distinct'](ns['cold']) == 1),
        ('seed=42: один разный ответ из 3', lambda ns: ns['distinct'](ns['same_seed']) == 1),
        ('температура 1 без seed: больше одного разного ответа', lambda ns: ns['distinct'](ns['hot']) > 1),
        ('скорость посчитана', lambda ns: ns['tokens'] > 0 and ns['seconds'] > 0),
    ],
}


def check_live():
    print('Живой прогон на Ollama')
    if not server_up():
        fail('Ollama не отвечает на %s — запусти её' % OLLAMA)
        return
    try:
        import ollama  # noqa: F401
    except ImportError:
        sys.modules['ollama'] = http_ollama()
        print('  библиотеки ollama нет — прослойка через HTTP API')
    model = os.environ.get('AI_MODEL', build_ai.MODEL)
    for name, cells in build_ai.NOTEBOOKS.items():
        nb = build_ai.to_ipynb(cells)
        ns = {}
        for c in nb['cells']:
            if c['cell_type'] != 'code':
                continue
            tags = c['metadata'].get('tags', [])
            if 'setup' in tags or 'server' in tags:
                continue
            src = code_of(c).replace("MODEL = '%s'" % build_ai.MODEL, "MODEL = '%s'" % model)
            try:
                exec(compile(src, '%s:%s' % (name, c['id']), 'exec'), ns)
            except Exception as e:
                fail('%s, ячейка %s падает: %r' % (name, c['id'], e))
                break
        for label, ok in LIVE_EXPECT.get(name, []):
            try:
                good = ok(ns)
            except Exception as e:
                good = False
                label += ' (%r)' % e
            print('  %s %s: %s' % ('✓' if good else '✕', name, label))
            if not good:
                fail('%s: %s' % (name, label))
        print('  %s выполнен на модели %s' % (name, model))


if __name__ == '__main__':
    check_static()
    if '--live' in sys.argv:
        check_live()
    print('Ошибок нет' if not errors else 'Ошибок: %d' % len(errors))
    sys.exit(1 if errors else 0)
