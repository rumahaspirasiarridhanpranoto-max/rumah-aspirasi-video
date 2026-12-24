"""Kartu ucapan Natal 2026 (alat sendiri, Playwright). Canva kehabisan kredit AI (quota_exceeded) 24 Des 2026.
Foto: formal_jas.jpg dipotong latarnya dengan OpenCV GrabCut (foto_cutout.png), pin NasDem tetap utuh.
Pemakaian: python3 ucapan/2026-12-25-natal/kartu.py  -> ucapan/2026-12-25-natal/kartu_final.jpg"""
import base64, io, os, random
from playwright.sync_api import sync_playwright
from PIL import Image
D = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(D))
G = "/usr/share/fonts/truetype/google-fonts/"; F = os.path.join(ROOT, "tools/fonts/")
b64 = lambda p: base64.b64encode(open(p, "rb").read()).decode()
_l = io.BytesIO(); Image.open(os.path.join(ROOT, "brand/logo_resmi.jpg")).crop((130, 290, 960, 530)).save(_l, "JPEG", quality=95)
LOGO = "data:image/jpeg;base64," + base64.b64encode(_l.getvalue()).decode()
FOTO = "data:image/png;base64," + b64(os.path.join(D, "foto_cutout.png"))
R = random.Random(25)
fonts = f"""@font-face{{font-family:GV;src:url(data:font/ttf;base64,{b64(F+'GreatVibes-Regular.ttf')})}}
@font-face{{font-family:PF;src:url(data:font/ttf;base64,{b64(F+'PlayfairDisplay-VF.ttf')})}}
@font-face{{font-family:Pop;src:url(data:font/ttf;base64,{b64(G+'Poppins-Medium.ttf')});font-weight:500}}
@font-face{{font-family:Pop;src:url(data:font/ttf;base64,{b64(G+'Poppins-Bold.ttf')});font-weight:700}}"""
snow = "".join(f'<circle cx="{R.randint(0,1080)}" cy="{R.randint(0,1920)}" r="{R.uniform(1.5,5):.1f}" fill="#fff" opacity="{R.uniform(.25,.8):.2f}"/>' for _ in range(170))
bokeh = "".join(f'<circle cx="{R.randint(0,1080)}" cy="{R.randint(0,1100)}" r="{R.randint(14,46)}" fill="{R.choice(["#f6d27a","#53a6f5","#ffffff"])}" opacity="{R.uniform(.06,.18):.2f}"/>' for _ in range(40))
def branch(x, y, rot, s=1, flip=1):
    nd = "".join(f'<line x1="{i*14}" y1="0" x2="{i*14+ (22 if k else -6)}" y2="{(-1 if k else 1)*R.randint(34,52)}" stroke="#1f6b4a" stroke-width="5" stroke-linecap="round"/>' for i in range(1, 26) for k in (0, 1))
    orn = f'<circle cx="250" cy="40" r="26" fill="#c9302c"/><circle cx="242" cy="32" r="7" fill="#fff" opacity=".6"/><circle cx="160" cy="-30" r="18" fill="#d9a82e"/><circle cx="154" cy="-36" r="5" fill="#fff" opacity=".6"/>'
    return f'<g transform="translate({x} {y}) rotate({rot}) scale({s*flip} {s})"><line x1="0" y1="0" x2="370" y2="0" stroke="#3a2a1a" stroke-width="7"/>{nd}{orn}</g>'
star = '<g transform="translate(540 215) scale(.8)"><circle r="120" fill="url(#glow)"/><path d="M0 -62 L14 -14 L62 0 L14 14 L0 62 L-14 14 L-62 0 L-14 -14Z" fill="#ffe9a8"/><path d="M0 -36 L8 -8 L36 0 L8 8 L0 36 L-8 8 L-36 0 L-8 -8Z" fill="#fff" transform="rotate(45)" opacity=".8"/></g>'
html = f"""<meta charset=utf8><style>{fonts}*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1080px;height:1920px;overflow:hidden;position:relative;background:radial-gradient(ellipse at 50% 25%,#1c3a86 0%,#0c1a46 45%,#050b22 100%);font-family:Pop;color:#fff;text-align:center}}
.gold{{background:linear-gradient(180deg,#fff3c4,#f2c95c 45%,#b8862b 75%,#f6dc8c);-webkit-background-clip:text;color:transparent}}</style>
<svg style="position:absolute;inset:0" width=1080 height=1920><defs><radialGradient id=glow><stop offset=0 stop-color="#ffe9a8" stop-opacity=".75"/><stop offset=1 stop-color="#ffe9a8" stop-opacity="0"/></radialGradient>
<radialGradient id=floor cx=.5 cy=1 r=.7><stop offset=0 stop-color="#53a6f5" stop-opacity=".35"/><stop offset=1 stop-color="#53a6f5" stop-opacity="0"/></radialGradient></defs>
{bokeh}<rect x=0 y=1100 width=1080 height=820 fill="url(#floor)"/>{branch(-40,60,18,1.05)}{branch(1120,60,-18,1.05,-1)}{star}{snow}</svg>
<div style="position:absolute;top:300px;left:0;right:0;font-weight:700;font-size:34px;letter-spacing:10px;color:#f6dc8c">25 DESEMBER 2026</div>
<div class=gold style="position:absolute;top:345px;left:0;right:0;font-family:GV;font-size:150px;line-height:1.1">Selamat</div>
<div class=gold style="position:absolute;top:495px;left:0;right:0;font-family:PF;font-weight:800;font-size:118px;letter-spacing:2px">HARI NATAL</div>
<div style="position:absolute;top:660px;left:110px;right:110px;font-size:36px;line-height:1.5;color:#e9f0ff">Damai Natal menyertai kita semua. Semoga kasih dan sukacita Natal hadir di setiap rumah, dan Kota Binjai terus rukun, damai, dan bersaudara.</div>
<img src="{FOTO}" style="position:absolute;left:150px;top:870px;width:780px">
<div style="position:absolute;left:0;right:0;top:1640px;height:280px;background:linear-gradient(180deg,#050b2200,#050b22ee 40%)"></div>
<div style="position:absolute;top:1655px;left:0;right:0"><div class=gold style="font-family:PF;font-weight:800;font-size:66px;letter-spacing:4px">ARRIDHAN PRANOTO</div>
<div style="font-size:31px;margin-top:4px;color:#e9f0ff">Anggota DPRD Kota Binjai | Fraksi NasDem</div></div>
<div style="position:absolute;top:70px;left:50%;transform:translateX(-50%);display:flex;align-items:center;gap:14px;background:#ffffffee;border-radius:40px;padding:8px 26px 8px 10px;color:#0c1a46;font-weight:700;font-size:26px;white-space:nowrap"><img src="{LOGO}" style="height:46px;border-radius:8px">Rumah Aspirasi · Arridhan Pranoto</div>"""
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": 1920})
    pg.set_content(html); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(400)
    Image.open(io.BytesIO(pg.screenshot())).convert("RGB").save(os.path.join(D, "kartu_final.jpg"), quality=93); b.close()
