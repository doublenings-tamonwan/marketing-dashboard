"""ฉาก "ห้องทีมไอที" แบบหน้าตรง น่ารัก สำหรับซีรีส์ "ไอทีไม่ได้มีแค่ Dev"
— ตั้งใจให้ต่างจาก "ออฟฟิศนี้มีบั๊ก" (ห้องไอโซเมตริก ผนังเขียวเสจ พรมชมพู ธงราว)
หน้าตา: มองตรง · ผนังสีพาสเทลลายจุด · หน้าต่างโค้ง · ไวท์บอร์ดวาดกล่อง→ลูกศร + โพสต์อิท · ชั้นวางต้นไม้/หุ่นยนต์ของเล่น
        · ไฟประดับเส้นโค้ง · พื้นไม้ลายกระดาน · พรมวงรีสีประจำตำแหน่ง · โต๊ะหน้าตรงขอบมน
ใช้: plan.json ระดับบนสุด "look": "itroom" (+ "theme": "sky" | "lilac") · ต่อฉาก "accent": po|pm|ba|sa|dev|team
คืน (bg, fg, spots) เหมือน iso_room.build_room — spots: grad, me, row, screen
"""
import math

from PIL import Image, ImageDraw

W, H = 1080, 1920
LINE = (70, 58, 66)
OK = 6
THEMES = {
    "sky": {"wall": (206, 228, 250), "dot": (226, 240, 255), "trim": (150, 190, 235), "floor": (246, 222, 190),
            "plank": (230, 200, 160), "desk": (255, 236, 160), "desk_d": (236, 206, 120)},
    "lilac": {"wall": (226, 214, 250), "dot": (238, 230, 255), "trim": (186, 166, 236), "floor": (214, 238, 226),
              "plank": (190, 222, 206), "desk": (255, 214, 226), "desk_d": (238, 176, 196)},
}
ACCENT = {"po": (250, 200, 90), "pm": (240, 110, 130), "ba": (130, 216, 192), "sa": (120, 164, 240),
          "dev": (255, 160, 205), "me": (255, 160, 205), "team": (196, 170, 255)}
FLOOR_Y = 1230


def _rr(d, box, r, fill, w=OK, outline=LINE):
    d.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=w)


def _plant(d, x, y, s=1.0):
    _rr(d, (x - 34 * s, y - 50 * s, x + 34 * s, y), 10, (255, 170, 140), w=5)
    for k, (dx, dy) in enumerate(((-30, -100), (0, -125), (30, -100), (-14, -80), (16, -82))):
        d.ellipse((x + dx * s - 20 * s, y - 50 * s + dy * s * 0.6 - 30 * s, x + dx * s + 20 * s, y - 50 * s + dy * s * 0.6 + 10 * s),
                  fill=(120, 196, 130) if k % 2 else (96, 176, 112), outline=LINE, width=4)


def _robot(d, x, y):
    _rr(d, (x - 30, y - 60, x + 30, y), 12, (220, 228, 240), w=5)
    _rr(d, (x - 24, y - 104, x + 24, y - 64), 10, (220, 228, 240), w=5)
    d.line((x, y - 104, x, y - 122), fill=LINE, width=4)
    d.ellipse((x - 7, y - 132, x + 7, y - 118), fill=(255, 140, 170), outline=LINE, width=3)
    for ex in (x - 10, x + 10):
        d.ellipse((ex - 5, y - 90, ex + 5, y - 80), fill=(80, 170, 255))


