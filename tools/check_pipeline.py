"""Сверка: точность конвейеров на странице viz/pipeline должна совпадать с sklearn.

Запуск:  pip install palmerpenguins scikit-learn
         python tools/check_pipeline.py
Признаки — длина клюва (мм) и масса (г): у них очень разный масштаб.
Для каждого конвейера выводит число правильных ответов на test (из 69):
  * KNN, K = 1..25: без масштаба, с Pipeline(StandardScaler, KNN), и с «утечкой» (scaler обучен на всех данных);
  * дерево, max_depth = 1..6: без масштаба и с масштабом.
Кросс-валидация (урок 10): верных в каждой из 5 частей train, как cross_val_score(cv=5);
настройки, где sklearn по частям зависит от разбора ничьих, должны совпасть со списком CV_TIES на странице.
Конец скрипта сверяет расчёт самой страницы (window.LESSON) со всеми этими числами.
"""
from pathlib import Path

from palmerpenguins import load_penguins
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

df = load_penguins().drop(columns=['sex']).dropna().reset_index(drop=True)
X = df[['bill_length_mm', 'body_mass_g']]
y = df['species']
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

sc = StandardScaler().fit(X_train)
print('StandardScaler на train: mean =', sc.mean_.round(4).tolist(), ' std =', sc.scale_.round(4).tolist())
leak = StandardScaler().fit(X)   # ОШИБКА: масштаб «подсмотрел» test
print('StandardScaler на всех:  mean =', leak.mean_.round(4).tolist(), ' std =', leak.scale_.round(4).tolist())


def score(model):
    return int((model.predict(X_test) == y_test).sum())


print('\nKNN:  K  без масштаба  Pipeline  утечка')
for k in range(1, 26):
    raw = KNeighborsClassifier(n_neighbors=k).fit(X_train, y_train)
    pipe = make_pipeline(StandardScaler(), KNeighborsClassifier(n_neighbors=k)).fit(X_train, y_train)
    lk = KNeighborsClassifier(n_neighbors=k).fit(leak.transform(X_train), y_train)
    leak_score = int((lk.predict(leak.transform(X_test)) == y_test).sum())
    print(f'     {k:2d}  {score(raw):12d}  {score(pipe):8d}  {leak_score:6d}')

print('\nДерево: max_depth  без масштаба  с масштабом')
for d in range(1, 7):
    raw = DecisionTreeClassifier(max_depth=d, random_state=42).fit(X_train, y_train)
    pipe = make_pipeline(StandardScaler(), DecisionTreeClassifier(max_depth=d, random_state=42)).fit(X_train, y_train)
    print(f'        {d}  {score(raw):12d}  {score(pipe):11d}')

# Игра на странице: конвейеры сравниваются на validation (train ещё раз поделён), test — один раз в конце
X_tr, X_val, y_tr, y_val = train_test_split(X_train, y_train, test_size=0.25, random_state=42)


def val_score(model):
    return int((model.fit(X_tr, y_tr).predict(X_val) == y_val).sum())


print(f'\nValidation (из {len(y_val)}), конвейер учится на {len(y_tr)} пингвинах:')
print('KNN:  K  без масштаба  Pipeline')
for k in range(1, 26):
    print(f'     {k:2d}  {val_score(KNeighborsClassifier(n_neighbors=k)):12d}  '
          f'{val_score(make_pipeline(StandardScaler(), KNeighborsClassifier(n_neighbors=k))):8d}')
print('Дерево: max_depth  без масштаба  с масштабом')
for d in range(1, 7):
    print(f'        {d}  {val_score(DecisionTreeClassifier(max_depth=d, random_state=42)):12d}  '
          f'{val_score(make_pipeline(StandardScaler(), DecisionTreeClassifier(max_depth=d, random_state=42))):11d}')

# Кросс-валидация на странице (урок 10): train делим на 5 частей как cross_val_score(cv=5) —
# StratifiedKFold без перемешивания; Pipeline учит масштаб заново внутри каждой части
from sklearn.model_selection import StratifiedKFold, cross_val_score

FOLDS = list(StratifiedKFold(5).split(X_train, y_train))


def cv_counts(model):
    out = []
    for fit_i, val_i in FOLDS:
        m = model.fit(X_train.iloc[fit_i], y_train.iloc[fit_i])
        out.append(int((m.predict(X_train.iloc[val_i]) == y_train.iloc[val_i]).sum()))
    return out


