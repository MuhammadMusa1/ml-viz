# Озвучка: голос Windows → обрезка тишины → паузы кадра (HOLDS), где фраза длиннее сцены → voice.js
# python voice.py Irina 1.05
import sys, json, wave, subprocess, pathlib
import numpy as np
from scipy.signal import resample_poly
# python voice.py ruslan 1.0   — голос Piper (ruslan, denis, dmitri, irina), число = length_scale: больше — медленнее
# python voice.py Irina 1.05   — голос Windows (Irina, Pavel), число = скорость: больше — быстрее
import os
voice, rate = sys.argv[1], sys.argv[2]
stem = sys.argv[3] if len(sys.argv) > 3 else ''   # python voice.py ruslan 1.0 rule → narration-rule.json, voice-rule.js
NJ = f'narration-{stem}.json' if stem else 'narration.json'; VJ = f'voice-{stem}.js' if stem else 'voice.js'
PIPER = os.environ.get('PIPER', 'C:/Users/user/piper')   # окружение Piper и папка voices с голосами
L = json.load(open(NJ, encoding='utf-8'))
pathlib.Path('voice').mkdir(exist_ok=True)
if voice in ('ruslan', 'denis', 'dmitri', 'irina'):
    subprocess.run([PIPER + '/venv/Scripts/python', 'piper_say.py', NJ, 'voice', f'{PIPER}/voices/ru_RU-{voice}-medium.onnx', rate], check=True)
else:
    subprocess.run(['powershell', '-ExecutionPolicy', 'Bypass', '-File', 'tts.ps1', NJ, 'voice', voice, rate], check=True)
SR = 48000; GAP = 0.35
for i, l in enumerate(L):
    w = wave.open(f"voice/{l['id']}.wav"); sr = w.getframerate(); ch = w.getnchannels()
    x = np.frombuffer(w.readframes(w.getnframes()), '<i2').astype(float).reshape(-1, ch).mean(1) / 32767
    x = resample_poly(x, SR, sr) if sr != SR else x
    a = np.where(np.abs(x) > 0.01)[0]; x = x[max(0, a[0] - 480):a[-1] + 2400]
    np.save(f"voice/{l['id']}.npy", x.astype(np.float32))
    l['dur'] = round(len(x) / SR, 3)
    nxt = L[i + 1]['at'] if i + 1 < len(L) else l.get('end', 62)
    l['need'] = round(max(0, l['dur'] + GAP - (nxt - l['at'])), 2)
holds = [[l['hold'], l['need']] for l in L if l['need'] > 0]
open(VJ, 'w', encoding='utf-8').write('window.HOLDS = ' + json.dumps(holds) + ';\nwindow.VOICE = ' +
    json.dumps([{'id': l['id'], 'at': l['at'], 'dur': l['dur']} for l in L]) + ';\n')
for l in L: print(l['id'], l['dur'], 'пауза', l['need'])
print('всего пауз', round(sum(h[1] for h in holds), 2), 'с')
