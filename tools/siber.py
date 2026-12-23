"""Gaya SIBER (layar terminal keamanan): latar hitam kebiruan dengan grid tipis & garis pindai, aksen sian
menyala + kuning brand, judul tebal dengan efek glitch (bayangan sian/magenta), teks status bergaya
terminal (monospace), ilustrasi gembok gambar sendiri (terbuka/tertutup), kartu "pesan palsu" bertanda
bahaya, langkah bernomor, dan closing A/B/C. Cocok untuk berita dunia teknologi, keamanan digital, AI.
Dipakai pertama 4 Des 2026 (AI temukan celah enkripsi: perlu panik?).

Pemakaian: python3 -I tools/siber.py konten.json carousel/YYYY-MM-DD-slug
konten.json:
{
  "seed": 9, "series": "DUNIA & TEKNOLOGI",
  "slides": [
    {"type": "cover", "kicker": "> kabar dunia", "title": "Judul|baris sian", "sub": "...", "lock": "open|closed"},
    {"type": "fact", "tag": "01 // APA YANG TERJADI", "title": "...", "body": "...", "chips": ["A","B"], "source": "..."},
    {"type": "terminal", "tag": "...", "title": "...", "lines": [["ok|warn|info", "teks"]], "foot": "...", "source": "..."},
    {"type": "big", "tag": "...", "big": "TIDAK", "title": "...", "body": "...", "source": "..."},
    {"type": "steps", "tag": "...", "title": "...", "items": ["..."], "source": "..."},
    {"type": "scam", "tag": "...", "title": "...", "msg": "isi pesan palsu", "flags": ["tanda bahaya"], "foot": "...", "source": "..."},
    {"type": "closing", "title": "...", "options": ["A ...", "B ...", "C ..."], "cta": "..."}
  ]
}
Opsi video (22 Des 2026→23 Des): "video": true di root → petunjuk sampul jadi "> tonton sampai akhir_" (bukan
"geser"); bisa diganti per sampul dengan "hint" (string kosong = tanpa petunjuk).
Area aman TikTok: konten utama y 150-1560. Tanpa emoji (font tidak mendukung).
"""
import json, math, os, random, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
GF = "/usr/share/fonts/truetype/google-fonts/ofl/"
def _find(n):
    for r, _, fs in os.walk(GF):
        if n in fs: return os.path.join(r, n)
ARC = _find("ArchivoBlack-Regular.ttf"); FB = _find("FiraSans-Bold.ttf"); FM = _find("FiraSans-Medium.ttf"); FK = _find("FiraSans-Black.ttf")
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
BG, BG2, CY, MAG, YEL, WHITE, TXT, DIM = (6, 12, 20), (10, 26, 38), (0, 224, 208), (236, 52, 140), (245, 238, 27), (255, 255, 255), (222, 236, 240), (120, 150, 160)
RED, GREEN, NAVY, BLUE = (240, 70, 70), (40, 210, 120), (14, 22, 58), (52, 78, 184)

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
def fit(d, t, p, s, mw, mh, lh=1.2, mn=24):
    while s > mn:
        f = F(p, s); li = wrap(d, t, f, mw)
        if len(li) * s * lh <= mh: return f, li
        s -= 2
    f = F(p, mn); return f, wrap(d, t, f, mw)
def block(d, x, y, li, f, fill, lh=1.2):
    for l in li: d.text((x, y), l, font=f, fill=fill); y += int(f.size * lh)
    return y

def bg(rnd):
    im = Image.new("RGB", (W, H), BG)
    g = Image.new("L", (W, H), 0); ImageDraw.Draw(g).ellipse((-300, 300, W + 300, 1700), fill=255)
    im = Image.composite(Image.new("RGB", (W, H), BG2), im, g.filter(ImageFilter.GaussianBlur(280)))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for x in range(0, W, 60): d.line((x, 0, x, H), fill=(0, 224, 208, 14), width=1)
    for y in range(0, H, 60): d.line((0, y, W, y), fill=(0, 224, 208, 14), width=1)
    for y in range(0, H, 4): d.line((0, y, W, y), fill=(0, 0, 0, 40), width=1)
    for _ in range(14):  # piksel menyala acak
        x, y = rnd.randrange(0, W, 60), rnd.randrange(150, 1560, 60); d.rectangle((x + 2, y + 2, x + 58, y + 58), fill=(0, 224, 208, rnd.randint(10, 26)))
    im = im.convert("RGBA"); im.alpha_composite(lay); return im

