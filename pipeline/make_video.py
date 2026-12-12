#!/usr/bin/env python3 -I
"""python3 -I make_video.py slides.json out.mp4
slides.json = {"slides":[["Étiquette","Texte lu et affiché"],...]}  (première diapo = accroche, en grand)"""
import json, os, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont
import tts
W, H = 1080, 1920
BG, BG2, GOLD, WHITE = (15, 42, 67), (22, 58, 90), (242, 183, 5), (245, 247, 250)
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"; FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
def wrap(d, t, f, mw):
    L, c = [], ""
    for w in t.split():
        x = (c + " " + w).strip()
        if d.textlength(x, font=f) <= mw: c = x
        else:
            if c: L.append(c)
            c = w
    return L + ([c] if c else [])
def ctr(d, y, t, f, fill): d.text(((W - d.textlength(t, font=f)) / 2, y), t, font=f, fill=fill)
def slide(p, i, n, label, s):
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    for y in range(H):
        k = y / H; d.line([(0, y), (W, y)], fill=tuple(int(BG[j] + (BG2[j] - BG[j]) * k) for j in range(3)))
    size = 110
    while size > 56:
        fl = ImageFont.truetype(FB, size)
        if d.textlength(label, font=fl) <= W - 160: break
        size -= 6
    ly = 520; ctr(d, ly, label, fl, GOLD)
    d.rectangle([W // 2 - 90, ly + 180, W // 2 + 90, ly + 188], fill=GOLD)
    big = i == 0; fs = ImageFont.truetype(FB if big else FR, 80 if big else 58); y = ly + 250
    for ln in wrap(d, s, fs, W - 220): ctr(d, y, ln, fs, WHITE); y += 112 if big else 94
    bw = W - 240
    d.rounded_rectangle([120, H - 170, 120 + bw, H - 154], 8, fill=(40, 75, 110))
    d.rounded_rectangle([120, H - 170, 120 + int(bw * (i + 1) / n), H - 154], 8, fill=GOLD)
    im.save(p)
def run(c):
    r = subprocess.run(c, capture_output=True, text=True)
    if r.returncode: print(r.stderr[-1500:]); raise SystemExit(1)
slides = json.load(open(sys.argv[1]))["slides"]; out = sys.argv[2]
tmp = tempfile.mkdtemp(); clips = []; tot = 0
for i, (label, text) in enumerate(slides):
    wav = f"{tmp}/a{i}.wav"; da = tts.synth(text, wav); dur = da + 1.1
    png = f"{tmp}/s{i}.png"; slide(png, i, len(slides), label, text)
    c = f"{tmp}/c{i}.mp4"; fr = int(dur * 25) + 1
    vf = (f"zoompan=z='min(1+0.0004*on,1.06)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={fr}:s={W}x{H}:fps=25,"
          f"fade=t=in:st=0:d=0.4,fade=t=out:st={dur - 0.4:.2f}:d=0.4,format=yuv420p")
    run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-t", f"{dur:.2f}", "-i", png, "-i", wav, "-vf", vf,
         "-af", "adelay=400|400,apad,aresample=44100", "-t", f"{dur:.2f}", "-c:v", "libx264", "-preset", "veryfast",
         "-crf", "20", "-c:a", "aac", "-b:a", "128k", c])
    clips.append(c); tot += dur
open(f"{tmp}/l.txt", "w").write("".join(f"file '{c}'\n" for c in clips))
run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{tmp}/l.txt", "-c", "copy", out])
print(f"{out}: {tot:.1f}s")
