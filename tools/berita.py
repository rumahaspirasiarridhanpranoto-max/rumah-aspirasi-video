"""Gaya BERITA TV / INFOGRAFIS TEBAL: layar studio biru gelap dengan sorot cahaya, pita "INFO PENTING" merah
seperti breaking news, lower-third, angka raksasa (Anton), grafik batang perbandingan, ticker bawah.
Cocok untuk seri "Info Penting Minggu Ini" (angka resmi, tenggat, jadwal layanan). Dipakai pertama 29 Nov 2026.

Pemakaian: python3 -I tools/berita.py konten.json carousel/YYYY-MM-DD-slug
konten.json:
{
  "seed": 3, "label": "INFO PENTING MINGGU INI", "ticker": "teks berjalan di bawah",
  "slides": [
    {"type": "cover", "tag": "EKONOMI WARGA", "title": "Judul hook", "big": "Rp3,61 JT", "biglabel": "...", "sub": "..."},
    {"type": "number", "tag": "...", "big": "Rp3.610.740", "label": "...", "body": "...", "source": "..."},
    {"type": "bars", "tag": "...", "title": "...", "bars": [["Medan", 4595310, "usulan"], ...], "highlight": "Binjai", "note": "...", "source": "..."},
    {"type": "steps", "tag": "...", "title": "...", "steps": [["judul","isi"], ...], "source": "..."},
    {"type": "rule", "tag": "...", "title": "...", "quote": "kutipan pasal", "pasal": "UU ... Pasal ...", "bad": "...", "good": "...", "badlabel": "SALAH KAPRAH", "goodlabel": "FAKTANYA", "source": "..."},
    {"type": "poll", "title": "...", "photo": "path foto kiriman pemilik", "names": ["A ...", "B ..."], "note": "..."},
    (closing boleh "label" untuk pita atas, default SUARA WARGA)
    {"type": "closing", "title": "...", "items": ["A ...","B ..."], "cta": "..."}
  ]
}
Area aman TikTok: konten utama y 150-1560.
Tambahan 18 Des 2026: "video": true di konten.json (pita bawah TONTON, bukan GESER) dan tipe slide
  {"type": "versus", "tag": "...", "title": "...", "cards": [["BUNGA TETAP", "isi", "good"], ["BUNGA MENGAMBANG", "isi", "bad"]], "source": "..."}
  (2-3 kartu bertumpuk; tone good=hijau, bad=merah, info=biru).
"""
import json, math, os, random, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
GF = "/usr/share/fonts/truetype/google-fonts/"; O = GF + "ofl/"
def _find(n):
    for r, _, fs in os.walk(O):
        if n in fs: return os.path.join(r, n)
    return GF + "Poppins-Bold.ttf"
ANTON = _find("Anton-Regular.ttf"); FB = _find("FiraSans-Bold.ttf"); FR = _find("FiraSans-Regular.ttf")
FK = _find("FiraSans-Black.ttf"); FM = _find("FiraSans-Medium.ttf"); POP = GF + "Poppins-Bold.ttf"
NAVY, DEEP, BLUE, LB, YEL, WHITE = (10, 20, 56), (5, 10, 30), (52, 78, 184), (83, 166, 245), (245, 238, 27), (255, 255, 255)
RED, RED2, GREEN, MUTED = (214, 30, 48), (150, 14, 30), (46, 190, 120), (160, 178, 220)

VIDEO = False  # konten.json "video": true -> pita bawah "TONTON ›" (bukan "GESER"), untuk video slideshow

def F(p, s): return ImageFont.truetype(p, s)
def wrap(d, t, f, mw):
    out, cur = [], ""
    for w in str(t).split():
        x = (cur + " " + w).strip()
        if d.textlength(x, font=f) <= mw: cur = x
        else:
            if cur: out.append(cur)
            cur = w
    return out + ([cur] if cur else [])
