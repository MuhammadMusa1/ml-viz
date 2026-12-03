"""Сверка: случайный лес на странице viz/forest должен совпадать с sklearn.

Запуск:  pip install palmerpenguins scikit-learn
         python tools/check_forest.py
Признаки — длина и глубина клюва. Выводит:
  * точность на test каждого из 100 деревьев (дерево №k на странице = model.estimators_[k-1]);
  * точность на test леса из N деревьев для N = 1..100 (ползунок «Деревьев в лесу»).
Страница строит те же деревья сама: повторяет генератор случайных чисел numpy и алгоритм sklearn.
"""
import numpy as np
from palmerpenguins import load_penguins
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split

df = load_penguins().drop(columns=['sex']).dropna().reset_index(drop=True)
X = df[['bill_length_mm', 'bill_depth_mm']]
y = df['species']
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

full = RandomForestClassifier(n_estimators=100, random_state=42).fit(X_train, y_train)
y_test_idx = np.searchsorted(full.classes_, y_test)
per_tree = [int((t.predict(X_test.values) == y_test_idx).sum()) for t in full.estimators_]
print(f'Деревья по отдельности (из {len(y_test)}):')
for k in range(0, 100, 10):
    print('  №{:<3d}'.format(k + 1) + ' '.join(f'{c:3d}' for c in per_tree[k:k + 10]))
print(f'  от {min(per_tree)} до {max(per_tree)}, в среднем {np.mean(per_tree):.1f}')

print(f'Лес из N деревьев (из {len(y_test)}):')
row = []
for n in range(1, 101):
    # Лес из N деревьев с random_state=42 — это первые N деревьев большого леса
    m = RandomForestClassifier(n_estimators=n, random_state=42).fit(X_train, y_train)
    row.append(f'{n}:{int((m.predict(X_test) == y_test).sum())}')
    if n % 10 == 0:
        print('  ' + ' '.join(row)); row = []

# ---- Подбор числа деревьев честно (урок 9): лес учится на 204 «учёбы», проверка на 69 validation, как на уроке 6.
# Test страница показывает только после «Сдать экзамен».
X_tr, X_val, y_tr, y_val = train_test_split(X_train, y_train, test_size=0.25, random_state=42)
small = RandomForestClassifier(n_estimators=100, random_state=42).fit(X_tr, y_tr)
y_val_idx = np.searchsorted(small.classes_, y_val)
VAL_TREE = [int((t.predict(X_val.values) == y_val_idx).sum()) for t in small.estimators_]
VAL_FOREST = {}
for n in range(1, 101):
    VAL_FOREST[n] = int((RandomForestClassifier(n_estimators=n, random_state=42).fit(X_tr, y_tr).predict(X_val) == y_val).sum())
print(f'\nValidation (лес учится на {len(y_tr)}, проверка на {len(y_val)}):')
print('  деревья: от {} до {}'.format(min(VAL_TREE), max(VAL_TREE)))
print('  лес: ' + ' '.join(f'{n}:{VAL_FOREST[n]}' for n in (1, 2, 3, 5, 10, 20, 50, 100)))

# ---- Числа из текстов страницы, карточки урока и мифов (catalog.js): разошлись — переписать тексты
from expect import expect, done
expect('отдельные деревья: от / до / среднее', (min(per_tree), max(per_tree), round(float(np.mean(per_tree)), 1)), (59, 68, 64.5))
expect('лес из 100 деревьев на test', int((full.predict(X_test) == y_test).sum()), 66)
expect('validation: лес 1 / 10 / 100 деревьев', (VAL_FOREST[1], VAL_FOREST[10], VAL_FOREST[100]), (66, 68, 68))
expect('validation: отдельные деревья от / до', (min(VAL_TREE), max(VAL_TREE)), (58, 68))
done()
