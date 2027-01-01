"""Gaya PAPAN HARGA PASAR (baru, 11 Des 2026): papan tulis kapur hijau tua berbingkai kayu, seperti papan harga
di los pasar. Judul Anton putih bertekstur kapur, catatan tangan Caveat kuning, label tag kertas kraft
tergantung tali, ilustrasi kapur buatan sendiri (cabai, koin dolar & rupiah, timbangan, mangkuk mi, rumah %).
Cocok untuk seri "Dunia ke Dapur" (harga, kurs, cicilan, belanja dapur) atau info harga.

Pemakaian: python3 -I tools/pasar.py konten.json carousel/YYYY-MM-DD-slug
konten.json:
{
  "seed": 11, "series": "DUNIA KE DAPUR",
  "slides": [
    {"type": "cover", "kicker": "...", "title": "...", "sub": "...", "art": "timbangan"},
    {"type": "point", "tag": "JALUR 1", "title": "...", "body": "...", "note": "catatan tangan", "source": "Sumber: ...", "art": "dolar"},
    {"type": "board", "tag": "...", "title": "...", "rows": [["Cabai rawit merah", "Rp82.208", "HAP Rp40-57 rb", "WASPADA"]],
       "unit": "per kg", "note": "...", "source": "..."},
    {"type": "versus", "tag": "...", "title": "...", "bad": ["..."], "good": ["..."], "source": "..."},
    {"type": "closing", "tag": "...", "title": "...", "cta": "..."}
  ]
}
status baris board: WASPADA (merah) / AMAN (hijau) / TETAP, NAIK, TURUN (biru/merah/hijau) / "" .
art: cabai, dolar, timbangan, mi, rumah, pompa (pompa bensin, 1 Jan 2027), lampu (bohlam listrik, 1 Jan 2027), none.
"video": true di tingkat atas (1 Jan 2027) = untuk video slideshow: tulisan "geser >>" diganti "simak terus".
Setiap slide wajib dicek dengan Read (preview.jpg + slide yang padat).
"""
import json, math, os, random, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

W, H = 1080, 1920
GF = "/usr/share/fonts/truetype/google-fonts/"
HERE = os.path.dirname(os.path.abspath(__file__))
ANTON = GF + "ofl/anton/Anton-Regular.ttf"
POP, POPM = GF + "Poppins-Bold.ttf", GF + "Poppins-Medium.ttf"
CAVEAT = os.path.join(HERE, "fonts", "Caveat.ttf")
MARKER = os.path.join(HERE, "fonts", "PermanentMarker-Regular.ttf")
BOARD = (28, 58, 46)
CHALK, CYEL, CRED, CGRN, CBLU = (240, 240, 232), (250, 226, 90), (255, 120, 110), (140, 230, 160), (130, 190, 250)
BLUE, LB, YEL, WHITE, NAVY = (52, 78, 184), (83, 166, 245), (245, 238, 27), (255, 255, 255), (12, 20, 52)
KRAFT = (214, 178, 122)
BX0, BY0, BX1, BY1 = 40, 190, W - 40, H - 120   # area papan (dalam bingkai)
M = 90                                          # margin teks dalam papan


def F(path, size, var=None):
    f = ImageFont.truetype(path, size)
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


def fit(d, text, path, maxw, start, minsize, maxlines):
    for s in range(start, minsize - 1, -4):
        f = F(path, s); li = wrap(d, text, f, maxw)
        if len(li) <= maxlines and all(d.textlength(l, font=f) <= maxw for l in li): return f
    return F(path, minsize)


class Chalk:
    """Lapisan kapur: semua gambar/teks di sini diberi tekstur bintik saat ditempel ke papan."""
    def __init__(self, rnd):
        self.im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); self.d = ImageDraw.Draw(self.im); self.rnd = rnd

    def apply(self, base):
        a = self.im.split()[3]
        n = Image.effect_noise((W, H), 70).point(lambda v: 255 if v > 92 else 120)
        a = ImageChops.multiply(a, n)
        self.im.putalpha(a)
        base.alpha_composite(self.im)


