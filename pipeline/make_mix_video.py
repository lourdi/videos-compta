#!/usr/bin/env python3 -I
"""python3 -I make_mix_video.py scenes.json out.mp4
scenes.json = {"name":"Nadia","scenes":[{"title":"TVA collectée","text":"phrase lue","viz":"flow","args":{...}},...]}
Mix : infographies animées en haut, personnage animé (bouche synchronisée) en bas, sous-titres au milieu.
viz : chips | flow | equation | bars | check"""
import json, math, os, subprocess, sys, tempfile, wave
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import tts
W, H, FPS = 720, 1280, 25
BG, BG2, GOLD = (15, 42, 67), (28, 70, 108), (242, 183, 5)
CARD, WHITE, GREEN, RED, BLUE = (22, 52, 82), (245, 247, 250), (70, 200, 130), (235, 90, 90), (90, 170, 235)
SKIN, SKIN_D, HAIR, BLAZER, SHIRT = (236, 190, 150), (214, 160, 122), (38, 28, 30), (30, 52, 86), (245, 247, 250)
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
F = lambda s: ImageFont.truetype(FB, s)
cfg = json.load(open(sys.argv[1])); out = sys.argv[2]; scenes = cfg["scenes"]; LANG = cfg.get("lang", "fr"); RTL = LANG == "ar"
tmp = tempfile.mkdtemp(); SR = 22050; chunks = []; segs = []; pos = 0; times = []
def add(x):
    global pos; chunks.append(x); pos += len(x)
add(np.zeros(int(0.4 * SR), dtype=np.int16))
for i, sc in enumerate(scenes):
    t = sc["text"]; p = f"{tmp}/l{i}.wav"; tts.synth(t, p, lang=LANG)
    w = wave.open(p); sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16); w.close()
    if sr != SR:
        x = np.interp(np.linspace(0, len(x) - 1, int(len(x) * SR / sr)), np.arange(len(x)), x).astype(np.int16)
    a = pos; add(x); b = pos
    ws = t.split(); tot_w = len(ws); done = 0
    for k in range(0, len(ws), 4):
        c = ws[k:k + 4]
        segs.append(((a + (b - a) * done / tot_w) / SR, (a + (b - a) * (done + len(c)) / tot_w) / SR, " ".join(c))); done += len(c)
    add(np.zeros(int(0.7 * SR), dtype=np.int16))
    times.append((a / SR - (0.4 if i == 0 else 0), pos / SR))
