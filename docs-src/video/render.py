import os, sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2])); from kpaths import *; os.chdir(work('video'))  # repo paths (kpaths.py)
import subprocess, os, wave, sys
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from compose import *
os.makedirs('seg', exist_ok=True)
ENC = ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-r', str(FPS), '-g', '60']
def encode(name, frames_iter):
    tmp = f'seg/{name}.tmp.mp4'
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', *ENC, tmp], stdin=subprocess.PIPE)
    for f in frames_iter: p.stdin.write(f.tobytes())
    p.stdin.close(); assert p.wait() == 0; os.rename(tmp, f'seg/{name}.mp4')

XF = 8; taps = []; t = 0.0; files = []
intro = intro_frame(); black = np.zeros_like(intro)
def intro_gen():
    n = int(4.5 * FPS)
    for i in range(n):
        a = min(1, i / 15); yield (intro * a + black * (1 - a)).astype(np.uint8) if a < 1 else intro
encode('000', intro_gen()); files.append('000'); t += 4.5
prev = intro
for i, s in enumerate(SHOTS, 1):
    base = frame_for(s); n = int(round(s['dur'] * FPS))
    if s['tap']: taps.append(t + XF / FPS)
    def gen(prev=prev, base=base, s=s, n=n):
        for k in range(n):
            f = ripple(base, s['tap'], k - XF) if (s['tap'] and k >= XF) else base
            if k < XF: a = (k + 1) / (XF + 1); f = cv2.addWeighted(f, a, prev, 1 - a, 0)
            yield f
    name = f'{i:03d}'; encode(name, gen()); files.append(name); t += n / FPS
    prev = ripple(base, s['tap'], 999) if s['tap'] else base
    if i % 10 == 0: print('shot', i, flush=True)
outro = outro_frame()
def outro_gen():
    n = int(6 * FPS)
    for k in range(n):
        f = outro
        if k < XF * 2: a = (k + 1) / (XF * 2 + 1); f = cv2.addWeighted(outro, a, prev, 1 - a, 0)
        if k > n - 25: a = (n - k) / 25; f = (f * a).astype(np.uint8)
        yield f
encode('999', outro_gen()); files.append('999'); t += 6
open('seg/list.txt', 'w').write(''.join(f"file '{f}.mp4'\n" for f in files))
# soft tap sounds
sr = 44100; audio = np.zeros(int((t + 0.5) * sr), np.float32); L = int(0.07 * sr); tt = np.arange(L) / sr
click = (0.5 * np.sin(2 * np.pi * 1350 * tt) + 0.25 * np.sin(2 * np.pi * 2700 * tt)) * np.exp(-tt * 70)
for ts in taps:
    j = int(ts * sr); audio[j:j + L] += click[:len(audio) - j]
audio = np.clip(audio * 0.55, -1, 1); pcm = (audio * 32767).astype(np.int16)
with wave.open('seg/taps.wav', 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm.tobytes())
print('total seconds', round(t, 1), 'taps', len(taps))
