"""Сверка: страница viz/boosting (бустинг, урок 9 по желанию) считает как sklearn.

Запуск:  pip install palmerpenguins scikit-learn playwright
         python tools/check_boosting.py
Угадываем массу (body_mass_g) по одному признаку — глубине клюва или длине крыла.
Бустинг = GradientBoostingRegressor(max_depth=1, random_state=0): деревья с одним вопросом.
Учёба — 204 пингвина, validation — 69 (как на страницах уроков 6 и 9), экзамен — бустинг учится на всех 273
и проверяется на 69 test.
Скрипт печатает ошибки, сверяет числа из текстов страницы и мифов (catalog.js) и открывает саму страницу:
пороги и листья всех 200 деревьев, ошибки на учёбе / validation / test, прямая и «все весят среднее»,
варианты игры (ложные черты честно хуже настоящей).
"""
import numpy as np
from palmerpenguins import load_penguins
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error as mae
from sklearn.model_selection import train_test_split

from expect import done, expect, page_js

df = load_penguins().drop(columns=['sex']).dropna().reset_index(drop=True)
FEATS = {'depth': 'bill_depth_mm', 'flip': 'flipper_length_mm'}
LRS = [0.1, 0.3, 1]
N = 200
y = df['body_mass_g']


def split(col):
    X = df[[col]]
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=42)
    X_l, X_v, y_l, y_v = train_test_split(X_tr, y_tr, test_size=0.25, random_state=42)
    return X_tr, X_te, y_tr, y_te, X_l, X_v, y_l, y_v


def gb(lr, n):
    return GradientBoostingRegressor(max_depth=1, learning_rate=lr, n_estimators=n, random_state=0)


def staged(model, X, yy, init):
    return [mae(yy, np.full(len(yy), init))] + [mae(yy, p) for p in model.staged_predict(X)]


R = {}   # (признак, шаг) → кривые и модели sklearn
for f, col in FEATS.items():
    X_tr, X_te, y_tr, y_te, X_l, X_v, y_l, y_v = split(col)
    lin_v = LinearRegression().fit(X_l, y_l)
    lin_t = LinearRegression().fit(X_tr, y_tr)
    R[f, 'ref'] = {'val_line': mae(y_v, lin_v.predict(X_v)), 'val_mean': mae(y_v, np.full(len(y_v), y_l.mean())),
                   'test_line': mae(y_te, lin_t.predict(X_te)), 'test_mean': mae(y_te, np.full(len(y_te), y_tr.mean()))}
    print(f'{col}: прямая — validation {R[f, "ref"]["val_line"]:.1f}, test {R[f, "ref"]["test_line"]:.1f}; '
          f'среднее — validation {R[f, "ref"]["val_mean"]:.1f}, test {R[f, "ref"]["test_mean"]:.1f}')
    for lr in LRS:
        m = gb(lr, N).fit(X_l, y_l)
        full = gb(lr, N).fit(X_tr, y_tr)
        lc, vc = staged(m, X_l, y_l, y_l.mean()), staged(m, X_v, y_v, y_l.mean())
        tc = staged(full, X_te, y_te, y_tr.mean())
        b = int(np.argmin(vc))
        R[f, lr] = {'m': m, 'learn': lc, 'val': vc, 'test': tc, 'best': b}
        print(f'  шаг {lr}: учёба 1 → {lc[1]:.1f}, 200 → {lc[N]:.1f}; validation 10 → {vc[10]:.1f}, лучшее {vc[b]:.1f} '
              f'при {b} деревьях, 200 → {vc[N]:.1f}; test при {b} → {tc[b]:.1f}')

# ---- Числа из текстов страницы и мифов (catalog.js): разошлись — переписать тексты
d1, d3, d10 = R['depth', 0.1], R['depth', 0.3], R['depth', 1]
t0 = d1['m'].estimators_[0, 0].tree_
_, _, _, _, _, _, y_l, _ = split('bill_depth_mm')
expect('старт: среднее учёбы, г', round(y_l.mean()), 4170)
expect('первое дерево: порог глубины клюва, мм', round(float(t0.threshold[0]), 2), 16.45)
expect('первое дерево: слева занижен на, г', round(float(t0.value[1].ravel()[0])), 743)
expect('первое дерево: справа завышен на, г', round(float(-t0.value[2].ravel()[0])), 388)
expect('шаг 1: лучшее на validation, г', round(d10['val'][d10['best']], 1), 484.1)
expect('шаг 1: лучшее число деревьев', d10['best'], 14)
expect('шаг 1: validation при 200 деревьях, г', round(d10['val'][N], 1), 514.8)
expect('шаг 1: учёба при 1 дереве, г', round(d10['learn'][1], 1), 420.8)
expect('шаг 1: учёба при 200 деревьях, г', round(d10['learn'][N], 1), 351.6)
expect('10 деревьев: шаг 1 на validation, г', round(d10['val'][10], 1), 484.9)
expect('10 деревьев: шаг 0.1 на validation, г', round(d1['val'][10], 1), 549.1)
expect('140 деревьев: шаг 0.1 на validation, г', round(d1['val'][140], 1), 485.3)
expect('шаг 0.1: к 200 деревьям validation почти не растёт (≤ 2 г от лучшего)', d1['val'][N] - d1['val'][d1['best']] <= 2, True)
expect('глубина клюва: бустинг на validation ≈ 484 (лучшее при любом шаге, 484–486)',
       all(484 <= R['depth', lr]['val'][R['depth', lr]['best']] <= 486 for lr in LRS), True)
