"""Gaya UNDANGAN (kartu undangan nikah): kertas krem-blush bertekstur, bingkai emas lengkung (arch),
ranting daun & bunga gambar sendiri di sudut, judul serif Playfair Display tebal, aksen huruf sambung
(Great Vibes), gelembung chat ilustrasi untuk hook, kartu rincian biaya bergaris titik, kalender
hari kerja, daftar berkas berbutir cincin, dan kartu "RSVP" A/B/C untuk closing.
Cocok untuk konten urusan nikah/keluarga/acara. Dipakai pertama 4 Des 2026 (Nikah di KUA Rp0).

Pemakaian: python3 -I tools/undangan.py konten.json carousel/YYYY-MM-DD-slug
konten.json:
{
  "seed": 4, "series": "INFO PUBLIK",
  "slides": [
    {"type": "cover", "kicker": "...", "chat": [["l","pesan kiri"],["r","pesan kanan"]], "script": "Padahal...",
     "title": "baris kecil di atas angka", "big": "Rp0", "sub": "..."},
    {"type": "price", "script": "Rincian", "title": "...", "rows": [["judul","keterangan","Rp0","rose|ink"]],
     "foot": "pita bawah", "note": "...", "source": "..."},
    {"type": "big", "script": "...", "title": "...", "big": "teks besar", "body": "...", "source": "..."},
    {"type": "calendar", "title": "...", "days": 10, "big": "...", "body": "...", "source": "..."},
    {"type": "list", "title": "...", "items": ["..."], "foot": "...", "source": "..."},
    {"type": "compare", "title": "...", "bad": ["judul","isi"], "good": ["judul","isi"], "source": "..."},
    {"type": "rsvp", "script": "RSVP", "title": "...", "options": ["A ...","B ...","C ..."], "cta": "..."}
  ]
}
Area aman TikTok: konten utama y 150-1560. Emoji tidak dipakai (font tidak mendukung).
"""
import json, math, os, random, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
HERE = os.path.dirname(os.path.abspath(__file__)); FD = os.path.join(HERE, "fonts")
GF = "/usr/share/fonts/truetype/google-fonts/ofl/"
SCRIPT = os.path.join(FD, "GreatVibes-Regular.ttf"); PF = os.path.join(FD, "PlayfairDisplay-VF.ttf")
PFI = os.path.join(FD, "PlayfairDisplay-Italic-VF.ttf")
def _find(n):
    for r, _, fs in os.walk(GF):
        if n in fs: return os.path.join(r, n)
FB = _find("FiraSans-Bold.ttf"); FM = _find("FiraSans-Medium.ttf"); FK = _find("FiraSans-Black.ttf")
CREAM, BLUSH, INK, ROSE, GOLD, SAGE = (251, 245, 238), (246, 226, 222), (34, 38, 74), (190, 72, 96), (186, 146, 82), (128, 158, 126)
NAVY, YEL, BLUE, LB, WHITE, GREY = (14, 22, 58), (245, 238, 27), (52, 78, 184), (83, 166, 245), (255, 255, 255), (120, 112, 112)
RED = (200, 60, 64)
CARD, BUB, LINE, CIRC, MUTED, ON, PILLBG, PILLFG = WHITE, WHITE, (232, 218, 200), (220, 232, 218), (200, 160, 160), WHITE, NAVY, YEL
THEME = "undangan"

def set_theme(name):
    """'undangan' (krem, bunga) atau 'tegas' (gelap, tipografi besar, motif cincin garis, aksen kuning)."""
    global THEME, CREAM, BLUSH, INK, ROSE, GOLD, GREY, CARD, BUB, LINE, CIRC, MUTED, ON, PILLBG, PILLFG, PF, SCRIPT
    THEME = name
    if name == "tegas":
        CREAM, BLUSH, INK, ROSE, GOLD, GREY = (17, 17, 21), (34, 26, 24), (244, 240, 232), YEL, (78, 78, 92), (150, 150, 162)
        CARD, BUB, LINE, CIRC, MUTED, ON, PILLBG, PILLFG = (30, 30, 38), (44, 44, 54), (60, 60, 72), (52, 52, 64), (110, 110, 124), (17, 17, 21), YEL, (17, 17, 21)
        PF = _find("Anton-Regular.ttf"); SCRIPT = FK

