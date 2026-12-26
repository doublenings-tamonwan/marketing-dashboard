"""EP.1 covers round 3 — 8 distinct styles G..N + covers-sheet3.jpg (4x2, light 3:4 guide)
Pretty photo first, little text, ≤2 fonts, ≤1 doodle. Photos untouched (no filter); strangers soft-blurred; no EXIF.
Text kept inside the 3:4 grid crop (y 240–1680), above y 1440 (bottom 25%) and left of x 918 (right 15%).
run: python3 covers3.py [G H ...]   (no args = all)
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build as B  # noqa: E402
import storyboard as SB  # noqa: E402

W, H = 1080, 1920
FD = "/home/user/marketing-dashboard/office/assets/fonts/"
WHITE, INK, PINK = (255, 255, 255), (28, 22, 26), (255, 110, 170)
SAFE_R, SAFE_B = 918, 1440


def F(n, s):
    return ImageFont.truetype(FD + n, s, layout_engine=ImageFont.Layout.RAQM)


def tw(f, s, spacing=0):
    d = ImageDraw.Draw(Image.new("L", (1, 1)))
    return d.textlength(s, font=f) + spacing * max(0, len(s) - 1)


def spaced(d, xy, s, f, fill, sp, anchor="ls"):
    x, y = xy
    for ch in s:
        d.text((x, y), ch, font=f, fill=fill, anchor=anchor)
        x += d.textlength(ch, font=f) + sp


def soft(base, lay, blur=10, a=0.45):
    """composite text layer with a soft drop shadow (no hard outline)"""
    base = base.convert("RGBA")
    sh = Image.new("RGBA", lay.size, (0, 0, 0, 0))
    sh.putalpha(lay.split()[3].filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * a)))
    base.alpha_composite(sh, (0, 3))
    base.alpha_composite(lay)
    return base


def check_box(name, box):
    x0, y0, x1, y1 = box
    assert x1 <= SAFE_R and y1 <= SAFE_B and y0 >= 240, f"{name}: text box {box} outside safe area"


def photo_crop(src, box):
    """upright full-res photo crop (box must be 9:16) → 1080x1920"""
    im = ImageOps.exif_transpose(Image.open(SB.D + src)).convert("RGB")
    return im.crop(box).resize((W, H), Image.LANCZOS)


def owner_walk():
    return SB.crowd_blur(B.frames("IMG_1619.mov", 7.9, 1)[0])


def train(t):
    return B.frames("IMG_7789.mov", t, 1)[0]


def vid():
    return B.frames("VID_25691225084751267.mp4", 3.25, 1, notm=True)[0]


def sign7732():
    return ImageOps.exif_transpose(Image.open(SB.D + "IMG_7732.jpeg")).convert("RGB").crop((800, 1900, 6048, 6400))


# ---------------- G · minimal aesthetic ----------------
def cover_g():
    base = B.zoom(owner_walk(), 1.2, 640, 1060)       # owner bigger, crowd stays soft
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    f, f2 = F("PlayfairDisplay-Italic.ttf", 70), F("Prompt-Medium.ttf", 30)
    s, s2 = "bangkok to malaysia", "นั่งรถไฟนอน  ·  EP.1"
    cx = W / 2 - 120
    d.text((cx - tw(f, s) / 2, 380), s, font=f, fill=INK, anchor="ls")      # ink on the bright ceiling = calm, readable
    d.text((cx - tw(f2, s2) / 2, 436), s2, font=f2, fill=INK, anchor="ls")
    check_box("G", (cx - tw(f, s) / 2, 320, cx + tw(f, s) / 2, 450))
    return soft(base, lay, blur=14, a=0.10)


# ---------------- H · magazine (head over masthead) ----------------
def cover_h():
    base = photo_crop("IMG_7747.jpeg", (875, 1255, 4655, 7975))
    from rembg import new_session, remove
    m = remove(base, session=new_session("u2net_human_seg"), only_mask=True).filter(ImageFilter.GaussianBlur(1.5))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    f = F("Fraunces-Bold.ttf", 246)
    s = "TRAIN"
    w = tw(f, s, spacing=-6)
    spaced(d, (70, 548), s, f, (255, 255, 255, 255), -6)
    out = soft(base, lay, blur=16, a=0.30)
    person = base.convert("RGBA")
    person.putalpha(m)
    out.alpha_composite(person)               # her head sits in front of the masthead
    top = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dt = ImageDraw.Draw(top)
    spaced(dt, (78, 296), "EP.01  ·  BKK → PADANG BESAR", F("Prompt-Medium.ttf", 30), WHITE, 3)
    dt.line((78, 318, 520, 318), fill=WHITE, width=2)
    check_box("H", (70, 262, 70 + w, 570))
    return soft(out, top, blur=8, a=0.45)


# ---------------- I · film / disposable ----------------
def cover_i():
    bg = Image.new("RGB", (W, H), (18, 16, 15))
    d = ImageDraw.Draw(bg)
    for y in range(40, H, 96):
        for x in (26, W - 66):
            d.rounded_rectangle((x, y, x + 40, y + 56), radius=8, fill=(236, 230, 220))
    ph = SB.photo("IMG_7745.jpeg").crop((60, 220, 1020, 1840)).resize((880, 1485), Image.LANCZOS)
    bg.paste(ph, (100, 180))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(lay).text((680, 1400), "'26 12 18", font=F("Kanit-Medium.ttf", 54), fill=(255, 140, 44, 255), anchor="rs")
    out = bg.convert("RGBA")
    glow = Image.new("RGBA", (W, H), (255, 100, 20, 0))
    glow.putalpha(lay.split()[3].filter(ImageFilter.GaussianBlur(7)).point(lambda v: int(v * 0.6)))
    out.alpha_composite(glow)
    out.alpha_composite(lay)
    check_box("I", (420, 1350, 680, 1405))
    return out


# ---------------- J · train ticket ----------------
def ticket():
    cw, ch = 820, 390
    c = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    d = ImageDraw.Draw(c)
    d.rounded_rectangle((0, 0, cw - 1, ch - 1), radius=26, fill=(251, 246, 236, 255))
    stub = 600
    for y in range(34, ch - 24, 26):
        d.ellipse((stub - 5, y, stub + 5, y + 10), fill=(205, 196, 182, 255))
    for cy in (0, ch):
        d.ellipse((stub - 26, cy - 26, stub + 26, cy + 26), fill=(0, 0, 0, 0))
    fa, fb = F("Prompt-Medium.ttf", 24), F("Fraunces-Bold.ttf", 66)
    grey = (150, 122, 124)
    spaced(d, (44, 70), "BOARDING PASS  ·  SLEEPER", fa, grey, 3)
    d.text((44, 170), "BANGKOK", font=fb, fill=INK, anchor="ls")
    d.text((44 + d.textlength("BANGKOK", font=fb) + 20, 162), "→", font=F("Prompt-Medium.ttf", 58), fill=PINK, anchor="ls")
    d.text((44, 258), "PADANG BESAR", font=fb, fill=INK, anchor="ls")
    d.line((44, 298, 560, 298), fill=(222, 212, 198), width=2)
    spaced(d, (44, 346), "TRAIN 45   ·   EP.01", F("Prompt-Medium.ttf", 30), (120, 100, 104), 2)
    cx = (stub + cw) / 2
    d.text((cx, 170), "45", font=F("Fraunces-Bold.ttf", 104), fill=PINK, anchor="ms")
    d.text((cx, 214), "TRAIN", font=fa, fill=grey, anchor="ms")
    d.text((cx, 330), "SEAT 2ND", font=fa, fill=grey, anchor="ms")
    return c


def cover_j():
    base = train(4.2).convert("RGBA")
    t = ticket().rotate(4, resample=Image.BICUBIC, expand=True)
    sh = Image.new("RGBA", t.size, (0, 0, 0, 0))
    sh.putalpha(t.split()[3].filter(ImageFilter.GaussianBlur(18)).point(lambda v: int(v * 0.45)))
    x, y = 50, 290
    base.alpha_composite(sh, (x + 6, y + 18))
    base.alpha_composite(t, (x, y))
    check_box("J", (x, y, x + t.width - 30, y + t.height))
    return base


# ---------------- K · bold Thai headline ----------------
def cover_k():
    base = vid()
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    f = F("Kanit-Bold.ttf", 196)
    d.text((70, 520), "ข้าม", font=f, fill=WHITE, anchor="ls")
    d.text((70, 740), "ประเทศ", font=f, fill=PINK, anchor="ls")
    w = max(tw(f, "ข้าม"), tw(f, "ประเทศ"))
    check_box("K", (70, 300, 70 + w, 760))
    return soft(base, lay, blur=14, a=0.40)


# ---------------- L · cinematic letterbox ----------------
def cover_l():
    fr = train(3.3)
    band_h = 860
    y0 = (H - band_h) // 2
    out = Image.new("RGB", (W, H), (0, 0, 0))
    out.paste(fr.crop((0, 1020 - band_h // 2 - 60, W, 1020 + band_h // 2 - 60)), (0, y0))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    ft, fe = F("Prompt-Medium.ttf", 46), F("PlayfairDisplay-Italic.ttf", 40)
    s, se = "ไปมาเลเซียด้วยรถไฟนอน", "a sleeper train to the border  —  ep. 1"
    w = tw(ft, s)
    d.text(((W - w) / 2, y0 + band_h - 70), s, font=ft, fill=WHITE, anchor="ls")
    d.text(((W - tw(fe, se)) / 2, y0 - 60), se, font=fe, fill=(225, 222, 215), anchor="ls")
    check_box("L", ((W - tw(fe, se)) / 2, y0 - 100, (W + tw(fe, se)) / 2, y0 + band_h - 60))
    return soft(out, lay, blur=6, a=0.7)


# ---------------- M · window diary (handwritten) ----------------
def cover_m():
    base = photo_crop("IMG_7747.jpeg", (420, 700, 4320, 7633))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    fh, ft = F("DancingScript-Bold.ttf", 104), F("Mali-Bold.ttf", 46)
    d.text((80, 410), "next stop:", font=fh, fill=WHITE, anchor="ls")
    d.text((150, 530), "malaysia", font=fh, fill=WHITE, anchor="ls")
    d.text((160, 600), "สวัสดีมาเลเซีย", font=ft, fill=WHITE, anchor="ls")
    hx, hy = 150 + tw(fh, "malaysia") + 34, 470       # the one doodle: hand-drawn heart
    pts = [(hx + 1.4 * 16 * math.sin(t) ** 3, hy - 1.4 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)))
           for t in np.linspace(0, 2 * math.pi, 80)]
    d.line(pts, fill=PINK, width=6, joint="curve")
    check_box("M", (80, 320, hx + 30, 610))
    return soft(base, lay, blur=12, a=0.50)


# ---------------- N · photo-booth strip ----------------
def cover_n():
    sw, fw, fh, gap = 500, 440, 330, 18
    frames = [ImageOps.fit(train(4.2), (fw, fh), Image.LANCZOS, centering=(0.6, 0.55)),
              ImageOps.fit(sign7732(), (fw, fh), Image.LANCZOS),
              ImageOps.fit(SB.photo("IMG_7747.jpeg"), (fw, fh), Image.LANCZOS, centering=(0.38, 0.44)),
              ImageOps.fit(SB.photo("IMG_7745.jpeg"), (fw, fh), Image.LANCZOS, centering=(0.38, 0.44))]
    strip = Image.new("RGB", (sw, 110 + 4 * fh + 3 * gap + 40), WHITE)
    for i, fr in enumerate(frames):
        strip.paste(fr, (30, 110 + i * (fh + gap)))
    ds = ImageDraw.Draw(strip)
    fc = F("PlayfairDisplay-Italic.ttf", 40)
    s = "bkk to padang besar"
    ds.text(((sw - tw(fc, s)) / 2, 78), s, font=fc, fill=INK, anchor="ls")
    strip = strip.convert("RGBA").rotate(-3, resample=Image.BICUBIC, expand=True)
    o = Image.new("RGBA", (W, H), (246, 242, 236, 255))
    sh = Image.new("RGBA", strip.size, (0, 0, 0, 0))
    sh.putalpha(strip.split()[3].filter(ImageFilter.GaussianBlur(20)).point(lambda v: int(v * 0.30)))
    x, top = (W - strip.width) // 2 - 60, 200
    o.alpha_composite(sh, (x + 10, top + 24))
    o.alpha_composite(strip, (x, top))
    fk = F("PlayfairDisplay-Italic.ttf", 44)
    ImageDraw.Draw(o).text((x + strip.width + 24, 1010), "ep. 1", font=fk, fill=INK, anchor="ls")
    check_box("N", (x, top + 45, x + strip.width + 24 + tw(fk, "ep. 1"), 1020))
    return o


STYLES = [("G", "minimal aesthetic", cover_g), ("H", "magazine cover", cover_h), ("I", "film / disposable", cover_i),
          ("J", "train ticket", cover_j), ("K", "bold Thai headline", cover_k), ("L", "cinematic", cover_l),
          ("M", "window diary", cover_m), ("N", "photo strip", cover_n)]


def main(only=None):
    outs = []
    for k, name, fn in STYLES:
        p = os.path.join(HERE, f"cover-{k}.jpg")
        if only and k not in only and os.path.exists(p):
            outs.append((k, name, Image.open(p).convert("RGB")))
            continue
        im = fn().convert("RGB")
        im.save(p, quality=93)
        outs.append((k, name, im))
        print(k, "ok", flush=True)
    tw_, th = 300, 533
    sheet = Image.new("RGB", (4 * tw_ + 5 * 16, 2 * (th + 56) + 16), WHITE)
    d = ImageDraw.Draw(sheet)
    for i, (k, name, im) in enumerate(outs):
        x, y = 16 + (i % 4) * (tw_ + 16), 16 + (i // 4) * (th + 56)
        t = im.resize((tw_, th), Image.LANCZOS).convert("RGBA")
        g = Image.new("RGBA", t.size, (0, 0, 0, 0))
        ImageDraw.Draw(g).rectangle((1, 240 * th // H, tw_ - 2, 1680 * th // H), outline=(0, 220, 120, 110), width=2)
        t.alpha_composite(g)
        sheet.paste(t.convert("RGB"), (x, y + 44))
        d.text((x, y + 30), f"{k} · {name}", font=F("Kanit-SemiBold.ttf", 26), fill=INK, anchor="ls")
    sheet.save(os.path.join(HERE, "covers-sheet3.jpg"), quality=92)


if __name__ == "__main__":
    main(set(sys.argv[1:]) or None)