def board_bg(rnd):
    im = Image.new("RGBA", (W, H), (58, 36, 22, 255))
    d = ImageDraw.Draw(im)
    for y in range(0, H, 6):   # serat kayu bingkai
        c = 58 + int(10 * math.sin(y * .05 + rnd.random()))
        d.line([(0, y), (W, y + rnd.randint(-3, 3))], fill=(c + 30, c + 6, c - 20), width=6)
    d.rectangle((BX0 - 6, BY0 - 6, BX1 + 6, BY1 + 6), fill=(30, 18, 10))
    b = Image.new("RGB", (BX1 - BX0, BY1 - BY0), BOARD)
    n = Image.effect_noise(b.size, 30).convert("RGB")
    b = Image.blend(b, n, .08)
    smudge = Image.new("L", b.size, 0); sd = ImageDraw.Draw(smudge)
    for _ in range(9):   # bekas hapusan kapur
        x, y = rnd.randint(0, b.width), rnd.randint(0, b.height); r = rnd.randint(120, 300)
        sd.ellipse((x - r * 1.6, y - r * .5, x + r * 1.6, y + r * .5), fill=rnd.randint(14, 30))
    smudge = smudge.filter(ImageFilter.GaussianBlur(60))
    b = Image.composite(Image.new("RGB", b.size, (200, 210, 200)), b, smudge)
    im.paste(b, (BX0, BY0))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); s = ImageDraw.Draw(sh)
    s.rectangle((BX0, BY0, BX1, BY0 + 26), fill=(0, 0, 0, 90))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    d = ImageDraw.Draw(im)   # rak kapur bawah
    d.rectangle((BX0 - 20, BY1 + 6, BX1 + 20, BY1 + 40), fill=(92, 58, 34), outline=(40, 24, 12), width=3)
    for k, c in enumerate((CHALK, CYEL, CRED)):
        x = BX0 + 80 + k * 90
        d.rounded_rectangle((x, BY1 - 2, x + 70, BY1 + 14), radius=7, fill=c)
    return im


def badge(d):
    f = F(POP, 34); s = "Rumah Aspirasi · Arridhan Pranoto"
    w = d.textlength(s, font=f); x = (W - w) / 2 - 30
    d.rounded_rectangle((x, 64, x + w + 60, 136), radius=36, fill=BLUE, outline=LB, width=3)
    d.text((x + 30, 75), s, font=f, fill=WHITE)


