"""Gaya DENAH / BLUEPRINT (baru, 14 Des 2026): kertas cetak biru (blueprint) biru tua dengan grid halus,
garis putih/cyan ala gambar teknik, gambar bidang tanah dengan garis ukur & patok kuning, kompas utara,
dan "kotak etiket" (title block) gambar teknik di bawah. Judul Anton putih dengan kata kunci kuning (#F5EE1B),
isi DM Sans, label teknis Anonymous Pro (monospace). Cocok untuk topik tanah, rumah, bangunan, PBG/IMB,
sertifikat, tata ruang, drainase, atau proses bertahap yang ingin terlihat "teknis tapi rapi".

Pemakaian: python3 -I tools/denah.py konten.json carousel/YYYY-MM-DD-slug
konten.json:
{
  "seed": 1214, "rubrik": "SUARA WARGA · EDUKASI", "proyek": "SERTIFIKAT TANAH", "tanggal": "14 DES 2026",
  "slides": [
    {"type": "cover", "kicker": "...", "title": "...", "hl": ["KATA", "KUNCI"], "sub": "..."},
    {"type": "point", "tag": "...", "num": "01", "title": "...", "hl": [...], "body": "...",
       "chips": ["...", "..."], "source": "Sumber: ..."},          # chips = daftar pendek berikon centang
    {"type": "cost", "tag": "...", "title": "...", "hl": [...], "price": "Rp250.000", "label": "...",
       "lines": ["..."], "note": "...", "source": "..."},
    {"type": "split", "tag": "...", "title": "...", "hl": [...], "left": ["judul", ["..."]], "right": ["judul", ["..."]],
       "source": "..."},                                         # kiri = ditanggung (cyan), kanan = di luar (kuning)
    {"type": "checklist", "tag": "...", "title": "...", "hl": [...], "items": ["..."], "note": "...", "source": "..."},
    {"type": "quiz", "tag": "TEBAK DULU", "title": "...", "hl": [...], "options": ["A ...", "B ...", "C ..."],
       "answer": "B", "explain": "...", "steps": ["..."], "source": "..."},
    {"type": "closing", "tag": "...", "title": "...", "hl": [...], "options": ["A ...", "B ..."], "cta": "..."}
  ]
}
Cover opsi "road": ["TITIK 1", ...] menggambar denah ruas jalan dengan titik kerusakan (pengganti bidang tanah).
Opsi "video": true di konten.json (28 Des 2026): label "geser >>" diganti "simak >>" untuk video slideshow.
Setiap slide wajib dicek dengan Read (preview.jpg + slide yang padat).
"""
import json, math, os, random, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
GF = "/usr/share/fonts/truetype/google-fonts/"
ANTON = GF + "ofl/anton/Anton-Regular.ttf"
DM = GF + "ofl/dmsans/DMSans[opsz,wght].ttf"
MONO, MONOB = GF + "ofl/anonymouspro/AnonymousPro-Regular.ttf", GF + "ofl/anonymouspro/AnonymousPro-Bold.ttf"
POP = GF + "Poppins-Bold.ttf"
BG1, BG2 = (14, 42, 96), (9, 26, 64)
LINE, CYAN, YEL = (190, 220, 255), (120, 205, 255), (245, 238, 27)
WHITE, BLUE, LB, RED = (255, 255, 255), (52, 78, 184), (83, 166, 245), (255, 110, 96)
M = 72


def F(path, size, wght=None):
    f = ImageFont.truetype(path, size)
    if wght:
        try: f.set_variation_by_axes([14, wght] if "opsz" in path else [wght])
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


def bg(rnd):
    im = Image.new("RGB", (W, H), BG1)
    g = Image.linear_gradient("L").resize((W, H)).rotate(rnd.choice([0, 180]))
    im = Image.composite(Image.new("RGB", (W, H), BG2), im, g)
    n = Image.effect_noise((W, H), 30).convert("RGB"); im = Image.blend(im, n, .04)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); o = ImageDraw.Draw(ov)
    for x in range(0, W, 30): o.line([(x, 0), (x, H)], fill=(160, 200, 255, 16), width=1)
    for y in range(0, H, 30): o.line([(0, y), (W, y)], fill=(160, 200, 255, 16), width=1)
    for x in range(0, W, 150): o.line([(x, 0), (x, H)], fill=(160, 200, 255, 34), width=2)
    for y in range(0, H, 150): o.line([(0, y), (W, y)], fill=(160, 200, 255, 34), width=2)
    o.rectangle((26, 26, W - 26, H - 26), outline=(200, 225, 255, 150), width=3)
    o.rectangle((38, 38, W - 38, H - 38), outline=(200, 225, 255, 70), width=1)
    return Image.alpha_composite(im.convert("RGBA"), ov)


