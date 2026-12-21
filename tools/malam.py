"""Gaya RUMAH MALAM / GANTUNGAN PINTU (baru, 21 Des 2026): langit malam navy bergradasi dengan bintang & bulan
sabit bercahaya, deretan siluet rumah dengan jendela menyala di bawah, dan kartu GANTUNGAN PINTU (door hanger)
berlubang yang digantung tali dari paku, berisi satu tips per slide. Angka besar spidol (Permanent Marker),
judul Anton, isi Fira Sans, catatan tangan Caveat. Cocok untuk tips keamanan rumah/lingkungan, edisi libur,
checklist sebelum bepergian. Tanpa tulisan "geser" (dibuat untuk video slideshow).

Pemakaian: python3 -I tools/malam.py konten.json carousel/YYYY-MM-DD-slug
konten.json:
{
  "seed": 21, "series": "SUARA WARGA · EDISI LIBUR",
  "slides": [
    {"type": "cover", "kicker": "...", "title": "Judul hook", "hl": ["kata kuning"], "sub": "...", "door": "PERGI 7 HARI"},
    {"type": "tip", "num": "01", "title": "...", "body": "...", "note": "catatan tangan (opsional)",
     "source": "Sumber: ...", "color": "yellow|white|blue"},
    {"type": "versus", "title": "...", "bad_label": "KURANG AMAN", "bad": "...", "good_label": "LEBIH AMAN",
     "good": "...", "source": "..."},
    {"type": "closing", "title": "...", "options": ["A ...", "B ...", "C ...", "D ..."], "cta": "..."}
  ]
}
Teks otomatis mengecil bila terlalu panjang. Area aman TikTok: konten di y 150-1560, x 60-1000.
Menghasilkan slide_N.jpg dan preview.jpg di folder keluaran.
"""
import json, math, os, random, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
HERE = os.path.dirname(os.path.abspath(__file__))
GF = "/usr/share/fonts/truetype/google-fonts/"; O = GF + "ofl/"
def _find(n):
    for r, _, fs in os.walk(O):
        if n in fs: return os.path.join(r, n)
    return GF + "Poppins-Bold.ttf"
ANT = _find("Anton-Regular.ttf"); FB = _find("FiraSans-Bold.ttf"); FM = _find("FiraSans-Medium.ttf")
FK = _find("FiraSans-Black.ttf"); POP = GF + "Poppins-Bold.ttf"
CAV = os.path.join(HERE, "fonts", "Caveat.ttf"); MARK = os.path.join(HERE, "fonts", "PermanentMarker-Regular.ttf")
BLUE, LB, YEL, NAVY = (52, 78, 184), (83, 166, 245), (245, 238, 27), (14, 22, 58)
RED, GREEN, WHITE, INK, GREY = (214, 38, 48), (28, 150, 88), (255, 255, 255), (20, 22, 34), (96, 100, 116)
CARD = {"yellow": (250, 234, 70), "white": (250, 249, 244), "blue": (196, 226, 255)}

def F(p, s, var=None):
    f = ImageFont.truetype(p, s)
    if var:
        try: f.set_variation_by_name(var)
        except Exception: pass
    return f
def wrap(d, t, f, mw):
    out, cur = [], ""
    for w in str(t).split():
        x = (cur + " " + w).strip()
        if d.textlength(x, font=f) <= mw: cur = x
        else:
            if cur: out.append(cur)
            cur = w
    return out + ([cur] if cur else [])
def fit(d, t, p, s, mw, mh, lh=1.18, mn=24):
    while s > mn:
        f = F(p, s); li = wrap(d, t, f, mw)
        if len(li) * s * lh <= mh and all(d.textlength(l, font=f) <= mw for l in li): return f, li
        s -= 2
    f = F(p, mn); return f, wrap(d, t, f, mw)

