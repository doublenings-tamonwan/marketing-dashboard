"""ทีมงานการ์ตูนในออฟฟิศ (ออกแบบ 2026-11-29 ตามที่เจ้าของช่องกำหนด) — วาดด้วยโค้ด หน้าตาเหมือนเดิมทุกคลิป

    from team import draw_teammate
    img = draw_teammate("may", talk=False, height=340)

- may  : "น้องเมย์" สาวจูเนียร์อายุ ~23 สายแฟชั่น ผมยาวลอนสีคาราเมล กิ๊บดาวชมพู ต่างหูห่วง
         เสื้อไหมพรมครอปสีลาเวนเดอร์ปกขาว ปากชมพู ขนตางอน
- beam : "พี่บีม" หนุ่มใจสาว อายุ ~28 ผมทูบล็อกหน้าม้าแสกกลาง ต่างหูเม็ดเดียว อายไลน์เนอร์ปลายตวัด
         ใส่เสื้อวงสีดำ (วงสมมติ "MOON CATS" ลายแมวพระจันทร์ — ไม่ใช่วงจริง) · shirt="ghost" = ลายผีน้อย "BOO CLUB"
- boss : "หัวหน้าแอน" ผู้หญิง ~40 ผมบ็อบ แว่นกรอบหนา เบลเซอร์กรมท่า เข็มกลัดดอกไม้ ใจดีแต่งานต้องเป๊ะ
ทุกคนมีขอบสติกเกอร์ขาว เข้าชุดกับตัวละครเจ้าของช่อง · talk=True = อ้าปากพูด
แผ่นตัวละคร: python3 office/editor/team.py sheet.png
"""
import math
import sys

from PIL import Image, ImageDraw, ImageFilter

S = 3
BW, BH = 320, 440
LINE = (70, 58, 66)
INK = (52, 44, 58)
SKIN = (255, 222, 200)
SKIN2 = (246, 206, 178)
BLUSH = (255, 160, 175)
LW = 6


def _p(v):
    return [x * S for x in v]


def _ell(d, box, fill, w=LW, outline=LINE):
    d.ellipse(_p(box), fill=fill, outline=outline if w else None, width=w * S if w else 0)


def _rr(d, box, r, fill, w=LW):
    d.rounded_rectangle(_p(box), radius=r * S, fill=fill, outline=LINE, width=w * S)


def _chaikin(pts, it=3):
    for _ in range(it):
        new = []
        for i in range(len(pts)):
            p, q = pts[i], pts[(i + 1) % len(pts)]
            new += [(0.75 * p[0] + 0.25 * q[0], 0.75 * p[1] + 0.25 * q[1]),
                    (0.25 * p[0] + 0.75 * q[0], 0.25 * p[1] + 0.75 * q[1])]
        pts = new
    return pts


def _hair(d, pts, fill, w=LW):
    """ทรงผมโค้งนุ่ม (ปัดมุมแหลมด้วย Chaikin)"""
    _poly(d, _chaikin(pts), fill, w)


def _poly(d, pts, fill, w=LW):
    q = [(x * S, y * S) for x, y in pts]
    d.polygon(q, fill=fill)
    if w:
        d.line(q + [q[0]], fill=LINE, width=w * S, joint="curve")


def _eyes(d, cx, y, lashes=False, liner=False, look=0):
    for ex in (cx - 32, cx + 32):
        _ell(d, (ex - 10 + look, y - 13, ex + 10 + look, y + 13), INK, w=0)
        _ell(d, (ex - 5 + look, y - 9, ex + 1 + look, y - 2), (255, 255, 255), w=0)
        if lashes:
            side = -1 if ex < cx else 1
            for k in range(3):
                a = math.radians(-60 - k * 25) if side > 0 else math.radians(-120 + k * 25)
                x0, y0 = ex + side * 6 + look, y - 10
                d.line(_p((x0, y0, x0 + math.cos(a) * 10, y0 + math.sin(a) * 10)), fill=INK, width=3 * S)
        if liner:
            side = -1 if ex < cx else 1
            d.line(_p((ex + side * 9 + look, y - 6, ex + side * 19 + look, y - 13)), fill=INK, width=4 * S)


def _mouth(d, cx, y, talk, lip=None):
    if talk:
        _ell(d, (cx - 12, y - 6, cx + 12, y + 16), (170, 60, 80), w=3)
        _ell(d, (cx - 6, y + 6, cx + 6, y + 13), (255, 140, 150), w=0)
    else:
        d.arc(_p((cx - 16, y - 12, cx + 16, y + 10)), 20, 160, fill=lip or LINE, width=4 * S)


def _blush(d, cx, y):
    for bx in (cx - 52, cx + 52):
        _ell(d, (bx - 15, y - 6, bx + 15, y + 7), BLUSH, w=0)


