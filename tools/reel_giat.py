"""Reel giat: Dialog Interaktif Rumah Kebangsaan (Bakesbangpol Kota Binjai), 15 Des 2026."""
import os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, "/home/claude/rav/tools")
from slideshow import music, SR

W, H, FPS = 1080, 1920, 30
F = "/home/claude/rav/foto/2026-12-15-dialog-kebangsaan/"
FD = "/usr/share/fonts/truetype/google-fonts/"
BLUE, LB, YEL, NAVY, WHITE = (52, 78, 184), (83, 166, 245), (245, 238, 27), (12, 20, 52), (255, 255, 255)
OUT = "/home/claude/work/seg"; os.makedirs(OUT, exist_ok=True)

def font(s, w="b"):
    return ImageFont.truetype(FD + {"x": ("Poppins-ExtraBold.ttf" if os.path.exists(FD+"Poppins-ExtraBold.ttf") else "Poppins-Bold.ttf"), "b": "Poppins-Bold.ttf", "m": "Poppins-Medium.ttf", "s": "Poppins-Bold.ttf"}[w], s)

logo = Image.open("/home/claude/rav/brand/logo_resmi.jpg").convert("RGB")
lock = logo.crop((130, 290, 960, 530))

def logo_badge(width):
    l = lock.resize((width, int(lock.height * width / lock.width)), Image.LANCZOS)
    m = Image.new("L", l.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, l.width - 1, l.height - 1], 18, fill=255)
    out = l.convert("RGBA"); out.putalpha(m); return out

def wrap(d, t, f, mw):
    out, cur = [], ""
    for w in t.split():
        s = (cur + " " + w).strip()
        if d.textlength(s, font=f) <= mw: cur = s
        else: out.append(cur); cur = w
    out.append(cur); return out

