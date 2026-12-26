"""EP.1 covers round 4 — "mini vlog" CapCut-template vibe, our own drawing (P..S) + covers-sheet4.jpg
Chunky bouncy title (each letter tilted/offset), thick outline + hard drop shadow, mixed colours, small tag, hand-drawn doodles.
Fonts: Luckiest Guy / Chewy (Apache-2.0), Fredoka / Sniglet (OFL) in office/assets/fonts. Thai: Mali Bold.
No photo filters, strangers soft-blurred, no EXIF. Title inside 3:4 crop, above y 1440, left of x 918.
run: python3 covers4.py [P Q R S]
"""
import math
import os
import random
import re
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build as B  # noqa: E402
import storyboard as SB  # noqa: E402

W, H = 1080, 1920
FD = "/home/user/marketing-dashboard/office/assets/fonts/"
WHITE, BLACK = (255, 255, 255), (30, 24, 28)
YEL, PINK, BLUE, LILAC, MINT = (255, 214, 64), (255, 128, 186), (130, 196, 255), (196, 160, 255), (140, 230, 190)
SAFE_R, SAFE_B, SAFE_T = 918, 1440, 240


def F(n, s, var=None):
    f = ImageFont.truetype(FD + n, s, layout_engine=ImageFont.Layout.RAQM)
    if var:
        f.set_variation_by_name(var)
    return f


THAI_MARK = "\u0e31\u0e34\u0e35\u0e36\u0e37\u0e38\u0e39\u0e3a\u0e47\u0e48\u0e49\u0e4a\u0e4b\u0e4c\u0e4d\u0e4e"


def clusters(s):
    return re.findall(f".[{THAI_MARK}]*", s)


def bouncy(text, font, colors, outline=BLACK, ow=14, shadow=(0, 0, 0), sh_off=(10, 12), seed=1, amp=10, rot=7, track=-6):
    """one word, letters tilted/offset like stickers → RGBA image (tight bbox)"""
    rnd = random.Random(seed)
    tiles = []
    for i, ch in enumerate(clusters(text)):
        if ch == " ":
            tiles.append(None)
            continue
        l, t, r, b = font.getbbox(ch, stroke_width=ow, anchor="ls")
        pad = ow + 40
        tile = Image.new("RGBA", (r - l + 2 * pad, b - t + 2 * pad), (0, 0, 0, 0))
        d = ImageDraw.Draw(tile)
        col = colors[i % len(colors)]
        d.text((pad - l, pad - t), ch, font=font, fill=col, anchor="ls", stroke_width=ow, stroke_fill=outline)
        w0, h0 = tile.size
        tile = tile.rotate(rnd.uniform(-rot, rot), resample=Image.BICUBIC, expand=True)
        # offset from tile top-left to the glyph origin (baseline), after expand
        ox, oy = pad - l + (tile.width - w0) / 2, pad - t + (tile.height - h0) / 2
        tiles.append((tile, int(amp * math.sin(i * 1.7 + seed)), font.getlength(ch), (ox, oy)))
    asc, desc = font.getmetrics()
    total = sum((x[2] if x else font.getlength(" ")) + track for x in tiles) + 2 * (ow + 80)
    canvas = Image.new("RGBA", (int(total) + 120, asc + desc + 2 * (ow + 200)), (0, 0, 0, 0))
    x = ow + 120
    base_y = ow + 200 + asc
    for tl in tiles:
        if tl is None:
            x += font.getlength(" ") + track
            continue
        tile, dy, adv, (ox, oy) = tl
        canvas.alpha_composite(tile, (int(x - ox), int(base_y + dy - oy)))
        x += adv + track
    # hard sticker shadow + soft shadow
    al = canvas.split()[3]
    out = Image.new("RGBA", (canvas.width + 40, canvas.height + 40), (0, 0, 0, 0))
    hard = Image.new("RGBA", canvas.size, shadow + (0,))
    hard.putalpha(al.point(lambda v: int(v * 0.85)))
    softs = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    softs.putalpha(al.filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * 0.35)))
    out.alpha_composite(softs, (sh_off[0] + 4, sh_off[1] + 10))
    out.alpha_composite(hard, sh_off)
    out.alpha_composite(canvas, (0, 0))
    return out.crop(out.getbbox())


