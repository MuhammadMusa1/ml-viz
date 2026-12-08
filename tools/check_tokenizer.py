"""Сверка: токенизатор BPE на странице viz/tokens должен совпадать с этим скриптом.

Запуск:  python tools/check_tokenizer.py      (нужен только Python, без библиотек)
Учебный текст — data/tok_corpus.js (тот же, что на странице).
Алгоритм (Byte Pair Encoding на буквах, как в коде «Для любопытных»):
  1) текст в нижнем регистре режем на слова и знаки препинания;
     слово = «▁» (пробел перед словом) + его буквы, знак препинания — один символ;
  2) считаем все пары соседних символов во всех словах;
  3) самую частую пару склеиваем в новый токен (при равенстве — пара раньше по алфавиту);
  4) повторяем, пока самая частая пара встречается хотя бы 2 раза, но не больше MAX_MERGES раз.
Выводит первые слияния, число слияний, размер словаря и разбиение примеров при 0, 20 и всех слияниях.
Конец скрипта открывает саму страницу (window.LESSON) и сверяет её слияния, словарь и токены с этим расчётом.
"""
import json
import re
from collections import Counter
from pathlib import Path

MAX_MERGES = 150
SPACE = '▁'
src = (Path(__file__).parent.parent / 'data' / 'tok_corpus.js').read_text(encoding='utf-8')
corpus = json.loads(src[src.index('{'):src.rindex('}') + 1])['text']

WORD = re.compile(r'\w+|[^\w\s]')   # слово — буквы и цифры любого языка (и таджикские қ ҳ ҷ), знак — один символ


def pieces(text):
    """Слова и знаки: слово получает «▁» спереди, знак остаётся одним символом."""
    out = []
    for w in WORD.findall(text.lower()):
        out.append([SPACE] + list(w) if w[0].isalnum() else [w])
    return out


def merge_word(sym, a, b):
    out, i = [], 0
    while i < len(sym):
        if i + 1 < len(sym) and sym[i] == a and sym[i + 1] == b:
            out.append(a + b); i += 2
        else:
            out.append(sym[i]); i += 1
    return out


TOPS = []   # 8 самых частых пар перед каждым слиянием — из них страница берёт варианты ответа в игре


def train(text):
    words = Counter(tuple(p) for p in pieces(text))
    words = {k: v for k, v in words.items()}
    merges = []
    TOPS.clear()
    while len(merges) < MAX_MERGES:
        pairs = Counter()
        for w, n in words.items():
            for x, y in zip(w, w[1:]):
                pairs[(x, y)] += n
        if not pairs:
            break
        best = min(pairs, key=lambda p: (-pairs[p], p))   # чаще всего, при равенстве — по алфавиту
        if pairs[best] < 2:
            break
        merges.append((best, pairs[best]))
        TOPS.append([[x, y, pairs[x, y]] for x, y in sorted(pairs, key=lambda p: (-pairs[p], p))[:8]])
        words = {tuple(merge_word(list(w), *best)): n for w, n in words.items()}
    return merges


def encode(text, merges, limit):
    rank = {p: i for i, (p, _) in enumerate(merges[:limit])}
    tokens = []
    for sym in pieces(text):
        while len(sym) > 1:
            cand = [(rank[(x, y)], (x, y)) for x, y in zip(sym, sym[1:]) if (x, y) in rank]
            if not cand:
                break
            sym = merge_word(sym, *min(cand)[1])
        tokens += sym
    return tokens


merges = train(corpus)
base = sorted({ch for p in pieces(corpus) for ch in p})
print(f'Символов в начале: {len(base)}, слияний: {len(merges)}, словарь: {len(base) + len(merges)}')
for i, ((a, b), n) in enumerate(merges[:25], 1):
    print(f'  {i:2d}. {a} + {b} → {a + b}  ({n} раз)')
print(f'  ... последнее: {merges[-1][0][0]} + {merges[-1][0][1]} ({merges[-1][1]} раз)')

for sample in ['Пингвины учатся плавать, а модели учатся на примерах.',
               'Токенизатор режет текст на кусочки.']:
    for limit in (0, 20, len(merges)):
        toks = encode(sample, merges, limit)
        print(f'{limit:3d} слияний: {len(toks):2d} токенов | ' + ' '.join(toks))

# ---- Числа из текстов страницы, карточки урока и мифов (catalog.js): разошлись — переписать тексты
from expect import expect, done
names = [a + b for (a, b), _ in merges]
expect('слияний всего', len(merges), 133)
expect('«▁пингвин» стал токеном на слиянии', names.index(SPACE + 'пингвин') + 1, 20)
sample = 'Пингвины учатся плавать, а модели учатся на примерах.'
expect('токенов при 0 / 20 / 133 слияниях', tuple(len(encode(sample, merges, n)) for n in (0, 20, len(merges))), (54, 36, 20))

# ---- Расчёт самой страницы (JS) = этот скрипт
from expect import page_js
js = page_js('tokens', 'LESSON.merges')
expect('страница: слияния (пара и сколько раз)', [(a, b, n) for a, b, n, _ in js], [(a, b, n) for (a, b), n in merges])
expect('страница: 8 частых пар перед каждым слиянием (варианты игры)', [t for *_, t in js], TOPS)
expect('страница: начальные символы', page_js('tokens', 'LESSON.base'), base)
ids = {s: i for i, s in enumerate(base)}
for i, ((a, b), _) in enumerate(merges):
    ids.setdefault(a + b, len(base) + i)
expect('страница: номера токенов', dict(page_js('tokens', 'LESSON.ids')), ids)
# Текст поля по умолчанию, примеры выше и «трудные» символы, которые ученик может набрать сам:
# заглавные, цифры, латиница с диакритикой, таджикские буквы, смайлик, знаки подряд
texts = [page_js('tokens', 'LESSON.defaultText'), 'Токенизатор режет текст на кусочки.',
         'Қалами ман: café, x² и ½ — GPT-4 🐧!!! Ёлка ЁЖИК 2024...', corpus[:400]]
for t in texts:
    got = page_js('tokens', f'[...Array({len(merges) + 1}).keys()].map(n => LESSON.encode({json.dumps(t)}, n))')
    expect(f'страница: токены «{t[:30]}…» при 0…{len(merges)} слияниях', got, [encode(t, merges, n) for n in range(len(merges) + 1)])
# Таджикское слово — одно слово с «▁», а не «▁қ» + «▁алам»; код «Для любопытных» — с тем же WORD
expect('таджикское слово при 0 слияниях', encode('қалами ҷавон', merges, 0), ['▁', 'қ', 'а', 'л', 'а', 'м', 'и', '▁', 'ҷ', 'а', 'в', 'о', 'н'])
expect('страница: таджикское слово', page_js('tokens', 'LESSON.encode("қалами ҷавон", 0)'), encode('қалами ҷавон', merges, 0))
html = (Path(__file__).resolve().parent.parent / 'viz' / 'tokens' / 'index.html').read_text(encoding='utf-8')
expect('код «Для любопытных» режет по тому же WORD', "re.findall(r\\'" + WORD.pattern.replace('\\', '\\\\') + "\\'" in html, True)
done()
