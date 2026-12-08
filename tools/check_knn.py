"""Сверка: точность KNN на сайте (viz/knn) должна совпадать с sklearn.

Запуск:  pip install palmerpenguins scikit-learn
         python tools/check_knn.py
Выводит точность (из 69 тестовых пингвинов) для K = 1..25 без масштаба и с StandardScaler.
Те же числа должна показывать панель «Точность на новых пингвинах» на странице KNN —
это проверяет конец скрипта: открывает страницу (Playwright) и вызывает её расчёт (window.LESSON).
"""
from palmerpenguins import load_penguins
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

df = load_penguins().drop(columns=['sex']).dropna().reset_index(drop=True)
X = df[['bill_length_mm', 'bill_depth_mm']]
y = df['species']
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

ACC = {}
for scaled in (False, True):
    print('С масштабом' if scaled else 'Без масштаба')
    for k in range(1, 26):
        model = KNeighborsClassifier(n_neighbors=k)
        if scaled:
            model = make_pipeline(StandardScaler(), model)
        model.fit(X_train, y_train)
        correct = int((model.predict(X_test) == y_test).sum())
        print(f'  K={k:2d}: {correct}/{len(y_test)}')
        ACC[scaled, k] = correct

# ---- Числа из текстов страницы, карточки урока и мифов (catalog.js): разошлись — переписать тексты
from expect import expect, done, page_js
# Известное исключение (CLAUDE.md): с масштабом при K = 7 сайт показывает 68, sklearn — 67 (ничья на границе K)
expect('без масштаба, K = 1…25', [ACC[False, k] for k in range(1, 26)], [66, 68] + [67] * 23)
expect('с масштабом, K = 1…25', [ACC[True, k] for k in range(1, 26)],
       [65, 68, 68, 68, 67, 68, 67, 68, 68, 68, 68, 68, 68, 68, 68, 68, 68, 68, 67, 68, 67, 68, 67, 68, 67])

# ---- Расчёт самой страницы (JS) = sklearn
for scaled in (False, True):
    got = page_js('knn', f'[...Array(25).keys()].map(i => LESSON.correct(i + 1, {str(scaled).lower()}))')
    want = [ACC[scaled, k] for k in range(1, 26)]
    if scaled:
        want[6] = 68   # то самое исключение K = 7
    expect(f'страница: {"с масштабом" if scaled else "без масштаба"}, K = 1…25', got, want)
expect('страница: «ленивая» модель', page_js('knn', 'LESSON.lazy'),
       {'sp': y_train.value_counts().idxmax(), 'correct': int((y_test == y_train.value_counts().idxmax()).sum()), 'n': len(y_test)})

# ---- Игра (REVIEW4 L8): раунды у границы видов. «Спорный» — при K = 5 голоса не 5 : 0 или K = 1 и K = 15 отвечают
# по-разному; «у границы» — среди 15 соседей есть чужой вид. В игре из 10 раундов — 2 спорных и ещё 2 у границы (остальные 6 случайные — среди них бывают и такие)
from collections import Counter
for scaled in (False, True):
    knn = KNeighborsClassifier(n_neighbors=15)
    pre = make_pipeline(StandardScaler(), knn) if scaled else knn
    pre.fit(X_train, y_train)
    Xq = pre[:-1].transform(X_test) if scaled else X_test
    nb = knn.kneighbors(Xq, 15, return_distance=False)
    yt = y_train.to_numpy()
    def top(r, k): return Counter(yt[r[:k]]).most_common(1)[0]
    p1 = KNeighborsClassifier(n_neighbors=1)
    p1 = (make_pipeline(StandardScaler(), p1) if scaled else p1).fit(X_train, y_train).predict(X_test)
    border = [top(r, 5)[1] < 5 or p1[i] != top(r, 15)[0] for i, r in enumerate(nb)]
    near = [not b and top(r, 15)[1] < 15 for b, r in zip(border, nb)]
    got = page_js('knn', f'LESSON.border({str(scaled).lower()})')
    name = 'с масштабом' if scaled else 'без масштаба'
    expect(f'игра, {name}: спорных и у границы в test', [got['border'], got['near']], [sum(border), sum(near)])
    expect(f'игра, {name}: в 10 раундах не меньше 2 спорных и 4 у границы', [got['pool'], got['poolBorder'] >= 2, got['poolNear'] >= 4], [10, True, True])
done()
