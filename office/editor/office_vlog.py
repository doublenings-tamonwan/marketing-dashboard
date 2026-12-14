"""คลิปสไตล์ "ออฟฟิศการ์ตูน" (animated office vlog) 1080x1920 — ไม่ต้องมีฟุตเทจ
ฉากออฟฟิศวาดน่ารัก + น้องนางางิ (+ เพื่อนร่วมงานการ์ตูน) + การ์ดเด้ง (แชต/เอกสาร/ตัวนับ/โพสต์อิท)
+ กล่องข้อความด้านล่างแบบพิมพ์ทีละตัว (กล่องนี้คือ "ซับ" ไม่ต้องใช้ burn_subs ซ้ำ)

ตัวอย่าง:
    python3 office/editor/office_vlog.py --plan plan.json --out preview.mp4 [--music office|cute|chill|none] [--audio vo.wav] [--no-typing] [--no-sfx]
เสียง: ลูฟายเปียโน (office) + ติ๊กตอนพิมพ์ + แชต ping / notif chime / การ์ดอื่น pop / flash whoosh (การ์ดใส่ "sfx" เปลี่ยนเสียงได้)
ตัวอย่าง plan: office/templates/office-vlog/plan-example.json  · คู่มือ: office/templates/office-vlog/README.md

แบบใหม่ (ค่าเริ่มต้นตั้งแต่ 2026-11-29): "style": "iso" ระดับบนสุด = ห้องไอโซเมตริก (iso_room.py) ห้องเด้งเข้าตอนเปลี่ยนฉาก
  + ฟองแชตเหนือหัวคนพูด ("speaker": "me"|id เพื่อนร่วมงาน, ฟอง "•••" ก่อนข้อความ) + การ์ดสติกเกอร์ · time: day|evening|night
  ตัวอย่าง: office/weeks/2026-W49/clip-office-ken/plan.json
plan.json (แบบหน้าตรงเดิม):
{
  "duration": 18.0,
  "scenes": [
    {"start": 0, "end": 7, "bg": "desk", "monitor": "sheet", "time": "day",
     "pose": "stand", "face": "smile",
     "cards": [{"type": "chat", "at": 0.6, "pos": "tl", "app": "Quick Sync", "from": "หัวหน้า",
                "text": "ขอไฟล์สรุปยอด\nภายในบ่ายนี้นะ"}],
     "dialog": [{"at": 0.3, "until": 3.4, "name": "นางางิ", "note": "(คิดในใจ)",
                 "text": "เพิ่งนั่งลงยังไม่ทันได้\nจิบกาแฟเลย[ค่ะ]"}]}
  ]
}
- bg: desk (โต๊ะทำงาน มองหน้าตรง) | meeting (ห้องประชุม + เพื่อนร่วมงาน) | screen (ซูมจอคอม เต็มฉาก)
- monitor (desk/screen): sheet | code | chart | mail | error | ai   · time: day | night (หน้าต่าง)
- pose: stand | wave | point | think | cheer · face: smile | surprised | wink | happy | think
  ปากขยับอัตโนมัติระหว่างกล่องข้อความที่ name = นางางิ กำลังพิมพ์ (หรือใส่ "speaker": "me")
- meeting: "coworkers": [{"id": "boss", "preset": "boss"}, {"id": "may", "preset": "may"}, {"id": "beam", "preset": "beam"}] (สูงสุด 3)
  ทีมประจำ (team.py): may = น้องเมย์ สาวแฟชั่น ~23 · beam = พี่บีม หนุ่มใจสาว ~28 เสื้อวงดำ · boss = หัวหน้าเคน ขาวตี๋ หน้าดุ
  หรือแบบง่าย {"hair": "short", "shirt": "#6C8EF5", "glasses": true}
  กล่องข้อความใส่ "speaker": "boss" → คนนั้นขยับปาก + เด้งเบา ๆ
- cards[].type: chat (app, from, text) | doc (title, items[]) | counter (label, value, from) |
                sticky (text) | notif (text) · pos: tl tr tc ml mr bl br หรือ "x","y" (กึ่งกลางการ์ด)
  "until" = เวลาหายไป (ไม่ใส่ = อยู่จนจบฉาก) · เวลา at/until นับจากต้นฉาก
- dialog: ใส่ \n ตัดบรรทัดเอง (ไม่เกิน 3 บรรทัด ~22 ตัวอักษร) · [คำ] = ไฮไลต์ชมพู 1 คำ · "type": false = ไม่พิมพ์ทีละตัว
  ห้ามใส่อีโมจิ (ฟอนต์ไทยไม่มี)
- ฉากเดี่ยวเพื่อนร่วมงาน: bg desk + "solo": "po" (ตัวละครจาก team.py ยืนแทนนางางิที่โต๊ะ) · dialog "speaker": "po"
- "look": "itroom" (+ "theme": sky|lilac) = ห้องทีมไอทีหน้าตรง น่ารัก (itroom.py) ใช้กับซีรีส์ ไอทีไม่ได้มีแค่ Dev
- "look": "blueprint" (ระดับบนสุด) = ฉากพิมพ์เขียวกรมท่า (blueprint.py) แทนห้องไอโซเมตริก · ต่อฉาก "accent": po|pm|ba|sa|dev|team = สีวงไฟ
- "flash": true ที่ฉาก = แฟลชขาวตอนเปลี่ยนฉาก · "zoom": false = ปิดการซูมช้า ๆ
"""
import argparse
import json
import math
import os
import subprocess
import sys
import tempfile
import unicodedata

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from character import draw_nagaji, draw_photo_me  # noqa: E402

FONTS = os.path.join(HERE, "..", "assets", "fonts")
W, H, FPS = 1080, 1920, 30
INK = (52, 44, 58)
LINE = (70, 58, 66)
WALL = (250, 238, 220)
WALL2 = (244, 226, 204)
FLOOR = (222, 196, 166)
DESK = (214, 170, 124)
DESK_D = (186, 140, 98)
MON = (70, 74, 92)
SCREEN_BG = (236, 230, 246)
THEMES = {  # "theme" ใน plan (ระดับบนสุดหรือรายฉาก)
    "warm": {},  # ครีมอบอุ่น (แบบเดิม)
    "colorful": {  # สดใสหลายสี (เพิ่ม 2026-11-29)
        "WALL": (222, 210, 255), "WALL2": (255, 255, 255), "FLOOR": (255, 200, 150),
        "DESK": (255, 172, 128), "DESK_D": (246, 128, 120), "MON": (120, 96, 214), "SCREEN_BG": (255, 236, 176),
    },
}
_BASE = dict(WALL=WALL, WALL2=WALL2, FLOOR=FLOOR, DESK=DESK, DESK_D=DESK_D, MON=MON, SCREEN_BG=SCREEN_BG)
RAINBOW = [(255, 107, 129), (255, 166, 77), (255, 214, 79), (110, 210, 130), (90, 176, 255), (170, 120, 255)]


def set_theme(name):
    g = globals()
    g.update(_BASE)
    g.update(THEMES.get(name or "warm", {}))
    return name == "colorful"


def bunting(d, y=150):
    """ธงราวสีรุ้งพาดบนผนัง"""
    d.line((-10, y, W + 10, y + 30), fill=LINE, width=4)
    for i, x in enumerate(range(10, W, 76)):
        yy = y + 30 * x / W
        d.polygon([(x, yy), (x + 62, yy + 2), (x + 31, yy + 70)], fill=RAINBOW[i % 6], outline=LINE)


def wall_dots(d, y0, y1):
    for r_, y in enumerate(range(y0, y1, 70)):
        for x in range(35 + (r_ % 2) * 35, W, 70):
            d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=WALL2)


def wainscot(d, y0, y1):
    """ผนังช่วงล่างสีมิ้นต์ + ขอบเหลือง"""
    d.rectangle((0, y0, W, y1), fill=(186, 236, 212))
    for x in range(0, W, 60):
        d.line((x, y0, x, y1), fill=(160, 220, 194), width=6)
    d.rectangle((0, y0 - 14, W, y0 + 6), fill=(255, 214, 79), outline=LINE, width=4)


