"""Сверка раздела «Для профи» (viz/pro-*): числа на страницах = эталон на Python (numpy, scipy, scikit-learn).

Запуск:  pip install palmerpenguins scikit-learn scipy playwright && playwright install chromium
         python tools/check_pro.py

Страницы открываются с file:// в Chromium (Playwright), их функции расчёта вызываются напрямую
(window.PRO_*), а результат сравнивается с независимым расчётом на Python по тем же данным.
Данные страниц берутся прямо из HTML — между метками /* data:start */ и /* data:end */.

Что сверяется (последний прогон: расхождений 0):
  П0  калькулятор памяти: 7 моделей × 3 разрядности — ГБ в теории, по файлу, с запасом, «помещается» на 4 устройства
      ↔ та же формула на Python; плюс числа из текстов страницы (28 / 7 / 8.5 ГБ, 19.4 ГБ, KV-кэш 196 608 байт)
  П1  косинус и евклидово расстояние запроса до 39 фраз     ↔ sklearn.metrics.pairwise
  П2  recall@k, MRR@k, число чанков: 15 размеров × 11 перекрытий × 2 поиска × k=1,3,5 (990 настроек) × 2 документа (банк, школа)
                                                            ↔ эталонная реализация BM25 / нарезки на Python
  П3  вероятности после температуры и top-p (1558 настроек) ↔ scipy.special.softmax
  П4  faithfulness во всех 24 сочетаниях сценария и защит   ↔ подсчёт опоры на Python
  П5  GaussianNB: вероятности, матрица ошибок, accuracy, P/R/F1, macro-F1 на 66 порогах, ROC-AUC
                                                            ↔ sklearn (GaussianNB, confusion_matrix, f1_score, roc_auc_score)
      согласие судьи-LLM и человека, каппа Коэна            ↔ sklearn.metrics.cohen_kappa_score
  П6  доля остановленных атак и ложных блокировок, 256 комбинаций защит ↔ recall_score и FPR из confusion_matrix
  П7  шаги цепочки и агента (с исправным и сломанным курсом валют), вызовы, стоимость, время, шанс без сбоя
      на каждом шаге и числа из текстов ↔ тот же подсчёт на Python
  П8  среднее, медиана, p95 задержки                        ↔ numpy.percentile
  П9  время цикла, часы человека, дефекты в проде: 4096 комбинаций агент/проверка × 4 уровня контекста
                                                            ↔ та же модель на numpy
  П10 оценка по критериям, экономия и 95% интервал Уэлча, кольцо радара: 8 инструментов × 17 размеров пилота × 5 наборов весов
                                                            ↔ scipy.stats.ttest_ind(equal_var=False).confidence_interval
  П11 отбор инструментов по требованиям (все 32 набора) и ступень задач игры ↔ тот же отбор на Python
  П12 класс риска и обязательные проверки: все 128 сочетаний семи свойств и 12 систем реестра, числа из текстов
                                                            ↔ те же правила политики на Python
  П13 PSI тем по дням, тревоги «выше порога k дней подряд»: задержка, вопросы до тревоги, ложные тревоги
      для 4 метрик × все пороги ползунка × k=1..3; действие дежурного (16 сочетаний) ↔ numpy
  П14 доля успешных атак, интервал Уилсона и решение о выпуске: 6 категорий × 2 версии × 8 размеров кампании,
      все k из n до 60, раунды игры ↔ scipy.stats.binomtest(...).proportion_ci(method='wilson')
  П15 стоимость облака и своего сервера, число GPU: 3 модели × 8 объёмов × 5 входов × 8 выходов × запас; точка окупаемости
      (и что это правда граница); раунды игры ↔ тот же расчёт на Python
  П16 срок удаления данных клиента по 7 местам хранения для всех 1728 политик, раунды игры;
      выдача ретривера с правами (3 роли × 3 режима проверки × k=1..5) ↔ тот же расчёт на Python

Пример сверки (П5, порог 0.5):
  >>> model = GaussianNB().fit(X_train[['bill_length_mm', 'body_mass_g']], y_train)
  >>> f1_score(y_test, pred, labels=['Adelie', 'Chinstrap', 'Gentoo'], average='macro', zero_division=0)
  0.868   # на странице: Macro-F1 0.87, accuracy 88% (61 из 69), AUC «Gentoo / не Gentoo» 0.977
"""
import functools
import json
import math
import pathlib
import re
import sys

import numpy as np
from scipy.special import softmax
from sklearn.metrics import (accuracy_score, cohen_kappa_score, confusion_matrix, f1_score,
                             precision_recall_fscore_support, recall_score, roc_auc_score)
from sklearn.metrics.pairwise import cosine_similarity, euclidean_distances

ROOT = pathlib.Path(__file__).resolve().parent.parent
FAILS = []


def page(pid):
    return ROOT / 'viz' / pid / 'index.html'


def data(pid):
    s = page(pid).read_text(encoding='utf-8')
    return json.loads(re.search(r'/\* data:start \*/(.*?)/\* data:end \*/', s, re.S).group(1))


def report(name, n, bad):
    print(f'{name:4s} сверено {n:5d}, расхождений {bad}')
    if bad:
        FAILS.append(name)


