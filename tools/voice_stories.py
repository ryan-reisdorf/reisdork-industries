"""Speak the customer story lines with synthetic voices (Kokoro, Apache 2.0). Needs kokoro-onnx and its model files.
  MODEL=/tmp/kok VOICE=/tmp/kok python3 tools/voice_stories.py
"""
import html, os
import soundfile as sf
from kokoro_onnx import Kokoro
from build_stories import STORIES

M, OUT = os.environ.get('MODEL', '/tmp/kok'), os.environ.get('VOICE', '/tmp/kok')
CAST = {'a': ('bf_emma', 'en-gb', .92), 'b': ('am_michael', 'en-us', .92), 'c': ('bm_george', 'en-gb', .88)}

if __name__ == '__main__':
    k = Kokoro(f'{M}/kokoro-v1.0.onnx', f'{M}/voices-v1.0.bin')
    for s in STORIES:
        v, lang, speed = CAST[s['film']]
        for i, line in enumerate(s['lines']):
            x, sr = k.create(html.unescape(line).replace('DORK', 'Dork').replace('41', 'forty-one').replace('1.2', 'one point two').replace('15', 'fifteen'), voice=v, speed=speed, lang=lang)
            sf.write(f"{OUT}/{s['film']}{i}.wav", x, sr)