# Playfair default angka gaya lama ("0" mirip "o"): paksa angka tegak (lnum) untuk font Playfair.
_t0, _l0 = ImageDraw.ImageDraw.text, ImageDraw.ImageDraw.textlength
def _isvf(f): return f is not None and str(getattr(f, "path", "")).endswith("VF.ttf")
def _text(self, xy, text, fill=None, font=None, *a, **k):
    if _isvf(font): k.setdefault("features", ["lnum"])
    return _t0(self, xy, text, fill, font, *a, **k)
def _tlen(self, text, font=None, *a, **k):
    if _isvf(font): k.setdefault("features", ["lnum"])
    return _l0(self, text, font, *a, **k)
ImageDraw.ImageDraw.text, ImageDraw.ImageDraw.textlength = _text, _tlen

def F(p, s, wt=None):
    f = ImageFont.truetype(p, s)
    if wt:
        try: f.set_variation_by_axes([wt])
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
    if cur: out.append(cur)
    return out
def fit(d, t, p, s, mw, mh, lh=1.2, mn=24, wt=None):
    while s > mn:
        f = F(p, s, wt); li = wrap(d, t, f, mw)
        if len(li) * s * lh <= mh: return f, li
        s -= 2
    f = F(p, mn, wt); return f, wrap(d, t, f, mw)
def block(d, x, y, li, f, fill, lh=1.2, center=False):
    for l in li:
        if center: d.text((x, y), l, font=f, fill=fill, anchor="ma")
        else: d.text((x, y), l, font=f, fill=fill)
        y += int(f.size * lh)
    return y

def leaf(d, x, y, ang, L, col):
    a = math.radians(ang); pts = []
    for k in range(21):
        t = k / 20; w = math.sin(t * math.pi) * L * 0.28
        px, py = t * L, w
        pts.append((x + px * math.cos(a) - py * math.sin(a), y + px * math.sin(a) + py * math.cos(a)))
    for k in range(20, -1, -1):
        t = k / 20; w = -math.sin(t * math.pi) * L * 0.28
        px, py = t * L, w
        pts.append((x + px * math.cos(a) - py * math.sin(a), y + px * math.sin(a) + py * math.cos(a)))
    d.polygon(pts, fill=col)

def sprig(d, x, y, ang, rnd, scale=1.0):
    a = math.radians(ang); L = 260 * scale
    ex, ey = x + L * math.cos(a), y + L * math.sin(a)
    d.line((x, y, ex, ey), fill=SAGE + (255,), width=int(5 * scale))
    for k in range(1, 7):
        t = k / 7; px, py = x + (ex - x) * t, y + (ey - y) * t
        for side in (-1, 1):
            leaf(d, px, py, ang + side * (38 + rnd.uniform(-6, 6)), 70 * scale * (1.1 - t * 0.4),
                 (SAGE[0] + rnd.randint(-12, 12), SAGE[1] + rnd.randint(-10, 10), SAGE[2] + rnd.randint(-12, 12), 255))
    for k in range(2):  # bunga kecil
        fx, fy = x + (ex - x) * (0.35 + k * 0.4) + rnd.uniform(-20, 20), y + (ey - y) * (0.35 + k * 0.4) + rnd.uniform(-20, 20)
        r = 22 * scale
        for p in range(5):
            pa = p * 2 * math.pi / 5; cx, cy = fx + r * 0.9 * math.cos(pa), fy + r * 0.9 * math.sin(pa)
            d.ellipse((cx - r * 0.75, cy - r * 0.75, cx + r * 0.75, cy + r * 0.75), fill=(236, 170, 178, 255))
        d.ellipse((fx - r * 0.45, fy - r * 0.45, fx + r * 0.45, fy + r * 0.45), fill=GOLD + (255,))