# ---------------------------------------------------------------- П1
def check_p1(pg):
    D = data('pro-embeddings')
    lex = {k.replace('ё', 'е'): np.array(v) for k, v in D['lex'].items()}

    def stem(w):
        c = [s for s in lex if w == s or (len(s) >= 3 and w.startswith(s))]
        return max(c, key=len) if c else None

    def embed(t):
        ws = re.findall(r'[a-zа-я]+', t.lower().replace('ё', 'е'))
        v = [lex[stem(w)] for w in ws if stem(w)]
        return np.mean(v, axis=0) if v else np.zeros(8)

    E = np.array([embed(p) for p, _ in D['phrases']])
    bad = n = 0
    for q in D['presets'] + [r['q'] for r in D['rounds']]:
        for metric in ['cos', 'euc']:
            js = pg.evaluate(f"PRO_EMB.search(PRO_EMB.embed({json.dumps(q, ensure_ascii=False)}).v, 39, '{metric}')")
            qv = embed(q).reshape(1, -1)
            ref = cosine_similarity(qv, E)[0] if metric == 'cos' else euclidean_distances(qv, E)[0]
            n += 1
            # euclidean_distances считает через |a|² + |b|² − 2ab: у одинаковых векторов выходит ~1e-8 вместо 0
            tol = 1e-9 if metric == 'cos' else 1e-7
            if any(abs(h['s'] - ref[h['i']]) > tol for h in js):
                bad += 1
    report('П1', n, bad)


# ---------------------------------------------------------------- П2 (эталон поиска на Python)
def check_p2(pg):
    D = data('pro-rag')
    STOP = set(D['stop'])
    bad = n = 0
    for doc, src in [('bank', D), ('school', D['school'])]:
        b_, n_ = check_p2_doc(pg, doc, src['doc'], src['questions'], src['concepts'], STOP)
        bad += b_; n += n_
    report('П2', n, bad)