def place(base, img, cx, cy, rot=0, name=""):
    if rot:
        img = img.rotate(rot, resample=Image.BICUBIC, expand=True)
    x, y = int(cx - img.width / 2), int(cy - img.height / 2)
    if name:
        bb = img.getbbox()
        box = (x + bb[0], y + bb[1], x + bb[2], y + bb[3])
        assert box[0] >= 0 and box[2] <= SAFE_R + 12 and box[1] >= SAFE_T and box[3] <= SAFE_B, f"{name} {box}"
    base.alpha_composite(img, (x, y))
    return x, y, img.width, img.height


def pill(text, font, bg=WHITE, fg=BLACK, outline=BLACK, ow=5, padx=30, pady=14):
    l, t, r, b = font.getbbox(text, anchor="ls")
    w, h = r - l + 2 * padx, b - t + 2 * pady
    im = Image.new("RGBA", (w + 24, h + 24), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 10, w + 8, h + 10), radius=h // 2, fill=(0, 0, 0, 120))
    d.rounded_rectangle((2, 2, w, h), radius=h // 2, fill=bg, outline=outline, width=ow)
    d.text((2 + padx - l, 2 + pady - t), text, font=font, fill=fg, anchor="ls")
    return im


# ---------------- doodles (hand-drawn look: white fill, dark outline) ----------------
def star(d, cx, cy, r, fill=YEL, line=BLACK, w=5, rot=0):
    pts = []
    for i in range(10):
        a = math.radians(rot) + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.sin(a), cy - rr * math.cos(a)))
    d.polygon(pts, fill=fill)
    d.line(pts + [pts[0]], fill=line, width=w, joint="curve")


def sparkle(d, cx, cy, r, fill=WHITE, line=None, w=4):
    pts = []
    for i in range(8):
        a = i * math.pi / 4
        rr = r if i % 2 == 0 else r * 0.22
        pts.append((cx + rr * math.sin(a), cy - rr * math.cos(a)))
    d.polygon(pts, fill=fill)
    if line:
        d.line(pts + [pts[0]], fill=line, width=w, joint="curve")


def bow(d, cx, cy, s=1.0, fill=WHITE, line=BLACK, w=5):
    k = lambda v: v * s  # noqa: E731
    for sx in (-1, 1):
        loop = [(cx + sx * k(10), cy), (cx + sx * k(60), cy - k(38)), (cx + sx * k(72), cy - k(6)),
                (cx + sx * k(62), cy + k(30)), (cx + sx * k(10), cy + k(4))]
        d.polygon(loop, fill=fill)
        d.line(loop + [loop[0]], fill=line, width=w, joint="curve")
        tail = [(cx + sx * k(6), cy + k(8)), (cx + sx * k(34), cy + k(70)), (cx + sx * k(48), cy + k(60)), (cx + sx * k(14), cy + k(6))]
        d.polygon(tail, fill=fill)
        d.line(tail + [tail[0]], fill=line, width=w, joint="curve")
    d.ellipse((cx - k(14), cy - k(14), cx + k(14), cy + k(16)), fill=fill, outline=line, width=w)


def flower(d, cx, cy, r, petal=WHITE, center=YEL, line=BLACK, w=4):
    for i in range(5):
        a = i * 2 * math.pi / 5
        px, py = cx + r * 0.62 * math.sin(a), cy - r * 0.62 * math.cos(a)
        d.ellipse((px - r * 0.45, py - r * 0.45, px + r * 0.45, py + r * 0.45), fill=petal, outline=line, width=w)
    d.ellipse((cx - r * 0.32, cy - r * 0.32, cx + r * 0.32, cy + r * 0.32), fill=center, outline=line, width=w)


def squiggle(d, x, y, length, amp=8, fill=WHITE, w=6, ang=0):
    pts = []
    for i in range(0, length, 4):
        u = i
        v = amp * math.sin(i / 14)
        pts.append((x + u * math.cos(ang) - v * math.sin(ang), y + u * math.sin(ang) + v * math.cos(ang)))
    d.line(pts, fill=fill, width=w, joint="curve")


def dashes(d, cx, cy, r, n=3, a0=-140, a1=-40, fill=WHITE, w=7):
    """little 'shine' strokes around a word (like hand-drawn emphasis marks)"""
    for i in range(n):
        a = math.radians(a0 + (a1 - a0) * i / max(1, n - 1))
        d.line((cx + r * math.cos(a), cy + r * math.sin(a), cx + (r + 34) * math.cos(a), cy + (r + 34) * math.sin(a)), fill=fill, width=w)


