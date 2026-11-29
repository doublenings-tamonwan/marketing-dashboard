"""ห้องไอโซเมตริก "ห้องของนางางิ" (ตกลงกับเจ้าของช่อง 2026-11-29 — ต่างจากช่องต้นแบบชัด ๆ)
ห้องกล่องลอยกลางจอ บนพื้นไล่สีเขียวเสจ → ชมพูอ่อน · โทนเขียวเสจ + ชมพู · พื้นไม้อ่อน

    from iso_room import build_room, bubble, sticker
    bg, fg, spots = build_room("desk", time="day")    # bg = หลังตัวละคร, fg = ของที่บังตัวละคร
    spots["me"] = (x, y) จุดเท้าตัวละครบนจอ, spots["cows"] = [...] (ห้องประชุม)

kind: desk (มุมโต๊ะแบบคาเฟ่: โคมไฟห้อย ต้นไม้ มุมกาแฟ พรมชมพู หน้าต่าง)
      meeting (ห้องประชุม: โต๊ะยาว จอบนผนัง หน้าต่าง)
      screen (จอคอมหน้าตรงเต็มจอ กรอบเสจ/ชมพู)
time: day | evening | night (ค่ำ: ห้องมืดลง โคมไฟเปิดเป็นวงแสง ฟ้ามีดาว)
"""
import math

from PIL import Image, ImageChops, ImageDraw, ImageFilter

from office_vlog import (F, LINE, OK, PINK_BG, PINK_FG, INK, W, H, draw_plant, monitor_screen, parse_dialog)

C30, S30 = math.cos(math.radians(30)), 0.5
U = 54          # 1 หน่วยห้อง = 54px (เว้นขอบซ้ายขวา ~55px ให้ยังเห็นเป็นกล่องลอย)
N = 10          # ห้อง 10x10 หน่วย
WH = 8.4       # ความสูงผนัง (สูงขึ้นให้ฉากเต็มจอ)
CX, OY = 540, 950  # จุดมุมหลังห้อง (0,0,0) บนจอ
T = 0.35        # ความหนาผนัง/พื้น

SAGE_L = (200, 222, 196)   # ผนังซ้าย
SAGE_R = (214, 232, 208)   # ผนังขวา (สว่างกว่า)
SAGE_D = (150, 182, 150)
WOOD = (238, 208, 168)
WOOD_D = (214, 176, 132)
WOOD_E = (190, 150, 108)
PINK = (255, 182, 206)
PINK_D = (236, 140, 172)
CREAM = (255, 248, 236)
GRAD = ((210, 230, 210), (255, 224, 234))  # พื้นหลังรอบห้อง บน → ล่าง
SKY = {"day": ((150, 206, 246), (206, 234, 252)), "evening": ((255, 170, 120), (255, 214, 160)),
       "night": ((36, 44, 96), (78, 72, 136))}
TINT = {"day": None, "evening": (255, 160, 90, 38), "night": (24, 28, 70, 120)}


def P(x, y, z=0.0):
    return (CX + (x - y) * C30 * U, OY + (x + y) * S30 * U - z * U)


def poly(d, pts, fill, w=OK, outline=LINE):
    d.polygon([P(*p) for p in pts], fill=fill)
    if w:
        q = [P(*p) for p in pts]
        d.line(q + [q[0]], fill=outline, width=w, joint="curve")


def box3(d, x, y, z, dx, dy, dz, top, right, left, w=OK):
    """กล่อง 3 มิติ: เห็นด้านบน, ด้านขวา (ผิว x+dx), ด้านซ้าย (ผิว y+dy)"""
    poly(d, [(x, y + dy, z), (x + dx, y + dy, z), (x + dx, y + dy, z + dz), (x, y + dy, z + dz)], left, w)
    poly(d, [(x + dx, y, z), (x + dx, y + dy, z), (x + dx, y + dy, z + dz), (x + dx, y, z + dz)], right, w)
    poly(d, [(x, y, z + dz), (x + dx, y, z + dz), (x + dx, y + dy, z + dz), (x, y + dy, z + dz)], top, w)


def shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c[:3])