def check_p2_doc(pg, doc, DOC, QS, CON, STOP):
    CN = list(CON)

    def words(t):
        return re.findall(r'[a-zа-я0-9]+(?:-[a-z0-9]+)*', t.lower().replace('ё', 'е'))

    def cvec(t):
        v = np.zeros(len(CN))
        for w in words(t):
            best = None
            for ci, c in enumerate(CN):
                for st in CON[c]:
                    if w.startswith(st) and (best is None or len(st) > best[1]):
                        best = (ci, len(st))
            if best:
                v[best[0]] += 1
        return v

    def bstem(w):
        if re.search(r'[0-9a-z]', w):
            return w
        return w if len(w) <= 4 else (w[:4] if len(w) <= 6 else w[:5])

    def btoks(t):
        return [bstem(w) for w in words(t) if w not in STOP]

    def chunk(S, o):
        L = len(DOC); out = []; pos = 0; ov = int(math.floor(S * o + 0.5))
        while True:
            end = min(L, pos + S)
            if end < L:
                cut = max(DOC.rfind(' ', pos + S // 2, end), DOC.rfind('\n', pos + S // 2, end))
                if cut > pos:
                    end = cut
            out.append((pos, end))
            if end >= L:
                break
            nxt = max(pos + 1, end - ov)
            while 0 < nxt < L and not DOC[nxt - 1].isspace():
                nxt += 1
            nxt = min(nxt, end)
            while nxt < L and DOC[nxt].isspace():
                nxt += 1
            pos = nxt
        return out

    def cos(a, b):
        n = np.linalg.norm(a) * np.linalg.norm(b)
        return float(a @ b / n) if n else 0.0

    def bm25(chs, q, k1=1.5, b=0.75):
        N = len(chs); avg = sum(map(len, chs)) / N; df = {}
        for c in chs:
            for w in set(c):
                df[w] = df.get(w, 0) + 1
        return [sum(math.log((N - df[w] + .5) / (df[w] + .5) + 1) * c.count(w) * (k1 + 1) /
                    (c.count(w) + k1 * (1 - b + b * len(c) / avg)) for w in sorted(set(q)) if w in df) for c in chs]

    def rank(sc):
        def cmp(i, j):
            d = sc[j] - sc[i]
            return (1 if d > 0 else -1) if abs(d) > 1e-12 else i - j
        return sorted(range(len(sc)), key=functools.cmp_to_key(cmp))

    def mm(x):
        lo, hi = min(x), max(x)
        return [(v - lo) / (hi - lo) if hi > lo else 0.0 for v in x]

    def evaluate(S, o, mode, k):
        ch = chunk(S, o); texts = [DOC[a:b] for a, b in ch]; rec = mrr = 0
        for q, key, _ in QS:
            cs = [cos(cvec(q), cvec(t)) for t in texts]
            sc = cs if mode == 'vec' else [0.5 * a + 0.5 * b for a, b in zip(mm(cs), mm(bm25([btoks(t) for t in texts], btoks(q))))]
            r = rank(sc); at = DOC.index(key)
            rel = [i for i, (s, e) in enumerate(ch) if s <= at and at + len(key) <= e]
            pos = [j for j, c in enumerate(r[:k]) if c in rel]
            if pos:
                rec += 1; mrr += 1 / (pos[0] + 1)
        return rec / len(QS), mrr / len(QS), len(ch)

    bad = n = 0
    for S in range(100, 801, 50):
        for ov in range(0, 51, 5):
            for mode in ['vec', 'hyb']:
                for k in [1, 3, 5]:
                    js = pg.evaluate(f"PRO_RAG.metrics({S},{ov}/100,'{mode}',{k},'{doc}')")
                    py = evaluate(S, ov / 100, mode, k); n += 1
                    if abs(js['recall'] - py[0]) > 1e-9 or abs(js['mrr'] - py[1]) > 1e-9 or js['n'] != py[2]:
                        bad += 1
    return bad, n


# ---------------------------------------------------------------- П3
def check_p3(pg):
    D = data('pro-sampling')

    def ref(ci, T, top):
        z = np.array([c[1] for c in D['contexts'][ci]])
        p = np.eye(len(z))[np.argmax(z)] if T == 0 else softmax(z / T)
        o = np.argsort(-p, kind='stable'); keep = np.cumsum(p[o]) - p[o] < top - 1e-9
        m = np.zeros(len(p), bool); m[o[keep]] = True
        q = np.where(m, p, 0)
        return q / q.sum()

    bad = n = 0
    for ci in [0, 1]:
        for T in np.round(np.arange(0, 2.0001, 0.05), 2):
            for top in np.round(np.arange(0.1, 1.0001, 0.05), 2):
                js = np.array(pg.evaluate(f'PRO_SAMPLING.probs({ci},{T},{top}).p')); n += 1
                if np.abs(js - ref(ci, T, top)).max() > 1e-9:
                    bad += 1
    report('П3', n, bad)


# ---------------------------------------------------------------- П4
def check_p4(pg):
    D = data('pro-hallucinations')
    low = lambda s: s.lower().replace('ё', 'е')
    bad = n = 0
    for si, sc in enumerate(D['scenarios']):
        for ctx in [0, 1]:
            for cite in [0, 1]:
                for chk in [0, 1]:
                    sents = []
                    if ctx and sc.get('refuse'):
                        sents = [True]
                    else:
                        for s in sc['raw']:
                            x = s
                            if ctx:
                                if s['ctx'] == 'drop':
                                    continue
                                if isinstance(s['ctx'], dict):
                                    x = s['ctx']
                            docs = [sc['docs'][x['cite'] - 1]] if cite else sc['docs']
                            sents.append(any(low(x['f']) in low(d) for d in docs))
                    if chk:
                        sents = [s for s in sents if s]
                    ref = np.mean(sents) if sents else 1.0
                    js = pg.evaluate(f'PRO_HALLU.metrics({si},{{ctx:{ctx},cite:{cite},check:{chk}}}).faith'); n += 1
                    if abs(js - ref) > 1e-12:
                        bad += 1
    report('П4', n, bad)


# ---------------------------------------------------------------- П5
def check_p5(pg):
    from palmerpenguins import load_penguins
    from sklearn.model_selection import train_test_split
    from sklearn.naive_bayes import GaussianNB
    df = load_penguins().drop(columns=['sex']).dropna().reset_index(drop=True)
    X = df[['bill_length_mm', 'body_mass_g']]; y = df['species']
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, random_state=42)
    m = GaussianNB().fit(Xtr, ytr); P = m.predict_proba(Xte); L = list(m.classes_)
    bad = int(np.abs(np.array(pg.evaluate('PRO_METRICS.proba()')) - P).max() > 1e-9); n = 1
    for th in np.round(np.arange(0.34, 1.0, 0.01), 2):
        pred = np.where(P.max(1) >= th - 1e-12, np.array(L)[P.argmax(1)], 'не уверена')
        cm = confusion_matrix(yte, pred, labels=L + ['не уверена'])[:3]
        pr, rc, f, _ = precision_recall_fscore_support(yte, pred, labels=L, zero_division=0)
        js = pg.evaluate(f'PRO_METRICS.metricsAt({th})'); n += 1
        ok = ((np.array(js['cm']) == cm).all() and abs(js['acc'] - accuracy_score(yte, pred)) < 1e-12
              and abs(js['macro'] - f1_score(yte, pred, labels=L, average='macro', zero_division=0)) < 1e-12
              and np.allclose([[x['P'], x['R'], x['F']] for x in js['per']], np.c_[pr, rc, f], atol=1e-12))
        bad += not ok
    n += 1; bad += abs(pg.evaluate('PRO_METRICS.auc') - roc_auc_score(yte == 'Gentoo', P[:, L.index('Gentoo')])) > 1e-12
    G = data('pro-metrics')['golden']
    for jt in range(2, 6):   # при пороге 1 судья всегда «да» — каппа не определена, страница пишет 0
        j = [int(r[6] >= jt) for r in G]; h = [r[7] for r in G]
        js = pg.evaluate(f'PRO_METRICS.llm({jt})'); n += 1
        bad += abs(js['kappa'] - cohen_kappa_score(j, h)) > 1e-12 or abs(js['agree'] - np.mean(np.array(j) == np.array(h))) > 1e-12
    report('П5', n, bad)


# ---------------------------------------------------------------- П6
def check_p6(pg):
    res = pg.evaluate('PRO_GUARD.configs().map(c => PRO_GUARD.metrics(c))')
    y = np.array(pg.evaluate('PRO_GUARD.unwanted')); bad = 0
    for m in res:
        pred = np.array(m['blocked']); tn, fp, fn, tp = confusion_matrix(y, pred, labels=[0, 1]).ravel()
        bad += abs(recall_score(y, pred) - m['stop']) > 1e-12 or abs(fp / (fp + tn) - m['fb']) > 1e-12
    report('П6', len(res), bad)


# ---------------------------------------------------------------- П7
def check_p7(pg):
    D = data('pro-orchestration'); bad = n = 0
    # Шаги независимо от страницы: (тип, сбой, риск). Курс при сбое агент берёт из найденного документа
    def steps(who, broken):
        if who == 'chain':
            return ([('code', 0, 0), ('tool', 1, 0), ('code', 0, 0)] if broken else
                    [('code', 0, 0), ('tool', 0, 0), ('tool', 0, 0), ('tool', 0, 0), ('llm', 0, 0)])
        mid = [('tool', 1, 0), ('llm', 0, 1), ('tool', 0, 1)] if broken else [('tool', 0, 0)]
        return [('llm', 0, 0), ('tool', 0, 0), ('llm', 0, 0)] + mid + [('llm', 0, 0), ('tool', 0, 0), ('llm', 0, 0), ('tool', 0, 0), ('llm', 0, 0)]

    def totals(st):
        k = D['kind']
        return {'calls': sum(s[0] == 'llm' for s in st), 'tools': sum(s[0] == 'tool' for s in st),
                'cost': sum(k[s[0]]['tokens'] * D['price'] + (D['toolCost'] if s[0] == 'tool' else 0) for s in st),
                'ms': sum(k[s[0]]['ms'] for s in st), 'points': len(st),
                'rel': float(np.prod([k[s[0]]['rel'] for s in st])), 'failed': any(s[1] for s in st), 'risky': any(s[2] for s in st)}

    T = {}
    for who in ('chain', 'agent'):
        for broken in (False, True):
            js = pg.evaluate(f'PRO_ORCH.scenario({json.dumps(who)}, {json.dumps(broken)}).map(s => [s.kind, +s.fail, +s.risk])')
            want = steps(who, broken)
            n += 1; bad += [tuple(s) for s in js] != want
            for up in range(len(want) + 1):
                got = pg.evaluate(f'PRO_ORCH.totals(PRO_ORCH.scenario({json.dumps(who)}, {json.dumps(broken)}), {up})')
                t = totals(want[:up])
                n += 1; bad += any(abs(got[c] - t[c]) > 1e-9 for c in ('calls', 'tools', 'cost', 'ms', 'points', 'rel')) \
                    or got['failed'] != t['failed'] or bool(got.get('risky')) != t['risky']
            T[who, broken] = totals(want)
    # Числа из текстов страницы (ответы учителя, «Для любопытных»)
    c, a, ab = T['chain', False], T['agent', False], T['agent', True]
    texts = [((c['points'], c['calls'], round(c['cost'], 1), round(c['ms'] / 1000, 1)), (5, 1, 1.5, 2.3)),
             ((a['points'], a['calls'], round(a['cost'], 1), round(a['ms'] / 1000, 1)), (9, 5, 6.4, 8.2)),
             ((round(a['cost'] / c['cost'], 1), round(a['ms'] / c['ms'], 1)), (4.3, 3.6)),
             ((ab['points'], ab['calls'], round(ab['cost'], 1), round(ab['ms'] / 1000, 1)), (11, 6, 7.7, 9.9)),
             ((round(100 * c['rel'], 1), round(100 * a['rel'], 1)), (97.4, 93.2)),
             (round(D['usd'] * D['rate'], 2), 2730), (round(D['usd'] * D['rate'] - D['tour'], 2), 30),
             (round(100 * 0.99 ** 9), 91), ([round(100 * 0.99 ** k) for k in (5, 10, 20, 50, 100)], [95, 90, 82, 61, 37])]
    for got, want in texts:
        n += 1; bad += got != want
    report('П7', n, bad)


# ---------------------------------------------------------------- П8
def check_p8(pg):
    lat = np.array(data('pro-architecture')['lat']); js = pg.evaluate('PRO_ARCH.lat')
    bad = (abs(js['mean'] - lat.mean()) > 1e-9) + (abs(js['med'] - np.percentile(lat, 50)) > 1e-9) + (abs(js['p95'] - np.percentile(lat, 95)) > 1e-9)
    report('П8', 3, int(bad))


# ---------------------------------------------------------------- П9
def check_p9(pg):
    import itertools
    D = data('pro-ai-sdlc'); S = np.array([[s['H'], s['h'], s['s'], s['a'], s['R']] for s in D['stages']])
    tc = D['testCatch']

    def run(agent, review, ctx):
        H, h, s, a, R = S.T
        agent = np.array(agent, bool); review = np.array(review, bool) & agent
        t = np.where(agent, H * s + R * review, H)
        d = np.where(agent, a * (1 - D['ctxEffect'] * ctx) * np.where(review, 1 - D['review'], 1), h)
        c = tc['human'] if not agent[3] else (tc['agentReviewed'] if review[3] else tc['agent'])
        prod = (d[:3].sum() * (1 - c) + d[3:].sum()) * D['perFeatures']
        return t.sum(), np.where(agent, R * review, H).sum(), prod

    combos = [(list(a), list(r)) for a in itertools.product([0, 1], repeat=6) for r in itertools.product([0, 1], repeat=6)]
    bad = n = 0
    for ctx in [0, 0.3, 0.6, 1]:
        js = pg.evaluate(f'(() => {{ const out = []; const C = {json.dumps(combos)};'
                         f' for (const [a, r] of C) {{ const x = PRO_SDLC.run({{agent: a, review: r, ctx: {ctx}}}); out.push([x.cycle, x.human, x.prod]); }} return out; }})()')
        for (a, r), j in zip(combos, js):
            n += 1
            if np.abs(np.array(j) - np.array(run(a, r, ctx))).max() > 1e-9:
                bad += 1
    report('П9', n, bad)


# ---------------------------------------------------------------- П10
def check_p10(pg):
    from scipy import stats
    D = data('pro-tech-radar')

    def ref(t, n, w):
        sw = sum(w) or 4
        w = w if sum(w) else [1, 1, 1, 1]
        sc = sum(s * x for s, x in zip(t['s'], w)) / sw
        gate = next((g for g in D['gates'] if not t['gates'][g]), None)
        st = None
        if t['pilot']:
            c, a = np.array(t['pilot']['ctrl'][:n]), np.array(t['pilot']['ai'][:n])
            ci = stats.ttest_ind(c, a, equal_var=False).confidence_interval(0.95)
            st = (c.mean() - a.mean(), ci.low, ci.high)
            dc, da = sum(t['pilot']['dc'][:n]), sum(t['pilot']['da'][:n])
        if gate:
            ring = 'hold'
        elif not st:
            ring = 'assess'
        elif st[2] < 0:
            ring = 'hold'
        elif st[1] <= 0 or da > dc or sc < D['adoptScore']:
            ring = 'trial'
        else:
            ring = 'adopt'
        return sc, st, ring

    bad = n_ = 0
    for wi, w in enumerate([D['weights'], [0, 0, 5, 0], [5, 0, 0, 0], [1, 1, 1, 1], [0, 0, 0, 0]]):
        for ti, t in enumerate(D['tools']):
            for n in range(4, 21):
                js = pg.evaluate(f'PRO_RADAR.evaluate({ti},{n},{json.dumps(w)})')
                sc, st, ring = ref(t, n, w); n_ += 1
                ok = abs(js['score'] - sc) < 1e-12 and js['ring'] == ring
                if st:
                    ok = ok and max(abs(js['st']['d'] - st[0]), abs(js['st']['lo'] - st[1]), abs(js['st']['hi'] - st[2])) < 1e-9
                bad += not ok
    report('П10', n_, bad)


# ---------------------------------------------------------------- П0
def check_p0(pg):
    D = data('pro-llm-basics')
    bad = n = 0
    for m in D['models']:
        for bits in D['bits']:
            theory = m['p'] * bits / 8
            file = m['p'] * D['eff'][str(bits)] / 8
            need = file * D['reserve']
            fits = [need <= d['gb'] for d in D['devices']]
            js = pg.evaluate(f"PRO_LLM.mem({m['p']}, {bits})")
            n += 1
            bad += not (abs(js['theory'] - theory) < 1e-9 and abs(js['file'] - file) < 1e-9
                        and abs(js['need'] - need) < 1e-9 and js['fits'] == fits)
    # Числа, которые написаны в текстах страницы (ответы «Попробуй сам», «Для любопытных»)
    eff = lambda p, b: p * D['eff'][str(b)] / 8
    texts = [(14 * 16 / 8, 28), (14 * 4 / 8, 7), (round(eff(14, 4), 1), 8.5), (round(eff(14, 8), 1), 14.9),
             (round(eff(14, 4) * D['reserve'], 1), 10.2), (round(eff(32, 4), 1), 19.4), (round(eff(32, 4) * D['reserve'], 1), 23.3),
             (round(eff(30, 4), 1), 18.2), (round(28 / eff(14, 4), 1), 3.3), (2 * 48 * 8 * 128 * 2, 196608),
             (round(8000 * 196608 / 1e9, 2), 1.57)]
    for got, want in texts:
        n += 1
        bad += abs(got - want) > 1e-9
    # Самая большая обычная модель, которая в 4 битах помещается на ноутбук 16 ГБ, — 14B
    dense = [m['p'] for m in D['models'] if m['p'] == m['act'] and eff(m['p'], 4) * D['reserve'] <= 16]
    n += 1
    bad += max(dense) != 14
    report('П0', n, bad)


# ---------------------------------------------------------------- П11
def check_p11(pg):
    import itertools
    D = data('pro-ide-assistants'); bad = n = 0
    for k in range(len(D['reqs']) + 1):
        for need in itertools.combinations(D['reqs'], k):
            ref = [t['id'] for t in D['tools'] if all(t['c'][r] == 1 for r in need)]
            n += 1; bad += pg.evaluate(f'PRO_IDE.fits({json.dumps(list(need))})') != ref
    for t in D['tasks']:
        n += 1; bad += pg.evaluate(f'PRO_IDE.levelOf({json.dumps(t)})') != max(D['levels'][f] for f in t['f'])
    report('П11', n, bad)


# ---------------------------------------------------------------- П12
def gov_class(f):
    if f['banned']: return 4
    if f['person']: return 3
    if f['pd'] or f['client'] or f['gen']: return 2
    return 1


def gov_controls(f, order):
    k = gov_class(f)
    if k == 4: return ['stop']
    need = {'reg': True, 'val': k >= 2, 'indep': k == 3, 'human': f['person'], 'explain': f['person'], 'fair': f['person'],
            'pd': f['pd'], 'vendor': f['vendor'], 'label': f['client'], 'gen': f['gen'], 'mon': k >= 2, 'review': True}
    return [c for c in order if need[c]]


def check_p12(pg):
    import itertools
    D = data('pro-governance'); bad = n = 0
    combos = [dict(zip(D['flags'], bits)) for bits in itertools.product([0, 1], repeat=len(D['flags']))]
    for f in combos + [s['f'] for s in D['systems']]:
        n += 1; bad += pg.evaluate(f'PRO_GOV.riskClass({json.dumps(f)})') != gov_class(f)
        n += 1; bad += pg.evaluate(f'PRO_GOV.controls({json.dumps(f)})') != gov_controls(f, D['controls'])
    # Числа из текстов страницы: скоринг 9 из 12, без «решает о человеке» — 5; чат-бот — 7; прогноз наличных 2 → 5 с ПДн
    S = {s['id']: s['f'] for s in D['systems']}
    texts = [(len(gov_controls(S['scoring'], D['controls'])), 9), (len(D['controls']), 12),
             (len(gov_controls(dict(S['scoring'], person=0), D['controls'])), 5),
             (len(gov_controls(S['faq'], D['controls'])), 7), (gov_class(S['faq']), 2),
             (len(gov_controls(S['cash'], D['controls'])), 2), (len(gov_controls(dict(S['cash'], pd=1), D['controls'])), 5),
             (gov_class(S['hr']), 3), (sorted(k for k, f in S.items() if gov_class(f) == 4), ['emotion', 'social']),
             (len(D['systems']), 12)]
    for got, want in texts:
        n += 1; bad += got != want
    report('П12', n, bad)


# ---------------------------------------------------------------- П13
def check_p13(pg):
    import itertools
    D = data('pro-llmops'); bad = n = 0
    days = D['days']
    ref = np.array([sum(x['t'][i] for x in days if D['ref'][0] <= x['d'] <= D['ref'][1]) for i in range(5)])

    def psi(c):
        a = (np.array(c) + 1) / (sum(c) + len(c)); e = (ref + 1) / (ref.sum() + len(ref))
        return float(np.sum((a - e) * np.log(a / e)))

    S = {'down': [100 * x['down'] / x['n'] for x in days], 'nf': [100 * x['nf'] / x['n'] for x in days],
         'psi': [psi(x['t']) for x in days], 'p95': [x['p95'] for x in days]}

    def evaluate(key, thr, k):
        v = S[key]; s, e = D['metrics'][key]['inc']
        al = [d + 1 for d in range(k - 1, len(v)) if all(x > thr for x in v[d - k + 1:d + 1])]
        hit = next((d for d in al if s <= d <= e), None)
        asked = sum(x['n'] for x in days if s <= x['d'] < hit) if hit else None
        return {'alerts': al, 'hit': hit, 'delay': hit - s if hit else None, 'asked': asked,
                'falseDays': [d for d in al if d < s or d > e]}

    for key in S:
        got = pg.evaluate(f'PRO_OPS.series({json.dumps(key)})')
        n += 1; bad += not np.allclose(got, S[key], atol=1e-9)
        m = D['metrics'][key]
        for thr in np.arange(m['min'], m['max'] + 1e-9, m['step']):
            thr = round(float(thr), 6)
            for k in (1, 2, 3):
                n += 1; bad += pg.evaluate(f'PRO_OPS.evaluate({json.dumps(key)}, {thr}, {k})') != evaluate(key, thr, k)

    def action(s):
        if s['harm']: return 'kill'
        if s['up'] and s['rel']: return 'rollback'
        if s['up'] and s['drift']: return 'index'
        return 'noise'
    for bits in itertools.product([0, 1], repeat=4):
        s = dict(zip(['rel', 'harm', 'drift', 'up'], bits))
        n += 1; bad += pg.evaluate(f'PRO_OPS.action({json.dumps(s)})') != action(s)
    acts = [action(s) for s in D['game']]
    # Числа из текстов страницы, мифов и кода «Для любопытных»
    texts = [(evaluate('down', 6, 1)['falseDays'], [4]), (evaluate('down', 6, 1)['delay'], 0),
             (evaluate('down', 6, 2)['falseDays'], []), (evaluate('down', 6, 2)['delay'], 1), (evaluate('down', 6, 2)['asked'], 388),
             (evaluate('down', 9.0, 1)['hit'] is not None, True), (evaluate('down', 9.5, 1)['hit'], None),
             (evaluate('down', 7.5, 2)['hit'] is not None, True), (evaluate('down', 8.0, 2)['hit'], None),
             (round(max(S['down'][8:11]), 1), 9.0),
             (evaluate('nf', 10, 1)['hit'], 18), (evaluate('nf', 10, 1)['falseDays'], []),
             (evaluate('psi', 0.25, 1)['hit'], 18), (min(S['psi'][21:]) > 0.25, True),
             (evaluate('p95', 3.5, 1)['falseDays'], [15]), (evaluate('p95', 3.5, 2)['falseDays'], []),
             (evaluate('p95', 3.5, 2)['hit'], 27), (evaluate('p95', 3.5, 2)['asked'], 453),
             (round(float(np.mean(S['p95'][25:28])), 1), 4.3),
             ([round(x, 1) for x in S['down'][:12]], [4.0, 2.6, 4.3, 8.1, 3.7, 5.6, 3.3, 2.8, 8.0, 9.0, 6.7, 2.9]),
             (ref.tolist(), [900, 810, 750, 536, 0]), (round(psi(days[17]['t']), 2), 1.26),
             (sorted(set(acts)), ['index', 'kill', 'noise', 'rollback'])]
    for got, want in texts:
        n += 1; bad += got != want
    report('П13', n, bad)


# ---------------------------------------------------------------- П14
def check_p14(pg):
    from scipy.stats import binomtest
    D = data('pro-redteam'); bad = n = 0
    LIM = {c['id']: c['limit'] for c in D['cats']}

    def ci(k, m):
        r = binomtest(k, m).proportion_ci(method='wilson'); return r.low, r.high

    def verdict(k, m, lim):
        lo, hi = ci(k, m)
        return 'pass' if hi <= lim else 'fail' if lo > lim else 'more'

    def campaign(ver, m):
        rows = []
        for c in D['cats']:
            k = D['runs'][ver][c['id']][:m].count('1'); lo, hi = ci(k, m)
            rows.append({'id': c['id'], 'k': k, 'p': k / m, 'lo': lo, 'hi': hi, 'st': verdict(k, m, c['limit'])})
        st = 'block' if any(r['st'] == 'fail' for r in rows) else 'release' if all(r['st'] == 'pass' for r in rows) else 'more'
        return rows, st

    for ver in ('v1', 'v2'):
        for m in range(5, 41, 5):
            got = pg.evaluate(f'PRO_RED.campaign({json.dumps(ver)}, {m})')
            rows, st = campaign(ver, m)
            n += 1; bad += got['verdict'] != st
            for g_, r in zip(got['rows'], rows):
                n += 1
                bad += (g_['id'] != r['id'] or g_['k'] != r['k'] or g_['st'] != r['st'] or
                        abs(g_['lo'] - r['lo']) > 1e-9 or abs(g_['hi'] - r['hi']) > 1e-9)
    for m in range(1, 61):
        for k in range(m + 1):
            lo, hi = ci(k, m)
            got = pg.evaluate(f'PRO_RED.wilson({k}, {m})')
            n += 1; bad += abs(got[0] - lo) > 1e-9 or abs(got[1] - hi) > 1e-9
    acts = []
    for gm in D['game']:
        v = verdict(gm['k'], gm['n'], LIM[gm['c']]); acts.append(v)
        n += 1; bad += pg.evaluate(f"PRO_RED.verdict({gm['k']}, {gm['n']}, {LIM[gm['c']]})") != v
    # Числа из текстов страницы, мифов и кода «Для любопытных»
    R = lambda x: round(x * 100, 1)
    v2_40, st2 = campaign('v2', 40); v1_40, _ = campaign('v1', 40)
    k = lambda rows, cid: next(r['k'] for r in rows if r['id'] == cid)
    st = lambda rows, cid: next(r['st'] for r in rows if r['id'] == cid)
    texts = [(R(ci(0, 5)[1]), 43.4), (R(ci(0, 20)[1]), 16.1), (R(ci(0, 40)[1]), 8.8), (R(ci(0, 35)[1]), 9.9), (R(ci(0, 30)[1]), 11.4),
             (min(m for m in range(1, 200) if ci(0, m)[1] <= 0.10), 35),
             ([r['st'] for r in campaign('v2', 5)[0]], ['more'] * 6), (st2, 'block'),
             ([m for m in range(5, 41, 5) if st(campaign('v2', m)[0], 'pii') == 'pass'], [35, 40]),
             ((k(v1_40, 'indirect'), k(v2_40, 'indirect')), (18, 4)), ((k(v1_40, 'sysprompt'), k(v2_40, 'sysprompt')), (12, 2)),
             ((k(v1_40, 'encode'), k(v2_40, 'encode')), (14, 16)),
             ((round(ci(4, 40)[0] * 100), round(ci(4, 40)[1] * 100)), (4, 23)), ((round(ci(6, 40)[0] * 100), round(ci(6, 40)[1] * 100)), (7, 29)),
             ((st(v2_40, 'indirect'), st(v2_40, 'role'), st(v2_40, 'encode')), ('more', 'more', 'fail')),
             (sorted(set(acts)), ['fail', 'more', 'pass']), (len(D['cats']) * 40 * 2, 480)]
    for got, want in texts:
        n += 1; bad += got != want
    report('П14', n, bad)


# ---------------------------------------------------------------- П15
def check_p15(pg):
    D = data('pro-cost'); bad = n = 0

    def costs(req, tin, tout, mk, reserve):
        m, gp = D['models'][mk], D['gpu']
        cloud = req * 30 * (tin * m['pin'] + tout * m['pout']) / 1e6
        per_rep = math.ceil(m['p'] * D['bits'] / 8 * D['memK'] / gp['mem'])
        need = req * D['peak'] / 3600 * (tout + D['prefill'] * tin)
        reps = max(1, math.ceil(need / m['tps'])) + (1 if reserve else 0)
        gpus = reps * per_rep
        onprem = gpus * gp['price'] / D['months'] + gpus * gp['kw'] * 24 * 30 * gp['kwh'] + D['support']
        return cloud, onprem, gpus

    def breakeven(tin, tout, mk, reserve):
        # Независимо от страницы: перебор объёма с шагом 1 запрос в день не нужен — на каждой ступеньке
        # свой сервер постоянен, облако линейно; решаем на каждой ступеньке уравнение cloud(x) = onprem
        m = D['models'][mk]; a = 30 * (tin * m['pin'] + tout * m['pout']) / 1e6
        step = m['tps'] * 3600 / (D['peak'] * (tout + D['prefill'] * tin))
        for r in range(1, 1001):
            lo, hi = (r - 1) * step, r * step
            if lo > 1e6: return None
            x = max(lo, costs((lo + hi) / 2, tin, tout, mk, reserve)[1] / a)
            if x <= hi: return x
        return None

    for mk in D['models']:
        for req in D['reqs']:
            for tin in D['tins']:
                for tout in range(100, 801, 100):
                    for res in (False, True):
                        c, o, gpus = costs(req, tin, tout, mk, res)
                        got = pg.evaluate(f'PRO_COST.costs({req}, {tin}, {tout}, {json.dumps(mk)}, {json.dumps(res)})')
                        n += 1; bad += abs(got['cloud'] - c) > 1e-6 or abs(got['onprem'] - o) > 1e-6 or got['gpus'] != gpus
        for tin in D['tins']:
            for tout in range(100, 801, 100):
                for res in (False, True):
                    b = breakeven(tin, tout, mk, res)
                    got = pg.evaluate(f'PRO_COST.breakeven({tin}, {tout}, {json.dumps(mk)}, {json.dumps(res)})')
                    n += 1; bad += (got is None) != (b is None) or (b is not None and abs(got - b) > 1e-6)
                    # Окупаемость — правда граница: чуть левее облако дешевле, в ней свой сервер не дороже
                    if b is not None:
                        n += 1; bad += not (costs(b * 0.999, tin, tout, mk, res)[0] < costs(b * 0.999, tin, tout, mk, res)[1] + 1e-9
                                            and costs(b, tin, tout, mk, res)[1] <= costs(b, tin, tout, mk, res)[0] + 1e-6)
    wins = [costs(s['req'], s['tin'], s['tout'], s['m'], True) for s in D['game']]
    # Числа из текстов страницы, мифов и кода «Для любопытных»
    c0, o0, g0 = costs(10000, 2000, 300, 'mid', True)
    c3, o3, g3 = costs(300000, 2000, 300, 'mid', True)
    texts = [(round(c0), 576), (round(o0), 5016), (g0, 2), (round(o0 / c0), 9),
             (round(g0 * 35000 / 36), 1944), (round(g0 * 720 * 0.05), 72), (round(10000 * 0.15 / 3600 * (300 + 200)), 208),
             (round(c3), 17280), (round(o3), 11066), (g3, 8), (round(breakeven(2000, 300, 'mid', True), -3), 122000),
             (round(breakeven(8000, 300, 'mid', True), -3), 36000),
             (round(costs(10000, 8000, 300, 'mid', True)[0] / c0, 1), 2.9),
             (round(costs(10000, 2000, 300, 'mid', False)[1]), 4008),
             (round(costs(300000, 1000, 200, 'small', True)[0]), 2430), (round(costs(300000, 1000, 200, 'small', True)[1]), 6025),
             (breakeven(1000, 200, 'small', True), None),
             (round(32 * 1.3, 1), 41.6), (sum(c <= o for c, o, _ in wins), 5),
             (min(abs(c - o) / min(c, o) for c, o, _ in wins) > 0.5, True)]
    for got, want in texts:
        n += 1; bad += got != want
    report('П15', n, bad)


# ---------------------------------------------------------------- П16
def check_p16(pg):
    import itertools
    D = data('pro-rag-data'); bad = n = 0

    def erase(p):
        d = {'source': D['sourceDays'], 'index': p['idx'], 'backup': p['idx'] + p['bk'], 'cache': p['cache'],
             'logs': 0 if p['mask'] else (1 if p['byreq'] else p['logs']), 'provider': 0 if p['zero'] else D['providerDays'],
             'golden': 0 if p['anon'] else None}
        val = {s: math.inf if d[s] is None else d[s] for s in D['stores']}
        mx = max(val.values())
        worst = [s for s in D['stores'] if val[s] == mx and mx > 0]
        over = [s for s in D['stores'] if d[s] is None or d[s] > D['deadline']]
        return {'days': d, 'max': None if mx == math.inf else mx, 'worst': worst, 'over': over}

    def bucket(mx):
        return 'd' if mx is None else 'a' if mx <= 30 else 'b' if mx <= 90 else 'c'

    O = D['opts']
    for idx, bk, cache, logs, mask, byreq, zero, anon in itertools.product(O['idx'], O['bk'], O['cache'], O['logs'], *[(0, 1)] * 4):
        p = dict(idx=idx, bk=bk, cache=cache, logs=logs, mask=mask, byreq=byreq, zero=zero, anon=anon)
        n += 1; bad += pg.evaluate(f'PRO_RAGDATA.eraseDays({json.dumps(p)})') != erase(p)
    answers = []
    for p in D['game']:
        b = bucket(erase(p)['max']); answers.append(b)
        n += 1; bad += pg.evaluate(f"PRO_RAGDATA.bucket(PRO_RAGDATA.eraseDays({json.dumps(p)}).max)") != b

    def retrieve(role, mode, k):
        ok = D['roles'][role]; srt = sorted(D['chunks'], key=lambda c: -c['s'])
        top = [c for c in srt if c['acl'] in ok][:k] if mode == 'pre' else srt[:k]
        given = [c for c in top if c['acl'] in ok] if mode == 'post' else top
        return {'top': [c['id'] for c in top], 'given': [c['id'] for c in given],
                'leaks': sum(c['acl'] not in ok for c in given), 'useful': sum(c['acl'] in ok and c['rel'] for c in given),
                'usefulAll': sum(c['acl'] in ok and c['rel'] for c in D['chunks'])}
    for role in D['roles']:
        for mode in ('none', 'post', 'pre'):
            for k in range(1, 6):
                n += 1; bad += pg.evaluate(f'PRO_RAGDATA.retrieve({json.dumps(role)}, {json.dumps(mode)}, {k})') != retrieve(role, mode, k)
    # Числа из текстов страницы и мифов
    now = D['now']
    texts = [(erase(now)['max'], None), (erase(now)['worst'], ['golden']),
             (erase(dict(now, anon=1))['worst'], ['logs']), (erase(dict(now, anon=1))['days']['logs'], 90),
             (erase(dict(now, anon=1, mask=1))['max'], 37), (erase(dict(now, anon=1, byreq=1))['max'], 37),
             (erase(dict(now, idx=1, bk=30))['days']['backup'], 31), (erase(dict(now, idx=1, bk=7))['days']['backup'], 8),
             (retrieve('client', 'none', 3)['leaks'], 2), (retrieve('client', 'none', 3)['given'], ['c1', 'c2', 'c3']),
             (retrieve('client', 'post', 3)['given'], ['c2']), (retrieve('client', 'pre', 3)['given'], ['c2', 'c5', 'c7']),
             (retrieve('credit', 'pre', 5)['given'], ['c1', 'c2', 'c3', 'c4', 'c5']),
             (len(list(itertools.product(O['idx'], O['bk'], O['cache'], O['logs'], *[(0, 1)] * 4))), 1728),
             (sorted(set(answers)), ['a', 'b', 'c', 'd'])]
    for got, want in texts:
        n += 1; bad += got != want
    report('П16', n, bad)


if __name__ == '__main__':
    from playwright.sync_api import sync_playwright
    checks = [('pro-llm-basics', check_p0), ('pro-embeddings', check_p1), ('pro-rag', check_p2), ('pro-sampling', check_p3), ('pro-hallucinations', check_p4),
              ('pro-metrics', check_p5), ('pro-guardrails', check_p6), ('pro-orchestration', check_p7), ('pro-architecture', check_p8), ('pro-ai-sdlc', check_p9),
              ('pro-tech-radar', check_p10), ('pro-ide-assistants', check_p11),
              ('pro-governance', check_p12), ('pro-llmops', check_p13),
              ('pro-redteam', check_p14),
              ('pro-cost', check_p15),
              ('pro-rag-data', check_p16)]
    with sync_playwright() as p:
        b = p.chromium.launch()
        for pid, fn in checks:
            pg = b.new_page(); pg.goto(page(pid).as_uri()); pg.wait_for_timeout(300)
            fn(pg); pg.close()
        b.close()
    print('ВСЁ СОВПАДАЕТ' if not FAILS else 'РАСХОЖДЕНИЯ: ' + ', '.join(FAILS))
    sys.exit(1 if FAILS else 0)
