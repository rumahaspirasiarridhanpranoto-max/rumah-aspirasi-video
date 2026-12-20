"""Gaya KAMUS (halaman kamus malam): latar navy tua bergaris tipis seperti halaman kamus, tab indeks huruf
di tepi kiri (seperti kamus cetak), entri kata besar serif (Gelasio), pemenggalan suku kata miring (Cardo),
kelas kata, definisi bernomor, kotak "BAHASA WARGA" bergaya stabilo kuning, ikon gambar sendiri.
Dibuat untuk seri "Kamus Warga 60 Detik" (dipakai pertama 29 Nov 2026, Part 1).

Pemakaian: python3 -I tools/kamus.py konten.json carousel/YYYY-MM-DD-slug
konten.json:
{
  "seed": 29, "series": "KAMUS WARGA 60 DETIK", "part": "PART 1",
  "slides": [
    {"type": "cover", "kicker": "...", "title": "Judul hook (maks 8 kata)", "words": ["interpelasi","angket","..."], "sub": "..."},
    {"type": "trio", "title": "...", "rows": [["1","kata","penjelasan singkat"], ...], "body": "...", "source": "..."},
    {"type": "entry", "letter": "I", "word": "interpelasi", "syll": "in·ter·pe·la·si", "cls": "n. hak DPRD",
       "defs": ["definisi resmi singkat"], "warga": "kalimat bahasa warga", "icon": "ask|search|mega|scale|coin|ticket|card", "source": "..."},
    {"type": "quiz", "title": "pertanyaan tebakan", "options": [["A","pilihan"],["B","..."],["C","..."]], "hint": "jawaban di slide berikutnya"},
    {"type": "compare", "title": "...", "wrong": "...", "right": "...", "body": "...", "source": "..."},
    {"type": "closing", "title": "pertanyaan", "items": ["..."], "cta": "..."}
  ]
}
Tambahan 6 Des 2026 (Part 2): ikon coin (tumpukan koin), ticket (karcis berlubang), card (kartu identitas/SIM),
dan tipe slide "quiz" (kartu pilihan A/B/C besar + petunjuk; jawabannya taruh di slide compare berikutnya).
Tambahan 20 Des 2026 (Part 3): "video": true di konten.json menghilangkan tulisan "geser" (untuk tools/slideshow.py);
ikon wallet (dompet + koin) & hourglass (jam pasir); tipe slide "equation" (persamaan visual MASUK − KELUAR = SISA).
Teks otomatis mengecil bila terlalu panjang. Area aman TikTok: konten di y 150-1560, x 80-960.
"""
import json, math, os, random, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
O = "/usr/share/fonts/truetype/google-fonts/ofl/"
GF = "/usr/share/fonts/truetype/google-fonts/"
def _find(name):
    for r, _, fs in os.walk(O):
        if name in fs: return os.path.join(r, name)
    return GF + "Poppins-Bold.ttf"
SERIF = _find("Gelasio[wght].ttf"); CARDO_I = _find("Cardo-Italic.ttf")
FIRA = _find("FiraSans-Regular.ttf"); FIRA_B = _find("FiraSans-Bold.ttf"); FIRA_K = _find("FiraSans-Black.ttf")
MONO = _find("AnonymousPro-Bold.ttf"); POP = GF + "Poppins-Bold.ttf"
NAVY, NAVY2, INKL = (10, 18, 48), (16, 28, 70), (226, 232, 248)
BLUE, LB, YEL, WHITE = (52, 78, 184), (83, 166, 245), (245, 238, 27), (255, 255, 255)
VIDEO = False  # True bila "video": true di konten.json (tanpa tulisan "geser")
RED, GREEN, MUTED = (236, 84, 84), (64, 200, 130), (150, 166, 210)

def F(p, s, var=None):
    f = ImageFont.truetype(p, s)
    if var:
        try: f.set_variation_by_name(var)
        except Exception: pass
    return f

