"""Сверка страницы setup/index.html («Свой проект на компьютере») с настоящим запуском.

Файлы проекта лежат в странице между метками /* data:start */ … /* data:end */ (строгий JSON).
Скрипт собирает из них проект во временной папке, кладёт рядом data/penguins.csv и проверяет то,
что страница обещает в блоках «Что должно получиться» и «Если не так»:
  * python model.py печатает число верных ответов на test и сохраняет модель в model.joblib (joblib);
  * app.py берёт из своего модуля model.py имена, загружает готовую модель из model.joblib (не учит заново),
    без model.joblib падает с FileNotFoundError, читает пароль из .env и поднимает приложение Gradio
    на http://127.0.0.1:7860 (без share=True: только на этом компьютере);
  * без .env app.py падает с KeyError, в новом окружении без пакетов — ModuleNotFoundError;
  * python -m venv создаёт .venv со скриптами activate;
  * .gitignore прячет от git .env, .venv/, __pycache__/ и model.joblib, а .env.example и код — нет;
  * имя пакета для pip и имя для import разные: scikit-learn → sklearn, python-dotenv → dotenv;
  * сообщения Windows «python не является командой» — те, что пишет русская Windows (только на ней).
Нужны пакеты scikit-learn, pandas, gradio, python-dotenv, joblib и git.
Запуск: python tools/check_setup.py
"""
import importlib.metadata as md
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

from expect import done, expect

ROOT = Path(__file__).resolve().parent.parent
page = (ROOT / 'setup' / 'index.html').read_text(encoding='utf-8')
BS = chr(92)
data = json.loads(page.split('/* data:start */')[1].split('/* data:end */')[0])
# Тексты в STR — строки JS: там \' и \\ вместо ' и \
text_js = page.replace(BS + "'", "'").replace(BS + BS, BS)
files = dict(data['files'])
ENV = {k: v for k, v in os.environ.items() if k != 'APP_PASSWORD'}
ENV.update(PYTHONUTF8='1', PYTHONIOENCODING='utf-8', GRADIO_ANALYTICS_ENABLED='False', PYTHONDONTWRITEBYTECODE='')


def run(args, cwd, **kw):
    r = subprocess.run(args, cwd=cwd, capture_output=True, text=True, encoding='utf-8', env=ENV, **kw)
    return r.returncode, r.stdout.strip(), r.stderr.strip()


def last(text):
    return text.strip().splitlines()[-1] if text.strip() else ''


def on_page(what, text):
    """Вывод, который показывает страница, должен быть в её текстах дословно."""
    expect(f'на странице есть «{text}» ({what})', text in text_js, True)


def frame(err, name):
    """Строка трейсбека про свой файл: «File "…\\app.py", line 27, in <module>» → «app.py", line 27, in <module>»."""
    return next((l.strip().rsplit(BS, 1)[-1].rsplit('/', 1)[-1] for l in err.splitlines() if l.strip().startswith('File') and name in l), '')


