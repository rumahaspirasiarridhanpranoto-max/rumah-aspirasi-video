"""Gaya KORAN WARGA (baru, 12 Des 2026): halaman koran kertas buram (newsprint) dengan masthead "WARTA WARGA",
garis kolom ganda, judul Anton hitam ala halaman depan, isi serif Bitter, kotak IKLAN BARIS berbingkai tebal,
coretan spidol merah (lingkaran/centang) dan stabilo kuning. Cocok untuk tips administrasi, lowongan kerja,
syarat & biaya layanan, atau "berita" warga yang ingin terlihat seperti koran pagi.

Pemakaian: python3 -I tools/koran.py konten.json carousel/YYYY-MM-DD-slug
konten.json:
{
  "seed": 1212, "rubrik": "TIPS SABTU", "edisi": "Sabtu, 12 Desember 2026",
  "slides": [
    {"type": "cover", "kicker": "...", "title": "...", "sub": "...",
       "ads": [["DICARI", "teks iklan"], ...], "circle": 1},          # iklan baris; indeks iklan yang dilingkari spidol
    {"type": "quiz", "tag": "TEBAK DULU", "title": "pertanyaan", "options": ["A. ...", "B. ...", "C. ..."], "note": "..."},
    {"type": "point", "tag": "...", "num": "1", "title": "...", "body": "...", "hl": "kalimat stabilo",
       "box": "kotak info opsional", "source": "Sumber: ..."},
    {"type": "checklist", "tag": "...", "title": "...", "items": ["..."], "note": "...", "source": "..."},
    {"type": "price", "tag": "...", "title": "...", "price": "Rp30.000", "label": "...", "lines": ["..."], "source": "..."},
    {"type": "versus", "tag": "...", "title": "...", "bad": ["..."], "good": ["..."], "source": "..."},
    {"type": "closing", "tag": "...", "title": "...", "options": ["A ...", "B ..."], "cta": "..."}
  ]
}
Opsional "video": true (30 Des 2026) = untuk video slideshow: footer "simak terus >>" menggantikan "bersambung, geser >>".
Setiap slide wajib dicek dengan Read (preview.jpg + slide yang padat).
"""
import json, math, os, random, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
GF = "/usr/share/fonts/truetype/google-fonts/"
HERE = os.path.dirname(os.path.abspath(__file__))
ANTON = GF + "ofl/anton/Anton-Regular.ttf"
BITTER = GF + "ofl/bitter/" + next((f for f in os.listdir(GF + "ofl/bitter") if "Italic" not in f), "")
BITTER_I = GF + "ofl/bitter/" + next((f for f in os.listdir(GF + "ofl/bitter") if "Italic" in f), "")
PLAY = os.path.join(HERE, "fonts", "PlayfairDisplay-VF.ttf")
POP, POPM = GF + "Poppins-Bold.ttf", GF + "Poppins-Medium.ttf"
MARKER = os.path.join(HERE, "fonts", "PermanentMarker-Regular.ttf")
CAVEAT = os.path.join(HERE, "fonts", "Caveat.ttf")
PAPER, INK, GREY = (236, 230, 212), (26, 24, 22), (110, 104, 94)
RED, HL = (200, 34, 30), (250, 232, 40)
BLUE, LB, WHITE = (52, 78, 184), (83, 166, 245), (255, 255, 255)
M = 70   # margin kiri-kanan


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


def fit(d, text, path, maxw, start, minsize, maxlines, var=None):
    for s in range(start, minsize - 1, -4):
        f = F(path, s, var); li = wrap(d, text, f, maxw)
        if len(li) <= maxlines and all(d.textlength(l, font=f) <= maxw for l in li): return f
    return F(path, minsize, var)


def paper(rnd):
    im = Image.new("RGB", (W, H), PAPER)
    n = Image.effect_noise((W, H), 40).convert("RGB")
    im = Image.blend(im, n, .07)
    # menguning di tepi + lipatan tengah
    v = Image.new("L", (W, H), 0); vd = ImageDraw.Draw(v)
    vd.rectangle((0, 0, W, H), outline=255, width=60)
    v = v.filter(ImageFilter.GaussianBlur(70))
    im = Image.composite(Image.new("RGB", (W, H), (214, 196, 160)), im, v)
    fold = Image.new("L", (W, H), 0); fd = ImageDraw.Draw(fold)
    fy = int(H * .53) + rnd.randint(-30, 30)
    fd.line([(0, fy), (W, fy + rnd.randint(-8, 8))], fill=70, width=5)
    fold = fold.filter(ImageFilter.GaussianBlur(6))
    im = Image.composite(Image.new("RGB", (W, H), (190, 180, 160)), im, fold)
    return im.convert("RGBA")


