#!/usr/bin/env python3 -I
"""python3 -I make_character_video.py script.json out.mp4
script.json = {"name":"Nadia","lines":["phrase 1","phrase 2",...]}
Personnage 2D original dessiné en code (gratuit), voix Piper française, bouche synchronisée sur l'audio, clignements, sourcils, sous-titres."""
import json, math, os, subprocess, sys, tempfile, wave
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import tts
W, H, FPS = 720, 1280, 25
BG, BG2, GOLD = (15, 42, 67), (28, 70, 108), (242, 183, 5)
SKIN, SKIN_D, HAIR, BLAZER, SHIRT = (236, 190, 150), (214, 160, 122), (38, 28, 30), (30, 52, 86), (245, 247, 250)
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
cfg = json.load(open(sys.argv[1])); out = sys.argv[2]; lines = cfg["lines"]
tmp = tempfile.mkdtemp(); SR = 22050; chunks = []; segs = []; pos = 0
def add(x): global pos; chunks.append(x); pos += len(x)
add(np.zeros(int(0.4 * SR), dtype=np.int16))
for i, t in enumerate(lines):
    p = f"{tmp}/l{i}.wav"; tts.synth(t, p)
    w = wave.open(p); sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16); w.close()
    if sr != SR:
        x = np.interp(np.linspace(0, len(x) - 1, int(len(x) * SR / sr)), np.arange(len(x)), x).astype(np.int16)
    a = pos; add(x); b = pos
    ws = t.split(); ch = [ws[k:k + 6] for k in range(0, len(ws), 6)]; tot_w = len(ws); done = 0
    for c in ch:
        segs.append(((a + (b - a) * done / tot_w) / SR, (a + (b - a) * (done + len(c)) / tot_w) / SR, " ".join(c))); done += len(c)
    add(np.zeros(int(0.35 * SR), dtype=np.int16))
