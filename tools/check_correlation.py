"""Сверка: коэффициенты корреляции на странице viz/correlation должны совпадать с pandas.

Запуск:  pip install palmerpenguins pandas
         python tools/check_correlation.py
Выводит матрицу корреляций Пирсона (df.corr()) для четырёх числовых признаков — её показывает
таблица на странице, — и r для каждой пары отдельно по видам (переключатель «по видам»).
Конец скрипта открывает саму страницу и сверяет её расчёт (window.LESSON) с pandas / numpy.
"""
from palmerpenguins import load_penguins

df = load_penguins().drop(columns=['sex']).dropna().reset_index(drop=True)
cols = ['bill_length_mm', 'bill_depth_mm', 'flipper_length_mm', 'body_mass_g']
print(df[cols].corr().round(2).to_string())
for i, a in enumerate(cols):
    for b in cols[i + 1:]:
        per = ', '.join(f'{sp} {g[a].corr(g[b]):.2f}' for sp, g in df.groupby('species'))
        print(f'{a} × {b}: все {df[a].corr(df[b]):.2f} | {per}')

# ---- Числа из текстов страницы, карточки урока и мифов (catalog.js): разошлись — переписать тексты
from expect import expect, done, page_js
r = df[cols].corr()
expect('крыло × масса, r', round(r.loc['flipper_length_mm', 'body_mass_g'], 2), 0.87)
expect('длина × глубина клюва у всех, r', round(r.loc['bill_length_mm', 'bill_depth_mm'], 2), -0.24)
expect('длина × глубина клюва внутри видов — все r больше 0',
       all(g['bill_length_mm'].corr(g['bill_depth_mm']) > 0 for _, g in df.groupby('species')), True)

# ---- Расчёт самой страницы (JS) = pandas / numpy
import math
import numpy as np


def shown(r):   # как число r на экране: две цифры после точки, минус «−»
    s = f'{round(r, 2):.2f}'
    return '0.00' if s == '-0.00' else s.replace('-', '−')


# Все пары X × Y (обе таблицы и выпадающие списки), все пингвины и каждый вид: r, наклон линии тренда, её центр
for si, sp in enumerate([None, 'Adelie', 'Chinstrap', 'Gentoo']):
    g = df if sp is None else df[df['species'] == sp]
    for a in cols:
        for b in cols:
            js = page_js('correlation', f'LESSON.corr("{a}", "{b}", {"null" if sp is None else si - 1})')
            where = f'страница: {a} × {b}, {sp or "все"}'
            expect(f'{where}, r', js['r'], g[a].corr(g[b]), tol=1e-9)   # порядок сложения разный — допуск
            expect(f'{where}, r на экране', js['shown'], shown(g[a].corr(g[b])))
            k, c = np.polyfit(g[a], g[b], 1)
            expect(f'{where}, наклон линии тренда', js['k'], k, tol=1e-9 * max(1, abs(k)))
            expect(f'{where}, центр линии', (round(js['mx'], 9), round(js['my'], 9)), (round(g[a].mean(), 9), round(g[b].mean(), 9)))


def r_np(pts):
    return np.corrcoef([p['x'] for p in pts], [p['y'] for p in pts])[0, 1]


for name in ['line', 'cloud', 'down', 'arc', 'outlier']:
    js = page_js('correlation', f'LESSON.preset("{name}")')
    expect(f'страница: песочница «{name}», r', js['r'], r_np(js['pts']), tol=1e-9)

# Игра «Угадай r»: 50 случайных облаков (как round: rho от −0.95 до 0.95, своё зерно), все 41 положение ползунка
rng = np.random.default_rng(7)
guesses = [round(-1 + 0.05 * i, 2) for i in range(41)]
for _ in range(50):
    rho, seed = round(float(rng.uniform(-0.95, 0.95)), 6), int(rng.integers(1, 100000))
    js = page_js('correlation', f'LESSON.cloud({rho}, {seed})')
    r = r_np(js['pts'])
    expect(f'страница: игра, облако rho={rho} зерно {seed}, r', js['r'], r, tol=1e-9)
    rr = math.floor(r * 100 + 0.5) / 100
    want = [max(0, 100 - math.floor(abs(gs - rr) * 100 + 0.5)) for gs in guesses]
    got = page_js('correlation', f'{guesses}.map(gs => LESSON.grade(LESSON.cloud({rho}, {seed}).pts, gs).p)')
    expect(f'страница: игра, облако rho={rho} зерно {seed}, очки за 41 догадку', got, want)
done()
