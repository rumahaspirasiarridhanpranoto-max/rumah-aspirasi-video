"""Gaya ETALASE EMAS (baru, 25 Des 2026): latar beludru hitam etalase toko emas dengan pola belah ketupat halus dan
sorot lampu, teks judul berlapis gradasi EMAS (foil), batangan emas FIKTIF digambar sendiri (SVG; tanpa logo/merek,
tanpa tulisan Antam/UBS, cap "CONTOH"), LABEL HARGA bertali (hang tag) untuk angka, dan NOTA toko krem bergaris
untuk slide penjelasan. Cocok: emas, perhiasan, tabungan, harga barang, Dunia ke Dapur, keuangan rumah tangga.
Tidak menulis "geser" di slide mana pun (aman dijadikan video slideshow).

Pemakaian: python3 -I tools/emas.py konten.json carousel/YYYY-MM-DD-slug   (butuh playwright)
konten.json: {"seed": 25, "series": "DUNIA KE DAPUR #4", "slides": [
 {"type":"cover","kicker","title" (<b>..</b> = emas),"sub","stamp"},
 {"type":"tags","label","title","tags":[["JUAL","Rp2,44–2,49 jt","per gram"],["BELI KEMBALI","Rp2,16–2,19 jt","per gram"]],
    "note","source"},                                    # 1–2 label harga bertali
 {"type":"quiz","label","title","options":["A. ...",...],"hint"},
 {"type":"nota","label","no","title","points":[...],"big" (opsional angka besar),"note","source","tsize"},
 {"type":"tips","label","title","items":[["ikon","judul","isi"],...],"source"},
 {"type":"closing","title","options":["A. ...",...],"cta"}]}
Area aman TikTok: isi utama y 150-1560. Wajib cek preview.jpg / tiap slide dengan Read.
"""
import base64, io, json, os, random, sys
from playwright.sync_api import sync_playwright
from PIL import Image
G = "/usr/share/fonts/truetype/google-fonts/"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
cfg = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
R = random.Random(cfg.get("seed", 1))
b64 = lambda p: base64.b64encode(open(p, "rb").read()).decode()
_l = io.BytesIO(); Image.open(os.path.join(ROOT, "brand/logo_resmi.jpg")).crop((130, 290, 960, 530)).save(_l, "JPEG", quality=95)
LOGO = "data:image/jpeg;base64," + base64.b64encode(_l.getvalue()).decode()
PF = os.path.join(ROOT, "tools/fonts/PlayfairDisplay-VF.ttf")
FONTS = "".join(f"@font-face{{font-family:{n};src:url(data:font/ttf;base64,{b64(p)});font-weight:{w}}}" for n, p, w in
  [("Anton", G + "ofl/anton/Anton-Regular.ttf", 400), ("Pop", G + "Poppins-Bold.ttf", 700), ("Pop", G + "Poppins-Medium.ttf", 500),
   ("Play", PF, 800)])
MONO = "'DejaVu Sans Mono',monospace"
GOLD = "linear-gradient(180deg,#fff6c9 0%,#f3d26b 30%,#c9971f 55%,#f7dc7a 75%,#a8761a 100%)"
CSS = FONTS + f"""
*{{box-sizing:border-box;margin:0;padding:0}}body{{width:1080px;height:1920px;overflow:hidden;font-family:Pop;font-weight:500;position:relative;color:#fff;
background:radial-gradient(ellipse at 50% 18%,#3a2a12 0%,#17110a 38%,#070605 75%)}}
h1,h2{{font-family:Anton;font-weight:400;line-height:1.08;text-transform:uppercase}}
.gold{{background:{GOLD};-webkit-background-clip:text;background-clip:text;color:transparent;filter:drop-shadow(0 4px 0 #3b2606)}}
b{{font-weight:inherit;background:{GOLD};-webkit-background-clip:text;background-clip:text;color:transparent}}
.logo{{position:absolute;left:60px;top:64px;width:250px;border-radius:14px;box-shadow:0 6px 18px #000a}}
.pg{{position:absolute;right:60px;top:78px;font-family:Anton;font-size:44px;color:#f3d26b}}
.ser{{position:absolute;left:340px;top:82px;font-weight:700;font-size:30px;padding:8px 24px;border-radius:40px;background:{GOLD};color:#2a1b05}}
.lab{{display:inline-block;font-weight:700;font-size:34px;letter-spacing:3px;color:#f3d26b;border:3px solid #f3d26b;border-radius:40px;padding:6px 26px}}
.src{{font-size:27px;line-height:1.35;color:#7a6a55;margin-top:26px;font-family:{MONO}}}
"""


