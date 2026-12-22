"""Gaya PANDUAN HP (tutorial langkah demi langkah): kertas terang bertitik-grid, nomor langkah raksasa,
judul Archivo Black dengan stabilo kuning, dan MOCKUP HP navy yang muncul dari bawah layar berisi
layar tiruan sederhana (kolom isian, tombol, kartu hasil, menu) + panah anotasi. Cocok untuk
konten "cara mengurus X lewat HP" (layanan publik, aplikasi resmi). Dipakai pertama 30 Nov 2026.
Layar HP hanya ilustrasi generik buatan sendiri (bukan tangkapan layar asli aplikasi).

Pemakaian: python3 -I tools/panduan.py konten.json carousel/YYYY-MM-DD-slug
konten.json:
{
  "seed": 5, "series": "SUARA WARGA MINGGU INI",
  "slides": [
    {"type": "cover", "kicker": "...", "title": "Judul hook", "hl": "kata distabilo", "sub": "...", "chips": ["A","B"], "art": "phone|quiz", "coin": "Rp20RB",
     "phone": ["isi kolom", "tombol", "hasil baris 1", "hasil baris 2", "red|green"]},  (phone = isi HP kecil di sampul, opsional)
    {"type": "roadmap", "title": "...", "nodes": [["LABEL","ket"], ...], "warn2": "label merah di node 2"},
    {"type": "quiz", "q": "pertanyaan", "tag": "TEBAK DULU!", "hint": "...", "buttons": true},
    {"type": "checklist", "title": "...", "items": ["..."], "foot": "..."},
    (semua slide boleh "bg": paper|blue|yellow|navy dan "level": n untuk penanda level; konten.json boleh "levels": total)
    {"type": "step", "no": 1, "title": "...", "body": "...", "source": "...",
     "screen": [["url","cekbansos.kemensos.go.id"], ["h","Judul layar"], ["input","Label","isi"],
                ["btn","Cari Data"], ["card",["baris1","baris2"]], ["menu",["Usul","Sanggah"],0], ["note","teks"]],
     "callout": "teks panah"},
    {"type": "compare", "title": "...", "bad": "...", "good": "...", "body": "...", "source": "..."},
    {"type": "warn", "title": "...", "items": ["...", "..."], "source": "..."},
    {"type": "closing", "title": "...", "items": ["A ...","B ..."], "cta": "..."}
  ]
}
Area aman TikTok: konten utama y 150-1560 (mockup HP boleh terpotong di bawah).
"""
import json, math, os, random, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
GF = "/usr/share/fonts/truetype/google-fonts/"; O = GF + "ofl/"
def _find(n):
    for r, _, fs in os.walk(O):
        if n in fs: return os.path.join(r, n)
    return GF + "Poppins-Bold.ttf"
ARC = _find("ArchivoBlack-Regular.ttf"); FB = _find("FiraSans-Bold.ttf"); FR = _find("FiraSans-Regular.ttf")
FM = _find("FiraSans-Medium.ttf"); FK = _find("FiraSans-Black.ttf"); POP = GF + "Poppins-Bold.ttf"
PAPER, INK, BLUE, LB, YEL, NAVY = (246, 243, 234), (18, 24, 52), (52, 78, 184), (83, 166, 245), (245, 238, 27), (14, 22, 58)
WHITE, RED, GREEN, GREY = (255, 255, 255), (214, 40, 52), (30, 160, 100), (120, 128, 150)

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
        if len(li) * s * lh <= mh: return f, li
        s -= 2
    f = F(p, mn); return f, wrap(d, t, f, mw)
def block(d, x, y, li, f, fill, lh=1.15, center=False, xw=W):
    for l in li:
        xx = x + (xw - d.textlength(l, font=f)) / 2 if center else x
        d.text((xx, y), l, font=f, fill=fill); y += int(f.size * lh)
    return y