def logo(d, cx, cy, s):
    P = lambda pts, col: d.line([(cx + x * s, cy + y * s) for x, y in pts], fill=col, width=max(2, int(17 * s)), joint="curve")
    P([(-137, -2), (0, 95), (137, -2)], BLUE); P([(-109, -22), (0, 56), (109, -22)], BLUE)
    P([(-82, -32), (0, -94), (82, -32)], YEL); P([(-56, -13), (0, -58), (56, -13)], YEL)
    for x, y in ((0, -16), (-19, 0), (19, 0), (0, 16)):
        r = 8 * s; d.polygon([(cx + x * s, cy + y * s - r), (cx + x * s + r, cy + y * s), (cx + x * s, cy + y * s + r), (cx + x * s - r, cy + y * s)], fill=BLUE)

def header(im, c, i, n):
    d = ImageDraw.Draw(im); f = F(MONO, 30); t = "[ " + c.get("series", "DUNIA & TEKNOLOGI") + " ]"
    d.text((60, 78), t, font=f, fill=CY)
    d.text((W - 60, 78), f"{i:02d}/{n:02d}", font=f, fill=DIM, anchor="ra")
    d.line((60, 130, W - 60, 130), fill=(0, 224, 208, 90), width=2)
    fb = F(FB, 30); bt = "Rumah Aspirasi · Arridhan Pranoto"; bw = d.textlength(bt, font=fb)
    x0 = W / 2 - bw / 2 - 60; d.rounded_rectangle((x0 - 20, 1598, W / 2 + bw / 2 + 30, 1660), radius=31, fill=NAVY, outline=(0, 160, 150), width=2)
    logo(d, x0 + 22, 1629, 0.17); d.text((x0 + 60, 1629), bt, font=fb, fill=WHITE, anchor="lm")

def glitch(im, xy, text, f, col=WHITE):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    x, y = xy; d.text((x - 5, y), text, font=f, fill=CY + (200,)); d.text((x + 5, y + 2), text, font=f, fill=MAG + (170,))
    im.alpha_composite(lay); ImageDraw.Draw(im).text((x, y), text, font=f, fill=col)

def tagline(d, y, t):
    if not t: return y
    d.text((80, y), t, font=F(MONO, 32), fill=CY); return y + 64

def title(im, d, y, t, size=84, mw=W - 160):
    f, li = fit(d, t, ARC, size, mw, 330, 1.12)
    for l in li: glitch(im, (80, y), l, f); y += int(f.size * 1.12)
    return y

def source(d, t):
    if not t: return
    f, li = fit(d, "src: " + t, MONO, 24, W - 160, 70, 1.25, 18); block(d, 80, 1500 - len(li) * 30, li, f, DIM, 1.25)

def panel(im, box, edge=CY, fill=(8, 22, 32, 235)):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=fill, outline=edge + (120,), width=2)
    for (x, y, sx, sy) in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
        d.line((x, y, x + 40 * sx, y), fill=edge + (255,), width=6); d.line((x, y, x, y + 40 * sy), fill=edge + (255,), width=6)
    im.alpha_composite(lay); return ImageDraw.Draw(im)

def padlock(im, cx, cy, s, open_=False, col=CY):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    bw, bh = 300 * s, 240 * s; sw = 34 * s
    sx = cx + (120 * s if open_ else 0); sy = cy - bh / 2 - (60 * s if open_ else 0)
    d.arc((sx - 110 * s, sy - 150 * s, sx + 110 * s, sy + 90 * s), 180, 360, fill=col + (255,), width=int(sw))
    d.line((sx - 110 * s + sw / 2 - 1, sy - 30 * s, sx - 110 * s + sw / 2 - 1, sy + (10 if open_ else 30) * s), fill=col + (255,), width=int(sw))
    if not open_: d.line((sx + 110 * s - sw / 2, sy - 30 * s, sx + 110 * s - sw / 2, sy + 30 * s), fill=col + (255,), width=int(sw))
    d.rounded_rectangle((cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2), radius=int(36 * s), fill=col + (255,))
    d.ellipse((cx - 30 * s, cy - 50 * s, cx + 30 * s, cy + 10 * s), fill=BG + (255,)); d.rectangle((cx - 12 * s, cy - 10 * s, cx + 12 * s, cy + 60 * s), fill=BG + (255,))
    glow = lay.filter(ImageFilter.GaussianBlur(28)); im.alpha_composite(glow); im.alpha_composite(lay)

