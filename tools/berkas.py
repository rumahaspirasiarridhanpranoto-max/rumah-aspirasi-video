"""Gaya BERKAS (map dokumen di atas meja): latar meja navy bertekstur garis, lembar kertas berkas
yang sedikit miring dengan klip kertas, nomor berkas, CAP/STEMPEL merah-biru miring, struk biaya
bertinta mono dengan garis titik, dan kartu-kartu dokumen generik (ilustrasi buatan sendiri,
bukan replika dokumen resmi). Cocok untuk konten urusan administrasi: syarat dokumen, biaya,
tenggat, "kurang aman vs lebih aman". Dipakai pertama 1 Des 2026 (balik nama kendaraan bekas).

Pemakaian: python3 -I tools/berkas.py konten.json carousel/YYYY-MM-DD-slug
konten.json:
{
  "seed": 7, "series": "TIPS SELASA",
  "slides": [
    {"type": "cover", "kicker": "...", "title": "Judul hook", "hl": "kata kuning", "sub": "...",
     "card": ["NAMA PEMILIK", "BUKAN NAMAMU?"], "stamp": "WAJIB 2027"},
    {"type": "doc", "no": "01", "title": "...", "body": "...", "big": "angka/teks besar opsional",
     "stamp": "teks cap opsional", "source": "..."},
    {"type": "receipt", "title": "...", "head": ["", "MOTOR", "MOBIL"], "rows": [["STNK", "100.000", "200.000"]],
     "total": ["TOTAL", "385.000", "675.000"], "note": "...", "stamp": "BBN Rp0", "source": "..."},
    {"type": "checklist", "title": "...", "items": ["..."], "foot": "...", "source": "..."},
    {"type": "compare", "title": "...", "bad": ["judul", "isi"], "good": ["judul", "isi"], "source": "..."},
    {"type": "closing", "title": "...", "options": ["A ...", "B ...", "C ..."], "cta": "..."},
    {"type": "kwitansi", "title": "...", "fields": [["Telah terima dari", "Budi (CONTOH)", 1], ...],
     "amount": "Rp12.500.000", "sign": "Penjual", "legend": [[1, "keterangan penanda 1"], ...], "source": "..."}
  ]
  (cover boleh "cardtitle" & "cardrows" [[label, isi], [label, isi]] untuk kartu ilustrasi; kwitansi = contoh kuitansi isian fiktif
   bertanda CONTOH dengan penanda bernomor + kotak meterai)
  {"type": "track", "title": "...", "sub": "...", "panels": [[judul, ket] x4: rem, U-turn, huruf S, rem menghindar], "foot": "...", "source": "..."} = ilustrasi 4 lintasan ujian praktik SIM C
}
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
ANT = _find("Anton-Regular.ttf"); ARC = _find("ArchivoBlack-Regular.ttf")
FB = _find("FiraSans-Bold.ttf"); FM = _find("FiraSans-Medium.ttf"); FK = _find("FiraSans-Black.ttf")
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
NAVY, DESK, BLUE, LB, YEL = (14, 22, 58), (22, 34, 82), (52, 78, 184), (83, 166, 245), (245, 238, 27)
PAPER, PAPER2, INK, RED, GREEN, GREY, WHITE = (250, 247, 238), (238, 230, 205), (18, 24, 52), (206, 38, 48), (24, 150, 92), (110, 116, 138), (255, 255, 255)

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
def block(d, x, y, li, f, fill, lh=1.15, center=False, w=W):
    for l in li:
        if center: d.text((x + w / 2, y), l, font=f, fill=fill, anchor="ma")
        else: d.text((x, y), l, font=f, fill=fill)
        y += int(f.size * lh)
    return y

def desk(rnd):
    im = Image.new("RGB", (W, H), DESK); d = ImageDraw.Draw(im)
    for y in range(0, H, 6):  # serat meja
        c = 3 + int(3 * math.sin(y / 37 + rnd.random()))
        d.line((0, y, W, y), fill=(DESK[0] + c, DESK[1] + c, DESK[2] + c * 2), width=2)
    g = Image.new("L", (W, H), 0); ImageDraw.Draw(g).ellipse((-300, -200, W + 300, H + 200), fill=255)
    g = g.filter(ImageFilter.GaussianBlur(260)); dark = Image.new("RGB", (W, H), NAVY)
    return Image.composite(im, dark, g)

def header(im, c, i, n):
    d = ImageDraw.Draw(im); f = F(FK, 34); t = c.get("series", "TIPS")
    tw = d.textlength(t, font=f)
    d.rounded_rectangle((56, 70, 56 + tw + 48, 128), radius=29, fill=YEL); d.text((80, 80), t, font=f, fill=INK)
    d.text((W - 60, 99), f"{i}/{n}", font=F(MONO, 34), fill=(190, 200, 235), anchor="rm")
    fb = F(FB, 30); bt = "Rumah Aspirasi · Arridhan Pranoto"; bw = d.textlength(bt, font=fb)
    d.rounded_rectangle((W / 2 - bw / 2 - 30, 1600, W / 2 + bw / 2 + 30, 1656), radius=28, outline=(150, 165, 220), width=3)
    d.text((W / 2, 1628), bt, font=fb, fill=(220, 228, 250), anchor="mm")

def stamp(im, text, cx, cy, ang=-12, col=RED, size=70):
    f = F(ANT, size); tmp = ImageDraw.Draw(im); tw = tmp.textlength(text, font=f)
    w, h = int(tw + 90), int(size * 1.9)
    s = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(s)
    d.rounded_rectangle((6, 6, w - 6, h - 6), radius=18, outline=col + (235,), width=8)
    d.rounded_rectangle((18, 18, w - 18, h - 18), radius=12, outline=col + (200,), width=3)
    d.text((w / 2, h / 2 + 2), text, font=f, fill=col + (235,), anchor="mm")
    rnd = random.Random(text)
    for _ in range(140):  # tinta tidak rata
        x, y = rnd.randint(0, w), rnd.randint(0, h); d.ellipse((x, y, x + 5, y + 5), fill=(0, 0, 0, 0))
    s = s.rotate(ang, expand=True, resample=Image.BICUBIC)
    im.paste(s, (int(cx - s.width / 2), int(cy - s.height / 2)), s)

def sheet(im, box, ang, rnd, col=PAPER, clip=True):
    """Gambar kertas berkas miring; kembalikan (lapisan, draw) untuk diisi lalu ditempel lewat finish."""
    x0, y0, x1, y1 = box; w, h = x1 - x0, y1 - y0
    pg = Image.new("RGBA", (w, h), col + (255,)); d = ImageDraw.Draw(pg)
    for yy in range(150, h - 40, 64): d.line((40, yy, w - 40, yy), fill=(225, 220, 205, 255), width=2)
    d.line((100, 0, 100, h), fill=(240, 170, 170, 255), width=3)
    return pg, d, (x0, y0, ang, clip)

def finish(im, pg, meta):
    x0, y0, ang, clip = meta
    sh = Image.new("RGBA", (pg.width + 80, pg.height + 80), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle((40, 50, pg.width + 40, pg.height + 50), fill=(0, 0, 0, 150))
    sh = sh.filter(ImageFilter.GaussianBlur(18)).rotate(ang, expand=True, resample=Image.BICUBIC)
    r = pg.rotate(ang, expand=True, resample=Image.BICUBIC)
    cx, cy = x0 + pg.width / 2, y0 + pg.height / 2
    im.paste(sh, (int(cx - sh.width / 2), int(cy - sh.height / 2 + 10)), sh)
    im.paste(r, (int(cx - r.width / 2), int(cy - r.height / 2)), r)
    if clip:
        d = ImageDraw.Draw(im); px = int(x0 + pg.width - 190); py = int(cy - r.height / 2 - 30)
        d.rounded_rectangle((px, py, px + 56, py + 170), radius=28, outline=(185, 192, 205), width=9)
        d.rounded_rectangle((px + 14, py + 24, px + 42, py + 140), radius=14, outline=(150, 158, 175), width=7)

def source(d, x, y, t, w):
    if not t: return
    f, li = fit(d, "Sumber: " + t, FM, 27, w, 80, 1.2, 20); block(d, x, y, li, f, GREY, 1.2)

def title_hl(d, x, y, t, hl, f, mw, col=INK, hlc=YEL):
    for l in wrap(d, t, f, mw):
        if hl and any(h.lower() in l.lower() for h in hl.split("|")):
            tw = d.textlength(l, font=f); d.rectangle((x - 8, y + f.size * 0.42, x + tw + 8, y + f.size * 1.08), fill=hlc)
        d.text((x, y), l, font=f, fill=col); y += int(f.size * 1.12)
    return y

# ---------------- jenis slide ----------------
def s_cover(sl, c, rnd, i, n):
    im = desk(rnd); d = ImageDraw.Draw(im)
    f = F(FK, 40); kt = sl.get("kicker", "")
    d.text((70, 200), kt, font=f, fill=LB)
    ft = F(ANT, 150); y = 260
    for l in wrap(d, sl["title"], ft, W - 140):
        hlw = sl.get("hl") and any(h.lower() in l.lower() for h in sl["hl"].split("|"))
        d.text((70, y), l, font=ft, fill=YEL if hlw else WHITE); y += 168
    fs, ls = fit(d, sl.get("sub", ""), FM, 46, W - 150, 160, 1.25); y = block(d, 72, y + 40, ls, fs, (210, 218, 245), 1.25)
    # kartu dokumen generik
    cw, ch = 820, 470; card = Image.new("RGBA", (cw, ch), (0, 0, 0, 0)); cd = ImageDraw.Draw(card)
    cd.rounded_rectangle((0, 0, cw, ch), radius=34, fill=(236, 240, 252, 255), outline=(255, 255, 255, 255), width=4)
    cd.rounded_rectangle((0, 0, cw, 96), radius=34, fill=BLUE + (255,)); cd.rectangle((0, 60, cw, 96), fill=BLUE + (255,))
    cd.text((40, 48), sl.get("cardtitle", "SURAT KENDARAAN"), font=F(FK, 44), fill=WHITE, anchor="lm")
    cd.text((cw - 40, 48), "ILUSTRASI", font=F(FB, 26), fill=(200, 215, 255), anchor="rm")
    lab, val = (sl.get("card") or ["NAMA PEMILIK", "ORANG LAIN?"])[:2]
    cd.text((44, 140), lab, font=F(FB, 32), fill=GREY)
    cd.text((44, 186), val, font=F(ARC, 64), fill=INK)
    tw = cd.textlength(val, font=F(ARC, 64)); cd.line((36, 232, 52 + tw, 222), fill=RED, width=10)
    for k, (a, b) in enumerate(sl.get("cardrows") or (("NOMOR RANGKA", "MH1 •••• ••••"), ("MASA BERLAKU", "•• / •• / ••••"))):
        cd.text((44 + k * 390, 300), a, font=F(FB, 28), fill=GREY); cd.text((44 + k * 390, 340), b, font=F(MONO, 38), fill=INK)
    cd.rounded_rectangle((cw - 170, 130, cw - 44, 270), radius=16, fill=(205, 214, 240, 255))
    card = card.rotate(-5, expand=True, resample=Image.BICUBIC)
    sh = Image.new("RGBA", card.size, (0, 0, 0, 0)); sh.paste((0, 0, 0, 140), (0, 0), card)
    sh = sh.filter(ImageFilter.GaussianBlur(22))
    cy = max(y + 40, 1010); im.paste(sh, (140, cy + 30), sh); im.paste(card, (110, cy), card)
    if sl.get("stamp"): stamp(im, sl["stamp"], 800 + sl.get("stampdx", 0), cy + card.height - 40 + sl.get("stampdy", 0), ang=-14, col=RED, size=84)
    header(im, c, i, n); return im

def s_doc(sl, c, rnd, i, n):
    im = desk(rnd); pg, d, meta = sheet(im, (70, 190, W - 70, 1540), rnd.choice((-1.4, 1.2, -0.8)), rnd)
    pw = pg.width
    d.text((140, 60), "BERKAS No. " + str(sl.get("no", i)), font=F(MONO, 34), fill=BLUE)
    y = title_hl(d, 140, 130, sl["title"], sl.get("hl"), F(ARC, 70), pw - 230) + 30
    if sl.get("big"):
        fbg, lb = fit(d, sl["big"], ANT, 170, pw - 230, 400, 1.05)
        y = block(d, 140, y, lb, fbg, RED, 1.05) + 60
    fb, lb2 = fit(d, sl.get("body", ""), FM, 50, pw - 240, 1100 - y, 1.32)
    y = block(d, 140, y, lb2, fb, INK, 1.32)
    source(d, 140, pg.height - 120, sl.get("source"), pw - 470)
    finish(im, pg, meta)
    if sl.get("stamp"): stamp(im, sl["stamp"], W - 300, 1400 + sl.get("stampdy", 0), ang=rnd.choice((-13, 11)), col=RED if sl.get("stampc") != "blue" else BLUE, size=64)
    header(im, c, i, n); return im

def s_receipt(sl, c, rnd, i, n):
    im = desk(rnd); d0 = ImageDraw.Draw(im)
    ft, lt = fit(d0, sl["title"], ARC, 66, W - 140, 170, 1.1); block(d0, 70, 170, lt, ft, WHITE, 1.1)
    rw, rh = 880, 1130; rc = Image.new("RGBA", (rw, rh), (255, 255, 255, 0)); d = ImageDraw.Draw(rc)
    pts = [(0, 0)]
    for x in range(0, rw + 1, 40): pts += [(x, rh - 26 if (x // 40) % 2 else rh)]
    d.polygon(pts + [(rw, 0)], fill=(252, 252, 247, 255))
    fm = F(MONO, 40); fs = F(MONO, 30)
    d.text((rw / 2, 50), "*** RINCIAN BIAYA ***", font=fm, fill=INK, anchor="ma")
    d.text((rw / 2, 108), sl.get("sub", "perkiraan, sesuai tarif resmi"), font=fs, fill=GREY, anchor="ma")
    y = 180; cols = (50, 520, 830)
    hd = sl.get("head", ["", "MOTOR", "MOBIL"])
    d.text((cols[1], y), hd[1], font=fm, fill=BLUE, anchor="ra"); d.text((cols[2], y), hd[2], font=fm, fill=BLUE, anchor="ra"); y += 70
    for r in sl["rows"]:
        rc_ = GREEN if len(r) > 3 and r[3] == "green" else INK
        if rc_ == GREEN: d.rounded_rectangle((36, y - 12, rw - 36, y + 56), radius=10, fill=(214, 244, 226, 255))
        d.text((cols[0], y), r[0], font=fm, fill=rc_)
        d.text((cols[1], y), r[1], font=fm, fill=rc_, anchor="ra"); d.text((cols[2], y), r[2], font=fm, fill=rc_, anchor="ra")
        y += 58
        for x in range(50, rw - 50, 18): d.text((x, y - 8), ".", font=fs, fill=(190, 190, 190))
        y += 26
    d.line((50, y + 10, rw - 50, y + 10), fill=INK, width=4); y += 40
    if sl.get("total"):
        t = sl["total"]; d.text((cols[0], y), t[0], font=F(MONO, 46), fill=INK)
        d.text((cols[1], y), t[1], font=F(MONO, 46), fill=RED, anchor="ra"); d.text((cols[2], y), t[2], font=F(MONO, 46), fill=RED, anchor="ra"); y += 90
    fn, ln = fit(d, sl.get("note", ""), FM, 36, rw - 100, rh - y - 160, 1.28); y = block(d, 50, y, ln, fn, INK, 1.28)
    source(d, 50, rh - 130, sl.get("source"), rw - 100)
    rc = rc.rotate(1.2, expand=True, resample=Image.BICUBIC)
    sh = Image.new("RGBA", rc.size, (0, 0, 0, 0)); sh.paste((0, 0, 0, 150), (0, 0), rc); sh = sh.filter(ImageFilter.GaussianBlur(20))
    im.paste(sh, (110, 420), sh); im.paste(rc, (90, 395), rc)
    if sl.get("stamp"): stamp(im, sl["stamp"], 790, 560, ang=14, col=GREEN, size=72)
    header(im, c, i, n); return im

def s_checklist(sl, c, rnd, i, n):
    im = desk(rnd); pg, d, meta = sheet(im, (70, 190, W - 70, 1540), 0.9, rnd, col=PAPER2)
    pw = pg.width; d.rectangle((0, 0, pw, 40), fill=(214, 196, 150, 255))
    y = title_hl(d, 70, 90, sl["title"], sl.get("hl"), F(ARC, 64), pw - 220) + 30
    for it in sl["items"]:
        ft, lt = fit(d, it, FB, 46, pw - 260, 140, 1.2); h = max(len(lt) * int(ft.size * 1.2) + 40, 110)
        bx = 70; by = y + h / 2 - 34
        d.rounded_rectangle((bx, by, bx + 68, by + 68), radius=10, fill=WHITE, outline=INK, width=5)
        d.line((bx + 14, by + 36, bx + 30, by + 54, bx + 58, by + 12), fill=GREEN, width=11, joint="curve")
        block(d, 170, y + 20, lt, ft, INK, 1.2); y += h + 14
    if sl.get("foot"):
        ff, lf = fit(d, sl["foot"], FK, 40, pw - 160, 150, 1.2)
        d.rounded_rectangle((60, y + 16, pw - 60, y + 46 + len(lf) * int(ff.size * 1.2)), radius=18, fill=YEL)
        block(d, 90, y + 30, lf, ff, INK, 1.2)
    source(d, 70, pg.height - 110, sl.get("source"), pw - 160)
    finish(im, pg, meta); header(im, c, i, n); return im

def note(im, box, col, ang, head, body, mark):
    x0, y0, x1, y1 = box; w, h = x1 - x0, y1 - y0
    p = Image.new("RGBA", (w, h), col + (255,)); d = ImageDraw.Draw(p)
    d.ellipse((30, 30, 130, 130), fill=WHITE);
    if mark == "x":
        d.line((58, 58, 102, 102), fill=RED, width=14); d.line((102, 58, 58, 102), fill=RED, width=14)
    else:
        d.line((52, 82, 74, 104, 110, 56), fill=GREEN, width=14, joint="curve")
    d.text((160, 80), head, font=F(ARC, 54), fill=WHITE, anchor="lm")
    fb, lb = fit(d, body, FB, 50, w - 80, h - 200, 1.25); block(d, 40, 170, lb, fb, WHITE, 1.25)
    sh = Image.new("RGBA", (w + 60, h + 60), (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle((30, 40, w + 30, h + 40), fill=(0, 0, 0, 140))
    sh = sh.filter(ImageFilter.GaussianBlur(16)).rotate(ang, expand=True); p = p.rotate(ang, expand=True, resample=Image.BICUBIC)
    im.paste(sh, (x0 - 20, y0 - 10), sh); im.paste(p, (x0 - (p.width - w) // 2, y0 - (p.height - h) // 2), p)

def s_compare(sl, c, rnd, i, n):
    im = desk(rnd); d = ImageDraw.Draw(im)
    ft, lt = fit(d, sl["title"], ARC, 70, W - 140, 180, 1.1); y = block(d, 70, 170, lt, ft, WHITE, 1.1) + 40
    note(im, (90, y, W - 90, y + 480), RED, -1.5, sl["bad"][0], sl["bad"][1], "x")
    note(im, (90, y + 560, W - 90, y + 1040), GREEN, 1.3, sl["good"][0], sl["good"][1], "v")
    d = ImageDraw.Draw(im); source(d, 90, y + 1110, sl.get("source"), W - 180)
    header(im, c, i, n); return im

def s_closing(sl, c, rnd, i, n):
    im = desk(rnd); d = ImageDraw.Draw(im)
    d.text((W / 2, 170), "GILIRANMU", font=F(FK, 44), fill=LB, anchor="ma")
    ft, lt = fit(d, sl["title"], ANT, 120, W - 140, 400, 1.08); y = block(d, 0, 240, lt, ft, WHITE, 1.08, center=True) + 40
    cols = (BLUE, (200, 120, 20), RED)
    for k, o in enumerate(sl["options"]):
        col = cols[k % 3]; lab, txt = o[0], o[2:]
        d.rounded_rectangle((90, y + 10, W - 80, y + 150), radius=30, fill=(6, 10, 30))
        d.rounded_rectangle((80, y, W - 90, y + 140), radius=30, fill=WHITE)
        d.rounded_rectangle((80, y, 220, y + 140), radius=30, fill=col); d.rectangle((180, y, 220, y + 140), fill=col)
        d.text((150, y + 70), lab, font=F(ARC, 76), fill=WHITE, anchor="mm")
        fo, lo = fit(d, txt, FB, 46, W - 360, 120, 1.15); block(d, 250, y + 70 - len(lo) * int(fo.size * 1.15) / 2, lo, fo, INK, 1.15)
        y += 170
    fc, lc = fit(d, sl.get("cta", ""), FK, 46, W - 180, 220, 1.25)
    d.rounded_rectangle((70, y + 30, W - 70, y + 70 + len(lc) * int(fc.size * 1.25)), radius=26, fill=YEL)
    block(d, 0, y + 50, lc, fc, INK, 1.25, center=True)
    header(im, c, i, n); return im

def s_kwitansi(sl, c, rnd, i, n):
    im = desk(rnd); d0 = ImageDraw.Draw(im)
    ft, lt = fit(d0, sl["title"], ARC, 62, W - 140, 150, 1.1); block(d0, 70, 165, lt, ft, WHITE, 1.1)
    kw, kh = 960, 860; k = Image.new("RGBA", (kw, kh), (255, 253, 244, 255)); d = ImageDraw.Draw(k)
    d.rectangle((0, 0, 70, kh), fill=(214, 226, 250, 255))
    for yy in range(30, kh, 46): d.line((14, yy, 56, yy), fill=(170, 190, 235, 255), width=3)
    d.text((kw / 2 + 35, 36), "KUITANSI", font=F(ANT, 64), fill=INK, anchor="ma")
    d.text((kw - 30, 46), "CONTOH", font=F(FK, 30), fill=RED, anchor="ra")
    y = 140; fl, fv = F(FB, 27), F(FM, 31); marks = []
    for lab, val, no in sl["fields"]:
        d.text((100, y), lab, font=fl, fill=GREY)
        lines = wrap(d, val, fv, kw - 140)
        yy = y + 34
        for ln in lines:
            d.text((100, yy), ln, font=fv, fill=INK); yy += 38
        for x in range(100, kw - 40, 14): d.point((x, yy + 2), fill=(170, 170, 170, 255))
        marks.append((no, y + 6)); y = yy + 18
    d.rounded_rectangle((100, y + 6, 470, y + 86), radius=14, fill=(230, 236, 252, 255), outline=BLUE, width=3)
    d.text((285, y + 46), sl.get("amount", ""), font=F(ARC, 40), fill=BLUE, anchor="mm")
    mx, my = kw - 330, y - 4
    d.rectangle((mx, my, mx + 150, my + 110), outline=RED, width=4)
    d.text((mx + 75, my + 30), "METERAI", font=F(FK, 24), fill=RED, anchor="mm")
    d.text((mx + 75, my + 70), "Rp10.000", font=F(FK, 28), fill=RED, anchor="mm")
    d.line((mx - 30, my + 90, mx + 40, my + 40, mx + 90, my + 100, mx + 190, my + 50), fill=INK, width=4, joint="curve")
    d.text((mx + 75, my + 130), sl.get("sign", "Penjual"), font=F(FB, 28), fill=INK, anchor="ma")
    marks.append((sl.get("signno", 6), my + 10))
    for no, yy in marks:
        x0 = kw - 74 if no != sl.get("signno", 6) else mx - 70
        d.ellipse((x0, yy - 4, x0 + 50, yy + 46), fill=YEL, outline=INK, width=3)
        d.text((x0 + 25, yy + 21), str(no), font=F(ARC, 30), fill=INK, anchor="mm")
    k = k.crop((0, 0, kw, min(kh, my + 180)))
    k = k.rotate(-1.5, expand=True, resample=Image.BICUBIC)
    sh = Image.new("RGBA", k.size, (0, 0, 0, 0)); sh.paste((0, 0, 0, 150), (0, 0), k); sh = sh.filter(ImageFilter.GaussianBlur(20))
    im.paste(sh, (80, 380), sh); im.paste(k, (55, 350), k)
    d = ImageDraw.Draw(im); y = 350 + k.height + 30
    for no, txt in sl.get("legend", []):
        d.ellipse((70, y, 116, y + 46), fill=YEL); d.text((93, y + 23), str(no), font=F(ARC, 28), fill=INK, anchor="mm")
        fl2, ll = fit(d, txt, FB, 34, W - 220, 90, 1.15); block(d, 136, y + 4, ll, fl2, WHITE, 1.15)
        y += max(58, len(ll) * int(fl2.size * 1.15) + 18)
    source(d, 70, max(y + 6, 1500), sl.get("source"), W - 140)
    header(im, c, i, n); return im

def _lane(d, pts, w=74):
    dense = []
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        m = max(1, int(math.hypot(x2 - x1, y2 - y1) / 3))
        dense += [(x1 + (x2 - x1) * t / m, y1 + (y2 - y1) * t / m) for t in range(m)]
    dense.append(pts[-1])
    for r, col in (((w + 14) / 2, YEL), (w / 2, (58, 62, 78))):
        for x, y in dense: d.ellipse((x - r, y - r, x + r, y + r), fill=col)
def _cone(d, x, y, s=16):
    d.polygon([(x, y - s), (x - s * 0.8, y + s * 0.7), (x + s * 0.8, y + s * 0.7)], fill=(255, 128, 30), outline=WHITE)

def s_track(sl, c, rnd, i, n):
    """4 panel ilustrasi lintasan ujian praktik: sl['panels'] = [[judul, keterangan], x4] urutan: rem, U-turn, S, menghindar."""
    im = desk(rnd); d = ImageDraw.Draw(im)
    ft, lt = fit(d, sl["title"], ARC, 64, W - 140, 170, 1.1); y = block(d, 70, 165, lt, ft, WHITE, 1.1)
    if sl.get("sub"):
        fs, ls = fit(d, sl["sub"], FM, 36, W - 140, 90, 1.2); y = block(d, 72, y + 10, ls, fs, (200, 210, 240), 1.2)
    top = max(y + 30, 330); pw, ph, gap = 460, 490, 20
    for k, (tt, ds) in enumerate(sl["panels"][:4]):
        x0 = 70 + (k % 2) * (pw + gap); y0 = top + (k // 2) * (ph + gap)
        d.rounded_rectangle((x0, y0, x0 + pw, y0 + ph), radius=28, fill=(236, 240, 252), outline=WHITE, width=3)
        d.ellipse((x0 + 22, y0 + 22, x0 + 82, y0 + 82), fill=BLUE); d.text((x0 + 52, y0 + 52), str(k + 1), font=F(ARC, 34), fill=WHITE, anchor="mm")
        ftt, ltt = fit(d, tt, FK, 38, pw - 120, 90, 1.05); block(d, x0 + 98, y0 + 26, ltt, ftt, INK, 1.05)
        cx, cy = x0 + pw / 2, y0 + 245
        if k == 0:
            _lane(d, [(cx, cy + 80), (cx, cy - 110)])
            for yy in range(int(cy + 60), int(cy - 70), -42): _cone(d, cx - 52, yy); _cone(d, cx + 52, yy)
            d.rectangle((cx - 34, cy - 118, cx + 34, cy - 84), fill=YEL); d.text((cx, cy - 101), "STOP", font=F(FK, 22), fill=INK, anchor="mm")
        elif k == 1:
            pts = [(cx - 70, cy + 85), (cx - 70, cy - 40)] + [(cx + 70 * math.cos(math.pi - a * math.pi / 12), cy - 40 - 70 * math.sin(math.pi - a * math.pi / 12)) for a in range(13)] + [(cx + 70, cy + 85)]
            _lane(d, pts, 62)
        elif k == 2:
            pts = [(cx - 150 + t * 300 / 40, cy + 110 * math.sin(t / 40 * 2 * math.pi) * 0.9) for t in range(41)]
            _lane(d, pts, 62)
        else:
            pts = [(cx - 160, cy + 60), (cx - 40, cy + 60), (cx + 40, cy - 60), (cx + 160, cy - 60)]
            _lane(d, pts, 66); _cone(d, cx + 20, cy + 60, 22); _cone(d, cx + 70, cy + 60, 22)
        fd, ld = fit(d, ds, FM, 31, pw - 50, 120, 1.18); block(d, x0 + 26, y0 + ph - 20 - len(ld) * int(fd.size * 1.18), ld, fd, INK, 1.18)
    if sl.get("foot"):
        ff, lf = fit(d, sl["foot"], FB, 34, W - 180, 100, 1.2); yb = top + 2 * ph + gap + 30
        ye = yb + len(lf) * int(ff.size * 1.2) + 34
        d.rounded_rectangle((70, yb, W - 70, ye), radius=18, fill=YEL); block(d, 95, yb + 17, lf, ff, INK, 1.2)
    else: ye = top + 2 * ph + gap
    source(d, 70, ye + 18, sl.get("source"), W - 140)
    header(im, c, i, n); return im

TYPES = {"cover": s_cover, "doc": s_doc, "receipt": s_receipt, "checklist": s_checklist, "compare": s_compare, "closing": s_closing, "kwitansi": s_kwitansi, "track": s_track}

def main(cp, out):
    c = json.load(open(cp)); rnd = random.Random(c.get("seed", 1)); os.makedirs(out, exist_ok=True)
    n = len(c["slides"]); ims = []
    for i, s in enumerate(c["slides"], 1):
        im = TYPES[s["type"]](s, c, rnd, i, n).convert("RGB"); im.save(os.path.join(out, f"slide_{i}.jpg"), quality=92); ims.append(im)
    tw = 270; th = int(tw * H / W); cols = 4; rows = math.ceil(n / cols)
    pv = Image.new("RGB", (cols * tw, rows * th), NAVY)
    for k, im in enumerate(ims): pv.paste(im.resize((tw, th)), ((k % cols) * tw, (k // cols) * th))
    pv.save(os.path.join(out, "preview.jpg"), quality=88); print("ok", n, "->", out)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