THEMES = {  # bg, ink(teks), aksen(label), titik grid, stabilo
    "paper": (PAPER, INK, BLUE, (214, 220, 236), YEL),
    "blue": (BLUE, WHITE, YEL, (78, 102, 200), (14, 22, 58)),
    "yellow": (YEL, INK, BLUE, (226, 218, 20), WHITE),
    "navy": (NAVY, WHITE, YEL, (34, 44, 92), BLUE),
}
T = {"k": "paper"}
def th(i): return THEMES[T["k"]][i]

def paper(rnd):
    if T["k"] != "paper":
        im = Image.new("RGB", (W, H), th(0)); d = ImageDraw.Draw(im)
        for y in range(40, H, 54):
            for x in range(27, W, 54): d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=th(3))
        n = Image.effect_noise((W, H), 20).convert("RGB")
        return Image.blend(im, n, .025)
    im = Image.new("RGB", (W, H), PAPER); d = ImageDraw.Draw(im)
    for y in range(40, H, 54):
        for x in range(27, W, 54): d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(214, 220, 236))
    # bentuk dekor lembut
    sh = Image.new("L", (W, H), 0); s = ImageDraw.Draw(sh)
    cx = rnd.choice([-80, W + 80]); s.ellipse((cx - 380, 1100, cx + 380, 1860), fill=90)
    sh = sh.filter(ImageFilter.GaussianBlur(90))
    im = Image.composite(Image.new("RGB", (W, H), (205, 222, 250)), im, sh)
    n = Image.effect_noise((W, H), 20).convert("RGB")
    return Image.blend(im, n, .025)

def header(d, series, i, n):
    f = F(POP, 30); s = "Rumah Aspirasi · Arridhan Pranoto"; w = d.textlength(s, font=f)
    d.rounded_rectangle((60, 70, 60 + w + 50, 130), radius=30, fill=NAVY if T["k"] == "blue" else BLUE); d.text((85, 78), s, font=f, fill=WHITE)
    fp = F(FB, 30); p = f"{i}/{n}"; pw = d.textlength(p, font=fp)
    d.rounded_rectangle((W - 60 - pw - 44, 70, W - 60, 130), radius=30, outline=th(1), width=3); d.text((W - 60 - pw - 22, 82), p, font=fp, fill=th(1))
    fs = F(FK, 30); d.text((62, 156), series, font=fs, fill=th(2))
    lv = T.get("level")
    if lv:  # progress level ala game
        tot = T.get("levels", 5); x = W - 60 - tot * 64
        d.text((x - 150, 152), "LEVEL", font=F(FK, 30), fill=th(2))
        for k in range(1, tot + 1):
            on = k <= lv; xx = x + (k - 1) * 64
            d.rounded_rectangle((xx, 154, xx + 52, 188), radius=10, fill=(WHITE if T["k"] == "yellow" else YEL) if on else None, outline=th(1), width=3)
            if k == lv: d.text((xx + 26, 171), str(k), font=F(FK, 26), fill=INK, anchor="mm")

def highlight_title(d, x, y, t, hl, f, mw, lh=1.12):
    li = wrap(d, t, f, mw); hw = set(str(hl).lower().split()) if hl else set()
    for l in li:
        xx = x
        for w in l.split():
            ww = d.textlength(w, font=f)
            if w.lower().strip("?,.!") in hw:
                d.rectangle((xx - 8, y + f.size * .35, xx + ww + 8, y + f.size * 1.05), fill=th(4))
                d.text((xx, y), w, font=f, fill=INK if th(4) in (YEL, WHITE) else WHITE); xx += ww + d.textlength(" ", font=f); continue
            d.text((xx, y), w, font=f, fill=th(1)); xx += ww + d.textlength(" ", font=f)
        y += int(f.size * lh)
    return y

def source(d, t, y=1500):
    if not t: return
    f = F(FM, 26); li = wrap(d, "Sumber: " + t, f, W - 140)
    yy = y
    for l in li: d.text((70, yy), l, font=f, fill=GREY if T["k"] == "paper" else th(1)); yy += 32