expect('глубина: прямая на validation, г', round(R['depth', 'ref']['val_line'], 1), 634.3)
expect('крыло: прямая на validation, г', round(R['flip', 'ref']['val_line'], 1), 309.6)
expect('крыло: бустинг в лучшем случае на validation, г', round(min(R['flip', lr]['val'][R['flip', lr]['best']] for lr in LRS), 1), 298.2)
expect('крыло: бустинг 298–305 при любом шаге', all(298 <= R['flip', lr]['val'][R['flip', lr]['best']] <= 305 for lr in LRS), True)
expect('экзамен: шаг 0.3 — лучшее число деревьев', d3['best'], 48)
expect('экзамен: шаг 0.3, 48 деревьев — MAE на test, г', round(d3['test'][48], 1), 377.2)
expect('экзамен: прямая на test (глубина), г', round(R['depth', 'ref']['test_line'], 1), 544.1)
expect('экзамен: «все весят среднее» на test, г', round(R['depth', 'ref']['test_mean']), 624)

# ---- Расчёт самой страницы (JS) = sklearn
bad = []
for f, col in FEATS.items():
    ref = page_js('boosting', f'LESSON.refs("{f}")')
    for k_js, k_py in (('val', 'val'), ('test', 'test')):
        for what in ('line', 'mean'):
            if abs(ref[k_js][what] - R[f, 'ref'][f'{k_py}_{what}']) > 1e-6:
                bad.append(f'{f}: {what} на {k_js}')
    for lr in LRS:
        r = R[f, lr]
        js = page_js('boosting', f'LESSON.trees("{f}", {lr})')
        if abs(js['init'] - r['m'].init_.constant_.ravel()[0]) > 1e-9:
            bad.append(f'{f} {lr}: старт')
        for k, est in enumerate(r['m'].estimators_[:, 0]):
            tr, t = est.tree_, js['trees'][k]
            if tr.node_count != 3 or abs(t['t'] - tr.threshold[0]) > 1e-4 or abs(t['l'] - tr.value[1].ravel()[0]) > 1e-6 \
                    or abs(t['r'] - tr.value[2].ravel()[0]) > 1e-6:
                bad.append(f'{f} {lr}: дерево {k + 1}: страница {t}, sklearn {tr.threshold[0]:.4f} {tr.value[1].ravel()[0]:.3f} {tr.value[2].ravel()[0]:.3f}')
                break
        cur = page_js('boosting', f'LESSON.curves("{f}", {lr})')
        ex = page_js('boosting', f'LESSON.exam("{f}", {lr})')
        for name, a, b in (('учёба', cur['learn'], r['learn']), ('validation', cur['val'], r['val']), ('экзамен', ex, r['test'])):
            worst = max(abs(u - v) for u, v in zip(a, b))
            if len(a) != N + 1 or worst > 1e-6:
                bad.append(f'{f} {lr}: {name}, расхождение {worst:.2e}')
expect('страница: деревья, ошибки и экзамен = GradientBoostingRegressor — не совпало', bad, [])

# Игра: настоящий порог среди вариантов, ложные — с разницей ошибок не больше половины лучшей и не ближе 1/8 оси
unfair, missing = [], []
for f in FEATS:
    for lr in LRS:
        for k in range(16):
            g = page_js('boosting', f'LESSON.game("{f}", {lr}, {k}, {k + 7})')
            if g is None:
                continue
            ts = [o['t'] for o in g['opts']]
            if g['tree'] not in ts or sum(o['ratio'] > 0.5 + 1e-12 for o in g['opts']) != 1 or len(set(ts)) != 3:
                unfair.append((f, lr, k))
    for seed in range(20):
        if any(r is None for r in page_js('boosting', f'LESSON.rounds("{f}", {seed})')):
            missing.append((f, seed))
expect('игра: варианты честные (верный один, ложные явно хуже)', unfair, [])
expect('игра: все 10 раундов собираются (20 зёрен, оба признака)', missing, [])
done()