def gradient_bg(night=False):
    top, bot = GRAD
    if night:
        top, bot = shade(top, 0.72), shade(bot, 0.72)
    im = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(im)
    for y in range(H):
        k = y / H
        d.line((0, y, W, y), fill=tuple(int(top[i] + (bot[i] - top[i]) * k) for i in range(3)))
    # ประกายดาวจาง ๆ ประดับ
    for x, y, r in ((120, 260, 10), (960, 330, 8), (90, 1450, 9), (990, 1500, 11), (180, 1720, 7)):
        col = (255, 255, 255, 170)
        d.polygon([(x, y - r * 2), (x + r * 0.5, y - r * 0.5), (x + r * 2, y), (x + r * 0.5, y + r * 0.5),
                   (x, y + r * 2), (x - r * 0.5, y + r * 0.5), (x - r * 2, y), (x - r * 0.5, y - r * 0.5)], fill=col)
    return im


def room_shell(d, sky_time, window=(2.0, 5.2, 2.4, 4.9)):
    """ผนัง 2 ด้าน + พื้นไม้ + ความหนาแบบห้องตัดออกมาเป็นก้อน"""
    # พื้น (ด้านหน้าหนา ๆ)
    poly(d, [(-T, N, 0), (N, N, 0), (N, N, -0.55), (-T, N, -0.55)], WOOD_E)
    poly(d, [(N, -T, 0), (N, N, 0), (N, N, -0.55), (N, -T, -0.55)], WOOD_D)
    poly(d, [(0, 0, 0), (N, 0, 0), (N, N, 0), (0, N, 0)], WOOD)
    for i in range(1, N):  # แผ่นไม้
        a, b = P(i, 0.05), P(i, N - 0.05)
        d.line((a, b), fill=WOOD_D, width=3)
    # ผนังซ้าย (x=0) และขวา (y=0)
    poly(d, [(0, 0, 0), (0, N, 0), (0, N, WH), (0, 0, WH)], SAGE_L)
    poly(d, [(0, 0, 0), (N, 0, 0), (N, 0, WH), (0, 0, WH)], SAGE_R)
    # ลายแผ่นผนังตั้ง + บัวพื้นชมพู
    for i in range(1, N):
        d.line((P(0, i, 0.35), P(0, i, 2.0)), fill=shade(SAGE_L, 0.93), width=4)
        d.line((P(i, 0, 0.35), P(i, 0, 2.0)), fill=shade(SAGE_R, 0.93), width=4)
    poly(d, [(0, 0, 2.0), (0, N, 2.0), (0, N, 2.15), (0, 0, 2.15)], CREAM, w=2)
    poly(d, [(0, 0, 2.0), (N, 0, 2.0), (N, 0, 2.15), (0, 0, 2.15)], CREAM, w=2)
    poly(d, [(0, 0, 0), (0, N, 0), (0, N, 0.35), (0, 0, 0.35)], PINK, w=3)
    poly(d, [(0, 0, 0), (N, 0, 0), (N, 0, 0.35), (0, 0, 0.35)], PINK, w=3)
    # ความหนาผนัง (ขอบบน + ปลายผนัง)
    poly(d, [(-T, -T, WH), (-T, N, WH), (0, N, WH), (0, 0, WH), (N, 0, WH), (N, -T, WH)], CREAM)
    poly(d, [(-T, N, 0), (0, N, 0), (0, N, WH), (-T, N, WH)], shade(SAGE_L, 0.82))
    poly(d, [(N, -T, 0), (N, 0, 0), (N, 0, WH), (N, -T, WH)], shade(SAGE_R, 0.82))
    # ธงราวพาสเทลเล็ก ๆ ตามขอบบนผนัง 2 ด้าน
    cols = (PINK, CREAM, (176, 214, 176), (255, 214, 150))
    for wall in ("L", "R"):
        for i in range(12):
            t0, t1 = 0.3 + i * 0.8, 0.3 + i * 0.8 + 0.6
            if t1 > N - 0.2:
                break
            zt = WH - 0.5 - 0.15 * math.sin(i / 11 * math.pi)
            if wall == "L":
                pts = [P(0, t0, zt), P(0, t1, zt), P(0, (t0 + t1) / 2, zt - 0.7)]
            else:
                pts = [P(t0, 0, zt), P(t1, 0, zt), P((t0 + t1) / 2, 0, zt - 0.7)]
            d.polygon(pts, fill=cols[i % 4])
            d.line(pts + [pts[0]], fill=LINE, width=3)
        a, b = (P(0, 0.2, WH - 0.5), P(0, N - 0.2, WH - 0.5)) if wall == "L" else (P(0.2, 0, WH - 0.5), P(N - 0.2, 0, WH - 0.5))
        d.line((a, b), fill=LINE, width=3)
    # หน้าต่างบนผนังซ้าย
    y0, y1, z0, z1 = window
    top, bot = SKY[sky_time]
    sky = [P(0, y0, z0), P(0, y1, z0), P(0, y1, z1), P(0, y0, z1)]
    d.polygon(sky, fill=bot)
    d.polygon([P(0, y0, (z0 + z1) / 2 + 0.3), P(0, y1, (z0 + z1) / 2 + 0.3), P(0, y1, z1), P(0, y0, z1)], fill=top)
    if sky_time == "night":
        for yy, zz in ((y0 + 0.6, z1 - 0.5), (y0 + 2.2, z1 - 0.9), (y0 + 1.4, z0 + 0.8), (y1 - 0.4, z0 + 1.4)):
            x, y = P(0, yy, zz)
            d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=(255, 245, 200))
        x, y = P(0, y1 - 0.9, z1 - 0.7)
        d.ellipse((x - 20, y - 20, x + 20, y + 20), fill=(255, 238, 180))
    else:
        for yy, zz, r in ((y0 + 1.0, z1 - 0.7, 22), (y1 - 0.9, z0 + 0.9, 18)):
            x, y = P(0, yy, zz)
            for dx in (-r, 0, r):
                d.ellipse((x + dx - r * 0.8, y - r * 0.7, x + dx + r * 0.8, y + r * 0.6), fill=(255, 255, 255))
    d.line(sky + [sky[0]], fill=CREAM, width=12)
    d.line(sky + [sky[0]], fill=LINE, width=4)
    d.line((P(0, (y0 + y1) / 2, z0), P(0, (y0 + y1) / 2, z1)), fill=CREAM, width=8)
    poly(d, [(0, y0 - 0.2, z0 - 0.1), (0.5, y0 - 0.2, z0 - 0.1), (0.5, y1 + 0.2, z0 - 0.1), (0, y1 + 0.2, z0 - 0.1)],
         CREAM, w=3)