def badge(d):
    f = F(POP, 32); s = "Rumah Aspirasi · Arridhan Pranoto"
    w = d.textlength(s, font=f); x = (W - w) / 2 - 28
    d.rounded_rectangle((x, 52, x + w + 56, 120), radius=34, fill=BLUE, outline=LB, width=3)
    d.text((x + 28, 62), s, font=f, fill=WHITE)


def masthead(d, meta, i, n):
    y = 150
    d.line([(M, y), (W - M, y)], fill=INK, width=6); d.line([(M, y + 12), (W - M, y + 12)], fill=INK, width=2)
    f = F(PLAY, 104, "Black"); s = "WARTA WARGA"
    d.text(((W - d.textlength(s, font=f)) / 2, y + 18), s, font=f, fill=INK)
    y2 = y + 150
    d.line([(M, y2), (W - M, y2)], fill=INK, width=2)
    fi = F(BITTER, 28, "SemiBold")
    left = meta.get("edisi", ""); right = f"Hal. {i}/{n}"
    mid = meta.get("rubrik", "")
    d.text((M, y2 + 10), left, font=fi, fill=INK)
    rx = W - M - d.textlength(right, font=fi)
    d.text((rx, y2 + 10), right, font=fi, fill=INK)
    if mid:
        d.text((rx - 30 - d.textlength(mid, font=fi), y2 + 10), mid, font=fi, fill=RED)
    d.line([(M, y2 + 54), (W - M, y2 + 54)], fill=INK, width=6); d.line([(M, y2 + 64), (W - M, y2 + 64)], fill=INK, width=2)
    return y2 + 100


def footer(d, i, n):
    y = H - 118
    d.line([(M, y), (W - M, y)], fill=INK, width=2)
    f = F(BITTER, 30, "SemiBold")
    if i < n: d.text((M, y + 18), "simak terus >>" if VIDEO else "bersambung, geser >>", font=f, fill=RED)
    s = "dari warga ke kebijakan"
    d.text((W - M - d.textlength(s, font=f), y + 18), s, font=f, fill=GREY)


def tagbar(d, x, y, text):
    f = F(ANTON, 40); w = d.textlength(text, font=f)
    d.rectangle((x, y, x + w + 40, y + 64), fill=INK)
    d.text((x + 20, y + 6), text, font=f, fill=PAPER)
    return y + 64


def marker_circle(base, box, rnd, col=RED, width=9):
    x0, y0, x1, y1 = box
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    cx, cy, rx, ry = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2 + 26, (y1 - y0) / 2 + 26
    pts = []
    for k in range(0, 400):
        t = k / 360 * 2 * math.pi
        r = 1 + .025 * math.sin(t * 3 + rnd.random())
        pts.append((cx + rx * r * math.cos(t - .3), cy + ry * r * math.sin(t - .3) + k * .05))
    d.line(pts, fill=col + (235,), width=width, joint="curve")
    base.alpha_composite(lay)


def highlight(base, box, rnd):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    x0, y0, x1, y1 = box
    d.polygon([(x0 - 8, y0 + rnd.randint(0, 6)), (x1 + 8, y0 + rnd.randint(-4, 4)),
               (x1 + 4, y1 + rnd.randint(-4, 4)), (x0 - 4, y1 + rnd.randint(0, 6))], fill=HL + (170,))
    base.alpha_composite(lay)


def tick(d, x, y, s=40, col=RED):
    d.line([(x, y + s * .55), (x + s * .38, y + s), (x + s * 1.05, y - s * .15)], fill=col, width=9, joint="curve")


def text_lines(d, x, y, lines, f, fill, gap=1.38):
    lh = int(f.size * gap)
    for l in lines:
        d.text((x, y), l, font=f, fill=fill); y += lh
    return y


