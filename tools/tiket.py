"""Gaya BOARDING PASS (baru, 9 Des 2026): tiap slide adalah tiket/boarding pass raksasa di atas latar
"bandara malam" (navy, grid peta, jalur terbang putus-putus). Kartu krem dengan sobekan (perforasi + takik),
pita judul warna aksen, ikon pesawat digambar sendiri (tanpa logo maskapai), kolom PENUMPANG/TANGGAL/KURSI,
stub bawah berisi barcode + sumber + nomor slide, cap miring "PALSU?". Cocok untuk Waspada Penipuan
(tiket/promo/belanja), info perjalanan mudik, atau konten "tiket" apa pun.

Pemakaian: python3 -I tools/tiket.py konten.json carousel/YYYY-MM-DD-slug
konten.json:
{
  "seed": 9, "series": "WASPADA PENIPUAN #2", "accent": "red|blue|green|orange",
  "slides": [
    {"type": "cover", "route": ["KNO", "CGK"], "fields": [["PENUMPANG","KAMU"],["TANGGAL","NATARU"],["KURSI","??"]],
     "price": "Rp299.000", "price_note": "harga normal ± Rp1,5 juta", "stamp": "PALSU?", "title": "...", "sub": "..."},
    {"type": "fact", "label": "...", "title": "...", "quote": "...", "who": "...", "points": ["..."], "source": "..."},
    {"type": "quiz", "label": "TEBAK DULU", "title": "...", "options": ["A. ...", "B. ...", "C. ..."], "body": "..."},
    {"type": "list", "label": "...", "title": "...", "items": [["judul", "isi"], ...], "tone": "bad|good", "source": "..."},
    {"type": "versus", "label": "...", "title": "...", "bad": ["..."], "good": ["..."], "source": "..."},
    {"type": "closing", "label": "JAWABAN", "answer": "...", "title": "...", "options": ["A..."], "cta": "..."}
  ]
}
Opsi tambahan (29 Des 2026): "video": true (stub tanpa teks "Geser", untuk slideshow bermusik),
"kicker": teks kecil di pita kepala (bawaan "BOARDING PASS · WARGA CERDAS"), "icon": "cross" (palang kesehatan
menggantikan pesawat, mis. tiket pindah faskes), slide versus boleh "heads": ["KURANG TEPAT", "LEBIH TEPAT"].
Setiap slide wajib dicek dengan Read (preview.jpg): teks tidak terpotong/menumpuk.
"""
import json, math, os, random, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
GF = "/usr/share/fonts/truetype/google-fonts/"
ANTON = GF + "ofl/anton/Anton-Regular.ttf"
ARCH = GF + "ofl/archivoblack/ArchivoBlack-Regular.ttf"
POP = GF + "Poppins-Bold.ttf"
POPR = GF + "Poppins-Medium.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
CARD, INK, MUTE = (250, 246, 236), (22, 24, 36), (110, 110, 124)
NIGHT = (9, 16, 42)
BLUE, LB, YEL, WHITE = (52, 78, 184), (83, 166, 245), (245, 238, 27), (255, 255, 255)
RED, GREEN = (204, 32, 52), (22, 128, 78)
ACC = {"red": RED, "blue": BLUE, "green": GREEN, "orange": (226, 112, 20)}
CX0, CY0, CX1, CY1 = 54, 190, 1026, 1790   # kartu
STUB = 300                                  # tinggi stub bawah


def F(path, size):
    try: return ImageFont.truetype(path, size)
    except OSError: return ImageFont.truetype(GF + "Poppins-Bold.ttf", size)


def wrap(d, text, f, maxw):
    out, cur = [], ""
    for w in str(text).split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw: cur = t
        else:
            if cur: out.append(cur)
            cur = w
    return out + ([cur] if cur else [])


def block(d, x, y, text, f, fill, maxw, gap=1.32):
    for ln in wrap(d, text, f, maxw):
        d.text((x, y), ln, font=f, fill=fill); y += int(f.size * gap)
    return y