def iso_ellipse(d, cx, cy, r, fill, w=OK, z=0.0):
    pts = [P(cx + r * math.cos(t / 40 * 2 * math.pi), cy + r * math.sin(t / 40 * 2 * math.pi), z) for t in range(40)]
    d.polygon(pts, fill=fill)
    if w:
        d.line(pts + [pts[0]], fill=LINE, width=w)


def floor_plant(d, x, y, s=1.0):
    box3(d, x - 0.45, y - 0.45, 0, 0.9, 0.9, 0.9, (236, 150, 120), (226, 132, 104), (246, 166, 136), w=4)
    sx, sy = P(x, y, 0.9)
    draw_plant(d, sx, sy + 10, 1.2 * s)
    for ang, ln in ((-20, 150), (15, 140), (-50, 120)):  # ใบยาวแบบมอนสเตอร่า
        a = math.radians(ang - 90)
        tx, ty = sx + math.cos(a) * ln * s, sy - 20 + math.sin(a) * ln * s
        d.ellipse((tx - 30 * s, ty - 40 * s, tx + 30 * s, ty + 40 * s), fill=(110, 178, 118), outline=LINE, width=4)
        d.line((sx, sy, tx, ty), fill=(90, 150, 100), width=4)


def hanging_plant(d, x, y, z):
    sx, sy = P(x, y, z)
    d.line((sx, sy - 190, sx, sy - 40), fill=LINE, width=3)
    d.chord((sx - 46, sy - 60, sx + 46, sy + 20), 0, 180, fill=PINK, outline=LINE, width=4)
    for i, dx in enumerate((-40, -14, 14, 40)):
        for k in range(3 + i % 2):
            yy = sy - 10 + k * 26
            d.ellipse((sx + dx - 13, yy - 10, sx + dx + 13, yy + 12), fill=(120, 190, 120), outline=LINE, width=3)


