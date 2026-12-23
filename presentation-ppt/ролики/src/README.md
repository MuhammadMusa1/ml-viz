# Исходники роликов к первому занятию

Каждый ролик — страница с холстом 1920×1080 и функцией `draw(t)`: она рисует кадр в момент `t` секунд.
`render.py` открывает страницу в Chromium (Playwright), снимает кадры по 30 в секунду и собирает MP4 через ffmpeg.

| Файл | Ролик |
|---|---|
| `kitchen-paper.html` | 1. Компьютер — это кухня (бумага и карандаш, с голосом) |
| `kitchen.html` | старая плоская версия «Кухни» без звука (готового ролика больше нет) |
| `rule.html` | 2. Кто пишет правило? |
| `boundary.html` | 3. Как компьютер ищет границу |
| `lib.js` | общее: цвета курса, плавность, подписи, бирки |

Ролики 2 и 3 читают пингвинов из `data/penguins.js` и считают границу так же, как страница урока 1
(`fitRule` в `viz/what-is-ml/index.html`). Поменяется расчёт на странице — поменяй и здесь.

## Как пересобрать

Нужны Python с `playwright` (`python -m playwright install chromium`) и `ffmpeg` в PATH. Из этой папки:

Ролики без голоса (голос и звук — разделы ниже):

```
python render.py rule.html "../2. Кто пишет правило.mp4"
python render.py boundary.html "../3. Как компьютер ищет границу.mp4"
```

Проверить отдельные кадры без сборки видео (PNG появятся в этой папке):

```
python render.py boundary.html shots 15.5,22,46.9
```

Время каждой сцены и подписи — в начале `draw(t)` и в списке `captions(...)` каждой страницы.

## «Кухня» в стиле «бумага и карандаш» (со звуком и голосом)

- `sketch.js` — карандашные линии с «кипением» (дрожь 8 раз в секунду), штриховка, рукописный текст (Segoe Print из Windows), тетрадный лист, камера.
- `kitchen-paper.html` — ролик; список звуков `CUES` и громкость музыки `MUSIC` лежат там же.
- `audio.py` — синтезирует музыку («шкатулка», C–Am–F–G) и эффекты (карандаш, страница, клавиши, ластик) по `CUES`, чужих файлов нет.

- Голос: `narration.json` (фраза, время сцены `at`, где держать кадр `hold`) → `voice.py` озвучивает, обрезает тишину и пишет `voice.js`: паузы кадра `HOLDS` там, где фраза длиннее сцены. Под голосом музыка тише.
- В ролике голос **Руслан** из Piper (открытый офлайн-синтез речи): `piper_say.py`. Piper ставится один раз в отдельное окружение, путь — переменная `PIPER` (по умолчанию `C:/Users/user/piper`):
  ```
  python -m venv C:/Users/user/piper/venv
  C:/Users/user/piper/venv/Scripts/python -m pip install piper-tts
  cd C:/Users/user/piper && venv/Scripts/python -m piper.download_voices --download-dir voices ru_RU-ruslan-medium
  ```
  Запасной вариант без установки — голос Windows: `python voice.py Irina 1.05` (`tts.ps1`).

```
python voice.py ruslan 1.0
python render.py kitchen-paper.html video.mp4
python audio.py kitchen-paper.html sound.wav
ffmpeg -i video.mp4 -i sound.wav -c:v copy -af loudnorm=I=-16:TP=-1.5 -c:a aac -b:a 192k -shortest "out.mp4"
```

## Голос в роликах 2 и 3

Тексты — `narration-rule.json`, `narration-boundary.json` (числа в словах сверены с `THR`, `N`, `window.CHECK`). Паузы кадра ставит `lib.js` (`installHolds`) по `voice-<ролик>.js`.

```
python voice.py ruslan 1.0 rule
python audio.py rule.html sound-rule.wav
python render.py rule.html video.mp4
```

## Ролик к уроку 2 «Таблица — это анкеты пингвинов»

`dataset-paper.html` (стиль «бумага и карандаш», `sketch.js`), текст голоса — `narration-dataset.json`. Анкета и строки таблицы — настоящие пингвины из `data/penguins.js` (№ — как на странице урока 2, с нуля), счётчик — `PENGUINS.rows.length` = 342. Стоп-кадр «Какой столбец модель будет угадывать?» держится 5 секунд без голоса — время для ответа класса.

```
python voice.py ruslan 1.0 dataset
python audio.py dataset-paper.html sound-dataset.wav
python render.py dataset-paper.html video.mp4
ffmpeg -i video.mp4 -i sound-dataset.wav -c:v copy -af loudnorm=I=-16:TP=-1.5 -c:a aac -b:a 192k -shortest "../4. Таблица — это анкеты пингвинов (урок 2).mp4"
```

## Ролик к уроку 3 «Корреляция: что меняется вместе»

`correlation-paper.html`, текст голоса — `narration-correlation.json`. Все r считает страница из `data/penguins.js` (как `.corr()` в pandas; сверено: крыло × масса 0.87, длина × глубина клюва вместе −0.24, внутри видов +0.39 / +0.65 / +0.64) и выставляет их в `window.LESSON`. Учебные облака (шкала r, «дуга») — случайные с зерном, их r тоже считается и пишется на кадре. Стоп-кадр «Мороженое вызывает ожоги?» — 5 секунд на ответ класса.

```
python voice.py ruslan 1.0 correlation
python audio.py correlation-paper.html sound-correlation.wav
python render.py correlation-paper.html video.mp4
ffmpeg -i video.mp4 -i sound-correlation.wav -c:v copy -af loudnorm=I=-16:TP=-1.5 -c:a aac -b:a 192k -shortest "../5. Корреляция — что меняется вместе (урок 3).mp4"
```