def phone(im, top, screen, callout=None, rnd=None):
    d = ImageDraw.Draw(im); x0, x1 = 230, 850; y1 = H + 60
    sh = Image.new("L", (W, H), 0); ImageDraw.Draw(sh).rounded_rectangle((x0 + 20, top + 30, x1 + 20, y1), radius=80, fill=120)
    im.paste((150, 160, 190), (0, 0), sh.filter(ImageFilter.GaussianBlur(30)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((x0, top, x1, y1), radius=80, fill=NAVY)
    sx0, sx1, sy = x0 + 26, x1 - 26, top + 26
    d.rounded_rectangle((sx0, sy, sx1, y1), radius=58, fill=WHITE)
    d.rounded_rectangle(((x0 + x1) / 2 - 70, sy + 16, (x0 + x1) / 2 + 70, sy + 44), radius=14, fill=NAVY)
    y = sy + 70; cw = sx1 - sx0 - 60; cx = sx0 + 30; anchor = None
    for el in screen:
        k = el[0]
        if k == "url":
            d.rounded_rectangle((cx, y, cx + cw, y + 60), radius=30, fill=(236, 240, 248))
            d.ellipse((cx + 20, y + 20, cx + 40, y + 40), outline=GREEN, width=4)
            fs = 32
            while fs > 20 and d.textlength(el[1], font=F(FM, fs)) > cw - 76: fs -= 1
            d.text((cx + 56, y + 30), el[1], font=F(FM, fs), fill=INK, anchor="lm"); y += 90
        elif k == "h":
            f, li = fit(d, el[1], FB, 46, cw, 120); y = block(d, cx, y, li, f, INK, 1.15) + 14
        elif k == "input":
            d.text((cx, y), el[1], font=F(FM, 32), fill=GREY); y += 42
            d.rounded_rectangle((cx, y, cx + cw, y + 84), radius=14, outline=BLUE, width=4, fill=WHITE)
            d.text((cx + 20, y + 20), el[2], font=F(FB, 38), fill=INK); y += 108
        elif k == "btn":
            d.rounded_rectangle((cx, y, cx + cw, y + 88), radius=44, fill=BLUE)
            f = F(FB, 40); tw = d.textlength(el[1], font=f); d.text((cx + (cw - tw) / 2, y + 20), el[1], font=f, fill=WHITE)
            anchor = anchor or (cx + cw / 2, y + 88); y += 112
        elif k == "card":
            lines = el[1]; h = 36 + len(lines) * 56
            d.rounded_rectangle((cx, y, cx + cw, y + h), radius=18, fill=(232, 246, 238), outline=GREEN, width=3)
            yy = y + 16
            for l in lines: d.text((cx + 22, yy), l, font=F(FM, 36), fill=INK); yy += 56
            anchor = anchor or (cx + cw / 2, y + h); y += h + 24
        elif k == "menu":
            items, sel = el[1], el[2]; gw = (cw - 20 * (len(items) - 1)) / len(items)
            for j, it in enumerate(items):
                xa = cx + j * (gw + 20); on = j == sel
                d.rounded_rectangle((xa, y, xa + gw, y + 190), radius=20, fill=YEL if on else (236, 240, 248), outline=INK if on else (210, 216, 230), width=4 if on else 2)
                f = F(FB, 42); tw = d.textlength(it, font=f); d.text((xa + (gw - tw) / 2, y + 68), it, font=f, fill=INK)
                if on: anchor = (xa + gw / 2, y + 190)
            y += 214
        elif k == "note":
            f, li = fit(d, el[1], FR, 34, cw, 170); y = block(d, cx, y, li, f, GREY, 1.2) + 12
    if callout and anchor:
        f, li = fit(d, callout, FK, 42, cw - 40, 160, 1.12)
        by = max(y + 40, anchor[1] + 70); bh = len(li) * int(f.size * 1.12) + 40
        d.rounded_rectangle((cx, by, cx + cw, by + bh), radius=20, fill=RED)
        block(d, cx, by + 20, li, f, WHITE, 1.12, center=True, xw=cw)
        ax = anchor[0]; d.polygon([(ax - 26, by + 2), (ax + 26, by + 2), (ax, by - 30)], fill=RED)
    return im

def s_cover(sl, c, rnd, i, n):
    im = paper(rnd); d = ImageDraw.Draw(im); header(d, c["series"], i, n)
    fk = F(FK, 40); d.rounded_rectangle((60, 250, 60 + d.textlength(sl["kicker"], font=fk) + 44, 316), radius=10, fill=INK)
    d.text((82, 260), sl["kicker"], font=fk, fill=YEL)
    s = 124
    while s > 70:
        f = F(ARC, s)
        if len(wrap(d, sl["title"], f, W - 130)) * s * 1.12 <= 560: break
        s -= 4
    y = highlight_title(d, 62, 360, sl["title"], sl.get("hl"), f, W - 130)
    fs, ls = fit(d, sl["sub"], FM, 44, W - 140, 170, 1.25); y = block(d, 64, y + 30, ls, fs, INK, 1.25)
    if sl.get("art") == "quiz":  # koin hadiah + kotak kado
        x = 62; yc = y + 40; fc = F(FB, 36)
        for ch in sl.get("chips", []):
            w = d.textlength(ch, font=fc)
            if x + w + 40 > W - 60: x = 62; yc += 80
            d.rounded_rectangle((x, yc, x + w + 44, yc + 64), radius=32, fill=WHITE, outline=INK, width=3)
            d.text((x + 22, yc + 10), ch, font=fc, fill=INK); x += w + 64
        cy = max(yc + 120, 1080); cx = W - 300
        for k in range(3, 0, -1):
            d.ellipse((cx - 190 + k * 10, cy + k * 12, cx + 190 + k * 10, cy + 380 + k * 12), fill=(200, 150, 0) if k > 1 else INK)
        d.ellipse((cx - 190, cy, cx + 190, cy + 380), fill=YEL, outline=INK, width=8)
        d.ellipse((cx - 150, cy + 40, cx + 150, cy + 340), outline=INK, width=5)
        d.text((cx, cy + 150), sl.get("coin", "Rp20RB"), font=F(ARC, 54), fill=INK, anchor="mm")
        d.text((cx, cy + 235), "GoPay", font=F(FK, 40), fill=INK, anchor="mm")
        gx, gy = 90, cy + 120
        d.rectangle((gx, gy + 80, gx + 260, gy + 300), fill=RED, outline=INK, width=6)
        d.rectangle((gx - 20, gy + 30, gx + 280, gy + 100), fill=RED, outline=INK, width=6)
        d.rectangle((gx + 110, gy + 30, gx + 150, gy + 300), fill=YEL, outline=INK, width=4)
        d.ellipse((gx + 40, gy - 40, gx + 130, gy + 40), outline=INK, width=8); d.ellipse((gx + 130, gy - 40, gx + 220, gy + 40), outline=INK, width=8)
        return im
    # HP kecil miring + tanda tanya
    ph = Image.new("RGBA", (400, 640), (0, 0, 0, 0)); p = ImageDraw.Draw(ph)
    p.rounded_rectangle((0, 0, 400, 640), radius=50, fill=NAVY); p.rounded_rectangle((18, 18, 382, 622), radius=36, fill=WHITE)
    pl = sl.get("phone", ["NIK ••••••••", "Cari Data", "Data tidak", "ditemukan", "red"])
    okc = GREEN if pl[4] == "green" else RED; okbg = (226, 246, 234) if pl[4] == "green" else (255, 236, 236)
    p.rounded_rectangle((44, 90, 356, 150), radius=14, outline=BLUE, width=5); p.text((60, 100), pl[0], font=F(FB, 30), fill=INK)
    p.rounded_rectangle((44, 180, 356, 240), radius=30, fill=BLUE); p.text((200, 210), pl[1], font=F(FB, 30), fill=WHITE, anchor="mm")
    p.rounded_rectangle((44, 280, 356, 420), radius=16, fill=okbg, outline=okc, width=4)
    p.text((66, 300), pl[2], font=F(FB, 32), fill=okc); p.text((66, 344), pl[3], font=F(FB, 32), fill=okc)
    ph = ph.rotate(-9, expand=True, resample=Image.BICUBIC)
    x = 62; yc = y + 40; fc = F(FB, 36)
    for ch in sl.get("chips", []):
        w = d.textlength(ch, font=fc)
        if x + w + 40 > W - 60: x = 62; yc += 80
        d.rounded_rectangle((x, yc, x + w + 44, yc + 64), radius=32, fill=WHITE, outline=INK, width=3)
        d.text((x + 22, yc + 10), ch, font=fc, fill=INK); x += w + 64
    py = max(yc + 110, 1000)
    im.paste(ph, (W - ph.width - 60, py), ph); d = ImageDraw.Draw(im)
    d.text((110, py + 20), "?", font=F(ARC, 330), fill=YEL, stroke_width=9, stroke_fill=INK)
    return im

def s_step(sl, c, rnd, i, n):
    im = paper(rnd); d = ImageDraw.Draw(im); header(d, c["series"], i, n)
    fn = F(ARC, 210); no = str(sl["no"])
    d.text((54, 200), no, font=fn, fill=YEL if T["k"] != "yellow" else WHITE, stroke_width=7, stroke_fill=INK)
    nw = d.textlength(no, font=fn)
    d.text((80 + nw, 250), sl.get("label", "LANGKAH"), font=F(FK, 36), fill=th(2))
    ft, lt = fit(d, sl["title"], ARC, 62, W - 130 - nw - 30, 170, 1.1, 40)
    block(d, 80 + nw, 300, lt, ft, th(1), 1.1)
    fb, lb = fit(d, sl["body"], FM, 44, W - 130, 220, 1.25, 30); y = block(d, 64, 480, lb, fb, th(1), 1.28)
    phone(im, max(y + 30, 700), sl.get("screen", []), sl.get("callout"), rnd)
    d = ImageDraw.Draw(im)
    if sl.get("source"):
        f = F(FM, 24); t = "Sumber: " + sl["source"]; w = min(d.textlength(t, font=f), W - 120)
        d.rounded_rectangle((50, 1556, 70 + w + 20, 1600), radius=10, fill=(255, 255, 255))
        d.text((66, 1563), t, font=f, fill=GREY)
    return im

def centered(fn):
    """jalankan fn(d) di layer transparan lalu taruh di tengah vertikal area 220-1540"""
    def run(sl, c, rnd, i, n):
        im = paper(rnd); d = ImageDraw.Draw(im); header(d, c["series"], i, n)
        lay = Image.new("RGBA", (W, 3000), (0, 0, 0, 0)); fn(ImageDraw.Draw(lay), sl)
        bb = lay.getbbox(); h = bb[3] - bb[1]; top = 220 + max(0, (1540 - 220 - h) // 2)
        im.paste(lay.crop((0, bb[1], W, bb[3])), (0, top), lay.crop((0, bb[1], W, bb[3])))
        return im
    return run

DJ = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

def _compare(d, sl):
    f = F(ARC, 78); y = highlight_title(d, 62, 0, sl["title"], sl.get("hl"), f, W - 130)
    fb, lb = fit(d, sl.get("body", ""), FM, 44, W - 130, 180, 1.25); y = block(d, 64, y + 24, lb, fb, th(1), 1.25) + 40
    for lab, txt, col, mark in (("KURANG KUAT", sl["bad"], RED, "✕"), ("LEBIH KUAT", sl["good"], GREEN, "✓")):
        ft, lt = fit(d, txt, FB, 50, W - 260, 340, 1.22); h = len(lt) * int(ft.size * 1.22) + 130
        d.rounded_rectangle((60, y, W - 60, y + h), radius=26, fill=WHITE, outline=col, width=7)
        d.ellipse((88, y + 30, 168, y + 110), fill=col); d.text((128, y + 70), mark, font=F(DJ, 50), fill=WHITE, anchor="mm")
        d.text((190, y + 48), lab, font=F(FK, 40), fill=col)
        block(d, 190, y + 110, lt, ft, INK, 1.22); y += h + 40

def _warn(d, sl):
    d.rectangle((0, 0, W, 210), fill=INK)
    for x in range(-200, W + 100, 80): d.polygon([(x, 0), (x + 40, 0), (x - 20, 44), (x - 60, 44)], fill=YEL)
    f, li = fit(d, sl["title"], ARC, 82, W - 130, 140, 1.05); block(d, 0, 76, li, f, YEL, 1.05, center=True)
    y = 260
    for k, it in enumerate(sl["items"], 1):
        ft, lt = fit(d, it, FB, 50, W - 270, 260, 1.22); h = max(len(lt) * int(ft.size * 1.22) + 60, 150)
        d.rounded_rectangle((60, y, W - 60, y + h), radius=22, fill=WHITE, outline=INK, width=5)
        d.rounded_rectangle((84, y + 30, 170, y + 116), radius=16, fill=YEL, outline=INK, width=3)
        d.text((127, y + 73), str(k), font=F(ARC, 52), fill=INK, anchor="mm")
        block(d, 200, y + 30, lt, ft, INK, 1.22); y += h + 32

def _closing(d, sl):
    f = F(ARC, 86); y = highlight_title(d, 62, 0, sl["title"], sl.get("hl"), f, W - 130) + 40
    for it in sl["items"]:
        ft, lt = fit(d, it, FB, 56, W - 220, 160, 1.2); h = len(lt) * int(ft.size * 1.2) + 64
        d.rounded_rectangle((60, y, W - 60, y + h), radius=26, fill=WHITE, outline=BLUE, width=6)
        block(d, 104, y + 32, lt, ft, INK, 1.2); y += h + 30
    fc, lc = fit(d, sl["cta"], FK, 54, W - 200, 260, 1.2); h = len(lc) * int(fc.size * 1.2) + 60
    y += 40; d.rounded_rectangle((60, y, W - 60, y + h), radius=26, fill=YEL, outline=INK, width=5)
    block(d, 0, y + 30, lc, fc, INK, 1.2, center=True)

def _with_source(fn):
    run = centered(fn)
    def w(sl, c, rnd, i, n):
        im = run(sl, c, rnd, i, n)
        if sl.get("source"):
            d = ImageDraw.Draw(im); f = F(FM, 26); d.text((70, 1560), "Sumber: " + sl["source"], font=f, fill=GREY)
        return im
    return w

s_compare = _with_source(_compare); s_warn = _with_source(_warn); s_closing = _with_source(_closing)

def _roadmap(d, sl):
    f = F(ARC, 84); y = highlight_title(d, 62, 0, sl["title"], sl.get("hl"), f, W - 130) + 20
    if sl.get("sub"):
        fs, ls = fit(d, sl["sub"], FM, 44, W - 130, 120, 1.25); y = block(d, 64, y, ls, fs, th(1), 1.25) + 50
    x = 150; gap = 200; n = len(sl["nodes"])
    for k in range(n - 1):  # jalur putus-putus vertikal
        for t in range(int(y + 70 + k * gap), int(y + 70 + (k + 1) * gap), 26):
            d.ellipse((x - 6, t - 6, x + 6, t + 6), fill=th(2))
    for k, (lab, desc) in enumerate(sl["nodes"], 1):
        yy = y + 70 + (k - 1) * gap
        d.rounded_rectangle((x + 40, yy - 70, W - 60, yy + 70), radius=28, fill=(255, 255, 255) if T["k"] != "paper" else WHITE, outline=INK, width=4)
        d.ellipse((x - 66, yy - 66, x + 66, yy + 66), fill=YEL, outline=INK, width=6)
        d.text((x, yy + 2), str(k), font=F(ARC, 66), fill=INK, anchor="mm")
        d.text((x + 100, yy - 46), lab, font=F(FK, 48), fill=INK)
        d.text((x + 100, yy + 12), desc, font=F(FM, 36), fill=GREY)
        if k == 2 and sl.get("warn2"):
            fw = F(FK, 30); tw = d.textlength(sl["warn2"], font=fw)
            d.rounded_rectangle((W - 90 - tw - 30, yy - 54, W - 90, yy - 8), radius=12, fill=RED)
            d.text((W - 90 - tw - 15, yy - 50), sl["warn2"], font=fw, fill=WHITE)

def _quiz(d, sl):
    d.text((W / 2, 0), "?", font=F(ARC, 360), fill=YEL, anchor="ma", stroke_width=10, stroke_fill=INK)
    fk = F(FK, 52); tw = d.textlength(sl.get("tag", "TEBAK DULU!"), font=fk)
    d.rounded_rectangle((W / 2 - tw / 2 - 30, 470, W / 2 + tw / 2 + 30, 550), radius=40, fill=INK)
    d.text((W / 2, 510), sl.get("tag", "TEBAK DULU!"), font=fk, fill=YEL, anchor="mm")
    f, li = fit(d, sl["q"], ARC, 104, W - 140, 520, 1.1); y = block(d, 0, 600, li, f, th(1), 1.1, center=True) + 70
    bw = 400
    for k, (lab, col) in enumerate((("BENAR", GREEN), ("SALAH", RED)) if sl.get("buttons", True) else ()):
        x = 100 + k * (bw + 80) - 20
        d.rounded_rectangle((x + 10, y + 14, x + bw + 10, y + 184), radius=40, fill=INK)
        d.rounded_rectangle((x, y, x + bw, y + 170), radius=40, fill=col, outline=INK, width=6)
        d.text((x + bw / 2, y + 85), lab, font=F(ARC, 64), fill=WHITE, anchor="mm")
    y += 260 if sl.get("buttons", True) else 0
    fh, lh_ = fit(d, sl.get("hint", "Tulis tebakanmu, lalu geser"), FB, 46, W - 160, 200, 1.2); block(d, 0, y, lh_, fh, th(1), 1.2, center=True)

def _checklist(d, sl):
    f = F(ARC, 80); y = highlight_title(d, 62, 0, sl["title"], sl.get("hl"), f, W - 130) + 40
    for it in sl["items"]:
        ft, lt = fit(d, it, FB, 50, W - 270, 150, 1.2); h = max(len(lt) * int(ft.size * 1.2) + 56, 130)
        d.rounded_rectangle((60, y, W - 60, y + h), radius=24, fill=WHITE, outline=INK, width=5)
        d.rounded_rectangle((90, y + h / 2 - 38, 166, y + h / 2 + 38), radius=14, outline=INK, width=6)
        block(d, 200, y + 28, lt, ft, INK, 1.2); y += h + 26
    if sl.get("foot"):
        ff, lf = fit(d, sl["foot"], FK, 44, W - 160, 150, 1.2); block(d, 0, y + 20, lf, ff, th(1), 1.2, center=True)

s_roadmap = _with_source(_roadmap); s_quiz = _with_source(_quiz); s_checklist = _with_source(_checklist)

TYPES = {"roadmap": s_roadmap, "quiz": s_quiz, "checklist": s_checklist, "cover": s_cover, "step": s_step, "compare": s_compare, "warn": s_warn, "closing": s_closing}

def main(cp, out):
    c = json.load(open(cp)); rnd = random.Random(c.get("seed", 1)); os.makedirs(out, exist_ok=True)
    n = len(c["slides"]); ims = []
    for i, s in enumerate(c["slides"], 1):
        T["k"] = s.get("bg", "paper"); T["level"] = s.get("level"); T["levels"] = c.get("levels", 5)
        im = TYPES[s["type"]](s, c, rnd, i, n); im.save(os.path.join(out, f"slide_{i}.jpg"), quality=92); ims.append(im)
    tw = 270; th = int(tw * H / W); cols = 4; rows = math.ceil(n / cols)
    pv = Image.new("RGB", (cols * tw, rows * th), PAPER)
    for k, im in enumerate(ims): pv.paste(im.resize((tw, th)), ((k % cols) * tw, (k // cols) * th))
    pv.save(os.path.join(out, "preview.jpg"), quality=88); print("ok", n, "->", out)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