def badge(d):
    f = F(POP, 30); s = "Rumah Aspirasi · Arridhan Pranoto"
    w = d.textlength(s, font=f); x = (W - w) / 2 - 26
    d.rounded_rectangle((x, 62, x + w + 52, 124), radius=31, fill=BLUE, outline=LB, width=3)
    d.text((x + 26, 71), s, font=f, fill=WHITE)


def compass(d, cx, cy, r=46):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=LINE, width=3)
    d.polygon([(cx, cy - r + 6), (cx - 14, cy + 10), (cx, cy), (cx + 14, cy + 10)], fill=YEL)
    d.text((cx - 9, cy - r - 42), "U", font=F(MONOB, 34), fill=LINE)


def titleblock(d, meta, i, n):
    y0, y1 = H - 210, H - 60; x0, x1 = M - 20, W - M + 20
    d.rectangle((x0, y0, x1, y1), outline=LINE, width=3)
    c1, c2 = x0 + 470, x0 + 740
    d.line([(c1, y0), (c1, y1)], fill=LINE, width=2); d.line([(c2, y0), (c2, y1)], fill=LINE, width=2)
    d.line([(c1, y0 + 75), (x1, y0 + 75)], fill=LINE, width=2)
    fs, fb = F(MONO, 22), F(MONOB, 30)
    d.text((x0 + 18, y0 + 14), "PROYEK", font=fs, fill=CYAN)
    pf = F(MONOB, 40); p = meta.get("proyek", "")
    while d.textlength(p, font=pf) > 440 and pf.size > 24: pf = F(MONOB, pf.size - 2)
    d.text((x0 + 18, y0 + 46), p, font=pf, fill=WHITE)
    d.text((x0 + 18, y0 + 102), "dari warga ke kebijakan", font=F(MONO, 26), fill=LINE)
    d.text((c1 + 14, y0 + 10), "TANGGAL", font=fs, fill=CYAN); d.text((c1 + 14, y0 + 36), meta.get("tanggal", ""), font=fb, fill=WHITE)
    d.text((c2 + 14, y0 + 10), "LEMBAR", font=fs, fill=CYAN); d.text((c2 + 14, y0 + 36), f"{i:02d} / {n:02d}", font=fb, fill=WHITE)
    nx = ("simak >>" if meta.get("video") else "geser >>") if i < n else "selesai"
    d.text((c1 + 14, y0 + 92), "SKALA 1:1 · WARGA", font=fs, fill=LINE)
    d.text((c2 + 14, y0 + 88), nx, font=F(MONOB, 34), fill=YEL)


def tag(d, x, y, text):
    f = F(MONOB, 32); w = d.textlength(text, font=f)
    d.rectangle((x, y, x + w + 40, y + 52), fill=YEL)
    d.text((x + 20, y + 8), text, font=f, fill=BG2)
    return y + 52


def headline(d, x, y, text, hl, maxw, start=128, mn=70, maxlines=3):
    hl = {h.upper().strip(",.?!") for h in (hl or [])}
    for s in range(start, mn - 1, -4):
        f = F(ANTON, s); li = wrap(d, text.upper(), f, maxw)
        if len(li) <= maxlines: break
    for line in li:
        cx = x
        for w in line.split():
            col = YEL if w.strip(",.?!") in hl else WHITE
            d.text((cx, y), w, font=f, fill=col); cx += d.textlength(w + " ", font=f)
        y += int(s * 1.2)
    return y + 10


def para(d, x, y, text, size=40, fill=WHITE, maxw=W - 2 * M, wght=500, gap=1.42):
    f = F(DM, size, wght)
    for l in wrap(d, text, f, maxw):
        d.text((x, y), l, font=f, fill=fill); y += int(size * gap)
    return y


def source(d, y, text):
    if not text: return y
    return para(d, M, y, text, 26, LINE, wght=400, gap=1.35)