def lamp(d, glow_layer, x, y, z, on):
    sx, sy = P(x, y, z)
    d.line((sx, sy - 200, sx, sy - 50), fill=LINE, width=4)
    d.polygon([(sx - 22, sy - 50), (sx + 22, sy - 50), (sx + 62, sy), (sx - 62, sy)], fill=PINK, outline=LINE)
    d.line([(sx - 22, sy - 50), (sx + 22, sy - 50), (sx + 62, sy), (sx - 62, sy), (sx - 22, sy - 50)],
           fill=LINE, width=4)
    d.ellipse((sx - 16, sy - 8, sx + 16, sy + 14), fill=(255, 240, 180) if on else (250, 236, 220), outline=LINE, width=3)
    if on and glow_layer is not None:
        g = ImageDraw.Draw(glow_layer)
        g.polygon([(sx - 50, sy), (sx + 50, sy), (sx + 230, sy + 420), (sx - 230, sy + 420)], fill=(255, 214, 140, 90))
        g.ellipse((sx - 120, sy - 90, sx + 120, sy + 110), fill=(255, 226, 160, 120))


def coffee_corner(d, x0, x1):
    """ตู้เตี้ยชิดผนังขวา + กาต้มน้ำ + แก้ว 2 ใบ + ป้ายเมนูเล็ก"""
    box3(d, x0, 0.05, 0, x1 - x0, 1.4, 2.0, CREAM, (238, 226, 210), (248, 238, 224), w=4)
    for k in range(2):  # หน้าตู้ 2 บาน (ด้านซ้าย = ผิว y)
        xa = x0 + 0.2 + k * (x1 - x0) / 2
        q = [P(xa, 1.45, 0.3), P(xa + (x1 - x0) / 2 - 0.4, 1.45, 0.3), P(xa + (x1 - x0) / 2 - 0.4, 1.45, 1.7), P(xa, 1.45, 1.7)]
        d.polygon(q, fill=PINK)
        d.line(q + [q[0]], fill=LINE, width=3)
    kx, ky = P(x0 + 0.8, 0.7, 2.0)  # กาต้มน้ำ
    d.rounded_rectangle((kx - 30, ky - 64, kx + 30, ky), radius=16, fill=(140, 190, 170), outline=LINE, width=4)
    d.arc((kx + 18, ky - 52, kx + 48, ky - 18), -90, 90, fill=LINE, width=5)
    d.ellipse((kx - 8, ky - 76, kx + 8, ky - 62), fill=LINE)
    for i, mx in enumerate((x0 + 1.9, x0 + 2.5)):  # แก้ว
        cx, cy = P(mx, 0.8, 2.0)
        d.rounded_rectangle((cx - 18, cy - 40, cx + 18, cy), radius=6, fill=(255, 255, 255) if i else PINK, outline=LINE, width=3)
    # ป้ายเมนูกระดานเล็กบนผนัง
    poly(d, [(x0 + 0.3, 0, 3.0), (x1 - 0.3, 0, 3.0), (x1 - 0.3, 0, 4.6), (x0 + 0.3, 0, 4.6)], (70, 86, 76), w=4)
    for i in range(3):
        a, b = P(x0 + 0.7, 0, 4.2 - i * 0.4), P(x1 - 0.8 - (i % 2) * 0.6, 0, 4.2 - i * 0.4)
        d.line((a, b), fill=(240, 240, 230), width=4)
    cx, cy = P(x1 - 0.7, 0, 4.25)
    d.ellipse((cx - 10, cy - 10, cx + 10, cy + 10), fill=PINK)


def wall_frame(d, x0, x1, z0, z1):
    """กรอบรูปบนผนังขวา: ภูเขา + พระอาทิตย์"""
    poly(d, [(x0, 0, z0), (x1, 0, z0), (x1, 0, z1), (x0, 0, z1)], CREAM, w=4)
    m = 0.25
    poly(d, [(x0 + m, 0, z0 + m), (x1 - m, 0, z0 + m), (x1 - m, 0, z1 - m), (x0 + m, 0, z1 - m)], (220, 238, 250), w=2)
    poly(d, [(x0 + m, 0, z0 + m), (x0 + (x1 - x0) * 0.45, 0, z1 - 0.7), (x1 - m, 0, z0 + m)], (150, 196, 150), w=2)
    cx, cy = P(x1 - 0.6, 0, z1 - 0.6)
    d.ellipse((cx - 14, cy - 14, cx + 14, cy + 14), fill=PINK)