def s_cover(sl, c, rnd, i, n):
    im = bg(rnd); d = ImageDraw.Draw(im)
    padlock(im, W / 2 + 180, 470, 1.05, sl.get("lock") == "open")
    d = ImageDraw.Draw(im); d.text((80, 720), sl.get("kicker", ""), font=F(MONO, 38), fill=YEL)
    y = 790; parts = sl["title"].split("|")
    for k, p in enumerate(parts):
        f, li = fit(d, p, ARC, 104, W - 160, 380, 1.08)
        for l in li: glitch(im, (80, y), l, f, CY if k == 1 else WHITE); y += int(f.size * 1.08)
    d = ImageDraw.Draw(im); y += 30
    fs, ls = fit(d, sl.get("sub", ""), FM, 46, W - 170, 220, 1.28); y = block(d, 80, y, ls, fs, TXT, 1.28)
    hint = sl.get("hint", "> tonton sampai akhir_" if c.get("video") else "> geser untuk cek faktanya_")
    if hint: d.text((80, min(y + 30, 1490)), hint, font=F(MONO, 32), fill=CY)
    header(im, c, i, n); return im

def s_fact(sl, c, rnd, i, n):
    im = bg(rnd); d = ImageDraw.Draw(im); y = tagline(d, 200, sl.get("tag"))
    y = title(im, d, y, sl["title"]) + 40; d = ImageDraw.Draw(im)
    fb, lb = fit(d, sl.get("body", ""), FM, 48, W - 220, 520, 1.32)
    h = len(lb) * int(fb.size * 1.32) + 90; d = panel(im, (60, y, W - 60, y + h)); block(d, 110, y + 45, lb, fb, TXT, 1.32); y += h + 40
    if sl.get("chips"):
        x = 80; f = F(FB, 34)
        for ch in sl["chips"]:
            tw = d.textlength(ch, font=f) + 44
            if x + tw > W - 80: x = 80; y += 76
            d.rounded_rectangle((x, y, x + tw, y + 60), radius=30, outline=CY, width=3); d.text((x + 22, y + 30), ch, font=f, fill=CY, anchor="lm"); x += tw + 16
    source(d, sl.get("source")); header(im, c, i, n); return im

def s_terminal(sl, c, rnd, i, n):
    im = bg(rnd); d = ImageDraw.Draw(im); y = tagline(d, 200, sl.get("tag"))
    y = title(im, d, y, sl["title"]) + 40
    fm = F(MONO, 34); rows = []
    for kind, t in sl["lines"]:
        li = wrap(d, t, fm, W - 330); rows.append((kind, li))
    h = sum(len(li) * 46 + 28 for _, li in rows) + 120
    d = panel(im, (60, y, W - 60, y + h))
    for k, col in enumerate((RED, YEL, GREEN)): d.ellipse((96 + k * 40, y + 30, 120 + k * 40, y + 54), fill=col)
    yy = y + 90
    for kind, li in rows:
        lab, col = {"ok": ("[ OK ]", GREEN), "warn": ("[ !! ]", YEL), "info": ("[ .. ]", CY), "bad": ("[ XX ]", RED)}[kind]
        d.text((96, yy), lab, font=fm, fill=col)
        for l in li: d.text((250, yy), l, font=fm, fill=TXT); yy += 46
        yy += 28
    y += h + 40
    if sl.get("foot"):
        ff, lf = fit(d, sl["foot"], FB, 42, W - 220, 160, 1.25); block(d, 80, y, lf, ff, YEL, 1.25)
    source(d, sl.get("source")); header(im, c, i, n); return im

def s_big(sl, c, rnd, i, n):
    im = bg(rnd); d = ImageDraw.Draw(im); y = tagline(d, 200, sl.get("tag"))
    f = F(ARC, 230); glitch(im, (70, y), sl["big"], f, YEL); y += 290
    y = title(im, ImageDraw.Draw(im), y, sl["title"], 70) + 40; d = ImageDraw.Draw(im)
    fb, lb = fit(d, sl.get("body", ""), FM, 48, W - 220, 1440 - y - 100, 1.32)
    h = len(lb) * int(fb.size * 1.32) + 90; d = panel(im, (60, y, W - 60, y + h), edge=YEL); block(d, 110, y + 45, lb, fb, TXT, 1.32)
    source(d, sl.get("source")); header(im, c, i, n); return im

