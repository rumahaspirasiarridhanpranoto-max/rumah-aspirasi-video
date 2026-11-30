"""Gaya GAME SHOW / KUIS: latar sunburst biru-navy, konfeti, stiker miring ala komik, burst "AWAS JEBAKAN!",
karakter kartun buatan sendiri (pulpen & buku berwajah, koin hadiah), ubin ikon langkah, alur pemenang, jam hitung mundur.
Untuk seri "Kuis Asah Otak" (hadiah dari Rumah Aspirasi). Dipakai pertama Des 2026.

Pemakaian: python3 -I tools/kuis.py konten.json carousel/folder
konten.json:
{ "seed": 1, "series": "KUIS ASAH OTAK #1", "slides": [
  {"type": "cover", "kicker": "...", "title": "BERANI JAWAB?", "sub": "...", "coin": "Rp20RB", "times": "x5"},
  {"type": "soal", "lines": ["Pulpen + Buku = Rp11.000", "Buku Rp10.000 lebih mahal"], "ask": "Pulpen berapa?", "burst": "AWAS JEBAKAN!"},
  {"type": "tiles", "title": "...", "tiles": [["FOLLOW","ket"], ...], "foot": "..."},
  {"type": "contoh", "title": "...", "comment": ["A: ...", "B: ..."], "note": "..."},
  {"type": "flow", "title": "...", "steps": ["...", "..."], "jackpot": "..."},
  {"type": "warn", "title": "...", "items": ["..."]},
  {"type": "closing", "title": "...", "deadline": ["MINGGU", "6 DES", "18.00 WIB"], "cta": "..."} ] }
Area aman TikTok: konten utama y 150-1560.
"""
import json, math, os, random, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
GF = "/usr/share/fonts/truetype/google-fonts/"; O = GF + "ofl/"
def _find(n):
    for r, _, fs in os.walk(O):
        if n in fs: return os.path.join(r, n)
    return GF + "Poppins-Bold.ttf"
ARC = _find("ArchivoBlack-Regular.ttf"); FB = _find("FiraSans-Bold.ttf"); FK = _find("FiraSans-Black.ttf")
FM = _find("FiraSans-Medium.ttf"); POP = GF + "Poppins-Bold.ttf"
NAVY, BLUE, LB, YEL, WHITE, INK = (14, 22, 58), (52, 78, 184), (83, 166, 245), (245, 238, 27), (255, 255, 255), (18, 24, 52)
RED, GREEN, PINK, ORANGE = (230, 50, 70), (40, 190, 120), (255, 110, 160), (255, 150, 40)
CONF = [YEL, LB, RED, GREEN, PINK, WHITE, ORANGE]

def F(p, s): return ImageFont.truetype(p, s)
def wrap(d, t, f, mw):
    out, cur = [], ""
    for w in str(t).split():
        x = (cur + " " + w).strip()
        if d.textlength(x, font=f) <= mw: cur = x
        else:
            if cur: out.append(cur)
            cur = w
    if cur: out.append(cur)
    return out
def fit(d, t, p, s, mw, mh, lh=1.15, mn=26):
    while s > mn:
        f = F(p, s); li = wrap(d, t, f, mw)
        if len(li) * s * lh <= mh and all(d.textlength(x, font=f) <= mw for x in li): return f, li
        s -= 2
    f = F(p, mn); return f, wrap(d, t, f, mw)
def block(d, x, y, li, f, fill, lh=1.15, center=False, xw=W, stroke=0, sf=INK):
    for l in li:
        xx = x + (xw - d.textlength(l, font=f)) / 2 if center else x
        d.text((xx, y), l, font=f, fill=fill, stroke_width=stroke, stroke_fill=sf); y += int(f.size * lh)
    return y

