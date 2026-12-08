"""Сверка: дерево решений на странице viz/tree должно совпадать с sklearn.

Запуск:  pip install palmerpenguins scikit-learn
         python tools/check_tree.py
Для max_depth = 1..6 выводит точность на train (из 273) и test (из 69)
и сами вопросы дерева (признак и порог) — их же рисует страница в кнопке «Пусть построит модель».
Признаки — длина и глубина клюва, без масштабирования (дереву масштаб не нужен).
Конец скрипта открывает саму страницу и сверяет её расчёт (window.LESSON) с sklearn.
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
from expect import expect, done, page_js
expect('train / test при глубине 1…6', [TT[d] for d in range(1, 7)],
       [(206, 53), (256, 64), (256, 64), (268, 67), (269, 67), (271, 67)])
expect('validation при глубине 1…6', [VAL[d] for d in range(1, 7)], [52, 63, 63, 63, 66, 66])

# ---- Расчёт самой страницы (JS) = sklearn
import json
import numpy as np
from sklearn.dummy import DummyClassifier

SPECIES = ['Adelie', 'Chinstrap', 'Gentoo']


def diff_tree(js, t, node=0, path='корень'):
    """Расхождения дерева страницы с tree_ из sklearn: вопрос, порог, счётчики, Gini, ответ узла."""
    counts = [int(round(c)) for c in t.value[node][0] * t.n_node_samples[node]]
    out = []
    if js['counts'] != counts or js['n'] != int(t.n_node_samples[node]) or js['pred'] != int(np.argmax(counts)) \
            or abs(js['gini'] - t.impurity[node]) > 1e-12:
        out.append(f'{path}: счётчики/Gini/ответ')
    leaf = t.children_left[node] == -1
    if (js['f'] is None) != leaf:
        return out + [f'{path}: лист или вопрос']
    if not leaf:
        if js['f'] != int(t.feature[node]) or js['thr'] != t.threshold[node]:   # порог точно: оба из float32
            out.append(f'{path}: вопрос {js["f"]} ≤ {js["thr"]}, в sklearn {t.feature[node]} ≤ {t.threshold[node]}')
        out += diff_tree(js['l'], t, t.children_left[node], path + ' → да')
        out += diff_tree(js['r'], t, t.children_right[node], path + ' → нет')
    return out


for depth in range(1, 7):
    js = page_js('tree', f'LESSON.model({depth})')
    model = DecisionTreeClassifier(criterion='gini', max_depth=depth, random_state=42).fit(X_train, y_train)
    expect(f'страница: max_depth={depth}, дерево как в sklearn (расхождения)', diff_tree(js['tree'], model.tree_), [])
    expect(f'страница: max_depth={depth}, train / test / validation / листьев',
           (js['train'], js['test'], js['val'], js['leaves']), TT[depth] + (VAL[depth], int(model.get_n_leaves())))

lazy = page_js('tree', 'LESSON.lazy')
dummy = DummyClassifier(strategy='most_frequent').fit(X_train, y_train)
expect('страница: ленивая модель (вид, train / test / validation)', (lazy['sp'], lazy['tr'], lazy['te'], lazy['va']),
       (dummy.predict(X_test[:1])[0], int((y_train == dummy.predict(X_train)).sum()), int((y_test == dummy.predict(X_test)).sum()),
        int((y_val == dummy.predict(X_val)).sum())))

# Дерево ученика: случайные разрезы (порог с шагом 0.1 мм строго внутри области, как previewAt), 1…10 вопросов.
# Эталон — прямой подсчёт: лист отвечает самым частым видом train (ничья — раньше по алфавиту), пустой лист — как родитель.
F32_TR, F32_TE = X_train.to_numpy(np.float32).astype(float), X_test.to_numpy(np.float32).astype(float)
SI_TR, SI_TE = y_train.map(SPECIES.index).to_numpy(), y_test.map(SPECIES.index).to_numpy()
rng = np.random.default_rng(3)


def random_user_tree(cuts):
    root = {'rect': [31, 61, 12.8, 22], 'f': None}
    leaves_ = [root]
    while cuts:
        node = leaves_[rng.integers(len(leaves_))]
        f = int(rng.integers(2))
        lo, hi = node['rect'][2 * f], node['rect'][2 * f + 1]
        thr = round(float(rng.uniform(lo, hi)), 1)
        if not lo < thr < hi:
            continue
        a, b = list(node['rect']), list(node['rect'])
        a[2 * f + 1], b[2 * f] = thr, thr
        node.update(f=f, thr=thr, l={'rect': a, 'f': None}, r={'rect': b, 'f': None})
        leaves_.remove(node)
        leaves_ += [node['l'], node['r']]
        cuts -= 1
    return root


def spec(node):
    return None if node['f'] is None else {'f': node['f'], 'thr': node['thr'], 'l': spec(node['l']), 'r': spec(node['r'])}


def ref_user(node, idx, parent_pred=0):
    """Ответ каждого листа: дерево разбирает train-пингвинов с номерами idx."""
    counts = np.bincount(SI_TR[idx], minlength=3)
    node['pred'] = int(np.argmax(counts)) if len(idx) else parent_pred
    node['counts'] = counts.tolist()
    if node['f'] is not None:
        go_left = F32_TR[idx, node['f']] <= node['thr']
        ref_user(node['l'], idx[go_left], node['pred'])
        ref_user(node['r'], idx[~go_left], node['pred'])


def predict_user(node, v):
    while node['f'] is not None:
        node = node['l'] if v[node['f']] <= node['thr'] else node['r']
    return node['pred']


def flat(node):   # ответы и счётчики узлов по порядку обхода, как у страницы
    return [(node['pred'], node['counts'])] + ([] if node['f'] is None else flat(node['l']) + flat(node['r']))


trees = [random_user_tree(int(rng.integers(1, 11))) for _ in range(150)]
got = page_js('tree', f'{json.dumps([spec(t) for t in trees])}.map(s => LESSON.user(s))')
bad = 0
for t, js in zip(trees, got):
    ref_user(t, np.arange(len(SI_TR)))
    want = (flat(t), sum(predict_user(t, v) == s for v, s in zip(F32_TR, SI_TR)), sum(predict_user(t, v) == s for v, s in zip(F32_TE, SI_TE)))
    bad += (flat(js['tree']), js['train'], js['test']) != want
expect('страница: дерево ученика, 150 случайных деревьев из 1…10 вопросов — не совпало', bad, 0)
expect('страница: соперник в игре — дерево глубины 2', page_js('tree', 'LESSON.gameDepth'), 2)
done()
