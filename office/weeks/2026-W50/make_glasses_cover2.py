"""ปกคลิปแว่น v2 (หยุดนิ้ว) — 2 แบบให้เลือก
A: ภาพเต็มจอเกาะเฮ ฟ้าน้ำทะเลสด + วงกลมวาดมือรอบแว่น + หัวข้อใหญ่ + โพลารอยด์เล็กมุมล่าง (บอกใบ้ว่ามีหลายที่)
B: หน้าใกล้ใส่แว่นเต็มจอ + "1 แว่น 6 ที่" ตัวใหญ่มาก
ใช้: python3 make_glasses_cover2.py <out_dir> <beach_x4.png> <smore.jpg> <thumb1> <thumb2> <thumb3>"""
import math, os, sys
from PIL import Image, ImageDraw, ImageFilter, ImageOps
sys.path.insert(0, os.path.dirname(__file__))
from make_shirt_slides import font, PILL_BG, PILL_FG

W, H = 1080, 1920
PINK = (255, 92, 150)

def crop_to(im, cx, cy, scale, ax, ay):
    """ตัดภาพให้จุด (cx,cy) ในต้นฉบับไปอยู่ที่ (ax,ay) บนจอ ขนาด scale"""
    cw, ch = W / scale, H / scale
    x0 = min(max(cx - ax / scale, 0), im.width - cw); y0 = min(max(cy - ay / scale, 0), im.height - ch)
    return im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.LANCZOS).convert("RGBA"), \
           ((cx - x0) * scale, (cy - y0) * scale)

def big_text(im, xy, t, size, fill="white", stroke=(30, 20, 40), sw=6):
    f = font("Prompt-SemiBold.ttf", size)
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((xy[0], xy[1] + 8), t, font=f, fill=(0, 0, 0, 160), anchor="mm")
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)))
    ImageDraw.Draw(im).text(xy, t, font=f, fill=fill, anchor="mm", stroke_width=sw, stroke_fill=stroke)

def pill(im, cy, t, size):
    d = ImageDraw.Draw(im); f = font("Prompt-SemiBold.ttf", size)
    tw = d.textlength(t, font=f); h = size * 1.55
    d.rounded_rectangle((W / 2 - tw / 2 - size * 0.6, cy - h / 2, W / 2 + tw / 2 + size * 0.6, cy + h / 2), radius=h / 2, fill=PILL_BG)
    d.text((W / 2, cy), t, font=f, fill=PILL_FG, anchor="mm")

def scribble_circle(im, cx, cy, rx, ry, color=PINK, w=12):
    """วงกลมวาดมือ (หมุนเกิน 1 รอบนิด ๆ) รอบแว่น"""
    d = ImageDraw.Draw(im)
    pts = []
    for i in range(0, 400):
        a = math.radians(-160 + i * 0.95)
        wob = 1 + 0.05 * math.sin(i / 23)
        pts.append((cx + rx * wob * math.cos(a), cy + ry * wob * math.sin(a) + i * 0.04))
    d.line(pts, fill=color, width=w, joint="curve")

def arrow(im, x0, y0, x1, y1, color=PINK, w=12):
    d = ImageDraw.Draw(im)
    pts = [(x0 + (x1 - x0) * t + 30 * math.sin(t * math.pi), y0 + (y1 - y0) * t) for t in [i / 30 for i in range(31)]]
    d.line(pts, fill=color, width=w, joint="curve")
    ang = math.atan2(y1 - pts[-3][1], x1 - pts[-3][0])
    for s in (-1, 1):
        a = ang + math.pi + s * 0.5
        d.line([(x1, y1), (x1 + 50 * math.cos(a), y1 + 50 * math.sin(a))], fill=color, width=w)

def mini_polaroid(path, w, ang):
    p = ImageOps.fit(ImageOps.exif_transpose(Image.open(path)).convert("RGB"), (w, int(w * 1.25)), centering=(0.5, 0.35))
    m = 12
    c = Image.new("RGBA", (p.width + 2 * m, p.height + m + 40), (255, 255, 255, 255)); c.paste(p, (m, m))
    pad = 30
    s = Image.new("RGBA", (c.width + 2 * pad, c.height + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(s).rectangle((pad + 5, pad + 10, pad + c.width + 5, pad + c.height + 10), fill=(0, 0, 0, 90))
    s = s.filter(ImageFilter.GaussianBlur(10)); s.alpha_composite(c, (pad, pad))
    return s.rotate(ang, resample=Image.BICUBIC, expand=True)

def grid_preview(im, out):
    im.convert("RGB").crop((0, 240, W, 1680)).resize((540, 720)).save(out)

def main():
    out, beach, smore, *thumbs = sys.argv[1:]
    os.makedirs(out, exist_ok=True)
    # A
    b = Image.open(beach).convert("RGB")
    A, (gx, gy) = crop_to(b, 1428, 2504, 0.62, 520, 980)
    big_text(A, (W / 2, 400), "แว่นอันนี้", 150)
    pill(A, 565, "ไปมาแล้วกี่ที่?", 84)
    scribble_circle(A, gx, gy, 175, 95)
    arrow(A, 880, 680, gx + 120, gy - 95)
    for i, (t, ang, x, y) in enumerate(zip(thumbs, (-10, 6, -4), (690, 840, 960), (1430, 1360, 1480))):
        c = mini_polaroid(t, 150, ang)
        A.alpha_composite(c, (int(x - c.width / 2), int(y - c.height / 2)))
    A.convert("RGB").save(f"{out}/cover-A.png"); grid_preview(A, f"{out}/cover-A-grid.jpg")
    # B
    s = ImageOps.exif_transpose(Image.open(smore)).convert("RGB")
    B, (gx, gy) = crop_to(s, 997, 1478, 1.45, 540, 860)
    dark = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(dark)
    for y in range(0, 700): dd.line([(0, y), (W, y)], fill=(0, 0, 0, int(120 * (1 - y / 700))))
    B.alpha_composite(dark)
    big_text(B, (W / 2, 360), "1 แว่น", 170)
    big_text(B, (W / 2, 560), "6 ที่ 2 ประเทศ", 112, fill=PILL_BG, stroke=(90, 10, 45))
    scribble_circle(B, gx - 75, gy + 5, 260, 125)
    B.convert("RGB").save(f"{out}/cover-B.png"); grid_preview(B, f"{out}/cover-B-grid.jpg")
    print("ok")

if __name__ == "__main__":
    main()