def rainbow_sticker(d, cx, cy, r=70):
    for i, col in enumerate(RAINBOW[:5]):
        rr = r - i * 12
        d.pieslice((cx - rr, cy - rr, cx + rr, cy + rr), 180, 360, fill=col)
    d.pieslice((cx - r + 60, cy - r + 60, cx + r - 60, cy + r - 60), 180, 360, fill=WALL)
    for dx in (-r + 6, r - 6):
        d.ellipse((cx + dx - 26, cy - 14, cx + dx + 26, cy + 18), fill=(255, 255, 255), outline=LINE, width=3)


def wall_clock(d, cx, cy, r=56):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(255, 255, 255), outline=(255, 107, 129), width=12)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=LINE, width=4)
    d.line((cx, cy, cx, cy - r * 0.6), fill=LINE, width=6)
    d.line((cx, cy, cx + r * 0.45, cy + 6), fill=LINE, width=6)
    d.ellipse((cx - 6, cy - 6, cx + 6, cy + 6), fill=(255, 107, 129))
SKY_DAY = ((166, 214, 246), (214, 236, 252))
SKY_NIGHT = ((44, 52, 98), (88, 82, 140))
PINK_BG = (255, 214, 231)
PINK_FG = (122, 14, 59)
ACCENT = (232, 90, 150)
OK = 5  # ความหนาเส้นขอบการ์ตูน
DIALOG_BOTTOM = H - 470  # ขอบล่างกล่องข้อความ (เหนือปุ่ม/แคปชันของ TikTok)

_font_cache = {}


def F(name, size):
    key = (name, size)
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(os.path.join(FONTS, name), size,
                                              layout_engine=ImageFont.Layout.RAQM)
    return _font_cache[key]