def fit(d, t, p, s, mw, mh, gap=1.2, mn=26):
    while s > mn:
        f = F(p, s); ls = wrap(d, t, f, mw)
        if len(ls) * s * gap <= mh and all(d.textlength(l, font=f) <= mw for l in ls): return f, ls
        s -= 2
    f = F(p, mn); return f, wrap(d, t, f, mw)
def block(d, x, y, ls, f, c, gap=1.2, center=False):
    for l in ls:
        xx = (W - d.textlength(l, font=f)) / 2 if center else x
        d.text((xx, y), l, font=f, fill=c); y += int(f.size * gap)
    return y

def studio(rnd):
    im = Image.new("RGB", (W, H), DEEP); d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / H; d.line([(0, y), (W, y)], fill=tuple(int(NAVY[i] * (1 - t) + DEEP[i] * t) for i in range(3)))
    glow = Image.new("L", (W, H), 0); g = ImageDraw.Draw(glow)
    cx = rnd.choice([200, 880]); g.ellipse((cx - 600, -500, cx + 600, 700), fill=120)
    glow = glow.filter(ImageFilter.GaussianBlur(160))
    im = Image.composite(Image.new("RGB", (W, H), BLUE), im, glow)
    d = ImageDraw.Draw(im)
    for x in range(-H, W, 90):  # garis diagonal halus studio
        d.line([(x, H), (x + H, 0)], fill=(20, 34, 84), width=1)
    n = Image.effect_noise((W, H), 26).convert("RGB")
    return Image.blend(im, n, .03)

def badge(d):
    f = F(POP, 32); s = "Rumah Aspirasi · Arridhan Pranoto"; w = d.textlength(s, font=f); x = (W - w) / 2
    d.rounded_rectangle((x - 28, 70, x + w + 28, 136), radius=33, fill=BLUE, outline=LB, width=3)
    d.text((x, 79), s, font=f, fill=WHITE)

def label_bar(d, label, i, n):
    y = 176
    f = F(FK, 36); w = d.textlength(label, font=f)
    d.polygon([(60, y), (112 + w + 50, y), (112 + w + 20, y + 66), (60, y + 66)], fill=RED)
    d.ellipse((80, y + 24, 98, y + 42), fill=WHITE)
    d.text((112, y + 12), label, font=f, fill=WHITE)
    s = f"{i}/{n}"; fs = F(FB, 32); d.text((W - 70 - d.textlength(s, font=fs), y + 16), s, font=fs, fill=MUTED)

def tagchip(d, tag, y):
    f = F(FB, 32); w = d.textlength(tag, font=f)
    d.rectangle((60, y, 60 + w + 40, y + 54), fill=YEL); d.text((80, y + 9), tag, font=f, fill=DEEP)
    return y + 80

def ticker(d, text, i, n):
    y = 1585
    d.rectangle((0, y, W, y + 64), fill=RED2); d.rectangle((0, y, 230, y + 64), fill=YEL)
    f = F(FK, 32); d.text((22, y + 13), ("TONTON ›" if VIDEO else "GESER  ›") if i < n else "SELESAI", font=f, fill=DEEP)
    f = F(FM, 30); s = text
    while d.textlength(s, font=f) > W - 270: s = s[:-2]
    d.text((250, y + 15), s, font=f, fill=WHITE)

def src(d, s, y=1500):
    if not s: return
    f = F(FR, 28); ls = wrap(d, s, f, 940); block(d, 70, y - (len(ls) - 1) * 34, ls, f, MUTED, 1.22)

def lower_third(d, y, title, maxh=360):
    ft, ls = fit(d, title, FK, 76, 900, maxh, 1.12)
    h = len(ls) * int(ft.size * 1.12) + 40
    d.rectangle((60, y, W - 60, y + h), fill=WHITE); d.rectangle((60, y, 78, y + h), fill=RED)
    block(d, 104, y + 18, ls, ft, DEEP, 1.12)
    return y + h

