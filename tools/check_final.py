"""Сверка: финальный проект (viz/final-build, урок 22) и урок 0 (viz/computer) — тексты и расчёт страниц.

Запуск:  pip install palmerpenguins scikit-learn playwright && playwright install chromium
         python tools/check_final.py

final-build — «Улучшение или шум?»: семь версий модели проверяются кросс-валидацией на train
(cross_val_score(model, X_train, y_train, cv=5), то есть StratifiedKFold(5) без перемешивания):
  * baseline — DummyClassifier(strategy='most_frequent');
  * дерево решений, max_depth = 1 и 3, random_state=42;
  * KNN в Pipeline со StandardScaler: K = 5 и 3 на длине и глубине клюва, K = 5 на длине клюва и крыле;
  * утечка — KNN, K = 5 на длине клюва и столбце «номер вида» (это сам ответ числом).
Печатает число верных в каждой из 5 проверок и вывод страницы для каждой пары версий
(правило из «Для разработчика»: «лучше» — B лучше во всех 5 проверках и среднее больше на 0.01;
«хуже» — среднее меньше на 0.01; иначе «шум»; если у одной из версий среднее больше 99.5% — «Тревога!»).

computer — модель «стол и диск»: время загрузки программы = размер ÷ скорость диска, а когда стол
(оперативная память) полон, на диск убирают то, что давно не трогали. Здесь эталон — простой расчёт
на Python по тем же размерам и скоростям, что в «Для разработчика».

Остальные страницы финала (final-pitch, final-rehearsal, demo-day) ничего не считают: там таймеры,
чек-листы и игры с готовыми ответами. my-images учится на рисунках ученика — эталона на Python нет.

Конец скрипта сверяет расчёт самих страниц (window.LESSON): открывает их в Playwright.
"""
import numpy as np
from palmerpenguins import load_penguins
from sklearn.dummy import DummyClassifier
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

df = load_penguins().drop(columns=['sex']).dropna().reset_index(drop=True)
df['species_code'] = df['species'].map({'Adelie': 0, 'Chinstrap': 1, 'Gentoo': 2})   # утечка: ответ числом
y = df['species']
idx_train, idx_test = train_test_split(df.index, test_size=0.2, random_state=42)
y_train = y[idx_train]
skf = StratifiedKFold(n_splits=5)
SIZES = [len(v) for _, v in skf.split(np.zeros(len(y_train)), y_train)]

CLUB = ['bill_length_mm', 'bill_depth_mm']
FLIP = ['bill_length_mm', 'flipper_length_mm']
LEAK = ['bill_length_mm', 'species_code']
knn = lambda k: make_pipeline(StandardScaler(), KNeighborsClassifier(n_neighbors=k))
# Тот же порядок, что VERSIONS на странице (m0…m6)
VERSIONS = [
    ('Baseline', DummyClassifier(strategy='most_frequent'), CLUB),
    ('Дерево, глубина 1 · клюв', DecisionTreeClassifier(max_depth=1, random_state=42), CLUB),
    ('Дерево, глубина 3 · клюв + крыло', DecisionTreeClassifier(max_depth=3, random_state=42), FLIP),
    ('KNN, K = 5 · клюв', knn(5), CLUB),
    ('KNN, K = 3 · клюв', knn(3), CLUB),
    ('KNN, K = 5 · клюв + крыло', knn(5), FLIP),
    ('KNN, K = 5 · клюв + номер вида', knn(5), LEAK),
]


def fold_counts(model, cols):
    X = df.loc[idx_train, cols]
    out = []
    for tr, va in skf.split(X, y_train):
        model.fit(X.iloc[tr], y_train.iloc[tr])
        out.append(int((model.predict(X.iloc[va]) == y_train.iloc[va]).sum()))
    assert np.allclose(cross_val_score(model, X, y_train, cv=5), np.array(out) / np.array(SIZES))
    return out


print('Проверки (размер validation):', SIZES)
CORRECT = []
for name, model, cols in VERSIONS:
    CORRECT.append(fold_counts(model, cols))
    print(f'  m{len(CORRECT) - 1} {name:34s} ' + ' '.join(f'{v:2d}' for v in CORRECT[-1]))

ACC = [[c / n for c, n in zip(cs, SIZES)] for cs in CORRECT]   # доли — в том же порядке операций, что в JS


def mean(a):
    s = 0.0
    for x in a:
        s += x
    return s / len(a)


def pct(a):   # как (100 * a).toFixed(1).replace('.0', '') на странице
    return f'{100 * a:.1f}'.replace('.0', '', 1)


def verdict(ia, ib):
    A, B = ACC[ia], ACC[ib]
    d = mean(B) - mean(A)
    wins = sum(b > a for a, b in zip(A, B))
    sign = ('+' if d >= 0 else '−') + pct(abs(d)) + '%'
    leak = [i for i in (ia, ib) if mean(ACC[i]) > 0.995]
    if leak:
        return {'key': 'vLeak', 'leak': leak[0], 'cv': pct(mean(ACC[leak[0]]))}
    if d < -0.01:
        return {'key': 'vWorse', 'd': sign}
    if wins == 5 and d > 0.01:
        return {'key': 'vBetter', 'w': wins, 'd': sign}
    return {'key': 'vNoise', 'd': sign, 'w': wins, 'n': abs(sum(round((b - a) * n) for a, b, n in zip(A, B, SIZES)))}


