"""Сверка: градиентный спуск на странице viz/gd должен совпадать с Python.

Запуск:  pip install palmerpenguins scikit-learn
         python tools/check_gd.py
Задача: «Это Gentoo?» по массе тела (после StandardScaler, обученного на train).
Нейрон с сигмоидой: p = 1 / (1 + e^(−(w·z + b))). Ошибка — средний log-loss на train (273 пингвина).
Спуск: w −= lr · mean((p − y)·z),  b −= lr · mean(p − y), старт w = −1, b = 3 (как на странице).
Выводит w, b и ошибку после 1, 5 и 20 шагов для каждого размера шага, число шагов до «дна»
(ошибка не больше минимума + 0.01, не больше 100 шагов — как в игре), и минимум из sklearn.
Конец скрипта сверяет расчёт самой страницы (window.LESSON): путь мяча, шаги до дна, точность, «ленивую» модель.
"""
import numpy as np
from palmerpenguins import load_penguins
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

df = load_penguins().drop(columns=['sex']).dropna().reset_index(drop=True)
X = df[['body_mass_g']]
y = (df['species'] == 'Gentoo').to_numpy(dtype=float)
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
scaler = StandardScaler().fit(X_train)
z = scaler.transform(X_train)[:, 0]
z_test = scaler.transform(X_test)[:, 0]


def loss(w, b):
    t = w * z + b
    return np.mean(np.logaddexp(0, t) - y_train * t)   # log-loss без переполнения


sk = LogisticRegression(C=np.inf).fit(z[:, None], y_train)   # C = ∞ — без штрафа за большие веса
W, B = sk.coef_[0, 0], sk.intercept_[0]
L_MIN = loss(W, B)
print(f'Дно (sklearn): w = {W:.2f}, b = {B:.2f}, ошибка = {L_MIN:.3f}, '
      f'train {int(((W * z + B > 0) == y_train).sum())}/{len(z)}, '
      f'test {int(((W * z_test + B > 0) == y_test).sum())}/{len(z_test)}')
print(f'Старт w = -1, b = 3: ошибка {loss(-1, 3):.3f}')
print(f'Ленивая модель (всегда «нет»): train {int((y_train == 0).sum())}/{len(z)}, test {int((y_test == 0).sum())}/{len(z_test)}')

REACH, PATH = {}, {}
for lr in [0.1, 0.3, 1, 3, 10, 30, 60]:
    w, b, reached, marks, PATH[lr] = -1.0, 3.0, None, [], []
    for step in range(1, 101):
        p = 1 / (1 + np.exp(-(w * z + b)))
        w, b = w - lr * np.mean((p - y_train) * z), b - lr * np.mean(p - y_train)
        PATH[lr].append((w, b, loss(w, b)))
        if step in (1, 5, 20):
            marks.append(f'{step}: w={w:.2f} b={b:.2f} L={loss(w, b):.3f}')
        if reached is None and loss(w, b) <= L_MIN + 0.01:
            reached = step
    REACH[lr] = reached
    print(f'lr {lr:>4}: до дна {reached if reached else "не дошёл за 100"} шагов | ' + ' | '.join(marks))

# ---- Числа из текстов страницы, карточки урока и мифов (catalog.js): разошлись — переписать тексты
from expect import expect, done, page_js
expect('дно: w, b, ошибка', (round(W, 2), round(B, 2), round(L_MIN, 3)), (5.19, -1.54, 0.162))
expect('дно: train / test', (int(((W * z + B > 0) == y_train).sum()), int(((W * z_test + B > 0) == y_test).sum())), (252, 61))
expect('«ленивая» train / test', (int((y_train == 0).sum()), int((y_test == 0).sum())), (173, 46))
expect('шагов до дна при шаге 0.1 … 60', [REACH[lr] for lr in [0.1, 0.3, 1, 3, 10, 30, 60]], [None, None, 69, 22, 2, 30, 39])
# ---- Расчёт самой страницы (JS) = numpy / sklearn
def acc(w, b):
    return [int(((w * z + b > 0) == y_train).sum()), int(((w * z_test + b > 0) == y_test).sum())]


bot = page_js('gd', 'LESSON.bottom')
# Страница ищет дно методом Ньютона (точно), а lbfgs с допуском по умолчанию (tol=1e-4) не дожимает:
# w = 5.194 вместо 5.201. Для сверки — тот же sklearn с жёстким допуском
sk_exact = LogisticRegression(C=np.inf, tol=1e-12, max_iter=10000).fit(z[:, None], y_train)
expect('страница: дно w, b', max(abs(bot['w'] - sk_exact.coef_[0, 0]), abs(bot['b'] - sk_exact.intercept_[0])), 0, tol=1e-6)
expect('страница: ошибка на дне', bot['l'], loss(sk_exact.coef_[0, 0], sk_exact.intercept_[0]), tol=1e-9)
expect('страница: дно train / test', page_js('gd', f"LESSON.correct({bot['w']}, {bot['b']})"), acc(W, B))
expect('страница: «ленивая» train / test', page_js('gd', 'LESSON.lazy'), [int((y_train == 0).sum()), int((y_test == 0).sum())])
for lr in [0.1, 0.3, 1, 3, 10, 30, 60]:
    js = page_js('gd', f'LESSON.path({lr}, 100)')
    # Порядок сложения в np.mean другой (попарный), exp в браузере и numpy отличаются в последнем знаке double.
    # При шаге 60 мяч ~20 шагов прыгает через долину, и эта разница в 1e-16 растёт до 1e-4 к шагу 70
    # (то же даёт сам Python, если сложить по порядку вместо np.mean). Шаги до дна и точность от этого не меняются.
    err = max(abs(a - b) / (1 + abs(b)) for p, q in zip(js, PATH[lr]) for a, b in zip(p, q))
    expect(f'страница: путь мяча при шаге {lr}, 100 шагов (w, b, ошибка)', err, 0, tol=1e-3 if lr == 60 else 1e-9)
    expect(f'страница: точность train / test на пути, шаг {lr}',
           page_js('gd', f'LESSON.path({lr}, 100).map(p => LESSON.correct(p[0], p[1]))'), [acc(w, b) for w, b, _ in PATH[lr]])
expect('страница: шагов до дна при шаге 0.1 … 60', page_js('gd', 'LESSON.lrs.map(LESSON.stepsToBottom)'),
       [REACH[lr] for lr in [0.1, 0.3, 1, 3, 10, 30, 60]])
expect('страница: лучший шаг в итоге игры', page_js('gd', 'LESSON.bestLr'), {'lr': 10, 'n': REACH[10]})
done()
