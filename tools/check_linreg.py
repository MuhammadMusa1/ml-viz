"""Сверка: «Лучшая прямая» на странице viz/linreg должна совпадать с sklearn.

Запуск:  pip install palmerpenguins scikit-learn
         python tools/check_linreg.py
Предсказываем массу (body_mass_g) по длине крыла (flipper_length_mm), обучение на train (273 пингвина).
Выводит коэффициенты прямой и метрики на train — их показывает страница после кнопки «Лучшая прямая»
(выброс выключен), — и R² на test.
Конец скрипта открывает саму страницу и сверяет её расчёт (window.LESSON) с sklearn.
"""
from palmerpenguins import load_penguins
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split

df = load_penguins().drop(columns=['sex']).dropna().reset_index(drop=True)
X = df[['flipper_length_mm']]
y = df['body_mass_g']
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

model = LinearRegression().fit(X_train, y_train)
pred = model.predict(X_train)
mse = mean_squared_error(y_train, pred)
print(f'масса = {model.coef_[0]:.4f} * крыло {model.intercept_:+.4f}')
print(f'train: MAE = {mean_absolute_error(y_train, pred):.2f}  MSE = {mse:.2f}  '
      f'RMSE = {mse ** 0.5:.2f}  R2 = {r2_score(y_train, pred):.4f}')
print(f'test:  R2 = {r2_score(y_test, model.predict(X_test)):.4f}')

# ---- Числа из текстов страницы, карточки урока и мифов (catalog.js): разошлись — переписать тексты
from expect import expect, done, page_js
expect('наклон прямой', round(model.coef_[0], 2), 49.85)
expect('сдвиг прямой', round(model.intercept_, 1), -5816.9)
expect('MAE на train', round(mean_absolute_error(y_train, pred), 2), 318.89)
expect('R² на train', round(r2_score(y_train, pred), 4), 0.7554)
expect('R² на test', round(r2_score(y_test, model.predict(X_test)), 4), 0.7753)

# ---- Расчёт самой страницы (JS) = sklearn
import json
import math
import numpy as np
import pandas as pd

XL, XR = 176, 228   # ручки прямой на странице


def rel(a, b):   # относительная разница: суммы у JS и numpy идут в разном порядке, ручки → коэффициенты дают ошибку округления
    return abs(a - b) / max(1.0, abs(b))


def with_outlier(out):
    if out is None:
        return X_train, y_train
    return pd.concat([X_train, pd.DataFrame({'flipper_length_mm': [out['x']]})]), pd.concat([y_train, pd.Series([out['y']])])


def sk_metrics(Xs, ys, a, b):
    p = a * Xs['flipper_length_mm'].to_numpy() + b
    return {'mae': mean_absolute_error(ys, p), 'mse': mean_squared_error(ys, p), 'rmse': mean_squared_error(ys, p) ** 0.5, 'r2': r2_score(ys, p)}


rng = np.random.default_rng(5)
start = page_js('linreg', 'LESSON.outlier')
# Выброс: выключен, на старте и в 40 случайных местах поля (его можно тащить: x 169…235, y 2500…6500)
outs = [None, start] + [{'x': round(float(rng.uniform(169, 235)), 3), 'y': round(float(rng.uniform(2500, 6500)), 3)} for _ in range(40)]
# Прямые: лучшая, стартовая и 30 случайных, как randomLine в игре (ручки 3000…5600 г)
lines = [{'yL': 3300, 'yR': 5400}] + [{'yL': round(float(rng.uniform(3000, 5600)), 3), 'yR': round(float(rng.uniform(3000, 5600)), 3)} for _ in range(30)]
bad_best, bad_metrics, bad_share = [], [], []
for out in outs:
    Xs, ys = with_outlier(out)
    lr = LinearRegression().fit(Xs, ys)
    c = page_js('linreg', f'LESSON.best({json.dumps(out)})')
    if rel(c['a'], lr.coef_[0]) > 1e-9 or rel(c['b'], lr.intercept_) > 1e-9:
        bad_best.append(out)
    best_line = {'yL': c['a'] * XL + c['b'], 'yR': c['a'] * XR + c['b']}
    for line in [best_line] + lines:
        js = page_js('linreg', f'LESSON.metrics({json.dumps(line)}, {json.dumps(out)})')
        a, b = js['coef']['a'], js['coef']['b']
        for part, want in (('fit', sk_metrics(Xs, ys, a, b)), ('test', sk_metrics(X_test, y_test, a, b))):
            if any(rel(js[part][k], want[k]) > 1e-9 for k in want):
                bad_metrics.append((out, line, part))
        if out is not None:
            e = out['y'] - (a * out['x'] + b)
            m = sk_metrics(Xs, ys, a, b)
            want = {'n': len(ys), 'mae': math.floor(100 * abs(e) / (m['mae'] * len(ys)) + 0.5), 'mse': math.floor(100 * e * e / (m['mse'] * len(ys)) + 0.5)}
            if page_js('linreg', f'LESSON.share({json.dumps(line)}, {json.dumps(out)})') != want:
                bad_share.append((out, line))
expect(f'страница: «Лучшая прямая» = LinearRegression, {len(outs)} положений выброса — не совпало', bad_best, [])
expect(f'страница: MAE / MSE / RMSE / R² на train и test, {len(outs)} × {len(lines) + 1} прямых — не совпало', bad_metrics, [])
expect('страница: доля выброса в MAE и MSE, % — не совпало', bad_share, [])

# Игра: очки = MSE лучшей / MSE твоей, в процентах
best_mse = mean_squared_error(y_train, pred)
for line in lines:
    js = page_js('linreg', f'LESSON.game({json.dumps(line)})')
    a = (line['yR'] - line['yL']) / (XR - XL)
    you = mean_squared_error(y_train, a * X_train['flipper_length_mm'] + line['yL'] - a * XL)
    expect(f'страница: игра, прямая {line}: MSE твоей и лучшей', (rel(js['you'], you) <= 1e-9, rel(js['best'], best_mse) <= 1e-9), (True, True))
    expect(f'страница: игра, прямая {line}: очки', js['score'], math.floor(100 * best_mse / you + 0.5))
done()