def wrap(d, text, f, maxw):
    out, cur = [], ""
    for w in str(text).split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw: cur = t
        else:
            if cur: out.append(cur)
            cur = w
    return out + ([cur] if cur else [])

def fit(d, text, path, size, maxw, maxh, gap=1.25, var=None, minsize=28):
    while size > minsize:
        f = F(path, size, var); ls = wrap(d, text, f, maxw)
        if len(ls) * size * gap <= maxh and all(d.textlength(l, font=f) <= maxw for l in ls): return f, ls
        size -= 2
    f = F(path, minsize, var); return f, wrap(d, text, f, maxw)

def block(d, x, y, ls, f, fill, gap=1.25):
    for l in ls: d.text((x, y), l, font=f, fill=fill); y += int(f.size * gap)
    return y

def page(rnd):
    im = Image.new("RGB", (W, H), NAVY)
    g = Image.new("RGB", (W, H)); gd = ImageDraw.Draw(g)
    for y in range(H):  # gradasi vertikal halus
        t = y / H; gd.line([(0, y), (W, y)], fill=tuple(int(NAVY[i] * (1 - t) + NAVY2[i] * t) for i in range(3)))
    im = g
    d = ImageDraw.Draw(im)
    for y in range(300, H - 260, 64): d.line([(150, y), (W - 60, y)], fill=(26, 40, 88), width=1)  # garis halaman
    d.line([(132, 0), (132, H)], fill=(120, 40, 60), width=2)  # garis margin merah
    n = Image.effect_noise((W, H), 30).convert("RGB")
    return Image.blend(im, n, .035)

def badge(d):
    f = F(POP, 32); s = "Rumah Aspirasi · Arridhan Pranoto"
    w = d.textlength(s, font=f); x = (W - w) / 2
    d.rounded_rectangle((x - 28, 70, x + w + 28, 136), radius=33, fill=BLUE, outline=LB, width=3)
    d.text((x, 79), s, font=f, fill=WHITE)

def head(d, series, part, i, n):
    f = F(MONO, 30)
    d.text((160, 176), series, font=f, fill=YEL)
    s = f"{part}  ·  {i:02d}/{n:02d}"; d.text((W - 70 - d.textlength(s, font=f), 176), s, font=f, fill=MUTED)
    d.line([(160, 222), (W - 70, 222)], fill=(60, 80, 140), width=2)

def foot(d, i, n):
    f = F(FIRA_B, 30)
    if i < n and not VIDEO: d.text((160, 1590), "geser  →", font=f, fill=LB)
    s = "DARI WARGA KE KEBIJAKAN"; d.text((W - 70 - d.textlength(s, font=f), 1590), s, font=f, fill=MUTED)

def tab(d, letter, yc):
    d.rounded_rectangle((-30, yc - 90, 110, yc + 90), radius=26, fill=YEL)
    f = F(SERIF, 110, "Bold"); w = d.textlength(letter, font=f)
    d.text((40 - w / 2, yc - 78), letter, font=f, fill=NAVY)

def stabilo(d, x0, y0, x1, y1, rnd):
    pts = [(x0 + rnd.randint(-6, 6), y0 + rnd.randint(-4, 4)), (x1 + rnd.randint(-6, 6), y0 + rnd.randint(-4, 4)),
           (x1 + rnd.randint(-6, 6), y1 + rnd.randint(-4, 4)), (x0 + rnd.randint(-6, 6), y1 + rnd.randint(-4, 4))]
    d.polygon(pts, fill=YEL)