def _sticker(im, height):
    im = im.resize((BW, BH), Image.LANCZOS)
    a = im.getchannel("A").point(lambda v: 255 if v > 20 else 0)
    rim = a.filter(ImageFilter.MaxFilter(13))
    out = Image.new("RGBA", im.size, (255, 255, 255, 0))
    out.putalpha(rim)
    out.alpha_composite(im)
    return out.resize((int(BW * height / BH), height), Image.LANCZOS)


def _arms(d, col, skin=SKIN):
    for (ax, ay), (bx, by) in (((96, 300), (78, 410)), ((224, 300), (242, 410))):
        d.line(_p((ax, ay, bx, by)), fill=LINE, width=(30 + 2 * LW) * S)
        d.line(_p((ax, ay, bx, by)), fill=col, width=30 * S)
        _ell(d, (bx - 15, by - 15, bx + 15, by + 15), skin, w=4)


def may(d, talk):
    cx = 160
    hair, hair_hi = (150, 92, 62), (196, 132, 90)
    # ผมยาวลอนด้านหลัง (ยาวถึงเอว)
    _hair(d, [(60, 120), (40, 250), (52, 330), (36, 400), (90, 420), (110, 360), (210, 360), (230, 420),
              (284, 400), (268, 330), (280, 250), (260, 120)], hair)
    for x in (56, 70, 250, 264):  # ลอนผม
        d.arc(_p((x - 18, 300, x + 18, 350)), 200, 340, fill=hair_hi, width=4 * S)
    # ตัว: เสื้อไหมพรมครอปลาเวนเดอร์ + ปกขาว
    _rr(d, (82, 280, 238, 440), 60, (206, 190, 245))
    for y in range(312, 430, 18):
        d.line(_p((100, y, 220, y)), fill=(190, 172, 236), width=3 * S)
    _poly(d, [(126, 280), (160, 318), (194, 280), (180, 272), (160, 296), (140, 272)], (255, 255, 255), w=4)
    _ell(d, (154, 312, 166, 324), (255, 150, 190), w=3)
    _arms(d, (206, 190, 245))
    # คอ + หน้า
    _rr(d, (144, 240, 176, 290), 12, SKIN2, w=4)
    _ell(d, (68, 92, 252, 272), SKIN)
    # หน้าม้าซีทรู + ผมข้าง
    _hair(d, [(64, 170), (70, 110), (110, 80), (160, 72), (210, 80), (250, 110), (256, 170), (236, 140),
              (214, 150), (196, 128), (172, 148), (150, 126), (128, 150), (106, 130), (86, 150)], hair)
    _hair(d, [(64, 160), (82, 150), (76, 250), (60, 240)], hair, w=4)
    _hair(d, [(256, 160), (238, 150), (244, 250), (260, 240)], hair, w=4)
    d.arc(_p((96, 86, 150, 130)), 200, 300, fill=hair_hi, width=5 * S)
    # กิ๊บดาวชมพู + ต่างหูห่วง
    sx, sy, r = 224, 116, 18
    pts = []
    for k in range(10):
        rr = r if k % 2 == 0 else r * 0.45
        a = math.radians(-90 + k * 36)
        pts.append((sx + rr * math.cos(a), sy + rr * math.sin(a)))
    _poly(d, pts, (255, 140, 185), w=3)
    for ex in (70, 250):
        d.ellipse(_p((ex - 9, 214, ex + 9, 238)), outline=(232, 190, 90), width=4 * S)
    _eyes(d, cx, 186, lashes=True)
    _blush(d, cx, 214)
    _mouth(d, cx, 228, talk, lip=(236, 90, 130))


