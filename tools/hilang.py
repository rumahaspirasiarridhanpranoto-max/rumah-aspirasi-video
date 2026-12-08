"""Gaya PENGUMUMAN KEHILANGAN (baru, 8 Des 2026): poster kertas krem yang ditempel selotip di dinding gelap,
cap merah miring ala "HILANG", nomor langkah raksasa, ilustrasi gambar sendiri (kartu identitas generik TANPA
lambang negara/foto orang, surat polisi, koin Rp0, peta pin, gembok). Cocok untuk tips administrasi
"barang/dokumen hilang/rusak" atau pengumuman penting yang ingin terasa seperti selebaran di papan RT.

Pemakaian: python3 -I tools/hilang.py konten.json carousel/YYYY-MM-DD-slug
konten.json:
{
  "seed": 8, "series": "TIPS SELASA", "accent": "red|blue|green",
  "slides": [
    {"type": "cover", "stamp": "HILANG!", "title": "...", "sub": "...", "art": "ktp"},
    {"type": "step", "label": "LANGKAH 1", "num": "01", "title": "...", "body": "...", "source": "Sumber: ...", "art": "surat"},
    {"type": "quiz", "label": "TEBAK DULU", "title": "...", "options": ["A. ...", "B. ...", "C. ..."], "body": "..."},
    {"type": "versus", "label": "...", "title": "...", "bad": ["..."], "good": ["..."], "source": "..."},
    {"type": "closing", "label": "JAWABAN", "answer": "...", "title": "...", "cta": "..."}
  ]
}
art: ktp, ktp_rusak, surat, rp0, peta, gembok, none.  Setiap slide wajib dicek dengan Read (preview.jpg).
"""
import json, math, os, random, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
GF = "/usr/share/fonts/truetype/google-fonts/"
ANTON = GF + "ofl/anton/Anton-Regular.ttf"
ARCH = GF + "ofl/archivoblack/ArchivoBlack-Regular.ttf"
LORA = GF + "Lora-Variable.ttf"
LORAI = GF + "Lora-Italic-Variable.ttf"
POP = GF + "Poppins-Bold.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
PAPER, INK, WALL = (247, 240, 224), (26, 24, 30), (16, 24, 52)
ACC = {"red": (196, 30, 48), "green": (24, 112, 70), "blue": (52, 78, 184)}
BLUE, LB, YEL, WHITE, NAVY = (52, 78, 184), (83, 166, 245), (245, 238, 27), (255, 255, 255), (12, 20, 52)
PW, PH = 960, 1560          # ukuran poster
PX, PY = 60, 210            # posisi poster di dinding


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


def block(d, x, y, text, f, fill, maxw, gap=1.34):
    for ln in wrap(d, text, f, maxw):
        d.text((x, y), ln, font=f, fill=fill); y += int(f.size * gap)
    return y


def anton_fit(d, text, maxw, start, minsize=70, maxlines=3):
    for s in range(start, minsize - 1, -4):
        f = F(ANTON, s); li = wrap(d, text, f, maxw)
        if len(li) <= maxlines and all(d.textlength(l, font=f) <= maxw for l in li): return f
    return F(ANTON, minsize)