def hexcol(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def ease_back(x):  # เด้งเกินนิด ๆ แล้วเข้าที่
    x = max(0.0, min(1.0, x))
    c = 1.70158
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2


def ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def box(d, xy, fill, r=18, w=OK, outline=LINE, shadow=True):
    x0, y0, x1, y1 = xy
    if shadow:
        d.rounded_rectangle((x0 + 7, y0 + 9, x1 + 7, y1 + 9), radius=r, fill=(0, 0, 0, 40))
    d.rounded_rectangle(xy, radius=r, fill=fill, outline=outline, width=w)


# ---------------------------------------------------------------- จอคอม
def monitor_screen(kind, w, h):
    im = Image.new("RGBA", (w, h), (255, 255, 255, 255))
    d = ImageDraw.Draw(im)
    s = w / 300
    if kind == "code":
        d.rectangle((0, 0, w, h), fill=(40, 44, 62))
        cols = [(255, 121, 168), (120, 200, 255), (255, 214, 120), (150, 226, 160), (200, 190, 255)]
        y, i = 14 * s, 0
        while y < h - 10 * s:
            indent = [0, 1, 2, 2, 1, 0, 1, 2][i % 8] * 16 * s
            x = 12 * s + indent
            for j in range(1 + (i * 7) % 3):
                ln = (24 + (i * 13 + j * 29) % 60) * s
                d.rounded_rectangle((x, y, min(w - 10 * s, x + ln), y + 7 * s), radius=3 * s,
                                    fill=cols[(i + j) % len(cols)])
                x += ln + 8 * s
            y += 16 * s
            i += 1
    elif kind == "sheet":
        d.rectangle((0, 0, w, 22 * s), fill=(33, 150, 83))
        d.rounded_rectangle((8 * s, 6 * s, 60 * s, 16 * s), radius=4 * s, fill=(255, 255, 255))
        cw, ch = 46 * s, 18 * s
        for r in range(int((h - 22 * s) / ch) + 1):
            for c in range(int(w / cw) + 1):
                x0, y0 = c * cw, 22 * s + r * ch
                fill = (224, 242, 230) if r == 0 else ((255, 249, 196) if (r, c) in ((3, 2), (4, 2)) else None)
                d.rectangle((x0, y0, x0 + cw, y0 + ch), fill=fill, outline=(205, 215, 210), width=max(1, int(s)))
                if r > 0 and c > 0 and (r + c) % 3:
                    d.rounded_rectangle((x0 + 6 * s, y0 + 6 * s, x0 + (18 + (r * c) % 20) * s, y0 + 11 * s),
                                        radius=2 * s, fill=(150, 160, 170))
    elif kind == "chart":
        d.rectangle((0, 0, w, h), fill=(250, 250, 255))
        base = h - 18 * s
        vals = [0.35, 0.55, 0.45, 0.75, 0.6, 0.9]
        bw = (w - 40 * s) / len(vals)
        for i, v in enumerate(vals):
            x0 = 20 * s + i * bw + 6 * s
            d.rounded_rectangle((x0, base - v * (h - 50 * s), x0 + bw - 12 * s, base), radius=5 * s,
                                fill=[(120, 170, 255), (255, 150, 190)][i % 2])
        d.line((14 * s, base, w - 14 * s, base), fill=(150, 150, 170), width=int(2 * s))
        d.rounded_rectangle((16 * s, 12 * s, 120 * s, 22 * s), radius=4 * s, fill=(200, 200, 220))
    elif kind == "mail":
        d.rectangle((0, 0, 70 * s, h), fill=(236, 240, 250))
        for i in range(int(h / (30 * s))):
            y = 8 * s + i * 30 * s
            d.ellipse((80 * s, y + 4 * s, 96 * s, y + 20 * s), fill=[(255, 160, 120), (130, 190, 255), (180, 140, 255)][i % 3])
            d.rounded_rectangle((104 * s, y + 5 * s, 190 * s, y + 11 * s), radius=3 * s,
                                fill=(60, 60, 80) if i < 3 else (170, 170, 185))
            d.rounded_rectangle((104 * s, y + 15 * s, 270 * s, y + 20 * s), radius=3 * s, fill=(200, 200, 210))
            if i < 3:
                d.ellipse((276 * s, y + 9 * s, 284 * s, y + 17 * s), fill=ACCENT)
    elif kind == "error":
        d.rectangle((0, 0, w, h), fill=(255, 236, 236))
        bx = (30 * s, 25 * s, w - 30 * s, h - 25 * s)
        d.rounded_rectangle(bx, radius=8 * s, fill=(255, 255, 255), outline=(220, 70, 80), width=int(3 * s))
        d.rectangle((bx[0], bx[1], bx[2], bx[1] + 18 * s), fill=(220, 70, 80))
        cx, cy = w / 2, (bx[1] + bx[3]) / 2 + 6 * s
        d.ellipse((cx - 22 * s, cy - 22 * s, cx + 22 * s, cy + 22 * s), fill=(230, 70, 80))
        d.line((cx - 9 * s, cy - 9 * s, cx + 9 * s, cy + 9 * s), fill="white", width=int(5 * s))
        d.line((cx + 9 * s, cy - 9 * s, cx - 9 * s, cy + 9 * s), fill="white", width=int(5 * s))
    elif kind == "ai":
        d.rectangle((0, 0, w, h), fill=(246, 244, 255))
        y = 12 * s
        for i in range(6):
            mine = i % 2 == 0
            ln = (110 + (i * 37) % 90) * s
            x0 = w - 12 * s - ln if mine else 12 * s
            d.rounded_rectangle((x0, y, x0 + ln, y + 26 * s), radius=10 * s,
                                fill=(255, 205, 225) if mine else (220, 214, 255))
            y += 34 * s
            if y > h - 30 * s:
                break
    return im


# ---------------------------------------------------------------- เพื่อนร่วมงาน (การ์ตูนง่าย ๆ ของทีมเอง)
def draw_coworker(hair="short", shirt=(108, 142, 245), skin=(255, 222, 200), hair_col=(60, 46, 48),
                  glasses=False, talk=False, height=420):
    S = 2
    w, h = 300 * S, 420 * S
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    lw = 6 * S
    # ตัว
    d.rounded_rectangle((60 * S, 250 * S, 240 * S, 420 * S + 40), radius=70 * S, fill=shirt, outline=LINE, width=lw)
    d.polygon([(120 * S, 252 * S), (150 * S, 290 * S), (180 * S, 252 * S)], fill=(255, 255, 255), outline=LINE)
    # ผมด้านหลัง (ผมยาว)
    if hair == "long":
        d.rounded_rectangle((52 * S, 70 * S, 248 * S, 300 * S), radius=90 * S, fill=hair_col, outline=LINE, width=lw)
    # หัว
    d.ellipse((62 * S, 60 * S, 238 * S, 250 * S), fill=skin, outline=LINE, width=lw)
    # ผมด้านหน้า
    if hair in ("short", "long"):
        d.chord((58 * S, 50 * S, 242 * S, 210 * S), 180, 360, fill=hair_col, outline=LINE, width=lw)
    elif hair == "bun":
        d.ellipse((115 * S, 18 * S, 185 * S, 82 * S), fill=hair_col, outline=LINE, width=lw)
        d.chord((58 * S, 50 * S, 242 * S, 200 * S), 180, 360, fill=hair_col, outline=LINE, width=lw)
    elif hair == "spiky":
        pts = [(60, 140), (70, 70), (100, 80), (115, 40), (145, 70), (170, 35), (190, 75), (225, 60), (240, 140)]
        d.polygon([(x * S, y * S) for x, y in pts], fill=hair_col, outline=LINE)
    # ตา แก้ม ปาก
    for ex in (118, 182):
        d.ellipse(((ex - 9) * S, 160 * S, (ex + 9) * S, 182 * S), fill=INK)
        d.ellipse(((ex - 3) * S, 163 * S, (ex + 2) * S, 169 * S), fill=(255, 255, 255))
    for bx in (95, 205):
        d.ellipse(((bx - 16) * S, 190 * S, (bx + 16) * S, 204 * S), fill=(255, 160, 170))
    if glasses:
        for ex in (118, 182):
            d.ellipse(((ex - 26) * S, 146 * S, (ex + 26) * S, 196 * S), outline=INK, width=4 * S)
        d.line((144 * S, 168 * S, 156 * S, 168 * S), fill=INK, width=4 * S)
    if talk:
        d.ellipse((136 * S, 200 * S, 164 * S, 226 * S), fill=(170, 60, 80), outline=LINE, width=3 * S)
    else:
        d.arc((132 * S, 192 * S, 168 * S, 218 * S), 20, 160, fill=LINE, width=4 * S)
    im = im.resize((w // S, h // S), Image.LANCZOS)
    # ขอบสติกเกอร์ขาว ให้เข้าชุดกับน้องนางางิ
    a = im.getchannel("A").point(lambda v: 255 if v > 20 else 0)
    rim = a.filter(ImageFilter.MaxFilter(11))
    out = Image.new("RGBA", im.size, (255, 255, 255, 0))
    out.putalpha(rim)
    out.alpha_composite(im)
    return out.resize((int(out.width * height / out.height), height), Image.LANCZOS)


# ---------------------------------------------------------------- ฉาก
def draw_window(d, x0, y0, x1, y1, night):
    top, bot = SKY_NIGHT if night else SKY_DAY
    for y in range(y0, y1):
        k = (y - y0) / max(1, y1 - y0)
        d.line((x0, y, x1, y), fill=tuple(int(top[i] + (bot[i] - top[i]) * k) for i in range(3)))
    if night:
        for sx, sy in ((0.2, 0.25), (0.7, 0.18), (0.45, 0.5), (0.85, 0.6)):
            x, y = x0 + (x1 - x0) * sx, y0 + (y1 - y0) * sy
            d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=(255, 245, 200))
        d.ellipse((x1 - 110, y0 + 40, x1 - 50, y0 + 100), fill=(255, 240, 190))
    else:
        for cx, cy, r in ((0.3, 0.35, 40), (0.72, 0.6, 32)):
            x, y = x0 + (x1 - x0) * cx, y0 + (y1 - y0) * cy
            for dx, rr in ((-r, r * 0.7), (0, r), (r, r * 0.75)):
                d.ellipse((x + dx - rr, y - rr, x + dx + rr, y + rr * 0.8), fill=(255, 255, 255))
    d.rectangle((x0, y0, x1, y1), outline=LINE, width=OK + 3)
    d.line(((x0 + x1) / 2, y0, (x0 + x1) / 2, y1), fill=LINE, width=OK + 1)
    d.line((x0, (y0 + y1) / 2, x1, (y0 + y1) / 2), fill=LINE, width=OK + 1)


def draw_plant(d, cx, base, s=1.0):
    for ang, ln in ((-40, 90), (-15, 110), (10, 105), (35, 85), (-65, 70), (60, 70)):
        a = math.radians(ang - 90)
        tx, ty = cx + math.cos(a) * ln * s, base - 50 * s + math.sin(a) * ln * s
        d.ellipse((tx - 20 * s, ty - 30 * s, tx + 20 * s, ty + 30 * s), fill=(120, 190, 120), outline=LINE, width=4)
    d.polygon([(cx - 40 * s, base - 60 * s), (cx + 40 * s, base - 60 * s), (cx + 30 * s, base), (cx - 30 * s, base)],
              fill=(240, 140, 110), outline=LINE)


def draw_monitor(im, d, x0, y0, x1, y1, kind):
    box(d, (x0, y0, x1, y1), MON, r=16)
    pad = 16
    scr = monitor_screen(kind, x1 - x0 - 2 * pad, y1 - y0 - 2 * pad)
    im.alpha_composite(scr, (x0 + pad, y0 + pad))
    cx = (x0 + x1) // 2
    d.rectangle((cx - 18, y1, cx + 18, y1 + 50), fill=(120, 124, 140), outline=LINE, width=4)
    d.rounded_rectangle((cx - 80, y1 + 44, cx + 80, y1 + 62), radius=8, fill=(120, 124, 140), outline=LINE, width=4)


def build_bg(sc):
    """ฉากพื้นหลัง (ทุกอย่างที่อยู่หลังตัวละคร) + ชั้นหน้า (โต๊ะที่บังตัวละคร)"""
    kind = sc.get("bg", "desk")
    night = sc.get("time") == "night"
    colorful = set_theme(sc.get("theme"))
    bg = Image.new("RGBA", (W, H), WALL + (255,))
    fg = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d, f = ImageDraw.Draw(bg), ImageDraw.Draw(fg)
    if colorful:  # ผนังม่วงพาสเทลลายจุด + ผนังล่างมิ้นต์ + ธงราวสีรุ้ง
        wall_dots(d, 40, 900)
        wainscot(d, 900, 1180)
        if kind != "screen":
            bunting(d, 180)
    else:  # ลายผนังเส้นตั้งบาง ๆ
        for x in range(0, W, 90):
            d.rectangle((x, 0, x + 44, H), fill=WALL2)
    d.rectangle((0, 1180, W, H), fill=FLOOR)
    if kind == "screen":
        d.rectangle((0, 0, W, H), fill=SCREEN_BG)
        if colorful:
            for r_, y in enumerate(range(40, 1200, 80)):
                for x in range(40 + (r_ % 2) * 40, W, 80):
                    d.ellipse((x - 10, y - 10, x + 10, y + 10), fill=RAINBOW[(r_ + x // 80) % 6] + (255,))
        draw_monitor(bg, d, 70, 330, W - 70, 1060, sc.get("monitor", "sheet"))
        f.rectangle((0, 1150, W, H), fill=DESK, outline=LINE, width=OK)
        f.rectangle((0, 1150, W, 1185), fill=DESK_D)
        return bg, fg
    if kind == "meeting":
        # ไวต์บอร์ด
        box(d, (170, 260, 910, 640), (255, 255, 255), r=14)
        d.rectangle((170, 600, 910, 640), fill=(210, 214, 226), outline=LINE, width=OK)
        for i, (ln, col) in enumerate(((420, (90, 140, 240)), (300, ACCENT), (360, (90, 140, 240)))):
            d.rounded_rectangle((230, 320 + i * 70, 230 + ln, 344 + i * 70), radius=10, fill=col)
        d.ellipse((720, 330, 840, 450), outline=(240, 160, 60), width=10)
        d.line((700, 520, 860, 470), fill=(240, 160, 60), width=10)
        if colorful:
            box(d, (170, 260, 910, 640), (255, 255, 255), r=14, outline=(120, 96, 214), w=10)
            for i, (ln, col) in enumerate(((420, RAINBOW[4]), (300, RAINBOW[0]), (360, RAINBOW[3]))):
                d.rounded_rectangle((230, 320 + i * 70, 230 + ln, 344 + i * 70), radius=10, fill=col)
            d.ellipse((720, 330, 840, 450), outline=RAINBOW[1], width=10)
            d.line((700, 520, 860, 470), fill=RAINBOW[5], width=10)
            wall_clock(d, 990, 330, 50)
        draw_plant(d, 80, 1180, 1.1)
        draw_plant(d, W - 80, 1180, 1.1)
        # โต๊ะประชุม (ชั้นหน้า)
        f.rounded_rectangle((40, 1060, W - 40, 1200), radius=30, fill=DESK, outline=LINE, width=OK)
        f.rectangle((90, 1196, W - 90, 1420), fill=DESK_D, outline=LINE, width=OK)
        for x in (200, 470, 740):
            f.rounded_rectangle((x, 1080, x + 140, 1130), radius=10, fill=(255, 255, 255), outline=LINE, width=4)
        return bg, fg
    # desk
    draw_window(d, 600, 250, 1000, 640, night)
    # ชั้นวาง + ของ
    d.rectangle((70, 470, 470, 495), fill=DESK_D, outline=LINE, width=OK)
    books = ((100, 110, (255, 160, 170)), (140, 130, (130, 180, 250)), (182, 100, (255, 210, 110)), (220, 120, (160, 210, 160)))
    if colorful:
        books = tuple((100 + i * 34, (110, 130, 100, 120, 95, 125)[i], RAINBOW[i]) for i in range(6))
    for i, (x, hh, col) in enumerate(books):
        d.rectangle((x, 470 - hh, x + (30 if colorful else 36), 470), fill=col, outline=LINE, width=4)
    if colorful:
        rainbow_sticker(d, 520, 690, 64)
        wall_clock(d, 520, 330, 52)
    draw_plant(d, 400, 470, 0.8)
    # โพสต์อิทบนผนัง
    for i, (x, y, col) in enumerate(((90, 560, (255, 236, 130)), (200, 590, (255, 190, 210)), (310, 555, (180, 225, 255)))):
        d.rectangle((x, y, x + 90, y + 90), fill=col, outline=LINE, width=4)
        d.line((x + 15, y + 35, x + 70, y + 35), fill=(150, 140, 140), width=4)
        d.line((x + 15, y + 55, x + 60, y + 55), fill=(150, 140, 140), width=4)
    # จอคอม (หลังตัวละคร ด้านซ้าย)
    draw_monitor(bg, d, 40, 760, 430, 1010, sc.get("monitor", "sheet"))
    # โต๊ะ (ชั้นหน้า บังช่วงล่างตัวละคร)
    f.rectangle((0, 1080, W, 1140), fill=DESK, outline=LINE, width=OK)
    f.rectangle((0, 1136, W, H), fill=DESK_D, outline=LINE, width=OK)
    # คีย์บอร์ด แก้ว ต้นไม้
    f.rounded_rectangle((90, 1050, 360, 1092), radius=10, fill=(236, 236, 244), outline=LINE, width=4)
    f.rounded_rectangle((830, 980, 910, 1090), radius=14, fill=(255, 255, 255), outline=LINE, width=OK)
    f.arc((885, 1005, 945, 1065), -90, 90, fill=LINE, width=OK)
    f.rectangle((842, 992, 898, 1004), fill=(150, 100, 70))
    draw_plant(f, 1010, 1090, 0.6)
    return bg, fg


# ---------------------------------------------------------------- การ์ดเด้ง
POS = {"tl": (300, 330), "tr": (780, 330), "tc": (540, 300), "ml": (300, 700), "mr": (780, 700),
       "bl": (300, 960), "br": (780, 960)}


def text_lines(d, x, y, text, font, fill, lh):
    for i, ln in enumerate(text.split("\n")):
        d.text((x, y + i * lh), ln, font=font, fill=fill, anchor="la")


def render_card(c, t_local):
    typ = c.get("type", "chat")
    if typ == "chat":
        lines = c.get("text", "").split("\n")
        f, fb, fs = F("Prompt-Medium.ttf", 34), F("Prompt-SemiBold.ttf", 34), F("Prompt-SemiBold.ttf", 28)
        w = max(440, int(max(f.getlength(l) for l in lines)) + 80)
        h = 140 + 48 * len(lines)
        im = Image.new("RGBA", (w + 20, h + 20), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        box(d, (0, 0, w, h), (255, 255, 255), r=22)
        col = hexcol(c["color"]) if c.get("color") else (124, 92, 230)
        d.rounded_rectangle((OK, OK, w - OK, 62), radius=18, fill=col)
        d.rectangle((OK, 40, w - OK, 62), fill=col)
        d.ellipse((22, 14, 54, 46), fill=(255, 255, 255))
        d.text((68, 31), c.get("app", "Chat"), font=fs, fill=(255, 255, 255), anchor="lm")
        d.text((30, 80), c.get("from", ""), font=fb, fill=col, anchor="la")
        text_lines(d, 30, 128, c.get("text", ""), f, INK, 48)
        return im
    if typ == "doc":
        items = c.get("items", [])
        f, ft = F("Prompt-Medium.ttf", 32), F("Prompt-SemiBold.ttf", 34)
        w = max(460, int(max([ft.getlength(c.get("title", ""))] + [f.getlength(i) for i in items])) + 100)
        h = 96 + 50 * len(items) + 20
        im = Image.new("RGBA", (w + 20, h + 20), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        box(d, (0, 0, w, h), (255, 255, 255), r=16)
        d.rounded_rectangle((OK, OK, w - OK, 74), radius=12, fill=(255, 232, 150))
        d.line((OK, 74, w - OK, 74), fill=LINE, width=4)
        d.text((28, 40), c.get("title", ""), font=ft, fill=INK, anchor="lm")
        for i, it in enumerate(items):
            y = 100 + 50 * i
            d.rounded_rectangle((28, y + 8, 52, y + 32), radius=6, outline=LINE, width=4,
                                fill=(140, 210, 150) if i < c.get("done", 0) else (255, 255, 255))
            d.text((68, y + 20), it, font=f, fill=INK, anchor="lm")
        return im
    if typ == "counter":
        ft, fn = F("Kanit-SemiBold.ttf", 32), F("Kanit-Bold.ttf", 92)
        v0, v1 = float(c.get("from", c.get("value", 0))), float(c.get("value", 0))
        k = ease(t_local / max(0.01, c.get("count", 1.2)))
        val = str(int(round(v0 + (v1 - v0) * k)))
        w = max(420, int(ft.getlength(c.get("label", ""))) + 230)
        im = Image.new("RGBA", (w + 20, 170), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        box(d, (0, 0, w, 150), (255, 255, 255), r=18)
        d.rounded_rectangle((OK, OK, w - OK, 150 - OK), radius=14, fill=(255, 255, 255))
        d.rectangle((OK, OK, w - 170, 150 - OK), fill=(46, 52, 80))
        d.text((24, 75), c.get("label", ""), font=ft, fill=(255, 255, 255), anchor="lm")
        d.text((w - 85, 72), val, font=fn, fill=ACCENT, anchor="mm")
        return im
    if typ == "sticky":
        f = F("Prompt-SemiBold.ttf", 36)
        lines = c.get("text", "").split("\n")
        s = max(300, int(max(f.getlength(l) for l in lines)) + 70)
        im = Image.new("RGBA", (s + 20, s + 20), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rectangle((8, 10, s + 8, s + 10), fill=(0, 0, 0, 40))
        col = hexcol(c["color"]) if c.get("color") else (255, 236, 130)
        d.rectangle((0, 0, s, s), fill=col, outline=LINE, width=OK)
        d.rectangle((s / 2 - 60, -2, s / 2 + 60, 30), fill=(255, 255, 255, 170))
        lh = 52
        y0 = s / 2 - lh * len(lines) / 2 + 10
        for i, ln in enumerate(lines):
            d.text((s / 2, y0 + i * lh), ln, font=f, fill=INK, anchor="mm")
        return im.rotate(c.get("tilt", -5), resample=Image.BICUBIC, expand=True)
    if typ == "notif":
        f = F("Prompt-SemiBold.ttf", 34)
        w = int(f.getlength(c.get("text", ""))) + 110
        im = Image.new("RGBA", (w + 20, 100), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        box(d, (0, 0, w, 80), (255, 255, 255), r=40)
        d.ellipse((22, 22, 58, 58), fill=(240, 70, 90))
        d.text((40, 40), "!", font=F("Kanit-Bold.ttf", 30), fill="white", anchor="mm")
        d.text((76, 40), c.get("text", ""), font=f, fill=INK, anchor="lm")
        return im
    raise SystemExit(f"ไม่รู้จักการ์ดแบบ {typ}")


def paste_center(dst, im, cx, cy, scale=1.0, alpha=1.0):
    if scale <= 0.01 or alpha <= 0.01:
        return
    if abs(scale - 1) > 0.005:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BICUBIC)
    if alpha < 0.99:
        im = im.copy()
        im.putalpha(im.getchannel("A").point(lambda v: int(v * alpha)))
    dst.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))


# ---------------------------------------------------------------- กล่องข้อความ
def clusters(s):
    """แบ่งข้อความเป็นหน่วยที่พิมพ์ทีละตัวได้ โดยไม่แยกสระบน/ล่าง/วรรณยุกต์ออกจากพยัญชนะ"""
    out = []
    for ch in s:
        if out and (unicodedata.category(ch) == "Mn" or ch == "ำ"):
            out[-1] += ch
        else:
            out.append(ch)
    return out


def parse_dialog(text):
    """คืน [(cluster, highlight)] ทั้งข้อความ รวม \n"""
    res, hl, buf = [], False, ""
    for ch in text:
        if ch in "[]":
            res += [(c, hl) for c in clusters(buf)]
            buf, hl = "", ch == "["
        else:
            buf += ch
    res += [(c, hl) for c in clusters(buf)]
    return res


def render_dialog(dg, n_show, blink):
    f = F("Prompt-Medium.ttf", dg.get("size", 50))
    fn, fnote = F("Prompt-SemiBold.ttf", 38), F("Prompt-Medium.ttf", 30)
    units = parse_dialog(dg["text"])
    lines, cur = [], []
    for u in units:
        if u[0] == "\n":
            lines.append(cur)
            cur = []
        else:
            cur.append(u)
    lines.append(cur)
    asc, desc = f.getmetrics()
    lh = int((asc + desc) * 1.25)
    has_note = bool(dg.get("note"))
    bw = W - 2 * 56
    bh = 60 + lh * len(lines) + (44 if has_note else 0)
    im = Image.new("RGBA", (bw + 20, bh + 80), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    top = 56 if dg.get("name") else 4
    box(d, (0, top, bw, top + bh), (255, 255, 255), r=26, w=OK + 1)
    if dg.get("name"):
        nw = int(fn.getlength(dg["name"])) + 60
        col = hexcol(dg["color"]) if dg.get("color") else ACCENT
        d.rounded_rectangle((34, 4, 34 + nw, 76), radius=22, fill=col, outline=LINE, width=OK)
        d.text((34 + nw / 2, 40), dg["name"], font=fn, fill=(255, 255, 255), anchor="mm")
    y = top + 40
    if has_note:
        d.text((44, y + 4), dg["note"], font=fnote, fill=(150, 130, 140), anchor="la")
        y += 44
    shown = 0
    for ln in lines:
        segs = []  # รวม cluster ติดกันที่ไฮไลต์เหมือนกัน
        for c, hl in ln:
            if shown >= n_show:
                break
            shown += 1
            if segs and segs[-1][1] == hl:
                segs[-1][0] += c
            else:
                segs.append([c, hl])
        shown += 1  # \n นับเป็น 1 หน่วย
        x = 44
        for s, hl in segs:
            wdt = f.getlength(s)
            if hl:
                d.rounded_rectangle((x - 4, y + 6, x + wdt + 22, y + lh - 2), radius=14, fill=PINK_BG)
                d.text((x + 9, y + 4), s, font=f, fill=PINK_FG, anchor="la")
                wdt += 26
            else:
                d.text((x, y + 4), s, font=f, fill=INK, anchor="la")
            x += wdt
        y += lh
    if blink:
        bx, by = bw - 50, top + bh - 40
        d.polygon([(bx - 14, by - 8), (bx + 14, by - 8), (bx, by + 10)], fill=ACCENT)
    return im, len(units)


# ---------------------------------------------------------------- ตัวละคร
class Cast:
    """me = {"photo": "me-smile.png", "faces": {"talk": "me-talk.png", "surprised": "me-wow.png"}}
    ถ้ามี me → ใช้หน้าจริงที่ไดคัทแล้ว (face_cutout.py) บนตัวการ์ตูน แทนน้องนางางิ"""

    def __init__(self, me=None, base=""):
        self.cache = {}
        self.me = me
        self.heads = {}
        if me:
            def ld(p):
                return Image.open(p if os.path.isabs(p) else os.path.join(base, p)).convert("RGBA")
            self.heads["default"] = ld(me["photo"])
            for k, v in me.get("faces", {}).items():
                self.heads[k] = ld(v)

    def has_face(self, face):
        return not self.me or face in self.heads

    def nagaji(self, pose, face, height, outfit):
        key = ("n", pose, face, height, outfit)
        if key not in self.cache:
            if self.me:
                head = self.heads.get(face, self.heads["default"])
                self.cache[key] = draw_photo_me(head, pose=pose, height=height, outfit=self.me.get("outfit", "office"),
                                                head_w=self.me.get("head_w", 400))
            else:
                self.cache[key] = draw_nagaji(pose=pose, face=face, height=height, outfit=outfit)
        return self.cache[key]

    def cow(self, spec, talk, height):
        key = ("c", json.dumps(spec, sort_keys=True), talk, height)
        if key not in self.cache and spec.get("preset"):  # ทีมประจำ: may / beam / boss (team.py)
            from team import draw_teammate
            extra = {"shirt": spec["shirt"]} if spec.get("preset") == "beam" and spec.get("shirt") else {}
            self.cache[key] = draw_teammate(spec["preset"], talk=talk, height=height, **extra)
        if key not in self.cache:
            kw = dict(hair=spec.get("hair", "short"), glasses=spec.get("glasses", False), talk=talk, height=height)
            for k in ("shirt", "skin", "hair_col"):
                if spec.get(k):
                    kw[k] = hexcol(spec[k])
            self.cache[key] = draw_coworker(**kw)
        return self.cache[key]


DOTS = 0.45  # เวลาที่ฟอง "•••" โผล่ก่อนข้อความ (แบบ iso)
POS_ISO = {"tl": (280, 250), "tr": (800, 250), "tc": (540, 240), "ml": (280, 470), "mr": (800, 470),
           "bl": (280, 1600), "br": (800, 1600)}


def iso_frame(sc, si, t, tl, cast, built, cache, cps):
    """เฟรมแบบห้องไอโซเมตริก: ห้องเด้งเข้า + ตัวละคร + การ์ดสติกเกอร์ + ฟองแชต"""
    import iso_room as ir
    kind = sc.get("bg", "desk")
    cows = sc.get("coworkers", [])[:3]
    if si not in built:
        if sc.get("look") == "itroom":
            import itroom
            bg, fg, sp = itroom.build(kind, n_cows=len(cows), accent=sc.get("accent") or sc.get("solo") or "me",
                                      theme=sc.get("theme", "sky"))
        elif sc.get("look") == "blueprint":
            import blueprint
            bg, fg, sp = blueprint.build(kind, n_cows=len(cows), accent=sc.get("accent") or sc.get("solo") or "me")
        else:
            bg, fg, sp = ir.build_room(kind, sc.get("time", "day"), n_cows=len(cows), split=True, dev=sc.get("dev", False))
        if kind == "screen":
            x0, y0, x1, y1 = sp["screen"]
            bg = bg.copy()
            bg.alpha_composite(monitor_screen(sc.get("monitor", "ai"), x1 - x0, y1 - y0), (x0, y0))
        built[si] = (bg, fg, sp)
    bg, fg, sp = built[si]
    # ใครพูดอยู่
    active, speaker, typing = None, None, False
    for di, dg in enumerate(sc.get("dialog", [])):
        if dg["at"] <= tl < dg.get("until", sc["end"] - sc["start"]):
            active = (di, dg)
    if active:
        di, dg = active
        n_units = len(parse_dialog(dg["text"]))
        n = n_units if dg.get("type") is False else int((tl - dg["at"] - DOTS) * dg.get("cps", cps))
        speaker = dg.get("speaker", "me")
        typing = 0 <= n < n_units
    mouth_open = typing and int(t / 0.12) % 2 == 0

    layer = bg.copy()
    heads = {}

    def put(img, foot, key, hop=0.0):
        x, y = foot
        layer.alpha_composite(img, (int(x - img.width / 2), int(y - img.height + 18 + hop)))
        heads[key] = (x, y - img.height + 40 + hop)

    bob = math.sin(t * 2.4) * 5
    me_talk = typing and speaker == "me"
    if kind == "desk" and sc.get("solo"):  # ฉากเดี่ยวของเพื่อนร่วมงาน (เช่น "solo": "po") ทำงานที่โต๊ะตัวเอง
        sid = sc["solo"]
        on = typing and speaker == sid
        img = cast.cow({"id": sid, "preset": sid}, mouth_open and on, 470)
        put(img, sp["me"], sid, bob + (-abs(math.sin(t * 9)) * 12 if on else 0))
    elif kind == "desk":
        face = "talk" if (mouth_open and me_talk) else sc.get("face", "smile")
        img = cast.nagaji(sc.get("pose", "stand"), face, 550, "office")
        img, dy = talk_wiggle(img, t, me_talk and cast.me and not cast.has_face("talk"))
        put(img, sp["me"], "me", bob + dy)
    elif kind == "meeting":
        row = sp["row"]
        me_slot = 1 if cows else 0
        others = [p for i, p in enumerate(row) if i != me_slot]
        for i, spec in enumerate(cows):
            sid = spec.get("id")
            on = typing and speaker == sid
            img = cast.cow(spec, mouth_open and on, 330)
            put(img, others[i], sid, (-abs(math.sin(t * 9)) * 12 if on else 0) + math.sin(t * 2 + i) * 3)
        face = "talk" if (mouth_open and me_talk) else sc.get("face", "smile")
        img = cast.nagaji(sc.get("pose", "stand"), face, 400, "office")
        img, dy = talk_wiggle(img, t, me_talk and cast.me and not cast.has_face("talk"))
        put(img, row[me_slot], "me", bob + dy)
    layer.alpha_composite(fg)
    if "glow" in sp:
        layer.alpha_composite(sp["glow"])
    tp = sc.get("team_pop")
    if tp and kind == "desk":  # ทีมเด้งเข้ามาฉลอง (ถือแก้ว กระโดดเชียร์)
        import iso_room as ir2
        spots_ = [ir2.P(*xy) for xy in ((2.0, 8.6), (7.6, 7.2), (8.6, 3.6))]
        for k_, who in enumerate(tp.get("who", [])[:3]):
            el = tl - tp["at"] - k_ * TEAM_STAGGER
            if el < 0:
                continue
            key = ("team", who)
            if key not in cache:
                body = cast.cow({"id": who, "preset": who}, False, 330)
                g = _glass((255, 214, 120) if k_ % 2 else (255, 170, 200)).resize((60, 100), Image.LANCZOS)
                g = g.rotate(-15, resample=Image.BICUBIC, expand=True)
                im_ = Image.new("RGBA", (body.width + 60, body.height + 20), (0, 0, 0, 0))
                im_.alpha_composite(body, (0, 20))
                im_.alpha_composite(g, (body.width - 40, int(body.height * 0.5)))
                cache[key] = im_
            im_ = cache[key]
            pk = ease_back(min(1.0, el / 0.35))
            hop = -abs(math.sin((el - 0.35) * 7)) * 22 if el > 0.35 else (1 - pk) * 160
            fx_, fy_ = spots_[k_]
            paste_center(layer, im_, fx_, fy_ - im_.height / 2 + 18 + hop, 0.3 + 0.7 * pk, min(1.0, el / 0.12))
    frame = sp["grad"].copy()
    k = min(1.0, tl / 0.4)
    if k < 1:  # ห้องเด้งเข้ามา
        sc_k = 0.55 + 0.45 * ease_back(k)
        paste_center(frame, layer, W / 2, H / 2 + 60 * (1 - sc_k), sc_k, min(1, tl / 0.12))
    else:
        frame.alpha_composite(layer)
    # การ์ดสติกเกอร์
    for ci, c in enumerate(sc.get("cards", [])):
        at = c.get("at", 0)
        until = c.get("until", sc["end"] - sc["start"])
        if not (at <= tl < until):
            continue
        kk = (tl - at) / 0.32
        out_k = 1 - ease((tl - (until - 0.2)) / 0.2) if tl > until - 0.2 else 1
        cx, cy = (c["x"], c["y"]) if "x" in c else POS_ISO[c.get("pos", "tc")]
        tilt = c.get("tilt", -4 if ci % 2 == 0 else 4)
        if c.get("type") == "counter":
            img = ir.sticker(render_card(c, tl - at), tilt)
        else:
            img = cache.setdefault(("isocard", si, ci), ir.sticker(render_card(dict(c, tilt=0), 0), tilt))
        paste_center(frame, img, cx, cy + math.sin(t * 2 + ci) * 5, (0.4 + 0.6 * ease_back(kk)) * out_k,
                     min(1, kk * 2) * out_k)
    # เอฟเฟกต์ฉลอง (พลุกระดาษ / ชนแก้ว)
    for fi_, fx in enumerate(sc.get("fx", [])):
        el = tl - fx["at"]
        if el < 0:
            continue
        if fx["type"] == "confetti" and el < fx.get("dur", 2.6):
            draw_confetti(frame, el, seed=si * 10 + fi_)
        elif fx["type"] == "cheers" and el < fx.get("dur", 2.4):
            draw_cheers(frame, el, fx.get("x", W / 2), fx.get("y", 520), cache)
    # ฟองแชต
    if active:
        di, dg = active
        mine = speaker == "me"
        el = tl - dg["at"]
        if el < DOTS and dg.get("type") is not False:
            img = ir.bubble("", mine=mine, typing_dots=(t * 1.6) % 1)
        else:
            key = ("bub", si, di, min(n, n_units))
            if key not in cache:
                cache[key] = ir.bubble(dg["text"], mine=mine, n_show=max(0, min(n, n_units)))
            img = cache[key]
        pop = 0.6 + 0.4 * ease_back(min(1, el / 0.2))
        if speaker in heads:
            hx, hy = heads[speaker]
            ir.place_bubble(frame, img, hx, max(hy, 330 + img.height), mine=mine, scale=pop)
        else:  # ไม่มีตัวละครในฉาก (จอคอม) → ฟองด้านล่างไม่มีหาง
            ir.place_bubble(frame, img, W / 2, 1440, mine=mine, scale=pop, tail=False)
    return frame


TEAM_STAGGER = 0.15  # ทีมเด้งเข้าทีละคน
CHEERS_HIT = 0.38  # เวลาที่แก้วกระทบกัน (นับจากเริ่มเอฟเฟกต์)
CONFETTI_COLS = [(255, 107, 129), (255, 166, 77), (255, 214, 79), (110, 210, 130), (90, 176, 255),
                 (170, 120, 255), (255, 150, 200)]


def draw_confetti(frame, el, seed=0, n=110):
    """พลุกระดาษปาร์ตี้: ยิงขึ้นจากมุมล่างซ้าย-ขวา แล้วโปรยลง หมุนวิ้ง ๆ"""
    import random
    rnd = random.Random(seed)
    d = ImageDraw.Draw(frame)
    for i in range(n):
        side = -1 if i % 2 else 1
        x0 = W / 2 + side * rnd.uniform(380, 520)
        y0 = H * rnd.uniform(0.55, 0.7)
        vx = -side * rnd.uniform(120, 520)
        vy = -rnd.uniform(1100, 1700)
        t = el
        drag = math.exp(-1.6 * t)
        x = x0 + vx * (1 - drag) / 1.6 + math.sin(t * 6 + i) * 18
        y = y0 + vy * (1 - drag) / 1.6 + 420 * t * t
        if y > H + 40:
            continue
        a = max(0.0, min(1.0, (2.6 - t) / 0.6))
        col = CONFETTI_COLS[i % len(CONFETTI_COLS)] + (int(255 * a),)
        ang = t * rnd.uniform(4, 10) + i
        w_, h_ = (16, 8) if i % 3 else (10, 10)
        cs, sn = math.cos(ang), math.sin(ang) * (0.3 + 0.7 * abs(math.sin(t * 5 + i)))
        pts = [(x + px * cs - py * sn, y + px * sn + py * cs) for px, py in
               ((-w_, -h_), (w_, -h_), (w_, h_), (-w_, h_))]
        if i % 5 == 0:
            d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=col)
        else:
            d.polygon(pts, fill=col)


def _glass(fill_col=(255, 214, 120)):
    """แก้วการ์ตูนขอบสติกเกอร์ (ใช้ชนแก้ว)"""
    S2 = 3
    im = Image.new("RGBA", (120 * S2, 200 * S2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    p = lambda pts: [(x * S2, y * S2) for x, y in pts]  # noqa: E731
    d.polygon(p([(20, 20), (100, 20), (88, 150), (32, 150)]), fill=(240, 250, 255))
    d.polygon(p([(26, 62), (94, 62), (88, 150), (32, 150)]), fill=fill_col)
    for k in range(5):
        x, y = 40 + k * 10, 120 - (k % 3) * 22
        d.ellipse(p([(x - 4, y - 4), (x + 4, y + 4)]), fill=(255, 255, 255))
    d.line(p([(20, 20), (100, 20), (88, 150), (32, 150), (20, 20)]), fill=LINE, width=6 * S2)
    d.rectangle(p([(54, 150), (66, 180)]), fill=(240, 250, 255), outline=LINE, width=4 * S2)
    d.rounded_rectangle(p([(30, 176), (90, 190)]), radius=6 * S2, fill=(240, 250, 255), outline=LINE, width=4 * S2)
    im = im.resize((120, 200), Image.LANCZOS)
    a = im.getchannel("A").point(lambda v: 255 if v > 20 else 0).filter(ImageFilter.MaxFilter(11))
    out = Image.new("RGBA", im.size, (255, 255, 255, 0))
    out.putalpha(a)
    out.alpha_composite(im)
    return out


def draw_cheers(frame, el, cx, cy, cache):
    """แก้ว 2 ใบเด้งเข้ามาชนกัน → ประกายแตก + ป้าย "เย้!" """
    if "glassL" not in cache:
        cache["glassL"] = _glass((255, 214, 120))
        cache["glassR"] = _glass((255, 170, 200))
    k = min(1.0, el / CHEERS_HIT)
    swing = ease(k)
    after = max(0.0, el - CHEERS_HIT)
    bounce = math.exp(-after * 6) * math.sin(after * 30) * 6 if after > 0 else 0
    alpha = min(1.0, el / 0.12) * max(0.0, min(1.0, (2.4 - el) / 0.4))
    for side, key in ((-1, "glassL"), (1, "glassR")):
        g = cache[key].rotate(side * -(35 - 20 * swing) + side * bounce, resample=Image.BICUBIC, expand=True)
        x = cx + side * (260 - 185 * swing)
        paste_center(frame, g, x, cy + 30 * (1 - swing), 0.8 + 0.2 * ease_back(k), alpha)
    if after > 0:
        d = ImageDraw.Draw(frame)
        r = 60 + after * 320
        fade = int(255 * max(0.0, 1 - after / 0.7))
        for i in range(10):
            ang = i * math.pi / 5
            x1, y1 = cx + math.cos(ang) * r * 0.55, cy - 60 + math.sin(ang) * r * 0.55
            x2, y2 = cx + math.cos(ang) * r, cy - 60 + math.sin(ang) * r
            d.line((x1, y1, x2, y2), fill=(255, 200, 80, fade), width=8)
        kk = min(1.0, after / 0.25)
        tag = cache.get("yay_tag")
        if tag is None:
            f = F("Prompt-SemiBold.ttf", 64)
            tw = int(f.getlength("เย้! ปิดบั๊กได้แล้ว")) + 70
            tag = Image.new("RGBA", (tw + 12, 120), (0, 0, 0, 0))
            td = ImageDraw.Draw(tag)
            td.rounded_rectangle((8, 12, tw + 8, 112), radius=50, fill=(0, 0, 0, 40))
            td.rounded_rectangle((0, 0, tw, 100), radius=50, fill=(255, 214, 79), outline=LINE, width=6)
            td.text((tw / 2, 50), "เย้! ปิดบั๊กได้แล้ว", font=f, fill=INK, anchor="mm")
            cache["yay_tag"] = tag = tag.rotate(-4, resample=Image.BICUBIC, expand=True)
        paste_center(frame, tag, cx, cy - 210, 0.5 + 0.5 * ease_back(kk), alpha * min(1, after / 0.1))


def talk_wiggle(img, t, on):
    """หน้าจริงขยับปากไม่ได้ → ตอนพูดให้ตัวโยกซ้ายขวา + เด้งเบา ๆ แทน"""
    if not on:
        return img, 0
    ang = math.sin(t * 11) * 2.5
    return img.rotate(ang, resample=Image.BICUBIC, center=(img.width / 2, img.height)), -abs(math.sin(t * 11)) * 8


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--music", choices=["office", "cute", "chill", "none"], default="office",
                    help="office = ลูฟายนุ่ม ๆ + เปียโนน่ารัก (ค่าเริ่มต้น) | cute = อูคูเลเล่ร่าเริง | chill = ช้า ๆ | none")
    ap.add_argument("--no-sfx", action="store_true", help="ปิดเสียงประกอบ (พิมพ์/แจ้งเตือน/วู้บ)")
    ap.add_argument("--no-typing", action="store_true", help="ปิดเฉพาะเสียงติ๊กตอนพิมพ์")
    ap.add_argument("--audio", help="เสียงพากย์ (ถ้ามี) — ผสมกับดนตรี โดยดนตรีเบาลงเหลือ ~20%%")
    ap.add_argument("--cps", type=float, default=16, help="ความเร็วพิมพ์ (ตัวอักษร/วินาที)")
    a = ap.parse_args()
    plan = json.load(open(a.plan, encoding="utf-8"))
    scenes = plan["scenes"]
    for sc in scenes:
        sc.setdefault("theme", plan.get("theme", "warm"))
        sc.setdefault("dev", plan.get("dev", False))  # ของตกแต่งสาย dev: เป็ดยาง บอร์ดงาน</>
    total = float(plan.get("duration", scenes[-1]["end"]))
    cast = Cast(plan.get("me"), os.path.dirname(os.path.abspath(a.plan)))
    built = {}
    cues = []  # เสียงประกอบ (name, เวลา)
    card_sfx = {"chat": "ping", "notif": "chime", "doc": "pop", "sticky": "pop", "counter": "pop"}
    iso = plan.get("style") == "iso"
    if plan.get("look"):  # หน้าตาฉากทั้งคลิป เช่น "blueprint" (ซีรีส์ ไอทีไม่ได้มีแค่ Dev)
        for sc_ in plan["scenes"]:
            sc_.setdefault("look", plan["look"])
            if plan.get("theme"):
                sc_.setdefault("theme", plan["theme"])
    dots = DOTS if iso else 0.0
    for si_, sc in enumerate(scenes):
        if iso and si_ > 0:
            cues.append(("pop", sc["start"] + 0.02))
        if sc.get("flash"):
            cues.append(("whoosh", max(0, sc["start"] - 0.2)))
        for c in sc.get("cards", []):
            cues.append((c.get("sfx", card_sfx.get(c.get("type", "chat"), "pop")), sc["start"] + c.get("at", 0)))
        tp = sc.get("team_pop")
        if tp:
            for k_ in range(len(tp.get("who", []))):
                cues.append(("boing" if k_ == 0 else "pop", sc["start"] + tp["at"] + k_ * TEAM_STAGGER))
        for fx in sc.get("fx", []):  # เอฟเฟกต์ฉลอง
            if fx["type"] == "confetti":
                cues.append(("yay", sc["start"] + fx["at"]))
            elif fx["type"] == "cheers":
                cues.append(("whoosh", sc["start"] + fx["at"]))
                cues.append(("clink", sc["start"] + fx["at"] + CHEERS_HIT))
                cues.append(("sparkle", sc["start"] + fx["at"] + CHEERS_HIT + 0.05))
        if a.no_typing:
            continue
        dl = sc.get("dialog", [])
        for di, dg in enumerate(dl):
            if dg.get("type") is False:
                continue
            end = sc["start"] + dg.get("until", sc["end"] - sc["start"])
            units = [u for u, _ in parse_dialog(dg["text"])]
            for i, u in enumerate(units):
                tt = sc["start"] + dg["at"] + dots + i / dg.get("cps", a.cps)
                if i % 2 == 0 and u not in (" ", "\n") and tt < end:  # ติ๊กทุก 2 ตัว ไม่ถี่เกิน
                    cues.append(("type", tt))

    tmp = tempfile.mkdtemp(prefix="office-")
    silent = os.path.join(tmp, "video.mp4")
    ff = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium",
                           "-crf", "20", "-pix_fmt", "yuv420p", silent], stdin=subprocess.PIPE)
    dlg_cache = {}
    for fi in range(int(round(total * FPS))):
        t = fi / FPS
        si = max([i for i, s in enumerate(scenes) if t >= s["start"]] or [0])
        sc = scenes[si]
        tl = t - sc["start"]
        if iso:
            ff.stdin.write(iso_frame(sc, si, t, tl, cast, built, dlg_cache, a.cps).convert("RGB").tobytes())
            continue
        if si not in built:
            built[si] = build_bg(sc)
        bg, fg = built[si]

        # ใครกำลังพูด
        speaker, typing = None, False
        active = []
        for di, dg in enumerate(sc.get("dialog", [])):
            if dg["at"] <= tl < dg.get("until", sc["end"] - sc["start"]):
                n_units = len(parse_dialog(dg["text"]))
                n = n_units if dg.get("type") is False else int((tl - dg["at"]) * a.cps)
                active.append((di, dg, min(n, n_units), n >= n_units))
                if n < n_units:
                    typing = True
                    speaker = dg.get("speaker") or ("me" if dg.get("name", "") in ("นางางิ", "น้องนางางิ", "") else None)
        mouth_open = typing and int(t / 0.12) % 2 == 0

        frame = bg.copy()
        kind = sc.get("bg", "desk")
        # ตัวละคร
        bob = math.sin(t * 2.4) * 6
        if kind == "meeting":
            cows = sc.get("coworkers", [])[:3]
            n = len(cows) + 1
            xs = [int(W * (i + 0.5) / n) for i in range(n)]
            me_slot = 1 if cows else 0  # นางางิอยู่ช่องที่ 2 จากซ้าย
            others = [x for i, x in enumerate(xs) if i != me_slot]
            for i, spec in enumerate(cows):
                talk = mouth_open and speaker == spec.get("id")
                hop = -abs(math.sin(t * 9)) * 14 if (typing and speaker == spec.get("id")) else 0
                img = cast.cow(spec, talk, 400 if n < 4 else 340)
                paste_center(frame, img, others[i], 930 + hop + math.sin(t * 2 + i) * 4)
            face = "talk" if (mouth_open and speaker == "me") else sc.get("face", "smile")
            img = cast.nagaji(sc.get("pose", "stand"), face, 600 if n < 4 else 520, sc.get("outfit", "casual"))
            img, dy = talk_wiggle(img, t, typing and speaker == "me" and cast.me and not cast.has_face("talk"))
            paste_center(frame, img, xs[me_slot], 960 + bob + dy)
        elif kind == "desk":
            face = "talk" if (mouth_open and speaker == "me") else sc.get("face", "smile")
            if not typing and int(t * FPS) % 100 in (0, 1, 2) and sc.get("face", "smile") == "smile":
                face = "happy"  # กะพริบตา
            img = cast.nagaji(sc.get("pose", "stand"), face, 860, sc.get("outfit", "casual"))
            img, dy = talk_wiggle(img, t, typing and speaker == "me" and cast.me and not cast.has_face("talk"))
            paste_center(frame, img, 640, 830 + bob + dy)
        frame.alpha_composite(fg)

        # ซูมช้า ๆ ทั้งฉาก
        if sc.get("zoom", True):
            dur = max(0.1, sc["end"] - sc["start"])
            z = 1 + 0.04 * min(1, tl / dur)
            if z > 1.001:
                zw, zh = int(W * z), int(H * z)
                big = frame.resize((zw, zh), Image.BILINEAR)
                ox, oy = (zw - W) // 2, int((zh - H) * 0.45)
                frame = big.crop((ox, oy, ox + W, oy + H))

        # การ์ด
        for ci, c in enumerate(sc.get("cards", [])):
            at = c.get("at", 0)
            until = c.get("until", sc["end"] - sc["start"])
            if not (at <= tl < until):
                continue
            k = (tl - at) / 0.32
            out_k = 1 - ease((tl - (until - 0.2)) / 0.2) if tl > until - 0.2 else 1
            cx, cy = (c["x"], c["y"]) if "x" in c else POS[c.get("pos", "tc")]
            img = render_card(c, tl - at) if c.get("type") == "counter" else \
                dlg_cache.setdefault(("card", si, ci), render_card(c, 0))
            float_y = math.sin(t * 2 + ci) * 5
            paste_center(frame, img, cx, cy + float_y, (0.4 + 0.6 * ease_back(k)) * out_k, min(1, k * 2) * out_k)

        # กล่องข้อความ (อันล่าสุดที่ active)
        if active:
            di, dg, n, done = active[-1]
            blink = done and int(t * 2.5) % 2 == 0
            key = (si, di, n, blink)
            if key not in dlg_cache:
                dlg_cache[key] = render_dialog(dg, n, blink)[0]
            img = dlg_cache[key]
            k = ease((tl - dg["at"]) / 0.18)
            y = DIALOG_BOTTOM - img.height + (1 - k) * 40
            paste_center(frame, img, W / 2, y + img.height / 2, 1.0, k)

        # แฟลชตอนเปลี่ยนฉาก
        if sc.get("flash") and tl < 5 / FPS:
            wht = Image.new("RGBA", (W, H), (255, 255, 255, int(220 * (1 - tl * FPS / 5))))
            frame.alpha_composite(wht)
        ff.stdin.write(frame.convert("RGB").tobytes())
    ff.stdin.close()
    if ff.wait() != 0:
        raise SystemExit("ffmpeg failed")

    # เสียง: ดนตรี + เสียงประกอบ (+ เสียงพากย์)
    ins, mix = [], []
    if a.music != "none":
        mus = os.path.join(tmp, "music.wav")
        subprocess.run([sys.executable, os.path.join(HERE, "make_music.py"), "--mood", a.music,
                        "--duration", f"{total:.2f}", "--out", mus], check=True)
        ins.append(mus)
        mix.append(0.2 if a.audio else 0.7)
    if not a.no_sfx and cues:
        sfx = os.path.join(tmp, "sfx.wav")
        subprocess.run([sys.executable, os.path.join(HERE, "sfx.py"), "--duration", f"{total:.2f}", "--out", sfx,
                        "--cues", ",".join(f"{n}@{t:.3f}" for n, t in sorted(cues, key=lambda x: x[1]))],
                       check=True)
        ins.append(sfx)
        mix.append(0.5 if a.audio else 0.9)
    if a.audio:
        ins.append(a.audio)
        mix.append(1.0)
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", silent]
    for p in ins:
        cmd += ["-i", p]
    if ins:
        fc = "".join(f"[{i + 1}:a]aresample=44100,aformat=channel_layouts=stereo,volume={v}[a{i}];"
                     for i, v in enumerate(mix))
        fc += "".join(f"[a{i}]" for i in range(len(ins))) + \
            f"amix=inputs={len(ins)}:duration=longest:normalize=0,alimiter=limit=0.89[a]"
        cmd += ["-filter_complex", fc, "-map", "0:v", "-map", "[a]"]
    else:
        cmd += ["-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-map", "0:v", "-map", "1:a"]
    cmd += ["-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.3f}", "-movflags", "+faststart", a.out]
    subprocess.run(cmd, check=True)
    n_type = sum(1 for n, _ in cues if n == "type")
    others = ", ".join(f"{n}@{t:.1f}" for n, t in sorted(cues, key=lambda x: x[1]) if n != "type")
    print(f"เสร็จ: {a.out} ({total:.1f} วิ) · เพลง {a.music} · เสียงพิมพ์ {n_type} ครั้ง · เสียงประกอบ: {others}")

if __name__ == "__main__":
    main()