def board_columns(d, x0, x1, z0, z1):
    """บอร์ดงาน 3 คอลัมน์บนผนังขวา (y=0) มีการ์ดงานสีพาสเทล"""
    cw = (x1 - x0) / 3
    cols = [(255, 214, 150), (176, 214, 250), (176, 214, 176)]
    for k in range(3):
        xa = x0 + k * cw
        if k:
            d.line((P(xa, 0, z0 + 0.1), P(xa, 0, z1 - 0.1)), fill=(200, 205, 210), width=3)
        hx, hy = P(xa + cw / 2, 0, z1 - 0.25)
        d.text((hx, hy), ("TO DO", "DOING", "DONE")[k], font=F("Kanit-Bold.ttf", 16), fill=(90, 90, 110), anchor="mm")
        for j in range((3, 2, 2)[k]):
            za = z1 - 0.65 - j * 0.55
            poly(d, [(xa + 0.2, 0, za - 0.38), (xa + cw - 0.2, 0, za - 0.38), (xa + cw - 0.2, 0, za), (xa + 0.2, 0, za)],
                 cols[k] if not (k == 0 and j == 0) else (255, 150, 170), w=2)


def kanban(d, wall, a0, a1, z0, z1):
    """บอร์ดไม้ก๊อกบนผนังขวา + โพสต์อิทงาน (ฉากโต๊ะสาย dev)"""
    poly(d, [(a0, 0, z0), (a1, 0, z0), (a1, 0, z1), (a0, 0, z1)], (214, 170, 120), w=4)
    poly(d, [(a0 + 0.15, 0, z0 + 0.15), (a1 - 0.15, 0, z0 + 0.15), (a1 - 0.15, 0, z1 - 0.15), (a0 + 0.15, 0, z1 - 0.15)],
         (230, 196, 150), w=2)
    cols = [(255, 236, 130), PINK, (180, 225, 255), (190, 236, 200), (255, 236, 130), PINK]
    for k in range(6):
        xa = a0 + 0.35 + (k % 3) * (a1 - a0 - 0.6) / 3
        za = z1 - 0.45 - (k // 3) * 1.0
        poly(d, [(xa, 0, za - 0.7), (xa + 0.75, 0, za - 0.7), (xa + 0.75, 0, za), (xa, 0, za)], cols[k], w=2)


def build_room(kind="desk", time="day", n_cows=3, split=False, dev=False):
    """คืน (bg, fg, spots): bg/fg เป็น RGBA ขนาดจอ, spots = ตำแหน่งเท้า/หัวของตัวละคร"""
    time = time if time in SKY else "day"
    grad = gradient_bg(time == "night")
    bg = Image.new("RGBA", (W, H), (0, 0, 0, 0))  # ห้องอย่างเดียว (พื้นไล่สีแยกไว้ใน spots["grad"])
    fg = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)) if time != "day" else None
    d, f = ImageDraw.Draw(bg), ImageDraw.Draw(fg)
    spots = {}
    if kind == "screen":
        mon_x0, mon_y0, mon_x1, mon_y1 = 90, 420, W - 90, 1080
        d.rounded_rectangle((mon_x0 + 10, mon_y0 + 14, mon_x1 + 10, mon_y1 + 14), radius=34, fill=(0, 0, 0, 40))
        d.rounded_rectangle((mon_x0, mon_y0, mon_x1, mon_y1), radius=34, fill=SAGE_D, outline=LINE, width=OK + 1)
        cx = W // 2
        d.rounded_rectangle((cx - 40, mon_y1, cx + 40, mon_y1 + 80), radius=8, fill=PINK, outline=LINE, width=OK)
        d.rounded_rectangle((cx - 170, mon_y1 + 70, cx + 170, mon_y1 + 104), radius=17, fill=PINK, outline=LINE, width=OK)
        spots["screen"] = (mon_x0 + 26, mon_y0 + 26, mon_x1 - 26, mon_y1 - 26)
        d.ellipse((mon_x1 - 60, mon_y1 - 22, mon_x1 - 44, mon_y1 - 6), fill=PINK)
        spots["grad"] = grad
        return (bg if split else Image.alpha_composite(grad, bg)), fg, spots

    room_shell(d, time, window=(1.6, 4.8, 2.4, 4.9) if kind == "desk" else (5.6, 8.8, 2.4, 4.9))
    if kind == "desk":
        if dev:
            kanban(d, "R", 0.8, 3.8, 2.8, 5.2)
        else:
            wall_frame(d, 1.2, 3.4, 3.0, 4.9)
        coffee_corner(d, 5.4, 9.0)
        iso_ellipse(d, 4.6, 5.4, 2.6, PINK, w=4)              # พรมกลมชมพู
        iso_ellipse(d, 4.6, 5.4, 2.1, (255, 204, 222), w=0)
        # เก้าอี้ (หลังตัวละคร)
        box3(d, 2.5, 3.9, 0, 1.2, 1.2, 1.4, PINK, PINK_D, (255, 196, 216), w=4)
        box3(d, 2.3, 3.9, 1.4, 0.35, 1.2, 1.8, PINK, PINK_D, (255, 196, 216), w=4)
        spots["me"] = P(3.3, 4.5, 0)
        # โต๊ะ (หน้าตัวละคร — วาดใน fg)
        box3(f, 4.2, 2.6, 2.0, 1.9, 4.0, 0.25, WOOD, WOOD_D, WOOD_E, w=4)
        for lx, ly in ((4.35, 2.75), (5.9, 2.75), (4.35, 6.4), (5.9, 6.4)):
            box3(f, lx - 0.1, ly - 0.1, 0, 0.2, 0.2, 2.0, WOOD_D, WOOD_E, WOOD_D, w=3)
        # แล็ปท็อปหันหาตัวละคร (เห็นฝาหลังสีเสจ + หัวใจชมพู)
        box3(f, 4.5, 3.6, 2.25, 0.9, 1.6, 0.08, (236, 236, 244), (210, 210, 220), (220, 220, 230), w=3)
        poly(f, [(4.55, 3.65, 2.33), (4.55, 5.15, 2.33), (4.25, 5.15, 3.55), (4.25, 3.65, 3.55)], SAGE_D, w=4)
        hx, hy = P(4.4, 4.4, 2.95)
        f.polygon([(hx, hy + 12), (hx - 14, hy - 2), (hx - 7, hy - 12), (hx, hy - 6), (hx + 7, hy - 12), (hx + 14, hy - 2)],
                  fill=PINK)
        if dev:  # เป็ดยาง (dev อธิบายโค้ดให้เป็ดฟัง) + สติกเกอร์ </> บนฝาแล็ปท็อป
            dx_, dy_ = P(5.5, 5.4, 2.25)
            f.ellipse((dx_ - 26, dy_ - 34, dx_ + 26, dy_), fill=(255, 214, 60), outline=LINE, width=3)
            f.ellipse((dx_ - 4, dy_ - 58, dx_ + 26, dy_ - 28), fill=(255, 214, 60), outline=LINE, width=3)
            f.polygon([(dx_ + 24, dy_ - 46), (dx_ + 40, dy_ - 42), (dx_ + 24, dy_ - 38)], fill=(255, 140, 60), outline=LINE)
            f.ellipse((dx_ + 10, dy_ - 50, dx_ + 16, dy_ - 44), fill=LINE)
            lx, ly = P(4.4, 4.0, 3.2)
            f.text((lx, ly), "</>", font=F("Kanit-Bold.ttf", 22), fill=PINK, anchor="mm")
        cx, cy = P(5.3, 6.0, 2.25)  # แก้วกาแฟบนโต๊ะ
        f.rounded_rectangle((cx - 16, cy - 36, cx + 16, cy), radius=6, fill=(255, 255, 255), outline=LINE, width=3)
        f.ellipse((cx - 10, cy - 52, cx + 4, cy - 40), outline=(200, 200, 200), width=2)
        floor_plant(f, 9.0, 3.4, 0.9)
        hanging_plant(d, 0.9, 7.6, 5.0)
        lamp(f, glow, 6.2, 3.0, 5.4, time != "day")
    else:  # meeting
        # จอบนผนังขวา
        poly(d, [(1.4, 0, 2.4), (6.0, 0, 2.4), (6.0, 0, 5.2), (1.4, 0, 5.2)], (60, 66, 84), w=OK)
        poly(d, [(1.65, 0, 2.65), (5.75, 0, 2.65), (5.75, 0, 4.95), (1.65, 0, 4.95)], (246, 250, 246), w=2)
        if dev:  # บอร์ดงาน To Do / Doing / Done
            board_columns(d, 1.65, 5.75, 2.65, 4.95)
        else:
            for i, (ln, col) in enumerate(((3.0, (120, 180, 140)), (2.2, PINK_D), (2.6, (120, 180, 140)))):
                a, b = P(2.0, 0, 4.5 - i * 0.55), P(2.0 + ln, 0, 4.5 - i * 0.55)
                d.line((a, b), fill=col, width=14)
        box3(d, 7.0, 0.1, 0, 2.6, 1.0, 1.6, CREAM, (238, 226, 210), (248, 238, 224), w=4)  # ตู้เอกสาร
        cx, cy = P(8.2, 0.6, 1.6)
        draw_plant(d, cx, cy, 0.7)
        # ที่นั่งเรียงแนวนอนบนจอ (x+y คงที่) อยู่หลังโต๊ะกลม — ทุกคนหันหน้าเข้ากล้อง
        n = n_cows + 1
        span = 5.6
        spots["row"] = [P(3.7 + (i - (n - 1) / 2) * span / max(1, n - 1),
                          3.7 - (i - (n - 1) / 2) * span / max(1, n - 1), 0) for i in range(n)]
        # โต๊ะประชุมกลม (fg): ขา + ท็อปวงรี
        iso_ellipse(f, 6.4, 6.4, 0.5, WOOD_E, w=3, z=0.0)
        cx_, cy_ = P(6.4, 6.4, 0)
        f.rectangle((cx_ - 22, cy_ - 1.9 * U, cx_ + 22, cy_), fill=WOOD_D, outline=LINE, width=3)
        iso_ellipse(f, 6.4, 6.4, 2.9, WOOD_E, w=OK, z=1.78)
        iso_ellipse(f, 6.4, 6.4, 2.9, WOOD, w=OK, z=1.95)
        for i in range(n):  # กระดาษ/แก้วบนโต๊ะ
            px, py = P(6.4 + 2.0 * math.cos(math.radians(200 + i * 18)), 6.4 + 2.0 * math.sin(math.radians(250 - i * 18)), 1.95)
            f.polygon([(px - 28, py), (px, py - 15), (px + 28, py), (px, py + 15)], fill=(255, 255, 255), outline=LINE)
        floor_plant(f, 0.9, 9.2, 0.8)
        if glow is not None:  # ห้องประชุมไม่มีโคมห้อย (บังหน้าคน) — ตอนเย็น/ค่ำใช้แสงอุ่นจากเพดานแทน
            ImageDraw.Draw(glow).ellipse((CX - 300, OY - 40, CX + 300, OY + 420), fill=(255, 220, 150, 70))
    tint = TINT[time]
    if tint:
        room = Image.alpha_composite(bg, fg)
        ov = Image.new("RGBA", (W, H), tint)
        bg_t = Image.alpha_composite(bg, Image.composite(ov, Image.new("RGBA", (W, H), (0, 0, 0, 0)), bg.getchannel("A")))
        bg_t.putalpha(bg.getchannel("A"))
        bg = bg_t
        del room
        fg_t = Image.alpha_composite(fg, Image.composite(ov, Image.new("RGBA", (W, H), (0, 0, 0, 0)), fg.getchannel("A")))
        fg_t.putalpha(fg.getchannel("A"))
        fg = fg_t
    if glow is not None:
        spots["glow"] = glow.filter(ImageFilter.GaussianBlur(28))
    spots["grad"] = grad
    return (bg if split else Image.alpha_composite(grad, bg)), fg, spots