def train_doodle(d, x, y, s=1.0, fill=WHITE, line=BLACK, w=5):
    k = lambda v: int(v * s)  # noqa: E731
    d.rounded_rectangle((x, y, x + k(170), y + k(100)), radius=k(34), fill=fill, outline=line, width=w)
    d.rounded_rectangle((x + k(120), y + k(16), x + k(160), y + k(52)), radius=k(10), fill=BLUE, outline=line, width=w - 1)
    for i in range(2):
        wx = x + k(20 + i * 50)
        d.rounded_rectangle((wx, y + k(18), wx + k(38), y + k(52)), radius=k(9), fill=PINK, outline=line, width=w - 1)
    for cx in (x + k(40), x + k(128)):
        d.ellipse((cx - k(15), y + k(88), cx + k(15), y + k(118)), fill=fill, outline=line, width=w)
    d.line((x - k(14), y + k(124), x + k(186), y + k(124)), fill=line, width=w)
    for i in range(6):  # track sleepers
        tx = x - k(6) + i * k(36)
        d.line((tx, y + k(124), tx - k(8), y + k(140)), fill=line, width=w - 1)
    d.line((x + k(60), y, x + k(60), y - k(22)), fill=line, width=w)  # pantograph
    d.line((x + k(40), y - k(22), x + k(80), y - k(22)), fill=line, width=w)


def save(im, k):
    im.convert("RGB").save(os.path.join(HERE, f"cover-{k}.jpg"), quality=93)


# ---------------- P · MINI / VLOG over the owner walking ----------------
def cover_p():
    base = B.zoom(SB.crowd_blur(B.frames("IMG_1619.mov", 7.9, 1)[0]), 1.18, 640, 1000).convert("RGBA")
    fl = F("LuckiestGuy-Regular.ttf", 210)
    t1 = bouncy("MINI", fl, [WHITE], seed=3, amp=12)
    t2 = bouncy("VLOG", fl, [YEL], seed=5, amp=12)
    place(base, t1, 470, 820, rot=-5, name="P1")
    place(base, t2, 480, 1010, rot=-5, name="P2")
    tag = pill("EP.1 · MALAYSIA BY TRAIN", F("Fredoka-Variable.ttf", 40, b"Bold"), bg=BLACK, fg=WHITE, outline=WHITE, ow=4)
    place(base, tag, 560, 1160, rot=-5, name="Ptag")
    d = ImageDraw.Draw(base)
    star(d, 140, 700, 40, rot=12)
    sparkle(d, 830, 700, 34)
    sparkle(d, 870, 1120, 22)
    return base


