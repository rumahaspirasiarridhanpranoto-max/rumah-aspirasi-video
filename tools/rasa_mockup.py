"""Gaya seri "RASA — SEGERA HADIR" (baru, 14 Des 2026): latar navy bercahaya dengan bentuk biru brand,
bingkai HP berisi tangkapan layar aplikasi RASA MODE DEMO (data contoh, tanpa data warga asli), pita kuning
"SEGERA HADIR", label "RASA · PART N", badge Rumah Aspirasi. Konsisten untuk seri RASA, tata letak tiap slide
berbeda (HP kanan/kiri/tengah/miring).

Tangkapan layar: clone repo rasa, kosongkan url Supabase di index.html (mode demo), python3 -m http.server,
Playwright viewport 390x844 deviceScaleFactor 3 (blokir cdn.jsdelivr.net & fonts.googleapis.com), login warga demo
08111111111 / 111111, klik "Mulai", lalu screenshot. Potong pita "MODE DEMO" atas bila perlu (crop_top).
JANGAN memakai layar login (memuat daftar akun latihan admin) atau layar admin/master.

Pemakaian: python3 -I tools/rasa_mockup.py konten.json carousel/YYYY-MM-DD-rasa-part-N
konten.json:
{
  "seed": 1, "part": 1, "assets": "carousel/.../assets",
  "slides": [
    {"type": "hook", "title": "...", "hl": ["KATA"], "sub": "...", "phone": "home.png"},
    {"type": "text", "tag": "...", "title": "...", "hl": [...], "body": "...", "bullets": ["..."], "icon": "chat|pin|clock|shield"},
    {"type": "phone", "tag": "...", "title": "...", "hl": [...], "phone": "lapor.png", "side": "right|left",
       "points": [["judul", "isi"], ...], "caption": "..."},
    {"type": "area", "tag": "...", "title": "...", "hl": [...], "rows": [["✓", "teks"], ["✗", "teks"]], "note": "...", "icon": "pin (default)|shield|chat|clock"},
    {"type": "closing", "title": "...", "hl": [...], "options": ["A ...", ...], "cta": "..."},
    {"type": "steps", "tag": "...", "title": "...", "hl": [...], "steps": [["judul", "keterangan"], ...], "note": "..."}
  ]
  hook/phone boleh "crop": N (px skala 390) untuk memotong atas tangkapan layar (default 70 = pita MODE DEMO + status bar;
  pakai 28 untuk layar yang judulnya tepat di bawah pita, 0 untuk layar hasil scroll tanpa pita).
}
Tambahkan "video": true di konten.json bila slide akan dijadikan video (tools/slideshow.py) agar tulisan "geser »" tidak muncul.
Setiap slide wajib memuat "SEGERA HADIR" & badge (otomatis). Cek preview.jpg dengan Read.
"""
import json, math, os, random, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
GF = "/usr/share/fonts/truetype/google-fonts/"
ANTON = GF + "ofl/anton/Anton-Regular.ttf"
DM = GF + "ofl/dmsans/DMSans[opsz,wght].ttf"
POP, POPM = GF + "Poppins-Bold.ttf", GF + "Poppins-Medium.ttf"
NAVY, NAVY2 = (12, 20, 52), (20, 34, 86)
BLUE, LB, YEL, WHITE, SOFT = (52, 78, 184), (83, 166, 245), (245, 238, 27), (255, 255, 255), (190, 205, 240)
M = 72
HERE = os.path.dirname(os.path.abspath(__file__))
LOGO = os.path.join(HERE, "..", "..", "rasa", "logo.png")


def F(path, size, wght=None):
    f = ImageFont.truetype(path, size)
    if wght:
        try: f.set_variation_by_axes([14, wght])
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
    im = Image.new("RGB", (W, H), NAVY)
    g = Image.linear_gradient("L").resize((W, H))
    im = Image.composite(Image.new("RGB", (W, H), NAVY2), im, g)
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
    for _ in range(3):
        x, y, r = rnd.randint(-100, W), rnd.randint(200, H - 200), rnd.randint(260, 460)
        gd.ellipse((x - r, y - r, x + r, y + r), fill=rnd.choice([(52, 78, 184, 120), (83, 166, 245, 70)]))
    glow = glow.filter(ImageFilter.GaussianBlur(120))
    im = Image.alpha_composite(im.convert("RGBA"), glow)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); o = ImageDraw.Draw(ov)
    for k in range(0, W + H, 64):   # garis diagonal halus
        o.line([(k, 0), (k - H, H)], fill=(255, 255, 255, 9), width=2)
    return Image.alpha_composite(im, ov)


