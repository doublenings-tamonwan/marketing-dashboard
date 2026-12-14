"""ฉากแบบ "พิมพ์เขียว" (blueprint) สำหรับซีรีส์ "ไอทีไม่ได้มีแค่ Dev" — แยกหน้าตาจาก "ออฟฟิศนี้มีบั๊ก" (ห้องไอโซเมตริกพาสเทล)
พื้นกรมท่าตารางเส้นขาว + ลายเส้นแผนผังระบบจาง ๆ + วงไฟสีประจำตำแหน่งใต้ตัวละคร + โต๊ะ/จอแบบเส้นขาว
ใช้: ใน plan.json ระดับบนสุดใส่ "look": "blueprint" · ต่อฉากใส่ "accent": "po|pm|ba|sa|dev|me" (สีวงไฟ) ได้
คืน (bg, fg, spots) รูปแบบเดียวกับ iso_room.build_room — spots: grad, me, row, screen
"""
import math
import random

from PIL import Image, ImageDraw, ImageFilter

W, H = 1080, 1920
NAVY = (30, 46, 92)
NAVY2 = (20, 32, 70)
INKL = (70, 58, 66)
WHITE = (255, 255, 255)
ACCENT = {  # สีประจำตำแหน่ง (เข้ากับเสื้อผ้าตัวละครใน team.py)
    "po": (240, 186, 70), "pm": (232, 80, 100), "ba": (120, 214, 190), "sa": (100, 150, 235),
    "dev": (255, 150, 200), "me": (255, 150, 200), "team": (190, 160, 255),
}


def _grad():
    g = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(g)
    for y in range(H):
        k = y / H
        d.line((0, y, W, y), fill=tuple(int(NAVY[i] * (1 - k) + NAVY2[i] * k) for i in range(3)) + (255,))
    over = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    o = ImageDraw.Draw(over)
    for x in range(0, W + 1, 60):
        o.line((x, 0, x, H), fill=(255, 255, 255, 46 if x % 240 == 0 else 20), width=2 if x % 240 == 0 else 1)
    for y in range(0, H + 1, 60):
        o.line((0, y, W, y), fill=(255, 255, 255, 46 if y % 240 == 0 else 20), width=2 if y % 240 == 0 else 1)
    # ลายเส้นแผนผังจาง ๆ (กล่อง → ลูกศร → กล่อง, วงเล็บปีกกา, เฟือง)
    rnd = random.Random(7)
    a = (255, 255, 255, 60)
    for (x, y) in ((70, 1500), (640, 1620), (120, 260), (760, 300)):
        o.rounded_rectangle((x, y, x + 120, y + 70), radius=10, outline=a, width=3)
        o.line((x + 130, y + 35, x + 200, y + 35), fill=a, width=3)
        o.polygon([(x + 200, y + 25), (x + 216, y + 35), (x + 200, y + 45)], fill=a)
        o.rounded_rectangle((x + 222, y, x + 342, y + 70), radius=10, outline=a, width=3)
    for (cx, cy, r) in ((960, 1480, 34), (90, 820, 26)):
        o.ellipse((cx - r, cy - r, cx + r, cy + r), outline=a, width=3)
        for k in range(8):
            t = k * math.pi / 4
            o.line((cx + r * math.cos(t), cy + r * math.sin(t), cx + (r + 12) * math.cos(t), cy + (r + 12) * math.sin(t)),
                   fill=a, width=5)
    for _ in range(40):  # จุดดาวเล็ก ๆ
        x, y = rnd.randint(0, W), rnd.randint(0, H)
        o.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(255, 255, 255, rnd.randint(40, 110)))
    g.alpha_composite(over)
    return g


def _spot(d, cx, cy, rx, col):
    """วงไฟสีประจำตำแหน่งใต้เท้า (วงรีซ้อน 2 ชั้น)"""
    d.ellipse((cx - rx - 26, cy - rx * 0.32 - 10, cx + rx + 26, cy + rx * 0.32 + 10), fill=col + (70,))
    d.ellipse((cx - rx, cy - rx * 0.32, cx + rx, cy + rx * 0.32), fill=col + (255,), outline=WHITE, width=6)