def source(d, y, text):
    if not text: return y
    f = F(BITTER_I, 29, "SemiBold Italic")
    li = wrap(d, text, f, W - 2 * M)
    y0 = H - 140 - len(li) * 40
    for k, l in enumerate(li): d.text((M, y0 + k * 40), l, font=f, fill=(80, 74, 66))
    return y0


def headline(d, x, y, text, maxw, start=120, mn=64, maxlines=3, fill=INK):
    f = fit(d, text, ANTON, maxw, start, mn, maxlines)
    li = wrap(d, text, f, maxw)
    for l in li:
        d.text((x, y), l, font=f, fill=fill); y += int(f.size * 1.2)
    return y


# ---------- slide ----------
def s_cover(base, d, sl, meta, i, n, rnd):
    y = masthead(d, meta, i, n)
    fk = F(BITTER, 34, "Bold"); d.text((M, y), sl.get("kicker", "").upper(), font=fk, fill=RED); y += 58
    y = headline(d, M, y, sl["title"], W - 2 * M, 150, 90, 3) + 40
    fs = F(BITTER, 44, "Medium")
    y = text_lines(d, M, y, wrap(d, sl.get("sub", ""), fs, W - 2 * M), fs, INK, 1.34) + 40
    # rubrik iklan baris
    d.line([(M, y), (W - M, y)], fill=INK, width=4)
    fh = F(PLAY, 46, "Black"); d.text((M, y + 10), "IKLAN BARIS", font=fh, fill=INK)
    fh2 = F(BITTER_I, 26); s = "lowongan · contoh fiktif"
    d.text((W - M - d.textlength(s, font=fh2), y + 26), s, font=fh2, fill=GREY)
    y += 78; d.line([(M, y), (W - M, y)], fill=INK, width=2); y += 22
    ads = sl.get("ads", []); colw = (W - 2 * M - 40) / 2
    fa, fb = F(ANTON, 48), F(BITTER, 36, "Medium")
    ybot = H - 250
    cols_y = [y, y]; boxes = []
    for k, (head, body) in enumerate(ads):
        c = k % 2; x = M + c * (colw + 40); yy = cols_y[c]
        li = wrap(d, body, fb, colw - 30)
        hgt = 74 + len(li) * 48 + 26
        if yy + hgt > ybot: continue
        d.rectangle((x, yy, x + colw, yy + hgt), outline=INK, width=4)
        d.text((x + 16, yy + 8), head, font=fa, fill=INK)
        text_lines(d, x + 16, yy + 74, li, fb, INK, 1.32)
        boxes.append((x, yy, x + colw, yy + hgt)); cols_y[c] = yy + hgt + 24
    if 0 <= sl.get("circle", -1) < len(boxes):
        bx = boxes[sl["circle"]]; marker_circle(base, bx, rnd)
        d2 = ImageDraw.Draw(base); fm = F(MARKER, 64)
        note = sl.get("circle_note", "")
        if note:
            ny = max(cols_y) + 40
            d2.text(((W - d2.textlength(note, font=fm)) / 2, ny), note, font=fm, fill=RED)


def s_quiz(base, d, sl, meta, i, n, rnd):
    y = masthead(d, meta, i, n) + 10
    y = tagbar(d, M, y, sl.get("tag", "TEBAK DULU")) + 40
    y = headline(d, M, y, sl["title"], W - 2 * M, 104, 64, 4) + 40
    fo = F(BITTER, 50, "Bold")
    for o in sl["options"]:
        li = wrap(d, o, fo, W - 2 * M - 120)
        hgt = len(li) * 70 + 60
        d.rectangle((M, y, W - M, y + hgt), outline=INK, width=4)
        d.rectangle((M + 18, y + 30, M + 70, y + 82), outline=INK, width=4)
        text_lines(d, M + 100, y + 26, li, fo, INK, 1.38)
        y += hgt + 34
    if sl.get("note"):
        fm = F(MARKER, 58)
        for l in wrap(d, sl["note"], fm, W - 2 * M):
            d.text((M, y + 10), l, font=fm, fill=RED); y += 64


