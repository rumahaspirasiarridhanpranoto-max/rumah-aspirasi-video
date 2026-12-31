"""Kartu ucapan Tahun Baru 2027 (alat sendiri, Playwright): langit malam navy, kembang api warna brand, angka 2027 emas,
foto santai_blazer.jpg (latar dipotong rembg, cutout.py). Pemakaian: python3 ucapan/2027-01-01-tahun-baru/kartu.py"""
import base64, io, os, random, math
from playwright.sync_api import sync_playwright
from PIL import Image
D = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(D))
G = "/usr/share/fonts/truetype/google-fonts/"; F = os.path.join(ROOT, "tools/fonts/")
b64 = lambda p: base64.b64encode(open(p, "rb").read()).decode()
_l = io.BytesIO(); Image.open(os.path.join(ROOT, "brand/logo_resmi.jpg")).crop((130, 290, 960, 530)).save(_l, "JPEG", quality=95)
LOGO = "data:image/jpeg;base64," + base64.b64encode(_l.getvalue()).decode()
FOTO = "data:image/png;base64," + b64(os.path.join(D, "foto_cutout.png"))
R = random.Random(2027)
fonts = f"""@font-face{{font-family:GV;src:url(data:font/ttf;base64,{b64(F+'GreatVibes-Regular.ttf')})}}
@font-face{{font-family:PF;src:url(data:font/ttf;base64,{b64(F+'PlayfairDisplay-VF.ttf')})}}
@font-face{{font-family:Anton;src:url(data:font/ttf;base64,{b64(G+'ofl/anton/Anton-Regular.ttf')})}}
@font-face{{font-family:Pop;src:url(data:font/ttf;base64,{b64(G+'Poppins-Medium.ttf')});font-weight:500}}
@font-face{{font-family:Pop;src:url(data:font/ttf;base64,{b64(G+'Poppins-Bold.ttf')});font-weight:700}}"""
stars = "".join(f'<circle cx="{R.randint(0,1080)}" cy="{R.randint(0,1300)}" r="{R.uniform(1,3):.1f}" fill="#fff" opacity="{R.uniform(.2,.8):.2f}"/>' for _ in range(160))
def fw(cx, cy, r, col, n=28):
    s = ""
    for i in range(n):
        a = 2*math.pi*i/n + R.uniform(-.05, .05); rr = r*R.uniform(.75, 1)
        x1, y1 = cx+math.cos(a)*rr*.25, cy+math.sin(a)*rr*.25; x2, y2 = cx+math.cos(a)*rr, cy+math.sin(a)*rr
        s += f'<line x1="{x1:.0f}" y1="{y1:.0f}" x2="{x2:.0f}" y2="{y2:.0f}" stroke="{col}" stroke-width="4" stroke-linecap="round" opacity=".85"/><circle cx="{x2:.0f}" cy="{y2:.0f}" r="5" fill="{col}"/>'
    return f'<circle cx="{cx}" cy="{cy}" r="{r*1.1}" fill="{col}" opacity=".04"/>' + s
fws = fw(150, 1090, 125, "#F5EE1B") + fw(940, 1080, 140, "#53A6F5") + fw(960, 1380, 90, "#f6dc8c", 22) + fw(120, 1400, 85, "#ffffff", 20)
html = f"""<meta charset=utf8><style>{fonts}*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1080px;height:1920px;overflow:hidden;position:relative;background:radial-gradient(ellipse at 50% 30%,#22378f 0%,#101e55 45%,#060c26 100%);font-family:Pop;color:#fff;text-align:center}}
.gold{{background:linear-gradient(180deg,#fff7cf,#f5d35c 45%,#b8862b 78%,#f6dc8c);-webkit-background-clip:text;color:transparent}}</style>
<svg style="position:absolute;inset:0" width=1080 height=1920>{stars}{fws}</svg>
<div style="position:absolute;top:170px;left:0;right:0;font-weight:700;font-size:34px;letter-spacing:9px;color:#F5EE1B">JUMAT, 1 JANUARI 2027</div>
<div class=gold style="position:absolute;top:225px;left:0;right:0;font-family:GV;font-size:108px;line-height:1.1">Selamat Tahun Baru</div>
<div class=gold style="position:absolute;top:360px;left:0;right:0;font-family:Anton;font-size:300px;line-height:1;letter-spacing:6px;filter:drop-shadow(0 8px 30px #f5d35c55)">2027</div>
<div style="position:absolute;top:690px;left:120px;right:120px;font-size:36px;line-height:1.5;color:#e9f0ff">Terima kasih untuk setiap aspirasi sepanjang 2026. Semoga tahun baru membawa kesehatan, rezeki yang berkah, dan Kota Binjai yang makin maju untuk kita semua.</div>
<img src="{FOTO}" style="position:absolute;left:40px;top:930px;width:1000px">
<div style="position:absolute;left:0;right:0;top:1580px;height:340px;background:linear-gradient(180deg,#060c2600,#060c26f0 45%)"></div>
<div style="position:absolute;top:1680px;left:0;right:0"><div class=gold style="font-family:PF;font-weight:800;font-size:66px;letter-spacing:4px">ARRIDHAN PRANOTO</div>
<div style="font-size:31px;margin-top:4px;color:#e9f0ff">Anggota DPRD Kota Binjai | Fraksi NasDem</div></div>
<div style="position:absolute;top:60px;left:50%;transform:translateX(-50%);display:flex;align-items:center;gap:14px;background:#ffffffee;border-radius:40px;padding:8px 26px 8px 10px;color:#0c1a46;font-weight:700;font-size:26px;white-space:nowrap"><img src="{LOGO}" style="height:46px;border-radius:8px">Rumah Aspirasi · Arridhan Pranoto</div>"""
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": 1920})
    pg.set_content(html); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(400)
    Image.open(io.BytesIO(pg.screenshot())).convert("RGB").save(os.path.join(D, "kartu_final.jpg"), quality=93); b.close()