tmp = Path(tempfile.mkdtemp(prefix='penguin-app-'))
proj = tmp / 'penguin-app'
try:
    proj.mkdir()
    for name, text in files.items():
        if name != '.env':   # .env появится в шаге 4: сначала проверим, что без него
            (proj / name).write_text(text, encoding='utf-8')
    (proj / 'data').mkdir()
    shutil.copy(ROOT / 'data' / 'penguins.csv', proj / 'data' / 'penguins.csv')
    print('Файлы проекта:', ', '.join(sorted(files)) + ', data/penguins.csv')

    # 1. Модель: свой модуль запускается сам и печатает результат на test
    code, out, err = run([sys.executable, 'model.py'], proj)
    print('python model.py →', out or err)
    expect('python model.py работает', code, 0)
    expect('model.py: верно на test и модель сохранена', out, 'Верно на test: 67 из 69\nМодель сохранена: model.joblib')
    for line in out.splitlines():
        on_page('вывод model.py', line)
    expect('model.py: появился файл model.joblib', (proj / 'model.joblib').exists(), True)
    lazy = (
        'import pandas as pd\n'
        'from sklearn.dummy import DummyClassifier\n'
        'from sklearn.model_selection import train_test_split\n'
        'import model\n'
        'df = pd.read_csv(model.DATA).drop(columns=["sex"]).dropna()\n'
        'X_tr, X_te, y_tr, y_te = train_test_split(df[model.FEATURES], df["species"], test_size=0.2, random_state=42)\n'
        'print(int((DummyClassifier(strategy="most_frequent").fit(X_tr, y_tr).predict(X_te) == y_te).sum()))\n'
    )
    _, lz, _ = run([sys.executable, '-c', lazy], proj)
    expect('«ленивая» модель на test (35 из 69)', lz, '35')

    # 2. Тот же результат, если запустить из другой папки: путь к данным — от файла model.py
    code, out2, err = run([sys.executable, str(proj / 'model.py')], tmp)
    expect('model.py из другой папки', out2, out)

    # 2б. Без model.joblib приложение падает на загрузке модели — так бывает после git clone, пока не запустили model.py
    (proj / 'model.joblib').rename(tmp / 'model.joblib')
    code, out, err = run([sys.executable, 'app.py'], proj)
    print('app.py без model.joblib →', last(err))
    expect('app.py без model.joblib: FileNotFoundError', last(err).startswith('FileNotFoundError: [Errno 2] No such file or directory') and 'model.joblib' in last(err), True)
    on_page('ошибка без model.joblib', 'FileNotFoundError: [Errno 2] No such file or directory')
    (tmp / 'model.joblib').rename(proj / 'model.joblib')

    # 3. Без .env приложение падает на пароле — так бывает после git clone
    code, out, err = run([sys.executable, 'app.py'], proj)
    print('app.py без .env →', last(err))
    expect('app.py без .env: KeyError', last(err), "KeyError: 'APP_PASSWORD'")
    print('   ', frame(err, 'app.py'))
    on_page('трейсбек без .env (игра)', frame(err, 'app.py'))
    on_page('ошибка без .env', "KeyError: 'APP_PASSWORD'")

    # 4. С .env: приложение поднимается на 127.0.0.1:7860, модель отвечает
    (proj / '.env').write_text(files['.env'], encoding='utf-8')
    probe = (
        'import os, urllib.request\n'
        'import app\n'
        'app.demo.launch(auth=("class", os.environ["APP_PASSWORD"]), prevent_thread_lock=True)\n'
        'print("HTTP", urllib.request.urlopen("http://127.0.0.1:7860/", timeout=20).status)\n'
        'print("guess", app.guess(39.1, 18.7), app.guess(46.5, 14.8), app.guess(49.0, 19.5))\n'
        'app.demo.close()\n'
    )
    code, out, err = run([sys.executable, '-c', probe], proj, timeout=180)
    print('app.py с .env →', ' | '.join(out.splitlines()))
    if code:
        print(err[-1500:])
    expect('app.py поднимается', code, 0)
    expect('app.py не учит модель заново (нет строки «Верно на test»)', 'Верно на test' in out, False)
    url = next((l for l in out.splitlines() if 'Running on local URL' in l), '')
    expect('Gradio: адрес приложения', url.split()[-1] if url else '', 'http://127.0.0.1:7860')
    on_page('адрес приложения', 'http://127.0.0.1:7860')
    expect('страница отвечает', 'HTTP 200' in out, True)
    expect('ответы модели (Adelie, Gentoo, Chinstrap)', next((l for l in out.splitlines() if l.startswith('guess')), ''),
           'guess Adelie Gentoo Chinstrap')

    # 5. Окружение: venv создаётся, в нём свои python и activate; пакетов там ещё нет
    code, out, err = run([sys.executable, '-m', 'venv', '--without-pip', '.venv'], proj, timeout=180)
    expect('python -m venv .venv', code, 0)
    scripts = proj / '.venv' / ('Scripts' if os.name == 'nt' else 'bin')
    for f in (['activate.bat', 'Activate.ps1', 'python.exe'] if os.name == 'nt' else ['activate', 'python']):
        expect(f'.venv: есть {f}', (scripts / f).exists(), True)
    vpy = str(scripts / ('python.exe' if os.name == 'nt' else 'python'))
    code, out, err = run([vpy, 'model.py'], proj)
    print('model.py в пустом .venv →', last(err))
    expect('пустое окружение: нет pandas (первый import)', last(err), "ModuleNotFoundError: No module named 'pandas'")
    on_page('ошибка без пакетов', "ModuleNotFoundError: No module named 'pandas'")
    print('   ', frame(err, 'model.py'))
    on_page('трейсбек без пакетов (игра)', frame(err, 'model.py'))
    code, out, err = run([vpy, '--version'], proj)
    print('версия Python в окружении:', out)
    expect('python --version: «Python 3.x.y»', out.startswith('Python 3.'), True)

    # 6. requirements.txt: каждый пакет установлен и даёт модуль, который импортирует проект
    dists = md.packages_distributions()
    reqs = [l.strip() for l in files['requirements.txt'].splitlines() if l.strip() and not l.startswith('#')]
    print('requirements.txt:', reqs)
    for mod, pkg in (('sklearn', 'scikit-learn'), ('dotenv', 'python-dotenv'), ('pandas', 'pandas'), ('gradio', 'gradio'), ('joblib', 'joblib')):
        expect(f'import {mod} ← pip install {pkg}', pkg in [d.lower() for d in dists.get(mod, [])], True)
        expect(f'{pkg} в requirements.txt', pkg in reqs, True)
        print(f'  pip install {pkg:14s} → import {mod}  ({md.version(pkg)})')

    # 7. .gitignore: секреты и пересоздаваемое не попадают в git, код и шаблон .env — попадают
    run([sys.executable, 'model.py'], proj, timeout=60)   # пусть будет __pycache__ от import model
    (proj / '__pycache__').mkdir(exist_ok=True)
    (proj / '__pycache__' / 'model.cpython-313.pyc').write_bytes(b'')
    run(['git', 'init', '-q'], proj)
    for p, ignored in (('.env', True), ('.venv/Scripts/python.exe', True), ('__pycache__/model.cpython-313.pyc', True), ('model.joblib', True),
                       ('.env.example', False), ('app.py', False), ('model.py', False), ('requirements.txt', False),
                       ('data/penguins.csv', False)):
        code, out, err = run(['git', 'check-ignore', '-q', p], proj)
        expect(f'.gitignore: {p} {"спрятан" if ignored else "виден"}', code == 0, ignored)
    run(['git', 'add', '.'], proj)
    code, out, err = run(['git', 'status', '--short'], proj)
    staged = sorted(l[3:] for l in out.splitlines())
    print('git add . → в коммит попадут:', staged)
    expect('git add .: в коммите нет .env', '.env' in staged, False)
    expect('git add .: в коммите нет model.joblib', 'model.joblib' in staged, False)

    # 8. Свой файл pandas.py загораживает библиотеку
    (proj / 'pandas.py').write_text('# мои опыты\n', encoding='utf-8')
    code, out, err = run([sys.executable, 'model.py'], proj)
    msg = last(err)
    print('model.py рядом со своим pandas.py →', msg)
    expect('свой pandas.py: AttributeError', msg.startswith("AttributeError: module 'pandas' has no attribute 'read_csv'"), True)
    on_page('свой pandas.py', "AttributeError: module 'pandas' has no attribute 'read_csv'")