add(np.zeros(int(0.5 * SR), dtype=np.int16))
audio = np.concatenate(chunks); total = len(audio) / SR; n = int(total * FPS)
wp = f"{tmp}/a.wav"
with wave.open(wp, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(audio.tobytes())
f32 = audio.astype(np.float32) / 32768; win = SR // FPS
amp = np.array([np.sqrt(np.mean(f32[i * win:(i + 1) * win] ** 2)) if i * win < len(f32) else 0 for i in range(n)])
amp = np.clip(amp / (np.percentile(amp, 95) + 1e-6), 0, 1)
sm = np.copy(amp)
for i in range(1, n): sm[i] = 0.55 * amp[i] + 0.45 * sm[i - 1]
bg = Image.new("RGB", (W, H)); d0 = ImageDraw.Draw(bg)
for y in range(H):
    k = y / H; d0.line([(0, y), (W, y)], fill=tuple(int(BG[j] + (BG2[j] - BG[j]) * k) for j in range(3)))
font = ImageFont.truetype(FB, 40); fsmall = ImageFont.truetype(FB, 30)
def wrap(d, t, f, mw):
    L, c = [], ""
    for w in t.split():
        x = (c + " " + w).strip()
        if d.textlength(x, font=f) <= mw: c = x
        else:
            if c: L.append(c)
            c = w
    return L + ([c] if c else [])
def frame(i):
    t = i / FPS; im = bg.copy(); d = ImageDraw.Draw(im); a = sm[i]
    cx = W // 2; bob = 5 * math.sin(t * 2.2) + 4 * a; cy = 470 + bob
    # corps
    d.polygon([(cx - 280, H - 430 + bob), (cx - 150, 640 + bob), (cx + 150, 640 + bob), (cx + 280, H - 430 + bob)], fill=BLAZER)
    d.polygon([(cx - 70, 640 + bob), (cx + 70, 640 + bob), (cx, 760 + bob)], fill=SHIRT)
    d.rectangle([cx - 45, cy + 130, cx + 45, 650 + bob], fill=SKIN_D)
    # cheveux arrière + chignon
    d.ellipse([cx - 80, cy - 245, cx + 80, cy - 130], fill=HAIR)
    d.ellipse([cx - 165, cy - 190, cx + 165, cy + 120], fill=HAIR)
    # tête
    d.ellipse([cx - 140, cy - 165, cx + 140, cy + 165], fill=SKIN)
    d.pieslice([cx - 150, cy - 185, cx + 150, cy + 60], 180, 360, fill=HAIR)
    d.polygon([(cx - 150, cy - 60), (cx - 60, cy - 135), (cx + 40, cy - 125), (cx + 150, cy - 60), (cx + 150, cy - 90), (cx, cy - 175), (cx - 150, cy - 90)], fill=HAIR)
    # joues
    for s in (-1, 1): d.ellipse([cx + s * 85 - 28, cy + 40, cx + s * 85 + 28, cy + 78], fill=(232, 150, 140))
    # yeux
    blink = (i % int(3.2 * FPS)) < 4
    brow = -int(8 * a)
    for s in (-1, 1):
        ex = cx + s * 62; ey = cy - 5
        if blink: d.line([(ex - 24, ey), (ex + 24, ey)], fill=HAIR, width=5)
        else:
            d.ellipse([ex - 24, ey - 22, ex + 24, ey + 22], fill=(255, 255, 255))
            d.ellipse([ex - 11, ey - 12, ex + 11, ey + 12], fill=(60, 40, 30)); d.ellipse([ex - 4, ey - 8, ex + 2, ey - 2], fill=(255, 255, 255))
        d.arc([ex - 30, ey - 55 + brow, ex + 30, ey - 15 + brow], 200, 340, fill=HAIR, width=7)
        d.ellipse([ex - 40, ey - 36, ex + 40, ey + 36], outline=(40, 40, 50), width=5)
    d.line([(cx - 22, cy - 5), (cx + 22, cy - 5)], fill=(40, 40, 50), width=5)
    # nez
    d.arc([cx - 14, cy + 20, cx + 14, cy + 50], 20, 160, fill=SKIN_D, width=4)
    # bouche
    my = cy + 100; mh = int(6 + 44 * a); mw = int(46 - 10 * a)
    if a < 0.06: d.arc([cx - 40, my - 22, cx + 40, my + 14], 20, 160, fill=(150, 60, 70), width=6)
    else:
        d.ellipse([cx - mw, my - mh // 2, cx + mw, my + mh // 2], fill=(110, 30, 45))
        if mh > 24: d.ellipse([cx - mw // 2, my + mh // 2 - 14, cx + mw // 2, my + mh // 2 + 2], fill=(220, 100, 110))
    # sous-titres
    cur = next((s[2] for s in segs if s[0] - 0.05 <= t <= s[1] + 0.25), "")
    if cur:
        L = wrap(d, cur, font, W - 120); hh = len(L) * 54 + 40; y0 = 880
        d.rounded_rectangle([40, y0, W - 40, y0 + hh], 24, fill=(10, 25, 40))
        for k, ln in enumerate(L): d.text(((W - d.textlength(ln, font=font)) / 2, y0 + 20 + k * 54), ln, font=font, fill=(255, 255, 255))
    nm = cfg.get("name", "")
    if nm: d.text((cx - d.textlength(nm, font=fsmall) / 2, 100), nm, font=fsmall, fill=GOLD)
    d.rounded_rectangle([60, H - 90, W - 60, H - 80], 5, fill=(40, 75, 110)); d.rounded_rectangle([60, H - 90, 60 + int((W - 120) * i / n), H - 80], 5, fill=GOLD)
    return im
p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
    "-i", wp, "-vf", "scale=1080:1920:flags=lanczos,format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-c:a", "aac", "-b:a", "128k", "-shortest", out], stdin=subprocess.PIPE)
for i in range(n): p.stdin.write(frame(i).tobytes())
p.stdin.close(); p.wait()
print(f"{out}: {total:.1f}s")
