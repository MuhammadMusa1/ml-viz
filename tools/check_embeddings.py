"""Сверка: соседи, аналогии и карта на странице viz/embeddings должны совпадать с numpy.

Запуск:  pip install numpy
         python tools/check_embeddings.py
Слова и векторы — data/embed_words.js (те же, что на странице).
Похожесть — косинус угла между векторами (cosine similarity), на странице в процентах.
Соседи: по убыванию похожести, при равенстве — кто раньше в списке слов.
Аналогия A − B + C: ближайшее по косинусу слово, кроме A, B и C.
Карта — PCA на 2 оси: собственные векторы ковариации; знак оси выбран так,
чтобы самый большой по модулю коэффициент был положительным (sklearn может отразить карту зеркально).
Конец скрипта открывает саму страницу (window.LESSON) и сверяет её соседей, аналогии и карту с numpy.
"""
import json
from pathlib import Path

import numpy as np

src = (Path(__file__).parent.parent / 'data' / 'embed_words.js').read_text(encoding='utf-8')
data = json.loads(src[src.index('{'):src.rindex('}') + 1])
words = [d['w'] for d in data['words']]
V = np.array([d['v'] for d in data['words']], dtype=float)
unit = V / np.linalg.norm(V, axis=1, keepdims=True)


def cos_to(vec):
    return unit @ (vec / np.linalg.norm(vec))


def neighbors(i, k=5):
    sims = cos_to(V[i])
    order = sorted((j for j in range(len(words)) if j != i), key=lambda j: (-round(sims[j], 9), j))
    return [(words[j], sims[j]) for j in order[:k]]


for w in ['пингвин', 'король', 'торт', 'самолёт']:
    print(f'{w}: ' + ', '.join(f'{n} {s:.0%}' for n, s in neighbors(words.index(w))))

for a, b, c in [('король', 'мужчина', 'женщина'), ('принц', 'мальчик', 'девочка'),
                ('мужчина', 'мальчик', 'девочка'), ('самолёт', 'воробей', 'рыба')]:
    vec = V[words.index(a)] - V[words.index(b)] + V[words.index(c)]
    sims = cos_to(vec)
    skip = {words.index(a), words.index(b), words.index(c)}
    j = min((j for j in range(len(words)) if j not in skip), key=lambda j: (-round(sims[j], 9), j))
    print(f'{a} − {b} + {c} = {words[j]} ({sims[j]:.0%})')

X = V - V.mean(axis=0)
vals, vecs = np.linalg.eigh(X.T @ X / len(X))
order = np.argsort(vals)[::-1]
vals, vecs = vals[order], vecs[:, order]
for k in range(2):
    if vecs[np.argmax(np.abs(vecs[:, k])), k] < 0:
        vecs[:, k] *= -1
xy = X @ vecs[:, :2]
print(f'Карта сохраняет {vals[:2].sum() / vals.sum():.0%} разброса (ось 1: {vals[0] / vals.sum():.0%}, ось 2: {vals[1] / vals.sum():.0%})')
for w in ['король', 'пингвин', 'торт', 'ракета']:
    i = words.index(w)
    print(f'  {w}: ({xy[i, 0]:.2f}, {xy[i, 1]:.2f})')

# ---- Числа из текстов страницы, карточки урока и мифов (catalog.js): разошлись — переписать тексты
from expect import expect, done
expect('соседи «пингвина»', [(n, round(100 * s)) for n, s in neighbors(words.index('пингвин'))],
       [('дельфин', 97), ('акула', 95), ('собака', 95), ('рыба', 90), ('лодка', 79)])
v = V[words.index('король')] - V[words.index('мужчина')] + V[words.index('женщина')]
s = cos_to(v)
skip = {words.index(w) for w in ('король', 'мужчина', 'женщина')}
j = min((j for j in range(len(words)) if j not in skip), key=lambda j: (-round(s[j], 9), j))
expect('король − мужчина + женщина', (words[j], round(100 * s[j])), ('королева', 100))
expect('карта сохраняет разброса, %', round(100 * vals[:2].sum() / vals.sum()), 57)

# ---- Расчёт самой страницы (JS) = numpy
from expect import page_js
n = len(words)
expect('страница: список слов', page_js('embeddings', 'LESSON.words'), words)
js_nb = page_js('embeddings', f'[...Array({n}).keys()].map(LESSON.neighbors)')
for i in range(n):
    want = [(words.index(w), s) for w, s in neighbors(i)]
    expect(f'страница: 5 соседей «{words[i]}»', [j for j, _ in js_nb[i]], [j for j, _ in want])
    expect(f'страница: похожесть соседей «{words[i]}»', max(abs(a[1] - b[1]) for a, b in zip(js_nb[i], want)), 0, tol=1e-9)
# Аналогии: все упорядоченные тройки разных слов; при равенстве (до 1e-9) — кто раньше в списке
want = []
for a in range(n):
    for b in range(n):
        for c in range(n):
            if a != b and a != c and b != c:
                sims = np.round(cos_to(V[a] - V[b] + V[c]), 9)
                sims[[a, b, c]] = -np.inf
                want.append(int(np.argmax(sims)))
got = page_js('embeddings', 'LESSON.analogies()')
expect(f'страница: аналогии A − B + C, все {len(want)} троек', got, want)
expect('страница: доля разброса на осях карты', float(np.abs(np.array(page_js('embeddings', 'LESSON.ratio')) - vals[:2] / vals.sum()).max()), 0, tol=1e-9)
# Якоби на странице и eigh в numpy — разные методы: точность собственных векторов ~1e-12, допуск 1e-9
expect('страница: координаты слов на карте', float(np.abs(np.array(page_js('embeddings', 'LESSON.xy')) - xy).max()), 0, tol=1e-9)
done()
