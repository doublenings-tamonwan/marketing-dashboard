"""EP.1 covers WITH a train (D sticker / E photo dump / F split) → cover-D/E/F.jpg + cover-compare2.jpg
Real footage only (no AI people). No filters. Saved without EXIF. Thai via Kanit/Prompt + raqm.
Owner sticker = chk/cut7747.png made by office/editor/cutout.py (u2net_human_seg --main --sticker) from IMG_7747.
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build as B  # noqa: E402
import storyboard as SB  # noqa: E402
from covers import F, INK, PINK, WHITE, CROP, pill, shadow_paste, sparkle, text_w, train_doodle  # noqa: E402

W, H = 1080, 1920
CREAM = (250, 242, 232)


def train7789():
    return B.frames("IMG_7789.mov", 4.2, 1)[0]   # KTM nose big, windows dark, no faces (checked)


def headline(d, y, s1, s2, f1=118, f2=108, cx=W // 2, ink=INK, outline=WHITE, ow=12):
    fa, fb = F("Kanit-Bold.ttf", f1), F("Kanit-Bold.ttf", f2)
    d.text((cx - text_w(d, s1, fa) / 2, y), s1, font=fa, fill=ink, anchor="lt", stroke_width=ow, stroke_fill=outline)
    w2 = text_w(d, s2, fb) + 64
    return pill(d, cx - w2 / 2, y + 156, s2, fb, bg=PINK, fg=WHITE, padx=32, pady=6, outline=WHITE, ow=10)


# ---------- D: owner sticker over the arriving KTM train ----------
def cover_d():
    base = train7789().convert("RGBA")
    st = Image.open(os.path.join(HERE, "chk", "cut7747.png")).convert("RGBA")
    s = 700 / st.width
    st = st.resize((700, int(st.height * s)), Image.LANCZOS).rotate(6, resample=Image.BICUBIC, expand=True)
    base.alpha_composite(st, (-30, H - st.height + 40))          # flat bottom edge off-canvas
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    tl = Image.new("RGBA", (980, 400), (0, 0, 0, 0))
    dt = ImageDraw.Draw(tl)
    headline(dt, 10, "ข้ามประเทศ", "ด้วยรถไฟ", cx=490)
    tl = tl.rotate(-3, resample=Image.BICUBIC, expand=True)
    lay.alpha_composite(tl, ((W - tl.width) // 2 - 40, 255))
    pill(d, 96, 690, "EP.1 · กรุงเทพ → ปาดังเบซาร์", F("Prompt-SemiBold.ttf", 38), bg=WHITE, fg=INK, padx=22, pady=2)
    sparkle(d, 860, 300, 30)
    shadow_paste(base, lay, blur=14, alpha=0.35)
    return base


# ---------- E: photo-dump polaroids on cream ----------
def polaroid(img, w, h, rot, cap=None):
    img = ImageOps.fit(img, (w, h), Image.LANCZOS)
    m, bot = 22, 22 if cap is None else 80
    card = Image.new("RGBA", (w + 2 * m, h + m + bot), (255, 255, 255, 255))
    card.paste(img, (m, m))
    if cap:
        dc = ImageDraw.Draw(card)
        f = F("Mali-Bold.ttf", 40)
        dc.text(((card.width - text_w(dc, cap, f)) / 2, h + m + 14), cap, font=f, fill=INK, anchor="lt")
    sh = Image.new("RGBA", (card.width + 80, card.height + 80), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle((40, 48, 40 + card.width, 48 + card.height), fill=(60, 30, 40, 90))
    sh = sh.filter(ImageFilter.GaussianBlur(16))
    sh.alpha_composite(card, (40, 40))
    return sh.rotate(rot, resample=Image.BICUBIC, expand=True)


def cover_e():
    base = Image.new("RGBA", (W, H), CREAM + (255,))
    d = ImageDraw.Draw(base)
    for x in range(0, W, 60):   # faint grid paper
        d.line((x, 0, x, H), fill=(240, 226, 214), width=2)
    for y in range(0, H, 60):
        d.line((0, y, W, y), fill=(240, 226, 214), width=2)
    train = train7789().crop((260, 560, 1080, 1460))
    sign = ImageOps.exif_transpose(Image.open(SB.D + "IMG_7732.jpeg")).convert("RGB")
    sign = sign.crop((800, 1900, 6048, 6400))            # E / platform 7 / train 45 board (pixels only)
    owner = SB.photo("IMG_7747.jpeg").crop((110, 600, 830, 1376))
    p1 = polaroid(train, 520, 560, 7)
    p2 = polaroid(sign, 470, 410, -8)
    p3 = polaroid(owner, 520, 560, -3)
    base.alpha_composite(p1, (450, 600))
    base.alpha_composite(p2, (20, 640))
    base.alpha_composite(p3, (150, 1000))
    d = ImageDraw.Draw(base)
    headline(d, 250, "นั่งรถไฟนอน", "ไปมาเลเซีย", f1=112, f2=104, cx=500, ink=INK, outline=CREAM, ow=0)
    sparkle(d, 860, 300, 34, col=PINK)
    sparkle(d, 120, 560, 20, col=(255, 196, 0))
    train_doodle(d, 770, 470, s=0.8)
    pill(d, 200, 545, "EP.1 · กรุงเทพ → ปาดังเบซาร์", F("Prompt-SemiBold.ttf", 34), bg=WHITE, fg=INK, padx=20, pady=2)
    return base


# ---------- F: split · train on top, owner by the window below, pill across the seam ----------
def cover_f():
    top = train7789().crop((0, 520, 1080, 1480))
    vid = B.frames("VID_25691225084751267.mp4", 3.25, 1, notm=True)[0].crop((0, 700, 1080, 1660))
    base = Image.new("RGBA", (W, H))
    base.paste(top, (0, 0))
    base.paste(vid, (0, 960))
    d0 = ImageDraw.Draw(base)
    d0.rectangle((0, 954, W, 966), fill=WHITE)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    headline(d, 720, "นั่งรถไฟนอน", "ไปมาเลเซีย", f1=112, f2=104, cx=470)
    pill(d, 80, 300, "EP.1", F("Kanit-SemiBold.ttf", 40), bg=WHITE, fg=INK, padx=24, pady=2)
    sparkle(d, 820, 740, 30)
    shadow_paste(base, lay, blur=14, alpha=0.35)
    return base


def main():
    outs = {"D": cover_d(), "E": cover_e(), "F": cover_f()}
    for k, im in outs.items():
        im.convert("RGB").save(os.path.join(HERE, f"cover-{k}.jpg"), quality=93)
    tw, th = 360, 640
    comp = Image.new("RGB", (tw * 3 + 40, th + 70), "white")
    d = ImageDraw.Draw(comp)
    for i, (k, im) in enumerate(outs.items()):
        t = im.convert("RGB").resize((tw, th), Image.LANCZOS)
        dd = ImageDraw.Draw(t)
        dd.rectangle((1, CROP[1] * th // H, tw - 2, CROP[3] * th // H), outline=(0, 230, 120), width=3)
        comp.paste(t, (10 + i * (tw + 10), 60))
        d.text((10 + i * (tw + 10), 10), f"{k}  (green = 3:4 grid crop)", font=F("Kanit-SemiBold.ttf", 28), fill=INK)
    comp.save(os.path.join(HERE, "cover-compare2.jpg"), quality=92)


if __name__ == "__main__":
    main()