def s_point(base, d, sl, meta, i, n, rnd):
    y = masthead(d, meta, i, n) + 10
    y = tagbar(d, M, y, sl.get("tag", "")) + 34
    x = M
    if sl.get("num"):
        fn = F(PLAY, 230, "Black")
        d.text((M - 6, y - 40), sl["num"], font=fn, fill=RED); x = M + int(d.textlength(sl["num"], font=fn)) + 26
    y = headline(d, x, y, sl["title"], W - M - x, 100, 60, 3) + 20
    y = max(y, y) + 6
    d.line([(M, y), (W - M, y)], fill=INK, width=2); y += 26
    fb = F(BITTER, 47, "Medium")
    body = sl.get("body", "")
    li = wrap(d, body, fb, W - 2 * M)
    # drop cap
    y = text_lines(d, M, y, li, fb, INK, 1.45) + 30
    if sl.get("hl"):
        fh = F(BITTER, 52, "Bold"); hl = wrap(d, sl["hl"], fh, W - 2 * M - 20)
        lh = int(52 * 1.4)
        for k, l in enumerate(hl):
            highlight(base, (M, y + k * lh + 4, M + d.textlength(l, font=fh), y + k * lh + lh - 4), rnd)
        d = ImageDraw.Draw(base)
        y = text_lines(d, M, y, hl, fh, INK, 1.4) + 44
    if sl.get("box"):
        fx = F(BITTER, 42, "SemiBold"); bl = wrap(d, sl["box"], fx, W - 2 * M - 70)
        hgt = len(bl) * 59 + 110
        d.rectangle((M, y, W - M, y + hgt), outline=INK, width=4)
        d.rectangle((M + 10, y + 10, W - M - 10, y + hgt - 10), outline=INK, width=1)
        fl = F(ANTON, 44); d.text((M + 30, y + 20), sl.get("box_title", "CATATAN"), font=fl, fill=RED)
        text_lines(d, M + 30, y + 82, bl, fx, INK, 1.4)
        y += hgt + 20
    source(d, y, sl.get("source"))
    return d


def s_checklist(base, d, sl, meta, i, n, rnd):
    y = masthead(d, meta, i, n) + 10
    y = tagbar(d, M, y, sl.get("tag", "")) + 30
    y = headline(d, M, y, sl["title"], W - 2 * M, 96, 60, 2) + 26
    fi = F(BITTER, 48, "SemiBold")
    top = y; d.rectangle((M, top, W - M, top + 10), fill=INK)  # bingkai digambar setelah tahu tinggi
    y += 34
    for it in sl["items"]:
        li = wrap(d, it, fi, W - 2 * M - 150)
        d.rectangle((M + 34, y + 8, M + 90, y + 64), outline=INK, width=4)
        tick(d, M + 40, y + 8, 52)
        y = text_lines(d, M + 120, y, li, fi, INK, 1.36) + 34
    y += 14
    d.rectangle((M, top, W - M, y), outline=INK, width=5)
    if sl.get("note"):
        fm = F(MARKER, 52); y += 30
        for l in wrap(d, sl["note"], fm, W - 2 * M):
            d.text((M, y), l, font=fm, fill=RED); y += 72
    source(d, y, sl.get("source"))


def s_price(base, d, sl, meta, i, n, rnd):
    y = masthead(d, meta, i, n) + 10
    y = tagbar(d, M, y, sl.get("tag", "")) + 30
    y = headline(d, M, y, sl["title"], W - 2 * M, 96, 60, 2) + 20
    # kotak harga besar ala iklan
    fp = F(ANTON, 230); p = sl["price"]; pw = d.textlength(p, font=fp)
    bx = ((W - pw) / 2 - 50, y + 30, (W + pw) / 2 + 50, y + 360)
    d.rectangle(bx, outline=INK, width=8); d.rectangle((bx[0] + 14, bx[1] + 14, bx[2] - 14, bx[3] - 14), outline=INK, width=2)
    d.text(((W - pw) / 2, y + 50), p, font=fp, fill=INK)
    marker_circle(base, (bx[0] + 10, bx[1] + 10, bx[2] - 10, bx[3] - 10), rnd)
    d = ImageDraw.Draw(base)
    fl = F(BITTER, 42, "Bold"); lab = sl.get("label", "")
    y = bx[3] + 60
    for l in wrap(d, lab, fl, W - 2 * M):
        d.text(((W - d.textlength(l, font=fl)) / 2, y), l, font=fl, fill=RED); y += 48
    y += 20; d.line([(M, y), (W - M, y)], fill=INK, width=2); y += 26
    fb = F(BITTER, 45, "Medium")
    for it in sl.get("lines", []):
        li = wrap(d, it, fb, W - 2 * M - 60)
        d.rectangle((M + 4, y + 20, M + 26, y + 42), fill=RED)
        y = text_lines(d, M + 50, y, li, fb, INK, 1.38) + 26
    source(d, y, sl.get("source"))
    return d


