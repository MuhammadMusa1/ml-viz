"""Сверка: дерево решений на странице viz/tree должно совпадать с sklearn.

Запуск:  pip install palmerpenguins scikit-learn
         python tools/check_tree.py
Для max_depth = 1..6 выводит точность на train (из 273) и test (из 69)
и сами вопросы дерева (признак и порог) — их же рисует страница в кнопке «Пусть построит модель».
Признаки — длина и глубина клюва, без масштабирования (дереву масштаб не нужен).
"""
from palmerpenguins import load_penguins
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier, export_text

df = load_penguins().drop(columns=['sex']).dropna().reset_index(drop=True)
X = df[['bill_length_mm', 'bill_depth_mm']]
y = df['species']
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

TT = {}
for depth in range(1, 7):
    model = DecisionTreeClassifier(criterion='gini', max_depth=depth, random_state=42)
    model.fit(X_train, y_train)
    tr = int((model.predict(X_train) == y_train).sum())
    te = int((model.predict(X_test) == y_test).sum())
    TT[depth] = (tr, te)
    print(f'max_depth={depth}: train {tr}/{len(y_train)}, test {te}/{len(y_test)}, листьев {model.get_n_leaves()}')
    if depth <= 2:
        print(export_text(model, feature_names=list(X.columns), decimals=2))

# ---- Подбор глубины честно (урок 7, режим «Пусть построит модель»): train ещё раз делим на «учёбу» и validation,
# как на уроке 6. Дерево той же глубины учится на 204 и отвечает на 69 отложенных; test — только «Сдать экзамен».
X_tr, X_val, y_tr, y_val = train_test_split(X_train, y_train, test_size=0.25, random_state=42)
VAL = {}
print(f'\nValidation (дерево учится на {len(y_tr)}, проверка на {len(y_val)}):')
for depth in range(1, 7):
    m = DecisionTreeClassifier(criterion='gini', max_depth=depth, random_state=42).fit(X_tr, y_tr)
    VAL[depth] = int((m.predict(X_val) == y_val).sum())
    print(f'  max_depth={depth}: validation {VAL[depth]}/{len(y_val)}')

# ---- Числа из текстов страницы, карточки урока и мифов (catalog.js): разошлись — переписать тексты
from expect import expect, done
expect('train / test при глубине 1…6', [TT[d] for d in range(1, 7)],
       [(206, 53), (256, 64), (256, 64), (268, 67), (269, 67), (271, 67)])
expect('validation при глубине 1…6', [VAL[d] for d in range(1, 7)], [52, 63, 63, 63, 66, 66])
done()
