"""Gaya KLINIK (baru, 10 Des 2026): selang-seling layar MONITOR PASIEN (gelap, garis detak jantung menyala) untuk
slide pertanyaan dan PAPAN KLIP/lembar resep di latar hijau mint untuk slide jawaban; sampul bergelang pasien raksasa.
Semua ilustrasi digambar sendiri (SVG), tanpa logo instansi. Cocok: kesehatan, BPJS, "Benar atau Salah?".

Pemakaian: python3 tools/klinik.py konten.json carousel/YYYY-MM-DD-slug   (butuh playwright)
konten.json: {"seed": 10, "series": "...", "slides": [
 {"type":"cover","kicker","title" (boleh <b>..</b> = disorot),"sub","band":[[label,isi],...],"stamp"},
 {"type":"ask","no":"1","claim","hint"},
 {"type":"answer","verdict":"SALAH","title","points":[...],"note","source","tone":"red|amber"},
 {"type":"info","label","title","items":[[ikon,judul,isi],...],"source"},
 {"type":"closing","title","options":[...],"cta"}]}
Area aman TikTok: isi utama y 150-1560. Wajib cek preview.jpg dengan Read.
"""
import base64, json, os, random, sys
from playwright.sync_api import sync_playwright
from PIL import Image
import io
G = "/usr/share/fonts/truetype/google-fonts/"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
cfg = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
R = random.Random(cfg.get("seed", 1))
b64 = lambda p: base64.b64encode(open(p, "rb").read()).decode()
_l = io.BytesIO(); Image.open(os.path.join(ROOT, "brand/logo_resmi.jpg")).crop((130, 290, 960, 530)).save(_l, "JPEG", quality=95)
LOGO = "data:image/jpeg;base64," + base64.b64encode(_l.getvalue()).decode()
FONTS = "".join(f"@font-face{{font-family:{n};src:url(data:font/ttf;base64,{b64(G+p)});font-weight:{w}}}" for n, p, w in
  [("Anton", "ofl/anton/Anton-Regular.ttf", 400), ("Pop", "Poppins-Bold.ttf", 700), ("Pop", "Poppins-Medium.ttf", 500), ("Arc", "ofl/archivoblack/ArchivoBlack-Regular.ttf", 400)])
CSS = FONTS + """
*{box-sizing:border-box;margin:0;padding:0}body{width:1080px;height:1920px;overflow:hidden;font-family:Pop;font-weight:500;position:relative;color:#0c2f33}
h1,h2{font-family:Anton;font-weight:400;line-height:1.12;text-transform:uppercase}b{font-weight:700}
.logo{position:absolute;left:60px;top:64px;width:250px;border-radius:14px;box-shadow:0 6px 18px #0005}
.pg{position:absolute;right:60px;top:78px;font-family:Anton;font-size:44px}
.ser{position:absolute;left:340px;top:82px;font-weight:700;font-size:30px;padding:8px 24px;border-radius:40px}
.mint{background:radial-gradient(circle at 80% 10%,#b9f3e2,#5fd3bd 55%,#2fae9d)}
.plus{position:absolute;color:#ffffff55;font-family:Arc}
.dark{background:radial-gradient(circle at 50% 40%,#0b3138,#041418 75%);color:#eafff9}
.dark:before{content:"";position:absolute;inset:0;background:repeating-linear-gradient(0deg,#2ee6b80f 0 2px,transparent 2px 54px),repeating-linear-gradient(90deg,#2ee6b80f 0 2px,transparent 2px 54px)}
.stamp{display:inline-block;font-family:Anton;border:10px solid;border-radius:18px;padding:4px 36px 8px;transform:rotate(-7deg);line-height:1.15}
.src{position:absolute;left:70px;right:70px;bottom:46px;font-size:27px;line-height:1.35;color:#42696b}
"""
def ecg(y, col="#2ee6b8", flat=False, w=9):
    p = f"M0 {y}"; x = 0
    while x < 1080:
        p += f" l70 0 l18 -26 l18 26 l34 0 l16 34 l26 -{170+R.randint(0,70)} l28 250 l22 -{0} l14 0"
        x += 246; p += f" L{x} {y}"
    return f'<svg style="position:absolute;inset:0" width="1080" height="1920"><path d="{p}" fill="none" stroke="{col}" stroke-opacity=".25" stroke-width="{w*3}" stroke-linejoin="round"/><path d="{p}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linejoin="round"/></svg>'