def stage(rnd, c1=BLUE, c2=(40, 62, 160), cy=700):
    im = Image.new("RGB", (W, H), c2); d = ImageDraw.Draw(im)
    cx = W / 2; n = 28; R = 2600
    for k in range(n):
        if k % 2: continue
        a0 = 2 * math.pi * k / n; a1 = 2 * math.pi * (k + 1) / n
        d.polygon([(cx, cy), (cx + R * math.cos(a0), cy + R * math.sin(a0)), (cx + R * math.cos(a1), cy + R * math.sin(a1))], fill=c1)
    vg = Image.new("L", (W, H), 0); ImageDraw.Draw(vg).ellipse((-500, cy - 1300, W + 500, cy + 1300), fill=255)
    vg = vg.filter(ImageFilter.GaussianBlur(220))
    im = Image.composite(im, Image.new("RGB", (W, H), NAVY), vg); d = ImageDraw.Draw(im)
    for _ in range(70):
        x, y = rnd.randint(0, W), rnd.randint(0, H); s = rnd.randint(10, 26); col = rnd.choice(CONF)
        pc = Image.new("RGBA", (s * 2, s), col + (255,)).rotate(rnd.randint(0, 180), expand=True)
        im.paste(pc, (x, y), pc)
    return im

def header(im, series, i, n):
    d = ImageDraw.Draw(im)
    f = F(POP, 30); s = "Rumah Aspirasi · Arridhan Pranoto"; w = d.textlength(s, font=f)
    d.rounded_rectangle((60, 70, 60 + w + 50, 130), radius=30, fill=NAVY, outline=YEL, width=3); d.text((85, 78), s, font=f, fill=WHITE)
    fp = F(FB, 30); p = f"{i}/{n}"; pw = d.textlength(p, font=fp)
    d.rounded_rectangle((W - 60 - pw - 44, 70, W - 60, 130), radius=30, fill=NAVY); d.text((W - 60 - pw - 22, 82), p, font=fp, fill=YEL)
    fs = F(FK, 32); tw = d.textlength(series, font=fs)
    d.rounded_rectangle((60, 150, 60 + tw + 40, 200), radius=12, fill=YEL); d.text((80, 155), series, font=fs, fill=INK)

def sticker(im, text, xy, font, fg=INK, bg=YEL, angle=-6, pad=(34, 18), outline=INK, center=True):
    d0 = ImageDraw.Draw(im); tw = d0.textlength(text, font=font); th = font.size * 1.15
    lay = Image.new("RGBA", (int(tw + pad[0] * 2 + 30), int(th + pad[1] * 2 + 30)), (0, 0, 0, 0)); l = ImageDraw.Draw(lay)
    l.rounded_rectangle((14, 18, lay.width - 6, lay.height - 2), radius=22, fill=(0, 0, 0, 110))
    l.rounded_rectangle((6, 6, lay.width - 16, lay.height - 16), radius=22, fill=bg, outline=outline, width=5)
    l.text((6 + pad[0], 6 + pad[1] - font.size * .05), text, font=font, fill=fg)
    lay = lay.rotate(angle, expand=True, resample=Image.BICUBIC)
    x, y = xy
    if center: x -= lay.width / 2
    im.paste(lay, (int(x), int(y)), lay); return lay.height

def burst(im, text, cx, cy, r=170, col=RED, fg=WHITE, angle=-10):
    lay = Image.new("RGBA", (r * 2 + 40, r * 2 + 40), (0, 0, 0, 0)); l = ImageDraw.Draw(lay); c = r + 20; pts = []
    for k in range(32):
        rr = r if k % 2 == 0 else r * .74; a = math.pi * 2 * k / 32
        pts.append((c + rr * math.cos(a), c + rr * math.sin(a)))
    l.polygon([(x + 8, y + 10) for x, y in pts], fill=(0, 0, 0, 120)); l.polygon(pts, fill=col, outline=INK, width=6)
    f, li = fit(l, text, ARC, 52, r * 1.25, r * 1.2, 1.05)
    hh = len(li) * f.size * 1.05; block(l, 0, c - hh / 2, li, f, fg, 1.05, center=True, xw=lay.width)
    lay = lay.rotate(angle, resample=Image.BICUBIC); im.paste(lay, (int(cx - c), int(cy - c)), lay)