def s_cover(sl, c, rnd, i, n):
    im = studio(rnd); d = ImageDraw.Draw(im); badge(d); label_bar(d, c["label"], i, n)
    y = tagchip(d, sl.get("tag", ""), 290)
    fb, lb = fit(d, sl["big"], ANTON, 250, 960, 300, 1.0)
    block(d, 0, y + 30, lb, fb, YEL, 1.2, center=True); y += int(len(lb) * fb.size * 1.22) + 60
    f = F(FB, 46); block(d, 0, y, wrap(d, sl.get("biglabel", ""), f, 900), f, WHITE, 1.2, center=True); y += 110
    y = lower_third(d, y, sl["title"]) + 60
    if sl.get("sub"):
        fs, ls = fit(d, sl["sub"], FM, 46, 900, 1540 - y, 1.3); block(d, 80, y, ls, fs, WHITE, 1.3)
    ticker(d, c["ticker"], i, n); return im

def s_number(sl, c, rnd, i, n):
    im = studio(rnd); d = ImageDraw.Draw(im); badge(d); label_bar(d, c["label"], i, n)
    y = tagchip(d, sl.get("tag", ""), 290) + 40
    fb, lb = fit(d, sl["big"], ANTON, 210, 960, 260, 1.0)
    block(d, 0, y, lb, fb, YEL, 1.2, center=True); y += int(len(lb) * fb.size * 1.22) + 50
    y = lower_third(d, y, sl["label"], 260) + 60
    fs, ls = fit(d, sl.get("body", ""), FM, 50, 920, 1440 - y, 1.32); block(d, 80, y, ls, fs, WHITE, 1.32)
    src(d, sl.get("source")); ticker(d, c["ticker"], i, n); return im

def rp(v): return "Rp" + f"{v:,.0f}".replace(",", ".")

def s_bars(sl, c, rnd, i, n):
    im = studio(rnd); d = ImageDraw.Draw(im); badge(d); label_bar(d, c["label"], i, n)
    y = tagchip(d, sl.get("tag", ""), 290)
    ft, lt = fit(d, sl["title"], FK, 66, 940, 180, 1.12); y = block(d, 70, y, lt, ft, WHITE, 1.12) + 40
    mx = max(b[1] for b in sl["bars"]); mn = min(b[1] for b in sl["bars"]) * .82
    bh = 150; x0 = 70; wmax = 940
    for name, v, st in sl["bars"]:
        hl = name == sl.get("highlight")
        L = int(wmax * (v - mn) / (mx - mn) * .62 + wmax * .38)
        d.rounded_rectangle((x0, y, x0 + L, y + bh - 40), radius=12, fill=YEL if hl else (40, 62, 140))
        fn = F(FK, 48); fv = F(FB, 42)
        d.text((x0 + 22, y + 22), name, font=fn, fill=DEEP if hl else WHITE)
        s = rp(v); d.text((x0 + L - 22 - d.textlength(s, font=fv), y + 28), s, font=fv, fill=DEEP if hl else WHITE)
        fs = F(FR, 28); d.text((x0 + 4, y + bh - 36), st, font=fs, fill=MUTED)
        y += bh + 26
    if sl.get("note"):
        fs, ls = fit(d, sl["note"], FB, 44, 920, 1440 - y, 1.25); block(d, 70, y + 10, ls, fs, LB, 1.25)
    src(d, sl.get("source")); ticker(d, c["ticker"], i, n); return im

