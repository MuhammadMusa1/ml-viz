"""Сверка: веса внимания на странице viz/attention должны совпадать с numpy.

Запуск:  pip install numpy
         python tools/check_attention.py
Предложения, признаки слов и матрица запросов WQ — data/attention_sentences.js.
Self-attention одной «головы»:  Q = X·WQᵀ,  K = X,  веса = softmax(Q·Kᵀ / √d · резкость), d = 8.
Маска «только назад» (как в GPT): слово не видит слова справа.
Выводит для каждого слова, на кого оно смотрит сильнее всего (и сколько процентов),
при резкости 1 без маски и с маской, а также полную строку для пары примеров.
Конец скрипта открывает саму страницу (window.LESSON) и сверяет её веса внимания и ответы игры с numpy.
"""
import json
from pathlib import Path

import numpy as np

src = (Path(__file__).parent.parent / 'data' / 'attention_sentences.js').read_text(encoding='utf-8')
data = json.loads(src[src.index('{'):src.rindex('}') + 1])
WQ = np.array(data['WQ'], dtype=float)
D = len(data['features'])


def pct(x):
    return f'{int(x * 100 + 0.5)}%'   # обычное округление, как на странице (12.5% → 13%)


def attention(X, sharp=1.0, causal=False):
    Q, K = X @ WQ.T, X
    S = Q @ K.T / np.sqrt(D) * sharp
    if causal:
        S = np.where(np.tril(np.ones_like(S)) == 1, S, -np.inf)
    S = S - S.max(axis=1, keepdims=True)
    W = np.exp(S)
    return W / W.sum(axis=1, keepdims=True)


for s in data['sentences']:
    words = [t['t'] for t in s['tokens']]
    X = np.array([t['x'] for t in s['tokens']], dtype=float)
    print(' '.join(words))
    for causal in (False, True):
        A = attention(X, causal=causal)
        best = [f'{w}→{words[int(np.argmax(A[i]))]} {pct(A[i].max())}' for i, w in enumerate(words)]
        print(('  только назад: ' if causal else '  все слова:    ') + ', '.join(best))

X = np.array([t['x'] for t in data['sentences'][0]['tokens']], dtype=float)
words = [t['t'] for t in data['sentences'][0]['tokens']]
for sharp in (1, 2, 0.5):
    row = attention(X, sharp)[5]
    print(f'«он» при резкости {sharp}: ' + ', '.join(f'{w} {pct(p)}' for w, p in zip(words, row)))

# ---- Числа из текстов страницы, карточки урока и мифов (catalog.js): разошлись — переписать тексты
from expect import expect, done
S = data['sentences']
def look(si, wi, sharp=1.0):
    X = np.array([t['x'] for t in S[si]['tokens']], dtype=float)
    A = attention(X, sharp)[wi]
    return S[si]['tokens'][int(np.argmax(A))]['t'], pct(A.max())
expect('«он был голоден»: «он»', look(0, 5), ('Пингвин', '43%'))
expect('«он» при резкости 2', look(0, 5, 2)[1], '77%')
expect('«она была вкусной»: «она»', look(1, 5), ('рыбу', '47%'))
expect('хитрое предложение: «она»', look(3, 6), ('девочке', '34%'))

# ---- Расчёт самой страницы (JS) = numpy: каждое предложение × резкость 0…3 (шаг 0.25, как ползунок) × маска
from expect import page_js
for si, s in enumerate(S):
    X = np.array([t['x'] for t in s['tokens']], dtype=float)
    for sharp in np.arange(0, 3.01, 0.25):
        for causal in (False, True):
            got = page_js('attention', f'LESSON.attention({si}, {sharp}, {str(causal).lower()})')
            A = attention(X, sharp, causal)
            where = f'страница: {s["id"]}, резкость {sharp}{", только назад" if causal else ""}'
            expect(where + ': веса', float(np.abs(np.array([r['w'] for r in got]) - A).max()), 0, tol=1e-12)
            # самый сильный: при равенстве (до 1e-9) — кто левее
            expect(where + ': на кого смотрит', [r['best'] for r in got],
                   [int(np.argmax(np.round(row, 9))) for row in A])
            if sharp == 1 and not causal:
                expect(where + ': q·k', [r['raw'] for r in got], (X @ WQ.T @ X.T).tolist())
ids = [s['id'] for s in S]
for r, g in zip(data['game'], page_js('attention', 'LESSON.game')):
    X = np.array([t['x'] for t in S[ids.index(r[0])]['tokens']], dtype=float)
    row = attention(X, 1.0, bool(r[2:] and r[2]))[r[1]]
    expect(f'страница: раунд игры {r}: засчитанные ответы', g['right'], np.where(np.abs(row - row.max()) < 1e-9)[0].tolist())
    expect(f'страница: раунд игры {r}: процент', pct(g['p']), pct(row.max()))
done()
