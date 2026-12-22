# Плавная смена слайдов (fade) — pptxgenjs переходы не пишет.
# python fade.py файл.pptx
import sys, zipfile, shutil, re
src = sys.argv[1]; tmp = src + '.tmp'
with zipfile.ZipFile(src) as zi, zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as zo:
    n = 0
    for it in zi.infolist():
        data = zi.read(it.filename)
        if re.fullmatch(r'ppt/slides/slide\d+\.xml', it.filename):
            x = data.decode('utf-8')
            assert '</p:clrMapOvr>' in x and '<p:transition' not in x
            x = x.replace('</p:clrMapOvr>', '</p:clrMapOvr><p:transition spd="med"><p:fade/></p:transition>', 1)
            data = x.encode('utf-8'); n += 1
        zo.writestr(it, data)
shutil.move(tmp, src); print('fade on', n, 'slides')