def s_steps(sl, c, rnd, i, n):
    im = bg(rnd); d = ImageDraw.Draw(im); y = tagline(d, 200, sl.get("tag"))
    y = title(im, d, y, sl["title"]) + 50; d = ImageDraw.Draw(im)
    for k, it in enumerate(sl["items"], 1):
        ft, lt = fit(d, it, FB, 46, W - 340, 150, 1.22); h = max(len(lt) * int(ft.size * 1.22) + 50, 120)
        d = panel(im, (60, y, W - 60, y + h))
        d.text((110, y + h / 2), f"{k:02d}", font=F(ARC, 64), fill=CY, anchor="lm")
        block(d, 250, y + h / 2 - len(lt) * ft.size * 0.61, lt, ft, TXT, 1.22); y += h + 26
    source(d, sl.get("source")); header(im, c, i, n); return im

def s_scam(sl, c, rnd, i, n):
    im = bg(rnd); d = ImageDraw.Draw(im); y = tagline(d, 200, sl.get("tag"))
    y = title(im, d, y, sl["title"]) + 40; d = ImageDraw.Draw(im)
    fm = F(FM, 42); li = wrap(d, sl["msg"], fm, W - 340); h = len(li) * 56 + 150
    d = panel(im, (100, y, W - 100, y + h), edge=RED, fill=(40, 12, 18, 240))
    d.text((140, y + 36), "PESAN MASUK (CONTOH PALSU)", font=F(MONO, 28), fill=RED)
    block(d, 140, y + 96, li, fm, TXT, 1.33)
    # stempel PALSU
    st = Image.new("RGBA", (330, 120), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
    sd.rectangle((4, 4, 326, 116), outline=RED + (255,), width=8); sd.text((165, 62), "PENIPUAN", font=F(ARC, 52), fill=RED + (255,), anchor="mm")
    st = st.rotate(-10, expand=True, resample=Image.BICUBIC); im.alpha_composite(st, (W - 120 - st.width, int(y + h - 70)))
    d = ImageDraw.Draw(im); y += h + 125  # beri ruang untuk stempel PENIPUAN
    for fl in sl.get("flags", []):
        ft, lt = fit(d, fl, FB, 42, W - 260, 110, 1.2)
        d.text((86, y), "!", font=F(ARC, 46), fill=RED); block(d, 140, y, lt, ft, TXT, 1.2); y += len(lt) * int(ft.size * 1.2) + 26
    if sl.get("foot"):
        ff, lf = fit(d, sl["foot"], FB, 40, W - 220, 140, 1.25); block(d, 80, y + 10, lf, ff, YEL, 1.25)
    source(d, sl.get("source")); header(im, c, i, n); return im

def s_closing(sl, c, rnd, i, n):
    im = bg(rnd); padlock(im, W / 2, 400, 0.8, False, YEL); d = ImageDraw.Draw(im)
    y = title(im, d, 620, sl["title"], 80) + 40; d = ImageDraw.Draw(im)
    for o in sl["options"]:
        lab, txt = o.split(" ", 1); d = panel(im, (100, y, W - 100, y + 120))
        d.text((150, y + 60), lab, font=F(ARC, 56), fill=YEL, anchor="lm")
        ft, lt = fit(d, txt, FB, 46, W - 400, 90, 1.15); block(d, 240, y + 60 - len(lt) * ft.size * 0.58, lt, ft, TXT, 1.15); y += 145
    fc, lc = fit(d, sl.get("cta", ""), FK, 42, W - 240, 200, 1.25); hh = len(lc) * int(fc.size * 1.25) + 50
    d.rounded_rectangle((100, y + 10, W - 100, y + 10 + hh), radius=12, fill=CY)
    for k, l in enumerate(lc): d.text((W / 2, y + 35 + k * int(fc.size * 1.25)), l, font=fc, fill=BG, anchor="ma")
    header(im, c, i, n); return im

TYPES = {"cover": s_cover, "fact": s_fact, "terminal": s_terminal, "big": s_big, "steps": s_steps, "scam": s_scam, "closing": s_closing}

def main(cp, out):
    c = json.load(open(cp)); rnd = random.Random(c.get("seed", 1)); os.makedirs(out, exist_ok=True)
    n = len(c["slides"]); ims = []
    for i, s in enumerate(c["slides"], 1):
        im = TYPES[s["type"]](s, c, rnd, i, n).convert("RGB"); im.save(os.path.join(out, f"slide_{i}.jpg"), quality=92); ims.append(im)
    tw = 270; th = int(tw * H / W); cols = 4; rows = math.ceil(n / cols)
    pv = Image.new("RGB", (cols * tw, rows * th), BG)
    for k, im in enumerate(ims): pv.paste(im.resize((tw, th)), ((k % cols) * tw, (k // cols) * th))
    pv.save(os.path.join(out, "preview.jpg"), quality=88); print("ok", n, "->", out)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