def pluses():
    return "".join(f'<div class="plus" style="left:{R.randint(-30,1030)}px;top:{R.randint(0,1860)}px;font-size:{R.randint(60,190)}px;transform:rotate({R.randint(-20,20)}deg)">+</div>' for _ in range(16))
CLIP = '<svg style="position:absolute;left:380px;top:-62px" width="220" height="130"><rect x="70" y="0" width="80" height="60" rx="30" fill="#7b8794"/><circle cx="110" cy="30" r="14" fill="#fff"/><rect x="10" y="40" width="200" height="80" rx="18" fill="#9aa7b4"/><rect x="10" y="40" width="200" height="26" rx="13" fill="#c3ccd5"/></svg>'
def board(inner, top=250, bottom=230):
    return f'<div style="position:absolute;left:50px;right:50px;top:{top}px;bottom:{bottom}px;background:#8a5a34;border-radius:34px;box-shadow:0 26px 50px #0a4a4a66"></div><div style="position:absolute;left:80px;right:80px;top:{top+36}px;bottom:{bottom+30}px;background:#fffdf7;border-radius:10px;padding:86px 62px 40px;box-shadow:0 6px 14px #0003">{inner}</div><div style="position:absolute;left:50px;top:{top}px;width:980px">{CLIP}</div>'
