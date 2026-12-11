"""Сверка демо-страницы demo/index.html («Как машина учится думать») с sklearn и Python.

Страница считает всё сама в браузере; window.DEMO отдаёт те же функции, что рисуют экран.
Проверяем:
  * KNN (K = 5, длина и глубина клюва, масштаб по train) на test — как в sklearn;
  * «ленивая» модель (самый частый вид train) на train и test;
  * мини-языковая модель: слова, пары и тройки «слова → следующее слово» — как счёт на Python
    по тому же тексту (JSON между метками data:start / data:end), и вероятности с температурой;
  * нейросеть: за 400 шагов ошибка падает, сеть заметно лучше «ленивой» модели на train и test.
Числа, которые цитируют тексты страницы, закреплены через expect().
Запуск: python tools/check_demo.py  (нужен Playwright с Chromium)
"""
import atexit
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

import pandas as pd
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split

from expect import done, expect

ROOT = Path(__file__).resolve().parent.parent
PAGE = ROOT / 'demo' / 'index.html'
html = PAGE.read_text(encoding='utf-8')
corpus = json.loads(html.split('/* data:start */')[1].split('/* data:end */')[0])['text']

# ---------- sklearn: KNN и «ленивая» модель ----------
df = pd.read_csv(ROOT / 'data' / 'penguins.csv').drop(columns=['sex']).dropna().reset_index(drop=True)
X = df[['bill_length_mm', 'bill_depth_mm']]
y = df['species']
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=42)
knn_ok = {}
for algo in ('auto', 'brute', 'kd_tree', 'ball_tree'):
    m = make_pipeline(StandardScaler(), KNeighborsClassifier(n_neighbors=5, algorithm=algo)).fit(X_tr, y_tr)
    knn_ok[algo] = int((m.predict(X_te) == y_te).sum())
assert len(set(knn_ok.values())) == 1, f'KNN зависит от algorithm: {knn_ok}'
SK_KNN = knn_ok['auto']
lazy = y_tr.value_counts().sort_index().idxmax()
SK_LAZY_TEST = int((y_te == lazy).sum())
SK_LAZY_TRAIN = int((y_tr == lazy).sum())
print(f'sklearn: KNN K=5 на test {SK_KNN}/{len(y_te)}, «ленивая» ({lazy}) train {SK_LAZY_TRAIN}/{len(y_tr)}, test {SK_LAZY_TEST}/{len(y_te)}')

# ---------- Python: мини-языковая модель ----------
def tokenize(text):
    toks = re.findall(r'[a-zа-яё0-9]+(?:-[a-zа-яё0-9]+)*|[.!?]', text.lower())
    return ['.' if t in '.!?' else t for t in toks]

toks = ['.'] + tokenize(corpus)
if toks[-1] != '.':
    toks.append('.')
one, two = defaultdict(Counter), defaultdict(Counter)
for i in range(1, len(toks)):
    one[toks[i - 1]][toks[i]] += 1
    if i >= 2:
        two[toks[i - 2] + ' ' + toks[i - 1]][toks[i]] += 1
PY_WORDS = sum(t != '.' for t in toks[1:])
PY_PAIRS = sum(len(c) for c in one.values())
PY_TRIPLES = sum(len(c) for c in two.values())
print(f'Python: мини-модель прочитала {PY_WORDS} слов, пар {PY_PAIRS}, троек {PY_TRIPLES}')


def py_probs(counts, temp):
    items = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))
    if temp < 0.05:
        return [(w, c, 1.0 if i == 0 else 0.0) for i, (w, c) in enumerate(items)]
    ws = [c ** (1 / temp) for _, c in items]
    s = sum(ws)
    return [(w, c, v / s) for (w, c), v in zip(items, ws)]


# ---------- Страница ----------
from playwright.sync_api import sync_playwright

