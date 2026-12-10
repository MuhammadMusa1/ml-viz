# -*- coding: utf-8 -*-
"""Ноутбуки ветки «AI-инженер: практика» (AITRACK.md) → notebooks/aiNN.ipynb.

Ноутбуки не пишем руками: текст и код — здесь, скрипт собирает .ipynb.
Так их проверяет tools/check_ai.py (код компилируется, с --live — выполняется на локальной Ollama).

У ячейки кода — метки (metadata.tags), их читает check_ai.py:
  setup — установка (curl, pip, ollama pull): при проверке не выполняется;
  server — запуск ollama serve: при проверке не выполняется, если сервер уже работает;
  model — обращается к модели: выполняется только с --live.
Ячейка без меток — обычный Python, выполняется всегда.

Запуск: python tools/build_ai.py
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'notebooks')

MODEL = 'qwen2.5:1.5b'   # основная модель ветки: ~1 ГБ, понимает русский, работает без GPU


def md(text):
    return ('markdown', text.strip('\n'), [])


def code(text, *tags):
    return ('code', text.strip('\n'), list(tags))


# Общие ячейки: установка Ollama в Colab и запуск сервера. Повторяются в начале каждого ноутбука ветки.
def setup_cells(model=MODEL):
    return [
        md("""
## Шаг 0. Установить Ollama

**Ollama** — программа, которая запускает языковую модель на твоём компьютере (здесь — на компьютере Colab). Бесплатно, без ключа и без регистрации.

Запусти три ячейки ниже по очереди. Первая ставит Ollama (около минуты), вторая запускает её сервер, третья скачивает модель (около 1 ГБ, 1–3 минуты).

> **На своём компьютере** эти три ячейки не нужны: поставь Ollama с сайта ollama.com, в терминале набери `ollama pull %s` и `pip install ollama`. Дальше — с шага 1.
""" % model),
        code("""
# Ставим Ollama (официальный установщик) и библиотеку ollama для Python
!apt-get -qq install -y zstd > /dev/null
!curl -fsSL https://ollama.com/install.sh | sh
!pip -q install ollama
""", 'setup'),
        code("""
# Запускаем сервер Ollama в фоне и ждём, пока он ответит
import subprocess, time, urllib.request