finally:
    # Windows иногда держит файлы .venv пару мгновений
    for _ in range(5):
        try:
            shutil.rmtree(tmp)
            break
        except OSError:
            time.sleep(1)

# 9. Сообщения Windows, когда Python не установлен или не в PATH (их выдаёт русская Windows, не Python)
if os.name == 'nt':
    cp = 'cp866'
    CRLF = chr(13) + chr(10)
    r = subprocess.run('cmd /c pythonx_missing', capture_output=True, shell=False)
    cmd_msg = ' '.join(r.stderr.decode(cp, 'replace').split()).replace('pythonx_missing', 'python')
    r = subprocess.run(['powershell', '-NoProfile', '-Command', 'pythonx_missing'], capture_output=True)
    ps_msg = r.stderr.decode(cp, 'replace').replace(CRLF, '').replace('pythonx_missing', 'python')
    ps1 = Path(tempfile.mkdtemp()) / 'Activate.ps1'
    ps1.write_text('Write-Output 1', encoding='utf-8')
    r = subprocess.run(['powershell', '-NoProfile', '-ExecutionPolicy', 'Restricted', '-File', str(ps1)], capture_output=True)
    policy = (r.stdout + r.stderr).decode(cp, 'replace').replace(CRLF, '')   # PowerShell переносит строки посреди слова
    shutil.rmtree(ps1.parent, ignore_errors=True)
    if 'командой' in cmd_msg:
        print('cmd:', cmd_msg)
        print('PowerShell:', ps_msg)
        on_page('cmd: python не найден', cmd_msg)
        ps_main = ps_msg.split(' : ', 1)[1].split(' программы')[0] + ' программы'
        on_page('PowerShell: python не найден', ps_main)
        print('PowerShell, сценарии:', policy[:160])
        expect('PowerShell: сценарии отключены', 'так как выполнение сценариев отключено в этой системе' in policy, True)
        on_page('PowerShell: сценарии отключены', 'так как выполнение сценариев отключено в этой системе')
    else:
        print('Windows не русская — сообщения cmd и PowerShell не сверяем')
done()
