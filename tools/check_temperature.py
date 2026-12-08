"""Сверка: мини-модель и температура на странице viz/temperature должны совпадать с этим скриптом.

Запуск:  python tools/check_temperature.py      (нужен только Python)
Модель — биграммы: вероятность следующего слова по тому, как часто оно шло после текущего
в учебном тексте data/lm_corpus.js. К каждому слову словаря добавлено ALPHA = 0.001 «на всякий случай»,
поэтому любое слово возможно, но очень редко.
Температура T: вес слова = (число + ALPHA)^(1/T), потом делим на сумму. T = 0 — всегда самое частое слово.
Случайность — генератор mulberry32 с номером броска (как MLViz.rng на странице), чтобы тексты совпадали.
Конец скрипта открывает саму страницу (window.LESSON) и сверяет её вероятности, тексты и выводы с этим расчётом.
"""
import json
import re
from pathlib import Path

ALPHA, MAX_WORDS = 0.001, 14
src = (Path(__file__).parent.parent / 'data' / 'lm_corpus.js').read_text(encoding='utf-8')
corpus = json.loads(src[src.index('{'):src.rindex('}') + 1])
tokens = re.findall(r'[а-яё]+|\.', corpus['text'].lower())
vocab = sorted(set(tokens))
counts = {}
for a, b in zip(tokens, tokens[1:]):
    counts.setdefault(a, {}).setdefault(b, 0)
    counts[a][b] += 1


def dist(prev, T):
    c = counts.get(prev, {})
    if T == 0:   # самое частое слово, при равенстве — раньше по алфавиту
        best = max(vocab, key=lambda w: (c.get(w, 0), [-ord(ch) for ch in w]))
        best = min((w for w in vocab if c.get(w, 0) == c.get(best, 0)))
        return [1.0 if w == best else 0.0 for w in vocab]
    wts = [(c.get(w, 0) + ALPHA) ** (1 / T) for w in vocab]
    s = sum(wts)
    return [x / s for x in wts]


def mulberry32(seed):
    a = seed & 0xFFFFFFFF
    M = 0xFFFFFFFF

    def imul(x, y):
        return (x * y) & M

    def rnd():
        nonlocal a
        a = (a + 0x6D2B79F5) & M
        x = imul(a ^ (a >> 15), 1 | a)
        x = ((x + imul(x ^ (x >> 7), 61 | x)) & M) ^ x
        return ((x ^ (x >> 14)) & M) / 4294967296
    return rnd


def generate(start, T, seed):
    rnd, out = mulberry32(seed), [start]
    for _ in range(MAX_WORDS):
        p = dist(out[-1], T)
        u, acc, pick = rnd(), 0.0, vocab[-1]
        for w, pw in zip(vocab, p):
            acc += pw
            if u < acc:
                pick = w
                break
        out.append(pick)
        if pick == '.':
            break
    return ' '.join(out)


print(f'Слов в тексте: {len(tokens)}, словарь: {len(vocab)}')
for T in (0.5, 1, 2, 3):
    p = dist('пингвин', T)
    top = sorted(zip(vocab, p), key=lambda x: (-round(x[1], 12), x[0]))[:5]
    rest = 1 - sum(x[1] for x in top)
    print(f'после «пингвин», T = {T}: ' + ', '.join(f'{w} {q:.1%}' for w, q in top) + f', остальные {rest:.1%}')
for s in corpus['starts']:
    print(f'T = 0, {s}: {generate(s, 0, 1)}')
for T in (1, 2, 3):
    for seed in (1, 2, 3):
        print(f'T = {T}, бросок {seed}: {generate("пингвин", T, seed)}')

# ---- Числа из текстов страницы, карточки урока и мифов (catalog.js): разошлись — переписать тексты
from expect import expect, done
def share(T, w):
    return round(100 * dist('пингвин', T)[vocab.index(w)], 1)
expect('после «пингвин», T = 1: «любит» / «ест»', (share(1, 'любит'), share(1, 'ест')), (28.4, 14.2))
expect('после «пингвин», T = 3: «любит»', share(3, 'любит'), 11.7)
expect('T = 0 с «пингвин»', generate('пингвин', 0, 1), 'пингвин любит рыбу .')
expect('T = 1, бросок 2 (галлюцинация)', generate('пингвин', 1, 2), 'пингвин отлично плавает в доме .')
expect('слов в тексте / словарь', (len(tokens), len(vocab)), (169, 51))

# ---- Расчёт самой страницы (JS) = этот скрипт
from expect import page_js
TS = [k / 10 for k in range(31)]   # ползунок 0…3 с шагом 0.1 (страница округляет до десятых так же)
expect('страница: словарь', page_js('temperature', 'LESSON.vocab'), vocab)
got = page_js('temperature', f'LESSON.vocab.map(w => {json.dumps(TS)}.map(t => LESSON.dist(w, t)))')
err = max(abs(a - b) for i, w in enumerate(vocab) for j, T in enumerate(TS) for a, b in zip(got[i][j], dist(w, T)))
expect(f'страница: вероятности после каждого слова при T = 0…3', err, 0, tol=1e-12)

sentences = [' '.join(re.findall(r'[а-яё]+', s)) for s in corpus['text'].lower().split('.')]
sentences = [s for s in sentences if s]


def verdict(w):
    if any(counts.get(a, {}).get(b, 0) == 0 for a, b in zip(w, w[1:])):
        return 'vOdd'   # пара слов, которой не было в тексте, — выдумала
    return 'vSeen' if ' '.join(x for x in w if x != '.') in sentences else 'vFluent'


SEEDS = range(1, 11)
cases = [(s, T, seed) for s in corpus['starts'] for T in TS for seed in SEEDS]
gen = page_js('temperature', f'{json.dumps(cases)}.map(c => LESSON.generate(c[0], c[1], c[2]))')
exp = page_js('temperature', f'{json.dumps(cases)}.map(c => LESSON.explore(c[0], c[1], c[2]))')
want = [generate(*c).split(' ') for c in cases]
expect(f'страница: тексты игры (generate), {len(cases)} штук: 4 слова × T = 0…3 × броски 1…10', gen, want)
expect('страница: тексты «Шаг» / «До конца» (step)', [e['words'] for e in exp], want)
expect('страница: вывод про текст (выдумала / вспомнила / новое)', [e['verdict'] for e in exp], [verdict(w) for w in want])
done()
