# Рендер ролика: страница рисует кадр draw(t), мы снимаем холст и отдаём ffmpeg
# python render.py page.html out.mp4            — весь ролик
# python render.py page.html shots 1.5,10,20    — отдельные кадры в PNG для проверки
import sys, subprocess, base64, pathlib
from playwright.sync_api import sync_playwright
html, out = sys.argv[1], sys.argv[2]
FPS = 30
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width': 1920, 'height': 1080})
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(pathlib.Path(html).resolve().as_uri())
    pg.wait_for_function('window.READY === true', timeout=20000)
    if errs: sys.exit('JS: ' + '; '.join(errs))
    dur = pg.evaluate('DURATION')
    if out == 'shots':
        stem = pathlib.Path(html).stem
        for t in sys.argv[3].split(','):
            d = pg.evaluate(f'(draw({t}), cv.toDataURL("image/png"))')
            pathlib.Path(f'{stem}_{t}.png').write_bytes(base64.b64decode(d.split(',', 1)[1]))
        print('dur', dur)
    else:
        ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', str(FPS),
                               '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18',
                               '-preset', 'medium', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
        n = int(round(dur * FPS))
        for i in range(n):
            d = pg.evaluate(f'(draw({i / FPS}), cv.toDataURL("image/jpeg", 0.95))')
            ff.stdin.write(base64.b64decode(d.split(',', 1)[1]))
        ff.stdin.close(); ff.wait()
        if errs: sys.exit('JS: ' + '; '.join(errs))
        print('ok', out, n, 'frames', dur, 's')
    b.close()