add(np.zeros(int(cfg.get('tail', 0.5) * SR), dtype=np.int16))
audio = np.concatenate(chunks); total = len(audio) / SR; n = int(total * FPS)
wp = f"{tmp}/a.wav"
with wave.open(wp, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(audio.tobytes())
f32 = audio.astype(np.float32) / 32768; win = SR // FPS
amp = np.array([np.sqrt(np.mean(f32[i * win:(i + 1) * win] ** 2)) if i * win < len(f32) else 0 for i in range(n)])
amp = np.clip(amp / (np.percentile(amp, 95) + 1e-6), 0, 1)
sm = np.copy(amp)
for i in range(1, n): sm[i] = 0.55 * amp[i] + 0.45 * sm[i - 1]
bg = Image.new("RGB", (W, H)); d0 = ImageDraw.Draw(bg)
for y in range(H):
    k = y / H; d0.line([(0, y), (W, y)], fill=tuple(int(BG[j] + (BG2[j] - BG[j]) * k) for j in range(3)))
def ease(x): x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3
def wrap(d, t, f, mw):
    L, c = [], ""
    for w in t.split():
        x = (c + " " + w).strip()
        if d.textlength(x, font=f) <= mw: c = x
        else:
            if c: L.append(c)
            c = w
    return L + ([c] if c else [])
def ctext(d, cx, cy, t, f, fill):
    d.text((cx - d.textlength(t, font=f) / 2, cy - f.size / 2 - 4), t, font=f, fill=fill)
def box(d, cx, cy, w, h, col, label, t0, t, sub=None):
    p = ease((t - t0) / 0.5)
    if p <= 0: return
    hw, hh = w * p / 2, h * p / 2
    d.rounded_rectangle([cx - hw, cy - hh, cx + hw, cy + hh], 22, fill=col)
    if p > 0.8:
        ctext(d, cx, cy - (14 if sub else 0), label, F(30), WHITE)
        if sub: ctext(d, cx, cy + 22, sub, F(24), (225, 235, 245))
def arrow(d, x0, y0, x1, y1, t0, t, col=GOLD):
    p = ease((t - t0) / 0.5)
    if p <= 0: return
    x, y = x0 + (x1 - x0) * p, y0 + (y1 - y0) * p
    d.line([(x0, y0), (x, y)], fill=col, width=8)
    if p > 0.9:
        ang = math.atan2(y1 - y0, x1 - x0)
        d.polygon([(x1, y1), (x1 - 26 * math.cos(ang - 0.5), y1 - 26 * math.sin(ang - 0.5)), (x1 - 26 * math.cos(ang + 0.5), y1 - 26 * math.sin(ang + 0.5))], fill=col)
# ---- visuels (zone 60..660 x 120..620)
def v_chips(d, t, a, ph):
    for k, (lab, col) in enumerate(zip(a["items"], (BLUE, GREEN, GOLD))):
        box(d, 360, 230 + k * 130, 480, 100, col, lab, 0.3 + k * 0.7, t)
def v_flow(d, t, a, ph):
    L, M, R = a["nodes"]
    box(d, 130, 370, 190, 120, (60, 110, 160), L[0], 0.2, t, L[1])
    box(d, 360, 370, 160, 120, (40, 140, 110), M[0], 0.7, t, M[1])
    box(d, 590, 370, 190, 120, (150, 80, 80), R[0], 1.2, t, R[1])
    arrow(d, 235, 370, 275, 370, 0.5, t); arrow(d, 445, 370, 485, 370, 1.0, t)
    if a.get("note") and t > 1.8: ctext(d, 360, 530, a["note"], F(30), GOLD)
def v_equation(d, t, a, ph):
    items = [(a["a"], BLUE, 110), ("−", WHITE, 0), (a["b"], GREEN, 110), ("=", WHITE, 0), (a["c"], GOLD, 110)]
    ys = [190, 280, 360, 450, 530]
    for k, ((lab, col, _), y) in enumerate(zip(items, ys)):
        p = ease((t - 0.3 - k * 0.55) / 0.4)
        if p <= 0: continue
        if lab in "−=": ctext(d, 360, y + 10, lab, F(70), WHITE)
        else:
            w = 440 * p; d.rounded_rectangle([360 - w / 2, y - 40, 360 + w / 2, y + 40], 20, fill=col)
            if p > 0.8: ctext(d, 360, y, lab, F(32), (10, 25, 40) if col == GOLD else WHITE)
def v_bars(d, t, a, ph):
    base = 560; mx = 290; vals = a["vals"]; mxv = max(v[1] for v in vals)
    for k, (lab, v, col) in enumerate(vals):
        x = 150 + k * 210; p = ease((t - 0.3 - k * 0.8) / 0.8)
        h = mx * v / mxv * p
        if p > 0:
            d.rounded_rectangle([x - 70, base - h, x + 70, base], 12, fill=col)
            if p > 0.9: ctext(d, x, base - h - 24, f"{v:,}".replace(",", " ") + " DA", F(26), WHITE)
        ctext(d, x, base + 34, lab, F(24), (200, 215, 230))
    if a.get("note") and t > 2.6: ctext(d, 360, 185, a["note"], F(34), GOLD)
def v_check(d, t, a, ph):
    p = ease(t / 0.6)
    d.rounded_rectangle([160, 150, 560, 560], 18, fill=(245, 247, 250))
    for k, ln in enumerate(a["lines"]):
        pp = ease((t - 0.3 - k * 0.35) / 0.3)
        if pp > 0: d.rounded_rectangle([200, 200 + k * 62, 200 + 320 * pp, 224 + k * 62], 8, fill=(190, 200, 215))
    if t > 1.5:
        q = ease((t - 1.5) / 0.4); r = 70 * q; col = RED if a["ok"] is False else GREEN
        d.ellipse([360 - r, 470 - r, 360 + r, 470 + r], fill=col)
        if q > 0.8:
            if a["ok"] is False: d.line([(325, 435), (395, 505)], fill=WHITE, width=12); d.line([(395, 435), (325, 505)], fill=WHITE, width=12)
            else: d.line([(325, 470), (352, 497)], fill=WHITE, width=12); d.line([(352, 497), (400, 440)], fill=WHITE, width=12)
VIZ = dict(chips=v_chips, flow=v_flow, equation=v_equation, bars=v_bars, check=v_check)

def v_list(d, t, a, ph):
    its = a["items"][:5]; y0 = 190 if len(its) > 3 else 215; step = 82 if len(its) > 3 else 100
    for k, it in enumerate(its):
        p = ease((t - 0.3 - k * 0.6) / 0.4)
        if p <= 0: continue
        y = y0 + k * step; w = 540 * p
        d.rounded_rectangle([360 - w / 2, y - 32, 360 + w / 2, y + 32], 18, fill=(48, 96, 140))
        if p > 0.85:
            bx = 580 if RTL else 112
            d.ellipse([bx, y - 14, bx + 28, y + 14], fill=GREEN); d.line([(bx + 7, y), (bx + 13, y + 7)], fill=WHITE, width=4); d.line([(bx + 13, y + 7), (bx + 22, y - 7)], fill=WHITE, width=4)
            f = F(28)
            while d.textlength(it, font=f) > 440 and f.size > 18: f = F(f.size - 2)
            d.text((560 - d.textlength(it, font=f) if RTL else 156, y - f.size / 2 - 3), it, font=f, fill=WHITE)
def v_stat(d, t, a, ph):
    p = ease(t / 0.6); f = F(int(110 * p) + 10)
    big = a["big"]
    while d.textlength(big, font=f) > 560 and f.size > 40: f = F(f.size - 6)
    ctext(d, 360, 300, big, f, GOLD)
    if t > 0.7 and a.get("unit"): ctext(d, 360, 400, a["unit"], F(44), WHITE)
    if t > 1.2 and a.get("cap"):
        for q, ln in enumerate(wrap(d, a["cap"], F(30), 540)[:3]): ctext(d, 360, 480 + q * 42, ln, F(30), (200, 215, 230))
def v_card(d, t, a, ph):
    for r_, c_ in ((150, (40, 80, 120)), (110, (60, 110, 160)), (70, BLUE)):
        pr = ease((t - 0.15 * (150 - r_) / 40) / 0.5); rr = r_ * pr + 3 * math.sin(t * 3)
        d.ellipse([360 - rr, 300 - rr, 360 + rr, 300 + rr], fill=c_)
    ctext(d, 360, 300, a.get("icon", "?"), F(64), WHITE)
    if t > 0.6:
        cap = a["cap"]; ws = cap.split(); m = min(len(ws), int((t - 0.6) * 6) + 1)
        for q, ln in enumerate(wrap(d, " ".join(ws[:m]), F(32), 560)[:3]): ctext(d, 360, 500 + q * 44, ln, F(32), WHITE)
VIZ.update(list=v_list, stat=v_stat, card=v_card)
# ---- personnage (canvas transparent 720x820)
def character(a, i):
    im = Image.new("RGBA", (W, 820), (0, 0, 0, 0)); d = ImageDraw.Draw(im); t = i / FPS
    cx = W // 2; bob = 5 * math.sin(t * 2.2) + 4 * a; cy = 330 + bob
    d.polygon([(cx - 290, 820), (cx - 170, 540 + bob), (cx + 170, 540 + bob), (cx + 290, 820)], fill=BLAZER)
    d.polygon([(cx - 70, 540 + bob), (cx + 70, 540 + bob), (cx, 660 + bob)], fill=SHIRT)
    d.rectangle([cx - 45, cy + 130, cx + 45, 550 + bob], fill=SKIN_D)
    d.ellipse([cx - 80, cy - 245, cx + 80, cy - 130], fill=HAIR)
    d.ellipse([cx - 165, cy - 190, cx + 165, cy + 120], fill=HAIR)
    d.ellipse([cx - 140, cy - 165, cx + 140, cy + 165], fill=SKIN)
    d.pieslice([cx - 150, cy - 185, cx + 150, cy + 60], 180, 360, fill=HAIR)
    d.polygon([(cx - 150, cy - 60), (cx - 60, cy - 135), (cx + 40, cy - 125), (cx + 150, cy - 60), (cx + 150, cy - 90), (cx, cy - 175), (cx - 150, cy - 90)], fill=HAIR)
    for s in (-1, 1): d.ellipse([cx + s * 85 - 28, cy + 40, cx + s * 85 + 28, cy + 78], fill=(232, 150, 140))
    blink = (i % int(3.2 * FPS)) < 4; brow = -int(8 * a)
    for s in (-1, 1):
        ex = cx + s * 62; ey = cy - 5
        if blink: d.line([(ex - 24, ey), (ex + 24, ey)], fill=HAIR, width=5)
        else:
            d.ellipse([ex - 24, ey - 22, ex + 24, ey + 22], fill=(255, 255, 255))
            d.ellipse([ex - 11, ey - 12, ex + 11, ey + 12], fill=(60, 40, 30)); d.ellipse([ex - 4, ey - 8, ex + 2, ey - 2], fill=(255, 255, 255))
        d.arc([ex - 30, ey - 55 + brow, ex + 30, ey - 15 + brow], 200, 340, fill=HAIR, width=7)
        d.ellipse([ex - 40, ey - 36, ex + 40, ey + 36], outline=(40, 40, 50), width=5)
    d.line([(cx - 22, cy - 5), (cx + 22, cy - 5)], fill=(40, 40, 50), width=5)
    d.arc([cx - 14, cy + 20, cx + 14, cy + 50], 20, 160, fill=SKIN_D, width=4)
    my = cy + 100; mh = int(6 + 44 * a); mw = int(46 - 10 * a)
    if a < 0.06: d.arc([cx - 40, my - 22, cx + 40, my + 14], 20, 160, fill=(150, 60, 70), width=6)
    else:
        d.ellipse([cx - mw, my - mh // 2, cx + mw, my + mh // 2], fill=(110, 30, 45))
        if mh > 24: d.ellipse([cx - mw // 2, my + mh // 2 - 14, cx + mw // 2, my + mh // 2 + 2], fill=(220, 100, 110))
    return im.crop((0, 90, W, 820)).resize((440, 447), Image.LANCZOS)
sub_f = F(34)
C3D = bool(cfg.get("char3d"))
if C3D:
    prm = [[round(float(sm[i]), 3), (i % int(3.2 * FPS)) < 4, round(i / FPS, 3)] for i in range(n)]
    json.dump(prm, open(f"{tmp}/prm.json", "w"))
    subprocess.run(["node", os.path.join(os.path.dirname(os.path.abspath(__file__)), "render3d.js"), f"{tmp}/prm.json", f"{tmp}/c3d"], check=True,
                   env={**os.environ, "NODE_PATH": subprocess.check_output(["npm", "root", "-g"], text=True).strip()})
def char_img(i):
    if C3D: return Image.open(f"{tmp}/c3d/{i:05d}.png").convert("RGBA").resize((470, 470), Image.LANCZOS)
    return character(sm[i], i)
def frame(i):
    t = i / FPS; im = bg.copy(); d = ImageDraw.Draw(im)
    k = max(j for j, (s, e) in enumerate(times) if s <= t + 1e-6) if t >= times[0][0] else 0
    sc = scenes[k]; lt = t - times[k][0]
    d.rounded_rectangle([40, 70, W - 40, 660], 30, fill=CARD)
    tf = F(40)
    while d.textlength(sc["title"], font=tf) > 560 and tf.size > 24: tf = F(tf.size - 2)
    ctext(d, W // 2, 112, sc["title"], tf, GOLD)
    d.line([(120, 148), (W - 120, 148)], fill=(60, 100, 140), width=3)
    VIZ[sc["viz"]](d, lt, sc.get("args", {}), 0)
    cur = next((s[2] for s in segs if s[0] - 0.05 <= t <= s[1] + 0.25), "")
    if cur:
        L = wrap(d, cur, sub_f, W - 100); hh = len(L) * 46 + 24; y0 = 680
        d.rounded_rectangle([30, y0, W - 30, y0 + hh], 20, fill=(10, 25, 40))
        for q, ln in enumerate(L): d.text(((W - d.textlength(ln, font=sub_f)) / 2, y0 + 12 + q * 46), ln, font=sub_f, fill=WHITE)
    ch = char_img(i); im.paste(ch, ((W - ch.width) // 2, 815 if C3D else 835), ch)
    d.rounded_rectangle([60, H - 28, W - 60, H - 18], 5, fill=(40, 75, 110)); d.rounded_rectangle([60, H - 28, 60 + int((W - 120) * i / n), H - 18], 5, fill=GOLD)
    return im
if "--frame" in sys.argv:
    j = int(sys.argv[sys.argv.index("--frame") + 1]); frame(j).save(f"{tmp}/f.png"); print(f"{tmp}/f.png", n); sys.exit()
p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
    "-i", wp, "-vf", "scale=1080:1920:flags=lanczos,format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-c:a", "aac", "-b:a", "128k", "-shortest", out], stdin=subprocess.PIPE)
for i in range(n): p.stdin.write(frame(i).tobytes())
p.stdin.close(); p.wait()
print(f"{out}: {total:.1f}s")