V = {(a, b): verdict(a, b) for a in range(7) for b in range(7)}
print('Вывод страницы (A → B):')
for a in range(7):
    print(f'  A = m{a}: ' + ', '.join(f'm{b} {V[a, b]["key"][1:]}' for b in range(7)))

# ---- computer: тот же расчёт на Python по числам из «Для разработчика» и подписям кнопок
OS_GB, SPEED = 2.5, {'ssd': 0.5, 'hdd': 0.1}
APP_GB = {'browser': 1.5, 'python': 1, 'photo': 2.5, 'game': 6, 'doc': 0.5}


def desk(ram, disk, apps):
    """Открываем программы по очереди; возвращает (секунды, убранные на диск) для каждого шага."""
    opened, on_desk, out = [], set(), []
    for app in apps:
        from_disk = app not in on_desk
        opened = [x for x in opened if x != app] + [app]
        on_desk.add(app)
        evicted = []
        for x in opened:   # от давно не тронутой к свежей; ту, с которой работаем, не трогаем
            if OS_GB + sum(APP_GB[i] for i in on_desk) <= ram:
                break
            if x != app and x in on_desk:
                on_desk.discard(x)
                evicted.append(x)
        out.append((APP_GB[app] / SPEED[disk] if from_disk else 0, evicted))
    return out


GAME4 = desk(4, 'ssd', ['game'])[0]
TABS = {d: desk(8, d, ['browser', 'photo', 'game', 'browser']) for d in SPEED}
GAME_HDD = desk(4, 'hdd', ['game'])[0]
print(f'\ncomputer: «Игра» при 4 ГБ — {GAME4[0]} с; браузер обратно — SSD {TABS["ssd"][3][0]} с, '
      f'жёсткий диск {TABS["hdd"][3][0]} с; убрали: {TABS["ssd"][2][1]}, потом {TABS["ssd"][3][1]}')

# ---- Числа из текстов страниц, карточки урока и мифов (catalog.js): разошлись — переписать тексты
from expect import expect, done, page_js

# final-build: «Для разработчика», «Как это работает», ответы к «Попробуй сам», мифы урока 22
expect('final-build: 273 пингвина train, проверки 55/55/55/54/54', (sum(SIZES), SIZES), (273, [55, 55, 55, 54, 54]))
expect('final-build: KNN K = 5 — 51, 55, 54, 51, 52', CORRECT[3], [51, 55, 54, 51, 52])
expect('final-build: KNN K = 3 — 52, 55, 54, 51, 52', CORRECT[4], [52, 55, 54, 51, 52])
expect('final-build: дерево глубины 1 — 42, 42, 42, 40, 38', CORRECT[1], [42, 42, 42, 40, 38])
expect('final-build: утечка — 100% во всех пяти проверках', CORRECT[6], SIZES)
expect('final-build: средние 96.3% (K = 5), 96.7% (K = 3), 74.7% (дерево 1)',
       [pct(mean(ACC[i])) for i in (3, 4, 1)], ['96.3', '96.7', '74.7'])
expect('final-build: «любая KNN — 96.3–96.7%» (и клюв + крыло)', 0.963 <= round(mean(ACC[5]), 3) <= 0.967, True)
expect('final-build: K = 5 → K = 3 — шум, лучше в 1 из 5, разница 1 из 273, +0.4%', V[3, 4],
       {'key': 'vNoise', 'd': '+0.4%', 'w': 1, 'n': 1})
expect('final-build: K = 3 и K = 5 одинаковы в 4 проверках из 5', sum(a == b for a, b in zip(CORRECT[3], CORRECT[4])), 4)
expect('final-build: в пятой проверке 52 против 51', [(b, a) for a, b in zip(CORRECT[3], CORRECT[4]) if a != b], [(52, 51)])
expect('миф урока 22: +0.4% — меньше одного пингвина в проверке', V[3, 4]['n'] / 5 < 1, True)
expect('final-build: один пингвин из 273 — это 0.4%', round(100 / 273, 1), 0.4)
for k in (3, 4, 5):
    expect(f'final-build: дерево 1 → m{k} — настоящее улучшение (лучше во всех 5)', V[1, k], {'key': 'vBetter', 'w': 5, 'd': V[1, k]['d']})
    expect(f'final-build: m{k} → дерево 1 — «Стало хуже»', V[k, 1]['key'], 'vWorse')
for k in (3, 4):   # «разница около 22 процентных пунктов, это около 60 пингвинов»
    expect(f'final-build: дерево 1 и m{k} — около 22 п.п.', round(100 * (mean(ACC[k]) - mean(ACC[1]))), 22)
    expect(f'final-build: дерево 1 и m{k} — около 60 пингвинов', abs(sum(CORRECT[k]) - sum(CORRECT[1]) - 60) <= 2, True)
