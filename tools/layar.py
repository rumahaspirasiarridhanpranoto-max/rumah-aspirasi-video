"""Gaya LAYAR HP / BUKTI CHAT (waspada penipuan): latar gelap "mode siaga" dengan cahaya merah,
mockup HP generik berisi percakapan chat ILUSTRASI buatan sendiri (bukan tangkapan layar asli, tanpa
logo aplikasi/merek), lingkaran & nomor merah yang menandai "tanda bahaya", kartu FAKTA hijau, slide
kuis "mana yang asli?", langkah darurat bernomor, dan closing A/B/C. Cocok untuk seri Rabu
"Waspada Penipuan Pekan Ini". Dipakai pertama 2 Des 2026 (tilang ETLE APK & link pemutihan palsu).

Pemakaian: python3 -I tools/layar.py konten.json carousel/YYYY-MM-DD-slug
konten.json:
{
  "seed": 3, "series": "WASPADA PENIPUAN",
  "slides": [
    {"type": "cover", "kicker": "...", "title": "Judul hook", "hl": "kata|merah", "sub": "...",
     "chat": {"name": "+62 8xx", "sub": "bukan kontak", "msgs": [{"t": "text", "txt": "..."},
              {"t": "file", "name": "SURAT-TILANG.apk", "size": "6,1 MB"}]}, "stamp": "JANGAN KLIK"},
    {"type": "scam", "no": "MODUS 1", "title": "...", "chat": {...},
     "marks": [[indeks_pesan, "label tanda bahaya"], ...], "fact": "...", "source": "..."},
    {"type": "quiz", "title": "...", "a": {chat}, "b": {chat}, "foot": "..."},
    {"type": "checklist", "kicker": "...", "title": "...", "items": ["..."], "source": "..."},
    {"type": "steps", "title": "...", "items": [["judul", "isi"], ...], "source": "..."},
    {"type": "closing", "title": "...", "options": ["A ...", "B ...", "C ..."], "cta": "..."}
  ]
}
Jenis pesan chat: text (txt), file (name, size), link (url, txt). "ok": true pada chat = pengirim
terverifikasi (centang) untuk contoh pesan resmi. Area aman TikTok: konten utama y 150-1560.
Opsional: "glow": [r, g, b] mengganti warna cahaya latar utama (default merah tua) agar tiap edisi tidak monoton.
Untuk VIDEO slideshow: jangan menulis "geser" di teks (mis. foot kuis: "jawabannya muncul sebentar lagi").
"""
import json, math, os, random, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
GF = "/usr/share/fonts/truetype/google-fonts/"; O = GF + "ofl/"
def _find(n):
    for r, _, fs in os.walk(O):
        if n in fs: return os.path.join(r, n)
    return GF + "Poppins-Bold.ttf"
ANT = _find("Anton-Regular.ttf"); ARC = _find("ArchivoBlack-Regular.ttf")
FB = _find("FiraSans-Bold.ttf"); FM = _find("FiraSans-Medium.ttf"); FK = _find("FiraSans-Black.ttf")
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
BG, NAVY, BLUE, LB, YEL = (12, 10, 22), (14, 22, 58), (52, 78, 184), (83, 166, 245), (245, 238, 27)
RED, RED2, GREEN, WHITE, INK, GREY = (232, 44, 56), (120, 14, 26), (30, 170, 100), (255, 255, 255), (18, 24, 52), (130, 134, 150)
CHATBG, BUB = (226, 221, 212), (255, 255, 255)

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
def fit(d, t, p, s, mw, mh, lh=1.15, mn=26):
    while s > mn:
        f = F(p, s); li = wrap(d, t, f, mw)
        if len(li) * s * lh <= mh: return f, li
        s -= 2
    f = F(p, mn); return f, wrap(d, t, f, mw)
def block(d, x, y, li, f, fill, lh=1.15, center=False, w=W):
    for l in li:
        if center: d.text((x + w / 2, y), l, font=f, fill=fill, anchor="ma")
        else: d.text((x, y), l, font=f, fill=fill)
        y += int(f.size * lh)
    return y