# ---------------- latar dinding + poster ----------------
def wall(rnd):
    im = Image.new("RGB", (W, H), WALL)
    n = Image.effect_noise((W, H), 40).convert("RGB")
    im = Image.blend(im, n, .07)
    d = ImageDraw.Draw(im)
    for y in range(0, H, 120):   # garis bata samar
        d.line([(0, y), (W, y)], fill=(22, 32, 66), width=3)
        off = 0 if (y // 120) % 2 == 0 else 135
        for x in range(off, W, 270): d.line([(x, y), (x, y + 120)], fill=(22, 32, 66), width=3)
    return im


def badge(d):
    f = F(POP, 34); s = "Rumah Aspirasi · Arridhan Pranoto"
    w = d.textlength(s, font=f); x = (W - w) / 2 - 30
    d.rounded_rectangle((x, 70, x + w + 60, 142), radius=36, fill=BLUE, outline=LB, width=3)
    d.text((x + 30, 81), s, font=f, fill=WHITE)


def new_poster(rnd):
    p = Image.new("RGB", (PW, PH), PAPER)
    n = Image.effect_noise((PW, PH), 24).convert("RGB")
    p = Image.blend(p, n, .05)
    d = ImageDraw.Draw(p)
    for _ in range(30):
        x, y = rnd.randint(0, PW), rnd.randint(0, PH)
        d.line([(x, y), (x + rnd.randint(-40, 40), y + rnd.randint(-5, 5))], fill=(232, 224, 206), width=1)
    return p


def mount(bg, poster, rnd):
    ang = rnd.uniform(-1.2, 1.2)
    rgba = poster.convert("RGBA").rotate(ang, resample=Image.BICUBIC, expand=True)
    sh = Image.new("RGBA", rgba.size, (0, 0, 0, 0))
    sh.paste((0, 0, 0, 150), mask=rgba.split()[3])
    sh = sh.filter(ImageFilter.GaussianBlur(18))
    ox = PX - (rgba.width - PW) // 2; oy = PY - (rgba.height - PH) // 2
    bg = bg.convert("RGBA")
    bg.alpha_composite(sh, (ox + 14, oy + 22)); bg.alpha_composite(rgba, (ox, oy))
    tape = Image.new("RGBA", (W, H), (0, 0, 0, 0)); t = ImageDraw.Draw(tape)
    for cx, cy, a in ((PX + 40, PY - 4, -34), (PX + PW - 40, PY - 4, 34)):
        strip = Image.new("RGBA", (200, 58), (245, 238, 27, 150))
        sd = ImageDraw.Draw(strip)
        for k in range(0, 200, 9): sd.line([(k, 0), (k + 4, 58)], fill=(255, 250, 120, 60), width=2)
        strip = strip.rotate(a, expand=True, resample=Image.BICUBIC)
        tape.alpha_composite(strip, (int(cx - strip.width / 2), int(cy - strip.height / 2)))
    bg.alpha_composite(tape)
    return bg.convert("RGB")


def stamp(text, size, color, ang):
    f = F(ANTON, size)
    tmp = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    w = int(tmp.textlength(text, font=f)) + 80; h = int(size * 1.45)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((6, 6, w - 6, h - 6), radius=18, outline=color + (235,), width=10)
    d.text((40, h * .06), text, font=f, fill=color + (235,))
    rnd = random.Random(size)
    px = im.load()
    for _ in range(w * h // 25):   # tekstur cap
        x, y = rnd.randrange(w), rnd.randrange(h)
        r, g, b, a = px[x, y]
        if a: px[x, y] = (r, g, b, int(a * .35))
    return im.rotate(ang, expand=True, resample=Image.BICUBIC)


def head(d, label, series, acc, i, n):
    d.rectangle((0, 0, PW, 92), fill=acc)
    f = F(ARCH, 34); d.text((130, 24), label.upper(), font=f, fill=WHITE)
    s = f"{i}/{n}"; d.text((PW - 130 - d.textlength(s, font=f), 24), s, font=f, fill=WHITE)
    f2 = F(MONO, 26); d.text((44, 108), series.upper(), font=f2, fill=(110, 100, 90))
    d.line([(44, 150), (PW - 44, 150)], fill=INK, width=3)


def foot(d, i, n, acc):
    d.line([(44, PH - 104), (PW - 44, PH - 104)], fill=INK, width=2)
    f = F(POP, 30)
    if i < n: d.text((44, PH - 84), "Geser  >>", font=f, fill=INK)
    s = "DARI WARGA KE KEBIJAKAN"; d.text((PW - 44 - d.textlength(s, font=f), PH - 84), s, font=f, fill=acc)


def src(d, y, text):
    if text: block(d, 44, y, text, F(LORAI, 28), (95, 88, 80), PW - 88, 1.3)


# ---------------- ilustrasi ----------------
def art_ktp(d, cx, cy, w, acc, broken=False):
    h = w * .63; x0, y0 = cx - w / 2, cy - h / 2
    d.rounded_rectangle((x0 + 12, y0 + 16, x0 + w + 12, y0 + h + 16), radius=int(w * .05), fill=(200, 190, 170))
    d.rounded_rectangle((x0, y0, x0 + w, y0 + h), radius=int(w * .05), fill=(170, 210, 240), outline=BLUE, width=5)
    for k in range(6):  # pola guilloche sederhana
        d.arc((x0 + w * .2 - k * 30, y0 + h * .2 - k * 20, x0 + w * .9 + k * 30, y0 + h * 1.2 + k * 20), 200, 330, fill=(140, 190, 230), width=2)
    f = F(ARCH, int(w * .055)); d.text((cx, y0 + h * .1), "KARTU IDENTITAS", font=f, fill=NAVY, anchor="mm")
    fm = F(MONO, int(w * .045)); d.text((x0 + w * .06, y0 + h * .24), "NIK : 1275 •••• ••••", font=fm, fill=NAVY)
    for k in range(5):
        d.rounded_rectangle((x0 + w * .06, y0 + h * (.4 + k * .1), x0 + w * (.5 - k * .04), y0 + h * (.44 + k * .1)), radius=6, fill=(90, 120, 170))
    px0, py0 = x0 + w * .68, y0 + h * .28
    d.rectangle((px0, py0, px0 + w * .25, py0 + h * .58), fill=acc)
    d.ellipse((px0 + w * .07, py0 + h * .08, px0 + w * .18, py0 + h * .26), fill=(250, 230, 210))
    d.pieslice((px0 + w * .02, py0 + h * .3, px0 + w * .23, py0 + h * .75), 180, 360, fill=(250, 230, 210))
    fi = F(MONO, int(w * .035)); d.text((x0 + w * .06, y0 + h * .9), "ILUSTRASI", font=fi, fill=(90, 120, 170))
    if broken:
        pts = [(x0 + w * .55, y0 - 10), (x0 + w * .5, y0 + h * .3), (x0 + w * .6, y0 + h * .5), (x0 + w * .48, y0 + h * .75), (x0 + w * .56, y0 + h + 10)]
        d.line(pts, fill=PAPER, width=22); d.line(pts, fill=INK, width=4)


def art_surat(d, cx, cy, w, acc):
    h = w * 1.2; x0, y0 = cx - w / 2, cy - h / 2
    d.rectangle((x0 + 12, y0 + 14, x0 + w + 12, y0 + h + 14), fill=(205, 196, 176))
    d.rectangle((x0, y0, x0 + w, y0 + h), fill=WHITE, outline=INK, width=4)
    f = F(ARCH, int(w * .07)); d.text((cx, y0 + h * .1), "SURAT KETERANGAN", font=f, fill=INK, anchor="mm")
    d.text((cx, y0 + h * .17), "KEHILANGAN", font=f, fill=acc, anchor="mm")
    for k in range(7):
        d.line([(x0 + w * .1, y0 + h * (.28 + k * .07)), (x0 + w * (.9 - (k % 3) * .12), y0 + h * (.28 + k * .07))], fill=(150, 150, 160), width=6)
    sx, sy, r = x0 + w * .7, y0 + h * .83, w * .14
    d.ellipse((sx - r, sy - r, sx + r, sy + r), outline=BLUE, width=6)
    d.ellipse((sx - r * .7, sy - r * .7, sx + r * .7, sy + r * .7), outline=BLUE, width=3)
    d.line([(x0 + w * .12, y0 + h * .86), (x0 + w * .42, y0 + h * .82)], fill=INK, width=4)


def art_rp0(d, cx, cy, w, acc):
    r = w / 2
    d.ellipse((cx - r + 14, cy - r + 16, cx + r + 14, cy + r + 16), fill=(200, 170, 40))
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=YEL, outline=(170, 140, 20), width=8)
    d.ellipse((cx - r * .8, cy - r * .8, cx + r * .8, cy + r * .8), outline=(200, 170, 40), width=5)
    d.text((cx, cy), "Rp0", font=F(ANTON, int(w * .42)), fill=NAVY, anchor="mm")


def art_peta(d, cx, cy, w, acc):
    h = w * .6
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), radius=24, fill=(214, 230, 214), outline=INK, width=4)
    d.line([(cx - w * .5, cy + h * .1), (cx + w * .5, cy - h * .2)], fill=(150, 190, 230), width=18)
    a, b = (cx - w * .3, cy + h * .15), (cx + w * .3, cy - h * .05)
    for k in range(12):
        t0, t1 = k / 12, (k + .5) / 12
        d.line([(a[0] + (b[0] - a[0]) * t0, a[1] - math.sin(t0 * math.pi) * h * .4 + (b[1] - a[1]) * t0),
                (a[0] + (b[0] - a[0]) * t1, a[1] - math.sin(t1 * math.pi) * h * .4 + (b[1] - a[1]) * t1)], fill=INK, width=6)
    for (x, y), c in ((a, BLUE), (b, acc)):
        d.ellipse((x - 34, y - 100, x + 34, y - 32), fill=c); d.polygon([(x - 28, y - 56), (x + 28, y - 56), (x, y)], fill=c)
        d.ellipse((x - 13, y - 79, x + 13, y - 53), fill=WHITE)


