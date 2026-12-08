"""Сверка: числа на странице viz/outliers должны совпадать с pandas.

Запуск:  pip install palmerpenguins pandas
         python tools/check_outliers.py
1) Выбросы: для каждого числового признака (342 пингвина) — среднее, медиана, квартили Q1 и Q3,
   границы «усов» Q1 − 1.5·IQR и Q3 + 1.5·IQR и сколько точек за ними. То же — с одним «великаном»
   (опечатка: значение первого пингвина × 10), как переключатель на странице,
   и для «маленькой группы» — первых 10 пингвинов.
2) Пропуски: сколько NaN в каждом столбце исходной таблицы и что дают три способа их обработать.
Конец скрипта открывает саму страницу и сверяет её расчёт (window.LESSON) с pandas / numpy.
"""
import pandas as pd
from palmerpenguins import load_penguins

raw = load_penguins().drop(columns=['year'])
df = raw.drop(columns=['sex']).dropna().reset_index(drop=True)
cols = ['bill_length_mm', 'bill_depth_mm', 'flipper_length_mm', 'body_mass_g']


def describe(s):
    q1, q3 = s.quantile(0.25), s.quantile(0.75)
    lo, hi = q1 - 1.5 * (q3 - q1), q3 + 1.5 * (q3 - q1)
    out = int(((s < lo) | (s > hi)).sum())
    return f'mean {s.mean():.1f}, median {s.median():g}, Q1 {q1:g}, Q3 {q3:g}, усы [{lo:g}; {hi:g}], выбросов {out}'


for c in cols:
    s = df[c]
    print(f'{c}: {describe(s)}')
    giant = pd.concat([s, pd.Series([s.iloc[0] * 10])], ignore_index=True)
    print(f'   + великан {s.iloc[0] * 10:g}: {describe(giant)}')
    h = s.head(10)   # «маленькая группа» на странице — первые 10 пингвинов таблицы
    hg = pd.concat([h, pd.Series([s.iloc[0] * 10])], ignore_index=True)
    print(f'   первые 10: mean {h.mean():.1f}, median {h.median():g} | + великан: mean {hg.mean():.1f}, median {hg.median():g}')

print('Пропуски:', dict(raw.isna().sum()))
print('Строк с хотя бы одним пропуском:', int(raw.isna().any(axis=1).sum()))
print('1) dropna():', raw.dropna().shape)
print('2) drop(sex).dropna():', raw.drop(columns=['sex']).dropna().shape)
filled = raw.copy()
for c in cols:
    filled[c] = filled[c].fillna(filled[c].mean())
filled['sex'] = filled['sex'].fillna(filled['sex'].mode()[0])
print('3) fillna (числа — средним, sex — самым частым):', filled.shape,
      f"среднее длины клюва {filled['bill_length_mm'].mean():.2f}, sex заполнен значением {raw['sex'].mode()[0]}")

# ---- Числа из текстов страницы, карточки урока и мифов (catalog.js): разошлись — переписать тексты
from expect import expect, done, page_js
expect('dropna() / drop(sex).dropna() / fillna, строк', (raw.dropna().shape[0], raw.drop(columns=['sex']).dropna().shape[0], filled.shape[0]), (333, 342, 344))
expect('строк с пропуском', int(raw.isna().any(axis=1).sum()), 11)
h = df['bill_length_mm'].head(10)
hg = pd.concat([h, pd.Series([df['bill_length_mm'].iloc[0] * 10])], ignore_index=True)
expect('первые 10, длина клюва + великан: среднее', (round(h.mean(), 1), round(hg.mean(), 1)), (38.7, 70.7))
expect('первые 10, длина клюва + великан: медиана', (round(h.median(), 2), round(hg.median(), 2)), (39.15, 39.2))

# ---- Расчёт самой страницы (JS) = pandas / numpy
import numpy as np


def ref_stats(vals):   # как describe() + усы boxplot: квартили — линейная интерполяция (по умолчанию в pandas)
    v = np.asarray(vals, dtype=float)
    q1, med, q3 = np.quantile(v, [0.25, 0.5, 0.75])
    lo, hi = q1 - 1.5 * (q3 - q1), q3 + 1.5 * (q3 - q1)
    inside = v[(v >= lo) & (v <= hi)]
    return dict(mean=v.mean(), median=med, q1=q1, q3=q3, lo=lo, hi=hi, wlo=inside.min(), whi=inside.max(), out=int(((v < lo) | (v > hi)).sum()))


def same_stats(got, want, scale):   # дроби — с допуском: сумма для среднего идёт в другом порядке
    return all(got[k] == want[k] if k == 'out' else abs(got[k] - want[k]) <= 1e-9 * scale for k in want)


assert pd.Series([1.0, 2, 3, 10]).quantile(0.25) == np.quantile([1.0, 2, 3, 10], 0.25)   # numpy = pandas по умолчанию
for c in cols:
    rg = page_js('outliers', f'LESSON.slider("{c}")')
    expect(f'страница: {c}, ползунок великана и его начало', (rg['min'], rg['max'], rg['giant']), (df[c].min(), df[c].max() * 10, df[c].iloc[0] * 10))
    # Все положения ползунка (как браузер: min + k·step), плюс «без великана» и стартовое значение
    n_pos = int(round((rg['max'] - rg['min']) / rg['step'])) + 1
    giants = [None, rg['giant']] + [round(rg['min'] + k * rg['step'], 4) for k in range(n_pos) if rg['min'] + k * rg['step'] <= rg['max'] + 1e-9]
    for group, s in (('ten', df[c].head(10)), ('all', df[c])):
        got = page_js('outliers', f'{["null" if g is None else g for g in giants]}'.replace("'null'", 'null') + f'.map(g => LESSON.stats("{c}", "{group}", g))')
        bad = [g for g, js in zip(giants, got) if not same_stats(js, ref_stats(list(s) + ([] if g is None else [g])), rg['max'])]
        expect(f'страница: {c}, {"первые 10" if group == "ten" else "все 342"}, статистика при {len(giants)} положениях великана, не совпало', bad, [])

miss = page_js('outliers', 'LESSON.miss')
expect('страница: пропуски, столбцы таблицы', miss['cols'], list(raw.columns))
expect('страница: пропуски по столбцам', miss['counts'], [int(v) for v in raw.isna().sum()])
expect('страница: строк с пропуском', miss['missRows'], int(raw.isna().any(axis=1).sum()))
expect('страница: строк после dropna() / drop(sex).dropna() / fillna',
       [page_js('outliers', f'LESSON.rowsLeft("{s}")') for s in ('drop', 'dropcol', 'fill')], [raw.dropna().shape[0], df.shape[0], filled.shape[0]])
for k, c in zip((2, 3, 4, 5), cols):
    expect(f'страница: fillna, среднее {c}', miss['means'][str(k)], raw[c].mean(), tol=1e-9 * raw[c].mean())
expect('страница: fillna, самое частое sex', miss['mode'], raw['sex'].mode()[0])
done()