def render(s, i, n):
    t = s["type"]; hd = lambda dark: f'<img class="logo" src="{LOGO}"><div class="ser" style="background:{"#2ee6b8" if dark else "#0c3a40"};color:{"#041418" if dark else "#fff"}">{cfg["series"]}</div><div class="pg">{i}/{n}</div>'
    if t == "cover":
        band = "".join(f'<div style="margin-right:54px"><div style="font-size:26px;color:#5b7a86">{a}</div><div style="font-family:Arc;font-size:42px;white-space:nowrap">{v}</div></div>' for a, v in s["band"])
        bars = "".join(f'<i style="display:inline-block;width:{R.choice([4,6,10])}px;height:110px;background:#13292f;margin-right:{R.choice([4,6,8])}px"></i>' for _ in range(11))
        return "mint", pluses() + hd(False) + f'''<div style="position:absolute;left:70px;right:70px;top:225px"><div style="font-weight:700;font-size:44px">{s["kicker"]}</div><h1 style="font-size:176px;margin-top:14px;color:#072a30">{s["title"]}</h1></div>
<div style="position:absolute;left:-80px;width:1300px;top:1115px;transform:rotate(-7deg);background:#fff;border-radius:40px;padding:34px 60px 34px 190px;display:flex;align-items:center;box-shadow:0 24px 40px #08484a77;border-top:14px solid #ff5f6d;border-bottom:14px solid #ff5f6d"><div style="position:absolute;left:105px;width:44px;height:44px;border-radius:50%;background:#3aa897;box-shadow:0 70px #3aa897,0 -70px #3aa897"></div>{band}<div style="margin-right:20px;white-space:nowrap">{bars}</div></div>
<div class="stamp" style="position:absolute;right:70px;top:1310px;color:#d3202f;font-size:92px;background:#fffdf7">{s["stamp"]}</div>
<div style="position:absolute;left:70px;width:860px;top:1500px;font-weight:700;font-size:46px;line-height:1.35">{s["sub"]}</div>''' + ecg(1850, "#ffffff")
    if t == "ask":
        btn = lambda x, c, l, g: f'<div style="flex:1;border:6px solid {c};border-radius:34px;text-align:center;padding:26px 0 30px;color:{c};font-family:Anton;font-size:84px;line-height:1.15;box-shadow:0 0 34px {c}55,inset 0 0 30px {c}22"><span style="font-family:Pop;font-weight:700;font-size:64px">{g}</span> {l}</div>'
        return "dark", hd(True) + ecg(1640) + f'''<div style="position:absolute;left:70px;right:70px;top:240px"><div style="display:flex;justify-content:space-between;align-items:flex-end"><div style="font-family:Anton;font-size:60px;color:#2ee6b8">KATA ORANG #{s["no"]}</div><div style="display:flex;align-items:center;gap:16px;color:#ff6b78;font-weight:700;font-size:40px"><svg width="54" height="50" viewBox="0 0 24 22"><path fill="#ff6b78" d="M12 21C5 15 1 11 1 6.5 1 3 4 1 6.5 1 9 1 11 2.5 12 4.5 13 2.5 15 1 17.5 1 20 1 23 3 23 6.5 23 11 19 15 12 21z"/></svg>{98+int(s["no"])*9} BPM</div></div>
<h1 style="font-size:{s.get("size",150)}px;margin-top:40px;text-transform:none;line-height:1.18">“{s["claim"]}”</h1>
<div style="margin-top:56px;display:flex;gap:36px">{btn(0,"#2ee6b8","BENAR","✓")}{btn(0,"#ff6b78","SALAH","✕")}</div>
<div style="margin-top:34px;text-align:center;font-weight:700;font-size:46px;line-height:1.35;color:#f5ee1b">{s["hint"]}</div></div>'''
    if t == "answer":
        c = {"red": "#d3202f", "amber": "#c25e00"}[s.get("tone", "red")]
        pts = "".join(f'<div style="display:flex;gap:26px;margin-top:34px"><svg width="62" height="62" style="flex:none;margin-top:2px"><circle cx="31" cy="31" r="31" fill="#12a085"/><path d="M17 32l10 10 18-21" fill="none" stroke="#fff" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/></svg><div style="font-size:44px;line-height:1.34">{p}</div></div>' for p in s["points"])
        return "mint", pluses() + hd(False) + board(f'<div class="stamp" style="color:{c};font-size:{s.get("vsize",118)}px">{s["verdict"]}</div><h2 style="font-size:88px;margin-top:40px">{s["title"]}</h2>{pts}<div style="margin-top:44px;background:#fff3a8;border-left:14px solid #e9c400;padding:26px 32px;font-size:40px;line-height:1.35;font-weight:700">{s["note"]}</div><div class="src">Sumber: {s["source"]}</div>')
    if t == "info":
        its = "".join(f'<div style="background:#fff;border-radius:30px;padding:36px 40px;margin-top:30px;display:flex;gap:34px;align-items:center;box-shadow:0 12px 26px #08484a44"><div style="flex:none;width:120px;height:120px;border-radius:28px;background:#0c3a40;color:#f5ee1b;font-family:Anton;font-size:58px;display:flex;align-items:center;justify-content:center">{a}</div><div><div style="font-family:Arc;font-size:46px;line-height:1.15">{b}</div><div style="font-size:40px;line-height:1.34;margin-top:10px">{c}</div></div></div>' for a, b, c in s["items"])
        return "mint", pluses() + hd(False) + f'<div style="position:absolute;left:60px;right:60px;top:230px"><div style="font-weight:700;font-size:42px">{s["label"]}</div><h1 style="font-size:112px;margin:6px 0 14px">{s["title"]}</h1>{its}</div><div class="src" style="bottom:150px;color:#053035;font-weight:700">Sumber: {s["source"]}</div>'
    ops = "".join(f'<div style="display:flex;align-items:center;margin-top:28px;border:5px solid #2ee6b8;border-radius:30px;overflow:hidden;background:#062229"><div style="width:130px;background:#2ee6b8;color:#041418;font-family:Anton;font-size:76px;text-align:center;align-self:stretch;display:flex;align-items:center;justify-content:center">{o[0]}</div><div style="flex:1;padding:30px 34px;font-size:46px;font-weight:700;line-height:1.25">{o[3:]}</div></div>' for o in s["options"])
    return "dark", hd(True) + ecg(1660) + f'<div style="position:absolute;left:70px;right:70px;top:240px"><h1 style="font-size:124px">{s["title"]}</h1><div style="margin-top:30px"></div>{ops}<div style="margin-top:52px;background:#f5ee1b;color:#041418;border-radius:30px;padding:34px 40px;font-size:46px;font-weight:700;line-height:1.35">{s["cta"]}</div></div>'
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": 1920}); ims = []
    n = len(cfg["slides"])
    for i, s in enumerate(cfg["slides"], 1):
        cls, body = render(s, i, n)
        pg.set_content(f'<meta charset="utf8"><style>{CSS}</style><body class="{cls}">{body}</body>'); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(250)
        png = pg.screenshot(); im = Image.open(io.BytesIO(png)).convert("RGB"); im.save(f"{out}/slide_{i}.jpg", quality=92); ims.append(im)
    b.close()
c = 3; w, h = 480, 853; rows = -(-len(ims) // c); sh = Image.new("RGB", (w * c, h * rows))
for k, im in enumerate(ims): sh.paste(im.resize((w, h)), (k % c * w, k // c * h))
sh.save(f"{out}/preview.jpg", quality=85)
