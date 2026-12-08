"""Сверка: цифры на странице viz/dataset должны совпадать с pandas.

Запуск:  pip install palmerpenguins pandas
         python tools/check_dataset.py
Показывает то же, что панель страницы: размер таблицы, сколько каких видов и островов,
минимум, максимум и среднее для числовых столбцов, первые строки и размеры X и y.
Столбец year (год измерения) на странице не показан — для задач курса он не нужен.
Конец скрипта открывает саму страницу и сверяет её расчёт (window.LESSON) с pandas / numpy.
"""
from palmerpenguins import load_penguins

raw = load_penguins()
print(f'Исходная таблица: {raw.shape[0]} строк × {raw.shape[1]} столбцов')
df = raw.drop(columns=['sex']).dropna().reset_index(drop=True)
print(f'После drop(sex) и dropna: {df.shape[0]} строк × {df.shape[1]} столбцов')
print(df.head(3).to_string())
for col in ['species', 'island']:
    print(col, dict(df[col].value_counts().sort_index()))
for col in ['bill_length_mm', 'bill_depth_mm', 'flipper_length_mm', 'body_mass_g']:
    s = df[col]
    print(f'{col}: min {s.min():g}, max {s.max():g}, mean {s.mean():.1f}')
X, y = df.drop(columns=['species', 'year']), df['species']   # год измерения на странице не показываем
print(f'X: {X.shape}, y: {y.shape}')

# ---- Числа из текстов страницы, карточки урока и мифов (catalog.js): разошлись — переписать тексты
from expect import expect, done, page_js
expect('строк в исходной таблице', raw.shape[0], 344)
expect('строк после drop(sex) и dropna', df.shape[0], 342)
expect('виды Adelie / Chinstrap / Gentoo', tuple(int(v) for v in df['species'].value_counts().sort_index()), (151, 68, 123))
expect('острова Biscoe / Dream / Torgersen', tuple(int(v) for v in df['island'].value_counts().sort_index()), (167, 124, 51))

# ---- Расчёт самой страницы (JS) = pandas / numpy
import numpy as np
from pandas.api.types import is_numeric_dtype

SPECIES = ['Adelie', 'Chinstrap', 'Gentoo']
COLS = ['species', 'island', 'bill_length_mm', 'bill_depth_mm', 'flipper_length_mm', 'body_mass_g']
expect('страница: строк и признаков (X.shape)', (page_js('dataset', 'LESSON.rows'), page_js('dataset', 'LESSON.features')), X.shape)
expect('страница: таблица строка в строку', page_js('dataset', f'[...Array({len(df)}).keys()].map(LESSON.row)'),
       df[COLS].values.tolist())
for col in COLS:
    js = page_js('dataset', f'LESSON.column("{col}")')
    s = df[col]
    expect(f'страница: {col} — число (регрессия) или категория (классификация)', js['num'], is_numeric_dtype(s))
    if js['num']:
        st = js['stats']
        expect(f'страница: {col}, min и max', (st['min'], st['max']), (s.min(), s.max()))
        expect(f'страница: {col}, среднее', st['mean'], s.mean(), tol=1e-9)   # порядок сложения у JS и pandas разный
        edges = np.histogram_bin_edges(s, bins=12)
        expect(f'страница: {col}, края 12 корзин', max(abs(a - b) for a, b in zip(js['edges'], edges)), 0, tol=1e-9)
        want = np.array([np.histogram(s[df['species'] == sp], bins=edges)[0] for sp in SPECIES]).T.tolist()
    else:
        counts = s.value_counts().sort_index()
        expect(f'страница: {col}, сколько каких', js['stats']['counts'], {k: int(v) for k, v in counts.items()})
        expect(f'страница: {col}, столбики по порядку', js['labels'], list(counts.index))
        want = [[int(((s == v) & (df['species'] == sp)).sum()) for sp in SPECIES] for v in counts.index]
    expect(f'страница: {col}, гистограмма по видам', js['bins'], want)
done()