def anton_fit(d, text, maxw, start, minsize=64, maxlines=3):
    for s in range(start, minsize - 1, -4):
        f = F(ANTON, s); li = wrap(d, text, f, maxw)
        if len(li) <= maxlines and all(d.textlength(l, font=f) <= maxw for l in li): return f
    return F(ANTON, minsize)


def plane(d, cx, cy, s, fill, ang=0):
    """Ikon pesawat sederhana (gambar sendiri), menghadap kanan."""
    pts = [(-1.0, -.08), (.55, -.08), (.95, 0), (.55, .08), (-1.0, .08)]          # badan
    wing = [(.15, -.08), (-.25, -.62), (-.40, -.62), (-.18, -.08), (-.18, .08), (-.40, .62), (-.25, .62), (.15, .08)]
    tail = [(-.80, -.08), (-.95, -.32), (-1.05, -.32), (-.98, -.08), (-.98, .08), (-1.05, .32), (-.95, .32), (-.80, .08)]
    ca, sa = math.cos(ang), math.sin(ang)
    for poly in (pts, wing, tail):
        d.polygon([(cx + s * (x * ca - y * sa), cy + s * (x * sa + y * ca)) for x, y in poly], fill=fill)


def background(rnd):
    im = Image.new("RGB", (W, H), NIGHT)
    g = Image.new("RGB", (W, H)); gd = ImageDraw.Draw(g)
    for y in range(H):   # gradasi
        t = y / H
        gd.line([(0, y), (W, y)], fill=(int(9 + 14 * t), int(16 + 22 * t), int(42 + 40 * t)))
    im = g
    d = ImageDraw.Draw(im)
    for x in range(0, W, 90): d.line([(x, 0), (x, H)], fill=(24, 36, 76), width=1)
    for y in range(0, H, 90): d.line([(0, y), (W, y)], fill=(24, 36, 76), width=1)
    for _ in range(70):
        x, y = rnd.randrange(W), rnd.randrange(H); r = rnd.choice((1, 1, 2))
        d.ellipse((x - r, y - r, x + r, y + r), fill=(150, 170, 230))
    # jalur terbang putus-putus
    a0 = rnd.uniform(-.4, .4)
    pts = [(t * W, H * (.93 - .08 * math.sin(math.pi * t + a0))) for t in [i / 60 for i in range(61)]]
    for i in range(0, 60, 2): d.line([pts[i], pts[i + 1]], fill=(83, 166, 245), width=4)
    plane(d, W - 120, pts[-8][1] - 4, 40, LB, -.25)
    return im


def icon(d, cx, cy, s, fill):
    """Ikon kepala tiket: pesawat (bawaan) atau palang kesehatan ("icon": "cross")."""
    if CFG.get("icon") == "cross":
        a, b = s * .78, s * .26
        d.rounded_rectangle((cx - b, cy - a, cx + b, cy + a), radius=int(b * .5), fill=fill)
        d.rounded_rectangle((cx - a, cy - b, cx + a, cy + b), radius=int(b * .5), fill=fill)
    else:
        plane(d, cx, cy, s, fill)


def badge(d):
    f = F(POP, 32); s = "Rumah Aspirasi · Arridhan Pranoto"
    w = d.textlength(s, font=f); x = (W - w) / 2 - 30
    d.rounded_rectangle((x, 64, x + w + 60, 132), radius=34, fill=BLUE, outline=LB, width=3)
    d.text((x + 30, 74), s, font=f, fill=WHITE)