def _wall(d, th):
    d.rectangle((0, 0, W, FLOOR_Y), fill=th["wall"])
    for yy in range(30, FLOOR_Y, 90):  # ลายจุด
        for xx in range(30 + (45 if (yy // 90) % 2 else 0), W, 90):
            d.ellipse((xx - 9, yy - 9, xx + 9, yy + 9), fill=th["dot"])
    d.rectangle((0, FLOOR_Y - 40, W, FLOOR_Y), fill=th["trim"], outline=LINE, width=OK)  # บัวผนัง
    d.rectangle((0, FLOOR_Y, W, H), fill=th["floor"])
    for i, yy in enumerate(range(FLOOR_Y + 70, H, 80)):  # พื้นไม้
        d.line((0, yy, W, yy), fill=th["plank"], width=4)
        for xx in range(-200 + (i % 2) * 150, W, 300):
            d.line((xx, yy - 80, xx, yy), fill=th["plank"], width=4)


def _string_lights(d):
    pts = [(x, 70 + 40 * math.sin(x / W * math.pi)) for x in range(-20, W + 40, 20)]
    d.line(pts, fill=LINE, width=4)
    cols = [(255, 214, 90), (255, 150, 190), (130, 210, 255), (170, 230, 150)]
    for k, x in enumerate(range(40, W, 90)):
        y = 70 + 40 * math.sin(x / W * math.pi)
        d.ellipse((x - 12, y + 6, x + 12, y + 36), fill=cols[k % 4], outline=LINE, width=4)


def _window(d, x0, y0, x1, y1):
    _rr(d, (x0, y0, x1, y1), 60, (255, 255, 255), w=OK)
    d.rounded_rectangle((x0 + 18, y0 + 18, x1 - 18, y1 - 18), radius=46, fill=(170, 220, 255))
    for cx, cy in ((x0 + 90, y0 + 110), (x1 - 80, y0 + 190)):  # เมฆ
        for dx, r in ((-28, 22), (0, 30), (28, 22)):
            d.ellipse((cx + dx - r, cy - r, cx + dx + r, cy + r), fill=(255, 255, 255))
    d.line(((x0 + x1) // 2, y0 + 18, (x0 + x1) // 2, y1 - 18), fill=(255, 255, 255), width=10)
    d.line((x0 + 18, (y0 + y1) // 2, x1 - 18, (y0 + y1) // 2), fill=(255, 255, 255), width=10)


def _whiteboard(d, x0, y0, x1, y1):
    _rr(d, (x0, y0, x1, y1), 18, (255, 255, 255), w=OK)
    a = (150, 160, 190)
    bx = x0 + 40
    for k in range(3):  # กล่อง → ลูกศร
        _rr(d, (bx, y0 + 60, bx + 70, y0 + 110), 8, None, w=4, outline=a)
        if k < 2:
            d.line((bx + 76, y0 + 85, bx + 104, y0 + 85), fill=a, width=4)
            d.polygon([(bx + 104, y0 + 77), (bx + 116, y0 + 85), (bx + 104, y0 + 93)], fill=a)
        bx += 120
    cols = [(255, 232, 130), (255, 190, 210), (180, 225, 255), (190, 240, 190)]
    for k in range(4):  # โพสต์อิท
        sx = x0 + 40 + k * 86
        d.rectangle((sx, y0 + 140, sx + 66, y0 + 200), fill=cols[k], outline=LINE, width=3)
    d.rectangle((x0 + 30, y1, x1 - 30, y1 + 14), fill=(200, 200, 214), outline=LINE, width=4)


def _shelf(d, x0, x1, y):
    d.rectangle((x0, y, x1, y + 18), fill=(236, 206, 160), outline=LINE, width=5)
    _plant(d, x0 + 50, y, 0.8)
    for k, c in enumerate(((255, 150, 170), (130, 190, 255), (255, 214, 100))):  # หนังสือ
        _rr(d, (x0 + 110 + k * 28, y - 80 + k * 6, x0 + 134 + k * 28, y), 4, c, w=4)
    _robot(d, x1 - 50, y)


def _rug(d, cx, cy, rx, col):
    d.ellipse((cx - rx, cy - rx * 0.22, cx + rx, cy + rx * 0.22), fill=col, outline=LINE, width=OK)
    d.ellipse((cx - rx + 26, cy - rx * 0.22 + 10, cx + rx - 26, cy + rx * 0.22 - 10), outline=(255, 255, 255), width=4)


def _desk(f, th, x0, x1, top):
    _rr(f, (x0, top, x1, top + 46), 20, th["desk"], w=OK)
    _rr(f, (x0 + 40, top + 46, x1 - 40, top + 190), 14, th["desk_d"], w=OK)
    mid = (x0 + x1) // 2
    f.line((x0 + 40, top + 118, x1 - 40, top + 118), fill=LINE, width=4)
    for yy in (top + 82, top + 154):
        _rr(f, (mid - 30, yy - 7, mid + 30, yy + 7), 7, (255, 255, 255), w=3)


def build(kind="desk", n_cows=3, accent="me", theme="sky"):
    th = THEMES.get(theme, THEMES["sky"])
    col = ACCENT.get(accent, ACCENT["me"])
    grad = Image.new("RGBA", (W, H), th["wall"] + (255,))
    bg = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    fg = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d, f = ImageDraw.Draw(bg), ImageDraw.Draw(fg)
    _wall(d, th)
    _string_lights(d)
    sp = {"grad": grad}
    if kind == "screen":
        x0, y0, x1, y1 = 90, 420, W - 90, 1080
        _rr(d, (x0, y0, x1, y1), 34, th["trim"], w=OK + 1)
        cx = W // 2
        _rr(d, (cx - 40, y1, cx + 40, y1 + 80), 8, col, w=OK)
        _rr(d, (cx - 170, y1 + 70, cx + 170, y1 + 104), 17, col, w=OK)
        _plant(d, 150, FLOOR_Y + 120, 1.2)
        sp["screen"] = (x0 + 26, y0 + 26, x1 - 26, y1 - 26)
        return bg, fg, sp
    _window(d, 70, 240, 380, 620)
    _whiteboard(d, 560, 250, 1010, 560)
    _shelf(d, 600, 1000, 720)
    if kind == "desk":
        _rug(d, 540, FLOOR_Y + 110, 380, col)
        sp["me"] = (540, FLOOR_Y - 20)
        _desk(f, th, 230, 850, FLOOR_Y - 120)
        # แล็ปท็อปวางด้านซ้าย (ไม่บังหน้า) + แก้วด้านขวา
        f.polygon([(260, FLOOR_Y - 120), (430, FLOOR_Y - 120), (416, FLOOR_Y - 200), (274, FLOOR_Y - 200)],
                  fill=(232, 236, 246), outline=LINE)
        f.line([(260, FLOOR_Y - 120), (274, FLOOR_Y - 200), (416, FLOOR_Y - 200), (430, FLOOR_Y - 120)], fill=LINE, width=5)
        f.ellipse((331, FLOOR_Y - 176, 359, FLOOR_Y - 148), fill=col, outline=LINE, width=3)
        _rr(f, (720, FLOOR_Y - 176, 772, FLOOR_Y - 120), 10, (255, 255, 255), w=4)
        f.arc((758, FLOOR_Y - 164, 790, FLOOR_Y - 134), 270, 90, fill=LINE, width=4)
        _plant(f, 820, FLOOR_Y - 120, 0.6)
        return bg, fg, sp
    # meeting: แถวยืน + โต๊ะยาว
    xs = {1: [360, 720], 2: [250, 540, 830], 3: [170, 410, 670, 910]}.get(n_cows, [170, 410, 670, 910])
    _rug(d, 540, FLOOR_Y + 110, 500, col)
    sp["row"] = [(x, FLOOR_Y - 60) for x in xs] + [(0, 0)] * (4 - len(xs))
    _desk(f, th, 70, W - 70, FLOOR_Y - 110)
    for x in (300, 540, 780):
        _rr(f, (x - 50, FLOOR_Y - 104, x + 50, FLOOR_Y - 76), 6, (255, 255, 255), w=3)
    return bg, fg, sp


if __name__ == "__main__":
    import sys
    out = Image.new("RGB", (W * 3 // 2, H // 2))
    for i, (k, a) in enumerate((("desk", "po"), ("meeting", "team"), ("screen", "dev"))):
        bg, fg, sp = build(k, 3, a, sys.argv[2] if len(sys.argv) > 2 else "sky")
        fr = sp["grad"].copy()
        fr.alpha_composite(bg)
        fr.alpha_composite(fg)
        out.paste(fr.convert("RGB").resize((W // 2, H // 2)), (i * W // 2, 0))
    out.save(sys.argv[1] if len(sys.argv) > 1 else "itroom-sheet.png")