def overlay(tag=None, title=None, body=None, big_logo=False):
    """Transparent 1080x1920 layer: logo top-left + lower text panel."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    # bottom gradient for legibility
    if title:
        g = Image.new("L", (1, 900)); g.putdata([int(230 * (i / 899) ** 1.4) for i in range(900)])
        im.paste((8, 14, 40, 255), (0, H - 900), g.resize((W, 900)))
    b = logo_badge(330); sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([44, 70, 44 + b.width, 64 + b.height + 6], 18, fill=(0, 0, 0, 110))
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(8))); im.paste(b, (40, 60), b)
    d = ImageDraw.Draw(im)
    y = H - 300
    lines_t = wrap(d, title.replace("|", " "), font(72, "x"), W - 160) if title else []
    lines_b = wrap(d, body, font(40, "m"), W - 160) if body else []
    y = H - 230 - len(lines_b) * 56 - len(lines_t) * 88 - (90 if tag else 0)
    if tag:
        f = font(34, "x"); tw = d.textlength(tag, font=f)
        d.rounded_rectangle((80, y, 80 + tw + 52, y + 66), 33, fill=YEL); d.text((106, y + 12), tag, font=f, fill=NAVY); y += 90
    hl = title.split("|")[-1] if title and "|" in title else ""
    for ln in lines_t:
        d.text((80, y), ln, font=font(72, "x"), fill=YEL if hl and ln in hl else WHITE); y += 88
    y += 10
    for ln in lines_b:
        d.text((80, y), ln, font=font(40, "m"), fill=(225, 230, 245)); y += 56
    return im

def fit_bg(img):
    """Cover-blur background + contained image (for landscape photos)."""
    bg = img.copy(); s = max(W / bg.width, H / bg.height)
    bg = bg.resize((int(bg.width * s), int(bg.height * s))).crop((0, 0, W, H)).filter(ImageFilter.GaussianBlur(40))
    bg = Image.blend(bg, Image.new("RGB", (W, H), NAVY), 0.35)
    s = W / img.width; fg = img.resize((W, int(img.height * s)), Image.LANCZOS)
    bg.paste(fg, (0, int(H * 0.24))); return bg

def cover(img, focus=0.4):
    s = max(W / img.width, H / img.height); im = img.resize((int(img.width * s) + 1, int(img.height * s) + 1), Image.LANCZOS)
    y = int((im.height - H) * focus); x = (im.width - W) // 2
    return im.crop((x, y, x + W, y + H))

def photo_seg(name, base, ov, dur, zoom=0.06):
    base.convert("RGB").save(f"{OUT}/{name}_bg.jpg", quality=92); ov.save(f"{OUT}/{name}_ov.png")
    n = int(dur * FPS)
    z = f"zoompan=z='1+{zoom}*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s={W}x{H}:fps={FPS}"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", f"{OUT}/{name}_bg.jpg", "-i", f"{OUT}/{name}_ov.png",
                    "-filter_complex", f"[0]scale=2160:-1,{z}[a];[a][1]overlay,format=yuv420p", "-f", "lavfi", "-t", str(dur), "-i", "anullsrc=r=44100:cl=stereo", "-frames:v", str(n),
                    "-c:a", "aac", "-shortest", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", f"{OUT}/{name}.mp4"], check=True)

def video_seg(name, src, start, dur, ov):
    ov.save(f"{OUT}/{name}_ov.png")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(start), "-i", src, "-i", f"{OUT}/{name}_ov.png", "-t", str(dur),
                    "-filter_complex", f"[0]scale={W}:{H}:flags=lanczos,eq=contrast=1.05:saturation=1.08,fps={FPS}[a];[a][1]overlay,format=yuv420p",
                    "-af", f"highpass=f=90,afftdn=nf=-25,loudnorm=I=-15:TP=-1.5:LRA=9,afade=t=in:d=0.15,afade=t=out:st={dur-0.35}:d=0.35,aresample=44100,aformat=channel_layouts=stereo",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-c:a", "aac", "-b:a", "192k", f"{OUT}/{name}.mp4"], check=True)

def closing(name, dur):
    im = cover(Image.open(F + "01.jpg").convert("RGB"), 0.5).filter(ImageFilter.GaussianBlur(26))
    im = Image.blend(im, Image.new("RGB", (W, H), BLUE), 0.72).convert("RGBA")
    b = logo_badge(800); im.paste(b, ((W - b.width) // 2, 430), b)
    d = ImageDraw.Draw(im)
    y = 760
    for ln, col in (("Tongkat estafet itu", WHITE), ("sekarang di tangan kalian.", YEL)):
        f = font(60, "x"); d.text(((W - d.textlength(ln, font=f)) / 2, y), ln, font=f, fill=col); y += 90
    y += 40
    for ln in ("Indonesia adalah rumah kita,", "kita adalah keluarga Indonesia.", "Terima kasih Bakesbangpol Kota Binjai", "& adik-adik pelajar."):
        f = font(40, "m"); d.text(((W - d.textlength(ln, font=f)) / 2, y), ln, font=f, fill=(230, 235, 250)); y += 58
    y += 70
    cta = "Ikuti Rumah Aspirasi untuk kegiatan berikutnya"; f = font(38, "b"); tw = d.textlength(cta, font=f)
    d.rounded_rectangle(((W - tw) / 2 - 40, y, (W + tw) / 2 + 40, y + 96), 48, fill=NAVY); d.text(((W - tw) / 2, y + 24), cta, font=f, fill=WHITE)
    photo_seg(name, im, Image.new("RGBA", (W, H), (0, 0, 0, 0)), dur, zoom=0.03)


segs = []
def P(*a, **k):
    (os.path.exists(f"{OUT}/{a[0]}.mp4") and os.environ.get("REUSE")) or photo_seg(*a, **k); segs.append(a[0])
def V(*a):
    (os.path.exists(f"{OUT}/{a[0]}.mp4") and os.environ.get("REUSE")) or video_seg(*a); segs.append(a[0])

P("s1", fit_bg(Image.open(F + "01.jpg").convert("RGB")),
  overlay("DIALOG INTERAKTIF RUMAH KEBANGSAAN", "Tahun 2045,|umur kalian berapa?",
          "Selasa, 15 Desember 2026 · Bakesbangpol Kota Binjai"), 3.5)
V("s2", F + "v2.mp4", 70.9, 8.7, overlay("NARASUMBER", "Estafet Kepemimpinan Muda|Menuju Indonesia Emas 2045", "Arridhan Pranoto, S.T. · Anggota DPRD Kota Binjai"))
V("s3", F + "v3.mp4", 12.8, 4.4, overlay("MAKNA ESTAFET", "Terima, berlari,|serahkan", "Kepemimpinan itu lari estafet, bukan lari sendirian"))
V("s4", F + "v6.mp4", 8.3, 7.7, overlay("VISI 2045 · UU 59/2024", "Kata pertamanya:|BERSATU", "Sebelum maju, kita harus bersatu dulu"))
V("s5", F + "v3.mp4", 22.8, 4.2, overlay("TANTANGAN ZAMAN", "Jangan biarkan|tongkatnya jatuh", "Hoaks, perundungan, intoleransi, narkoba, judi online"))
P("s6", cover(Image.open(F + "02.jpg").convert("RGB"), 0.35),
  overlay("4 BEKAL PEMIMPIN MUDA", "Integritas, kompetensi,|kepedulian, melek digital", None), 4.5)
(os.path.exists(f"{OUT}/s7.mp4") and os.environ.get("REUSE")) or closing("s7", 6.0); segs.append("s7")

durs = [float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{OUT}/{s}.mp4"])) for s in segs]
XF = 0.35; inp = sum([["-i", f"{OUT}/{s}.mp4"] for s in segs], [])
fc, lv, la, t = [], "[0:v]", "[0:a]", durs[0]
for i in range(1, len(segs)):
    t -= XF; ov, oa = f"[v{i}]", f"[a{i}]"
    fc.append(f"{lv}[{i}:v]xfade=transition=fade:duration={XF}:offset={t:.3f}{ov}")
    fc.append(f"{la}[{i}:a]acrossfade=d={XF}{oa}"); lv, la = ov, oa; t += durs[i]
total = t
climax = total - durs[-1] - durs[-2] + 0.2  # hit masuk di slide 4 bekal
if os.environ.get("MUSIC"):
    st = os.environ.get("MUSIC_START", "0")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", st, "-i", os.environ["MUSIC"], "-t", str(total + 0.3),
                    "-af", f"afade=t=in:d=0.4,afade=t=out:st={total-2.2}:d=2.2,aresample=44100,aformat=channel_layouts=stereo", f"{OUT}/music.wav"], check=True)
else:
    subprocess.run(["python3", "/home/claude/work/musik_sinema.py", str(total + 0.3), f"{OUT}/music.wav", str(climax)], check=True)
fc.append(f"{la}asplit=2[voice][key]")
fc.append(f"[{len(segs)}:a]volume=0.45[mus]")
fc.append("[mus][key]sidechaincompress=threshold=0.02:ratio=12:attack=40:release=500:makeup=1[duck]")
fc.append("[voice][duck]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[aout]")
subprocess.run(["ffmpeg", "-v", "error", "-y", *inp, "-i", f"{OUT}/music.wav", "-filter_complex", ";".join(fc),
                "-map", lv, "-map", "[aout]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", sys.argv[1]], check=True)
print("total", round(total, 1))