def art_gembok(d, cx, cy, w, acc):
    bw, bh = w * .7, w * .55
    d.arc((cx - bw * .32, cy - bh * 1.05, cx + bw * .32, cy - bh * .05), 180, 360, fill=INK, width=int(w * .07))
    d.line([(cx - bw * .32 + w * .035, cy - bh * .55), (cx - bw * .32 + w * .035, cy - bh * .05)], fill=INK, width=int(w * .07))
    d.line([(cx + bw * .32 - w * .035, cy - bh * .55), (cx + bw * .32 - w * .035, cy - bh * .05)], fill=INK, width=int(w * .07))
    d.rounded_rectangle((cx - bw / 2, cy - bh * .1, cx + bw / 2, cy + bh * .9), radius=28, fill=acc)
    d.ellipse((cx - 26, cy + bh * .2, cx + 26, cy + bh * .2 + 52), fill=PAPER)
    d.rectangle((cx - 10, cy + bh * .2 + 40, cx + 10, cy + bh * .7), fill=PAPER)


def draw_art(d, kind, cx, cy, w, acc):
    if kind == "ktp": art_ktp(d, cx, cy, w, acc)
    elif kind == "ktp_rusak": art_ktp(d, cx, cy, w, acc, broken=True)
    elif kind == "surat": art_surat(d, cx, cy, w * .62, acc)
    elif kind == "rp0": art_rp0(d, cx, cy, w * .55, acc)
    elif kind == "peta": art_peta(d, cx, cy, w, acc)
    elif kind == "gembok": art_gembok(d, cx, cy, w * .6, acc)