def card(im, acc, label, idx, n, source, rnd, last=False):
    """Gambar kartu boarding pass + stub. Mengembalikan (draw, y_awal_isi)."""
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
    sd.rounded_rectangle((CX0 + 10, CY0 + 22, CX1 + 10, CY1 + 22), radius=36, fill=(0, 0, 0, 160))
    sh = sh.filter(ImageFilter.GaussianBlur(18))
    base = im.convert("RGBA"); base.alpha_composite(sh); im.paste(base.convert("RGB"))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((CX0, CY0, CX1, CY1), radius=36, fill=CARD)
    # pita kepala
    d.rounded_rectangle((CX0, CY0, CX1, CY0 + 120), radius=36, fill=acc)
    d.rectangle((CX0, CY0 + 60, CX1, CY0 + 120), fill=acc)
    icon(d, CX0 + 70, CY0 + 60, 34, WHITE)
    f = F(ARCH, 32); d.text((CX0 + 120, CY0 + 20), label.upper(), font=f, fill=WHITE)
    f2 = F(MONO, 24); d.text((CX0 + 122, CY0 + 70), CFG.get("kicker", "BOARDING PASS · WARGA CERDAS"), font=f2, fill=(255, 255, 255))
    s = f"{idx}/{n}"; fs = F(ANTON, 64)
    d.text((CX1 - 40 - d.textlength(s, font=fs), CY0 + 18), s, font=fs, fill=YEL)
    # perforasi + takik
    py = CY1 - STUB
    for x in range(CX0 + 50, CX1 - 40, 26): d.ellipse((x, py - 4, x + 9, py + 5), fill=(200, 196, 184))
    t = py / H; notch = (int(9 + 14 * t), int(16 + 22 * t), int(42 + 40 * t))
    for cx in (CX0, CX1): d.ellipse((cx - 34, py - 34, cx + 34, py + 34), fill=notch)
    # stub: barcode + sumber
    bx, by = CX0 + 50, py + 40
    x = bx
    while x < bx + 300:
        w = rnd.choice((3, 3, 5, 7, 9)); d.rectangle((x, by, x + w, by + 120), fill=INK); x += w + rnd.choice((3, 4, 6))
    d.text((bx, by + 132), "RA-%04d-%02d" % (rnd.randrange(10000), idx), font=F(MONO, 24), fill=MUTE)
    if source:
        fsrc = F(POPR, 26)
        tx = bx + 340
        d.text((tx, by - 4), "SUMBER", font=F(MONO, 24), fill=acc)
        block(d, tx, by + 30, source, fsrc, INK, CX1 - 50 - tx, 1.28)
    else:
        d.text((bx + 340, by + 30), "Follow untuk seri berikutnya" if last else ("Simak sampai akhir" if CFG.get("video") else "Geser untuk lanjut  >>"), font=F(POP, 34), fill=INK)
    return d, CY0 + 160