def build(kind="desk", n_cows=3, accent="me"):
    grad = _grad()
    bg = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    fg = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d, f = ImageDraw.Draw(bg), ImageDraw.Draw(fg)
    col = ACCENT.get(accent, ACCENT["me"])
    sp = {"grad": grad}
    if kind == "screen":
        x0, y0, x1, y1 = 90, 420, W - 90, 1080
        d.rounded_rectangle((x0 + 12, y0 + 16, x1 + 12, y1 + 16), radius=30, fill=(0, 0, 0, 70))
        d.rounded_rectangle((x0, y0, x1, y1), radius=30, fill=(16, 24, 48), outline=WHITE, width=8)
        cx = W // 2
        d.rectangle((cx - 36, y1, cx + 36, y1 + 76), fill=col, outline=WHITE, width=6)
        d.rounded_rectangle((cx - 170, y1 + 70, cx + 170, y1 + 106), radius=18, fill=col, outline=WHITE, width=6)
        sp["screen"] = (x0 + 28, y0 + 28, x1 - 28, y1 - 28)
        return bg, fg, sp
    if kind == "desk":
        _spot(d, 540, 1210, 300, col)
        sp["me"] = (540, 1190)
        # โต๊ะเส้นขาว (หน้าตัวละคร)
        f.rounded_rectangle((250, 1060, 830, 1110), radius=14, fill=(44, 64, 120), outline=WHITE, width=7)
        f.rectangle((300, 1110, 780, 1240), fill=(36, 54, 104), outline=WHITE, width=7)
        f.line((300, 1175, 780, 1175), fill=(255, 255, 255, 120), width=3)
        # แล็ปท็อปหันหาตัวละคร (เห็นฝาหลัง) + โลโก้หัวใจสีประจำตำแหน่ง
        f.polygon([(430, 1060), (650, 1060), (630, 960), (450, 960)], fill=(220, 226, 240), outline=WHITE)
        f.line([(430, 1060), (450, 960), (630, 960), (650, 1060)], fill=INKL, width=5)
        f.ellipse((524, 994, 556, 1026), fill=col)
        # แก้วกาแฟ
        f.rounded_rectangle((700, 1010, 750, 1062), radius=8, fill=WHITE, outline=INKL, width=4)
        f.arc((738, 1022, 768, 1050), 270, 90, fill=INKL, width=4)
        return bg, fg, sp
    # meeting: แถวยืน 4 ช่อง + โต๊ะยาว
    xs = [170, 410, 670, 910][: max(2, n_cows + 1)]
    if len(xs) == 2:
        xs = [360, 720]
    elif len(xs) == 3:
        xs = [250, 540, 830]
    for x in xs:
        _spot(d, x, 1150, 120, col)
    sp["row"] = [(x, 1135) for x in xs] + [(0, 0)] * (4 - len(xs))
    f.rounded_rectangle((60, 1080, W - 60, 1130), radius=16, fill=(44, 64, 120), outline=WHITE, width=7)
    f.rectangle((110, 1130, W - 110, 1250), fill=(36, 54, 104), outline=WHITE, width=7)
    for i, x in enumerate((260, 540, 820)):  # กระดาษบนโต๊ะ
        f.rounded_rectangle((x - 50, 1086, x + 50, 1118), radius=6, fill=WHITE, outline=INKL, width=3)
    return bg, fg, sp


if __name__ == "__main__":
    import sys
    out = Image.new("RGB", (W * 3 // 2, H // 2))
    for i, k in enumerate(("desk", "meeting", "screen")):
        bg, fg, sp = build(k, 3, ["po", "team", "dev"][i])
        fr = sp["grad"].copy()
        fr.alpha_composite(bg)
        fr.alpha_composite(fg)
        out.paste(fr.convert("RGB").resize((W // 2, H // 2)), (i * W // 2, 0))
    out.save(sys.argv[1] if len(sys.argv) > 1 else "blueprint-sheet.png")