def hl_block(d, x, y, li, f, hl, col=WHITE, hc=RED, lh=1.08, center=True):
    hs = {h.lower().strip("?!.,") for h in hl.split("|")} if hl else set()
    for l in li:
        ws = l.split(); tw = d.textlength(l, font=f); cx = x + (W - tw) / 2 if center else x
        for w in ws:
            c = hc if w.lower().strip("?!.,") in hs else col
            d.text((cx, y), w, font=f, fill=c); cx += d.textlength(w + " ", font=f)
        y += int(f.size * lh)
    return y

GLOW = RED2  # bisa diganti lewat konten.json "glow": [r, g, b] (variasi warna antar-edisi)
def bg(rnd, glow=None):
    glow = tuple(glow or GLOW)
    im = Image.new("RGB", (W, H), BG)
    g = Image.new("RGB", (W, H), BG); gd = ImageDraw.Draw(g)
    cx = rnd.randint(200, 880)
    gd.ellipse((cx - 700, -500, cx + 700, 700), fill=glow); gd.ellipse((-400, 1300, 700, 2300), fill=(30, 20, 70))
    g = g.filter(ImageFilter.GaussianBlur(220)); im = Image.blend(im, g, 0.85); d = ImageDraw.Draw(im)
    for y in range(0, H, 5): d.line((0, y, W, y), fill=(0, 0, 0), width=1)  # scanline tipis
    im = Image.blend(Image.new("RGB", (W, H), BG), im, 0.92)
    return im

def header(im, c, i, n):
    d = ImageDraw.Draw(im); f = F(FK, 34); t = c.get("series", "WASPADA")
    tw = d.textlength(t, font=f)
    d.rounded_rectangle((56, 70, 56 + tw + 92, 128), radius=29, fill=RED)
    d.polygon([(80, 116), (100, 82), (120, 116)], fill=YEL); d.text((100, 103), "!", font=F(FK, 26), fill=INK, anchor="mm")
    d.text((130, 80), t, font=f, fill=WHITE)
    d.text((W - 60, 99), f"{i}/{n}", font=F(MONO, 34), fill=(200, 190, 210), anchor="rm")
    fb = F(FB, 30); bt = "Rumah Aspirasi · Arridhan Pranoto"; bw = d.textlength(bt, font=fb)
    d.rounded_rectangle((W / 2 - bw / 2 - 30, 1600, W / 2 + bw / 2 + 30, 1656), radius=28, outline=(170, 150, 190), width=3)
    d.text((W / 2, 1628), bt, font=fb, fill=(235, 228, 245), anchor="mm")

def source(d, x, y, s, w=W - 120):
    if not s: return y
    f = F(FM, 26); li = wrap(d, "Sumber: " + s, f, w)
    for l in li: d.text((x, y), l, font=f, fill=(190, 180, 205)); y += 32
    return y

# ---------- mockup HP ----------
def layout_msgs(d, msgs, bw):
    """hitung tinggi tiap bubble; kembalikan list (tinggi, data render)"""
    out = []
    ft = F(FM, 32)
    for m in msgs:
        if m["t"] == "text":
            li = wrap(d, m["txt"], ft, bw - 44); h = 30 + len(li) * 40 + 30; out.append((h, ("text", li)))
        elif m["t"] == "file":
            out.append((150, ("file", m)))
        else:
            li = wrap(d, m.get("txt", ""), ft, bw - 44); h = 112 + len(li) * 40 + 24; out.append((h, ("link", m, li)))
    return out

