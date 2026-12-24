"""Gaya UANG KERTAS (baru, 24 Des 2026): latar meja kasir hijau tua bermotif guilloche, "lembar uang" fiktif
(bukan tiruan rupiah: tanpa gambar pahlawan, tanpa tulisan Bank Indonesia, nominal diganti tulisan kata kunci, ada
cap "CONTOH") untuk slide pertanyaan, dan SLIP TELLER (kertas struk bergerigi + stempel BENAR/SALAH) untuk jawaban.
Sampul: lembar uang robek dua dengan judul besar. Cocok: uang, keuangan rumah tangga, "Benar atau Salah?".
Tidak menulis "geser" di slide mana pun (aman dijadikan video slideshow).

Pemakaian: python3 tools/uang.py konten.json carousel/YYYY-MM-DD-slug   (butuh playwright)
konten.json: {"seed": 24, "series": "BENAR ATAU SALAH? #3", "slides": [
 {"type":"cover","kicker","title" (<b>..</b> = kuning),"sub"},
 {"type":"ask","no":"1","claim","hint","size":120},
 {"type":"answer","verdict":"SALAH|BENAR|BENAR, TAPI","title","points":[...],"note","source","color" (opsional, mis. "#1d4ed8" untuk slide cara/info)},
 {"type":"closing","title","options":["A. ...",...],"cta"}]}
Area aman TikTok: isi utama y 150-1560. Wajib cek preview.jpg / tiap slide dengan Read.
"""
import base64, io, json, math, os, random, sys
from playwright.sync_api import sync_playwright
from PIL import Image
G = "/usr/share/fonts/truetype/google-fonts/"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
cfg = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
R = random.Random(cfg.get("seed", 1))
b64 = lambda p: base64.b64encode(open(p, "rb").read()).decode()
_l = io.BytesIO(); Image.open(os.path.join(ROOT, "brand/logo_resmi.jpg")).crop((130, 290, 960, 530)).save(_l, "JPEG", quality=95)
LOGO = "data:image/jpeg;base64," + base64.b64encode(_l.getvalue()).decode()
FONTS = "".join(f"@font-face{{font-family:{n};src:url(data:font/ttf;base64,{b64(G+p)});font-weight:{w}}}" for n, p, w in
  [("Anton", "ofl/anton/Anton-Regular.ttf", 400), ("Pop", "Poppins-Bold.ttf", 700), ("Pop", "Poppins-Medium.ttf", 500),
   ("Arc", "ofl/archivoblack/ArchivoBlack-Regular.ttf", 400)])
MONO = "'DejaVu Sans Mono',monospace"
CSS = FONTS + f"""
*{{box-sizing:border-box;margin:0;padding:0}}body{{width:1080px;height:1920px;overflow:hidden;font-family:Pop;font-weight:500;position:relative;color:#10261b}}
h1,h2{{font-family:Anton;font-weight:400;line-height:1.1;text-transform:uppercase}}
body.meja{{background:radial-gradient(circle at 50% 35%,#1f5a43,#0b2a1f 70%,#06170f)}}
.logo{{position:absolute;left:60px;top:64px;width:250px;border-radius:14px;box-shadow:0 6px 18px #0006}}
.pg{{position:absolute;right:60px;top:78px;font-family:Anton;font-size:44px;color:#f5ee1b}}
.ser{{position:absolute;left:340px;top:82px;font-weight:700;font-size:30px;padding:8px 24px;border-radius:40px;background:#f5ee1b;color:#0b2a1f}}
.stamp{{display:inline-block;font-family:Anton;border:10px solid;border-radius:18px;padding:4px 36px 8px;transform:rotate(-6deg);line-height:1.15;mix-blend-mode:multiply}}
.src{{font-size:27px;line-height:1.35;color:#4b5b52;margin-top:30px;font-family:{MONO}}}
b{{color:#f5ee1b;font-weight:inherit}}
"""


def guilloche(cx, cy, r, col, n=7, op=.22, w=2):
    """Pola guilloche (rosette) seperti hiasan uang/sertifikat, digambar sendiri."""
    s = ""
    for k in range(n):
        pts = []
        for j in range(361):
            t = math.radians(j)
            rr = r * (0.72 + 0.28 * math.cos(9 * t + k * 0.6))
            pts.append(f"{cx + rr * math.cos(t + k * 0.09):.1f},{cy + rr * math.sin(t + k * 0.09):.1f}")
        s += f'<polyline points="{" ".join(pts)}" fill="none" stroke="{col}" stroke-opacity="{op}" stroke-width="{w}"/>'
    return s