def s_steps(sl, c, rnd, i, n):
    im = studio(rnd); d = ImageDraw.Draw(im); badge(d); label_bar(d, c["label"], i, n)
    y = tagchip(d, sl.get("tag", ""), 290)
    ft, lt = fit(d, sl["title"], FK, 70, 940, 200, 1.12); y = block(d, 70, y, lt, ft, WHITE, 1.12) + 40
    k = len(sl["steps"]); room = (1450 - y) // k
    for j, (t, b) in enumerate(sl["steps"], 1):
        d.rectangle((70, y, 150, y + 80), fill=RED); fn = F(ANTON, 60)
        d.text((110 - d.textlength(str(j), font=fn) / 2, y + 2), str(j), font=fn, fill=WHITE)
        f1, l1 = fit(d, t, FK, 54, 820, 130, 1.1); yy = block(d, 180, y + 2, l1, f1, YEL, 1.1)
        f2, l2 = fit(d, b, FM, 46, 820, room - (yy - y) - 30, 1.28); yy = block(d, 180, yy + 6, l2, f2, WHITE, 1.28)
        if j < k: d.line([(110, y + 90), (110, yy + 20)], fill=RED, width=4)
        y = max(yy, y + 100) + 50
    src(d, sl.get("source")); ticker(d, c["ticker"], i, n); return im

def s_rule(sl, c, rnd, i, n):
    im = studio(rnd); d = ImageDraw.Draw(im); badge(d); label_bar(d, c["label"], i, n)
    y = tagchip(d, sl.get("tag", ""), 290)
    ft, lt = fit(d, sl["title"], FK, 70, 940, 200, 1.12); y = block(d, 70, y, lt, ft, WHITE, 1.12) + 30
    fq, lq = fit(d, "“" + sl["quote"] + "”", ANTON, 84, 860, 330, 1.12)
    h = int(len(lq) * fq.size * 1.25) + 110
    d.rectangle((60, y, W - 60, y + h), fill=YEL)
    yy = block(d, 100, y + 24, lq, fq, DEEP, 1.25); fp = F(FB, 34); d.text((100, yy + 14), sl.get("pasal", ""), font=fp, fill=RED2)
    y += h + 50
    for lab, txt, col in [(sl.get("badlabel", "JANGAN"), sl.get("bad"), RED), (sl.get("goodlabel", "LEBIH BAIK"), sl.get("good"), GREEN)]:
        if not txt: continue
        fl = F(FK, 34); d.rectangle((70, y, 70 + d.textlength(lab, font=fl) + 36, y + 52), fill=col)
        d.text((88, y + 7), lab, font=fl, fill=WHITE); y += 66
        fx, lx = fit(d, txt, FM, 48, 920, 240, 1.26); y = block(d, 70, y, lx, fx, WHITE, 1.26) + 30
    src(d, sl.get("source")); ticker(d, c["ticker"], i, n); return im

def s_versus(sl, c, rnd, i, n):
    """Dua kartu berdampingan (atas-bawah): sl["cards"] = [[judul, isi, "good|bad|info"], ...] (2-3 kartu)."""
    im = studio(rnd); d = ImageDraw.Draw(im); badge(d); label_bar(d, c["label"], i, n)
    y = tagchip(d, sl.get("tag", ""), 290)
    ft, lt = fit(d, sl["title"], FK, 70, 940, 200, 1.12); y = block(d, 70, y, lt, ft, WHITE, 1.12) + 40
    k = len(sl["cards"]); room = (1460 - y) // k - 30
    cols = {"good": GREEN, "bad": RED, "info": BLUE}
    for t, b, tone in sl["cards"]:
        col = cols.get(tone, BLUE)
        d.rounded_rectangle((60, y, W - 60, y + room), radius=22, fill=(16, 28, 74), outline=col, width=5)
        fl = F(FK, 46); w = d.textlength(t, font=fl)
        d.rounded_rectangle((60, y, 60 + w + 60, y + 78), radius=22, fill=col); d.text((90, y + 12), t, font=fl, fill=WHITE)
        fb, lb = fit(d, b, FM, 48, 880, room - 120, 1.28); block(d, 100, y + 104, lb, fb, WHITE, 1.28)
        y += room + 30
    src(d, sl.get("source")); ticker(d, c["ticker"], i, n); return im