print('\nКросс-валидация (5 частей train), верных в каждой части из', [len(v) for _, v in FOLDS])
print('KNN:  K  без масштаба            Pipeline')
for k in range(1, 26):
    print(f'     {k:2d}  {cv_counts(KNeighborsClassifier(n_neighbors=k))}  '
          f'{cv_counts(make_pipeline(StandardScaler(), KNeighborsClassifier(n_neighbors=k)))}')
print('Дерево: max_depth  без масштаба  с масштабом')
for d in range(1, 7):
    print(f'        {d}  {cv_counts(DecisionTreeClassifier(max_depth=d, random_state=42))}  '
          f'{cv_counts(make_pipeline(StandardScaler(), DecisionTreeClassifier(max_depth=d, random_state=42)))}')

# ---- Числа из текстов страницы, карточки урока и мифов (catalog.js): разошлись — переписать тексты
from expect import expect, done, page_js
expect('std массы и длины клюва по train', (round(sc.scale_[1]), round(sc.scale_[0], 1)), (813, 5.5))
expect('средняя масса: train / все', (round(sc.mean_[1]), round(leak.mean_[1])), (4208, 4202))
raw5 = KNeighborsClassifier(n_neighbors=5).fit(X_train, y_train)
pipe5 = make_pipeline(StandardScaler(), KNeighborsClassifier(n_neighbors=5)).fit(X_train, y_train)
expect('K = 5 на test: без масштаба / с масштабом', (score(raw5), score(pipe5)), (54, 64))
expect('validation: KNN с масштабом K = 5 / дерево глубины 2',
       (val_score(make_pipeline(StandardScaler(), KNeighborsClassifier(n_neighbors=5))),
        val_score(DecisionTreeClassifier(max_depth=2, random_state=42))), (67, 63))
cv_raw5 = cv_counts(KNeighborsClassifier(n_neighbors=5))
cv_pipe5 = cv_counts(make_pipeline(StandardScaler(), KNeighborsClassifier(n_neighbors=5)))
expect('кросс-валидация K = 5: верных без масштаба / с масштабом (из 273)', (sum(cv_raw5), sum(cv_pipe5)), (209, 259))
expect('кросс-валидация K = 5: разброс частей без масштаба / с масштабом',
       ((min(cv_raw5), max(cv_raw5)), (min(cv_pipe5), max(cv_pipe5))), ((40, 45), (50, 54)))
from sklearn.dummy import DummyClassifier
pct = lambda c: round(100 * sum(x / len(v) for x, (_, v) in zip(c, FOLDS)) / 5)
cv_lazy = cv_counts(DummyClassifier(strategy='most_frequent'))
expect('кросс-валидация K = 5, % (как .mean()): без масштаба / с масштабом / «ленивая»',
       (pct(cv_raw5), pct(cv_pipe5), pct(cv_lazy)), (77, 95, 42))
expect('кросс-валидация = cross_val_score', round(cross_val_score(
    make_pipeline(StandardScaler(), KNeighborsClassifier(n_neighbors=5)), X_train, y_train, cv=5).mean() * 100), 95)
# Ничьи: где результат по частям зависит от algorithm у KNN или random_state у дерева, страница пишет об этом (CV_TIES)
import re
ties, VARIANTS = [], {}   # VARIANTS — все варианты sklearn по частям для каждой настройки
for sc_on in (0, 1):
    wrap = (lambda m: make_pipeline(StandardScaler(), m)) if sc_on else (lambda m: m)
    for k in range(1, 26):
        VARIANTS[f'knn {sc_on} {k}'] = {tuple(cv_counts(wrap(KNeighborsClassifier(n_neighbors=k, algorithm=a)))) for a in ('brute', 'kd_tree', 'ball_tree')}
    for d in range(1, 7):
        VARIANTS[f'tree {sc_on} {d}'] = {tuple(cv_counts(wrap(DecisionTreeClassifier(max_depth=d, random_state=rs)))) for rs in range(50)}
ties = [key for key, v in VARIANTS.items() if len(v) > 1]
page = open(Path(__file__).resolve().parent.parent / 'viz' / 'pipeline' / 'index.html', encoding='utf-8').read()
expect('настройки с ничьими в кросс-валидации = CV_TIES на странице', sorted(ties),
       sorted(re.findall(r"'([a-z]+ \d \d+)'", re.search(r'var CV_TIES = \[(.*?)\]', page).group(1))))
