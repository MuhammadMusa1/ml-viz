"""Сверка карты понятий курса (window.CONCEPTS в assets/catalog.js) с текстами уроков и словарём.

Карта: для каждой страницы урока intro — понятия, которые она вводит; mentions — понятия, которые она
сознательно называет раньше времени. Понятие = статья GLOSSARY с id (термины «Для профи» — не понятия курса).

Что проверяется:
  1. В карте ровно страницы уроков 0–24 из каталога; id в intro и mentions есть в словаре.
  2. Каждое понятие словаря вводится ровно на одной странице урока («термин есть в словаре» — и наоборот).
  3. Страница, которая вводит понятие, действительно его называет (текст для ученика).
  4. Понятие не раньше, чем введено: если термин стоит в тексте страницы раньше урока, где его вводят,
     то либо в том же абзаце есть «урок N» (N — урок, где вводят), либо понятие в mentions страницы.
     Понятие со страницы «по желанию» (optional) на обязательных страницах — по тому же правилу.
  5. Глава совпадает с уроком: в таблице «Уроки сайта и главы книги» (book/index.html) у урока «Отличается»
     ровно тогда, когда у его страницы есть поле nb (карточка урока показывает расхождение).
Текст для ученика — STR.ru страницы без «Для учителя» и подписи сайта, без кода и «Для разработчика»; плюс мифы урока.
Мостик (bridge) к следующему уроку не считается: он и должен называть новое.

Запуск: python tools/check_concepts.py
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CAT = (ROOT / 'assets' / 'catalog.js').read_text(encoding='utf-8')
BOOK = (ROOT / 'book' / 'index.html').read_text(encoding='utf-8')
errors = []

# ---------- словарь ----------
gl = CAT[CAT.index('window.GLOSSARY = ['):]
gl = gl[:gl.index('\n];')]
GLOSS = {}   # id → [регулярки]
n_terms = 0
for m in re.finditer(r"^\s*\{ (?:id: '(\w+)', )?(pro: true, |nopro: true, )?re: '((?:[^'\\]|\\.)*)'", gl, re.M):
    n_terms += 1
    cid, flag, rx = m.group(1), m.group(2), m.group(3).replace('\\\\', '\\')
    if flag and flag.startswith('pro'):
        continue                                    # термин раздела «Для профи», на уроках не подсвечивается
    if not cid:
        errors.append(f'в словаре термин без id (понятие курса): {rx}')
        continue
    GLOSS.setdefault(cid, []).append(re.compile(r'(?<!\w)(?:' + rx + r')(?!\w)', re.I))

# ---------- страницы уроков из каталога ----------
items_src = CAT[:CAT.index('window.GLOSSARY = [')]
starts = [m for m in re.finditer(r"\{ id: '([\w-]+)',\s*lesson: (\d+|null)", items_src)]
PAGES = []          # по порядку курса: {id, lesson, optional, nb, myths}
for i, m in enumerate(starts):
    if m.group(2) == 'null':
        continue
    seg = items_src[m.start(): starts[i + 1].start() if i + 1 < len(starts) else len(items_src)]
    first = seg.split('\n', 1)[0]
    if re.search(r'\b(pro|math|py):', first):
        continue
    myths = ''
    mm = re.search(r'myths: \{ ru: \[(.*?)\] \}', seg, re.S)
    if mm:
        myths = ' '.join(re.findall(r"'((?:[^'\\]|\\.)*)'", mm.group(1)))
    PAGES.append({'id': m.group(1), 'lesson': int(m.group(2)), 'optional': 'optional: true' in first,
                  'nb': bool(re.search(r'\n\s*nb: \{', seg)), 'myths': myths})
ORDER = {p['id']: k for k, p in enumerate(PAGES)}
PAGE = {p['id']: p for p in PAGES}

CON = json.loads(CAT.split('/* concepts:start */')[1].split('/* concepts:end */')[0])
if set(CON) != set(ORDER):
    errors.append(f'карта и каталог расходятся: нет в карте {sorted(set(ORDER) - set(CON))}, лишние {sorted(set(CON) - set(ORDER))}')
INTRO = {}
for pid, c in CON.items():
    for cid in c['intro'] + c['mentions']:
        if cid not in GLOSS:
            errors.append(f'{pid}: понятия «{cid}» нет в словаре (GLOSSARY id)')
    for cid in c['intro']:
        if cid in INTRO:
            errors.append(f'понятие «{cid}» вводят две страницы: {INTRO[cid]} и {pid}')
        INTRO.setdefault(cid, pid)
for cid in GLOSS:
    if cid not in INTRO:
        errors.append(f'понятие словаря «{cid}» не вводит ни одна страница урока (добавь в intro карты)')

# ---------- тексты для ученика ----------
SKIP = {'teacherBody', 'teacherTitle', 'footer', 'colab', 'bridge'}


def paragraphs(pid):
    s = (ROOT / 'viz' / pid / 'index.html').read_text(encoding='utf-8')
    ru = s.split('ru: {', 1)[1].split('/* tg:start', 1)[0]
    out = []
    for m in re.finditer(r"^        (\w+):\s*((?:'(?:[^'\\]|\\.)*'(?:\s*\+\s*)?)+)", ru, re.M):
        if m.group(1) in SKIP:
            continue
        v = ''.join(re.findall(r"'((?:[^'\\]|\\.)*)'", m.group(2)))
        v = re.sub(r'<details class="dev">.*?</details>', ' ', v)
        v = re.sub(r'<code>.*?</code>', ' ', v)
        for part in re.split(r'</p>|</li>|<br>', v):
            t = re.sub(r'<[^>]+>', ' ', part).replace('\\', '')
            if t.strip():
                out.append((m.group(1), t))
    if PAGE[pid]['myths']:
        out.append(('myths', PAGE[pid]['myths']))
    return out


uses = 0
for p in PAGES:
    pid = p['id']
    found = set()
    for key, txt in paragraphs(pid):
        for cid, rxs in GLOSS.items():
            if not any(r.search(txt) for r in rxs):
                continue
            found.add(cid)
            ip = INTRO.get(cid)
            if not ip or ip == pid:
                continue
            later = ORDER[ip] > ORDER[pid]
            optional = PAGE[ip]['optional'] and not p['optional'] and not later
            if not (later or optional) or cid in CON[pid]['mentions']:
                continue
            n = PAGE[ip]['lesson']
            if any(int(x) == n for x in re.findall(r'урок\w*\s+(\d+)', txt)):
                continue
            why = f'введено на уроке {n} ({ip})' + (' — это страница по желанию' if optional else '')
            errors.append(f'урок {p["lesson"]} {pid} [{key}]: «{cid}» раньше времени, {why}: …{txt.strip()[:110]}…')
    uses += len(found)
    for cid in CON[pid]['intro']:
        if cid not in found:
            errors.append(f'{pid} вводит «{cid}», но в тексте страницы этого термина нет')

# ---------- главы книги ----------
rows = dict(re.findall(r'<tr><td class="n">(\d+)</td><td>.*?</td><td>.*?</td><td>(.*?)</td></tr>', BOOK))
for n in range(1, 25):
    if str(n) not in rows:
        errors.append(f'в таблице глав книги нет урока {n}')
        continue
    differs = 'Отличается' in rows[str(n)]
    has_nb = any(p['nb'] for p in PAGES if p['lesson'] == n)
    if differs != has_nb:
        errors.append(f'урок {n}: в таблице глав «{"Отличается" if differs else "Совпадают"}», а поля nb в каталоге {"нет" if differs else "есть"}')

print(f'Терминов в словаре: {n_terms}, понятий курса: {len(GLOSS)}, страниц уроков: {len(PAGES)}, упоминаний понятий: {uses}')
if errors:
    print(f'ОШИБКИ ({len(errors)}):')
    for e in errors:
        print('  x', e)
    sys.exit(1)
print('Карта понятий сходится с текстами, словарём и учебником.')