def stamp_img(text, size, color, ang):
    f = F(ANTON, size)
    tmp = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    w = int(tmp.textlength(text, font=f)) + 80; h = int(size * 1.45)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((6, 6, w - 6, h - 6), radius=18, outline=color + (235,), width=10)
    d.text((40, h * .05), text, font=f, fill=color + (235,))
    rnd = random.Random(size); px = im.load()
    for _ in range(w * h // 22):
        x, y = rnd.randrange(w), rnd.randrange(h)
        r, g, b, a = px[x, y]
        if a: px[x, y] = (r, g, b, int(a * .3))
    return im.rotate(ang, expand=True, resample=Image.BICUBIC)


def paste_stamp(im, st, x, y):
    base = im.convert("RGBA"); base.alpha_composite(st, (int(x), int(y))); im.paste(base.convert("RGB"))


def title(d, text, y, acc=None, start=104, maxlines=3, minsize=60):
    f = anton_fit(d, text, CX1 - CX0 - 110, start, minsize, maxlines)
    for ln in wrap(d, text, f, CX1 - CX0 - 110):
        d.text((CX0 + 55, y), ln.upper(), font=f, fill=acc or INK); y += int(f.size * 1.12)
    return y


def lbl(d, x, y, text, col):
    d.text((x, y), text.upper(), font=F(MONO, 26), fill=col)


# ---------------- tipe slide ----------------
def s_cover(im, s, acc, i, n, rnd):
    d, y = card(im, acc, s.get("label", SERIES), i, n, s.get("source"), rnd)
    a, b = s.get("route", ["KNO", "CGK"])
    fr = F(ANTON, 170)
    d.text((CX0 + 55, y - 10), a, font=fr, fill=INK)
    wb = d.textlength(b, font=fr); d.text((CX1 - 55 - wb, y - 10), b, font=fr, fill=INK)
    xa = CX0 + 55 + d.textlength(a, font=fr) + 30; xb = CX1 - 55 - wb - 30
    for x in range(int(xa), int(xb) - 60, 22): d.line([(x, y + 120), (x + 10, y + 120)], fill=acc, width=5)
    icon(d, xb - 40, y + 120, 44, acc)
    y += 230
    fx = CX0 + 55; colw = (CX1 - CX0 - 110) / 3
    for k, (lab, val) in enumerate(s.get("fields", [])):
        x = fx + k * colw
        lbl(d, x, y, lab, MUTE); d.text((x, y + 34), val, font=F(ARCH, 44), fill=INK)
    y += 120
    d.line([(CX0 + 55, y), (CX1 - 55, y)], fill=(210, 204, 190), width=3); y += 34
    stamp_y = y - 20
    if s.get("price"):
        fp = F(ANTON, 120); p = s["price"]
        d.text((CX0 + 55, y), p, font=fp, fill=acc)
        y += 160
        if s.get("price_note"):
            y = block(d, CX0 + 58, y, s["price_note"], F(POP, 34), MUTE, 440) + 10
    if not s.get("price") and CFG.get("video"):
        # tanpa harga: judul lebih besar, cap di bawah teks (tidak menimpa judul)
        y = title(d, s["title"], y + 30, INK, 128, 3, 84)
        if s.get("sub"): y = block(d, CX0 + 55, y + 24, s["sub"], F(POP, 44), (60, 60, 76), CX1 - CX0 - 110)
        if s.get("stamp"):
            st = stamp_img(s["stamp"], 110, RED, 8)
            if y + 30 + st.height < CY1 - STUB - 10:   # hanya bila muat, tidak menimpa teks
                paste_stamp(im, st, CX1 - st.width - 60, y + 30)
        return
    y = title(d, s["title"], y + 30, INK, 112, 2)
    if s.get("sub"): block(d, CX0 + 55, y + 34, s["sub"], F(POP, 42), (60, 60, 76), CX1 - CX0 - 110)
    if s.get("stamp"):
        st = stamp_img(s["stamp"], 104, RED, 12)
        paste_stamp(im, st, CX1 - st.width - 24, stamp_y + 10)


def s_fact(im, s, acc, i, n, rnd):
    d, y = card(im, acc, s.get("label", ""), i, n, s.get("source"), rnd)
    y = title(d, s["title"], y, INK, 100, 3)
    y += 24
    if s.get("quote"):
        fq = F(POP, 48 if CFG.get("video") else 44); lines = wrap(d, "“" + s["quote"] + "”", fq, CX1 - CX0 - 170)
        fw = F(POPR, 30); wl = wrap(d, s.get("who", ""), fw, CX1 - CX0 - 170) if s.get("who") else []
        hq = len(lines) * int(fq.size * 1.3) + 40 + len(wl) * 40 + (10 if wl else 0)
        d.rounded_rectangle((CX0 + 55, y, CX1 - 55, y + hq), radius=24, fill=(236, 240, 252))
        d.rectangle((CX0 + 55, y, CX0 + 67, y + hq), fill=acc)
        yy = y + 20
        for ln in lines: d.text((CX0 + 95, yy), ln, font=fq, fill=INK); yy += int(fq.size * 1.3)
        for ln in wl: d.text((CX0 + 95, yy + 6), ln, font=fw, fill=MUTE); yy += 40
        y += hq + 30
    fp = F(POP, 46 if CFG.get("video") else 40)
    for p in s.get("points", []):
        y += 20 if CFG.get("video") else 0
        d.ellipse((CX0 + 60, y + 16, CX0 + 86, y + 42), fill=acc)
        y = block(d, CX0 + 105, y, p, fp, INK, CX1 - CX0 - 165) + 18


def s_quiz(im, s, acc, i, n, rnd):
    d, y = card(im, acc, s.get("label", "TEBAK DULU"), i, n, s.get("source"), rnd)
    y = title(d, s["title"], y, INK, 100, 3) + 40
    for k, o in enumerate(s["options"]):
        fo = F(POP, 48 if CFG.get("video") else 40); lines = wrap(d, o[3:] if o[1:3] == ". " else o, fo, CX1 - CX0 - 290)
        h = max(170 if CFG.get("video") else 120, len(lines) * int(fo.size * 1.35) + 40)
        d.rounded_rectangle((CX0 + 55, y, CX1 - 55, y + h), radius=22, fill=WHITE, outline=(205, 200, 188), width=3)
        d.rounded_rectangle((CX0 + 55, y, CX0 + 175, y + h), radius=22, fill=acc)
        d.rectangle((CX0 + 150, y, CX0 + 175, y + h), fill=acc)
        fl = F(ANTON, 76); L = o[0]
        d.text((CX0 + 115 - d.textlength(L, font=fl) / 2, y + h / 2 - 52), L, font=fl, fill=WHITE)
        lh = int(fo.size * 1.35)
        yy = y + (h - len(lines) * lh) / 2 - 4
        for ln in lines: d.text((CX0 + 205, yy), ln, font=fo, fill=INK); yy += lh
        y += h + (34 if CFG.get("video") else 22)
    if s.get("body"): block(d, CX0 + 55, y + 10, s["body"], F(POP, 44 if CFG.get("video") else 38), acc, CX1 - CX0 - 110)


def s_list(im, s, acc, i, n, rnd):
    d, y = card(im, acc, s.get("label", ""), i, n, s.get("source"), rnd)
    y = title(d, s["title"], y, INK, 92, 2) + 40
    col = RED if s.get("tone", "bad") == "bad" else GREEN
    items = s["items"]
    avail = CY1 - STUB - 40 - y
    big = len(items) <= 4
    ft, fb = F(ARCH, 46 if big else 42), F(POPR, 38 if big else 35)
    gap = 24
    if CFG.get("video"):
        if len(items) <= 3: ft, fb = F(ARCH, 56), F(POPR, 46)
        elif len(items) == 4: ft, fb = F(ARCH, 50), F(POPR, 42)
        mw = CX1 - CX0 - 215
        tot = sum(max(len(wrap(d, t, ft, mw)) * int(ft.size * 1.2) + 2 + len(wrap(d, b, fb, mw)) * int(fb.size * 1.3) + 4, 86) for t, b in items)
        free = avail - 40 - tot - 24 * len(items)
        if free > 0:
            gap = 24 + min(free * .6 / max(len(items) - 1, 1), 110); y += int(free * .15)
    for k, (t, b) in enumerate(items):
        d.ellipse((CX0 + 55, y, CX0 + 135, y + 80), fill=col)
        num = str(k + 1); fn = F(ANTON, 56)
        d.text((CX0 + 95 - d.textlength(num, font=fn) / 2, y + 2), num, font=fn, fill=WHITE)
        yy = block(d, CX0 + 160, y + 4, t, ft, INK, CX1 - CX0 - 215, 1.2)
        yy = block(d, CX0 + 160, yy + 2, b, fb, (70, 70, 86), CX1 - CX0 - 215, 1.3)
        y = max(yy, y + 86) + int(gap)
        if k < len(items) - 1:
            ly = y - int(gap / 2)
            for x in range(CX0 + 160, CX1 - 55, 18): d.line([(x, ly), (x + 8, ly)], fill=(210, 204, 190), width=3)


def s_versus(im, s, acc, i, n, rnd):
    d, y = card(im, acc, s.get("label", ""), i, n, s.get("source"), rnd)
    y = title(d, s["title"], y, INK, 92, 2) + 40
    hb, hg = s.get("heads", ["KURANG AMAN", "LEBIH AMAN"])
    for key, col, head in (("bad", RED, hb), ("good", GREEN, hg)):
        d.rounded_rectangle((CX0 + 55, y, CX0 + 400, y + 62), radius=31, fill=col)
        d.text((CX0 + 80, y + 8), head, font=F(ARCH, 36), fill=WHITE)
        y += 82
        for t in s[key]:
            mark = "X" if key == "bad" else "V"
            if key == "bad":
                d.line([(CX0 + 66, y + 12), (CX0 + 96, y + 42)], fill=col, width=8); d.line([(CX0 + 96, y + 12), (CX0 + 66, y + 42)], fill=col, width=8)
            else:
                d.line([(CX0 + 62, y + 28), (CX0 + 78, y + 44), (CX0 + 104, y + 10)], fill=col, width=8)
            y = block(d, CX0 + 125, y, t, F(POPR, 44 if CFG.get("video") else 40), INK, CX1 - CX0 - 185, 1.25) + (20 if CFG.get("video") else 18)
        y += 22 if not CFG.get("video") else 34


def s_closing(im, s, acc, i, n, rnd):
    d, y = card(im, acc, s.get("label", "JAWABAN"), i, n, s.get("source"), rnd, last=True)
    if s.get("answer"):
        fa = F(POP, 38); lines = wrap(d, s["answer"], fa, CX1 - CX0 - 170)
        h = len(lines) * 52 + 44
        d.rounded_rectangle((CX0 + 55, y, CX1 - 55, y + h), radius=22, fill=(226, 246, 234), outline=GREEN, width=4)
        yy = y + 22
        for ln in lines: d.text((CX0 + 85, yy), ln, font=fa, fill=(14, 80, 48)); yy += 52
        y += h + 34
    y = title(d, s["title"], y, INK, 96, 3) + (34 if CFG.get("video") else 14)
    v = 1.2 if CFG.get("video") else 1.0
    for o in s.get("options", []):
        d.rounded_rectangle((CX0 + 55, y, CX1 - 55, y + int(76 * v)), radius=38, fill=(238, 236, 228))
        d.text((CX0 + 85, y + int(13 * v)), o, font=F(POP, int(38 * v)), fill=INK); y += int(92 * v)
    if s.get("cta"):
        y += 14
        fc = F(POP, 40 if CFG.get("video") else 36); lines = wrap(d, s["cta"], fc, CX1 - CX0 - 170)
        h = len(lines) * int(fc.size * 1.38) + 40
        d.rounded_rectangle((CX0 + 55, y, CX1 - 55, y + h), radius=24, fill=BLUE)
        yy = y + 20
        for ln in lines: d.text((CX0 + 85, yy), ln, font=fc, fill=WHITE); yy += int(fc.size * 1.38)


SERIES = ""
CFG = {}
TYPES = {"cover": s_cover, "fact": s_fact, "quiz": s_quiz, "list": s_list, "versus": s_versus, "closing": s_closing}


def main(cfg_path, out):
    global SERIES, CFG
    cfg = json.load(open(cfg_path)); os.makedirs(out, exist_ok=True); CFG = cfg
    SERIES = cfg.get("series", "")
    acc = ACC.get(cfg.get("accent", "red"), RED)
    slides = cfg["slides"]; n = len(slides); paths = []
    for i, s in enumerate(slides, 1):
        rnd = random.Random(cfg.get("seed", 1) * 100 + i)
        im = background(rnd); d = ImageDraw.Draw(im); badge(d)
        s.setdefault("label", SERIES if i == 1 else s.get("label", ""))
        TYPES[s["type"]](im, s, ACC.get(s.get("accent", ""), acc), i, n, rnd)
        p = os.path.join(out, f"slide_{i}.jpg"); im.save(p, quality=92); paths.append(p)
    # preview grid
    cols = 3; rows = math.ceil(n / cols); tw, th = 360, 640
    pv = Image.new("RGB", (cols * tw, rows * th), (0, 0, 0))
    for k, p in enumerate(paths):
        pv.paste(Image.open(p).resize((tw, th)), ((k % cols) * tw, (k // cols) * th))
    pv.save(os.path.join(out, "preview.jpg"), quality=85)
    print("ok", n)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
