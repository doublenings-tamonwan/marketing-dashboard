"""EP.1 TikTok covers, Gen Z minimal (3 options) → cover-A/B/C.jpg + cover-compare.jpg (with the 3:4 grid crop marked)
No filters. Saved without EXIF (no GPS). Thai text = Kanit/Prompt via raqm (tone marks OK). No emoji (train = drawn doodle).
"""
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build as B  # noqa: E402
import storyboard as SB  # noqa: E402

W, H = 1080, 1920
FD = "/home/user/marketing-dashboard/office/assets/fonts/"
PINK, PINK_D, WHITE, INK = (255, 92, 168), (122, 14, 59), (255, 255, 255), (30, 22, 30)
CROP = (0, 240, 1080, 1680)  # TikTok grid ~3:4 centre crop


def F(n, s):
    return ImageFont.truetype(FD + n, s, layout_engine=ImageFont.Layout.RAQM)


def shadow_paste(base, layer, blur=14, alpha=0.45, off=(0, 6)):
    a = layer.split()[3].filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * alpha))
    sh = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    sh.putalpha(a)
    base.alpha_composite(sh, off)
    base.alpha_composite(layer)


def text_w(d, s, f):
    return d.textlength(s, font=f)


def pill(d, x, y, s, f, bg=PINK, fg=WHITE, padx=26, pady=10, outline=None, ow=0):
    """draw pill with text; (x, y) = left, top. returns right edge"""
    l, t, r, b = d.textbbox((0, 0), s, font=f, anchor="lt")
    w, h = r - l, b - t
    box = (x, y, x + w + 2 * padx, y + h + 2 * pady + 14)
    d.rounded_rectangle(box, radius=(box[3] - box[1]) // 2, fill=bg, outline=outline, width=ow)
    d.text((x + padx, y + pady + 4), s, font=f, fill=fg, anchor="lt")
    return box[2], box[3]


def train_doodle(d, x, y, s=1.0, col=WHITE, line=INK, lw=5):
    """small cute train sticker (outline doodle)"""
    k = lambda v: int(v * s)  # noqa: E731
    d.rounded_rectangle((x, y, x + k(150), y + k(96)), radius=k(30), fill=col, outline=line, width=lw)
    for i in range(2):
        wx = x + k(22 + i * 58)
        d.rounded_rectangle((wx, y + k(18), wx + k(46), y + k(50)), radius=k(10), fill=PINK, outline=line, width=lw - 1)
    d.line((x + k(12), y + k(66), x + k(138), y + k(66)), fill=line, width=lw - 1)
    for cx in (x + k(40), x + k(110)):
        d.ellipse((cx - k(14), y + k(84), cx + k(14), y + k(112)), fill=col, outline=line, width=lw)
    d.line((x - k(10), y + k(118), x + k(160), y + k(118)), fill=line, width=lw)


def sparkle(d, cx, cy, r, col=WHITE, line=None):
    pts = []
    for i in range(8):
        a = i * math.pi / 4
        rr = r if i % 2 == 0 else r * 0.32
        pts.append((cx + rr * math.sin(a), cy - rr * math.cos(a)))
    d.polygon(pts, fill=col, outline=line)


def save(im, name):
    im.convert("RGB").save(os.path.join(HERE, name), quality=93)  # no exif passed → none written


# ---------- A: 7747 smile · big Thai headline + pink pill word ----------
def cover_a():
    base = SB.photo("IMG_7747.jpeg").convert("RGBA")
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    f1, f2, f3 = F("Kanit-Bold.ttf", 118), F("Kanit-Bold.ttf", 112), F("Prompt-SemiBold.ttf", 44)
    y = 300
    s1 = "นั่งรถไฟนอน"
    d.text(((W - text_w(d, s1, f1)) / 2, y), s1, font=f1, fill=WHITE, anchor="lt", stroke_width=0)
    s2 = "ไปมาเลเซีย"
    w2 = text_w(d, s2, f2) + 2 * 30
    pill(d, (W - w2) / 2, y + 150, s2, f2, bg=PINK, fg=WHITE, padx=30, pady=6)
    s3 = "EP.1  กรุงเทพ → ปาดังเบซาร์"
    d.text(((W - text_w(d, s3, f3)) / 2, y + 330), s3, font=f3, fill=WHITE, anchor="lt")
    sparkle(d, 905, 300, 34)
    sparkle(d, 160, 500, 22)
    shadow_paste(base, lay, blur=16, alpha=0.55)
    return base


# ---------- B: 1619 owner catwalk · tilted sticker pills, white outline, train doodle ----------
def cover_b():
    im = B.frames("IMG_1619.mov", 7.9, 1)[0]
    base = SB.crowd_blur(im).convert("RGBA")
    st = Image.new("RGBA", (980, 420), (0, 0, 0, 0))
    d = ImageDraw.Draw(st)
    f1, f2 = F("Kanit-Bold.ttf", 112), F("Kanit-Bold.ttf", 104)
    s1 = "ข้ามประเทศ"
    x1 = (980 - text_w(d, s1, f1)) / 2
    d.text((x1, 10), s1, font=f1, fill=INK, anchor="lt", stroke_width=12, stroke_fill=WHITE)
    s2 = "ด้วยรถไฟ"
    w2 = text_w(d, s2, f2) + 2 * 32
    x2 = (980 - w2) / 2 - 60
    r, b = pill(d, x2, 168, s2, f2, bg=PINK, fg=WHITE, padx=32, pady=6, outline=WHITE, ow=10)
    train_doodle(d, int(r) + 26, 196, s=0.95)
    st = st.rotate(-4, resample=Image.BICUBIC, expand=True)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    lay.alpha_composite(st, ((W - st.width) // 2, 255))
    d2 = ImageDraw.Draw(lay)
    f3 = F("Kanit-SemiBold.ttf", 40)
    e = "EP.1"
    pill(d2, 110, 640, e, f3, bg=WHITE, fg=INK, padx=24, pady=4)
    shadow_paste(base, lay, blur=14, alpha=0.35)
    return base


# ---------- C: VID owner by the window · lowercase english, clean ----------
def cover_c():
    base = B.frames("VID_25691225084751267.mp4", 3.25, 1, notm=True)[0].convert("RGBA")
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    fi, fs, ft = F("PlayfairDisplay-Italic.ttf", 104), F("PlayfairDisplay-Italic.ttf", 72), F("Prompt-Medium.ttf", 40)
    x = 90
    d.text((x, 330), "bkk", font=fi, fill=WHITE, anchor="ls")
    xa = x + text_w(d, "bkk ", fi)
    d.text((xa, 330), "→", font=fi, fill=PINK, anchor="ls")
    d.text((x, 450), "malaysia", font=fi, fill=WHITE, anchor="ls")
    d.text((x + 6, 545), "by sleeper train", font=fs, fill=WHITE, anchor="ls")
    pill(d, x, 590, "EP.1 · นั่งรถไฟนอน", ft, bg=PINK, fg=WHITE, padx=22, pady=2)
    sparkle(d, 700, 250, 26)
    shadow_paste(base, lay, blur=18, alpha=0.5)
    return base


def main():
    outs = {"A": cover_a(), "B": cover_b(), "C": cover_c()}
    for k, im in outs.items():
        save(im, f"cover-{k}.jpg")
    tw, th = 360, 640
    comp = Image.new("RGB", (tw * 3 + 40, th + 70), "white")
    d = ImageDraw.Draw(comp)
    for i, (k, im) in enumerate(outs.items()):
        t = im.convert("RGB").resize((tw, th), Image.LANCZOS)
        dd = ImageDraw.Draw(t)
        y0, y1 = CROP[1] * th // H, CROP[3] * th // H
        dd.rectangle((1, y0, tw - 2, y1), outline=(0, 230, 120), width=3)
        comp.paste(t, (10 + i * (tw + 10), 60))
        d.text((10 + i * (tw + 10), 10), f"{k}  (green = 3:4 grid crop)", font=F("Kanit-SemiBold.ttf", 28), fill=INK)
    comp.save(os.path.join(HERE, "cover-compare.jpg"), quality=92)


if __name__ == "__main__":
    main()