def dark(rnd):
    im = Image.new("RGB", (W, H), CREAM)
    g = Image.new("L", (W, H), 0); ImageDraw.Draw(g).ellipse((-500, 700, W + 500, H + 900), fill=255)
    g = g.filter(ImageFilter.GaussianBlur(320)); im = Image.composite(Image.new("RGB", (W, H), BLUSH), im, g)
    noise = Image.effect_noise((W // 2, H // 2), 30).resize((W, H)).convert("L")
    im = Image.blend(im, Image.merge("RGB", (noise, noise, noise)), 0.05).convert("RGBA")
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    cx, cy, r = W - 120 + rnd.randint(-30, 30), 300 + rnd.randint(-40, 60), 250   # dua cincin bertaut (garis)
    d.ellipse((cx - r - 150, cy - r, cx + r - 150, cy + r), outline=(245, 238, 27, 34), width=26)
    d.ellipse((cx - r + 60, cy - r + 40, cx + r + 60, cy + r + 40), outline=(245, 238, 27, 34), width=26)
    for (x, y, sx, sy) in ((54, 160, 1, 1), (W - 54, 160, -1, 1), (54, 1560, 1, -1), (W - 54, 1560, -1, -1)):
        d.line((x, y, x + 70 * sx, y), fill=YEL + (255,), width=6); d.line((x, y, x, y + 70 * sy), fill=YEL + (255,), width=6)
    im.alpha_composite(lay); return im

def paper(rnd):
    if THEME == "tegas": return dark(rnd)
    im = Image.new("RGB", (W, H), CREAM)
    g = Image.new("L", (W, H), 0); ImageDraw.Draw(g).ellipse((-400, 900, W + 400, H + 900), fill=255)
    g = g.filter(ImageFilter.GaussianBlur(300)); im = Image.composite(Image.new("RGB", (W, H), BLUSH), im, g)
    noise = Image.effect_noise((W // 2, H // 2), 18).resize((W, H)).convert("L")
    im = Image.blend(im, Image.merge("RGB", (noise, noise, noise)), 0.035)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    # bingkai emas lengkung ganda
    for off, wd in ((44, 4), (60, 2)):
        x0, x1, top, bot = off, W - off, 150 + off, 1560 + (60 - off)
        r = (x1 - x0) / 2
        d.arc((x0, top, x1, top + 2 * r), 180, 360, fill=GOLD + (255,), width=wd)
        d.line((x0, top + r, x0, bot), fill=GOLD + (255,), width=wd); d.line((x1, top + r, x1, bot), fill=GOLD + (255,), width=wd)
        d.line((x0, bot, x1, bot), fill=GOLD + (255,), width=wd)
    sprig(d, 40, 1560, -62, rnd, 0.9); sprig(d, 60, 1580, -20, rnd, 0.7)
    sprig(d, W - 40, 330, 180 + 55, rnd, 0.75)
    im = im.convert("RGBA"); im.alpha_composite(lay); return im

def logo(d, cx, cy, s):
    P = lambda pts, col: d.line([(cx + x * s, cy + y * s) for x, y in pts], fill=col, width=max(2, int(17 * s)), joint="curve")
    P([(-137, -2), (0, 95), (137, -2)], BLUE); P([(-109, -22), (0, 56), (109, -22)], BLUE)
    P([(-82, -32), (0, -94), (82, -32)], YEL); P([(-56, -13), (0, -58), (56, -13)], YEL)
    for x, y in ((0, -16), (-19, 0), (19, 0), (0, 16)):
        r = 8 * s; d.polygon([(cx + x * s, cy + y * s - r), (cx + x * s + r, cy + y * s), (cx + x * s, cy + y * s + r), (cx + x * s - r, cy + y * s)], fill=BLUE)

def header(im, c, i, n):
    d = ImageDraw.Draw(im); f = F(FK, 32); t = c.get("series", "INFO PUBLIK")
    tw = d.textlength(t, font=f)
    d.rounded_rectangle((60, 66, 60 + tw + 48, 122), radius=28, fill=PILLBG); d.text((84, 76), t, font=f, fill=PILLFG)
    d.text((W - 64, 94), f"{i}/{n}", font=F(PF, 36, 700), fill=GOLD, anchor="rm")
    fb = F(FB, 30); bt = "Rumah Aspirasi · Arridhan Pranoto"; bw = d.textlength(bt, font=fb)
    x0 = W / 2 - bw / 2 - 60; d.rounded_rectangle((x0 - 20, 1598, W / 2 + bw / 2 + 30, 1660), radius=31, fill=NAVY, outline=(90, 100, 150) if THEME == "tegas" else None, width=2)
    logo(d, x0 + 22, 1629, 0.17); d.text((x0 + 60, 1629), bt, font=fb, fill=WHITE, anchor="lm")

def script(d, x, y, t, size=96, col=None, anchor="la"):
    col = col or ROSE
    if THEME == "tegas":
        f = F(FK, int(size * 0.44)); t = t.upper(); tw = d.textlength(t, font=f)
        x0 = x - tw / 2 if anchor[0] == "m" else x
        d.rectangle((x0 - 16, y + 4, x0 + tw + 16, y + f.size * 1.25), fill=(232, 72, 60)); d.text((x0, y + 8), t, font=f, fill=WHITE); return
    d.text((x, y), t, font=F(SCRIPT, size), fill=col, anchor=anchor)

def source(d, x, y, t, w, center=False):
    if not t: return
    f, li = fit(d, "Sumber: " + t, FM, 27, w, 80, 1.2, 20); block(d, x, y, li, f, GREY, 1.2, center)

def card(im, box, col=None, rad=36, shadow=True, outline=None):
    col = col or CARD
    x0, y0, x1, y1 = box
    if shadow:
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((x0 + 6, y0 + 18, x1 + 6, y1 + 18), radius=rad, fill=(0, 0, 0, 150) if THEME == "tegas" else (120, 70, 70, 70))
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(20)))
    d = ImageDraw.Draw(im); d.rounded_rectangle(box, radius=rad, fill=col, outline=outline, width=3 if outline else 0); return d

def bubble(im, side, text, y):
    d = ImageDraw.Draw(im); f = F(FM, 44); li = wrap(d, text, f, 600)
    tw = max(d.textlength(l, font=f) for l in li); bh = len(li) * 56 + 44; bw = tw + 64
    if side == "l": x0, col, tc = 120, BUB, INK
    else: x0, col, tc = W - 120 - bw, (52, 78, 184), WHITE
    dd = card(im, (x0, y, x0 + bw, y + bh), col=col, rad=34)
    tx = x0 + 18 if side == "l" else x0 + bw - 18
    dd.polygon([(tx - 14, y + bh - 30), (tx + 14, y + bh - 30), (tx + (-22 if side == "l" else 22), y + bh + 14)], fill=col)
    block(dd, x0 + 32, y + 22, li, f, tc, 1.27); return y + bh + 34

def s_cover(sl, c, rnd, i, n):
    im = paper(rnd); d = ImageDraw.Draw(im)
    d.text((W / 2, 250), sl.get("kicker", ""), font=F(FK, 40), fill=ROSE, anchor="ma")
    y = 330
    for side, t in sl.get("chat", []): y = bubble(im, side, t, y)
    d = ImageDraw.Draw(im)
    script(d, W / 2, y + 20, sl.get("script", "Padahal..."), 110, None, "ma"); y += 150
    ft, lt = fit(d, sl.get("title", ""), PF, 62, W - 220, 160, 1.15, wt=800); y = block(d, W / 2, y, lt, ft, INK, 1.15, True)
    bs = 360 if THEME == "tegas" else 330; fbg = F(PF, bs, 900); bt = sl.get("big", "Rp0")
    d.text((W / 2, y - 20), bt, font=fbg, fill=ROSE, anchor="ma")
    if sl.get("tape"):
        ft2 = F(FK, 46); tt = sl["tape"]; tw2 = d.textlength(tt, font=ft2) + 70
        tp = Image.new("RGBA", (int(tw2), 84), (232, 72, 60, 255)); ImageDraw.Draw(tp).text((35, 14), tt, font=ft2, fill=WHITE)
        tp = tp.rotate(-8, expand=True, resample=Image.BICUBIC); bw2 = d.textlength(bt, font=fbg)
        bb = d.textbbox((W / 2, y - 20), bt, font=fbg, anchor="ma"); im.alpha_composite(tp, (int(bb[2] - tp.width + 60), int(bb[3] - tp.height + 20)))
    y = d.textbbox((W / 2, y - 20), bt, font=fbg, anchor="ma")[3] + 60
    fs, ls = fit(d, sl.get("sub", ""), FM, 44, W - 380, 170, 1.25); block(d, W / 2, y, ls, fs, INK, 1.25, True)
    header(im, c, i, n); return im

def title_block(d, sl, y=200):
    if sl.get("script"): script(d, W / 2, y, sl["script"], 92, None, "ma"); y += 120
    ft, lt = fit(d, sl.get("title", ""), PF, 100 if THEME == "tegas" else 70, W - 240, 230, 1.12, wt=850); return block(d, W / 2, y, lt, ft, INK, 1.12, True)

def dots(d, x0, x1, y):
    for x in range(int(x0), int(x1), 16): d.ellipse((x, y, x + 5, y + 5), fill=(200, 180, 150))

def s_price(sl, c, rnd, i, n):
    im = paper(rnd); d = ImageDraw.Draw(im); y = title_block(d, sl) + 40
    rows = sl["rows"]; ch = 160 * len(rows) + 120
    d = card(im, (110, y, W - 110, y + ch), outline=GOLD); yy = y + 50
    for k, r in enumerate(rows):
        col = ROSE if len(r) > 3 and r[3] == "rose" else INK
        d.text((160, yy), r[0], font=F(FB, 46), fill=INK)
        d.text((160, yy + 60), r[1], font=F(FM, 32), fill=GREY)
        fv = F(PF, 64, 900); vw = d.textlength(r[2], font=fv)
        d.text((W - 160, yy + 4), r[2], font=fv, fill=col, anchor="ra")
        if k < len(rows) - 1: d.line((160, yy + 128, W - 160, yy + 128), fill=LINE, width=2)
        yy += 160
    y += ch + 30
    if sl.get("foot"):
        ff, lf = fit(d, sl["foot"], FK, 42, W - 300, 120, 1.2); hh = len(lf) * 52 + 40
        d.rounded_rectangle((130, y, W - 130, y + hh), radius=hh // 2 if hh < 120 else 30, fill=ROSE)
        block(d, W / 2, y + 20, lf, ff, ON, 1.2, True); y += hh + 30
    fn, ln = fit(d, sl.get("note", ""), FM, 36, W - 260, 1440 - y, 1.3); y = block(d, W / 2, y, ln, fn, INK, 1.3, True)
    source(d, W / 2, 1470, sl.get("source"), W - 300, True)
    header(im, c, i, n); return im

def s_big(sl, c, rnd, i, n):
    im = paper(rnd); d = ImageDraw.Draw(im); y = title_block(d, sl, 230) + 50
    fbg, lb = fit(d, sl.get("big", ""), PF, 120, W - 240, 420, 1.05, wt=900); y = block(d, W / 2, y, lb, fbg, ROSE, 1.05, True) + 40
    d.line((W / 2 - 80, y, W / 2 + 80, y), fill=GOLD, width=4); y += 50
    fb, lb2 = fit(d, sl.get("body", ""), FM, 48, W - 260, 1430 - y, 1.35); block(d, W / 2, y, lb2, fb, INK, 1.35, True)
    source(d, W / 2, 1470, sl.get("source"), W - 300, True)
    header(im, c, i, n); return im

def s_calendar(sl, c, rnd, i, n):
    im = paper(rnd); d = ImageDraw.Draw(im); y = title_block(d, sl, 220) + 40
    days = ["SEN", "SEL", "RAB", "KAM", "JUM", "SAB", "MIN"]; cw, chh = 112, 100; x0 = (W - cw * 7) / 2
    d = card(im, (x0 - 30, y, x0 + cw * 7 + 30, y + 90 + chh * 3 + 40), outline=GOLD)
    for k, t in enumerate(days): d.text((x0 + cw * k + cw / 2, y + 30), t, font=F(FB, 28), fill=GREY if k < 5 else ROSE, anchor="ma")
    cnt = 0; target = sl.get("days", 10)
    for wk in range(3):
        for k in range(7):
            cx, cy = x0 + cw * k + cw / 2, y + 90 + chh * wk + chh / 2
            if wk == 2 and k > 0: continue
            if k < 5 and cnt < target:
                cnt += 1; d.ellipse((cx - 38, cy - 38, cx + 38, cy + 38), fill=CIRC)
                d.text((cx, cy), str(cnt), font=F(FB, 38), fill=INK, anchor="mm")
            elif k >= 5:
                d.text((cx, cy), "libur", font=F(FM, 24), fill=MUTED, anchor="mm")
            else:
                d.ellipse((cx - 44, cy - 44, cx + 44, cy + 44), fill=ROSE)
                d.text((cx, cy), "AKAD", font=F(FK, 24), fill=ON, anchor="mm")
    # hari akad: Senin minggu ke-3
    cx, cy = x0 + cw / 2, y + 90 + chh * 2 + chh / 2
    d.ellipse((cx - 44, cy - 44, cx + 44, cy + 44), fill=ROSE); d.text((cx, cy), "AKAD", font=F(FK, 24), fill=ON, anchor="mm")
    d.text((x0 + cw * 1.3, cy), "<- akad paling cepat: hari kerja ke-11", font=F(FM, 30), fill=ROSE, anchor="lm")
    y += 90 + chh * 3 + 80
    fbg, lb = fit(d, sl.get("big", ""), PF, 84, W - 240, 200, 1.05, wt=900); y = block(d, W / 2, y, lb, fbg, ROSE, 1.05, True) + 30
    fb, lb2 = fit(d, sl.get("body", ""), FM, 42, W - 260, 1440 - y, 1.32); block(d, W / 2, y, lb2, fb, INK, 1.32, True)
    source(d, W / 2, 1470, sl.get("source"), W - 300, True)
    header(im, c, i, n); return im

def s_list(sl, c, rnd, i, n):
    im = paper(rnd); d = ImageDraw.Draw(im); y = title_block(d, sl, 220) + 50
    for it in sl["items"]:
        ft, lt = fit(d, it, FB, 50, W - 330, 130, 1.2); h = max(len(lt) * int(ft.size * 1.2), 64)
        cy = y + h / 2; d.ellipse((150, cy - 26, 202, cy + 26), outline=GOLD, width=7); d.ellipse((168, cy - 8, 184, cy + 8), fill=ROSE)
        block(d, 236, y, lt, ft, INK, 1.2); y += h + 52
    if sl.get("foot"):
        ff, lf = fit(d, sl["foot"], FB, 38, W - 320, 130, 1.25); hh = len(lf) * int(ff.size * 1.25) + 44
        d = card(im, (130, y + 10, W - 130, y + 10 + hh), col=CARD if THEME == "tegas" else BLUSH, shadow=False, outline=ROSE); block(d, W / 2, y + 32, lf, ff, INK, 1.25, True)
    source(d, W / 2, 1470, sl.get("source"), W - 300, True)
    header(im, c, i, n); return im

def s_compare(sl, c, rnd, i, n):
    im = paper(rnd); d = ImageDraw.Draw(im); y = title_block(d, sl, 230) + 50
    for (hd, body), col, mark in ((sl["bad"], (214, 120, 120), "x"), (sl["good"], (110, 150, 108), "v")):
        fb, lb = fit(d, body, FM, 48, W - 360, 340, 1.3); hh = len(lb) * int(fb.size * 1.3) + 150
        d = card(im, (120, y, W - 120, y + hh), outline=col)
        d.ellipse((160, y + 34, 228, y + 102), fill=col)
        if mark == "x": d.line((180, y + 54, 208, y + 82), fill=WHITE, width=8); d.line((208, y + 54, 180, y + 82), fill=WHITE, width=8)
        else: d.line((176, y + 70, 190, y + 84, 214, y + 54), fill=WHITE, width=8, joint="curve")
        d.text((250, y + 68), hd, font=F(PF, 50, 850), fill=col, anchor="lm")
        block(d, 160, y + 128, lb, fb, INK, 1.3); y += hh + 50
    source(d, W / 2, 1470, sl.get("source"), W - 300, True)
    header(im, c, i, n); return im

def s_rsvp(sl, c, rnd, i, n):
    im = paper(rnd); d = ImageDraw.Draw(im); y = title_block(d, sl, 230) + 50
    for k, o in enumerate(sl["options"]):
        lab, txt = o.split(" ", 1)
        d = card(im, (130, y, W - 130, y + 140), outline=GOLD)
        d.ellipse((160, y + 30, 240, y + 110), fill=ROSE if (k == 0 or THEME == "tegas") else (BLUE if k == 1 else GOLD))
        d.text((200, y + 70), lab, font=F(PF, 46, 900), fill=ON, anchor="mm")
        ft, lt = fit(d, txt, FB, 48, W - 440, 100, 1.15); block(d, 270, y + 70 - len(lt) * ft.size * 0.58, lt, ft, INK, 1.15)
        y += 175
    y += 20
    fc, lc = fit(d, sl.get("cta", ""), FK, 42, W - 320, 200, 1.25); hh = len(lc) * int(fc.size * 1.25) + 50
    d.rounded_rectangle((130, y, W - 130, y + hh), radius=34, fill=YEL if THEME == "tegas" else NAVY); block(d, W / 2, y + 25, lc, fc, NAVY if THEME == "tegas" else YEL, 1.25, True)
    header(im, c, i, n); return im

TYPES = {"cover": s_cover, "price": s_price, "big": s_big, "calendar": s_calendar, "list": s_list, "compare": s_compare, "rsvp": s_rsvp}

def main(cp, out):
    c = json.load(open(cp)); set_theme(c.get("theme", "undangan")); rnd = random.Random(c.get("seed", 1)); os.makedirs(out, exist_ok=True)
    n = len(c["slides"]); ims = []
    for i, s in enumerate(c["slides"], 1):
        im = TYPES[s["type"]](s, c, rnd, i, n).convert("RGB"); im.save(os.path.join(out, f"slide_{i}.jpg"), quality=92); ims.append(im)
    tw = 270; th = int(tw * H / W); cols = 4; rows = math.ceil(n / cols)
    pv = Image.new("RGB", (cols * tw, rows * th), CREAM)
    for k, im in enumerate(ims): pv.paste(im.resize((tw, th)), ((k % cols) * tw, (k // cols) * th))
    pv.save(os.path.join(out, "preview.jpg"), quality=88); print("ok", n, "->", out)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