def s_versus(base, d, sl, meta, i, n, rnd):
    y = masthead(d, meta, i, n) + 10
    y = tagbar(d, M, y, sl.get("tag", "")) + 30
    y = headline(d, M, y, sl["title"], W - 2 * M, 96, 60, 2) + 24
    colw = (W - 2 * M - 50) / 2
    fh = F(ANTON, 58); fb = F(BITTER, 41, "Medium")
    xs = (M, M + colw + 50)
    d.text((xs[0], y), "KURANG AMAN", font=fh, fill=RED)
    d.text((xs[1], y), "LEBIH AMAN", font=fh, fill=INK)
    y += 80; top = y
    d.line([(M + colw + 25, top - 90), (M + colw + 25, H - 260)], fill=INK, width=2)
    for c, (items, mark) in enumerate(((sl["bad"], "x"), (sl["good"], "v"))):
        yy = top; x = xs[c]
        for it in items:
            li = wrap(d, it, fb, colw - 56)
            if mark == "x":
                d.line([(x + 4, yy + 8), (x + 34, yy + 38)], fill=RED, width=7); d.line([(x + 34, yy + 8), (x + 4, yy + 38)], fill=RED, width=7)
            else:
                tick(d, x + 2, yy + 4, 34)
            yy = text_lines(d, x + 54, yy, li, fb, INK, 1.36) + 50
    source(d, y, sl.get("source"))


def s_closing(base, d, sl, meta, i, n, rnd):
    y = masthead(d, meta, i, n) + 10
    y = tagbar(d, M, y, sl.get("tag", "SURAT PEMBACA")) + 34
    y = headline(d, M, y, sl["title"], W - 2 * M, 110, 66, 4) + 30
    fo = F(BITTER, 52, "Bold")
    for o in sl.get("options", []):
        li = wrap(d, o, fo, W - 2 * M - 60)
        hgt = len(li) * 72 + 46
        d.rectangle((M, y, W - M, y + hgt), outline=INK, width=3)
        text_lines(d, M + 30, y + 18, li, fo, INK, 1.38); y += hgt + 28
    y += 20
    fc = F(MARKER, 58)
    for l in wrap(d, sl.get("cta", ""), fc, W - 2 * M):
        d.text((M, y), l, font=fc, fill=RED); y += 82


KIND = {"cover": s_cover, "quiz": s_quiz, "point": s_point, "checklist": s_checklist, "price": s_price,
        "versus": s_versus, "closing": s_closing}


VIDEO = False


def main(cfg_path, out):
    global VIDEO
    cfg = json.load(open(cfg_path)); os.makedirs(out, exist_ok=True)
    VIDEO = bool(cfg.get("video"))
    rnd = random.Random(cfg.get("seed", 1)); meta = {"rubrik": cfg.get("rubrik", ""), "edisi": cfg.get("edisi", "")}
    n = len(cfg["slides"]); thumbs = []
    for i, sl in enumerate(cfg["slides"], 1):
        base = paper(rnd); d = ImageDraw.Draw(base)
        KIND[sl["type"]](base, d, sl, meta, i, n, rnd)
        d = ImageDraw.Draw(base); footer(d, i, n); badge(d)
        im = base.convert("RGB")
        im.save(os.path.join(out, f"slide_{i}.jpg"), quality=92); thumbs.append(im)
    cols = min(5, n); rows = math.ceil(n / cols); tw, th = 324, 576
    pv = Image.new("RGB", (cols * tw, rows * th), (0, 0, 0))
    for k, t in enumerate(thumbs): pv.paste(t.resize((tw, th)), ((k % cols) * tw, (k // cols) * th))
    pv.save(os.path.join(out, "preview.jpg"), quality=88)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