def dim(d, x0, y0, x1, y1, label, off=40):
    """garis ukur horizontal/vertikal dengan panah dan label"""
    f = F(MONOB, 28)
    if y0 == y1:
        y = y0 - off; d.line([(x0, y), (x1, y)], fill=CYAN, width=2)
        for xx in (x0, x1): d.line([(xx, y - 14), (xx, y + 14)], fill=CYAN, width=2); d.line([(xx, y0 - 6), (xx, y + 4)], fill=CYAN, width=1)
        tw = d.textlength(label, font=f); d.rectangle(((x0 + x1 - tw) / 2 - 10, y - 18, (x0 + x1 + tw) / 2 + 10, y + 18), fill=BG1)
        d.text(((x0 + x1 - tw) / 2, y - 16), label, font=f, fill=CYAN)
    else:
        x = x0 + off; d.line([(x, y0), (x, y1)], fill=CYAN, width=2)
        for yy in (y0, y1): d.line([(x - 14, yy), (x + 14, yy)], fill=CYAN, width=2)
        d.text((x + 16, (y0 + y1) / 2 - 16), label, font=f, fill=CYAN)


def parcel(d, box, rnd, label="BIDANG 01"):
    x0, y0, x1, y1 = box
    j = lambda: rnd.randint(-22, 22)
    pts = [(x0 + j(), y0 + j()), (x1 + j(), y0 + j()), (x1 + j(), y1 + j()), (x0 + j(), y1 + j())]
    for k in range(4):
        a, b = pts[k], pts[(k + 1) % 4]
        segs = 18
        for s in range(0, segs, 2):
            p = (a[0] + (b[0] - a[0]) * s / segs, a[1] + (b[1] - a[1]) * s / segs)
            q = (a[0] + (b[0] - a[0]) * (s + 1.4) / segs, a[1] + (b[1] - a[1]) * (s + 1.4) / segs)
            d.line([p, q], fill=WHITE, width=5)
    # hatch rumah kecil
    hx, hy = (x0 + x1) / 2 - 70, (y0 + y1) / 2 - 40
    d.rectangle((hx, hy, hx + 140, hy + 90), outline=LINE, width=3)
    for t in range(0, 230, 22): d.line([(max(hx, hx + t - 90), min(hy + 90, hy + t)), (min(hx + 140, hx + t), max(hy, hy + t - 140))], fill=(120, 160, 220), width=1)
    d.text(((x0 + x1) / 2 - d.textlength(label, font=F(MONOB, 26)) / 2, hy + 104), label, font=F(MONOB, 26), fill=LINE)
    for (px, py) in pts:   # patok
        d.rectangle((px - 13, py - 13, px + 13, py + 13), fill=YEL, outline=BG2, width=3)
    return pts


def check(d, x, y, s=34, col=YEL):
    d.rectangle((x, y, x + s, y + s), outline=col, width=3)
    d.line([(x + 7, y + s / 2), (x + s / 2 - 2, y + s - 8), (x + s - 5, y + 6)], fill=col, width=5)


def road(d, rnd, labels):
    """Denah ruas jalan miring dengan marka & titik kerusakan (label = daftar nama titik, maks 4)."""
    import math as _m
    x0, y0, x1, y1 = 260, 700, 960, 400   # sumbu jalan
    ang = _m.atan2(y1 - y0, x1 - x0); nx, ny = -_m.sin(ang), _m.cos(ang); hw = 70
    poly = [(x0 + nx * hw, y0 + ny * hw), (x1 + nx * hw, y1 + ny * hw), (x1 - nx * hw, y1 - ny * hw), (x0 - nx * hw, y0 - ny * hw)]
    d.polygon(poly, outline=LINE, fill=(20, 55, 120))
    L = _m.hypot(x1 - x0, y1 - y0)
    for t in range(0, int(L), 60):
        a, b = t / L, min(1, (t + 32) / L)
        d.line([(x0 + (x1 - x0) * a, y0 + (y1 - y0) * a), (x0 + (x1 - x0) * b, y0 + (y1 - y0) * b)], fill=WHITE, width=5)
    f = F(MONOB, 26)
    for k, lab in enumerate(labels[:4]):
        a = (k + 0.6) / (len(labels[:4]) + 0.2); side = 1 if k % 2 else -1
        cx = x0 + (x1 - x0) * a + nx * 30 * side; cy = y0 + (y1 - y0) * a + ny * 30 * side
        rx, ry = rnd.randint(22, 32), rnd.randint(14, 20)
        d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), outline=YEL, width=4)
        lx, ly = cx + nx * 120 * side, cy + ny * 120 * side
        d.line([(cx, cy), (lx, ly)], fill=YEL, width=2)
        tw = d.textlength(lab, font=f); tx = min(max(lx - tw / 2, 60), W - 60 - tw)
        d.rectangle((tx - 8, ly - 4 if side > 0 else ly - 34, tx + tw + 8, ly + 30 if side > 0 else ly), fill=BG2, outline=YEL, width=2)
        d.text((tx, ly if side > 0 else ly - 32), lab, font=f, fill=YEL)