def top(base, d, part):
    # badge brand
    f = F(POP, 30); s = "Rumah Aspirasi · Arridhan Pranoto"
    w = d.textlength(s, font=f); x = (W - w) / 2 - 26
    d.rounded_rectangle((x, 60, x + w + 52, 122), radius=31, fill=BLUE, outline=LB, width=3)
    d.text((x + 26, 69), s, font=f, fill=WHITE)
    # label seri
    try:
        lg = Image.open(LOGO).convert("RGBA"); lg = lg.resize((70, int(70 * lg.height / lg.width)))
        base.alpha_composite(lg, (M, 160))
    except Exception: pass
    d.text((M + 86, 160), f"RASA · PART {part}", font=F(POP, 34), fill=WHITE)
    d.text((M + 86, 204), "Rumah ASpirasi Arridhan", font=F(POPM, 24), fill=SOFT)


def ribbon(d):
    """pita kuning SEGERA HADIR di bawah"""
    y = H - 150
    d.polygon([(0, y + 10), (W, y - 20), (W, y + 70), (0, y + 100)], fill=YEL)
    f = F(ANTON, 54); s = "SEGERA HADIR  ·  UNTUK WARGA KOTA BINJAI"
    tmp = Image.new("RGBA", (W, 90), (0, 0, 0, 0)); td = ImageDraw.Draw(tmp)
    td.text(((W - td.textlength(s, font=f)) / 2, 6), s, font=f, fill=NAVY)
    return tmp


def headline(d, x, y, text, hl, maxw, start=120, mn=68, maxlines=4, col=WHITE):
    hl = {h.upper().strip(",.?!") for h in (hl or [])}
    for s in range(start, mn - 1, -4):
        f = F(ANTON, s); li = wrap(d, text.upper(), f, maxw)
        if len(li) <= maxlines: break
    for line in li:
        cx = x
        for w in line.split():
            d.text((cx, y), w, font=f, fill=YEL if w.strip(",.?!") in hl else col); cx += d.textlength(w + " ", font=f)
        y += int(s * 1.2)
    return y + 10


def para(d, x, y, text, size=42, fill=WHITE, maxw=W - 2 * M, wght=500, gap=1.42):
    f = F(DM, size, wght)
    for l in wrap(d, text, f, maxw):
        d.text((x, y), l, font=f, fill=fill); y += int(size * gap)
    return y


def tag(d, x, y, text):
    f = F(POP, 30); w = d.textlength(text, font=f)
    d.rounded_rectangle((x, y, x + w + 44, y + 56), radius=28, outline=YEL, width=3)
    d.text((x + 22, y + 9), text, font=f, fill=YEL)
    return y + 56


def phone(base, path, cx, cy, h=1100, angle=0, crop_top=70):
    sc = Image.open(path).convert("RGB")
    if crop_top: sc = sc.crop((0, int(crop_top * sc.width / 390), sc.width, sc.height))
    sw = int(h * 0.47); shh = int(sw * sc.height / sc.width)
    sc = sc.resize((sw, min(shh, h)))
    pw, ph = sw + 36, sc.height + 36
    ph_im = Image.new("RGBA", (pw + 80, ph + 80), (0, 0, 0, 0))
    sh = Image.new("RGBA", ph_im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((50, 60, pw + 50, ph + 60), 64, fill=(0, 0, 0, 160))
    sh = sh.filter(ImageFilter.GaussianBlur(24)); ph_im.alpha_composite(sh)
    pd = ImageDraw.Draw(ph_im)
    pd.rounded_rectangle((40, 40, pw + 40, ph + 40), 64, fill=(16, 16, 22), outline=(90, 100, 130), width=3)
    mask = Image.new("L", sc.size, 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, sc.width, sc.height), 48, fill=255)
    ph_im.paste(sc, (58, 58), mask)
    pd.rounded_rectangle((40 + pw / 2 - 70, 66, 40 + pw / 2 + 70, 90), 12, fill=(16, 16, 22))
    if angle: ph_im = ph_im.rotate(angle, resample=Image.BICUBIC, expand=True)
    base.alpha_composite(ph_im, (int(cx - ph_im.width / 2), int(cy - ph_im.height / 2)))