# ---------------- jenis slide ----------------
def s_cover(p, sl, acc, meta, i, n):
    d = ImageDraw.Draw(p)
    head(d, meta["series"], "Selebaran warga · simpan & sebarkan", acc, i, n)
    st = stamp(sl.get("stamp", "HILANG!"), 190, acc, 7)
    p.paste(st, (int(PW / 2 - st.width / 2), 170), st)
    y = 170 + st.height + 10
    ft = anton_fit(d, sl["title"].upper(), PW - 88, 112, 70, 3)
    for ln in wrap(d, sl["title"].upper(), ft, PW - 88):
        d.text((PW / 2, y), ln, font=ft, fill=INK, anchor="ma"); y += int(ft.size * 1.12)
    y += 20
    if sl.get("art", "none") != "none":
        draw_art(d, sl["art"], PW / 2, y + 230, 600, acc); y += 500
    d.rectangle((44, y, PW - 44, y + 8), fill=acc); y += 36
    fs = F(LORA, 46, "Bold")
    for ln in wrap(d, sl.get("sub", ""), fs, PW - 120):
        d.text((PW / 2, y), ln, font=fs, fill=INK, anchor="ma"); y += 62
    foot(d, i, n, acc)


def s_step(p, sl, acc, meta, i, n):
    d = ImageDraw.Draw(p)
    head(d, sl.get("label", ""), meta["series"], acc, i, n)
    y = 175
    if sl.get("num"):
        fn = F(ANTON, 150); d.text((40, y - 20), sl["num"], font=fn, fill=acc)
        nb = d.textbbox((40, y - 20), sl["num"], font=fn)
        d.line([(nb[2] + 24, y + 75), (PW - 44, y + 75)], fill=acc, width=6)
        y = nb[3] + 24
    ft = anton_fit(d, sl["title"].upper(), PW - 88, 96, 64, 3)
    for ln in wrap(d, sl["title"].upper(), ft, PW - 88):
        d.text((44, y), ln, font=ft, fill=INK); y += int(ft.size * 1.14)
    y += 24
    y = block(d, 44, y, sl.get("body", ""), F(LORA, 44), INK, PW - 88, 1.38)
    art = sl.get("art", "none")
    if art != "none":
        room = PH - 200 - y
        draw_art(d, art, PW / 2, y + room / 2 + 10, min(620, room * 1.25), acc)
    src(d, PH - 190, sl.get("source", ""))
    foot(d, i, n, acc)


def s_quiz(p, sl, acc, meta, i, n):
    d = ImageDraw.Draw(p)
    head(d, sl.get("label", "TEBAK DULU"), meta["series"], acc, i, n)
    st = stamp("?", 170, acc, -8); p.paste(st, (PW - st.width - 30, 160), st)
    y = 200
    ft = anton_fit(d, sl["title"].upper(), PW - 300, 90, 60, 4)
    for ln in wrap(d, sl["title"].upper(), ft, PW - 300):
        d.text((44, y), ln, font=ft, fill=INK); y += int(ft.size * 1.14)
    y = max(y + 40, 520)
    fo = F(LORA, 44, "Bold")
    for opt in sl["options"]:
        li = wrap(d, opt, fo, PW - 210); hh = len(li) * 58 + 50
        d.rounded_rectangle((44, y, PW - 44, y + hh), radius=22, fill=WHITE, outline=INK, width=4)
        d.ellipse((66, y + hh / 2 - 26, 118, y + hh / 2 + 26), outline=acc, width=6)
        yy = y + 25
        for ln in li: d.text((140, yy), ln, font=fo, fill=INK); yy += 58
        y += hh + 26
    y += 10
    block(d, 44, y, sl.get("body", ""), F(LORAI, 40), (80, 70, 64), PW - 88)
    foot(d, i, n, acc)


