"""
Gaya LAB FORENSIK VIDEO (baru, 17 Des 2026): ruang analisis gelap ala "pemeriksaan video" — latar hitam
kehijauan dengan garis pindai, sudut bidik HUD, panel MONITOR berisi siluet generik (BUKAN wajah tokoh nyata)
yang ditandai titik-titik "jaring wajah" dan garis pindai, label REC + kode waktu, cap vonis miring
(HOAKS / KELIRU / BELUM TERBUKTI / FAKTA), kutipan klaim di kartu "barang bukti", dan daftar temuan.
Cocok untuk cek fakta video/foto viral, deepfake/AI, dan konten "Waspada Penipuan" bertema video palsu.
Aman untuk video slideshow: tidak menulis "geser"/"bersambung".

Pemakaian: python3 -I tools/forensik.py konten.json carousel/YYYY-MM-DD-slug
konten.json:
{
  "seed": 17, "label": "CEK FAKTA",
  "slides": [
    {"type": "cover", "kicker": "...", "title": "judul maks 8 kata", "sub": "...", "verdict": "HOAKS"},
    {"type": "case", "kicker": "KLAIM #1", "claim": "kutipan klaim", "meta": "Beredar di Facebook, 2 Des 2026",
     "verdict": "HOAKS", "facts": ["temuan 1", "temuan 2"], "source": "Liputan6 10/12/2026"},
    {"type": "list", "kicker": "...", "title": "...", "items": [["judul", "isi"], ...], "source": "..."},
    {"type": "closing", "title": "...", "question": "...", "options": ["A ...", "B ..."], "cta": "..."}
  ]
}
Keluaran: slide_1.jpg ... slide_N.jpg + preview.jpg. Cek setiap slide dengan Read.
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
BG = (7, 12, 14)
NEON = (64, 255, 170)
DIM = (30, 70, 60)
WHITE, GREY = (240, 246, 244), (160, 178, 176)
BLUE, LB, YEL = (52, 78, 184), (83, 166, 245), (245, 238, 27)
VERD = {"HOAKS": (232, 40, 56), "KELIRU": (240, 120, 20), "BELUM TERBUKTI": (230, 180, 20),
        "FAKTA": (30, 200, 110), "WASPADA": (240, 120, 20)}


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


def block(d, x, y, text, f, fill, maxw, gap=1.3):
    for ln in wrap(d, text, f, maxw):
        d.text((x, y), ln, font=f, fill=fill); y += int(f.size * gap)
    return y


def fit(d, text, font, maxw, start, minsize, maxlines):
    for s in range(start, minsize - 1, -4):
        f = F(font, s); li = wrap(d, text, f, maxw)
        if len(li) <= maxlines and all(d.textlength(l, font=f) <= maxw for l in li): return f
    return F(font, minsize)


def background(rnd):
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    for y in range(H):
        t = abs(y / H - .45)
        d.line([(0, y), (W, y)], fill=(int(7 + 10 * (1 - t)), int(12 + 20 * (1 - t)), int(14 + 18 * (1 - t))))
    for y in range(0, H, 6): d.line([(0, y), (W, y)], fill=(4, 8, 10))
    for x in range(0, W, 120): d.line([(x, 0), (x, H)], fill=(14, 30, 28))
    for _ in range(900):
        x, y = rnd.randrange(W), rnd.randrange(H); c = rnd.randrange(20, 45)
        d.point((x, y), fill=(c, c + 10, c + 8))
    # sudut bidik HUD
    L, m = 70, 30
    for (x, y, sx, sy) in ((m, m, 1, 1), (W - m, m, -1, 1), (m, H - m, 1, -1), (W - m, H - m, -1, -1)):
        d.line([(x, y), (x + sx * L, y)], fill=NEON, width=5); d.line([(x, y), (x, y + sy * L)], fill=NEON, width=5)
    return im


def badge(d):
    f = F(POP, 30); s = "Rumah Aspirasi · Arridhan Pranoto"
    w = d.textlength(s, font=f); x = (W - w) / 2 - 28
    d.rounded_rectangle((x, 62, x + w + 56, 126), radius=32, fill=BLUE, outline=LB, width=3)
    d.text((x + 28, 72), s, font=f, fill=(255, 255, 255))


def topline(d, label, idx, n, rnd):
    fm = F(MONO, 26)
    d.ellipse((70, 160, 96, 186), fill=(232, 40, 56))
    d.text((108, 157), "REC  " + label.upper(), font=fm, fill=WHITE)
    tc = "00:%02d:%02d:%02d" % (idx, rnd.randrange(60), rnd.randrange(25))
    s = f"{tc}   {idx}/{n}"
    d.text((W - 70 - d.textlength(s, font=fm), 157), s, font=fm, fill=NEON)


def footer(d, source):
    if not source: return
    f = F(POPR, 24); txt = "Sumber: " + source
    lines = wrap(d, txt, f, W - 160)[:3]
    y = H - 70 - len(lines) * 34
    d.line([(70, y - 16), (W - 70, y - 16)], fill=DIM, width=2)
    for ln in lines: d.text((80, y), ln, font=f, fill=GREY); y += 34


def silhouette(im, box, rnd, scan=.55):
    """Monitor berisi siluet manusia generik + jaring titik deteksi."""
    x0, y0, x1, y1 = box
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((x0 - 8, y0 - 8, x1 + 8, y1 + 8), radius=22, fill=(20, 34, 34), outline=NEON, width=3)
    pan = Image.new("RGB", (x1 - x0, y1 - y0), (12, 22, 26)); pd = ImageDraw.Draw(pan)
    pw, ph = pan.size
    for yy in range(ph):
        c = int(18 + 26 * yy / ph); pd.line([(0, yy), (pw, yy)], fill=(c, c + 12, c + 18))
    cx = pw // 2; hr = int(min(pw, ph) * .19); hy = int(ph * .40)
    pd.ellipse((cx - int(hr * 2.3), int(ph * .66), cx + int(hr * 2.3), int(ph * 1.5)), fill=(58, 74, 80))
    pd.rectangle((cx - int(hr * .45), hy + int(hr * .8), cx + int(hr * .45), int(ph * .72)), fill=(58, 74, 80))
    pd.ellipse((cx - int(hr * .85), hy - hr, cx + int(hr * .85), hy + hr), fill=(70, 88, 94))
    pts = []
    for i in range(26):
        a = rnd.uniform(0, 2 * math.pi); r = rnd.uniform(.15, .8)
        pts.append((cx + int(math.cos(a) * hr * .8 * r), hy + int(math.sin(a) * hr * r)))
    for i, p in enumerate(pts):
        q = pts[(i + 3) % len(pts)]; pd.line([p, q], fill=(40, 160, 120), width=1)
    for p in pts: pd.ellipse((p[0] - 4, p[1] - 4, p[0] + 4, p[1] + 4), fill=NEON)
    pd.rectangle((cx - int(hr * 1.05), hy - int(hr * 1.2), cx + int(hr * 1.05), hy + int(hr * 1.2)), outline=YEL, width=3)
    pd.text((cx - int(hr * 1.05), hy - int(hr * 1.2) - 34), "WAJAH: ANALISIS", font=F(MONO, 22), fill=YEL)
    sy = int(ph * scan)
    glow = Image.new("RGBA", pan.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
    for k in range(40): gd.line([(0, sy - k), (pw, sy - k)], fill=(64, 255, 170, max(0, 90 - k * 2)))
    pan = pan.convert("RGBA"); pan.alpha_composite(glow); pan = pan.convert("RGB")
    im.paste(pan, (x0, y0))


def stamp(im, text, cx, cy, size=120, ang=-12):
    col = VERD.get(text.upper(), (232, 40, 56))
    f = F(ANTON, size); tmp = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    tw = tmp.textlength(text.upper(), font=f); pad = 34
    lay = Image.new("RGBA", (int(tw + pad * 2 + 20), int(size * 1.55 + 20)), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    ld.rounded_rectangle((10, 10, lay.width - 10, lay.height - 10), radius=18, outline=col + (255,), width=10)
    ld.text((10 + pad, 10 + size * .12), text.upper(), font=f, fill=col + (255,))
    lay = lay.rotate(ang, expand=True, resample=Image.BICUBIC)
    base = im.convert("RGBA"); base.alpha_composite(lay, (int(cx - lay.width / 2), int(cy - lay.height / 2)))
    im.paste(base.convert("RGB"))


def s_cover(im, s, rnd):
    d = ImageDraw.Draw(im)
    silhouette(im, (110, 230, 970, 900), rnd)
    d = ImageDraw.Draw(im)
    if s.get("verdict"): stamp(im, s["verdict"] + "?", 760, 820, 110, -10)
    d = ImageDraw.Draw(im)
    y = 1000
    d.text((80, y), s.get("kicker", "").upper(), font=F(MONO, 34), fill=NEON); y += 64
    f = fit(d, s["title"], ANTON, W - 160, 150, 90, 3)
    for ln in wrap(d, s["title"].upper(), f, W - 160):
        d.text((80, y), ln, font=f, fill=WHITE); y += int(f.size * 1.08)
    y += 24
    d.rectangle((80, y, 260, y + 10), fill=YEL); y += 40
    y = block(d, 80, y, s.get("sub", ""), F(POPR, 42), GREY, W - 160)
    if s.get("pill"):
        fp = F(POP, 38); tw = d.textlength(s["pill"], font=fp)
        py = max(y + 50, H - 230)
        d.rounded_rectangle((80, py, 80 + tw + 70, py + 84), radius=42, fill=YEL)
        d.text((115, py + 18), s["pill"], font=fp, fill=(10, 14, 20))


def s_case(im, s, rnd):
    d = ImageDraw.Draw(im)
    y = 240
    d.text((80, y), s.get("kicker", "").upper(), font=F(MONO, 34), fill=NEON); y += 66
    # kartu barang bukti
    f = fit(d, "“" + s["claim"] + "”", POP, W - 260, 58, 40, 5)
    lines = wrap(d, "“" + s["claim"] + "”", f, W - 260)
    ch = len(lines) * int(f.size * 1.3) + 190
    d.rounded_rectangle((70, y, W - 70, y + ch), radius=24, fill=(232, 228, 214))
    d.rectangle((70, y, W - 70, y + 64), fill=(200, 192, 170))
    d.text((100, y + 14), "BARANG BUKTI · KLAIM BEREDAR", font=F(MONO, 28), fill=(60, 50, 40))
    yy = y + 90
    for ln in lines: d.text((110, yy), ln, font=f, fill=(24, 24, 30)); yy += int(f.size * 1.3)
    d.text((110, yy + 6), s.get("meta", ""), font=F(POPR, 28), fill=(100, 90, 80))
    y += ch
    d.text((80, y + 60), "VONIS", font=F(MONO, 40), fill=GREY)
    stamp(im, s.get("verdict", "HOAKS"), 420, y + 85, 120, -7)
    d = ImageDraw.Draw(im)
    y += 230
    d.text((80, y), "TEMUAN", font=F(ARCH, 46), fill=YEL); y += 84
    fb = F(POPR, 44)
    facts = s.get("facts", [])
    used = sum(len(wrap(d, x, fb, W - 220)) * int(44 * 1.3) for x in facts)
    gap = max(30, min(80, (H - 300 - y - used) // max(1, len(facts))))
    for fact in facts:
        d.rectangle((84, y + 18, 106, y + 40), fill=NEON)
        y = block(d, 134, y, fact, fb, WHITE, W - 220, 1.3) + gap
    footer(d, s.get("source"))


def s_list(im, s, rnd):
    d = ImageDraw.Draw(im)
    y = 250
    d.text((80, y), s.get("kicker", "").upper(), font=F(MONO, 36), fill=NEON); y += 70
    f = fit(d, s["title"].upper(), ANTON, W - 160, 124, 76, 2)
    for ln in wrap(d, s["title"].upper(), f, W - 160):
        d.text((80, y), ln, font=f, fill=WHITE); y += int(f.size * 1.08)
    y += 50
    items = s.get("items", [])
    ft, fb = F(POP, 50), F(POPR, 42)
    hs = []
    for t, b in items:
        hs.append(len(wrap(d, t, ft, W - 300)) * int(50 * 1.2) + 6 + len(wrap(d, b, fb, W - 300)) * int(42 * 1.3))
    avail = H - 300 - y
    gap = max(50, min(150, (avail - sum(hs)) // max(1, len(items))))
    for i, (t, b) in enumerate(items, 1):
        d.text((80, y - 8), "%02d" % i, font=F(ANTON, 84), fill=NEON)
        yy = block(d, 210, y, t, ft, YEL, W - 300, 1.2)
        yy = block(d, 210, yy + 6, b, fb, WHITE, W - 300, 1.3)
        d.line([(210, yy + gap // 2 - 6), (W - 80, yy + gap // 2 - 6)], fill=DIM, width=2)
        y = yy + gap
    footer(d, s.get("source"))


def s_closing(im, s, rnd):
    d = ImageDraw.Draw(im)
    silhouette(im, (300, 230, 780, 640), rnd, .3)
    d = ImageDraw.Draw(im)
    y = 720
    f = fit(d, s["title"].upper(), ANTON, W - 160, 120, 76, 3)
    for ln in wrap(d, s["title"].upper(), f, W - 160):
        d.text((80, y), ln, font=f, fill=WHITE); y += int(f.size * 1.08)
    y += 30
    y = block(d, 80, y, s.get("question", ""), F(POP, 44), YEL, W - 160, 1.25) + 30
    for o in s.get("options", []):
        d.rounded_rectangle((80, y, W - 80, y + 100), radius=20, outline=NEON, width=4, fill=(14, 30, 28))
        d.text((116, y + 24), o, font=fit(d, o, POP, W - 240, 42, 30, 1), fill=WHITE); y += 128
    y += 20
    block(d, 80, y, s.get("cta", ""), F(POPR, 38), GREY, W - 160)


def main(cfg_path, out):
    cfg = json.load(open(cfg_path)); os.makedirs(out, exist_ok=True)
    rnd = random.Random(cfg.get("seed", 1)); slides = cfg["slides"]; n = len(slides)
    fn = {"cover": s_cover, "case": s_case, "list": s_list, "closing": s_closing}
    thumbs = []
    for i, s in enumerate(slides, 1):
        im = background(rnd); d = ImageDraw.Draw(im)
        badge(d); topline(d, cfg.get("label", "CEK FAKTA"), i, n, rnd)
        fn[s["type"]](im, s, rnd)
        p = os.path.join(out, f"slide_{i}.jpg"); im.save(p, quality=92); thumbs.append(im.resize((270, 480)))
    cols = min(n, 5); rows = math.ceil(n / cols)
    pv = Image.new("RGB", (cols * 270, rows * 480), (0, 0, 0))
    for k, t in enumerate(thumbs): pv.paste(t, ((k % cols) * 270, (k // cols) * 480))
    pv.save(os.path.join(out, "preview.jpg"), quality=85)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