expect('размер train и частей', (len(y_train), [len(v) for _, v in FOLDS]), (273, [55, 55, 55, 54, 54]))
# ---- Расчёт самой страницы (JS) = sklearn
P = lambda js: page_js('pipeline', js)
for d1, a1 in ((sc, 'train'), (leak, 'all')):
    js = P(f'LESSON.scalers.{a1}')
    err = max(abs(js['x']['m'] - d1.mean_[0]), abs(js['x']['s'] - d1.scale_[0]), abs(js['y']['m'] - d1.mean_[1]), abs(js['y']['s'] - d1.scale_[1]))
    expect(f'страница: StandardScaler по {"train" if a1 == "train" else "всем данным"} (mean, std)', err, 0, tol=1e-9)


def leak_knn(k):
    m = KNeighborsClassifier(n_neighbors=k).fit(leak.transform(X_train), y_train)
    return int((m.predict(leak.transform(X_test)) == y_test).sum())


def knn(s, k, **kw):
    m = KNeighborsClassifier(n_neighbors=k, **kw)
    return make_pipeline(StandardScaler(), m) if s else m


def tree(s, d, **kw):
    m = DecisionTreeClassifier(max_depth=d, random_state=42, **kw)
    return make_pipeline(StandardScaler(), m) if s else m


for s_on in (False, True):
    name = 'с масштабом' if s_on else 'без масштаба'
    expect(f'страница: test, KNN {name}, K = 1…25', P(f'[...Array(25).keys()].map(i => LESSON.test({str(s_on).lower()}, false, "knn", i + 1))'),
           [score(knn(s_on, k).fit(X_train, y_train)) for k in range(1, 26)])
    expect(f'страница: test, дерево {name}, max_depth = 1…6', P(f'[...Array(6).keys()].map(i => LESSON.test({str(s_on).lower()}, false, "tree", i + 1))'),
           [score(tree(s_on, d).fit(X_train, y_train)) for d in range(1, 7)])
    expect(f'страница: validation, KNN {name}, K = 1…25', P(f'[...Array(25).keys()].map(i => LESSON.val({str(s_on).lower()}, "knn", i + 1))'),
           [val_score(knn(s_on, k)) for k in range(1, 26)])
    expect(f'страница: validation, дерево {name}, max_depth = 1…6', P(f'[...Array(6).keys()].map(i => LESSON.val({str(s_on).lower()}, "tree", i + 1))'),
           [val_score(tree(s_on, d)) for d in range(1, 7)])
    # Кросс-валидация по частям. Без ничьих у sklearn один вариант — страница должна совпасть точно.
    # С ничьими (CV_TIES) каждая часть страницы должна быть одним из вариантов sklearn для этой части.
    # Сравнивать пять частей разом нельзя: страница при ничьей всегда берёт первый признак, а sklearn
    # перебирает признаки в случайном порядке, общем для всех частей. Например, дерево глубины 6 с масштабом:
    # страница [50, 52, 53, 48, 46], каждая часть встречается у sklearn, но такой пятёрки нет и среди 300 random_state.
    for model, top in (('knn', 25), ('tree', 6)):
        js = P(f'[...Array({top}).keys()].map(i => LESSON.cv({str(s_on).lower()}, "{model}", i + 1))')
        bad = [p + 1 for p, parts in enumerate(js)
               if any(c not in {v[f] for v in VARIANTS[f'{model} {int(s_on)} {p + 1}']} for f, c in enumerate(parts))]
        expect(f'страница: кросс-валидация по частям, {model} {name}, все настройки (номера мимо sklearn)', bad, [])
expect('страница: test, KNN с утечкой, K = 1…25', P('[...Array(25).keys()].map(i => LESSON.test(true, true, "knn", i + 1))'),
       [leak_knn(k) for k in range(1, 26)])
expect('страница: «ленивая» в каждой части кросс-валидации', P('LESSON.cvLazy'), cv_lazy)
lazy_sp = y_train.value_counts().sort_index().idxmax()
expect('страница: «ленивая» модель', P('LESSON.lazy'), {'sp': lazy_sp, 'tr': int((y_train == lazy_sp).sum()), 'te': int((y_test == lazy_sp).sum())})
# Лучший по validation (итог игры): тот же порядок перебора — сначала с масштабом, KNN K = 1…25, потом дерево; при равенстве — первый
best = {'c': -1}
for s_on in (True, False):
    for model, top, mk in (('knn', 25, knn), ('tree', 6, tree)):
        for p in range(1, top + 1):
            c = val_score(mk(s_on, p))
            if c > best['c']:
                best = {'c': c, 'scaler': s_on, 'model': model, 'p': p}
js = P('LESSON.best')
expect('страница: лучший конвейер по validation (итог игры)',
       {'c': js['c'], 'scaler': js['cfg']['scaler'], 'model': js['cfg']['model'], 'p': js['cfg'].get('k', js['cfg'].get('d'))}, best)
done()