def sky(rnd, lit=0.45, moon=True):
    im = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(im)
    top, bot = (6, 10, 34), (40, 58, 132)
    for y in range(H):
        t = min(1, y / 1500)
        d.line([(0, y), (W, y)], fill=tuple(int(top[k] + (bot[k] - top[k]) * t) for k in range(3)))
    for _ in range(170):
        x, y = rnd.randint(0, W), rnd.randint(0, 1300); r = rnd.choice([1, 1, 1, 2, 2, 3])
        a = rnd.randint(120, 255); d.ellipse((x - r, y - r, x + r, y + r), fill=(a, a, min(255, a + 20)))
    # bulan sabit bercahaya
    mx, my = rnd.choice([(880, 300), (190, 320), (900, 360)]) if moon else (930, 1330)
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
    gd.ellipse((mx - 170, my - 170, mx + 170, my + 170), fill=(255, 240, 150, 60))
    glow = glow.filter(ImageFilter.GaussianBlur(60)); im = Image.alpha_composite(im.convert("RGBA"), glow)
    d = ImageDraw.Draw(im)
    d.ellipse((mx - 70, my - 70, mx + 70, my + 70), fill=(255, 244, 190))
    for k in range(5): d.ellipse((mx - 30 + k * 13, my - 25 + k * 9, mx - 8 + k * 13, my - 3 + k * 9), fill=(236, 224, 170))
    # deretan rumah
    x = -40; dark = (7, 10, 26)
    while x < W:
        w = rnd.randint(170, 260); h = rnd.randint(110, 200); base = 1920
        y0 = 1700 - h + rnd.randint(0, 50)
        d.rectangle((x, y0, x + w, base), fill=dark)
        d.polygon([(x - 18, y0), (x + w // 2, y0 - rnd.randint(70, 120)), (x + w + 18, y0)], fill=dark)
        for wx in range(x + 28, x + w - 50, 74):
            for wy in range(y0 + 30, 1900, 90):
                on = rnd.random() < lit
                d.rectangle((wx, wy, wx + 42, wy + 52), fill=(255, 214, 90) if on else (24, 30, 58))
                if on: d.line([(wx + 21, wy), (wx + 21, wy + 52)], fill=(200, 150, 50), width=3)
        x += w + rnd.randint(10, 40)
    return im

def badge(d):
    f = F(POP, 32); s = "Rumah Aspirasi · Arridhan Pranoto"
    w = d.textlength(s, font=f); x = (W - w) / 2
    d.rounded_rectangle((x - 28, 70, x + w + 28, 136), radius=33, fill=BLUE, outline=LB, width=3)
    d.text((x, 79), s, font=f, fill=WHITE)

def label(d, text, cx, y, bg=YEL, fg=INK, size=30, font=None):
    f = F(font or FK, size); w = d.textlength(text, font=f)
    d.rounded_rectangle((cx - w / 2 - 24, y, cx + w / 2 + 24, y + size + 26), radius=(size + 26) // 2, fill=bg)
    d.text((cx - w / 2, y + 10), text, font=f, fill=fg)

def dots(d, i, n):
    gap = 30; x0 = W / 2 - (n - 1) * gap / 2
    for k in range(n):
        r = 9 if k + 1 == i else 6
        d.ellipse((x0 + k * gap - r, 1585 - r, x0 + k * gap + r, 1585 + r), fill=YEL if k + 1 == i else (150, 160, 200))

def base(cfg, i, n, rnd, lit=0.32, moon=True):
    im = sky(rnd, lit, moon); d = ImageDraw.Draw(im); badge(d)
    label(d, f"{cfg['series']} · {i:02d}/{n:02d}", W // 2, 160, bg=(255, 255, 255), fg=NAVY, size=28)
    return im

def hanger(w, h, color, rnd):
    """Kartu gantungan pintu: persegi panjang membulat dengan lubang di atas + celah."""
    c = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=44, fill=color + (255,))
    for _ in range(900):  # tekstur kertas
        x, y = rnd.randint(10, w - 10), rnd.randint(10, h - 10)
        k = rnd.randint(-14, 6); d.point((x, y), fill=tuple(max(0, min(255, v + k)) for v in color) + (255,))
    hx = w // 2
    d.ellipse((hx - 62, 46, hx + 62, 170), fill=(0, 0, 0, 0))
    d.rectangle((hx - 8, 0, hx + 8, 60), fill=(0, 0, 0, 0))
    d.ellipse((hx - 62, 46, hx + 62, 170), outline=tuple(int(v * .82) for v in color) + (255,), width=4)
    return c

def hang(im, card, cx, top, ang):
    d = ImageDraw.Draw(im)
    nail = (cx, top - 40)
    d.line([nail, (cx - 50, top + 100)], fill=(220, 220, 230), width=4)
    d.line([nail, (cx + 50, top + 100)], fill=(220, 220, 230), width=4)
    r = card.rotate(ang, resample=Image.BICUBIC, expand=True)
    sh = Image.new("RGBA", r.size, (0, 0, 0, 0)); sh.paste((0, 0, 0, 140), mask=r.split()[3])
    sh = sh.filter(ImageFilter.GaussianBlur(18))
    im.alpha_composite(sh, (int(cx - r.width / 2 + 14), int(top + 22)))
    im.alpha_composite(r, (int(cx - r.width / 2), int(top)))
    d = ImageDraw.Draw(im)
    d.ellipse((nail[0] - 14, nail[1] - 14, nail[0] + 14, nail[1] + 14), fill=(190, 190, 200), outline=(90, 90, 100), width=3)

def tick(d, x, y, sz, col, w=7):
    d.line([(x, y + sz * .55), (x + sz * .38, y + sz * .9), (x + sz, y + sz * .1)], fill=col, width=w, joint="curve")
def cross(d, x, y, sz, col, w=9):
    d.line([(x, y), (x + sz, y + sz)], fill=col, width=w); d.line([(x + sz, y), (x, y + sz)], fill=col, width=w)

def draw_lines(d, li, f, x, y, fill, lh=1.24):
    for l in li: d.text((x, y), l, font=f, fill=fill); y += int(f.size * lh)
    return y

def hl_title(d, text, hl, x, y, mw, mh, size, color=WHITE, hlc=YEL):
    f, li = fit(d, text.upper(), ANT, size, mw, mh, lh=1.08, mn=60)
    hls = {h.upper() for h in (hl or [])}
    for l in li:
        lw = d.textlength(l, font=f); xx = x + (mw - lw) / 2
        for wd in l.split():
            c = hlc if wd.strip("?!.,") in hls else color
            d.text((xx, y), wd, font=f, fill=c); xx += d.textlength(wd + " ", font=f)
        y += int(f.size * 1.08)
    return y

def s_cover(cfg, s, i, n, rnd):
    im = base(cfg, i, n, rnd, lit=0.6, moon=False); d = ImageDraw.Draw(im)
    if s.get("kicker"): label(d, s["kicker"], W // 2, 250, bg=RED, fg=WHITE, size=32)
    y = hl_title(d, s["title"], s.get("hl"), 60, 340, 960, 420, 132) + 40
    if s.get("sub"):
        f, li = fit(d, s["sub"], FB, 46, 860, 220, lh=1.22, mn=28)
        bh = len(li) * int(f.size * 1.22) + 44
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
        od.rounded_rectangle((80, y, W - 80, y + bh), radius=26, fill=(8, 12, 34, 210), outline=(83, 166, 245, 255), width=3)
        im.alpha_composite(ov); d = ImageDraw.Draw(im); yy = y + 22
        for l in li:
            d.text(((W - d.textlength(l, font=f)) / 2, yy), l, font=f, fill=WHITE); yy += int(f.size * 1.22)
        y += bh
    # rumah besar gelap dengan gantungan di pintu
    hx, hy, hw = W // 2, max(y + 170, 960), 600
    d.polygon([(hx - hw // 2 - 40, hy), (hx, hy - 150), (hx + hw // 2 + 40, hy)], fill=(16, 22, 52), outline=LB)
    d.rectangle((hx - hw // 2, hy, hx + hw // 2, 1560), fill=(16, 22, 52), outline=LB, width=4)
    for wx in (hx - hw // 2 + 50, hx + hw // 2 - 170):
        d.rectangle((wx, hy + 60, wx + 120, hy + 180), fill=(30, 38, 74), outline=(70, 90, 150), width=4)
        d.line([(wx + 60, hy + 60), (wx + 60, hy + 180)], fill=(70, 90, 150), width=4)
    dx = hx - 90; d.rectangle((dx, hy + 110, dx + 180, 1560), fill=(92, 60, 36), outline=(150, 110, 70), width=5)
    d.ellipse((dx + 140, hy + 290, dx + 158, hy + 308), fill=YEL)
    tag = Image.new("RGBA", (170, 230), (0, 0, 0, 0)); td = ImageDraw.Draw(tag)
    td.rounded_rectangle((0, 0, 169, 229), radius=22, fill=(250, 234, 70, 255))
    td.ellipse((55, 14, 115, 74), fill=(0, 0, 0, 0))
    f, li = fit(td, s.get("door", "KOSONG"), MARK, 44, 150, 140, lh=1.05, mn=24)
    draw_lines(td, li, f, 12, 84, RED, 1.05)
    tag = tag.rotate(-6, resample=Image.BICUBIC, expand=True)
    im.alpha_composite(tag, (dx + 5, hy + 135)); d = ImageDraw.Draw(im)
    dots(d, i, n); return im

def s_tip(cfg, s, i, n, rnd):
    im = base(cfg, i, n, rnd); col = CARD.get(s.get("color", "yellow"), CARD["yellow"])
    cw = 880
    def render(ch, draw=True):
        c = hanger(cw, ch, col, random.Random(cfg.get("seed", 1) + i)); d = ImageDraw.Draw(c)
        d.text((60, 70), s.get("num", ""), font=F(MARK, 120), fill=RED)
        f, li = fit(d, s["title"].upper(), ANT, 108, cw - 120, 360, lh=1.06, mn=56)
        y = draw_lines(d, li, f, 60, 220, INK, 1.06) + 26
        d.line([(60, y), (cw - 60, y)], fill=INK, width=4); y += 34
        f, li = fit(d, s["body"], FM, 54, cw - 120, 640, lh=1.26, mn=30)
        y = draw_lines(d, li, f, 60, y, INK, 1.26) + 18
        if s.get("note"):
            fn, ln = fit(d, s["note"], CAV, 66, cw - 190, 140, lh=1.0, mn=36)
            tick(d, 62, y + 14, 44, BLUE); y = draw_lines(d, ln, fn, 130, y, BLUE, 1.0) + 10
        if s.get("source"):
            fs, ls = fit(d, s["source"], FM, 30, cw - 120, 110, lh=1.2, mn=20)
            y = draw_lines(d, ls, fs, 60, y + 24, GREY, 1.2)
        return c, y + 50
    _, need = render(1600)
    c, _ = render(min(1240, max(760, int(need))))
    hang(im, c, W // 2, 300, rnd.choice([-2.2, 1.8, -1.2, 2.4]))
    d = ImageDraw.Draw(im); dots(d, i, n); return im

def s_versus(cfg, s, i, n, rnd):
    im = base(cfg, i, n, rnd, moon=False); d = ImageDraw.Draw(im)
    y = hl_title(d, s["title"], s.get("hl"), 60, 250, 960, 260, 104) + 20
    blocks = [(s.get("bad_label", "KURANG AMAN"), s["bad"], (255, 228, 230), RED, "✕"),
              (s.get("good_label", "LEBIH AMAN"), s["good"], (222, 248, 232), GREEN, "✓")]
    avail = 1500 - y - (90 if s.get("source") else 0); bh = (avail - 40) // 2
    for k, (lab, txt, bg, ac, ic) in enumerate(blocks):
        c = Image.new("RGBA", (900, bh), (0, 0, 0, 0)); cd = ImageDraw.Draw(c)
        cd.rounded_rectangle((0, 0, 899, bh - 1), radius=36, fill=bg + (255,), outline=ac + (255,), width=6)
        cd.ellipse((40, 40, 140, 140), fill=ac)
        (cross(cd, 66, 66, 48, WHITE) if ic == "✕" else tick(cd, 62, 66, 56, WHITE, 10))
        cd.text((170, 58), lab, font=F(ANT, 64), fill=ac)
        f, li = fit(cd, txt, CAV if k == 0 else FB, 64 if k == 0 else 46, 800, bh - 200, lh=1.18, mn=28)
        draw_lines(cd, li, f, 50, 170, INK, 1.18)
        r = c.rotate(-1.5 if k == 0 else 1.2, resample=Image.BICUBIC, expand=True)
        im.alpha_composite(r, ((W - r.width) // 2, y)); y += bh + 40
    d = ImageDraw.Draw(im)
    if s.get("source"):
        f, li = fit(d, s["source"], FM, 28, 900, 80, lh=1.2, mn=20); draw_lines(d, li, f, 90, y, (210, 216, 240), 1.2)
    dots(d, i, n); return im

def s_closing(cfg, s, i, n, rnd):
    im = base(cfg, i, n, rnd, lit=0.75); cw, ch = 880, 1200
    c = hanger(cw, ch, CARD["white"], rnd); d = ImageDraw.Draw(c)
    y = 200
    f, li = fit(d, s["title"].upper(), ANT, 96, cw - 120, 330, lh=1.06, mn=54)
    y = draw_lines(d, li, f, 60, y, INK, 1.06) + 30
    cols = [(250, 234, 70), (196, 226, 255), (255, 214, 224), (206, 244, 214)]
    for k, o in enumerate(s.get("options", [])[:4]):
        d.rounded_rectangle((60, y, cw - 60, y + 108), radius=26, fill=cols[k % 4], outline=INK, width=3)
        fo, lo = fit(d, o, FB, 44, cw - 180, 90, lh=1.1, mn=26)
        yy = y + (108 - len(lo) * int(fo.size * 1.1)) / 2
        draw_lines(d, lo, fo, 90, yy, INK, 1.1); y += 128
    if s.get("cta"):
        fc, lc = fit(d, s["cta"], CAV, 64, cw - 120, ch - y - 40, lh=1.05, mn=34)
        draw_lines(d, lc, fc, 60, y + 10, BLUE, 1.05)
    hang(im, c, W // 2, 290, -1.4)
    d = ImageDraw.Draw(im); dots(d, i, n); return im

R = {"cover": s_cover, "tip": s_tip, "versus": s_versus, "closing": s_closing}

def main():
    cfg = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
    rnd = random.Random(cfg.get("seed", 1)); sl = cfg["slides"]; n = len(sl); ims = []
    for i, s in enumerate(sl, 1):
        im = R[s["type"]](cfg, s, i, n, rnd).convert("RGB")
        im.save(os.path.join(out, f"slide_{i}.jpg"), quality=92); ims.append(im)
    th = [x.resize((270, 480)) for x in ims]; cols = 4; rows = math.ceil(n / cols)
    pv = Image.new("RGB", (cols * 270 + (cols + 1) * 10, rows * 480 + (rows + 1) * 10), (30, 30, 30))
    for k, t in enumerate(th): pv.paste(t, (10 + (k % cols) * 280, 10 + (k // cols) * 490))
    pv.save(os.path.join(out, "preview.jpg"), quality=88); print("ok", n, "slide ->", out)

if __name__ == "__main__":
    main()