def s_closing(sl, c, rnd, i, n):
    im = studio(rnd); d = ImageDraw.Draw(im); badge(d); label_bar(d, sl.get("label", "SUARA WARGA"), i, n)
    y = lower_third(d, 300, sl["title"], 420) + 60
    for it in sl.get("items", []):
        fi, li = fit(d, it, FB, 50, 820, 140, 1.2); h = len(li) * int(fi.size * 1.2) + 40
        d.rounded_rectangle((70, y, W - 70, y + h), radius=18, outline=LB, width=4, fill=(18, 32, 82))
        block(d, 110, y + 20, li, fi, WHITE, 1.2); y += h + 26
    if sl.get("cta"):
        y += 20; fc, lc = fit(d, sl["cta"], FK, 52, 900, 220, 1.2); h = len(lc) * int(fc.size * 1.2) + 40
        d.rectangle((60, y, W - 60, y + h), fill=YEL); block(d, 0, y + 20, lc, fc, DEEP, 1.2, center=True)
    ticker(d, c["ticker"], i, n); return im

def s_poll(sl, c, rnd, i, n):
    """Polling A/B dengan foto kiriman pemilik (sl["photo"]: path; kiri = A, kanan = B)."""
    im = studio(rnd); d = ImageDraw.Draw(im); badge(d); label_bar(d, sl.get("label", "GILIRANMU"), i, n)
    y = lower_third(d, 290, sl["title"], 200) + 30
    ph = Image.open(sl["photo"]).convert("RGB"); ph_h = 1330 - y; ph_w = int(ph.width * ph_h / ph.height)
    ph = ph.resize((ph_w, ph_h), Image.LANCZOS); x = (W - ph_w) // 2
    card = Image.new("RGB", (ph_w + 24, ph_h + 24), WHITE); im.paste(card, (x - 12, y - 12)); im.paste(ph, (x, y))
    d = ImageDraw.Draw(im)
    for k, (lab, col) in enumerate((("A", BLUE), ("B", RED))):
        cx = x + (ph_w * (0.27 if k == 0 else 0.73)); cy = y + ph_h - 70
        d.ellipse((cx - 62, cy - 62, cx + 62, cy + 62), fill=col, outline=WHITE, width=6)
        d.text((cx, cy), lab, font=F(ANTON, 80), fill=WHITE, anchor="mm")
    y += ph_h + 30
    for k, nm in enumerate(sl["names"]):
        col = BLUE if k == 0 else RED; xx = 60 if k == 0 else W / 2 + 10; ww = W / 2 - 70
        d.rectangle((xx, y, xx + ww, y + 100), fill=col)
        fn, ln = fit(d, nm, FK, 40, ww - 30, 90, 1.1); block(d, xx + 18, y + 50 - len(ln) * int(fn.size * 1.1) / 2, ln, fn, WHITE, 1.1)
    y += 125
    fd, ld = fit(d, sl.get("note", ""), FM, 30, 940, 1570 - y, 1.25); block(d, 70, y, ld, fd, WHITE, 1.25)
    ticker(d, c["ticker"], i, n); return im

TYPES = {"versus": s_versus, "cover": s_cover, "number": s_number, "bars": s_bars, "steps": s_steps, "rule": s_rule, "closing": s_closing, "poll": s_poll}

def main(cp, out):
    global VIDEO
    c = json.load(open(cp)); rnd = random.Random(c.get("seed", 1)); os.makedirs(out, exist_ok=True)
    VIDEO = bool(c.get("video"))
    n = len(c["slides"]); ims = []
    for i, s in enumerate(c["slides"], 1):
        im = TYPES[s["type"]](s, c, rnd, i, n); im.save(os.path.join(out, f"slide_{i}.jpg"), quality=92); ims.append(im)
    tw = 270; th = int(tw * H / W); cols = 4; rows = math.ceil(n / cols)
    pv = Image.new("RGB", (cols * tw, rows * th))
    for k, im in enumerate(ims): pv.paste(im.resize((tw, th)), ((k % cols) * tw, (k // cols) * th))
    pv.save(os.path.join(out, "preview.jpg"), quality=88); print("ok", n, "->", out)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