def face(d, cx, cy, s=1.0, mood="smile"):
    for dx in (-26, 26):
        d.ellipse((cx + dx * s - 16 * s, cy - 18 * s, cx + dx * s + 16 * s, cy + 18 * s), fill=WHITE, outline=INK, width=4)
        d.ellipse((cx + dx * s - 6 * s, cy - 4 * s, cx + dx * s + 8 * s, cy + 12 * s), fill=INK)
    if mood == "smile": d.arc((cx - 26 * s, cy + 8 * s, cx + 26 * s, cy + 48 * s), 20, 160, fill=INK, width=int(6 * s))
    else: d.ellipse((cx - 12 * s, cy + 26 * s, cx + 12 * s, cy + 48 * s), fill=INK)
    d.ellipse((cx - 56 * s, cy + 18 * s, cx - 36 * s, cy + 32 * s), fill=PINK); d.ellipse((cx + 36 * s, cy + 18 * s, cx + 56 * s, cy + 32 * s), fill=PINK)

def pen(im, x, y, s=1.0, angle=12, mood="wow"):
    lay = Image.new("RGBA", (int(260 * s), int(640 * s)), (0, 0, 0, 0)); l = ImageDraw.Draw(lay)
    l.rounded_rectangle((60 * s, 40 * s, 200 * s, 470 * s), radius=int(40 * s), fill=LB, outline=INK, width=6)
    l.rectangle((60 * s, 40 * s, 200 * s, 110 * s), fill=BLUE, outline=INK, width=6)
    l.rounded_rectangle((180 * s, 60 * s, 215 * s, 260 * s), radius=10, fill=BLUE, outline=INK, width=5)
    l.polygon([(60 * s, 470 * s), (200 * s, 470 * s), (130 * s, 610 * s)], fill=(250, 220, 170), outline=INK, width=6)
    l.polygon([(108 * s, 565 * s), (152 * s, 565 * s), (130 * s, 610 * s)], fill=INK)
    face(l, 130 * s, 250 * s, s * 1.1, mood)
    lay = lay.rotate(angle, expand=True, resample=Image.BICUBIC); im.paste(lay, (int(x), int(y)), lay)

def book(im, x, y, s=1.0, angle=-8, mood="smile"):
    lay = Image.new("RGBA", (int(420 * s), int(460 * s)), (0, 0, 0, 0)); l = ImageDraw.Draw(lay)
    l.rectangle((60 * s, 70 * s, 380 * s, 430 * s), fill=WHITE, outline=INK, width=6)
    l.rectangle((40 * s, 50 * s, 360 * s, 410 * s), fill=RED, outline=INK, width=6)
    l.rectangle((40 * s, 50 * s, 80 * s, 410 * s), fill=(180, 30, 50), outline=INK, width=6)
    face(l, 220 * s, 210 * s, s * 1.3, mood)
    lay = lay.rotate(angle, expand=True, resample=Image.BICUBIC); im.paste(lay, (int(x), int(y)), lay)

def coin(im, cx, cy, r=200, text="Rp20RB", sub="GoPay"):
    d = ImageDraw.Draw(im)
    d.ellipse((cx - r + 16, cy - r + 22, cx + r + 16, cy + r + 22), fill=(200, 150, 0), outline=INK, width=6)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=YEL, outline=INK, width=8)
    d.ellipse((cx - r * .78, cy - r * .78, cx + r * .78, cy + r * .78), outline=(200, 150, 0), width=8)
    f, _ = fit(d, text, ARC, int(r * .42), r * 1.4, r, 1.0)
    d.text((cx, cy - r * .1), text, font=f, fill=INK, anchor="mm"); d.text((cx, cy + r * .32), sub, font=F(FK, int(r * .22)), fill=INK, anchor="mm")
    d.polygon([(cx - r * .55, cy - r * .62), (cx - r * .35, cy - r * .7), (cx - r * .5, cy - r * .4)], fill=WHITE)