# ---------------------------------------------------------------- slide
def s_cover(base, d, sl, meta, i, n, rnd):
    d.text((M, 170), meta.get("rubrik", ""), font=F(MONOB, 34), fill=CYAN)
    y = tag(d, M, 226, sl.get("kicker", ""))
    if sl.get("road"):  # denah ruas jalan: badan jalan, marka putus-putus, titik kerusakan bertanda
        road(d, rnd, sl["road"])
    else:
        pts = parcel(d, (230, 380, 850, 760), rnd)
        dim(d, pts[0][0], 360, pts[1][0], 360, "12,00 m", off=0)
        dim(d, 870, pts[1][1], 870, pts[2][1], "20,00 m", off=0)
    compass(d, 150, 520)
    y = headline(d, M, 830, sl["title"], sl.get("hl"), W - 2 * M, 136, 90, 4)
    y = para(d, M, y + 24, sl.get("sub", ""), 42, LINE)


def s_point(base, d, sl, meta, i, n, rnd):
    y = tag(d, M, 170, sl.get("tag", ""))
    if sl.get("num"):
        f = F(ANTON, 300); d.text((W - M - d.textlength(sl["num"], font=f), H - 780), sl["num"], font=f, fill=(40, 80, 150))
    y = headline(d, M, y + 40, sl["title"], sl.get("hl"), W - 2 * M - 40, 112, 70, 3)
    d.line([(M, y + 14), (M + 220, y + 14)], fill=YEL, width=6)
    y = para(d, M, y + 46, sl.get("body", ""), 44)
    for c in sl.get("chips", []):
        y += 14; check(d, M, y + 6)
        y = para(d, M + 58, y, c, 44, WHITE, W - 2 * M - 58, 600, 1.3)
    if sl.get("box"):
        y += 30; f = F(DM, 40, 600); li = wrap(d, sl["box"], f, W - 2 * M - 60)
        h = len(li) * 56 + 40
        d.rectangle((M, y, W - M, y + h), outline=YEL, width=3)
        for k, l in enumerate(li): d.text((M + 30, y + 22 + k * 56), l, font=f, fill=YEL)
        y += h
    source(d, max(y + 30, H - 330), sl.get("source", ""))


def s_cost(base, d, sl, meta, i, n, rnd):
    y = tag(d, M, 170, sl.get("tag", ""))
    y = headline(d, M, y + 36, sl["title"], sl.get("hl"), W - 2 * M, 104, 66, 3)
    # kotak harga ala label ukuran
    y += 20; f = F(ANTON, 150); p = sl["price"]; tw = d.textlength(p, font=f)
    d.rectangle((M, y, W - M, y + 300), outline=WHITE, width=4)
    d.rectangle((M + 12, y + 12, W - M - 12, y + 288), outline=LINE, width=1)
    d.text(((W - tw) / 2, y + 30), p, font=f, fill=YEL)
    lf = F(MONOB, 32); lab = sl.get("label", "")
    d.text(((W - d.textlength(lab, font=lf)) / 2, y + 236), lab, font=lf, fill=CYAN)
    y += 340
    d.text((M, y), "UNTUK:", font=F(MONOB, 32), fill=CYAN); y += 50
    for c in sl.get("lines", []):
        check(d, M, y + 6); y = para(d, M + 58, y, c, 44, WHITE, W - 2 * M - 58, 600, 1.3) + 12
    if sl.get("note"): y = para(d, M, y + 20, sl["note"], 40, LINE, wght=500)
    source(d, max(y + 24, H - 330), sl.get("source", ""))


def s_split(base, d, sl, meta, i, n, rnd):
    y = tag(d, M, 170, sl.get("tag", ""))
    y = headline(d, M, y + 36, sl["title"], sl.get("hl"), W - 2 * M, 104, 66, 3) + 20
    for side, col, mark in ((sl["left"], CYAN, "✓"), (sl["right"], YEL, "!")):
        title, items = side
        f = F(DM, 42, 600); rows = []
        for it in items: rows.append(wrap(d, it, f, W - 2 * M - 110))
        h = 90 + sum(len(r) * 56 + 22 for r in rows) + 20
        d.rectangle((M, y, W - M, y + h), outline=col, width=4)
        d.rectangle((M, y, W - M, y + 70), fill=col)
        d.text((M + 26, y + 12), title, font=F(MONOB, 40), fill=BG2)
        yy = y + 96
        for r in rows:
            d.ellipse((M + 26, yy + 4, M + 70, yy + 48), outline=col, width=3)
            d.text((M + 39 if mark == "!" else M + 33, yy + 2), mark, font=F(DM, 34, 800), fill=col)
            for k, l in enumerate(r): d.text((M + 92, yy + k * 56), l, font=f, fill=WHITE)
            yy += len(r) * 56 + 22
        y += h + 34
    source(d, max(y, H - 330), sl.get("source", ""))