def beam(d, talk, shirt="moon"):
    cx = 160
    hair = (44, 36, 40)
    # ตัว: เสื้อวงสีดำ
    _rr(d, (76, 278, 244, 440), 56, (30, 30, 36))
    d.arc(_p((128, 262, 192, 302)), 20, 160, fill=(70, 70, 80), width=5 * S)  # คอเสื้อ
    if shirt == "ghost":  # ผีน้อย "BOO CLUB"
        _poly(d, [(136, 390), (136, 340), (160, 322), (184, 340), (184, 390), (172, 380), (160, 392), (148, 380)],
              (245, 245, 250), w=3)
        _ell(d, (148, 346, 156, 356), INK, w=0)
        _ell(d, (164, 346, 172, 356), INK, w=0)
        label = "BOO CLUB"
    else:  # แมวพระจันทร์ "MOON CATS"
        _ell(d, (126, 318, 194, 386), (255, 214, 120), w=3)
        _ell(d, (146, 312, 206, 372), (30, 30, 36), w=0)
        _poly(d, [(132, 380), (136, 350), (146, 360), (156, 350), (160, 380)], (255, 150, 190), w=3)
        label = "MOON CATS"
    # ตัวหนังสือบนเสื้อ (วาดเป็นแถบตัวอักษรเล็ก ๆ ด้วยเส้น ให้อ่านว่าเป็นชื่อวง)
    from PIL import ImageFont
    try:
        f = ImageFont.truetype("/home/user/marketing-dashboard/office/assets/fonts/Kanit-Bold.ttf", 17 * S)
        d.text((cx * S, 412 * S), label, font=f, fill=(255, 150, 190), anchor="mm")
    except OSError:
        pass
    _arms(d, (30, 30, 36))
    _rr(d, (144, 238, 176, 290), 12, SKIN2, w=4)
    _ell(d, (70, 92, 250, 268), SKIN)
    # ผมทูบล็อก หน้าม้าแสกกลาง (curtain bangs)
    _hair(d, [(66, 176), (64, 116), (96, 76), (160, 64), (224, 76), (256, 116), (254, 176), (236, 132),
              (200, 112), (166, 124), (160, 104), (154, 124), (120, 112), (84, 132)], hair)
    d.line(_p((66, 176, 66, 200)), fill=(110, 100, 104), width=8 * S)  # ด้านข้างไถสั้น
    d.line(_p((254, 176, 254, 200)), fill=(110, 100, 104), width=8 * S)
    _ell(d, (247, 206, 257, 216), (232, 232, 240), w=3)  # ต่างหูเม็ดเดียว
    # คิ้วเรียบ ๆ + อายไลน์เนอร์ปลายตวัด + ปากพีชมันวาว
    for ex in (128, 192):
        d.arc(_p((ex - 18, 152, ex + 18, 172)), 200, 340, fill=INK, width=4 * S)
    _eyes(d, cx, 186, liner=True)
    _blush(d, cx, 212)
    _mouth(d, cx, 226, talk, lip=(232, 120, 120))


def boss(d, talk):
    cx = 160
    hair = (60, 46, 52)
    # เบลเซอร์กรมท่า + เชิ้ตขาว + เข็มกลัด
    _rr(d, (74, 278, 246, 440), 56, (52, 66, 112))
    _poly(d, [(132, 280), (160, 360), (188, 280)], (255, 255, 255), w=4)
    _poly(d, [(132, 280), (112, 330), (152, 352)], (66, 82, 134), w=4)
    _poly(d, [(188, 280), (208, 330), (168, 352)], (66, 82, 134), w=4)
    for k in range(5):
        a = k * 2 * math.pi / 5
        x, y = 206 + 8 * math.cos(a), 318 + 8 * math.sin(a)
        _ell(d, (x - 6, y - 6, x + 6, y + 6), (255, 190, 120), w=0)
    _ell(d, (201, 313, 211, 323), (255, 240, 170), w=0)
    _arms(d, (52, 66, 112))
    _rr(d, (144, 238, 176, 290), 12, SKIN2, w=4)
    # ผมบ็อบ (ด้านหลัง) + หน้า + หน้าม้าเฉียง
    _hair(d, [(58, 150), (66, 100), (110, 70), (210, 70), (254, 100), (262, 150), (262, 256), (226, 262),
              (94, 262), (58, 256)], hair)
    _ell(d, (72, 96, 248, 270), SKIN)
    _hair(d, [(66, 160), (80, 104), (130, 80), (220, 84), (256, 130), (254, 160), (210, 122), (140, 130), (96, 150)], hair)
    d.arc(_p((150, 80, 240, 130)), 200, 330, fill=(150, 140, 150), width=4 * S)  # ผมขาวแซม
    # แว่นกรอบหนา
    for ex in (128, 192):
        d.rounded_rectangle(_p((ex - 28, 166, ex + 28, 206)), radius=12 * S, outline=INK, width=6 * S)
    d.line(_p((156, 182, 164, 182)), fill=INK, width=5 * S)
    _eyes(d, cx, 188)
    _blush(d, cx, 220)
    _mouth(d, cx, 232, talk)


PRESETS = {"may": may, "beam": beam, "boss": boss}
NAMES = {"may": "น้องเมย์", "beam": "พี่บีม", "boss": "หัวหน้าแอน"}


def draw_teammate(who, talk=False, height=340, **kw):
    im = Image.new("RGBA", (BW * S, BH * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    PRESETS[who](d, talk, **kw)
    return _sticker(im, height)


def sheet(path):
    cells = []
    for who in ("may", "beam", "boss"):
        cells += [draw_teammate(who, False, 420), draw_teammate(who, True, 420)]
    cells.append(draw_teammate("beam", False, 420, shirt="ghost"))
    w = cells[0].width
    out = Image.new("RGBA", (w * len(cells) + 40, 460), (246, 240, 236, 255))
    for i, c in enumerate(cells):
        out.alpha_composite(c, (20 + i * w, 20))
    out.convert("RGB").save(path)


if __name__ == "__main__":
    sheet(sys.argv[1] if len(sys.argv) > 1 else "team-sheet.png")
