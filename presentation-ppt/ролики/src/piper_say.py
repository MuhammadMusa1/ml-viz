# Озвучка фраз голосом Piper (запускать Python-ом из окружения Piper): piper_say.py lines.json outdir voice.onnx length_scale
import sys, json, wave
try: from piper_tts import PiperVoice, SynthesisConfig
except ImportError: from piper import PiperVoice, SynthesisConfig
lines, out, model, ls = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4])
v = PiperVoice.load(model); cfg = SynthesisConfig(length_scale=ls)
for l in json.load(open(lines, encoding='utf-8')):
    with wave.open(f"{out}/{l['id']}.wav", 'wb') as w: v.synthesize_wav(l['text'], w, syn_config=cfg)
print('ok', model)