server = subprocess.Popen(['ollama', 'serve'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
for _ in range(30):
    try:
        urllib.request.urlopen('http://localhost:11434')
        print('Ollama работает')
        break
    except Exception:
        time.sleep(1)
else:
    print('Сервер не ответил за 30 секунд — запусти эту ячейку ещё раз')
""", 'server'),
        code("""
# Скачиваем модель: %s — 1.5 млрд параметров, около 1 ГБ
!ollama pull %s
!ollama list
""" % (model, model), 'setup'),
    ]


NOTEBOOKS = {}

# ============================ И 01. Модель у себя ============================
NOTEBOOKS['ai01'] = [
    md("""
# И 01. Модель у себя

**Ветка «AI-инженер: практика», шаг 1 из 8.** На уроке 18 и на странице П3 ты видел, как модель выбирает следующее слово и что делает температура. Сегодня — то же самое с настоящей моделью, которая работает у тебя.

**Что сделаешь:**
1. Поставишь Ollama и скачаешь маленькую модель Qwen 2.5.
2. Задашь ей первый вопрос из кода Python.
3. Сравнишь ответы при температуре 0 и 1 и увидишь, что делает `seed`.
4. Измеришь скорость: сколько токенов в секунду.

**Готово, если:** у тебя два ответа на один вопрос — при температуре 0 и 1, и ты можешь объяснить, почему они разные.

**Нужно:** интернет (скачать модель, около 1 ГБ). Видеокарта не обязательна: в Colab можно оставить обычную среду, модель просто будет отвечать медленнее.
"""),
] + setup_cells() + [
    md("""
## Шаг 1. Первый вопрос

Модель получает **сообщения** — список словарей с ролью и текстом (`role`, `content`), как в Py 07. Роль `user` — это ты. Ответ приходит тоже словарём: текст лежит в `answer['message']['content']`.
"""),
    code("""
import ollama

MODEL = '%s'

answer = ollama.chat(
    model=MODEL,
    messages=[{'role': 'user', 'content': 'Объясни одним предложением, что такое машинное обучение.'}],
)
print(answer['message']['content'])
""" % MODEL, 'model'),
    md("""
**Что должно получиться:** одно-два предложения по-русски про обучение на примерах. Точный текст у тебя будет другим — это нормально.

**Если не так:**
- `ConnectionError` / `Failed to connect` — сервер не запущен: запусти ячейку шага 0 с `ollama serve` ещё раз.
- `model "%s" not found` — модель не скачана: запусти ячейку с `ollama pull`.
- Ответ на английском или с ошибками — маленькие модели слабее по-русски. Попробуй переспросить: «Ответь по-русски».
""" % MODEL),
    md("""
## Шаг 2. Температура 0 и 1

Напишем функцию `ask`: вопрос → ответ. В `options` — настройки генерации:
- `temperature` — температура (урок 18): 0 — всегда самое вероятное слово, 1 — слово выбирается случайно по вероятностям;
- `num_predict` — сколько токенов модель может написать (чтобы ответ не был бесконечным);
- `seed` — зерно случайности, как `random.seed` в Python: одно зерно — одни и те же «случайные» выборы.
"""),
    code("""
def ask(question, temperature, seed=None):
    options = {'temperature': temperature, 'num_predict': 60}
    if seed is not None:
        options['seed'] = seed
    r = ollama.chat(model=MODEL, messages=[{'role': 'user', 'content': question}], options=options)
    return r['message']['content'].strip()


QUESTION = 'Придумай название для кафе у реки. Только название.'

cold = [ask(QUESTION, temperature=0) for _ in range(3)]
hot = [ask(QUESTION, temperature=1) for _ in range(3)]

print('Температура 0:')
for a in cold:
    print('  ', a)
print('Температура 1:')
for a in hot:
    print('  ', a)
""", 'model'),
    md("""
Сколько **разных** ответов получилось? Посчитаем через множество (`set`) — оно оставляет только разные элементы (Б 14).
"""),
    code("""
def distinct(answers):
    return len(set(answers))

print('Разных ответов при температуре 0:', distinct(cold), 'из', len(cold))
print('Разных ответов при температуре 1:', distinct(hot), 'из', len(hot))
""", 'model'),
    md("""
**Что должно получиться:** при температуре 0 — 1 разный ответ из 3 (модель каждый раз берёт самое вероятное слово). При температуре 1 — обычно 2 или 3 из 3: иногда случай выбирает одно и то же.

### А если зафиксировать зерно?
"""),
    code("""
same_seed = [ask(QUESTION, temperature=1, seed=42) for _ in range(3)]
print('Разных ответов при температуре 1 и seed=42:', distinct(same_seed), 'из', len(same_seed))
for a in same_seed:
    print('  ', a)
""", 'model'),
    md("""
**Что должно получиться:** 1 разный ответ из 3. Случайность осталась, но она **повторяемая**: одно зерно — один и тот же путь выбора слов. Поэтому в ветке, где нужен повторяемый результат, ставим `temperature=0` или фиксированный `seed`.

> Повторяемость гарантирована на одной модели и одном компьютере. На другой видеокарте ответ при том же `seed` может немного отличаться.
"""),
    md("""
## Шаг 3. Скорость

Кроме текста, Ollama возвращает, сколько токенов модель написала (`eval_count`) и сколько на это ушло времени (`eval_duration`, в наносекундах — миллиардных долях секунды). Отсюда — скорость. Это пригодится на странице П15: от скорости зависит, сколько людей модель обслужит за час.
"""),
    code("""
r = ollama.chat(
    model=MODEL,
    messages=[{'role': 'user', 'content': 'Перечисли 5 овощей через запятую.'}],
    options={'temperature': 0, 'num_predict': 60},
)
tokens = r['eval_count']
seconds = r['eval_duration'] / 1e9   # наносекунды → секунды
print(r['message']['content'])
print('Токенов:', tokens, '| секунд:', round(seconds, 2), '| токенов в секунду:', round(tokens / seconds, 1))
""", 'model'),
    md("""
**Что должно получиться:** без видеокарты — порядка 5–20 токенов в секунду, с видеокартой T4 — в несколько раз больше. Одно русское слово — обычно 1–3 токена (урок 17, «Токенизатор»).
"""),
    md("""
## Сделай сам

1. Задай модели 3 своих вопроса по-русски: про школу, про свой город, про математику. Где она ответила хорошо, а где ошиблась или выдумала факт (урок 18, «галлюцинации»)?
2. Найди вопрос, на который при температуре 0 ответ разумный, а при температуре 1.5 — странный. Почему так?
3. Попроси модель решить пример `37 * 24`. Проверь в Python. Почему языковая модель может ошибиться в умножении, а Python — нет? (К этому вернёмся в И 07: модель научится звать калькулятор.)
4. **По желанию:** скачай модель поменьше — `!ollama pull qwen2.5:0.5b` — и сравни на тех же вопросах качество и скорость.

## Готово, если
- [ ] у тебя два ответа на один вопрос — при температуре 0 и 1;
- [ ] ты можешь объяснить, почему при 0 ответы одинаковые, а при 1 — разные;
- [ ] ты знаешь, что делает `seed` и сколько токенов в секунду выдаёт модель у тебя.

**Дальше — И 02 «Разговор»:** роли `system` / `user` / `assistant`, история диалога и длина контекста.
"""),
]


def to_ipynb(cells):
    out = []
    for i, (kind, text, tags) in enumerate(cells):
        lines = text.split('\n')
        src = [l + '\n' for l in lines[:-1]] + [lines[-1]]
        cell = {'cell_type': kind, 'id': 'c%02d' % i, 'metadata': {'tags': tags} if tags else {}, 'source': src}
        if kind == 'code':
            cell.update({'execution_count': None, 'outputs': []})
        out.append(cell)
    return {
        'cells': out,
        'metadata': {
            'colab': {'provenance': []},
            'kernelspec': {'display_name': 'Python 3', 'name': 'python3'},
            'language_info': {'name': 'python'},
        },
        'nbformat': 4,
        'nbformat_minor': 5,
    }


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, cells in NOTEBOOKS.items():
        path = os.path.join(OUT, name + '.ipynb')
        with open(path, 'w', encoding='utf-8', newline='\n') as f:
            json.dump(to_ipynb(cells), f, ensure_ascii=False, indent=1)
            f.write('\n')
        print('%s: %d ячеек' % (os.path.relpath(path, ROOT), len(cells)))


if __name__ == '__main__':
    main()