expect('final-build / миф: с утечкой «Тревога!» и 100% при любой паре',
       [V[a, b] for a in range(7) for b in range(7) if 6 in (a, b)], [{'key': 'vLeak', 'leak': 6, 'cv': '100'}] * 13)
expect('final-build: «скачок с честных 96%» — у остальных версий меньше 99.5%', max(mean(ACC[i]) for i in range(6)) < 0.995, True)
# Игра, сценарий 4: доли видов во всём датасете (342 пингвина)
share = (df['species'].value_counts(normalize=True) * 100).round().astype(int).to_dict()
expect('final-build, игра: Adelie 44%, Gentoo 36%, Chinstrap 20%', share, {'Adelie': 44, 'Gentoo': 36, 'Chinstrap': 20})

# computer: ответы к «Попробуй сам», «Для разработчика», таблица «Для любопытных»
expect('computer: «Игра» при 4 ГБ едет с диска 12 с (6 ÷ 0,5)', GAME4[0], 12)
expect('computer: 2,5 + 6 = 8,5 ГБ больше 4', (OS_GB + APP_GB['game'], OS_GB + APP_GB['game'] > 4), (8.5, True))
expect('computer: 8 ГБ — возврат в браузер 3 с', TABS['ssd'][3][0], 3)
expect('computer: при «Игре» убрали браузер и фоторедактор', TABS['ssd'][2][1], ['browser', 'photo'])
expect('computer: при возврате в браузер убрали «Игру»', TABS['ssd'][3][1], ['game'])
expect('computer: жёсткий диск в 5 раз дольше', SPEED['ssd'] / SPEED['hdd'], 5)
expect('computer: жёсткий диск — браузер 15 с, «Игра» 60 с', (TABS['hdd'][3][0], GAME_HDD[0]), (15, 60))
expect('computer: SSD ≈ 0,1 мс против 0,0001 мс — «≈ 17 минут»', round(0.1 / 0.0001 / 60), 17)
expect('computer: жёсткий диск ≈ 10 мс — «больше суток»', 10 / 0.0001 / 3600 > 24, True)
expect('computer: 3 абзаца, сохранить, ещё 2, выключить — пропало 2', (3 + 2) - 3, 2)

# ---- Расчёт самих страниц (JS) = sklearn / Python
expect('страница final-build: число версий', page_js('final-build', 'LESSON.versions'), len(VERSIONS))
expect('страница final-build: размеры проверок', page_js('final-build', 'LESSON.sizes'), SIZES)
expect('страница final-build: верные в 5 проверках, m0…m6',
       page_js('final-build', '[...Array(LESSON.versions).keys()].map(i => LESSON.correct(i))'), CORRECT)
page_v = page_js('final-build', '[...Array(7).keys()].flatMap(a => [...Array(7).keys()].map(b => { const r = LESSON.verdict(a, b); delete r.v; return r; }))')
expect('страница final-build: вывод для всех 49 пар версий', page_v, [V[a, b] for a in range(7) for b in range(7)])

# computer: те же сценарии кнопками страницы
COMP = """(() => {
  const L = LESSON, out = {};
  L.restart(); L.setDisk('ssd'); L.setRam(4); L.use('game'); out.game4 = L.now();
  for (const d of ['ssd', 'hdd']) {
    L.restart(); L.setRam(8); L.setDisk(d);
    out[d] = ['browser', 'photo', 'game', 'browser'].map(a => { L.use(a); return L.now(); });
  }
  L.restart(); L.setDisk('hdd'); L.setRam(4); L.use('game'); out.gameHdd = L.now();
  L.restart(); L.setRam(8); L.setDisk('ssd'); L.use('doc');
  for (let i = 0; i < 3; i++) L.type();
  L.save(); L.type(); L.type(); L.restart(); out.doc = L.now();
  return out;
})()"""
pc = page_js('computer', COMP)
expect('страница computer: «Игра» при 4 ГБ — секунды и занято ГБ', (pc['game4']['last']['sec'], pc['game4']['used']), (GAME4[0], OS_GB + APP_GB['game']))
for d in SPEED:
    got, want = [s['last']['sec'] for s in pc[d]], [t for t, _ in TABS[d]]
    expect(f'страница computer ({d}): секунды на каждом шаге', max(abs(a - b) for a, b in zip(got, want)) + abs(len(got) - len(want)), 0, tol=1e-12)
    expect(f'страница computer ({d}): что убрали на диск', [s['last']['evicted'] for s in pc[d]], [e for _, e in TABS[d]])
expect('страница computer: «Игра» с жёсткого диска', pc['gameHdd']['last']['sec'], GAME_HDD[0], tol=1e-12)
expect('страница computer: документ после выключения (сохранено, пропало)', (pc['doc']['saved'], pc['doc']['lost']), (3, 2))
done()
