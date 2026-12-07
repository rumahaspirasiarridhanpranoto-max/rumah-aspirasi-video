"""Gaya PAPAN ASPIRASI (papan gabus): latar papan gabus cokelat bertekstur, kertas tempel (sticky note)
kuning/biru/merah muda berisi kutipan komentar warga (ditulis tangan, font Caveat), payung paku pin,
judul Anton di atas pita kertas putih yang dimiringkan, kartu indeks putih berkop biru untuk fakta/sumber,
selotip hitam untuk label, angka "± N komentar" bergaya spidol merah (Permanent Marker).
Dibuat untuk seri Senin "Suara Warga Minggu Ini" (dipakai pertama 7 Des 2026). Kutipan komentar
WAJIB disamarkan (tanpa nama akun) dan diringkas tanpa mengubah maknanya; jangan kutip komentar yang
mengajak melanggar hukum atau menyerang pihak tertentu.

Pemakaian: python3 -I tools/suara.py konten.json carousel/YYYY-MM-DD-slug
konten.json:
{
  "seed": 7, "series": "SUARA WARGA MINGGU INI", "date": "7 DES 2026",
  "slides": [
    {"type": "cover", "kicker": "...", "title": "Judul hook", "hl": ["kata", "merah"], "sub": "...",
     "notes": ["kutipan 1", "kutipan 2", "kutipan 3"]},
    {"type": "voice", "rank": "1", "count": "± 120 komentar", "title": "keluhan", "hl": ["kata"],
     "notes": ["kutipan", "kutipan"], "fact_title": "YANG PERLU DIKETAHUI", "fact": "...", "source": "..."},
    {"type": "channels", "title": "...", "hl": [], "items": [["nama kanal", "detail"], ...], "note": "..."},
    {"type": "closing", "title": "...", "hl": [], "options": ["1 ...", "2 ...", "3 ...", "4 ..."], "cta": "..."}
  ]
}
Teks otomatis mengecil bila terlalu panjang. Area aman TikTok: konten di y 150-1560, x 60-1000.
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
RED, WHITE, INK, GREY = (214, 38, 48), (255, 255, 255), (20, 22, 34), (110, 112, 124)
NOTE_COLORS = [(255, 236, 92), (160, 210, 255), (255, 182, 200), (190, 240, 170), (255, 210, 130)]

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
def fit(d, t, p, s, mw, mh, lh=1.18, mn=24, var=None):
    while s > mn:
        f = F(p, s, var); li = wrap(d, t, f, mw)
        if len(li) * s * lh <= mh and all(d.textlength(l, font=f) <= mw for l in li): return f, li
        s -= 2
    f = F(p, mn, var); return f, wrap(d, t, f, mw)

def cork(rnd):
    base = Image.new("RGB", (W, H), (184, 136, 86))
    n = Image.effect_noise((W, H), 60).convert("RGB")
    im = Image.blend(base, n, .16)
    d = ImageDraw.Draw(im)
    for _ in range(5200):  # butiran gabus
        x, y = rnd.randint(0, W), rnd.randint(0, H); r = rnd.choice([1, 1, 2, 2, 3])
        c = rnd.choice([(140, 98, 58), (120, 82, 46), (214, 170, 118), (160, 114, 70)])
        d.ellipse((x - r, y - r, x + r, y + r), fill=c)
    im = im.filter(ImageFilter.GaussianBlur(.6))
    v = Image.new("L", (W, H), 0); vd = ImageDraw.Draw(v)
    for k in range(40):
        a = int(150 * (1 - k / 40)); vd.rectangle((k * 9, k * 12, W - k * 9, H - k * 12), outline=a, width=12)
    v = v.filter(ImageFilter.GaussianBlur(40))
    im = Image.composite(Image.new("RGB", (W, H), (40, 22, 10)), im, v.point(lambda p: int(p * .75)))
    return im

def paste(im, card, cx, cy, ang, shadow=True):
    r = card.rotate(ang, resample=Image.BICUBIC, expand=True)
    x, y = int(cx - r.width / 2), int(cy - r.height / 2)
    if shadow:
        a = r.split()[3].point(lambda p: int(p * .55))
        sh = Image.new("RGBA", r.size, (30, 16, 6, 0)); sh.putalpha(a); sh = sh.filter(ImageFilter.GaussianBlur(14))
        im.paste(sh, (x + 10, y + 16), sh)
    im.paste(r, (x, y), r)

def pin(d, x, y, c=RED):
    d.ellipse((x - 20, y - 18 + 8, x + 22, y + 26), fill=(60, 30, 10))
    d.ellipse((x - 20, y - 20, x + 20, y + 20), fill=c)
    d.ellipse((x - 9, y - 13, x + 3, y - 3), fill=(255, 255, 255))

def sticky(text, w, h, color, who="komentar warga", size=58):
    c = Image.new("RGBA", (w, h), color + (255,)); d = ImageDraw.Draw(c)
    d.polygon([(w - 60, h), (w, h - 60), (w, h)], fill=tuple(max(0, v - 45) for v in color) + (255,))
    f, li = fit(d, "“" + text + "”", CAV, size, w - 70, h - 120, lh=1.05, var="Bold")
    y = 50
    for l in li: d.text((36, y), l, font=f, fill=INK); y += int(f.size * 1.05)
    fw = F(FB, 24); d.text((36, h - 52), "— " + who, font=fw, fill=(70, 70, 80))
    return c

def strip(d0, text, hl, w, size=118, mh=330, color=WHITE):
    tmp = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    f, li = fit(tmp, text.upper(), ANT, size, w - 80, mh, lh=1.08, mn=50)
    h = int(len(li) * f.size * 1.08) + 70
    c = Image.new("RGBA", (w, h), color + (255,)); d = ImageDraw.Draw(c)
    hls = {x.upper() for x in (hl or [])}; y = 32
    for l in li:
        x = 40
        for wd in l.split():
            clean = wd.strip(".,!?“”\"':;")
            d.text((x, y), wd, font=f, fill=RED if clean in hls else INK)
            x += d.textlength(wd + " ", font=f)
        y += int(f.size * 1.08)
    return c

def tape(im, text, cx, cy, ang=-2, bg=(18, 18, 22), fg=YEL, size=34, font=None):
    tmp = ImageDraw.Draw(Image.new("RGB", (10, 10))); f = F(font or FK, size)
    w = int(tmp.textlength(text, font=f)) + 70
    c = Image.new("RGBA", (w, size + 40), bg + (255,)); d = ImageDraw.Draw(c)
    d.text((35, 14), text, font=f, fill=fg)
    for k in range(0, w, 14): d.line([(k, 0), (k + 7, 0)], fill=(0, 0, 0, 0), width=4)
    paste(im, c, cx, cy, ang)

def index_card(title, body, source, w, h, size=46):
    c = Image.new("RGBA", (w, h), (252, 251, 246, 255)); d = ImageDraw.Draw(c)
    d.rectangle((0, 0, w, 96), fill=BLUE)
    d.text((40, 24), title, font=F(FK, 40), fill=WHITE)
    for y in range(170, h - 20, 58): d.line([(30, y), (w - 30, y)], fill=(208, 222, 245), width=2)
    d.line([(90, 96), (90, h)], fill=(240, 170, 170), width=2)
    hsrc = 70 if source else 10
    f, li = fit(d, body, FM, size, w - 150, h - 150 - hsrc, lh=1.28, mn=26)
    y = 124
    for l in li: d.text((112, y), l, font=f, fill=INK); y += int(f.size * 1.28)
    if source:
        fs, ls = fit(d, "Sumber: " + source, FM, 26, w - 150, 64, lh=1.2, mn=20)
        yy = h - 30 - len(ls) * int(fs.size * 1.2)
        for l in ls: d.text((112, yy), l, font=fs, fill=GREY); yy += int(fs.size * 1.2)
    return c

def badge(d):
    f = F(POP, 32); s = "Rumah Aspirasi · Arridhan Pranoto"
    w = d.textlength(s, font=f); x = (W - w) / 2
    d.rounded_rectangle((x - 28, 70, x + w + 28, 136), radius=33, fill=BLUE, outline=LB, width=3)
    d.text((x, 79), s, font=f, fill=WHITE)

def foot(im, i, n, rnd):
    d = ImageDraw.Draw(im); f = F(FK, 32)
    if i < n:
        s = "geser →"; w = d.textlength(s, font=f)
        d.rounded_rectangle((W - 90 - w - 30, 1574, W - 90, 1636), radius=31, fill=(18, 18, 22))
        d.text((W - 90 - w - 15, 1585), s, font=f, fill=YEL)

def base(cfg, i, n, rnd):
    im = cork(rnd).convert("RGBA"); d = ImageDraw.Draw(im); badge(d)
    tape(im, f"{cfg['series']} · {i:02d}/{n:02d}", W // 2, 200, ang=rnd.choice([-1.5, 1.2, -0.8]), size=30)
    return im

def s_cover(cfg, s, i, n, rnd):
    im = base(cfg, i, n, rnd); d = ImageDraw.Draw(im)
    notes = s.get("notes", [])[:3]
    spots = [(260, 440, -6), (810, 420, 5), (560, 735, -2)]
    for k, t in enumerate(notes):
        cx, cy, a = spots[k]; c = sticky(t, 410, 290, NOTE_COLORS[(k + rnd.randint(0, 4)) % 5], size=54)
        paste(im, c, cx, cy, a + rnd.uniform(-1.5, 1.5))
        d = ImageDraw.Draw(im); pin(d, cx + rnd.randint(-20, 20), cy - 130, rnd.choice([RED, BLUE, (40, 160, 90)]))
    if s.get("kicker"): tape(im, s["kicker"], 360, 930, ang=-3, bg=RED, fg=WHITE, size=34)
    st = strip(d, s["title"], s.get("hl"), 960, size=124, mh=380)
    paste(im, st, W // 2, 990 + st.height // 2, -1.5)
    y = 1010 + st.height + 20
    if s.get("sub"):
        c = Image.new("RGBA", (880, 1540 - y), (252, 251, 246, 255)); cd = ImageDraw.Draw(c)
        f, li = fit(cd, s["sub"], FM, 44, 800, 1540 - y - 60, lh=1.25, mn=28)
        yy = 30
        for l in li: cd.text((40, yy), l, font=f, fill=INK); yy += int(f.size * 1.25)
        c = c.crop((0, 0, 880, yy + 30))
        paste(im, c, W // 2, y + c.height // 2 + 10, 1)
    foot(im, i, n, rnd); return im

def s_voice(cfg, s, i, n, rnd):
    im = base(cfg, i, n, rnd); d = ImageDraw.Draw(im)
    # nomor suara + jumlah
    tape(im, f"SUARA #{s['rank']}", 250, 300, ang=-4, bg=(18, 18, 22), fg=YEL, size=64, font=ANT)
    if s.get("count"):
        fc = F(MARK, 50); t = s["count"]; w = d.textlength(t, font=fc)
        cx = 730; d.text((cx - w / 2, 262), t, font=fc, fill=RED)
        for k in range(2):
            d.arc((cx - w / 2 - 60 + k * 5, 236 + k * 4, cx + w / 2 + 60 - k * 4, 380 - k * 3), 0 + k * 8, 350 + k * 6, fill=RED, width=6)
    st = strip(d, s["title"], s.get("hl"), 960, size=96, mh=260)
    paste(im, st, W // 2, 400 + st.height // 2, 1.2)
    y = 420 + st.height + 20
    notes = s.get("notes", [])[:2]
    nh = 300
    for k, t in enumerate(notes):
        cx = 290 if k == 0 else 790; a = (-4 if k == 0 else 3.5) + rnd.uniform(-1, 1)
        if len(notes) == 1: cx = W // 2
        c = sticky(t, 440, nh, NOTE_COLORS[(k + rnd.randint(0, 4)) % 5], size=50)
        paste(im, c, cx, y + nh // 2 + 10, a)
        d = ImageDraw.Draw(im); pin(d, cx, y + 20, rnd.choice([RED, BLUE]))
    y += nh + 50
    ch = 1555 - y
    c = index_card(s.get("fact_title", "YANG PERLU DIKETAHUI"), s["fact"], s.get("source"), 940, ch, size=44)
    paste(im, c, W // 2, y + ch // 2, -0.8)
    foot(im, i, n, rnd); return im

def s_channels(cfg, s, i, n, rnd):
    im = base(cfg, i, n, rnd); d = ImageDraw.Draw(im)
    st = strip(d, s["title"], s.get("hl"), 960, size=96, mh=240)
    paste(im, st, W // 2, 270 + st.height // 2, -1)
    y = 290 + st.height + 20
    items = s["items"]; avail = (1420 if s.get("note") else 1555) - y
    ch = int(avail / len(items)) - 18
    for k, (name, det) in enumerate(items):
        c = Image.new("RGBA", (920, ch), (252, 251, 246, 255)); cd = ImageDraw.Draw(c)
        cd.rectangle((0, 0, 14, ch), fill=[BLUE, RED, (40, 160, 90), (230, 150, 20)][k % 4])
        cd.ellipse((36, ch // 2 - 42, 120, ch // 2 + 42), fill=NAVY)
        fn = F(ANT, 56); t = str(k + 1); cd.text((78 - cd.textlength(t, font=fn) / 2, ch // 2 - 40), t, font=fn, fill=YEL)
        f1, l1 = fit(cd, name, FK, 42, 760, 110, lh=1.12, mn=28)
        hh = len(l1) * int(f1.size * 1.12)
        f2, l2 = fit(cd, det, FM, 34, 760, ch - hh - 40, lh=1.22, mn=22)
        tot = hh + 8 + len(l2) * int(f2.size * 1.22); yy = (ch - tot) // 2
        for l in l1: cd.text((148, yy), l, font=f1, fill=INK); yy += int(f1.size * 1.12)
        yy += 8
        for l in l2: cd.text((148, yy), l, font=f2, fill=(60, 64, 80)); yy += int(f2.size * 1.22)
        paste(im, c, W // 2 + rnd.randint(-12, 12), y + ch // 2, rnd.uniform(-1.2, 1.2))
        y += ch + 18
    if s.get("note"):
        c = sticky(s["note"], 900, 120, (255, 236, 92), who="catatan admin", size=40)
        c = c.crop((0, 0, 900, 120))
        # catatan pendek: tulis ulang tanpa tanda kutip
        c = Image.new("RGBA", (920, 110), (255, 236, 92, 255)); cd = ImageDraw.Draw(c)
        f, li = fit(cd, s["note"], CAV, 44, 860, 90, lh=1.0, var="Bold", mn=26)
        yy = (110 - len(li) * f.size) // 2 - 4
        for l in li: cd.text((30, yy), l, font=f, fill=INK); yy += f.size
        paste(im, c, W // 2, y + 58, 1)
    foot(im, i, n, rnd); return im

def s_closing(cfg, s, i, n, rnd):
    im = base(cfg, i, n, rnd); d = ImageDraw.Draw(im)
    st = strip(d, s["title"], s.get("hl"), 960, size=104, mh=330)
    paste(im, st, W // 2, 280 + st.height // 2, -1.2)
    y = 320 + st.height
    opts = s["options"][:4]; nh = 250
    for k, t in enumerate(opts):
        cx = 290 if k % 2 == 0 else 790; cy = y + nh // 2 + (k // 2) * (nh + 34)
        c = Image.new("RGBA", (440, nh), NOTE_COLORS[k % 5] + (255,)); cd = ImageDraw.Draw(c)
        num, _, rest = t.partition(" ")
        cd.text((30, 10), num, font=F(MARK, 92), fill=RED)
        f, li = fit(cd, rest, CAV, 56, 380, nh - 125, lh=1.02, var="Bold", mn=28)
        yy = 118
        for l in li: cd.text((32, yy), l, font=f, fill=INK); yy += int(f.size * 1.02)
        paste(im, c, cx, cy, rnd.uniform(-4, 4))
        d = ImageDraw.Draw(im); pin(d, cx + rnd.randint(-30, 30), cy - nh // 2 + 18, rnd.choice([RED, BLUE, (40, 160, 90)]))
    y = y + 2 * (nh + 34) + 30
    if s.get("cta"):
        c = Image.new("RGBA", (920, 1555 - y), (18, 18, 22, 255)); cd = ImageDraw.Draw(c)
        f, li = fit(cd, s["cta"], FK, 46, 840, 1555 - y - 50, lh=1.2, mn=26)
        yy = 26
        for l in li: cd.text((40, yy), l, font=f, fill=YEL if yy < 40 else WHITE); yy += int(f.size * 1.2)
        c = c.crop((0, 0, 920, yy + 26))
        paste(im, c, W // 2, y + c.height // 2, 0.8)
    foot(im, i, n, rnd); return im

R = {"cover": s_cover, "voice": s_voice, "channels": s_channels, "closing": s_closing}

def main(cfg_path, out):
    cfg = json.load(open(cfg_path, encoding="utf-8")); os.makedirs(out, exist_ok=True)
    rnd = random.Random(cfg.get("seed", 7)); sl = cfg["slides"]; n = len(sl); ims = []
    for i, s in enumerate(sl, 1):
        im = R[s["type"]](cfg, s, i, n, rnd).convert("RGB")
        p = os.path.join(out, f"slide_{i}.jpg"); im.save(p, quality=92); ims.append(im)
    cols = min(n, 5); rows = math.ceil(n / cols); tw, th = 216, 384
    pv = Image.new("RGB", (cols * tw, rows * th), (0, 0, 0))
    for k, im in enumerate(ims): pv.paste(im.resize((tw, th)), ((k % cols) * tw, (k // cols) * th))
    pv.save(os.path.join(out, "preview.jpg"), quality=88); print("ok", n, "slide ->", out)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