pw = sync_playwright().start()
browser = pw.chromium.launch()
atexit.register(lambda: (browser.close(), pw.stop()))
pg = browser.new_page()
errors = []
pg.on('pageerror', lambda e: errors.append(str(e)))
pg.goto(PAGE.as_uri())
pg.wait_for_function('window.DEMO')
assert not errors, f'ошибка JS: {errors[0]}'
js = pg.evaluate

expect('KNN K=5 на test: страница = sklearn', js('DEMO.knnTestCorrect(5)'), SK_KNN)
expect('«ленивая» на test: страница = sklearn', js('DEMO.lazyTest()'), SK_LAZY_TEST)
expect('«ленивая» на train: страница = sklearn', js('DEMO.lazyTrain()'), SK_LAZY_TRAIN)
cnt = js('DEMO.counts')
expect('пингвинов всего', cnt['all'], len(df))
expect('пингвинов train', cnt['train'], len(y_tr))
expect('пингвинов test', cnt['test'], len(y_te))
expect('токены страницы = Python', js('DEMO.tokenize(%s).length' % json.dumps(corpus)), len(tokenize(corpus)))

lmc = js('DEMO.lmCounts()')
expect('слов в тексте мини-модели', lmc['words'], PY_WORDS)
expect('пар слов', lmc['pairs'], PY_PAIRS)
expect('троек слов', lmc['triples'], PY_TRIPLES)
bad = [k for k in one if dict(one[k]) != lmc['one'].get(k)] + [k for k in two if dict(two[k]) != lmc['two'].get(k)]
expect('счётчики пар и троек совпадают', len(bad), 0)

# Вероятности следующего слова: кнопки-примеры страницы и разные температуры
for start in ('модель учится', 'пингвин', 'большая модель', 'нейросеть', ''):
    t = tokenize(start)
    full = ['.'] + t
    b, a = full[-1], full[-2] if len(full) >= 2 else None
    if b == '.':
        counts, kind = one['.'], 'start'
    elif a and a != '.' and (a + ' ' + b) in two:
        counts, kind = two[a + ' ' + b], 'two'
    else:
        counts, kind = one[b], 'one/oneOnly'
    for temp in (0, 0.5, 1, 1.5):
        got = js('DEMO.probs(%s, %s)' % (json.dumps(t), temp))
        want = py_probs(counts, temp)
        same = len(got['p']) == len(want) and all(g['w'] == w and abs(g['p'] - p) < 1e-9 for g, (w, _, p) in zip(got['p'], want))
        expect(f'вероятности после «{start}» при T={temp}', same, True)
    if kind != 'one/oneOnly':
        expect(f'контекст после «{start}»', got['kind'], kind)
expect('незнакомое слово', js('DEMO.probs(["дракон"], 1).kind'), 'unknown')

# Нейросеть: настоящее обучение, результат зависит от случайного старта
for seed in (7, 8, 9, 10, 11):
    r = js(f'DEMO.nnRun({seed}, 400)')
    print(f'нейросеть seed={seed}: loss {r["first"]:.3f} → {r["last"]:.3f}, train {r["train"]}/{len(y_tr)}, test {r["test"]}/{len(y_te)}')
    expect(f'seed {seed}: ошибка падает', r['last'] < r['first'] / 5, True)
    expect(f'seed {seed}: train лучше «ленивой»', r['train'] > SK_LAZY_TRAIN + 100, True)
    expect(f'seed {seed}: test лучше «ленивой»', r['test'] > SK_LAZY_TEST + 20, True)

# Числа в текстах страницы
text = html.split('var STR')[1].split('/* data:start */')[0]
expect('«342 пингвина» в текстах', '342 пингвина' in text, len(df) == 342)
expect('«273 пингвина train» в текстах', text.count('273 пингвина'), 2)
expect('«69 спрятаны» в текстах', '69 спрятаны' in text and len(y_te) == 69, True)
expect('«ленивая» = Adelie в подписи', '(всегда ' + lazy + ')' in text, True)
expect('шагов обучения в подсказке = MAX_STEPS', 'MAX_STEPS = 400' in html and "T('epochNote', { n: 400 })" in html, True)

done()