def s_versus(p, sl, acc, meta, i, n):
    d = ImageDraw.Draw(p)
    head(d, sl.get("label", ""), meta["series"], acc, i, n)
    y = 180
    ft = anton_fit(d, sl["title"].upper(), PW - 88, 92, 60, 3)
    for ln in wrap(d, sl["title"].upper(), ft, PW - 88):
        d.text((44, y), ln, font=ft, fill=INK); y += int(ft.size * 1.14)
    y += 30
    fi = F(LORA, 40, "Bold")
    for tag, items, col, mark in (("KURANG AMAN", sl["bad"], acc, "x"), ("LEBIH AMAN", sl["good"], (24, 112, 70), "v")):
        d.rounded_rectangle((44, y, 44 + d.textlength(tag, font=F(ARCH, 34)) + 40, y + 58), radius=12, fill=col)
        d.text((64, y + 8), tag, font=F(ARCH, 34), fill=WHITE); y += 80
        for it in items:
            if mark == "x":
                d.line([(56, y + 12), (88, y + 44)], fill=col, width=8); d.line([(88, y + 12), (56, y + 44)], fill=col, width=8)
            else:
                d.line([(54, y + 30), (68, y + 46), (94, y + 10)], fill=col, width=8)
            for ln in wrap(d, it, fi, PW - 170):
                d.text((116, y), ln, font=fi, fill=INK); y += 54
            y += 18
        y += 24
    room = PH - 210 - y
    if room > 150: draw_art(d, "gembok", PW / 2, y + room / 2 - 40, min(380, room * 1.15), acc)
    src(d, PH - 190, sl.get("source", ""))
    foot(d, i, n, acc)


def s_closing(p, sl, acc, meta, i, n):
    d = ImageDraw.Draw(p)
    head(d, sl.get("label", "JAWABAN"), meta["series"], acc, i, n)
    y = 190
    if sl.get("answer"):
        d.rounded_rectangle((44, y, PW - 44, y + 10), radius=5, fill=acc); y += 30
        y = block(d, 44, y, sl["answer"], F(LORA, 42, "Bold"), INK, PW - 88, 1.36) + 40
    ft = anton_fit(d, sl["title"].upper(), PW - 88, 100, 64, 4)
    for ln in wrap(d, sl["title"].upper(), ft, PW - 88):
        d.text((44, y), ln, font=ft, fill=acc); y += int(ft.size * 1.14)
    y += 40
    cta = sl.get("cta", "")
    fc = F(POP, 40); li = wrap(d, cta, fc, PW - 160); hh = len(li) * 56 + 60
    d.rounded_rectangle((44, y, PW - 44, y + hh), radius=26, fill=NAVY)
    yy = y + 30
    for ln in li: d.text((PW / 2, yy), ln, font=fc, fill=YEL, anchor="ma"); yy += 56
    y += hh + 40
    st = stamp("FOLLOW", 120, BLUE, -6); p.paste(st, (int(PW / 2 - st.width / 2), min(y, PH - 140 - st.height)), st)
    foot(d, i, n, acc)


KIND = {"cover": s_cover, "step": s_step, "quiz": s_quiz, "versus": s_versus, "closing": s_closing}


def main(cfg_path, out):
    cfg = json.load(open(cfg_path)); os.makedirs(out, exist_ok=True)
    rnd = random.Random(cfg.get("seed", 1)); acc = ACC[cfg.get("accent", "red")]
    meta = {"series": cfg.get("series", "")}
    n = len(cfg["slides"]); thumbs = []
    for i, sl in enumerate(cfg["slides"], 1):
        p = new_poster(rnd); KIND[sl["type"]](p, sl, acc, meta, i, n)
        bg = wall(rnd); bg = mount(bg, p, rnd); badge(ImageDraw.Draw(bg))
        fn = os.path.join(out, f"slide_{i}.jpg"); bg.save(fn, quality=92); thumbs.append(bg)
    cols = min(5, n); rows = math.ceil(n / cols); tw, th = 324, 576
    pv = Image.new("RGB", (cols * tw, rows * th), (0, 0, 0))
    for k, t in enumerate(thumbs): pv.paste(t.resize((tw, th)), ((k % cols) * tw, (k // cols) * th))
    pv.save(os.path.join(out, "preview.jpg"), quality=88)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