def s_cover(sl, c, rnd, i, n):
    im = stage(rnd, cy=1150); header(im, c["series"], i, n); d = ImageDraw.Draw(im)
    sticker(im, sl.get("kicker", "KUIS ASAH OTAK"), (W / 2, 250), F(FK, 46), fg=WHITE, bg=RED, angle=4)
    f, li = fit(d, sl["title"], ARC, 150, W - 100, 400, 1.0)
    y = block(d, 0, 380, li, f, YEL, 1.0, center=True, stroke=10, sf=INK)
    fs, ls = fit(d, sl["sub"], FB, 46, W - 160, 160, 1.2); y = block(d, 0, y + 30, ls, fs, WHITE, 1.2, center=True, stroke=3, sf=INK)
    coin(im, W / 2 + 160, 1180, 210, sl.get("coin", "Rp20RB"))
    sticker(im, sl.get("times", "x5 PEMENANG"), (W / 2 + 230, 1360), F(ARC, 60), fg=INK, bg=WHITE, angle=-12)
    pen(im, 70, 900, 0.85, 14, "wow"); book(im, 40, 1300, 0.6, -10)
    return im

def s_soal(sl, c, rnd, i, n):
    im = stage(rnd, cy=1100); header(im, c["series"], i, n); d = ImageDraw.Draw(im)
    sticker(im, "SOALNYA", (W / 2, 240), F(ARC, 54), angle=-3)
    y = 390
    for k, ln in enumerate(sl["lines"]):
        h = sticker(im, ln, (W / 2, y), F(FK, 58 if len(ln) < 26 else 50), fg=INK, bg=WHITE, angle=(-2 if k % 2 else 2), pad=(30, 20))
        y += h + 10
    pen(im, 120, 900, 0.95, 10, "wow"); book(im, 520, 1040, 0.95, -6, "smile")
    # balon kata dari pulpen
    bx, by = 90, y + 30; f = F(ARC, 62); t = sl["ask"]; tw = d.textlength(t, font=f)
    d.rounded_rectangle((bx, by, bx + tw + 70, by + 120), radius=40, fill=WHITE, outline=INK, width=6)
    d.polygon([(bx + 120, by + 116), (bx + 190, by + 116), (bx + 150, by + 190)], fill=WHITE, outline=INK)
    d.line([(bx + 120, by + 116), (bx + 150, by + 190), (bx + 190, by + 116)], fill=INK, width=6)
    d.rectangle((bx + 124, by + 108, bx + 186, by + 118), fill=WHITE)
    d.text((bx + 35, by + 22), t, font=f, fill=INK)
    burst(im, sl.get("burst", "AWAS JEBAKAN!"), W - 190, by + 250, 160)
    return im