def phone(im, box, chat, marks=None, scale_txt=1):
    x0, y0, x1, y1 = box; d = ImageDraw.Draw(im)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((x0 + 10, y0 + 24, x1 + 10, y1 + 24), radius=70, fill=(0, 0, 0, 200))
    im.paste(sh.filter(ImageFilter.GaussianBlur(24)), (0, 0), sh.filter(ImageFilter.GaussianBlur(24)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle(box, radius=66, fill=(28, 28, 36), outline=(90, 90, 110), width=4)
    sx0, sy0, sx1, sy1 = x0 + 22, y0 + 22, x1 - 22, y1 - 22
    scr = Image.new("RGB", (sx1 - sx0, sy1 - sy0), CHATBG); sd = ImageDraw.Draw(scr); sw, shh = scr.size
    for k in range(0, sw + shh, 46): sd.line((k, 0, k - shh, shh), fill=(218, 212, 202), width=2)  # pola latar chat
    # bar atas
    hdr = 128 if not chat.get("ok") else 128
    sd.rectangle((0, 0, sw, hdr), fill=(40, 52, 92) if chat.get("ok") else (70, 74, 86))
    sd.text((40, 62), "<", font=F(FB, 44), fill=WHITE, anchor="lm")
    sd.ellipse((78, 30, 146, 98), fill=(150, 156, 175)); sd.ellipse((99, 42, 125, 68), fill=(230, 232, 240)); sd.pieslice((88, 70, 136, 118), 180, 360, fill=(230, 232, 240))
    nm = chat.get("name", "+62 8xx"); fnm = F(FB, 36)
    sd.text((166, 34), nm, font=fnm, fill=WHITE)
    if chat.get("ok"):
        tx = 166 + sd.textlength(nm, font=fnm) + 26; sd.ellipse((tx - 18, 34, tx + 18, 70), fill=LB)
        sd.line((tx - 9, 52, tx - 2, 60, tx + 10, 44), fill=WHITE, width=5)
    sd.text((166, 80), chat.get("sub", ""), font=F(FM, 26), fill=(215, 218, 230))
    bw = int(sw * 0.84); lay = layout_msgs(sd, chat["msgs"], bw); y = hdr + 30; pos = []
    for h, r in lay:
        bx0, by0, bx1, by1 = 26, y, 26 + bw, y + h
        sd.rounded_rectangle((bx0 + 3, by0 + 4, bx1 + 3, by1 + 4), radius=22, fill=(195, 188, 176))
        sd.rounded_rectangle((bx0, by0, bx1, by1), radius=22, fill=BUB)
        if r[0] == "text":
            block(sd, bx0 + 22, by0 + 28, r[1], F(FM, 32), INK, 40 / 32)
        elif r[0] == "file":
            m = r[1]; sd.rounded_rectangle((bx0 + 18, by0 + 18, bx1 - 18, by1 - 18), radius=16, fill=(238, 240, 246))
            sd.rounded_rectangle((bx0 + 36, by0 + 34, bx0 + 114, by1 - 34), radius=10, fill=(90, 170, 80))
            sd.text((bx0 + 75, by0 + 75), "APK", font=F(FK, 24), fill=WHITE, anchor="mm")
            ff, lf = fit(sd, m["name"], FB, 34, bw - 190, 44, 1.1, 22); sd.text((bx0 + 136, by0 + 40), lf[0], font=ff, fill=INK)
            st = m.get("size", "") + " · Ketuk untuk unduh"
            if sd.textlength(st, font=F(FM, 26)) > bw - 170: st = m.get("size", "") + " · Unduh"
            sd.text((bx0 + 136, by0 + 88), st, font=F(FM, 26), fill=GREY)
        else:
            m, li = r[1], r[2]
            sd.rounded_rectangle((bx0 + 18, by0 + 18, bx1 - 18, by0 + 96), radius=14, fill=(232, 236, 246))
            sd.rectangle((bx0 + 18, by0 + 18, bx0 + 28, by0 + 96), fill=LB)
            sd.text((bx0 + 46, by0 + 57), m["url"], font=F(FB, 32), fill=(30, 90, 200), anchor="lm")
            block(sd, bx0 + 22, by0 + 112, li, F(FM, 32), INK, 40 / 32)
        sd.text((bx1 - 16, by1 - 8), "09.41", font=F(FM, 22), fill=GREY, anchor="rd") if r[0] == "text" else None
        pos.append((bx0 + sx0, by0 + sy0, bx1 + sx0, by1 + sy0)); y += h + 22
    # bar ketik bawah
    sd.rounded_rectangle((20, shh - 92, sw - 110, shh - 22), radius=35, fill=WHITE); sd.text((52, shh - 57), "Ketik pesan", font=F(FM, 30), fill=GREY, anchor="lm")
    sd.ellipse((sw - 96, shh - 94, sw - 22, shh - 20), fill=(70, 74, 86))
    m = Image.new("L", scr.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, sw, shh), radius=48, fill=255)
    im.paste(scr, (sx0, sy0), m)
    d = ImageDraw.Draw(im); d.rounded_rectangle(((x0 + x1) / 2 - 70, y0 + 8, (x0 + x1) / 2 + 70, y0 + 22), radius=7, fill=(28, 28, 36))
    if marks:
        for k, (idx, _) in enumerate(marks, 1):
            if idx >= len(pos): continue
            a, b, c2, e = pos[idx]
            d.rounded_rectangle((a - 10, b - 10, c2 + 10, e + 10), radius=28, outline=RED, width=8)
            cx, cy = c2 + 8, b + 4 + (k - 1) * 0
            d.ellipse((cx - 38, cy - 38, cx + 38, cy + 38), fill=RED, outline=WHITE, width=5)
            d.text((cx, cy), str(k), font=F(FK, 44), fill=WHITE, anchor="mm")
    return pos

def stamp(im, txt, cx, cy, ang=-12, col=RED, size=78):
    f = F(ANT, size); tmp = ImageDraw.Draw(im); tw = tmp.textlength(txt, font=f)
    s = Image.new("RGBA", (int(tw) + 80, size + 70), (0, 0, 0, 0)); sd = ImageDraw.Draw(s)
    sd.rounded_rectangle((6, 6, s.width - 6, s.height - 6), radius=16, outline=col + (255,), width=10)
    sd.text((s.width / 2, s.height / 2), txt, font=f, fill=col + (255,), anchor="mm")
    s = s.rotate(ang, expand=True, resample=Image.BICUBIC); im.paste(s, (int(cx - s.width / 2), int(cy - s.height / 2)), s)

# ---------- slide ----------
def s_cover(sl, c, rnd, i, n):
    im = bg(rnd); d = ImageDraw.Draw(im)
    d.text((W / 2, 175), sl.get("kicker", ""), font=F(FK, 40), fill=YEL, anchor="ma")
    ft, lt = fit(d, sl["title"], ANT, 150, W - 120, 520, 1.04)
    y = hl_block(d, 0, 235, lt, ft, sl.get("hl", ""), lh=1.04) + 45
    fs, ls = fit(d, sl.get("sub", ""), FB, 44, W - 180, 120, 1.2); y = block(d, 0, y, ls, fs, (235, 225, 240), 1.2, center=True) + 30
    phone(im, (190, y, 890, 1560), sl["chat"], [[len(sl["chat"]["msgs"]) - 1, ""]])
    stamp(im, sl.get("stamp", "JANGAN KLIK"), 700, 1505, -10, YEL, 70)
    header(im, c, i, n); return im

def s_scam(sl, c, rnd, i, n):
    im = bg(rnd); d = ImageDraw.Draw(im)
    d.rounded_rectangle((60, 158, 60 + d.textlength(sl.get("no", ""), font=F(FK, 34)) + 40, 206), radius=12, fill=YEL)
    d.text((80, 182), sl.get("no", ""), font=F(FK, 34), fill=INK, anchor="lm")
    ft, lt = fit(d, sl["title"], ARC, 62, W - 120, 150, 1.08); y = block(d, 60, 222, lt, ft, WHITE, 1.08) + 18
    py1 = y + 640
    phone(im, (150, y, 930, py1), sl["chat"], sl.get("marks"))
    d = ImageDraw.Draw(im); y = py1 + 26
    for k, (_, lab) in enumerate(sl.get("marks", []), 1):
        d.ellipse((60, y, 116, y + 56), fill=RED); d.text((88, y + 28), str(k), font=F(FK, 36), fill=WHITE, anchor="mm")
        fl, ll = fit(d, lab, FB, 40, W - 200, 96, 1.12, 30); block(d, 136, y + 28 - len(ll) * int(fl.size * 1.12) / 2, ll, fl, WHITE, 1.12)
        y += max(70, len(ll) * int(fl.size * 1.12) + 16)
    y += 10
    ff, lf = fit(d, sl["fact"], FB, 38, W - 200, 1540 - y - 140, 1.2, 28)
    hh = 70 + len(lf) * int(ff.size * 1.2)
    d.rounded_rectangle((60, y, W - 60, y + hh), radius=26, fill=(14, 60, 40), outline=GREEN, width=4)
    d.text((94, y + 20), "FAKTANYA", font=F(FK, 30), fill=(120, 240, 170))
    block(d, 94, y + 58, lf, ff, WHITE, 1.2)
    source(d, 64, y + hh + 14, sl.get("source"))
    header(im, c, i, n); return im

def s_quiz(sl, c, rnd, i, n):
    im = bg(rnd, (40, 30, 110)); d = ImageDraw.Draw(im)
    d.text((W / 2, 170), "TEBAK DULU", font=F(FK, 44), fill=YEL, anchor="ma")
    ft, lt = fit(d, sl["title"], ANT, 104, W - 120, 250, 1.05); y = block(d, 0, 230, lt, ft, WHITE, 1.05, center=True) + 50
    ph = 760
    for k, key in enumerate(("a", "b")):
        x0 = 40 + k * 510; phone(im, (x0, y, x0 + 490, y + ph), sl[key])
        d = ImageDraw.Draw(im); cx = x0 + 245
        d.ellipse((cx - 62, y + ph - 40, cx + 62, y + ph + 84), fill=YEL, outline=INK, width=6)
        d.text((cx, y + ph + 22), key.upper(), font=F(ARC, 70), fill=INK, anchor="mm")
    fo, lo = fit(d, sl.get("foot", ""), FK, 44, W - 160, 130, 1.2); block(d, 0, y + ph + 110, lo, fo, WHITE, 1.2, center=True)
    header(im, c, i, n); return im

def s_checklist(sl, c, rnd, i, n):
    im = bg(rnd, (10, 70, 50)); d = ImageDraw.Draw(im)
    if sl.get("kicker"):
        fk = F(FK, 36); kw = d.textlength(sl["kicker"], font=fk)
        d.rounded_rectangle((60, 158, 60 + kw + 40, 210), radius=14, fill=YEL); d.text((80, 184), sl["kicker"], font=fk, fill=INK, anchor="lm")
    ft, lt = fit(d, sl["title"], ARC, 84, W - 120, 200, 1.08); y = block(d, 60, 236, lt, ft, WHITE, 1.08) + 30
    tot = sum(max(130, 60 + len(fit(d, it, FB, 46, W - 260, 170, 1.18, 30)[1]) * int(fit(d, it, FB, 46, W - 260, 170, 1.18, 30)[0].size * 1.18)) + 26 for it in sl["items"])
    y += max(0, (1520 - y - tot - 60) // 2)
    for it in sl["items"]:
        fi, li = fit(d, it, FB, 46, W - 260, 170, 1.18, 30); hh = max(130, 60 + len(li) * int(fi.size * 1.18))
        d.rounded_rectangle((60, y, W - 60, y + hh), radius=24, fill=(255, 255, 255))
        d.ellipse((86, y + hh / 2 - 34, 154, y + hh / 2 + 34), fill=GREEN)
        d.line((104, y + hh / 2, 116, y + hh / 2 + 14, 138, y + hh / 2 - 14), fill=WHITE, width=9, joint="curve")
        block(d, 184, y + hh / 2 - len(li) * int(fi.size * 1.18) / 2, li, fi, INK, 1.18)
        y += hh + 26
    source(d, 64, y + 6, sl.get("source"))
    header(im, c, i, n); return im

def s_steps(sl, c, rnd, i, n):
    im = bg(rnd); d = ImageDraw.Draw(im)
    ft, lt = fit(d, sl["title"], ANT, 112, W - 120, 260, 1.05); y = hl_block(d, 0, 165, lt, ft, sl.get("hl", ""), hc=YEL, lh=1.05) + 30
    items = sl["items"]
    def _m(body): return fit(d, body, FM, 42, W - 290, 160, 1.18, 26)
    tot = sum(84 + len(_m(b)[1]) * int(_m(b)[0].size * 1.18) + 30 for _, b in items)
    y += max(0, (1520 - y - tot - 60) // 2)
    for k, (t, body) in enumerate(items, 1):
        fb, lb = _m(body)
        hh = 84 + len(lb) * int(fb.size * 1.18)
        d.rounded_rectangle((170, y, W - 60, y + hh), radius=22, fill=(255, 255, 255, 255))
        d.text((200, y + 18), t, font=F(FK, 46), fill=RED)
        block(d, 200, y + 74, lb, fb, INK, 1.18)
        d.ellipse((66, y + hh / 2 - 44, 154, y + hh / 2 + 44), fill=RED, outline=WHITE, width=6)
        d.text((110, y + hh / 2), str(k), font=F(ARC, 50), fill=WHITE, anchor="mm")
        if k < len(items): d.line((110, y + hh / 2 + 46, 110, y + hh + 30 + 30), fill=RED, width=8)
        y += hh + 30
    source(d, 64, y + 6, sl.get("source"))
    header(im, c, i, n); return im

def s_closing(sl, c, rnd, i, n):
    im = bg(rnd, (40, 30, 110)); d = ImageDraw.Draw(im)
    d.text((W / 2, 170), "GILIRANMU", font=F(FK, 44), fill=YEL, anchor="ma")
    ft, lt = fit(d, sl["title"], ANT, 120, W - 140, 400, 1.06); y = block(d, 0, 240, lt, ft, WHITE, 1.06, center=True) + 40
    cols = (GREEN, (220, 130, 20), RED)
    for k, o in enumerate(sl["options"]):
        col = cols[k % 3]; lab, txt = o[0], o[2:]
        d.rounded_rectangle((80, y, W - 80, y + 140), radius=30, fill=WHITE)
        d.rounded_rectangle((80, y, 220, y + 140), radius=30, fill=col); d.rectangle((180, y, 220, y + 140), fill=col)
        d.text((150, y + 70), lab, font=F(ARC, 76), fill=WHITE, anchor="mm")
        fo, lo = fit(d, txt, FB, 44, W - 340, 120, 1.15); block(d, 250, y + 70 - len(lo) * int(fo.size * 1.15) / 2, lo, fo, INK, 1.15)
        y += 170
    fc, lc = fit(d, sl.get("cta", ""), FK, 44, W - 180, 260, 1.25)
    d.rounded_rectangle((70, y + 30, W - 70, y + 70 + len(lc) * int(fc.size * 1.25)), radius=26, fill=YEL)
    block(d, 0, y + 50, lc, fc, INK, 1.25, center=True)
    header(im, c, i, n); return im

TYPES = {"cover": s_cover, "scam": s_scam, "quiz": s_quiz, "checklist": s_checklist, "steps": s_steps, "closing": s_closing}

def main(cp, out):
    global GLOW
    c = json.load(open(cp)); rnd = random.Random(c.get("seed", 1)); os.makedirs(out, exist_ok=True)
    if c.get("glow"): GLOW = tuple(c["glow"])
    n = len(c["slides"]); ims = []
    for i, s in enumerate(c["slides"], 1):
        im = TYPES[s["type"]](s, c, rnd, i, n).convert("RGB"); im.save(os.path.join(out, f"slide_{i}.jpg"), quality=92); ims.append(im)
    tw = 270; th = int(tw * H / W); cols = 4; rows = math.ceil(n / cols)
    pv = Image.new("RGB", (cols * tw, rows * th), BG)
    for k, im in enumerate(ims): pv.paste(im.resize((tw, th)), ((k % cols) * tw, (k // cols) * th))
    pv.save(os.path.join(out, "preview.jpg"), quality=88); print("ok", n, "->", out)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
