#!/usr/bin/env python3
"""คลิป 4 (W51) "ซองเฮเคียว x กงยู Tantara — รู้จักใครก่อน?" — ประกอบภาพ + ซับ + SFX ด้วยโค้ด

รันซ้ำได้ · timing ทั้ง 9 ช่วงอยู่ใน timing.json ไฟล์เดียว

  # ไม่มีเสียงพากย์ (ภาพ + ซับ + SFX)
  python3 build_tantara.py --out tantara-v1-nosound.mp4
  # หาท่อนพูดในไฟล์เสียงพากย์ (ช่วยกรอก start/end ใน timing.json)
  python3 build_tantara.py --detect vo.wav
  # มีเสียงพากย์ (เสียงพากย์ + SFX x0.4 → loudnorm -15 LUFS)
  python3 build_tantara.py --voice vo.wav --out tantara-v2.mp4
  # ปก + แผ่นตรวจเฟรม
  python3 build_tantara.py --cover tantara-cover.jpg
  python3 build_tantara.py --out x.mp4 --sheet sheet.jpg

ไม่มีภาพนักแสดง/โปสเตอร์/โลโก้ Netflix (Netflix = ตัวหนังสือดำบนป้ายเหลืองธรรมดา) · ไม่มีเพลง
ซับใช้ office/editor/burn_subs.py --style clean · SFX จาก office/editor/sfx.py · อีโมจิ ☀️🗡️ จาก Noto Color Emoji
"""
import argparse
import json
import math
import os
import subprocess
import sys
import tempfile
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

REPO = os.environ.get("REPO", "/home/user/marketing-dashboard")
EDITOR = os.path.join(REPO, "office", "editor")
FONTS = os.path.join(REPO, "office", "assets", "fonts")
EMOJI_FONT = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
sys.path.insert(0, EDITOR)
from character import draw_nagaji  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1080, 1920, 30
SAFE_R = 918          # ขวา 15% ห้ามมีตัวหนังสือ
SAFE_B = 1440         # ล่าง 25%
CX = 500              # แกนกลางของกราฟิก (กลางพื้นที่ปลอดภัย)
NAVY = (27, 31, 59)
WINE = (122, 14, 59)
PILL_BG = (255, 214, 231)
PILL_FG = (122, 14, 59)
YELLOW = (255, 212, 0)
CREAM = (255, 246, 232)
PINK_EDGE = (255, 125, 181)
SKY_EDGE = (110, 190, 245)
INK = (43, 34, 48)
NH = 500              # ความสูงน้องนางางิปกติ (~26% จอ)


# ---------------------------------------------------------------- helpers
def font(name, size, wght=None):
    f = ImageFont.truetype(os.path.join(FONTS, name), size, layout_engine=ImageFont.Layout.RAQM)
    if wght or "Playfair" in name:
        f.set_variation_by_axes([wght or 700])
    return f


def ease_out(x):
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3


def back_out(x, s=1.9):
    x = min(max(x, 0.0), 1.0)
    x -= 1
    return x * x * ((s + 1) * x + s) + 1