def s_tiles(sl, c, rnd, i, n):
    im = stage(rnd, c1=(40, 62, 160), c2=NAVY, cy=900); header(im, c["series"], i, n); d = ImageDraw.Draw(im)
    f, li = fit(d, sl["title"], ARC, 84, W - 120, 200, 1.05); y = block(d, 0, 250, li, f, YEL, 1.05, center=True, stroke=6) + 30
    cols = [YEL, LB, PINK, GREEN, ORANGE, WHITE]; tw = (W - 150) / 2; th = 270
    for k, (lab, ket) in enumerate(sl["tiles"]):
        x = 60 + (k % 2) * (tw + 30); yy = y + (k // 2) * (th + 30)
        lay = Image.new("RGBA", (int(tw + 30), th + 30), (0, 0, 0, 0)); l = ImageDraw.Draw(lay)
        l.rounded_rectangle((12, 16, tw + 12, th + 16), radius=30, fill=(0, 0, 0, 120))
        l.rounded_rectangle((0, 0, tw, th), radius=30, fill=cols[k % len(cols)], outline=INK, width=6)
        l.ellipse((24, 24, 104, 104), fill=INK); l.text((64, 64), str(k + 1), font=F(ARC, 48), fill=YEL, anchor="mm")
        fl, ll = fit(l, lab, ARC, 56, tw - 150, 120, 1.0); block(l, 120, 30, ll, fl, INK, 1.0)
        fk, lk = fit(l, ket, FB, 36, tw - 50, 130, 1.15); block(l, 26, 130, lk, fk, INK, 1.15)
        lay = lay.rotate(rnd.choice([-2, -1, 1, 2]), expand=True, resample=Image.BICUBIC); im.paste(lay, (int(x), int(yy)), lay)
    y += math.ceil(len(sl["tiles"]) / 2) * (th + 30) + 20
    if sl.get("foot"):
        ff, lf = fit(d, sl["foot"], FK, 42, W - 160, 150, 1.2); block(d, 0, y, lf, ff, WHITE, 1.2, center=True, stroke=3)
    return im

def s_contoh(sl, c, rnd, i, n):
    im = stage(rnd, cy=600); header(im, c["series"], i, n); d = ImageDraw.Draw(im)
    f, li = fit(d, sl["title"], ARC, 84, W - 120, 200, 1.05); y = block(d, 0, 250, li, f, YEL, 1.05, center=True, stroke=6) + 40
    # kartu komentar ala aplikasi
    x0, x1 = 70, W - 70; lines = []
    fc = F(FM, 42)
    for t in sl["comment"]: lines += wrap(d, t, fc, x1 - x0 - 190) + [""]
    h = 150 + len(lines) * 52
    d.rounded_rectangle((x0 + 12, y + 16, x1 + 12, y + h + 16), radius=34, fill=INK)
    d.rounded_rectangle((x0, y, x1, y + h), radius=34, fill=WHITE, outline=INK, width=6)
    d.ellipse((x0 + 30, y + 34, x0 + 130, y + 134), fill=LB, outline=INK, width=4); face(d, x0 + 80, y + 76, .7)
    d.text((x0 + 160, y + 40), "@wargacerdas", font=F(FK, 40), fill=INK); d.text((x0 + 160, y + 90), "contoh komentar", font=F(FM, 32), fill=(130, 135, 150))
    yy = y + 150
    for l in lines:
        if l: d.text((x0 + 160, yy), l, font=fc, fill=INK)
        yy += 52
    d.text((x1 - 70, y + 60), "♥", font=F("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 60), fill=RED, anchor="mm")
    y += h + 50
    if sl.get("note"):
        sticker(im, sl["note"], (W / 2, y), F(FK, 44), fg=INK, bg=YEL, angle=-3)
    pen(im, W - 330, y + 140, 0.75, -14, "smile"); book(im, 80, y + 220, 0.7, 8, "wow")
    return im

def s_flow(sl, c, rnd, i, n):
    im = stage(rnd, c1=(40, 62, 160), c2=NAVY, cy=1300); header(im, c["series"], i, n); d = ImageDraw.Draw(im)
    f, li = fit(d, sl["title"], ARC, 84, W - 120, 200, 1.05); y = block(d, 0, 240, li, f, YEL, 1.05, center=True, stroke=6) + 30
    for k, st in enumerate(sl["steps"]):
        ft, lt = fit(d, st, FB, 44, W - 300, 160, 1.15); h = max(len(lt) * int(ft.size * 1.15) + 50, 130)
        d.rounded_rectangle((70 + 10, y + 12, W - 70 + 10, y + h + 12), radius=26, fill=INK)
        d.rounded_rectangle((70, y, W - 70, y + h), radius=26, fill=WHITE, outline=INK, width=5)
        d.ellipse((95, y + h / 2 - 45, 185, y + h / 2 + 45), fill=YEL, outline=INK, width=5)
        d.text((140, y + h / 2), str(k + 1), font=F(ARC, 48), fill=INK, anchor="mm")
        block(d, 215, y + 25, lt, ft, INK, 1.15)
        y += h + 14
        if k < len(sl["steps"]) - 1:
            d.polygon([(W / 2 - 26, y), (W / 2 + 26, y), (W / 2, y + 34)], fill=YEL); y += 46
    if sl.get("jackpot"):
        burst(im, sl.get("jackpot_tag", "JACKPOT!"), 200, y + 150, 140, col=RED, angle=-14)
        fj, lj = fit(d, sl["jackpot"], FK, 46, W - 430, 260, 1.15)
        block(d, 370, y + 150 - len(lj) * fj.size * 1.15 / 2, lj, fj, WHITE, 1.15, stroke=3)
    return im

def s_warn(sl, c, rnd, i, n):
    im = stage(rnd, c1=(70, 20, 40), c2=(40, 10, 24), cy=900); header(im, c["series"], i, n); d = ImageDraw.Draw(im)
    for x in range(-200, W + 100, 80): d.polygon([(x, 240), (x + 40, 240), (x - 20, 290), (x - 60, 290)], fill=YEL)
    f, li = fit(d, sl["title"], ARC, 92, W - 120, 220, 1.0); y = block(d, 0, 330, li, f, YEL, 1.0, center=True, stroke=7) + 50
    for k, it in enumerate(sl["items"]):
        ft, lt = fit(d, it, FB, 48, W - 260, 220, 1.2); h = max(len(lt) * int(ft.size * 1.2) + 56, 140)
        d.rounded_rectangle((60, y, W - 60, y + h), radius=26, fill=WHITE, outline=INK, width=5)
        d.text((125, y + h / 2), "!", font=F(ARC, 80), fill=RED, anchor="mm")
        block(d, 190, y + 28, lt, ft, INK, 1.2); y += h + 26
    return im

def s_closing(sl, c, rnd, i, n):
    im = stage(rnd, cy=820); header(im, c["series"], i, n); d = ImageDraw.Draw(im)
    f, li = fit(d, sl["title"], ARC, 120, W - 120, 300, 1.0); y = block(d, 0, 250, li, f, YEL, 1.0, center=True, stroke=9) + 30
    # jam
    cx, cy, r = W / 2, y + 230, 200
    d.ellipse((cx - r + 14, cy - r + 18, cx + r + 14, cy + r + 18), fill=INK)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=WHITE, outline=INK, width=10)
    for k in range(12):
        a = math.pi * 2 * k / 12; d.line([(cx + r * .8 * math.cos(a), cy + r * .8 * math.sin(a)), (cx + r * .92 * math.cos(a), cy + r * .92 * math.sin(a))], fill=INK, width=8)
    d.line([(cx, cy), (cx, cy - r * .62)], fill=INK, width=14); d.line([(cx, cy), (cx + r * .45, cy + r * .1)], fill=RED, width=12)
    d.ellipse((cx - 18, cy - 18, cx + 18, cy + 18), fill=INK)
    for dx in (-1, 1): d.ellipse((cx + dx * 150 - 50, cy - r - 30, cx + dx * 150 + 50, cy - r + 50), fill=YEL, outline=INK, width=6)
    y = cy + r + 50
    dl = sl.get("deadline", [])
    if dl: sticker(im, "BATAS: " + " · ".join(dl), (W / 2, y), F(ARC, 46), fg=WHITE, bg=RED, angle=-3); y += 140
    fc, lc = fit(d, sl["cta"], FK, 54, W - 200, 260, 1.2); h = len(lc) * int(fc.size * 1.2) + 56
    d.rounded_rectangle((70, y, W - 70, y + h), radius=28, fill=YEL, outline=INK, width=6)
    block(d, 0, y + 28, lc, fc, INK, 1.2, center=True)
    return im

TYPES = {"cover": s_cover, "soal": s_soal, "tiles": s_tiles, "contoh": s_contoh, "flow": s_flow, "warn": s_warn, "closing": s_closing}

def main(cp, out):
    c = json.load(open(cp)); rnd = random.Random(c.get("seed", 1)); os.makedirs(out, exist_ok=True)
    n = len(c["slides"]); ims = []
    for f in os.listdir(out):
        if f.startswith("slide_"): os.remove(os.path.join(out, f))
    for i, s in enumerate(c["slides"], 1):
        im = TYPES[s["type"]](s, c, rnd, i, n).convert("RGB"); im.save(os.path.join(out, f"slide_{i}.jpg"), quality=92); ims.append(im)
    tw = 270; th = int(tw * H / W); cols = 4; rows = math.ceil(n / cols)
    pv = Image.new("RGB", (cols * tw, rows * th), NAVY)
    for k, im in enumerate(ims): pv.paste(im.resize((tw, th)), ((k % cols) * tw, (k // cols) * th))
    pv.save(os.path.join(out, "preview.jpg"), quality=88); print("ok", n, "->", out)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