# ---------------- Q · TRAVEL / VLOG collage ----------------
def cover_q():
    cells = [ImageOps.fit(B.frames("IMG_7789.mov", 4.2, 1)[0], (540, 960), Image.LANCZOS, centering=(0.62, 0.55)),
             ImageOps.fit(B.frames("IMG_7766.mov", 1.1, 1)[0], (540, 960), Image.LANCZOS, centering=(0.5, 0.5)),
             ImageOps.fit(B.frames("IMG_7753.mov", 0.267, 1)[0], (540, 960), Image.LANCZOS, centering=(0.5, 0.45)),
             ImageOps.fit(SB.photo("IMG_7747.jpeg"), (540, 960), Image.LANCZOS, centering=(0.42, 0.62))]
    base = Image.new("RGBA", (W, H), WHITE + (255,))
    for i, c in enumerate(cells):
        base.paste(c, ((i % 2) * 540, (i // 2) * 960))
    d = ImageDraw.Draw(base)
    d.line((540, 0, 540, H), fill=WHITE, width=8)
    d.line((0, 960, W, 960), fill=WHITE, width=8)
    fc = F("Chewy-Regular.ttf", 200)
    t1 = bouncy("TRAVEL", fc, [YEL], outline=BLACK, ow=12, seed=2, amp=10, track=-4)
    t2 = bouncy("VLOG", fc, [PINK], outline=BLACK, ow=12, seed=7, amp=10, track=-4)
    place(base, t1, 470, 760, rot=-4, name="Q1")
    place(base, t2, 470, 940, rot=-4, name="Q2")
    tag = pill("bangkok → malaysia by sleeper train", F("Prompt-Medium.ttf", 32), bg=WHITE, fg=BLACK, outline=BLACK, ow=4, padx=26, pady=12)
    place(base, tag, 465, 1090, rot=-4, name="Qtag")
    d = ImageDraw.Draw(base)
    bow(d, 770, 640, s=1.0)
    star(d, 120, 640, 36, fill=WHITE, rot=8)
    star(d, 840, 1010, 28, fill=YEL, rot=-10)
    return base


# ---------------- R · a trip to / malaysia over the window ----------------
def cover_r():
    base = B.frames("VID_25691225084751267.mp4", 3.25, 1, notm=True)[0].convert("RGBA")
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ds = ImageDraw.Draw(lay)
    fsc = F("DancingScript-Bold.ttf", 120)
    ds.text((110, 470), "a trip to", font=fsc, fill=WHITE, anchor="ls", stroke_width=6, stroke_fill=(255, 150, 200))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh.putalpha(lay.split()[3].filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * 0.35)))
    base.alpha_composite(sh, (0, 6))
    base.alpha_composite(lay)
    t = bouncy("malaysia", F("Fredoka-Variable.ttf", 196, b"Bold"), [PINK, YEL, BLUE, LILAC, MINT], outline=WHITE, ow=14,
               shadow=(255, 120, 175), sh_off=(8, 10), seed=4, amp=9, rot=6, track=-8)
    place(base, t, 450, 620, rot=-4, name="R1")
    tag = pill("Train edition · EP.1", F("Fredoka-Variable.ttf", 38, b"SemiBold"), bg=(255, 228, 240), fg=(160, 40, 100), outline=WHITE, ow=5)
    place(base, tag, 420, 780, rot=-4, name="Rtag")
    d = ImageDraw.Draw(base)
    flower(d, 820, 410, 46, petal=WHITE, center=YEL, line=(255, 140, 190), w=4)
    star(d, 110, 720, 30, fill=WHITE, line=(255, 140, 190), rot=10)
    sparkle(d, 860, 560, 24)
    return base


# ---------------- S · Thai bouncy over the pout photo ----------------
def cover_s():
    base = SB.photo("IMG_7745.jpeg").convert("RGBA")
    fm = F("Mali-Bold.ttf", 150)
    t1 = bouncy("นั่งรถไฟ", fm, [PINK], outline=WHITE, ow=16, shadow=(150, 40, 90), seed=6, amp=8, rot=5, track=-2)
    t2 = bouncy("ไปมาเลเซีย", fm, [YEL], outline=WHITE, ow=16, shadow=(150, 40, 90), seed=8, amp=8, rot=5, track=-2)
    place(base, t1, 450, 430, rot=-4, name="S1")
    place(base, t2, 455, 625, rot=-4, name="S2")
    tag = pill("EP.1", F("Fredoka-Variable.ttf", 42, b"Bold"), bg=WHITE, fg=(200, 50, 120), outline=(255, 128, 186), ow=5)
    x, y, w_, h_ = place(base, tag, 260, 770, rot=-4, name="Stag")
    d = ImageDraw.Draw(base)
    train_doodle(d, 745, 300, s=0.8)
    sparkle(d, 860, 560, 26)
    star(d, 120, 900, 26, fill=YEL, line=WHITE, w=4, rot=10)
    return base


STY = [("P", "MINI VLOG", cover_p), ("Q", "TRAVEL VLOG collage", cover_q), ("R", "a trip to malaysia", cover_r), ("S", "Thai bouncy", cover_s)]


def main(only=None):
    outs = []
    for k, name, fn in STY:
        p = os.path.join(HERE, f"cover-{k}.jpg")
        if only and k not in only and os.path.exists(p):
            outs.append((k, name, Image.open(p).convert("RGB")))
            continue
        im = fn()
        save(im, k)
        outs.append((k, name, im.convert("RGB")))
        print(k, "ok", flush=True)
    tw, th = 360, 640
    sheet = Image.new("RGB", (4 * tw + 5 * 16, th + 76), WHITE)
    d = ImageDraw.Draw(sheet)
    for i, (k, name, im) in enumerate(outs):
        x = 16 + i * (tw + 16)
        t = im.resize((tw, th), Image.LANCZOS).convert("RGBA")
        g = Image.new("RGBA", t.size, (0, 0, 0, 0))
        ImageDraw.Draw(g).rectangle((1, 240 * th // H, tw - 2, 1680 * th // H), outline=(0, 220, 120, 110), width=2)
        t.alpha_composite(g)
        sheet.paste(t.convert("RGB"), (x, 60))
        d.text((x, 44), f"{k} · {name}", font=F("Kanit-SemiBold.ttf", 28), fill=BLACK, anchor="ls")
    sheet.save(os.path.join(HERE, "covers-sheet4.jpg"), quality=92)


if __name__ == "__main__":
    main(set(sys.argv[1:]) or None)