def waves(col, op=.10):
    s = ""
    for y in range(40, 1920, 46):
        d = f"M0 {y}" + "".join(f" Q{x + 45} {y + (18 if (x // 90) % 2 else -18)} {x + 90} {y}" for x in range(0, 1080, 90))
        s += f'<path d="{d}" fill="none" stroke="{col}" stroke-opacity="{op}" stroke-width="2"/>'
    return f'<svg style="position:absolute;inset:0" width="1080" height="1920">{s}</svg>'


def coins():
    s = ""
    for _ in range(7):
        x, y, r = R.choice([R.randint(-40, 200), R.randint(820, 1110)]), R.randint(1660, 1940), R.randint(50, 95)
        s += f'<circle cx="{x}" cy="{y}" r="{r}" fill="#c9a227" stroke="#8a6d12" stroke-width="6"/><circle cx="{x}" cy="{y}" r="{r*0.72:.0f}" fill="none" stroke="#f3d873" stroke-width="5" stroke-dasharray="6 7"/>'
    return f'<svg style="position:absolute;inset:0" width="1080" height="1920">{s}</svg>'


def serial():
    L = "ABCDEFGHJKLMNPRSTUVWXYZ"
    return R.choice(L) + R.choice(L) + R.choice(L) + " " + "".join(str(R.randint(0, 9)) for _ in range(6))


def note(inner, top, h, rot=-2, clip=""):
    """Lembar uang fiktif (krem-hijau, bingkai berhias, nomor seri, cap CONTOH)."""
    sn = serial()
    g = guilloche(150, h / 2, 120, "#1d6b4b") + guilloche(830, h / 2, 140, "#1d6b4b", 9, .16)
    return f'''<div style="position:absolute;left:55px;width:970px;top:{top}px;height:{h}px;transform:rotate({rot}deg);{clip};
background:linear-gradient(135deg,#eef3d9,#d6e7c3 45%,#c6dcc0);border-radius:22px;box-shadow:0 30px 60px #000a;overflow:hidden">
<svg style="position:absolute;inset:0" width="970" height="{h}">{g}
<rect x="18" y="18" width="934" height="{h-36}" rx="14" fill="none" stroke="#1d6b4b" stroke-width="5" stroke-dasharray="2 6"/>
<rect x="32" y="32" width="906" height="{h-64}" rx="10" fill="none" stroke="#1d6b4b" stroke-opacity=".55" stroke-width="2"/></svg>
<div style="position:absolute;left:52px;top:44px;font-family:{MONO};font-weight:700;font-size:30px;color:#a3261b;letter-spacing:3px">{sn}</div>
<div style="position:absolute;right:52px;bottom:40px;font-family:{MONO};font-weight:700;font-size:30px;color:#a3261b;letter-spacing:3px">{sn}</div>
<div style="position:absolute;right:46px;top:36px;font-family:Anton;font-size:30px;color:#1d6b4b;border:4px solid #1d6b4b;border-radius:10px;padding:0 14px;transform:rotate(4deg)">CONTOH · BUKAN UANG</div>
<div style="position:absolute;left:70px;right:70px;top:100px;bottom:90px;display:flex;flex-direction:column;justify-content:center">{inner}</div></div>'''


def head(i, n):
    return f'<img class="logo" src="{LOGO}"><div class="ser">{cfg["series"]}</div><div class="pg">{i}/{n}</div>'