def hang_tag(base, text, x, y, ang, color=KRAFT):
    """Tag kertas kraft tergantung tali di kiri atas papan."""
    f = F(MARKER, 40)
    tmp = ImageDraw.Draw(Image.new("RGB", (5, 5))); tw = int(tmp.textlength(text, font=f))
    w, h = tw + 120, 92
    t = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
    d.polygon([(0, h / 2), (34, 0), (w, 0), (w, h), (34, h)], fill=color + (255,))
    d.ellipse((22, h / 2 - 9, 40, h / 2 + 9), fill=(120, 90, 50))
    d.text((60, 14), text, font=f, fill=NAVY)
    t = t.rotate(ang, expand=True, resample=Image.BICUBIC)
    sh = Image.new("RGBA", t.size, (0, 0, 0, 0)); sh.paste((0, 0, 0, 120), mask=t.split()[3])
    base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)), (x + 8, y + 10))
    base.alpha_composite(t, (x, y))
    ImageDraw.Draw(base).line([(x - 40, BY0 - 30), (x + 22, y + t.height // 2)], fill=(230, 220, 190), width=3)
    return y + t.height


VIDEO = False


def pager(c, i, n):
    f = F(CAVEAT, 46, "Bold"); s = f"{i}/{n}"
    c.d.text((BX1 - 50 - c.d.textlength(s, font=f), BY0 + 26), s, font=f, fill=CHALK)
    fl = F(CAVEAT, 42, "Bold")
    if i < n: c.d.text((BX0 + 50, BY1 - 78), "simak terus" if VIDEO else "geser  >>", font=fl, fill=CYEL)
    s2 = "dari warga ke kebijakan"; c.d.text((BX1 - 50 - c.d.textlength(s2, font=fl), BY1 - 78), s2, font=fl, fill=CHALK)


def underline(c, x0, x1, y, col, rnd):
    pts = [(x0 + k * (x1 - x0) / 8, y + rnd.randint(-5, 5)) for k in range(9)]
    c.d.line(pts, fill=col, width=7, joint="curve")


def text_block(d, x, y, text, f, fill, maxw, gap=1.36):
    for ln in wrap(d, text, f, maxw):
        d.text((x, y), ln, font=f, fill=fill); y += int(f.size * gap)
    return y


def source(base, y, text):
    if not text: return
    d = ImageDraw.Draw(base); f = F(POPM, 27)
    text_block(d, M, y, text, f, (200, 214, 204), BX1 - BX0 - 2 * (M - BX0) - 20, 1.3)


# ---------------- ilustrasi kapur ----------------
def art_cabai(d, cx, cy, s):
    for k, (dx, ang, col) in enumerate(((-.25, -20, CRED), (.05, 8, (255, 90, 80)), (.3, 28, CRED))):
        x, y = cx + dx * s, cy
        pts = []
        for t in range(21):
            u = t / 20
            pts.append((x + math.sin(math.radians(ang)) * u * s * .7 + math.sin(u * 3) * s * .05,
                        y - s * .25 + u * s * .75))
        for j in range(len(pts) - 1):
            wdt = int(s * .16 * (1 - j / 22)) + 4
            d.line([pts[j], pts[j + 1]], fill=col, width=wdt)
        d.line([(pts[0][0], pts[0][1]), (pts[0][0] - 10, pts[0][1] - s * .12)], fill=CGRN, width=12)
        d.ellipse((pts[0][0] - 22, pts[0][1] - 12, pts[0][0] + 22, pts[0][1] + 12), fill=CGRN)


def coin(d, cx, cy, r, sym, col):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=col, width=9)
    d.ellipse((cx - r * .78, cy - r * .78, cx + r * .78, cy + r * .78), outline=col, width=4)
    d.text((cx, cy + 4), sym, font=F(ANTON, int(r * (1.1 if len(sym) == 1 else .75))), fill=col, anchor="mm")


def art_dolar(d, cx, cy, s):
    coin(d, cx - s * .12, cy + s * .05, s * .3, "$", CGRN)
    ax = cx + s * .32
    d.line([(ax, cy + s * .35), (ax, cy - s * .3)], fill=CYEL, width=14)
    d.polygon([(ax - 40, cy - s * .22), (ax + 40, cy - s * .22), (ax, cy - s * .38)], fill=CYEL)
    d.text((ax + 30, cy + s * .1), "+0,25%", font=F(CAVEAT, int(s * .16), "Bold"), fill=CYEL)


def art_timbangan(d, cx, cy, s):
    d.line([(cx, cy - s * .35), (cx, cy + s * .35)], fill=CHALK, width=10)
    d.polygon([(cx - s * .2, cy + s * .42), (cx + s * .2, cy + s * .42), (cx, cy + s * .3)], fill=CHALK)
    lx, ly, rx, ry = cx - s * .45, cy - s * .12, cx + s * .45, cy - s * .32   # miring: dolar berat
    lx, ly, rx, ry = cx - s * .45, cy - s * .30, cx + s * .45, cy - s * .10
    d.line([(lx, ly), (rx, ry)], fill=CHALK, width=10)
    d.ellipse((cx - 16, cy - s * .38, cx + 16, cy - s * .38 + 32), fill=CHALK)
    for (px, py, sym, col) in ((lx, ly, "Rp", CYEL), (rx, ry, "$", CGRN)):
        d.line([(px, py), (px - s * .12, py + s * .2)], fill=CHALK, width=4)
        d.line([(px, py), (px + s * .12, py + s * .2)], fill=CHALK, width=4)
        d.arc((px - s * .17, py + s * .08, px + s * .17, py + s * .34), 0, 180, fill=CHALK, width=8)
        coin(d, px, py + s * .1, s * .09, sym, col)


def art_mi(d, cx, cy, s):
    d.chord((cx - s * .45, cy - s * .25, cx + s * .45, cy + s * .45), 0, 180, fill=None, outline=CHALK, width=10)
    d.line([(cx - s * .45, cy + s * .1), (cx + s * .45, cy + s * .1)], fill=CHALK, width=10)
    for k in range(5):
        x = cx - s * .28 + k * s * .14
        d.arc((x - s * .1, cy - s * .05, x + s * .1, cy + s * .12), 180, 360, fill=CYEL, width=7)
    d.line([(cx + s * .05, cy + s * .05), (cx + s * .4, cy - s * .45)], fill=CHALK, width=8)
    d.line([(cx + s * .15, cy + s * .05), (cx + s * .5, cy - s * .4)], fill=CHALK, width=8)
    for k in range(3):
        x = cx - s * .2 + k * s * .18
        d.arc((x - 20, cy - s * .42, x + 20, cy - s * .12), 120, 240, fill=(200, 210, 200), width=5)
    d.text((cx - s * .55, cy - s * .48), "gandum", font=F(CAVEAT, int(s * .13), "Bold"), fill=CYEL)


def art_rumah(d, cx, cy, s):
    d.polygon([(cx - s * .42, cy - s * .02), (cx, cy - s * .4), (cx + s * .42, cy - s * .02)], outline=CHALK, width=10)
    d.line([(cx - s * .42, cy - s * .02), (cx, cy - s * .4), (cx + s * .42, cy - s * .02)], fill=CHALK, width=10)
    d.rectangle((cx - s * .32, cy - s * .02, cx + s * .32, cy + s * .4), outline=CHALK, width=10)
    d.text((cx, cy + s * .2), "%", font=F(ANTON, int(s * .36)), fill=CYEL, anchor="mm")
    d.text((cx + s * .38, cy - s * .38), "fixed? floating?", font=F(CAVEAT, int(s * .12), "Bold"), fill=CBLU)


def art_pompa(d, cx, cy, s):
    """Pompa bensin kapur: badan, layar angka, selang dan nozel."""
    x0, x1, y0, y1 = cx - s * .32, cx + s * .12, cy - s * .42, cy + s * .42
    d.rounded_rectangle((x0, y0, x1, y1), radius=18, outline=CHALK, width=10)
    d.rectangle((x0 + s * .06, y0 + s * .08, x1 - s * .06, y0 + s * .3), outline=CYEL, width=7)
    d.text(((x0 + x1) / 2, y0 + s * .19), "Rp", font=F(ANTON, int(s * .13)), fill=CYEL, anchor="mm")
    d.line([(x0 - s * .06, y1), (x1 + s * .06, y1)], fill=CHALK, width=12)
    pts = [(x1, y0 + s * .42), (x1 + s * .18, y0 + s * .48), (x1 + s * .24, y0 + s * .2), (x1 + s * .3, y0 + s * .02)]
    d.line(pts, fill=CHALK, width=9, joint="curve")
    d.polygon([(x1 + s * .24, y0 + s * .04), (x1 + s * .4, y0 - s * .02), (x1 + s * .42, y0 + s * .06), (x1 + s * .3, y0 + s * .1)], fill=CGRN)
    d.text((x1 + s * .2, y0 + s * .62), "tetap?", font=F(CAVEAT, int(s * .14), "Bold"), fill=CBLU)


def art_lampu(d, cx, cy, s):
    """Bohlam listrik kapur dengan garis cahaya."""
    r = s * .26
    d.ellipse((cx - r, cy - r * 1.3, cx + r, cy + r * .7), outline=CYEL, width=10)
    d.rectangle((cx - r * .45, cy + r * .7, cx + r * .45, cy + r * 1.2), outline=CHALK, width=8)
    for k in range(3): d.line([(cx - r * .45, cy + r * (.82 + k * .14)), (cx + r * .45, cy + r * (.82 + k * .14))], fill=CHALK, width=4)
    d.line([(cx - r * .3, cy - r * .1), (cx, cy - r * .45), (cx + r * .3, cy - r * .1)], fill=CYEL, width=6)
    for a in range(-150, -20, 26):
        ax, ay = math.cos(math.radians(a)), math.sin(math.radians(a))
        d.line([(cx + ax * r * 1.35, cy - r * .3 + ay * r * 1.35), (cx + ax * r * 1.75, cy - r * .3 + ay * r * 1.75)], fill=CYEL, width=7)
    d.text((cx + r * 1.2, cy + r * .6), "kWh", font=F(CAVEAT, int(s * .14), "Bold"), fill=CBLU)


ART = {"pompa": art_pompa, "lampu": art_lampu, "cabai": art_cabai, "dolar": art_dolar, "timbangan": art_timbangan, "mi": art_mi, "rumah": art_rumah}


def draw_art(c, kind, cx, cy, s):
    if kind in ART: ART[kind](c.d, cx, cy, s)


# ---------------- jenis slide ----------------
TW = BX1 - BX0 - 2 * (M - BX0)   # lebar teks


def s_cover(base, c, sl, meta, i, n, rnd):
    y = hang_tag(base, meta["series"], M, BY0 + 40, 3, YEL) + 30
    if sl.get("kicker"):
        c.d.text((M, y), sl["kicker"], font=F(CAVEAT, 58, "Bold"), fill=CYEL); y += 84
    ft = fit(c.d, sl["title"].upper(), ANTON, TW, 150, 80, 4)
    for ln in wrap(c.d, sl["title"].upper(), ft, TW):
        c.d.text((M, y), ln, font=ft, fill=CHALK); y += int(ft.size * 1.1)
    underline(c, M, M + TW * .7, y + 6, CYEL, rnd); y += 50
    art = sl.get("art", "none")
    if art != "none":
        draw_art(c, art, W / 2, y + 210, 430); y += 450
    d = ImageDraw.Draw(base)
    y = text_block(d, M, y, sl.get("sub", ""), F(POP, 44), CHALK, TW, 1.36)
    pager(c, i, n)


def s_point(base, c, sl, meta, i, n, rnd):
    y = hang_tag(base, sl.get("tag", ""), M, BY0 + 40, -2) + 36
    ft = fit(c.d, sl["title"].upper(), ANTON, TW, 120, 70, 3)
    for ln in wrap(c.d, sl["title"].upper(), ft, TW):
        c.d.text((M, y), ln, font=ft, fill=CHALK); y += int(ft.size * 1.12)
    underline(c, M, M + TW * .5, y + 4, CYEL, rnd); y += 50
    d = ImageDraw.Draw(base)
    y = text_block(d, M, y, sl.get("body", ""), F(POPM, 44), CHALK, TW, 1.42) + 20
    if sl.get("note"):
        fn = F(CAVEAT, 54, "Bold")
        for ln in wrap(c.d, "» " + sl["note"], fn, TW):
            c.d.text((M, y), ln, font=fn, fill=CYEL); y += 64
        y += 10
    art = sl.get("art", "none")
    room = BY1 - 230 - y
    if art != "none" and room > 260:
        draw_art(c, art, W / 2, y + room / 2, min(560, room * .95))
    source(base, BY1 - 200, sl.get("source", ""))
    pager(c, i, n)


def s_board(base, c, sl, meta, i, n, rnd):
    y = hang_tag(base, sl.get("tag", ""), M, BY0 + 40, 2) + 30
    ft = fit(c.d, sl["title"].upper(), ANTON, TW, 110, 66, 3)
    for ln in wrap(c.d, sl["title"].upper(), ft, TW):
        c.d.text((M, y), ln, font=ft, fill=CHALK); y += int(ft.size * 1.12)
    y += 16
    if sl.get("unit"):
        c.d.text((M, y), sl["unit"], font=F(CAVEAT, 46, "Bold"), fill=CBLU); y += 64
    d = ImageDraw.Draw(base)
    fname, fprice, fsub, fst = F(POP, 40), F(ANTON, 72), F(POPM, 30), F(POP, 28)
    for nm, price, sub, st in sl["rows"]:
        c.d.line([(M, y), (M + TW, y)], fill=(200, 210, 200), width=3)
        y += 18
        d.text((M, y), nm, font=fname, fill=CHALK)
        c.d.text((M + TW, y - 8), price, font=fprice, fill=CYEL, anchor="ra")
        d.text((M, y + 58), sub, font=fsub, fill=(200, 214, 204))
        if st:
            col = {"WASPADA": (210, 50, 50), "NAIK": (210, 50, 50), "TETAP": (52, 78, 184)}.get(st.upper(), (30, 140, 80))
            tw = d.textlength(st, font=fst)
            x0 = M + d.textlength(sub, font=fsub) + 24
            d.rounded_rectangle((x0, y + 58, x0 + tw + 30, y + 100), radius=10, fill=col)
            d.text((x0 + 15, y + 63), st, font=fst, fill=WHITE)
        y += 126
    c.d.line([(M, y), (M + TW, y)], fill=(200, 210, 200), width=3); y += 30
    if sl.get("note"):
        fn = F(CAVEAT, 50, "Bold")
        for ln in wrap(c.d, sl["note"], fn, TW):
            c.d.text((M, y), ln, font=fn, fill=CYEL); y += 60
    art = sl.get("art", "none")
    room = BY1 - 240 - y
    if art != "none" and room > 220: draw_art(c, art, W / 2, y + room / 2, min(420, room))
    source(base, BY1 - 210, sl.get("source", ""))
    pager(c, i, n)


def s_versus(base, c, sl, meta, i, n, rnd):
    y = hang_tag(base, sl.get("tag", ""), M, BY0 + 40, -3) + 30
    ft = fit(c.d, sl["title"].upper(), ANTON, TW, 110, 66, 3)
    for ln in wrap(c.d, sl["title"].upper(), ft, TW):
        c.d.text((M, y), ln, font=ft, fill=CHALK); y += int(ft.size * 1.12)
    y += 30
    d = ImageDraw.Draw(base); fi = F(POPM, 40)
    for tag, items, col, mark in (("bikin dompet panik", sl["bad"], CRED, "x"), ("bikin dompet tenang", sl["good"], CGRN, "v")):
        c.d.text((M, y), tag, font=F(CAVEAT, 60, "Bold"), fill=col); y += 82
        for it in items:
            if mark == "x":
                c.d.line([(M + 6, y + 12), (M + 40, y + 46)], fill=col, width=9); c.d.line([(M + 40, y + 12), (M + 6, y + 46)], fill=col, width=9)
            else:
                c.d.line([(M + 2, y + 30), (M + 18, y + 48), (M + 46, y + 8)], fill=col, width=9)
            for ln in wrap(d, it, fi, TW - 70):
                d.text((M + 70, y), ln, font=fi, fill=CHALK); y += 54
            y += 22
        y += 26
    source(base, BY1 - 180, sl.get("source", ""))
    pager(c, i, n)


def s_closing(base, c, sl, meta, i, n, rnd):
    y = hang_tag(base, sl.get("tag", "GILIRANMU"), M, BY0 + 40, 2, YEL) + 50
    ft = fit(c.d, sl["title"].upper(), ANTON, TW, 120, 70, 5)
    for ln in wrap(c.d, sl["title"].upper(), ft, TW):
        c.d.text((M, y), ln, font=ft, fill=CHALK); y += int(ft.size * 1.12)
    underline(c, M, M + TW * .8, y + 6, CYEL, rnd); y += 70
    d = ImageDraw.Draw(base)
    fc = F(POP, 42); li = wrap(d, sl.get("cta", ""), fc, TW - 80); hh = len(li) * 60 + 70
    d.rounded_rectangle((M, y, M + TW, y + hh), radius=28, fill=NAVY, outline=YEL, width=4)
    yy = y + 35
    for ln in li: d.text((W / 2, yy), ln, font=fc, fill=YEL, anchor="ma"); yy += 60
    y += hh + 50
    art = sl.get("art", "cabai")
    room = BY1 - 140 - y
    if room > 240: draw_art(c, art, W / 2, y + room / 2, min(460, room))
    pager(c, i, n)


KIND = {"cover": s_cover, "point": s_point, "board": s_board, "versus": s_versus, "closing": s_closing}


def main(cfg_path, out):
    global VIDEO
    cfg = json.load(open(cfg_path)); os.makedirs(out, exist_ok=True); VIDEO = bool(cfg.get("video"))
    rnd = random.Random(cfg.get("seed", 1)); meta = {"series": cfg.get("series", "")}
    n = len(cfg["slides"]); thumbs = []
    for i, sl in enumerate(cfg["slides"], 1):
        base = board_bg(rnd); c = Chalk(rnd)
        KIND[sl["type"]](base, c, sl, meta, i, n, rnd)
        c.apply(base)
        badge(ImageDraw.Draw(base))
        im = base.convert("RGB")
        im.save(os.path.join(out, f"slide_{i}.jpg"), quality=92); thumbs.append(im)
    cols = min(5, n); rows = math.ceil(n / cols); tw, th = 324, 576
    pv = Image.new("RGB", (cols * tw, rows * th), (0, 0, 0))
    for k, t in enumerate(thumbs): pv.paste(t.resize((tw, th)), ((k % cols) * tw, (k // cols) * th))
    pv.save(os.path.join(out, "preview.jpg"), quality=88)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