def text_layer(lines, size_font, fill=(255, 255, 255), shadow=True, max_w=800, spacing=1.12):
    """lines = [[(text, color|None), ...], ...] → RGBA ตัวหนังสือหนา + เงานุ่ม"""
    name, size = size_font
    while True:
        f = font(name, size)
        widths = [sum(f.getlength(t) for t, _ in ln) for ln in lines]
        if max(widths) <= max_w or size < 40:
            break
        size -= 4
    asc, desc = f.getmetrics()
    lh = int((asc + desc) * spacing)
    pad = 50
    tw, th = int(max(widths)) + 2 * pad, lh * len(lines) + 2 * pad
    top = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    sh = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    dt, ds = ImageDraw.Draw(top), ImageDraw.Draw(sh)
    for i, (ln, lw) in enumerate(zip(lines, widths)):
        x = (tw - lw) / 2
        base = pad + i * lh + asc
        for t, col in ln:
            ds.text((x, base + 6), t, font=f, fill=(0, 0, 0, 200), anchor="ls",
                    stroke_width=max(3, size // 18), stroke_fill=(0, 0, 0, 200))
            dt.text((x, base), t, font=f, fill=col or fill, anchor="ls")
            x += f.getlength(t)
    if not shadow:
        return top
    soft = sh.filter(ImageFilter.GaussianBlur(size * 0.12))
    return Image.alpha_composite(Image.alpha_composite(soft, sh.filter(ImageFilter.GaussianBlur(2))), top)


_EMO = {}


def emoji(ch, size):
    key = (ch, size)
    if key not in _EMO:
        f = ImageFont.truetype(EMOJI_FONT, 109)
        im = Image.new("RGBA", (180, 180), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((90, 90), ch, font=f, embedded_color=True, anchor="mm")
        im = im.crop(im.getbbox())
        r = size / max(im.size)
        _EMO[key] = im.resize((max(1, int(im.width * r)), max(1, int(im.height * r))), Image.LANCZOS)
    return _EMO[key]


SUN, SWORD = "☀️", "\U0001F5E1️"


def pill(text, fnt, bg, fg, padx=34, pady=14, radius=None, shadow=True):
    w = int(fnt.getlength(text))
    asc, desc = fnt.getmetrics()
    h = asc + desc
    bw, bh = w + 2 * padx, h + 2 * pady
    m = 24
    im = Image.new("RGBA", (bw + 2 * m, bh + 2 * m), (0, 0, 0, 0))
    if shadow:
        s = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(s).rounded_rectangle((m, m + 8, m + bw, m + bh + 8), radius=radius or bh // 2,
                                            fill=(0, 0, 0, 120))
        im = s.filter(ImageFilter.GaussianBlur(8))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((m, m, m + bw, m + bh), radius=radius or bh // 2, fill=bg)
    d.text((m + padx, m + pady + asc), text, font=fnt, fill=fg, anchor="ls")
    return im


def paste_c(canvas, layer, cx, cy, scale=1.0, alpha=1.0):
    """วาง layer ให้กึ่งกลางอยู่ที่ (cx, cy)"""
    if scale <= 0.01 or alpha <= 0.01:
        return
    if abs(scale - 1) > 1e-3:
        layer = layer.resize((max(1, int(layer.width * scale)), max(1, int(layer.height * scale))), Image.BILINEAR)
    if alpha < 0.999:
        a = layer.getchannel("A").point(lambda v: int(v * alpha))
        layer = layer.copy()
        layer.putalpha(a)
    canvas.alpha_composite(layer, (int(cx - layer.width / 2), int(cy - layer.height / 2)))


# ---------------------------------------------------------------- static layers
def background(col, glow, seed=3, dark=False):
    im = Image.new("RGB", (W, H), col)
    yy, xx = np.mgrid[0:H, 0:W]
    r = np.sqrt(((xx - W * 0.45) / (W * 0.9)) ** 2 + ((yy - H * 0.38) / (H * 0.55)) ** 2)
    arr = np.asarray(im).astype(np.float32)
    g = np.clip(1 - r, 0, 1)[..., None]
    arr = arr + g * np.array(glow, np.float32) * 0.55
    vig = np.clip(r - 0.55, 0, 1)[..., None] * (1.4 if dark else 0.8)
    arr = arr * (1 - vig * 0.6)
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert("RGBA")
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(seed)
    for _ in range(70):  # ดาวจาง ๆ เป็นพื้นผิว
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        s = rng.uniform(2, 5)
        a = int(rng.uniform(40, 110) * (0.6 if dark else 1))
        d.ellipse((x - s, y - s, x + s, y + s), fill=(255, 255, 255, a))
    return im


def star_shape(d, cx, cy, r, fill, outline=None, w=0, points=5, inner=0.48, rot=-90):
    pts = []
    for k in range(points * 2):
        rr = r if k % 2 == 0 else r * inner
        a = math.radians(rot + k * 180 / points)
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=fill, outline=outline, width=w)


def mic_icon(size=190):
    """ไมโครโฟนทรงเรียบ (วาดด้วยโค้ด) สีชมพู ขอบสติกเกอร์ขาว"""
    S = 4
    n = size * S
    im = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    u = n / 100
    out = (70, 40, 44)
    # ขอบขาว (สติกเกอร์)
    for col, e in (((255, 255, 255), 5), (out, 2.2)):
        d.rounded_rectangle((34 * u - e * u, 6 * u - e * u, 66 * u + e * u, 56 * u + e * u), radius=16 * u + e * u, fill=col)
        d.arc((22 * u - e * u, 28 * u - e * u, 78 * u + e * u, 72 * u + e * u), 0, 180, fill=col, width=int((6 + 2 * e) * u))
        d.rectangle((47 * u - e * u, 70 * u, 53 * u + e * u, 86 * u + e * u), fill=col)
        d.rounded_rectangle((32 * u - e * u, 84 * u - e * u, 68 * u + e * u, 92 * u + e * u), radius=4 * u, fill=col)
    d.rounded_rectangle((34 * u, 6 * u, 66 * u, 56 * u), radius=16 * u, fill=(255, 125, 181))
    for yy in (18, 28, 38):
        d.line((40 * u, yy * u, 60 * u, yy * u), fill=(255, 200, 225), width=int(2.4 * u))
    d.ellipse((38 * u, 10 * u, 46 * u, 18 * u), fill=(255, 235, 245))
    d.arc((22 * u, 28 * u, 78 * u, 72 * u), 0, 180, fill=(255, 160, 200), width=int(6 * u))
    d.rectangle((47 * u, 70 * u, 53 * u, 86 * u), fill=(255, 160, 200))
    d.rounded_rectangle((32 * u, 84 * u, 68 * u, 92 * u), radius=4 * u, fill=(255, 160, 200))
    return im.resize((size, size), Image.LANCZOS)


def star_icon(size=150, col=(255, 212, 0)):
    S = 4
    n = size * S
    im = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = n / 2
    star_shape(d, c, c * 1.04, n * 0.48, (255, 255, 255))
    star_shape(d, c, c * 1.04, n * 0.42, (70, 40, 44))
    star_shape(d, c, c * 1.04, n * 0.38, col)
    d.ellipse((c - n * 0.16, c - n * 0.12, c - n * 0.06, c - n * 0.02), fill=(255, 245, 190))
    return im.resize((size, size), Image.LANCZOS)


def burst_icon(size=220):
    S = 4
    n = size * S
    im = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    star_shape(d, n / 2, n / 2, n * 0.49, (255, 255, 255), points=10, inner=0.72, rot=0)
    star_shape(d, n / 2, n / 2, n * 0.44, YELLOW, points=10, inner=0.72, rot=0)
    return im.resize((size, size), Image.LANCZOS)


def qmark(size=150, col=(255, 255, 255)):
    f = font("Kanit-Bold.ttf", size)
    return text_layer([[("?", col)]], ("Kanit-Bold.ttf", size), max_w=999)


def card(name, emo, show_lines, thai_lines, edge):
    """การ์ดครีม ขอบสี: ชื่อ / อีโมจิ / ชื่อเรื่อง (แถบชมพู) / ชื่อไทย"""
    cw, ch = 400, 620
    m = 30
    im = Image.new("RGBA", (cw + 2 * m, ch + 2 * m), (0, 0, 0, 0))
    s = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(s).rounded_rectangle((m, m + 14, m + cw, m + ch + 14), radius=44, fill=(0, 0, 0, 150))
    im = s.filter(ImageFilter.GaussianBlur(12))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((m, m, m + cw, m + ch), radius=44, fill=edge)
    d.rounded_rectangle((m + 14, m + 14, m + cw - 14, m + ch - 14), radius=32, fill=CREAM)
    # ชื่อ
    size = 76
    while True:
        fn = font("Kanit-Bold.ttf", size)
        if fn.getlength(name) <= cw - 70 or size < 40:
            break
        size -= 2
    # จัดวางทั้งก้อนกลางการ์ดแนวตั้ง
    fs = font("Kanit-SemiBold.ttf", 44)
    ft = font("Kanit-Medium.ttf", 40)
    blocks = []
    blocks.append(("name", fn.getmetrics()[0] + fn.getmetrics()[1]))
    blocks.append(("emo", 170))
    blocks.append(("show", len(show_lines) * 62 + 24))
    if thai_lines:
        blocks.append(("thai", len(thai_lines) * 50))
    gap = 26
    total = sum(h for _, h in blocks) + gap * (len(blocks) - 1)
    y = m + (ch - total) / 2
    cx = m + cw / 2
    for kind, h in blocks:
        if kind == "name":
            d.text((cx, y + fn.getmetrics()[0]), name, font=fn, fill=INK, anchor="ms")
        elif kind == "emo":
            e = emoji(emo, 160)
            im.alpha_composite(e, (int(cx - e.width / 2), int(y + (h - e.height) / 2)))
            d = ImageDraw.Draw(im)
        elif kind == "show":
            asc, desc = fs.getmetrics()
            wmax = max(fs.getlength(t) for t in show_lines)
            d.rounded_rectangle((cx - wmax / 2 - 26, y, cx + wmax / 2 + 26, y + h), radius=30, fill=PILL_BG)
            for i, t in enumerate(show_lines):
                d.text((cx, y + 12 + i * 62 + asc - 4), t, font=fs, fill=PILL_FG, anchor="ms")
        elif kind == "thai":
            asc, _ = ft.getmetrics()
            for i, t in enumerate(thai_lines):
                d.text((cx, y + i * 50 + asc - 4), t, font=ft, fill=(110, 90, 100), anchor="ms")
        y += h + gap
    return im


# ---------------------------------------------------------------- character
_NAG = {}


def nagaji(pose, face, mirror=False, height=NH):
    key = (pose, face, mirror)
    if key not in _NAG:
        im = draw_nagaji(pose, face, height=720)
        if mirror:
            im = im.transpose(Image.FLIP_LEFT_RIGHT)
        _NAG[key] = im
    base = _NAG[key]
    if height == 720:
        return base
    return base.resize((max(1, int(base.width * height / 720)), int(height)), Image.LANCZOS)


# ---------------------------------------------------------------- scene
class Clip:
    def __init__(self, timing, voice_env=None):
        self.T = {s["id"]: (s["start"], s["end"]) for s in timing["segments"]}
        self.dur = timing["segments"][-1]["end"]
        self.voice_env = voice_env  # per-frame bool (กำลังพูด)
        print("เตรียมกราฟิก…")
        self.bg_navy = background(NAVY, (90, 80, 160))
        self.bg_wine = background(WINE, (170, 60, 110), seed=5)
        self.bg_dark = background((16, 18, 36), (40, 40, 80), seed=7, dark=True)
        self.title = text_layer([[("ซองเฮเคียว", None)], [("x ", (255, 125, 181)), ("กงยู", None)]],
                                ("Kanit-Bold.ttf", 170), max_w=800, spacing=1.0)
        self.badge = pill("Netflix · ออกแล้ว 11 ธ.ค.", font("Kanit-SemiBold.ttf", 54), YELLOW, (0, 0, 0),
                          radius=14)
        self.kicker = pill("เรื่อง", font("Kanit-SemiBold.ttf", 48), PILL_BG, PILL_FG)
        self.tantara = text_layer([[("Tantara", None)]], ("PlayfairDisplay-Italic.ttf", 230), max_w=780)
        self.tantara_s = text_layer([[("Tantara", None)]], ("PlayfairDisplay-Italic.ttf", 130), max_w=700)
        self.mic = mic_icon(170)
        self.star = star_icon(130)
        self.star2 = star_icon(80, (255, 160, 200))
        self.q = qmark(150)
        self.burst = burst_icon(230)
        self.or_badge = pill("หรือ", font("Kanit-Bold.ttf", 52), (255, 255, 255), INK)
        self.card_l = card("ซองเฮเคียว", SUN, ["Descendants", "of the Sun"], ["ชีวิตเพื่อชาติ", "รักนี้เพื่อเธอ"], PINK_EDGE)
        self.card_r = card("กงยู", SWORD, ["Goblin"], [], SKY_EDGE)
        bang = text_layer([[("!", YELLOW)]], ("Kanit-Bold.ttf", 110), max_w=999)
        self.bang = [bang.rotate(-14, expand=True, resample=Image.BICUBIC),
                     bang.rotate(10, expand=True, resample=Image.BICUBIC)]

    def seg(self, t):
        for k, (a, b) in self.T.items():
            if a <= t < b:
                return k, t - a, b - a
        k = list(self.T)[-1]
        a, b = self.T[k]
        return k, t - a, b - a

    def talking(self, fi, k, lt, ln):
        if self.voice_env is not None:
            return bool(self.voice_env[fi]) if fi < len(self.voice_env) else False
        if lt < 0.12 or lt > ln - 0.35:
            return False
        return (int(lt * FPS) // 4) % 2 == 0

    def frame(self, fi):
        t = fi / FPS
        k, lt, ln = self.seg(t)
        bob = math.sin(t * 2 * math.pi * 1.1) * 6
        if k == "tantara":
            cv = self.bg_wine.copy()
        elif k == "before":
            cv = self.bg_dark.copy()
        else:
            cv = self.bg_navy.copy()
        talk = self.talking(fi, k, lt, ln)
        zoom = 1.0
        zc = (CX, 450)
        # ตำแหน่งน้องนางางิมาตรฐาน: ซ้ายล่าง ก้นเท้าเหนือแนว 25% ล่าง
        nag = dict(pose="stand", face="smile", mirror=False, h=NH, x=30 + 0.366 * NH, bottom=1432, pop=0.0)

        if k in ("hook", "loop"):
            s = back_out(lt / 0.32, 2.4) if lt < 0.32 else 1.0
            ty, tsc = (440, 1.0) if k == "hook" else (400, 0.92)
            paste_c(cv, self.title, CX, ty, scale=max(0.01, s) * tsc)
            zoom = 1.0 + 0.15 * (1 - ease_out(lt / 0.28))
            nag.update(pose="stand", face="surprised")
            if k == "hook":
                nag["bottom"] = 1432 + 420 * (1 - back_out(lt / 0.35, 1.6))
            else:
                nag["pop"] = lt
            # เครื่องหมายตกใจเล็ก ๆ ข้างหัว
            if lt > 0.18:
                a = min(1, (lt - 0.18) / 0.12)
                for i, (dx, dy, rot) in enumerate(((440, 1055, -14), (494, 1108, 10))):
                    ex = self.bang[i]
                    paste_c(cv, ex, dx, dy + bob * 0.5, scale=back_out((lt - 0.18 - i * 0.06) / 0.2), alpha=a)
        elif k == "news":
            paste_c(cv, self.title, CX, 400, scale=0.92)
            s = back_out(lt / 0.28, 2.2)
            paste_c(cv, self.badge.rotate(-3, expand=True, resample=Image.BICUBIC), CX, 730, scale=max(0.01, s))
            nag.update(pose="cheer", face="talk" if talk else "happy", pop=lt)
        elif k == "tantara":
            p = ease_out(lt / 0.3)
            ov = math.sin(min(lt / 0.42, 1) * math.pi) * 18 if lt > 0.3 else 0
            x = CX + (W + 400) * (1 - p) - ov * (1 if lt > 0.3 else 0)
            paste_c(cv, self.kicker, x, 470)
            paste_c(cv, self.tantara, x, 620)
            nag.update(pose="point", face="talk" if talk else "smile", pop=lt)
        elif k == "friends":
            paste_c(cv, self.tantara_s, CX, 300)
            nag.update(pose="stand", face="talk" if talk else "smile", pop=lt)
            hx = nag["x"]
            sm = back_out((lt - 0.1) / 0.3)
            paste_c(cv, self.mic, hx - 40, 790 + math.sin(t * 5) * 10, scale=max(0.01, sm))
            paste_c(cv, self.star, hx + 125, 760 + math.sin(t * 5 + 1.5) * 10,
                    scale=max(0.01, back_out((lt - 0.25) / 0.3)))
            paste_c(cv, self.star2.rotate(t * 40, resample=Image.BICUBIC), hx - 170, 700 + math.sin(t * 4) * 8,
                    scale=max(0.01, back_out((lt - 0.4) / 0.3)))
        elif k == "before":
            grow = ease_out(lt / 0.35)
            h = NH + (640 - NH) * grow
            x = (30 + 0.366 * NH) + (540 - (30 + 0.366 * NH)) * grow
            nag.update(pose="think", face="think", h=h, x=x)
            top = 1432 - h
            for i, dx in enumerate((-120, 0, 120)):
                st = 0.3 + i * 0.18
                if lt > st:
                    paste_c(cv, self.q, x + dx, top - 60 - (25 if i == 1 else 0) + math.sin(t * 4 + i) * 12,
                            scale=back_out((lt - st) / 0.25))
        elif k in ("sun", "goblin", "who"):
            t_sun = self.T["sun"][0]
            ls = t - t_sun
            lx, rx, cy, sc = 262, 690, 640, 1.0
            if k == "who":
                p = ease_out(lt / 0.22)
                lx = 262 + (300 - 262) * p
                rx = 690 + (650 - 690) * p
                cy = 640 + (650 - 640) * p
                sc = 1.0 - 0.17 * p
                if 0.22 <= lt < 0.42:  # สั่นตอนชน
                    sh = math.sin((lt - 0.22) * 60) * 10 * (1 - (lt - 0.22) / 0.2)
                    lx -= sh
                    rx += sh
                zoom = 1.0 + 0.06 * max(0, 1 - abs(lt - 0.24) / 0.18)
                zc = (CX, 640)
                if lt > 0.22:
                    paste_c(cv, self.burst.rotate(t * 30, resample=Image.BICUBIC), (lx + rx) / 2, cy,
                            scale=back_out((lt - 0.22) / 0.25))
            sl = back_out(ls / 0.3, 2.0)
            paste_c(cv, self.card_l, lx, cy, scale=max(0.01, sl * sc))
            if k in ("goblin", "who"):
                lg = t - self.T["goblin"][0]
                paste_c(cv, self.card_r, rx, cy, scale=max(0.01, back_out(lg / 0.3, 2.0) * sc))
            if k == "who" and lt > 0.3:
                paste_c(cv, self.or_badge, (lx + rx) / 2, cy, scale=back_out((lt - 0.3) / 0.25))
            if k == "sun":
                # ยืนขวาล่าง กลับด้านภาพ ชี้ไปการ์ดซ้าย (ไม่เกินแถบขวา 15%)
                nag.update(pose="point", face="talk" if talk else "smile", mirror=True, x=SAFE_R - 0.366 * NH - 10,
                           pop=lt)
            elif k == "goblin":
                nag.update(pose="point", face="talk" if talk else "smile", pop=lt)
            else:
                g = back_out((lt - 0.2) / 0.3) if lt > 0.2 else 0
                nag.update(pose="point", face="talk" if talk else "smile", h=NH * (1 + 0.10 * g))

        # ---- วาดน้องนางางิ
        sq = 1.0
        if nag["pop"] and nag["pop"] < 0.18:
            sq = 0.9 + 0.1 * back_out(nag["pop"] / 0.18, 3)
        img = nagaji(nag["pose"], nag["face"], nag["mirror"], nag["h"] * sq)
        y = nag["bottom"] - img.height + (bob if k not in ("hook",) or lt > 0.35 else 0)
        y = min(y, SAFE_B - img.height)  if nag["bottom"] <= 1432 else y
        cv.alpha_composite(img, (int(nag["x"] - img.width / 2), int(y)))

        out = cv.convert("RGB")
        if zoom > 1.001:
            zw, zh = int(W * zoom), int(H * zoom)
            big = out.resize((zw, zh), Image.BILINEAR)
            ox = int(zc[0] * zoom - zc[0])
            oy = int(zc[1] * zoom - zc[1])
            out = big.crop((ox, oy, ox + W, oy + H))
        return out


# ---------------------------------------------------------------- audio
def read_wav_mono(path, sr=16000):
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", path, "-ac", "1", "-ar", str(sr),
                          "-f", "s16le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768, sr


def voice_envelope(path, offset, n_frames):
    x, sr = read_wav_mono(path)
    hop = sr // FPS
    env = np.zeros(n_frames, bool)
    for i in range(n_frames):
        a = int((i / FPS - offset) * sr)
        if a < 0 or a + hop > len(x):
            continue
        rms = np.sqrt(np.mean(x[a:a + hop] ** 2) + 1e-12)
        env[i] = 20 * np.log10(rms) > -38
    # กันปากกระพริบถี่เกิน: เปิด-ปิดสลับทุก 4 เฟรมระหว่างพูด
    out = np.zeros(n_frames, bool)
    for i in range(n_frames):
        out[i] = env[i] and (i // 4) % 2 == 0
    return out


def fit_sub_size(text, size, max_w=730):
    """ย่อขนาดซับ (วิธีวัดเดียวกับ burn_subs clean) ให้ทุกบรรทัดกว้าง ≤ max_w → ไม่ล้ำแถบขวา 15%"""
    import re
    while size > 44:
        f = font("Prompt-Medium.ttf", size)
        padx = int(size * 0.32)
        w = max(sum(f.getlength(seg[1:-1]) + 2 * padx + 8 if seg.startswith("[") else f.getlength(seg)
                    for seg in re.split(r"(\[[^\]]+\])", ln) if seg) for ln in text.split("\n"))
        if w <= max_w:
            return size
        size -= 2
    return size


def detect(path):
    x, sr = read_wav_mono(path)
    hop = int(sr * 0.05)
    db = np.array([20 * np.log10(np.sqrt(np.mean(x[i:i + hop] ** 2)) + 1e-9) for i in range(0, len(x) - hop, hop)])
    on = db > -42
    segs, i = [], 0
    while i < len(on):
        if on[i]:
            j = i
            while j < len(on) and on[j]:
                j += 1
            segs.append([i * 0.05, j * 0.05])
            i = j
        else:
            i += 1
    merged = []
    for s in segs:
        if merged and s[0] - merged[-1][1] < 0.2:
            merged[-1][1] = s[1]
        else:
            merged.append(s)
    merged = [s for s in merged if s[1] - s[0] > 0.12]
    print(f"ความยาวไฟล์ {len(x) / sr:.2f} วิ · พบ {len(merged)} ท่อนพูด (บทมี 9 ท่อน):")
    for k, (a, b) in enumerate(merged, 1):
        print(f"  {k:2d}. {a:6.2f} – {b:6.2f}  ({b - a:.2f} วิ)")
    print("→ ใส่ start ของแต่ละช่วงใน timing.json = จุดเริ่มท่อน (ลบ ~0.1 วิ) · end = start ช่วงถัดไป")


def build_audio(timing, dur, voice, tmp, out_wav):
    T = {s["id"]: s["start"] for s in timing["segments"]}
    cues = ",".join(f'{c["name"]}@{max(0.0, T[c["seg"]] + c["offset"]):.3f}' for c in timing["sfx"])
    sfx = os.path.join(tmp, "sfx.wav")
    subprocess.run([sys.executable, os.path.join(EDITOR, "sfx.py"), "--duration", f"{dur:.3f}",
                    "--cues", cues, "--out", sfx], check=True)
    if not voice:
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", sfx, "-af",
                        "aformat=sample_rates=48000:channel_layouts=stereo,apad", "-t", f"{dur:.3f}", out_wav],
                       check=True)
        return
    g = timing.get("sfx_gain_with_voice", 0.4)
    off = timing.get("voice_offset", 0.0)
    ms = int(max(0, off) * 1000)
    fc = (f"[0:a]aformat=sample_rates=48000:channel_layouts=stereo,highpass=f=80,adelay={ms}|{ms}[v];"
          f"[1:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={g}[s];"
          f"[v][s]amix=inputs=2:normalize=0:duration=longest,loudnorm=I=-15:TP=-1.5:LRA=11,"
          f"aresample=48000,apad")
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", voice, "-i", sfx, "-filter_complex", fc,
                    "-t", f"{dur:.3f}", out_wav], check=True)


# ---------------------------------------------------------------- cover
def make_cover(path):
    cv = background(WINE, (200, 70, 120), seed=11)
    d = ImageDraw.Draw(cv)
    badge = pill("Netflix · 11 ธ.ค.", font("Kanit-SemiBold.ttf", 64), YELLOW, (0, 0, 0), radius=16)
    paste_c(cv, badge.rotate(-3, expand=True, resample=Image.BICUBIC), 540, 370)
    title = text_layer([[("ซองเฮเคียว", None)], [("x ", (255, 125, 181)), ("กงยู", None)]],
                       ("Kanit-Bold.ttf", 200), max_w=900, spacing=0.86)
    paste_c(cv, title, 540, 690)
    first = pill("ครั้งแรก!", font("Kanit-Bold.ttf", 120), PILL_BG, PILL_FG, padx=50, pady=10)
    paste_c(cv, first.rotate(2, expand=True, resample=Image.BICUBIC), 540, 1050)
    nag = draw_nagaji("stand", "surprised", height=560)
    cv.alpha_composite(nag, (40, 1660 - nag.height))
    for dx, dy, rot in ((345, 1215, -14), (400, 1265, 10)):
        ex = text_layer([[("!", YELLOW)]], ("Kanit-Bold.ttf", 120), max_w=999).rotate(rot, expand=True)
        paste_c(cv, ex, dx + 40, dy)
    # ป้ายเล็ก "รู้จักใครก่อน? ☀️ / 🗡️"
    f = font("Kanit-SemiBold.ttf", 52)
    txt = "รู้จักใครก่อน?"
    e1, e2 = emoji(SUN, 64), emoji(SWORD, 64)
    fs = font("Kanit-SemiBold.ttf", 52)
    w = int(f.getlength(txt)) + 20 + e1.width + 14 + int(fs.getlength("/")) + 14 + e2.width
    bw, bh = w + 70, 104
    tag = Image.new("RGBA", (bw + 40, bh + 40), (0, 0, 0, 0))
    s = Image.new("RGBA", tag.size, (0, 0, 0, 0))
    ImageDraw.Draw(s).rounded_rectangle((20, 28, 20 + bw, 28 + bh), radius=bh // 2, fill=(0, 0, 0, 130))
    tag = s.filter(ImageFilter.GaussianBlur(8))
    td = ImageDraw.Draw(tag)
    td.rounded_rectangle((20, 20, 20 + bw, 20 + bh), radius=bh // 2, fill=(255, 255, 255))
    x = 20 + 35
    cy = 20 + bh / 2
    td.text((x, cy), txt, font=f, fill=INK, anchor="lm")
    x += int(f.getlength(txt)) + 20
    tag.alpha_composite(e1, (int(x), int(cy - e1.height / 2)))
    x += e1.width + 14
    td = ImageDraw.Draw(tag)
    td.text((x, cy), "/", font=fs, fill=INK, anchor="lm")
    x += int(fs.getlength("/")) + 14
    tag.alpha_composite(e2, (int(x), int(cy - e2.height / 2)))
    paste_c(cv, tag.rotate(-2, expand=True, resample=Image.BICUBIC), 720, 1400)
    cv.convert("RGB").save(path, quality=93)
    # ครอป 3:4 กลางภาพ ที่กริดโปรไฟล์โชว์ (ไว้ตรวจ)
    cv.convert("RGB").crop((0, 240, 1080, 1680)).resize((540, 720)).save(
        os.path.splitext(path)[0] + "-grid-crop.jpg", quality=88)
    print("ปก →", path)


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--timing", default=os.path.join(HERE, "timing.json"))
    ap.add_argument("--out", help="ไฟล์วิดีโอผลลัพธ์")
    ap.add_argument("--voice", help="ไฟล์เสียงพากย์ (wav/m4a) → มิกซ์ + SFX x0.4 + loudnorm -15")
    ap.add_argument("--detect", help="หาท่อนพูดในไฟล์เสียง แล้วจบ")
    ap.add_argument("--cover", help="ทำปก (jpg)")
    ap.add_argument("--sheet", help="ทำแผ่นตรวจเฟรมทุก 1 วิ จากไฟล์ --out")
    ap.add_argument("--crf", type=int, default=14)
    a = ap.parse_args()
    if a.detect:
        detect(a.detect)
        return
    if a.cover:
        make_cover(a.cover)
    if not a.out:
        return
    timing = json.load(open(a.timing, encoding="utf-8"))
    segs = timing["segments"]
    for p, q in zip(segs, segs[1:]):
        assert abs(p["end"] - q["start"]) < 1e-6, f"ช่วง {p['id']} กับ {q['id']} ไม่ต่อกัน"
    dur = segs[-1]["end"]
    n = int(round(dur * FPS))
    env = voice_envelope(a.voice, timing.get("voice_offset", 0.0), n) if a.voice else None
    if a.voice:
        x, sr = read_wav_mono(a.voice)
        vl = len(x) / sr + timing.get("voice_offset", 0.0)
        if vl > dur + 0.05:
            print(f"!! เสียงพากย์ยาว {vl:.2f} วิ เกินคลิป {dur:.2f} วิ — ยืด end ของช่วงสุดท้ายใน timing.json")
    tmp = tempfile.mkdtemp(prefix="tantara-")
    clip = Clip(timing, env)
    base = os.path.join(tmp, "base.mp4")
    print(f"เรนเดอร์ {n} เฟรม…")
    p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium",
                          "-crf", "10", "-pix_fmt", "yuv420p", base], stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(clip.frame(i).tobytes())
    p.stdin.close()
    assert p.wait() == 0
    # ซับ (burn_subs.py --style clean เท่านั้น)
    subs = []
    for s in segs:
        if "sub" in s:
            sb = s["sub"]
            subs.append({"start": s["start"] + 0.05, "end": s["end"], "text": sb["text"], "y": sb["y"],
                         "size": fit_sub_size(sb["text"], sb.get("size", 74)), "fade_out": 0})
    subs_path = os.path.join(tmp, "subs.json")
    json.dump(subs, open(subs_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(subs, open(os.path.join(HERE, "subs.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    audio = os.path.join(tmp, "audio.wav")
    build_audio(timing, dur, a.voice, tmp, audio)
    subprocess.run([sys.executable, os.path.join(EDITOR, "burn_subs.py"), "--video", base, "--subs", subs_path,
                    "--out", a.out, "--style", "clean", "--crf", str(a.crf), "--audio", audio], check=True)
    print("วิดีโอ →", a.out)
    if a.sheet:
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", a.out, "-vf",
                        "fps=1,scale=270:-2,drawbox=x=0:y=ih*0.75:w=iw:h=1:color=red,"
                        "drawbox=x=iw*0.85:y=0:w=1:h=ih:color=red,tile=6x3:padding=6",
                        "-frames:v", "1", a.sheet], check=True)
        print("แผ่นตรวจ →", a.sheet)


if __name__ == "__main__":
    main()