def velvet():
    s = "".join(f'<path d="M{x} 0 L{x+1920} 1920 M{x} 0 L{x-1920} 1920" stroke="#f3d26b" stroke-opacity=".035" stroke-width="2"/>' for x in range(-1920, 3000, 70))
    spark = "".join(f'<circle cx="{R.randint(0,1080)}" cy="{R.randint(0,1920)}" r="{R.choice([2,3,4])}" fill="#fff3c4" fill-opacity="{R.uniform(.15,.5):.2f}"/>' for _ in range(40))
    return f'<svg style="position:absolute;inset:0" width="1080" height="1920">{s}{spark}</svg>'


def bar(x, y, w, rot=0, label="CONTOH"):
    """Batangan emas fiktif (trapesium 3D), tanpa merek."""
    h = w * 0.42; t = w * 0.12
    return f'''<svg style="position:absolute;left:{x}px;top:{y}px;transform:rotate({rot}deg);overflow:visible" width="{w}" height="{h+t}">
<defs><linearGradient id="g{x}{y}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff2b0"/><stop offset=".35" stop-color="#e9b93a"/>
<stop offset=".6" stop-color="#b9851c"/><stop offset="1" stop-color="#f0cf6a"/></linearGradient></defs>
<polygon points="{t},0 {w-t},0 {w},{h} 0,{h}" fill="url(#g{x}{y})" stroke="#7a5410" stroke-width="3"/>
<polygon points="{t*1.6},{h*0.16} {w-t*1.6},{h*0.16} {w-t*0.9},{h*0.84} {t*0.9},{h*0.84}" fill="none" stroke="#8a6214" stroke-opacity=".6" stroke-width="3"/>
<polygon points="0,{h} {w},{h} {w-t*0.3},{h+t} {t*0.3},{h+t}" fill="#8a5f12"/>
<text x="{w/2}" y="{h*0.62}" text-anchor="middle" font-family="Anton" font-size="{w*0.12:.0f}" fill="#7a5410" fill-opacity=".75" letter-spacing="4">{label}</text></svg>'''


def tag(x, y, rot, top, price, sub, w=430):
    return f'''<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;transform:rotate({rot}deg);transform-origin:50% -120px">
<svg style="position:absolute;left:{w/2-3}px;top:-130px" width="6" height="140"><line x1="3" y1="0" x2="3" y2="140" stroke="#e9d9a8" stroke-width="4"/></svg>
<div style="background:linear-gradient(160deg,#fffaf0,#f1e6cc);border-radius:26px 26px 22px 22px;clip-path:polygon(20% 0,80% 0,100% 12%,100% 100%,0 100%,0 12%);
padding:70px 30px 34px;text-align:center;color:#2a1b05;box-shadow:0 20px 40px #000c">
<div style="width:34px;height:34px;border-radius:50%;background:#17110a;margin:-44px auto 18px"></div>
<div style="font-weight:700;font-size:34px;letter-spacing:3px;color:#8a6214">{top}</div>
<div style="font-family:Anton;font-size:66px;line-height:1.1;margin-top:8px;white-space:nowrap">{price}</div>
<div style="font-size:32px;margin-top:6px;color:#5b4a2e">{sub}</div></div></div>'''