def icon(d, kind, cx, cy, r=90):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=BLUE, outline=LB, width=4)
    if kind == "chat":
        for k, (dx, dy) in enumerate([(-30, -22), (20, 18)]):
            d.rounded_rectangle((cx + dx - 42, cy + dy - 26, cx + dx + 42, cy + dy + 26), 18, fill=WHITE if k else SOFT)
    elif kind == "pin":
        d.ellipse((cx - 36, cy - 52, cx + 36, cy + 20), fill=YEL); d.polygon([(cx - 30, cy), (cx + 30, cy), (cx, cy + 56)], fill=YEL)
        d.ellipse((cx - 14, cy - 30, cx + 14, cy - 2), fill=BLUE)
    elif kind == "clock":
        d.ellipse((cx - 50, cy - 50, cx + 50, cy + 50), outline=WHITE, width=8)
        d.line([(cx, cy), (cx, cy - 32)], fill=YEL, width=8); d.line([(cx, cy), (cx + 26, cy + 10)], fill=YEL, width=8)
    else:
        d.polygon([(cx, cy - 56), (cx + 46, cy - 36), (cx + 40, cy + 20), (cx, cy + 56), (cx - 40, cy + 20), (cx - 46, cy - 36)], fill=WHITE)
        d.line([(cx - 20, cy), (cx - 4, cy + 18), (cx + 24, cy - 16)], fill=BLUE, width=9)


# ------------------------------------------------------------- slides
def s_hook(base, d, sl, a, rnd):
    y = headline(d, M, 320, sl["title"], sl.get("hl"), W - 2 * M, 150, 90, 3)
    para(d, M, y + 30, sl.get("sub", ""), 40, SOFT, 430, 500)
    phone(base, os.path.join(a, sl["phone"]), W - 300, y + 560, 1000, -7, sl.get("crop", 70))


def s_text(base, d, sl, a, rnd):
    y = tag(d, M, 300, sl.get("tag", ""))
    icon(d, sl.get("icon", "chat"), W - M - 90, 360)
    y = headline(d, M, y + 50, sl["title"], sl.get("hl"), W - 2 * M - 10, 132, 70, 4)
    y = para(d, M, y + 30, sl.get("body", ""), 48, WHITE)
    for b in sl.get("bullets", []):
        y += 26; f = F(DM, 46, 600); li = wrap(d, b, f, W - 2 * M - 90); h = len(li) * 60 + 50
        d.rounded_rectangle((M, y, W - M, y + h), 24, fill=(255, 255, 255, 18) if False else (30, 46, 104), outline=(70, 96, 180), width=2)
        d.ellipse((M + 26, y + h / 2 - 16, M + 58, y + h / 2 + 16), fill=YEL)
        for k, l in enumerate(li): d.text((M + 82, y + 24 + k * 60), l, font=f, fill=WHITE)
        y += h
    if sl.get("after"): para(d, M, y + 50, sl["after"], 46, YEL, wght=700)


def s_phone(base, d, sl, a, rnd):
    right = sl.get("side", "right") == "right"
    y = tag(d, M, 300, sl.get("tag", ""))
    y = headline(d, M, y + 40, sl["title"], sl.get("hl"), W - 2 * M, 104, 66, 3)
    px = W - 250 if right else 250
    phone(base, os.path.join(a, sl["phone"]), px, y + 500, 900, 4 if right else -4, sl.get("crop", 70))
    d = ImageDraw.Draw(base)
    tx = M if right else 520; tw = 470
    yy = y + 60
    for t, b in sl.get("points", []):
        d.rectangle((tx, yy + 8, tx + 10, yy + 52), fill=YEL)
        yy = para(d, tx + 28, yy, t, 44, WHITE, tw - 28, 800, 1.25)
        yy = para(d, tx + 28, yy + 4, b, 37, SOFT, tw - 28, 500, 1.35) + 40
    if sl.get("caption"):
        f = F(DM, 26, 500); s = sl["caption"]
        d.text(((W - d.textlength(s, font=f)) / 2, H - 212), s, font=f, fill=SOFT)


def s_area(base, d, sl, a, rnd):
    y = tag(d, M, 300, sl.get("tag", ""))
    icon(d, sl.get("icon", "pin"), W - M - 90, 360)
    y = headline(d, M, y + 50, sl["title"], sl.get("hl"), W - 2 * M - 10, 140, 72, 4) + 20
    for mark, t in sl["rows"]:
        ok = mark == "✓"; f = F(DM, 46, 600); li = wrap(d, t, f, W - 2 * M - 120); h = len(li) * 60 + 56
        d.rounded_rectangle((M, y, W - M, y + h), 24, fill=(30, 46, 104) if ok else (40, 30, 60), outline=YEL if ok else (150, 120, 170), width=3)
        cx, cy = M + 52, y + h / 2
        d.ellipse((cx - 28, cy - 28, cx + 28, cy + 28), fill=YEL if ok else (150, 120, 170))
        if ok: d.line([(cx - 14, cy), (cx - 3, cy + 12), (cx + 15, cy - 12)], fill=NAVY, width=7)
        else: d.line([(cx - 12, cy - 12), (cx + 12, cy + 12)], fill=NAVY, width=7); d.line([(cx - 12, cy + 12), (cx + 12, cy - 12)], fill=NAVY, width=7)
        for k, l in enumerate(li): d.text((M + 104, y + 26 + k * 60), l, font=f, fill=WHITE)
        y += h + 26
    if sl.get("note"): para(d, M, y + 30, sl["note"], 40, SOFT, wght=500)