# ---------- ikon ----------
def icon(d, kind, cx, cy, s):
    c = LB; w = max(6, int(s * .07))
    if kind == "ask":   # gelembung bicara + tanda tanya
        d.rounded_rectangle((cx - s, cy - s * .75, cx + s, cy + s * .55), radius=int(s * .35), outline=c, width=w)
        d.polygon([(cx - s * .45, cy + s * .5), (cx - s * .1, cy + s * .5), (cx - s * .6, cy + s * .95)], fill=c)
        f = F(SERIF, int(s * 1.1), "Bold"); d.text((cx - d.textlength("?", font=f) / 2, cy - s * .8), "?", font=f, fill=YEL)
    elif kind == "search":  # kaca pembesar di atas dokumen
        d.rectangle((cx - s * .9, cy - s * .9, cx + s * .4, cy + s * .8), outline=MUTED, width=w // 2)
        for k in range(5): d.line([(cx - s * .7, cy - s * .6 + k * s * .28), (cx + s * .2, cy - s * .6 + k * s * .28)], fill=MUTED, width=4)
        r = s * .5; x, y = cx + s * .2, cy
        d.ellipse((x - r, y - r, x + r, y + r), outline=YEL, width=w)
        d.line([(x + r * .7, y + r * .7), (x + r * 1.6, y + r * 1.6)], fill=YEL, width=w + 6)
    elif kind == "mega":  # palu sidang + papan
        d.rounded_rectangle((cx - s * .9, cy + s * .55, cx + s * .5, cy + s * .8), radius=8, fill=MUTED)
        d.polygon([(cx - s * .7, cy - s * .55), (cx - s * .1, cy - s * 1.05), (cx + s * .15, cy - s * .75), (cx - s * .45, cy - s * .25)], fill=YEL)
        d.line([(cx - s * .25, cy - s * .55), (cx + s * .8, cy + s * .4)], fill=YEL, width=w + 4)
    elif kind == "scale":  # timbangan
        d.line([(cx, cy - s * .9), (cx, cy + s * .7)], fill=c, width=w)
        d.line([(cx - s, cy - s * .6), (cx + s, cy - s * .6)], fill=c, width=w)
        d.rectangle((cx - s * .45, cy + s * .7, cx + s * .45, cy + s * .82), fill=c)
        for sx in (-1, 1):
            x = cx + sx * s * .85
            d.line([(x, cy - s * .6), (x - s * .3, cy + s * .05)], fill=MUTED, width=3)
            d.line([(x, cy - s * .6), (x + s * .3, cy + s * .05)], fill=MUTED, width=3)
            d.chord((x - s * .35, cy - s * .2, x + s * .35, cy + s * .3), 0, 180, fill=YEL)

    elif kind == "coin":  # tumpukan koin
        for k in range(4):
            y = cy + s * .6 - k * s * .32
            d.ellipse((cx - s * .8, y - s * .22, cx + s * .8, y + s * .22), fill=YEL if k % 2 == 0 else (220, 210, 20), outline=NAVY, width=3)
        f = F(FIRA_K, int(s * .5)); t = "Rp"; d.text((cx - d.textlength(t, font=f) / 2, cy - s * .55 - s * .3), t, font=f, fill=NAVY)
    elif kind == "ticket":  # karcis berlubang
        d.rounded_rectangle((cx - s, cy - s * .55, cx + s, cy + s * .55), radius=int(s * .12), fill=YEL)
        for sx in (-1, 1): d.ellipse((cx + sx * s - s * .18, cy - s * .18, cx + sx * s + s * .18, cy + s * .18), fill=NAVY)
        for k in range(6): d.ellipse((cx + s * .35 - 5, cy - s * .45 + k * s * .18 - 5, cx + s * .35 + 5, cy - s * .45 + k * s * .18 + 5), fill=NAVY)
        f = F(MONO, int(s * .3)); d.text((cx - s * .75, cy - s * .2), "KARCIS", font=f, fill=NAVY)
    elif kind == "card":  # kartu identitas/SIM
        d.rounded_rectangle((cx - s, cy - s * .62, cx + s, cy + s * .62), radius=int(s * .14), fill=(22, 36, 86), outline=c, width=w)
        d.rounded_rectangle((cx - s * .8, cy - s * .35, cx - s * .25, cy + s * .35), radius=10, fill=MUTED)
        d.ellipse((cx - s * .65, cy - s * .28, cx - s * .4, cy - s * .03), fill=NAVY)
        for k in range(3): d.line([(cx - s * .1, cy - s * .25 + k * s * .25), (cx + s * .8, cy - s * .25 + k * s * .25)], fill=YEL if k == 0 else INKL, width=w)

    elif kind == "wallet":  # dompet terbuka + koin keluar (20 Des 2026)
        d.rounded_rectangle((cx - s, cy - s * .55, cx + s * .9, cy + s * .75), radius=int(s * .18), fill=(22, 36, 86), outline=c, width=w)
        d.rounded_rectangle((cx + s * .35, cy - s * .05, cx + s * 1.05, cy + s * .35), radius=int(s * .1), fill=c)
        d.ellipse((cx + s * .55, cy + s * .05, cx + s * .75, cy + s * .25), fill=NAVY)
        for k, (dx, dy) in enumerate([(-.45, -1.0), (.05, -1.25), (-.05, -.8)]):
            x, y = cx + dx * s, cy + dy * s; r = s * .26
            d.ellipse((x - r, y - r, x + r, y + r), fill=YEL, outline=NAVY, width=3)
    elif kind == "hourglass":  # jam pasir (anggaran tertunda)
        d.rectangle((cx - s * .7, cy - s, cx + s * .7, cy - s * .85), fill=c); d.rectangle((cx - s * .7, cy + s * .85, cx + s * .7, cy + s), fill=c)
        d.polygon([(cx - s * .55, cy - s * .85), (cx + s * .55, cy - s * .85), (cx, cy)], outline=INKL, width=w // 2)
        d.polygon([(cx - s * .55, cy + s * .85), (cx + s * .55, cy + s * .85), (cx, cy)], outline=INKL, width=w // 2)
        d.polygon([(cx - s * .3, cy - s * .55), (cx + s * .3, cy - s * .55), (cx, cy - s * .1)], fill=YEL)
        d.polygon([(cx - s * .5, cy + s * .82), (cx + s * .5, cy + s * .82), (cx, cy + s * .45)], fill=YEL)

def stopwatch(d, cx, cy, r):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=YEL, width=14)
    d.rectangle((cx - r * .14, cy - r * 1.32, cx + r * .14, cy - r * 1.08), fill=YEL)
    d.arc((cx - r + 26, cy - r + 26, cx + r - 26, cy + r - 26), -90, 200, fill=LB, width=22)
    d.line([(cx, cy), (cx + r * .45, cy - r * .45)], fill=WHITE, width=10)
    d.ellipse((cx - 14, cy - 14, cx + 14, cy + 14), fill=WHITE)
    f = F(FIRA_K, int(r * .42)); s = "60"
    d.text((cx - d.textlength(s, font=f) / 2, cy + r * .12), s, font=f, fill=WHITE)

def src(d, s):
    if not s: return
    f = F(FIRA, 28); ls = wrap(d, s, f, 800)
    y = 1540 - len(ls) * 36
    block(d, 160, y, ls, f, MUTED, 1.28)

# ---------- slide ----------
def s_cover(sl, cfg, rnd, i, n):
    im = page(rnd); d = ImageDraw.Draw(im); badge(d)
    f = F(MONO, 34); d.text((160, 200), f"{cfg['series']}  ·  {cfg['part']}", font=f, fill=YEL)
    stopwatch(d, 820, 420, 120)
    f = F(FIRA_B, 40); block(d, 160, 290, wrap(d, sl.get("kicker", ""), f, 520), f, LB, 1.2)
    ft, ls = fit(d, sl["title"], SERIF, 132, 820, 460 if len(sl.get("words", [])) > 2 else 560, 1.08, "Bold")
    y = block(d, 160, 600, ls, ft, WHITE, 1.08) + 30
    # kartu kata bertumpuk
    for k, wd in enumerate(sl.get("words", [])):
        yy = y + k * 128; xx = 160 + k * 30
        fw = F(SERIF, 58, "Bold"); cw = max(560, d.textlength(wd, font=fw) + 150)
        d.rounded_rectangle((xx, yy, xx + cw, yy + 104), radius=18, fill=(22, 36, 86), outline=LB, width=2)
        d.text((xx + 34, yy + 16), wd, font=fw, fill=YEL if k == 0 else INKL)
        fc = F(CARDO_I, 40); t = "n."; d.text((xx + cw - 40 - d.textlength(t, font=fc), yy + 30), t, font=fc, fill=MUTED)
    if sl.get("sub"):
        fs, ls = fit(d, sl["sub"], FIRA, 40, 800, 140, 1.25)
        block(d, 160, max(y + len(sl.get("words", [])) * 128 + 30, 1380), ls, fs, INKL)
    foot(d, i, n); return im

def s_trio(sl, cfg, rnd, i, n):
    im = page(rnd); d = ImageDraw.Draw(im); badge(d); head(d, cfg["series"], cfg["part"], i, n)
    ft, ls = fit(d, sl["title"], SERIF, 100, 800, 330, 1.1, "Bold")
    y = block(d, 160, 290, ls, ft, WHITE, 1.1) + 70
    for num, wd, ex in sl["rows"]:
        d.ellipse((160, y, 260, y + 100), fill=YEL)
        fn = F(FIRA_K, 60); d.text((210 - d.textlength(num, font=fn) / 2, y + 12), num, font=fn, fill=NAVY)
        fw, lw = fit(d, wd, SERIF, 76, 660, 100, 1.0, "Bold")
        d.text((290, y - 2), lw[0], font=fw, fill=WHITE)
        fe, le = fit(d, ex, FIRA, 46, 660, 120, 1.22)
        yy = block(d, 290, y + 96, le, fe, LB, 1.22)
        y = max(yy, y + 170) + 50
    if sl.get("body"):
        y += 20; fb, lb = fit(d, sl["body"], FIRA_B, 46, 760, 1440 - y, 1.25)
        stabilo(d, 150, y - 6, 960, y + len(lb) * int(fb.size * 1.25) + 14, rnd)
        block(d, 172, y + 4, lb, fb, NAVY, 1.25)
    src(d, sl.get("source")); foot(d, i, n); return im

def s_entry(sl, cfg, rnd, i, n):
    im = page(rnd); d = ImageDraw.Draw(im); badge(d); head(d, cfg["series"], cfg["part"], i, n)
    tab(d, sl.get("letter", sl["word"][0].upper()), 420)
    fw, lw = fit(d, sl["word"], SERIF, 150, 790, 360, 1.0, "Bold", 70)
    y = block(d, 160, 270, lw, fw, WHITE, 1.02) + 4
    fs = F(CARDO_I, 50); d.text((160, y), sl.get("syll", ""), font=fs, fill=LB)
    fc = F(CARDO_I, 44); s = sl.get("cls", "")
    d.text((W - 90 - d.textlength(s, font=fc), y + 6), s, font=fc, fill=MUTED)
    y += 90; d.line([(160, y), (W - 70, y)], fill=(80, 100, 160), width=2); y += 34
    for k, df in enumerate(sl["defs"]):
        fn = F(FIRA_K, 44); d.text((160, y), f"{k + 1}", font=fn, fill=YEL)
        fd, ld = fit(d, df, FIRA, 48, 730, 420, 1.3)
        y = block(d, 220, y, ld, fd, INKL, 1.3) + 26
    if sl.get("warga"):
        y += 10; fl = F(MONO, 30); d.text((160, y), "BAHASA WARGA:", font=fl, fill=YEL); y += 50
        fq, lq = fit(d, "“" + sl["warga"] + "”", SERIF, 56, 760, 1440 - y - 40, 1.22, "Bold", 34)
        h = len(lq) * int(fq.size * 1.22)
        stabilo(d, 150, y - 8, 950, y + h + 18, rnd)
        block(d, 176, y + 2, lq, fq, NAVY, 1.22); y += h + 30
    if y < 1290:  # ikon besar mengisi ruang kosong bawah
        icon(d, sl.get("icon", "ask"), 560, (y + 1460) // 2, min(130, (1460 - y) // 2 - 30))
    src(d, sl.get("source")); foot(d, i, n); return im

def s_compare(sl, cfg, rnd, i, n):
    im = page(rnd); d = ImageDraw.Draw(im); badge(d); head(d, cfg["series"], cfg["part"], i, n)
    ft, ls = fit(d, sl["title"], SERIF, 84, 800, 300, 1.1, "Bold")
    y = block(d, 160, 260, ls, ft, WHITE, 1.1) + 40
    for lab, txt, col, mark in [("KURANG TEPAT", sl["wrong"], RED, "x"), ("LEBIH TEPAT", sl["right"], GREEN, "v")]:
        fl = F(MONO, 34); d.text((230, y + 6), lab, font=fl, fill=col)
        if mark == "x":
            d.line([(160, y + 8), (200, y + 48)], fill=col, width=9); d.line([(200, y + 8), (160, y + 48)], fill=col, width=9)
        else:
            d.line([(158, y + 30), (176, y + 48), (204, y + 6)], fill=col, width=9)
        y += 64
        fx, lx = fit(d, txt, FIRA_B if mark == "v" else FIRA, 50, 760, 340, 1.28)
        h = len(lx) * int(fx.size * 1.28)
        d.rounded_rectangle((150, y - 14, 960, y + h + 18), radius=20, outline=col, width=4, fill=(18, 30, 74))
        yy = block(d, 180, y, lx, fx, INKL, 1.28)
        if mark == "x":
            for k in range(len(lx)):
                yl = y + k * int(fx.size * 1.28) + fx.size * .62
                d.line([(180, yl), (180 + d.textlength(lx[k], font=fx), yl)], fill=(236, 84, 84), width=3)
        y = yy + 60
    if sl.get("body"):
        fb, lb = fit(d, sl["body"], FIRA, 38, 800, 1440 - y, 1.28)
        block(d, 160, y, lb, fb, LB, 1.28)
    src(d, sl.get("source")); foot(d, i, n); return im

def s_closing(sl, cfg, rnd, i, n):
    im = page(rnd); d = ImageDraw.Draw(im); badge(d); head(d, cfg["series"], cfg["part"], i, n)
    icon(d, "ask", 820, 360, 90)
    ft, ls = fit(d, sl["title"], SERIF, 96, 560, 420, 1.1, "Bold")
    y = block(d, 160, 270, ls, ft, WHITE, 1.1) + 60
    y = max(y, 560)
    for it in sl.get("items", []):
        fi, li = fit(d, it, FIRA_B, 44, 700, 200, 1.25)
        d.rounded_rectangle((160, y + 6, 190, y + 36), radius=6, outline=YEL, width=4)
        y = block(d, 220, y, li, fi, INKL, 1.25) + 28
    if sl.get("cta"):
        y += 20; fc, lc = fit(d, sl["cta"], SERIF, 54, 760, 260, 1.2, "Bold")
        h = len(lc) * int(fc.size * 1.2)
        stabilo(d, 150, y - 8, 950, y + h + 18, rnd); block(d, 176, y + 2, lc, fc, NAVY, 1.2)
    foot(d, i, n); return im

def s_quiz(sl, cfg, rnd, i, n):
    im = page(rnd); d = ImageDraw.Draw(im); badge(d); head(d, cfg["series"], cfg["part"], i, n)
    fl = F(MONO, 40); d.text((160, 270), "TEBAK DULU!", font=fl, fill=YEL)
    ft, ls = fit(d, sl["title"], SERIF, 100, 800, 420, 1.1, "Bold")
    y = block(d, 160, 340, ls, ft, WHITE, 1.1) + 60
    for lab, txt in sl["options"]:
        d.rounded_rectangle((150, y, 960, y + 190), radius=26, fill=(22, 36, 86), outline=LB, width=3)
        d.ellipse((185, y + 40, 295, y + 150), fill=YEL)
        fn = F(FIRA_K, 66); d.text((240 - d.textlength(lab, font=fn) / 2, y + 50), lab, font=fn, fill=NAVY)
        fx, lx = fit(d, txt, SERIF, 64, 610, 160, 1.15, "Bold")
        hh = len(lx) * int(fx.size * 1.15)
        block(d, 330, y + 95 - hh // 2, lx, fx, WHITE, 1.15)
        y += 225
    if sl.get("hint"):
        fh, lh = fit(d, sl["hint"], FIRA_B, 44, 760, 200, 1.25)
        h = len(lh) * int(fh.size * 1.25)
        stabilo(d, 150, y + 10, 950, y + h + 36, rnd); block(d, 176, y + 20, lh, fh, NAVY, 1.25)
    foot(d, i, n); return im

def s_equation(sl, cfg, rnd, i, n):
    """Tipe baru 20 Des 2026: persamaan visual bertumpuk, mis. MASUK − KELUAR = SISA.
    {"type": "equation", "title": "...", "terms": [["+", "Uang masuk", "Rp10 juta"], ["−", "Uang keluar", "Rp9 juta"], ["=", "SISA", "Rp1 juta"]],
     "body": "...", "source": "..."}  (baris terakhir disorot kuning)"""
    im = page(rnd); d = ImageDraw.Draw(im); badge(d); head(d, cfg["series"], cfg["part"], i, n)
    ft, ls = fit(d, sl["title"], SERIF, 92, 800, 300, 1.1, "Bold")
    y = block(d, 160, 270, ls, ft, WHITE, 1.1) + 60
    terms = sl["terms"]
    for k, (op, lab, val) in enumerate(terms):
        last = k == len(terms) - 1
        if last:
            d.line([(160, y - 22), (960, y - 22)], fill=YEL, width=6)
        fo = F(FIRA_K, 90); d.text((160, y + 8), op, font=fo, fill=YEL if last else LB)
        box = (250, y, 960, y + 180)
        d.rounded_rectangle(box, radius=24, fill=YEL if last else (22, 36, 86), outline=None if last else LB, width=3)
        fl = F(MONO, 36); d.text((290, y + 26), lab.upper(), font=fl, fill=NAVY if last else MUTED)
        fv, lv = fit(d, val, SERIF, 76, 620, 90, 1.0, "Bold")
        d.text((290, y + 78), lv[0], font=fv, fill=NAVY if last else WHITE)
        y += 180 + (60 if k == len(terms) - 2 else 36)
    if sl.get("body"):
        y += 10; fb, lb = fit(d, sl["body"], FIRA, 44, 800, 1480 - y, 1.28)
        block(d, 160, y, lb, fb, INKL, 1.28)
    src(d, sl.get("source")); foot(d, i, n); return im

TYPES = {"equation": s_equation, "quiz": s_quiz, "cover": s_cover, "trio": s_trio, "entry": s_entry, "compare": s_compare, "closing": s_closing}

def main(cfgp, out):
    global VIDEO
    cfg = json.load(open(cfgp)); VIDEO = bool(cfg.get("video")); rnd = random.Random(cfg.get("seed", 1)); os.makedirs(out, exist_ok=True)
    sl = cfg["slides"]; n = len(sl); ims = []
    for i, s in enumerate(sl, 1):
        im = TYPES[s["type"]](s, cfg, rnd, i, n); p = os.path.join(out, f"slide_{i}.jpg")
        im.save(p, quality=92); ims.append(im)
    tw = 270; th = int(tw * H / W); cols = 4; rows = math.ceil(n / cols)
    pv = Image.new("RGB", (cols * tw, rows * th), (0, 0, 0))
    for k, im in enumerate(ims): pv.paste(im.resize((tw, th)), ((k % cols) * tw, (k // cols) * th))
    pv.save(os.path.join(out, "preview.jpg"), quality=88); print("ok", n, "slide ->", out)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