def head(i, n):
    return f'<img class="logo" src="{LOGO}"><div class="ser">{cfg["series"]}</div><div class="pg">{i}/{n}</div>'


def glow():
    return '<div style="position:absolute;left:140px;top:-200px;width:800px;height:900px;background:radial-gradient(ellipse,#ffe9a033,transparent 65%)"></div>'


def nota(inner, top=220, minh=1200):
    lines = "repeating-linear-gradient(180deg,transparent 0 63px,#d9cba6 63px 65px)"
    return f'''<div style="position:absolute;left:66px;right:66px;top:{top}px;min-height:{minh}px;background:{lines},linear-gradient(#fffaf0,#f6ecd2);
color:#2a1b05;padding:50px 58px 44px;border-radius:8px;box-shadow:0 30px 60px #000c;border-top:16px solid #c9971f">{inner}</div>'''


def render(s, i, n):
    t = s["type"]; base = velvet() + glow() + head(i, n)
    if t == "cover":
        bars = bar(90, 1080, 430, -8) + bar(560, 1050, 430, 6) + bar(320, 1200, 470, -1)
        return base + f'''<div style="position:absolute;left:70px;right:70px;top:250px">
<div style="font-weight:700;font-size:44px;color:#f3d26b">{s["kicker"]}</div>
<h1 class="gold" style="font-size:{s.get("size",172)}px;margin-top:14px">{s["title"]}</h1></div>{bars}
<div style="position:absolute;right:60px;top:900px;font-family:Anton;font-size:70px;color:#ff5a4d;border:9px solid #ff5a4d;border-radius:16px;padding:0 28px 6px;transform:rotate(7deg);background:#070605cc">{s.get("stamp","")}</div>
<div style="position:absolute;left:70px;width:940px;top:1450px;font-weight:700;font-size:46px;line-height:1.35">{s["sub"]}</div>'''
    if t == "tags":
        tg = s["tags"]; html = ""
        if len(tg) == 1: html = tag(305, 760, -3, *tg[0], w=470)
        else: html = tag(80, 760, -4, *tg[0]) + tag(570, 800, 4, *tg[1])
        return base + f'''<div style="position:absolute;left:70px;right:70px;top:230px"><div class="lab">{s["label"]}</div>
<h1 class="gold" style="font-size:{s.get("tsize",104)}px;margin-top:22px">{s["title"]}</h1></div>
<svg style="position:absolute;left:0;top:600px" width="1080" height="40"><line x1="40" y1="20" x2="1040" y2="20" stroke="#c9971f" stroke-width="8"/></svg>{html}
<div style="position:absolute;left:70px;right:70px;top:1250px;font-size:44px;line-height:1.38;font-weight:700">{s["note"]}
<div class="src" style="color:#b8a684">SUMBER: {s["source"]}</div></div>'''
    if t == "quiz":
        ops = "".join(f'<div style="display:flex;align-items:center;margin-top:26px;border:5px solid #c9971f;border-radius:28px;overflow:hidden;background:#0b0907dd"><div style="width:120px;align-self:stretch;display:flex;align-items:center;justify-content:center;background:{GOLD};color:#2a1b05;font-family:Anton;font-size:70px">{o[0]}</div><div style="flex:1;padding:28px 32px;font-size:48px;font-weight:700;line-height:1.25">{o[3:]}</div></div>' for o in s["options"])
        return base + bar(640, 1500, 320, 10) + f'''<div style="position:absolute;left:70px;right:70px;top:240px"><div class="lab">{s["label"]}</div>
<h1 style="font-size:{s.get("tsize",100)}px;margin-top:24px;text-transform:none;line-height:1.15">{s["title"]}</h1>{ops}
<div style="margin-top:40px;font-weight:700;font-size:44px;color:#f3d26b;line-height:1.35">{s.get("hint","")}</div></div>'''
    if t == "nota":
        pts = "".join(f'<div style="display:flex;gap:22px;margin-top:24px"><div style="flex:none;font-family:{MONO};font-weight:700;font-size:44px;color:#a8761a">{k+1:02d}</div><div style="font-size:48px;line-height:1.38">{p}</div></div>' for k, p in enumerate(s["points"]))
        big = f'<div style="font-family:Anton;font-size:{s.get("bsize",150)}px;line-height:1.05;color:#b3261e;margin-top:18px">{s["big"]}</div>' if s.get("big") else ""
        note = f'<div style="margin-top:32px;background:#fff1b3;border-left:14px solid #c9971f;padding:24px 30px;font-size:42px;line-height:1.36;font-weight:700">{s["note"]}</div>' if s.get("note") else ""
        inner = f'''<div style="display:flex;justify-content:space-between;font-family:{MONO};font-size:28px;color:#7a6a55;border-bottom:4px dashed #c9b88e;padding-bottom:16px"><span>NOTA · {s["label"]}</span><span>NO. {s.get("no", i)}</span></div>
<h2 style="font-size:{s.get("tsize",86)}px;margin-top:28px">{s["title"]}</h2>{big}{pts}{note}<div class="src">SUMBER: {s["source"]}</div>'''
        return base + nota(inner)
    if t == "tips":
        it = "".join(f'<div style="display:flex;gap:28px;align-items:flex-start;margin-top:30px;background:#140f09ee;border:3px solid #6b5220;border-radius:28px;padding:26px 30px"><div style="flex:none;width:96px;height:96px;border-radius:50%;background:{GOLD};display:flex;align-items:center;justify-content:center;font-size:52px">{a}</div><div><div style="font-family:Anton;font-size:54px;line-height:1.1;color:#f3d26b">{b}</div><div style="font-size:39px;line-height:1.36;margin-top:6px">{c}</div></div></div>' for a, b, c in s["items"])
        src = f'<div class="src" style="color:#b8a684">SUMBER: {s["source"]}</div>' if s.get("source") else ""
        return base + f'''<div style="position:absolute;left:66px;right:66px;top:220px"><div class="lab">{s["label"]}</div>
<h1 class="gold" style="font-size:{s.get("tsize",96)}px;margin-top:20px">{s["title"]}</h1>{it}{src}</div>'''
    ops = "".join(f'<div style="display:flex;align-items:center;margin-top:24px;border:5px solid #c9971f;border-radius:28px;overflow:hidden;background:#0b0907dd"><div style="width:120px;align-self:stretch;display:flex;align-items:center;justify-content:center;background:{GOLD};color:#2a1b05;font-family:Anton;font-size:70px">{o[0]}</div><div style="flex:1;padding:26px 30px;font-size:44px;font-weight:700;line-height:1.25">{o[3:]}</div></div>' for o in s["options"])
    return base + f'''<div style="position:absolute;left:70px;right:70px;top:240px"><h1 class="gold" style="font-size:{s.get("size",112)}px">{s["title"]}</h1>{ops}
<div style="margin-top:44px;background:{GOLD};color:#2a1b05;border-radius:28px;padding:32px 38px;font-size:44px;font-weight:700;line-height:1.35">{s["cta"]}</div></div>'''


with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": 1920}); ims = []
    n = len(cfg["slides"])
    for i, s in enumerate(cfg["slides"], 1):
        pg.set_content(f'<meta charset="utf8"><style>{CSS}</style><body>{render(s, i, n)}</body>'); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(250)
        im = Image.open(io.BytesIO(pg.screenshot())).convert("RGB"); im.save(f"{out}/slide_{i}.jpg", quality=92); ims.append(im)
    b.close()
c = 3; w, h = 480, 853; rows = -(-len(ims) // c); sh = Image.new("RGB", (w * c, h * rows))
for k, im in enumerate(ims): sh.paste(im.resize((w, h)), (k % c * w, k // c * h))
sh.save(f"{out}/preview.jpg", quality=85)