def render(s, i, n):
    t = s["type"]
    if t == "cover":
        a = note('<div></div>', 780, 520, -8, "clip-path:polygon(0 0,52% 0,47% 18%,55% 34%,46% 52%,53% 70%,45% 86%,50% 100%,0 100%)")
        b = note('<div></div>', 810, 520, -3, "clip-path:polygon(56% 0,100% 0,100% 100%,54% 100%,49% 86%,57% 70%,50% 52%,59% 34%,51% 18%)")
        return waves("#9fe3b9") + coins() + head(i, n) + a + f'<div style="position:absolute;left:0;top:0;width:1080px;height:1920px;transform:translate(46px,10px)">{b}</div>' + f'''
<div style="position:absolute;left:70px;right:70px;top:235px;color:#fff"><div style="font-weight:700;font-size:44px;color:#9fe3b9">{s["kicker"]}</div>
<h1 style="font-size:168px;margin-top:10px">{s["title"]}</h1></div>
<div class="stamp" style="position:absolute;right:70px;top:1250px;color:#ff4d4d;border-color:#ff4d4d;font-size:84px;mix-blend-mode:normal;background:#0b2a1fcc">MASIH LAKU?</div>
<div style="position:absolute;left:70px;width:940px;top:1420px;font-weight:700;font-size:46px;line-height:1.35;color:#fff">{s["sub"]}</div>'''
    if t == "ask":
        btn = lambda c, l, g: f'<div style="flex:1;border:6px solid {c};border-radius:30px;text-align:center;padding:22px 0 26px;color:{c};font-family:Anton;font-size:78px;line-height:1.15;background:#06170fcc"><span style="font-family:Pop;font-weight:700;font-size:58px">{g}</span> {l}</div>'
        inner = f'<div style="font-family:Anton;font-size:52px;color:#1d6b4b">KATANYA #{s["no"]}</div><h1 style="font-size:{s.get("size",112)}px;text-transform:none;line-height:1.16;margin-top:14px;color:#10261b">“{s["claim"]}”</h1>'
        return waves("#9fe3b9") + coins() + head(i, n) + note(inner, 300, 900, -1.5) + f'''<div style="position:absolute;left:70px;right:70px;top:1270px">
<div style="display:flex;gap:36px">{btn("#7dffb0","BENAR","✓")}{btn("#ff6b6b","SALAH","✕")}</div>
<div style="margin-top:30px;text-align:center;font-weight:700;font-size:44px;line-height:1.35;color:#f5ee1b">{s["hint"]}</div></div>'''
    if t == "answer":
        v = s["verdict"]; c = s.get("color") or ("#1b8a4c" if v.startswith("BENAR") else "#c81e1e")
        pts = "".join(f'<div style="display:flex;gap:22px;margin-top:26px"><div style="flex:none;font-family:{MONO};font-weight:700;font-size:46px;color:{c}">{k+1:02d}</div><div style="font-size:46px;line-height:1.36">{p}</div></div>' for k, p in enumerate(s["points"]))
        teeth = "radial-gradient(circle at 50% 0,transparent 16px,#fffef8 17px) 0 0/40px 40px repeat-x"
        return waves("#9fe3b9") + coins() + head(i, n) + f'''<div style="position:absolute;left:70px;right:70px;top:200px;min-height:1180px;background:#fffef8;box-shadow:0 30px 60px #000a;padding:56px 60px 40px">
<div style="position:absolute;left:0;right:0;bottom:-22px;height:24px;background:{teeth}"></div>
<div style="display:flex;justify-content:space-between;font-family:{MONO};font-size:28px;color:#4b5b52;border-bottom:4px dashed #b9c3bc;padding-bottom:18px"><span>SLIP CEK FAKTA</span><span>NO. {s.get("no", i)}</span></div>
<div class="stamp" style="color:{c};font-size:{s.get("vsize",116)}px;margin-top:34px">{v}</div>
<h2 style="font-size:{s.get("tsize",86)}px;margin-top:30px;color:#10261b">{s["title"]}</h2>{pts}
<div style="margin-top:34px;background:#fff3a8;border-left:14px solid #e9c400;padding:24px 30px;font-size:42px;line-height:1.35;font-weight:700">{s["note"]}</div>
<div class="src">SUMBER: {s["source"]}</div></div>'''
    ops = "".join(f'<div style="display:flex;align-items:center;margin-top:24px;border:5px solid #f5ee1b;border-radius:28px;overflow:hidden;background:#06170fdd"><div style="width:120px;background:#f5ee1b;color:#0b2a1f;font-family:Anton;font-size:70px;text-align:center;align-self:stretch;display:flex;align-items:center;justify-content:center">{o[0]}</div><div style="flex:1;padding:26px 30px;font-size:44px;font-weight:700;line-height:1.25;color:#fff">{o[3:]}</div></div>' for o in s["options"])
    return waves("#9fe3b9") + coins() + head(i, n) + f'<div style="position:absolute;left:70px;right:70px;top:240px;color:#fff"><h1 style="font-size:{s.get("size",118)}px">{s["title"]}</h1><div style="margin-top:20px"></div>{ops}<div style="margin-top:46px;background:#f5ee1b;color:#0b2a1f;border-radius:28px;padding:32px 38px;font-size:44px;font-weight:700;line-height:1.35">{s["cta"]}</div></div>'


with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": 1920}); ims = []
    n = len(cfg["slides"])
    for i, s in enumerate(cfg["slides"], 1):
        body = render(s, i, n)
        pg.set_content(f'<meta charset="utf8"><style>{CSS}</style><body class="meja">{body}</body>'); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(250)
        im = Image.open(io.BytesIO(pg.screenshot())).convert("RGB"); im.save(f"{out}/slide_{i}.jpg", quality=92); ims.append(im)
    b.close()
c = 3; w, h = 480, 853; rows = -(-len(ims) // c); sh = Image.new("RGB", (w * c, h * rows))
for k, im in enumerate(ims): sh.paste(im.resize((w, h)), (k % c * w, k // c * h))
sh.save(f"{out}/preview.jpg", quality=85)