def s_closing(base, d, sl, a, rnd):
    y = headline(d, M, 320, sl["title"], sl.get("hl"), W - 2 * M, 136, 76, 3) + 30
    for o in sl.get("options", []):
        f = F(DM, 46, 700)
        d.rounded_rectangle((M, y, W - M, y + 116), 58, fill=(30, 46, 104), outline=LB, width=3)
        d.ellipse((M + 14, y + 14, M + 102, y + 102), fill=YEL)
        d.text((M + 58 - d.textlength(o[0], font=F(ANTON, 58)) / 2, y + 16), o[0], font=F(ANTON, 58), fill=NAVY)
        d.text((M + 130, y + 30), o[2:].strip(), font=f, fill=WHITE); y += 140
    para(d, M, y + 40, sl.get("cta", ""), 48, YEL, wght=700)


def s_steps(base, d, sl, a, rnd):
    """Kartu langkah bernomor besar (Part 2, 15 Des 2026): nomor Anton kuning di kiri, judul + keterangan."""
    y = tag(d, M, 300, sl.get("tag", ""))
    y = headline(d, M, y + 50, sl["title"], sl.get("hl"), W - 2 * M, 120, 70, 3) + 40
    for k, (t, b) in enumerate(sl.get("steps", []), 1):
        ft = F(DM, 48, 800); fb = F(DM, 38, 500)
        lt = wrap(d, t, ft, W - 2 * M - 230); lb = wrap(d, b, fb, W - 2 * M - 230)
        h = max(200, len(lt) * 60 + len(lb) * 50 + 70)
        d.rounded_rectangle((M, y, W - M, y + h), 34, fill=(30, 46, 104), outline=LB, width=3)
        d.rounded_rectangle((M, y, M + 170, y + h), 34, fill=YEL)
        d.rectangle((M + 120, y, M + 170, y + h), fill=YEL)
        fn = F(ANTON, 130); n = str(k)
        d.text((M + 85 - d.textlength(n, font=fn) / 2, y + h / 2 - 92), n, font=fn, fill=NAVY)
        yy = y + 34
        for l in lt: d.text((M + 205, yy), l, font=ft, fill=WHITE); yy += 60
        yy += 6
        for l in lb: d.text((M + 205, yy), l, font=fb, fill=SOFT); yy += 50
        y += h + 30
    if sl.get("note"): para(d, M, y + 20, sl["note"], 40, YEL, wght=700)


KIND = {"hook": s_hook, "text": s_text, "phone": s_phone, "area": s_area, "closing": s_closing, "steps": s_steps}


def main(cfg_path, out):
    cfg = json.load(open(cfg_path)); os.makedirs(out, exist_ok=True)
    rnd = random.Random(cfg.get("seed", 1)); a = cfg.get("assets", out)
    n = len(cfg["slides"]); thumbs = []
    for i, sl in enumerate(cfg["slides"], 1):
        base = bg(rnd); d = ImageDraw.Draw(base)
        KIND[sl["type"]](base, d, sl, a, rnd)
        d = ImageDraw.Draw(base); top(base, d, cfg.get("part", 1))
        rb = ribbon(d); base.alpha_composite(rb.rotate(1.6, resample=Image.BICUBIC), (0, H - 150))
        d = ImageDraw.Draw(base)
        f = F(POPM, 26); s = f"{i}/{n}" + ("   geser »" if i < n and not cfg.get("video") else "")
        d.text((W - M - d.textlength(s, font=f), 180), s, font=f, fill=SOFT)
        im = base.convert("RGB"); im.save(os.path.join(out, f"slide_{i}.jpg"), quality=92); thumbs.append(im)
    cols = min(3, n); rows = math.ceil(n / cols); tw, th = 324, 576
    pv = Image.new("RGB", (cols * tw, rows * th), (0, 0, 0))
    for k, t in enumerate(thumbs): pv.paste(t.resize((tw, th)), ((k % cols) * tw, (k // cols) * th))
    pv.save(os.path.join(out, "preview.jpg"), quality=88)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
