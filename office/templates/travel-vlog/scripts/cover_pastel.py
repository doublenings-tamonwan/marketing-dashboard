"""ปกแนว "a trip to ..." พาสเทลเด้ง (ปก R ที่เจ้าของช่องเลือก 26 ธ.ค. 2026 · มาเลเซีย EP.1)
ตัวเขียน (Dancing Script) บรรทัดเล็ก + คำใหญ่ตัวอ้วนกลมหลายสีพาสเทล ขอบขาว ตัวเด้ง (Fredoka) + ป้ายชมพู + ดอกไม้/ดาว/วิ้ง
ไม่ใส่ฟิลเตอร์รูป · ไม่มี EXIF · ตัวหนังสืออยู่ในกรอบ 3:4 กลางจอ ไม่ลงล่าง 25% / ขวา 15% (เช็กอัตโนมัติ)

ใช้:
  python3 -I office/templates/travel-vlog/scripts/cover_pastel.py <รูป.jpg|คลิป.mp4> <out.jpg> \
      --t 3.25 --small "a trip to" --big "malaysia" --tag "Train edition · EP.1" [--y 470] [--x 110]
  ตัวอย่าง EP.2:  ... --small "a trip to" --big "penang" --tag "Island edition · EP.2"
  คำไทย: --big ใช้ได้ (สลับฟอนต์เป็น Mali Bold อัตโนมัติ)
รูปต้องเป็นเฟรมที่คมและเจ้าของช่องดูดี (ช็อตหน้าอยู่ครึ่งล่าง เว้นที่ว่างด้านบนให้ตัวหนังสือ)
คนแปลกหน้าในรูปต้องเบลอก่อน (scripts/blur.py หรือ storyboard.py crowd_blur)
"""
import argparse, math, os, random, re, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

W, H = 1080, 1920
FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "assets", "fonts") + "/"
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




def load(path, t):
    if path.lower().endswith((".jpg", ".jpeg", ".png", ".heic")):
        im = ImageOps.exif_transpose(Image.open(path))
    else:
        out = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", path, "-frames:v", "1", "-f", "image2pipe",
                              "-vcodec", "png", "-"], capture_output=True, check=True).stdout
        import io
        im = Image.open(io.BytesIO(out))
    return ImageOps.fit(im.convert("RGB"), (W, H), Image.LANCZOS, centering=(0.5, 0.5)).convert("RGBA")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("out")
    ap.add_argument("--t", type=float, default=0.0)
    ap.add_argument("--small", default="a trip to")
    ap.add_argument("--big", default="malaysia")
    ap.add_argument("--tag", default="Train edition · EP.1")
    ap.add_argument("--x", type=int, default=110)
    ap.add_argument("--y", type=int, default=470)
    a = ap.parse_args()
    base = load(a.src, a.t)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(lay).text((a.x, a.y), a.small, font=F("DancingScript-Bold.ttf", 120), fill=WHITE, anchor="ls",
                             stroke_width=6, stroke_fill=(255, 150, 200))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh.putalpha(lay.split()[3].filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * 0.35)))
    base.alpha_composite(sh, (0, 6)); base.alpha_composite(lay)
    thai = bool(re.search("[\u0e00-\u0e7f]", a.big))
    fnt = F("Mali-Bold.ttf", 170) if thai else F("Fredoka-Variable.ttf", 196, b"Bold")
    big = bouncy(a.big, fnt, [PINK, YEL, BLUE, LILAC, MINT], outline=WHITE, ow=14, shadow=(255, 120, 175),
                 sh_off=(8, 10), seed=4, amp=9, rot=6, track=-8)
    scale = min(1.0, 780 / big.width)
    if scale < 1:
        big = big.resize((int(big.width * scale), int(big.height * scale)), Image.LANCZOS)
    place(base, big, 450, a.y + 150, rot=-4, name="big")
    tag = pill(a.tag, F("Fredoka-Variable.ttf", 38, b"SemiBold"), bg=(255, 228, 240), fg=(160, 40, 100), outline=WHITE, ow=5)
    place(base, tag, 420, a.y + 310, rot=-4, name="tag")
    d = ImageDraw.Draw(base)
    flower(d, 820, a.y - 60, 46, petal=WHITE, center=YEL, line=(255, 140, 190), w=4)
    star(d, 110, a.y + 250, 30, fill=WHITE, line=(255, 140, 190), rot=10)
    sparkle(d, 860, a.y + 90, 24)
    base.convert("RGB").save(a.out, quality=93)  # PIL ไม่คัดลอก EXIF
    print("saved", a.out)


if __name__ == "__main__":
    main()