def s_checklist(base, d, sl, meta, i, n, rnd):
    y = tag(d, M, 170, sl.get("tag", ""))
    y = headline(d, M, y + 36, sl["title"], sl.get("hl"), W - 2 * M, 104, 66, 2) + 16
    for k, it in enumerate(sl["items"], 1):
        d.text((M, y + 2), f"{k:02d}", font=F(MONOB, 38), fill=CYAN)
        check(d, M + 66, y + 4, 38)
        y = para(d, M + 126, y, it, 43, WHITE, W - 2 * M - 126, 600, 1.28) + 22
        d.line([(M + 126, y - 6), (W - M, y - 6)], fill=(80, 120, 190), width=1)
    if sl.get("note"): y = para(d, M, y + 22, sl["note"], 40, YEL, wght=600)
    source(d, max(y + 20, H - 330), sl.get("source", ""))


def s_quiz(base, d, sl, meta, i, n, rnd):
    y = tag(d, M, 170, sl.get("tag", "TEBAK DULU"))
    y = headline(d, M, y + 36, sl["title"], sl.get("hl"), W - 2 * M, 92, 60, 4) + 10
    for o in sl["options"]:
        right = o.strip().startswith(sl.get("answer", "#"))
        col = YEL if right else LINE
        f = F(DM, 41, 700 if right else 500); li = wrap(d, o, f, W - 2 * M - 60); h = len(li) * 54 + 30
        d.rectangle((M, y, W - M, y + h), outline=col, width=4 if right else 2)
        for k, l in enumerate(li): d.text((M + 28, y + 14 + k * 54), l, font=f, fill=YEL if right else WHITE)
        y += h + 16
    y = para(d, M, y + 14, sl.get("explain", ""), 40, WHITE, wght=500)
    for s in sl.get("steps", []):
        y += 6; d.text((M, y), "→", font=F(DM, 36, 800), fill=CYAN)
        y = para(d, M + 50, y, s, 40, WHITE, W - 2 * M - 50, 600, 1.3)
    source(d, max(y + 20, H - 330), sl.get("source", ""))


def s_closing(base, d, sl, meta, i, n, rnd):
    y = tag(d, M, 170, sl.get("tag", ""))
    y = headline(d, M, y + 40, sl["title"], sl.get("hl"), W - 2 * M, 120, 76, 3) + 30
    for o in sl.get("options", []):
        f = F(DM, 42, 700); d.rectangle((M, y, W - M, y + 92), outline=WHITE, width=3)
        d.rectangle((M, y, M + 92, y + 92), fill=YEL)
        d.text((M + 30, y + 16), o[0], font=F(ANTON, 52), fill=BG2)
        d.text((M + 120, y + 20), o[2:].strip(), font=f, fill=WHITE); y += 112
    compass(d, W - M - 60, H - 330)
    para(d, M, y + 30, sl.get("cta", ""), 44, YEL, W - 2 * M - 150, 700)


KIND = {"cover": s_cover, "point": s_point, "cost": s_cost, "split": s_split, "checklist": s_checklist,
        "quiz": s_quiz, "closing": s_closing}


def main(cfg_path, out):
    cfg = json.load(open(cfg_path)); os.makedirs(out, exist_ok=True)
    rnd = random.Random(cfg.get("seed", 1)); meta = {k: cfg.get(k, "") for k in ("rubrik", "proyek", "tanggal", "video")}
    n = len(cfg["slides"]); thumbs = []
    for i, sl in enumerate(cfg["slides"], 1):
        base = bg(rnd); d = ImageDraw.Draw(base)
        KIND[sl["type"]](base, d, sl, meta, i, n, rnd)
        d = ImageDraw.Draw(base); titleblock(d, meta, i, n); badge(d)
        im = base.convert("RGB"); im.save(os.path.join(out, f"slide_{i}.jpg"), quality=92); thumbs.append(im)
    cols = min(4, n); rows = math.ceil(n / cols); tw, th = 324, 576
    pv = Image.new("RGB", (cols * tw, rows * th), (0, 0, 0))
    for k, t in enumerate(thumbs): pv.paste(t.resize((tw, th)), ((k % cols) * tw, (k // cols) * th))
    pv.save(os.path.join(out, "preview.jpg"), quality=88)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
