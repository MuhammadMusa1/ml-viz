# Звук ролика: музыка и эффекты синтезируются кодом по списку CUES со страницы (без чужих файлов)
# python audio.py page.html out.wav
import sys, json, pathlib, wave
import numpy as np
from scipy.signal import butter, sosfilt
from playwright.sync_api import sync_playwright
html, out = sys.argv[1], sys.argv[2]
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page()
    pg.goto(pathlib.Path(html).resolve().as_uri()); pg.wait_for_function('window.READY === true')
    CUES, MUSIC, DUR = pg.evaluate('[CUES, MUSIC, DURATION]')
    # время сцены → реальное: паузы кадра под голос сдвигают всё после них
    CUES = pg.evaluate('CUES.map(function (c) { return Object.assign({}, c, { t: unwarp(c.t) }); })')
    MUSIC = pg.evaluate('MUSIC.map(function (m) { return [unwarp(m[0]), m[1]]; })'); MUSIC[-1][0] = DUR; MUSIC[-2][0] = DUR - 3
    VOICE = pg.evaluate('(window.VOICE || []).map(function (v) { return { id: v.id, t: unwarp(v.at) + 0.15 }; })'); b.close()
SR = 48000; N = int(DUR * SR); rnd = np.random.default_rng(7)
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], 'bandpass', fs=SR, output='sos'), x)
def lp(x, f): return sosfilt(butter(2, f, 'lowpass', fs=SR, output='sos'), x)
def env(n, a, r): t = np.arange(n) / SR; return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / r)
def T(d): return np.arange(int(d * SR)) / SR

# ---------- Музыка: тихая «музыкальная шкатулка», C – Am – F – G, 92 удара в минуту ----------
bpm = 92; beat = 60 / bpm
def hz(m): return 440 * 2 ** ((m - 69) / 12)
CH = [[60, 64, 67, 72], [57, 60, 64, 69], [53, 57, 60, 65], [55, 59, 62, 67]]
ARP = [0, 2, 1, 3, 2, 1, 3, 2]
mus = np.zeros(N)
def add(buf, x, t0, g=1.0):
    i = int(t0 * SR); j = min(N, i + len(x))
    if i < N and j > i: buf[i:j] += x[:j - i] * g
def pluck(m, d=1.6):
    t = T(d); f = hz(m)
    return (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t) + 0.08 * np.sin(6 * np.pi * f * t)) * env(len(t), 0.004, 0.45)
bar = 4 * beat; nb = int(DUR / bar) + 1
for k in range(nb):
    ch = CH[k % 4]; t0 = k * bar
    add(mus, np.sin(2 * np.pi * hz(ch[0] - 24) * T(bar)) * env(int(bar * SR), 0.02, 1.2), t0, 0.35)   # бас
    for q, a in enumerate(ARP): add(mus, pluck(ch[a] + 12), t0 + q * beat / 2, 0.16 if q % 2 else 0.22)
    pad = sum(np.sin(2 * np.pi * hz(m) * T(bar)) for m in ch[:3])                                    # мягкая подложка
    add(mus, pad * np.minimum(1, T(bar) / 0.6) * np.minimum(1, (bar - T(bar)) / 0.6), t0, 0.03)
tm = np.arange(N) / SR; mt, mg = zip(*MUSIC)
mus *= np.interp(tm, mt, mg); mus = lp(mus, 5000)

# ---------- Эффекты ----------
fx = np.zeros(N)
def scribble(d):   # карандаш по бумаге: шум в полосе 2–7 кГц, штрихи 5–9 в секунду
    n = int(d * SR); x = bp(rnd.standard_normal(n), 1800, 7000)
    t = T(d); am = np.clip(np.sin(2 * np.pi * (6 + 2 * np.sin(t * 1.7)) * t + rnd.random() * 6), 0, 1) ** 0.6
    return x * (0.35 + 0.65 * am) * np.minimum(1, t / 0.05) * np.minimum(1, (d - t) / 0.08) * 0.5
def sweep(d, f0, f1, g):
    n = int(d * SR); x = rnd.standard_normal(n); out = np.zeros(n); step = 1024
    for i in range(0, n, step):
        f = f0 + (f1 - f0) * i / n; out[i:i + step] = bp(x[max(0, i - 2048):i + step], f * 0.6, f * 1.4)[-len(out[i:i + step]):]
    t = T(d); return out * np.sin(np.pi * t / d) ** 1.5 * g
def pop(): t = T(0.12); return np.sin(2 * np.pi * (500 + 2500 * t) * t) * env(len(t), 0.002, 0.03) * 0.5
def click(): return bp(rnd.standard_normal(int(0.03 * SR)), 2000, 9000) * env(int(0.03 * SR), 0.0005, 0.006) * 0.5
def thunk(): t = T(0.5); return (np.sin(2 * np.pi * (110 - 50 * t) * t) * env(len(t), 0.002, 0.12) + lp(rnd.standard_normal(len(t)), 900) * env(len(t), 0.001, 0.03)) * 0.8
def door():
    t = T(0.9); creak = np.sin(2 * np.pi * (300 + 120 * np.sin(t * 9)) * t) * np.sin(np.pi * t / 0.9) * 0.08
    return creak + np.pad(thunk() * 0.4, (0, len(t)))[:len(t)]
def erase(d):
    n = int(d * SR); t = T(d); x = bp(rnd.standard_normal(n), 300, 2500)
    am = 0.4 + 0.6 * np.abs(np.sin(2 * np.pi * 3.5 * t)); return x * am * np.minimum(1, t / 0.1) * np.minimum(1, (d - t) / 0.2) * 0.45
for c in CUES:
    k, t0, v = c['k'], c['t'], c.get('v', 1)
    x = {'scribble': lambda: scribble(c.get('d', 1)), 'swish': lambda: sweep(0.7, 600, 3500, 0.5), 'whoosh': lambda: sweep(0.45, 800, 2600, 0.3),
         'pop': pop, 'click': click, 'thunk': thunk, 'door': door, 'erase': lambda: erase(c.get('d', 1))}[k]()
    add(fx, x, t0, v)

# голос: музыка и эффекты тише, пока говорят
vo = np.zeros(N)
for v in VOICE: add(vo, np.load(f"voice/{v['id']}.npy").astype(float), v['t'])
vo /= max(1e-9, np.max(np.abs(vo)))
def smooth(v, k):   # скользящее среднее через накопленную сумму — быстро на длинном сигнале
    c = np.concatenate([[0], np.cumsum(v)]); h = k // 2; i = np.arange(len(v))
    return (c[np.minimum(len(v), i + h)] - c[np.maximum(0, i - h)]) / k
ve = np.clip(smooth((np.abs(vo) > 0.02).astype(float), SR // 5) * 3, 0, 1); ve = smooth(ve, SR // 4)
duck = 1 - 0.6 * ve
mix = (mus * 0.55 + fx * 0.9) * duck * 0.55 + vo * 0.75
mix /= np.max(np.abs(mix)) / 0.8
# стерео: эффекты чуть шире за счёт задержки 0.4 мс
L = mix; R = np.concatenate([np.zeros(19), mix[:-19]]) * 0.5 + mix * 0.5
pcm = (np.stack([L, R], 1) * 32767).astype('<i2')
with wave.open(out, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('ok', out, DUR, 's', len(CUES), 'cues')