# ---------------------------------------------------------------- ฟองแชต + สติกเกอร์
def bubble(text, mine=True, n_show=None, typing_dots=None, max_w=620):
    """ฟองแชต: ของเรา = ชมพู, คนอื่น = ขาว · typing_dots = 0..1 แสดง "•••" แทนข้อความ"""
    fill = PINK_BG if mine else (255, 255, 255)
    f = F("Prompt-Medium.ttf", 46)
    pad = 30
    if typing_dots is not None:
        w_, h_ = 150, 84
        im = Image.new("RGBA", (w_ + 12, h_ + 36), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((6, 8, w_ + 6, h_ + 8), radius=40, fill=(0, 0, 0, 40))
        d.rounded_rectangle((0, 0, w_, h_), radius=40, fill=fill, outline=LINE, width=4)
        for i in range(3):
            up = 8 * max(0, math.sin((typing_dots * 3 - i * 0.35) * math.pi))
            cx = 45 + i * 30
            d.ellipse((cx - 9, 42 - 9 - up, cx + 9, 42 + 9 - up), fill=(150, 120, 135))
        return im
    units = parse_dialog(text)
    n_show = len(units) if n_show is None else n_show
    lines, cur, shown = [], [], 0
    for c, hl in units:
        if c == "\n":
            lines.append(cur)
            cur = []
            continue
        cur.append((c, hl))
    lines.append(cur)
    asc, desc = f.getmetrics()
    lh = int((asc + desc) * 1.22)
    full_w = max(sum(f.getlength(c) for c, _ in ln) + 26 * any(h for _, h in ln) for ln in lines)
    w_ = int(min(max_w, full_w) + 2 * pad)
    h_ = lh * len(lines) + 2 * pad - 8
    im = Image.new("RGBA", (w_ + 12, h_ + 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((6, 8, w_ + 6, h_ + 8), radius=36, fill=(0, 0, 0, 40))
    d.rounded_rectangle((0, 0, w_, h_), radius=36, fill=fill, outline=LINE, width=4)
    y = pad - 6
    for ln in lines:
        segs = []
        for c, hl in ln:
            if shown >= n_show:
                break
            shown += 1
            if segs and segs[-1][1] == hl:
                segs[-1][0] += c
            else:
                segs.append([c, hl])
        shown += 1
        x = pad
        for s, hl in segs:
            wd = f.getlength(s)
            if hl:
                d.rounded_rectangle((x - 2, y + 4, x + wd + 22, y + lh - 2), radius=14,
                                    fill=(255, 150, 190) if mine else PINK_BG)
                d.text((x + 10, y + 2), s, font=f, fill=PINK_FG, anchor="la")
                wd += 26
            else:
                d.text((x, y + 2), s, font=f, fill=INK, anchor="la")
            x += wd
        y += lh
    return im


def place_bubble(frame, im, head_x, head_y, mine=True, scale=1.0, alpha=1.0, tail=True):
    """วางฟองเหนือหัวคนพูด + หาง ชี้ลงหาหัว (ไม่ล้นจอ)"""
    if scale < 0.999:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BICUBIC)
    if alpha < 0.99:
        im = im.copy()
        im.putalpha(im.getchannel("A").point(lambda v: int(v * alpha)))
    bx = int(min(W - 40 - im.width, max(40, head_x - im.width / 2 + (60 if mine else -60))))
    by = int(head_y - 40 - im.height)
    d = ImageDraw.Draw(frame)
    tip = (head_x, head_y - 12)
    base_x = min(bx + im.width - 70, max(bx + 70, head_x))
    fill = PINK_BG if mine else (255, 255, 255)
    if alpha > 0.5 and tail:
        d.polygon([(base_x - 22, by + im.height - 30), (base_x + 22, by + im.height - 30), tip], fill=fill)
        d.line([(base_x - 22, by + im.height - 18), tip, (base_x + 22, by + im.height - 18)], fill=LINE, width=4)
    frame.alpha_composite(im, (bx, by))


def sticker(im, tilt=-4):
    """ใส่ขอบสติกเกอร์ขาวหนา + เอียงนิด ๆ (การ์ดเด้งแบบใหม่)"""
    pad = 18
    base = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    base.alpha_composite(im, (pad, pad))
    a = base.getchannel("A").point(lambda v: 255 if v > 30 else 0)
    rim = a.filter(ImageFilter.MaxFilter(21))
    out = Image.new("RGBA", base.size, (255, 255, 255, 0))
    out.putalpha(rim)
    out.alpha_composite(base)
    return out.rotate(tilt, resample=Image.BICUBIC, expand=True)


def apply_glow(frame, spots):
    g = spots.get("glow")
    if g is not None:
        frame.alpha_composite(g)
    return frame


__all__ = ["build_room", "bubble", "place_bubble", "sticker", "apply_glow", "P", "ImageChops"]
