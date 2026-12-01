"""คลิป "ทีมพระเอก vs ทีมพระรอง" (ซีรีส์ชวนเล่น) 1080x1920

    python3 office/editor/versus.py --plan plan.json --out preview.mp4 [--music heartbreak|cute|office|none]
        [--vo] [--cover cover.png]

plan.json:
{"series": "ซีรีส์ชวนเล่น", "ep": 2,
 "hook": {"text": "3 พระรองที่ทำคนดู\\nอกหักทั้งประเทศ", "until": 2.0, "say": "...", "emo": "dramatic"},
 "rounds": [{"start": 2.0, "end": 6.5, "show_th": "...", "show_en": "...", "say": "...", "emo": "excited",
   "a": {"label": "A ทีมพระเอก", "name": "...", "trait": "...", "emoji": "🥰💼", "photo": "a1.jpg"},
   "b": {"label": "B ทีมพระรอง", "name": "...", "trait": "...", "emoji": "🥺☂️", "photo": "PLACEHOLDER"}}],
 "outro": {"start": 15.5, "line1": "เมนต์บอก!", "line2": "...", "follow": "ติดตามไว้ สัปดาห์หน้ามีอีก!", "say": "..."}}
- "photo" = รูปนักแสดงที่เจ้าของช่องเลือกและส่งมาเอง (path นับจากโฟลเดอร์ plan) · "PLACEHOLDER" = กรอบเงาคนรอรูป
  ไม่ใส่ = ใช้อีโมจิแทน · ห้ามภาพฉากจากซีรีส์ (กติกาทีม) · เจ้าของช่องตัดสินใจเรื่องลิขสิทธิ์รูปเอง
- --vo = เสียงพากย์ด้วยเสียงเจ้าของช่อง (โคลน, make_vo.py) จาก "say" + "emo" แล้วยืดเวลาแต่ละช่วงให้พอดีเสียง
  (บันทึกเวลาใหม่ไว้ที่ <plan>-vo.json)
- ปก: `--cover ปก.png` (มีรูปพระรองครบ = ปกโพลารอยด์หน้าพระรอง 2x2 + หัวใจแตก) · `--cover-only` ทำแค่ปก
- ลูกเล่นดึงคนดู: ซูมกระแทก + จอสั่นตอนฮุก · การ์ดฟาดเข้า · VS หมุน · นับ 3-2-1 + ติ๊ก · แถบความคืบหน้า 3 รอบ
- --cover = ทำภาพปก (แถบ "<series> · EP.N" + ฮุก + A vs B + มาสคอต)
- ไม่มีตัวเลขผลโหวต (ห้ามแต่งตัวเลข)
"""
import argparse
import hashlib
import json
import math
import os
import subprocess
import sys
import tempfile
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from character import draw_nagaji  # noqa: E402
from emoji_quiz import F, emoji_strip, fit_font, paste_center, text_layer  # noqa: E402

W, H, FPS = 1080, 1920, 30
INK = (52, 40, 60)
LINE = (70, 52, 66)
PINK = (255, 105, 160)
PINK_BG = (255, 214, 231)
BLUE = (96, 150, 245)
BLUE_BG = (214, 230, 255)
YELLOW = (255, 214, 79)
SLAM = 0.28   # เวลาการ์ดฟาดเข้า


def ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def ease_back(x):
    x = max(0.0, min(1.0, x))
    c = 1.70158
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2


def background():
    im = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(im)
    top, bot = (255, 222, 236), (226, 214, 255)
    for y in range(H):
        k = y / H
        d.line((0, y, W, y), fill=tuple(int(top[i] + (bot[i] - top[i]) * k) for i in range(3)))
    return im


def heart(d, cx, cy, s, col):
    d.ellipse((cx - s, cy - s * 0.6, cx, cy + s * 0.4), fill=col)
    d.ellipse((cx, cy - s * 0.6, cx + s, cy + s * 0.4), fill=col)
    d.polygon([(cx - s * 0.98, cy), (cx + s * 0.98, cy), (cx, cy + s * 1.1)], fill=col)


def floating_hearts(frame, t):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for i in range(14):
        x = (i * 173 + 60) % W + math.sin(t * 0.8 + i) * 20
        y = H - ((t * (40 + i * 6) + i * 260) % (H + 200)) + 100
        heart(d, x, y, 14 + (i % 4) * 6, (255, 255, 255, 110))
    frame.alpha_composite(lay)


def photo_box(path, w, h, base):
    """รูปนักแสดง (เจ้าของช่องส่งมาเอง) ครอปพอดีกรอบมุมมน · PLACEHOLDER = เงาคน"""
    box = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, h - 1), radius=28, fill=255)
    if path and path != "PLACEHOLDER":
        p = path if os.path.isabs(path) else os.path.join(base, path)
        src = ImageOps.exif_transpose(Image.open(p)).convert("RGBA")
        if src.getchannel("A").getextrema()[0] < 250:  # ไดคัท (พื้นโปร่ง) → วางบนพื้นพาสเทล ตัวอยู่ล่างกรอบ
            bgc = Image.new("RGBA", (w, h), (255, 236, 244, 255))
            gd = ImageDraw.Draw(bgc)
            for y in range(h):
                k = y / h
                gd.line((0, y, w, y), fill=(int(255 - 30 * k), int(236 - 20 * k), int(244 + 6 * k), 255))
            sc = min(w * 0.95 / src.width, h * 1.0 / src.height)
            src = src.resize((int(src.width * sc), int(src.height * sc)), Image.LANCZOS)
            bgc.alpha_composite(src, ((w - src.width) // 2, h - src.height))
            im = bgc
        else:
            im = ImageOps.fit(src, (w, h), centering=(0.5, 0.3))
    else:
        im = Image.new("RGBA", (w, h), (232, 226, 240, 255))
        d = ImageDraw.Draw(im)
        d.ellipse((w / 2 - 62, 50, w / 2 + 62, 174), fill=(196, 186, 208))
        d.rounded_rectangle((w / 2 - 120, 190, w / 2 + 120, h + 60), radius=110, fill=(196, 186, 208))
        d.text((w / 2, h - 34), "ใส่รูป", font=F("Prompt-SemiBold.ttf", 30), fill=(150, 140, 160), anchor="mm")
    box.paste(im, (0, 0), mask)
    ImageDraw.Draw(box).rounded_rectangle((0, 0, w - 1, h - 1), radius=28, outline=LINE, width=5)
    return box


def card(side, spec, base):
    col, bg = (PINK, PINK_BG) if side == "a" else (BLUE, BLUE_BG)
    has_photo = "photo" in spec
    w, h = 470, (640 if has_photo else 560)
    im = Image.new("RGBA", (w + 20, h + 24), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 14, w + 10, h + 14), radius=40, fill=(0, 0, 0, 45))
    d.rounded_rectangle((0, 0, w, h), radius=40, fill=(255, 255, 255), outline=LINE, width=7)
    d.rounded_rectangle((0, 0, w, 96), radius=40, fill=col)
    d.rectangle((0, 56, w, 96), fill=col)
    d.line((0, 96, w, 96), fill=LINE, width=5)
    d.rounded_rectangle((0, 0, w, h), radius=40, outline=LINE, width=7)
    d.text((w / 2, 50), spec.get("label", "ทีมพระเอก" if side == "a" else "ทีมพระรอง"),
           font=F("Prompt-SemiBold.ttf", 46), fill=(255, 255, 255), anchor="mm")
    if has_photo:
        ph = photo_box(spec["photo"], w - 60, 330, base)
        im.alpha_composite(ph, (30, 118))
        if spec.get("emoji"):
            em = emoji_strip(spec["emoji"], 70)
            im.alpha_composite(em, (int(w - em.width - 22), 380))
        ny, ty = 495, 570
    else:
        em = emoji_strip(spec.get("emoji", ""), 120)
        im.alpha_composite(em, (int(w / 2 - em.width / 2), 130))
        ny, ty = 330, 435
    nf = fit_font(spec["name"], "Prompt-SemiBold.ttf", 64, w - 50)
    d.text((w / 2, ny), spec["name"], font=nf, fill=INK, anchor="mm")
    tf = fit_font(spec["trait"], "Prompt-Medium.ttf", 40, w - 60)
    tw = d.textlength(spec["trait"], font=tf)
    d.rounded_rectangle((w / 2 - tw / 2 - 26, ty - 35, w / 2 + tw / 2 + 26, ty + 35), radius=35, fill=bg)
    d.text((w / 2, ty), spec["trait"], font=tf, fill=INK, anchor="mm")
    return im


def vs_badge():
    s = 220
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pts = []
    for k in range(16):
        r = s / 2 - 6 if k % 2 == 0 else s / 2 - 34
        a = math.radians(k * 22.5 - 90)
        pts.append((s / 2 + r * math.cos(a), s / 2 + r * math.sin(a)))
    d.polygon(pts, fill=YELLOW, outline=LINE)
    d.line(pts + [pts[0]], fill=LINE, width=6)
    d.text((s / 2, s / 2), "VS", font=F("Kanit-Bold.ttf", 84), fill=INK, anchor="mm")
    return im


def boxed(text, size=84, rot=-3):
    lines = text.split("\n")
    f = fit_font(max(lines, key=len), "Prompt-SemiBold.ttf", size, 900)
    tl = text_layer([(ln, f, INK) for ln in lines])
    pad = Image.new("RGBA", (tl.width + 80, tl.height + 60), (0, 0, 0, 0))
    dd = ImageDraw.Draw(pad)
    dd.rounded_rectangle((10, 16, pad.width - 4, pad.height - 4), radius=40, fill=(0, 0, 0, 45))
    dd.rounded_rectangle((0, 0, pad.width - 14, pad.height - 20), radius=40, fill=(255, 255, 255), outline=LINE,
                         width=7)
    pad.alpha_composite(tl, (26, 20))
    return pad.rotate(rot, resample=Image.BICUBIC, expand=True)


def kicker_pill(d, text, y=262):
    kf = F("Prompt-SemiBold.ttf", 44)
    kw = d.textlength(text, font=kf)
    d.rounded_rectangle((W / 2 - kw / 2 - 34, y, W / 2 + kw / 2 + 34, y + 72), radius=36, fill=INK,
                        outline=(255, 255, 255), width=5)
    d.text((W / 2, y + 36), text, font=kf, fill=(255, 255, 255), anchor="mm")


def countdown_digit(n):
    im = Image.new("RGBA", (200, 200), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((10, 10, 190, 190), fill=(255, 255, 255), outline=PINK, width=10)
    d.text((100, 104), str(n), font=F("Kanit-Bold.ttf", 120), fill=PINK, anchor="mm")
    return im


# ---------------------------------------------------------------- เสียงพากย์ (เสียงเจ้าของช่อง)
def make_voice(plan, cache_dir):
    """สร้างเสียงพากย์ทุกช่วง แล้วยืดเวลา plan ให้พอดีเสียง → คืน (track, sr)"""
    import make_vo as mv
    vdir = os.path.join(HERE, "..", "assets", "me", "voice")
    refs = json.load(open(os.path.join(vdir, "me-refs.json"), encoding="utf-8"))
    for r in refs.values():
        r["wav"] = os.path.join(vdir, r["wav"])
    os.makedirs(cache_dir, exist_ok=True)
    clone = None
    out = {}
    segs = [("hook", plan.get("hook"))] + [(f"r{i}", r) for i, r in enumerate(plan["rounds"])] + \
        [("outro", plan.get("outro"))]
    for key, seg in segs:
        if not seg or not seg.get("say"):
            continue
        emo = seg.get("emo", "happy")
        h = hashlib.md5(f"{seg['say']}|{emo}|v3".encode()).hexdigest()[:10]
        path = os.path.join(cache_dir, f"{key}-{h}.wav")
        if os.path.exists(path):
            out[key] = mv.read_wav(path)
            continue
        if clone is None:
            clone = mv.Clone(refs["calm"]["wav"], refs["calm"]["text"])
        rk, sp, st = mv.ME_EMO.get(emo, mv.ME_EMO["happy"])
        r_ = refs.get(rk) or refs["calm"]
        x, _ = clone.best(seg["say"], takes=4, speed=sp, ref=r_["wav"], ref_text=r_["text"])
        au = mv.room_chain(mv.pitch_shift(x, st))
        with wave.open(path, "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(mv.SR)
            w.writeframes((np.clip(au, -1, 1) * 32767).astype(np.int16).tobytes())
        out[key] = au
        print(f"เสียง {key:5s} {emo:8s} {len(au) / mv.SR:4.1f} วิ  {seg['say']}")
    sr = mv.SR
    dur = {k: len(v) / sr for k, v in out.items()}
    t = 0.0
    places = []
    if plan.get("hook"):
        plan["hook"]["until"] = round(max(plan["hook"].get("until", 2.0), 0.25 + dur.get("hook", 0) + 0.35), 2)
        places.append(("hook", 0.25))
        t = plan["hook"]["until"]
    for i, r in enumerate(plan["rounds"]):
        r["start"] = round(t, 2)
        r["end"] = round(t + max(3.6, 0.2 + dur.get(f"r{i}", 0) + 1.7), 2)  # + เวลานับ 3-2-1
        places.append((f"r{i}", r["start"] + 0.2))
        t = r["end"]
    if plan.get("outro"):
        plan["outro"]["start"] = round(t, 2)
        places.append(("outro", t + 0.3))
        t += max(2.8, 0.3 + dur.get("outro", 0) + 1.0)
    plan["duration"] = round(t, 2)
    track = np.zeros(int((t + 1) * sr), np.float32)
    for key, t0 in places:
        if key in out:
            s0 = int(t0 * sr)
            track[s0:s0 + len(out[key])] += out[key][: len(track) - s0]
    track = track / (np.abs(track).max() + 1e-9) * 0.89
    track += mv.room_tone(len(track), level=0.004)
    return track[: int(t * sr)], sr


def broken_heart(size=230):
    """หัวใจแตก (วาดเอง ไม่ใช้อีโมจิ) — ไว้กลางปก"""
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c, s = size / 2, size * 0.42
    for off, col in ((8, LINE), (0, (238, 52, 92))):
        heart(d, c + off * 0.5, c - 10 + off * 0.5, s, col)
    crack = [(c - 6, c - 10 - s * 0.55), (c + 18, c - 10 - s * 0.15), (c - 16, c - 10 + s * 0.2),
             (c + 12, c - 10 + s * 0.55), (c, c - 10 + s * 1.08)]
    d.line(crack, fill=(255, 255, 255), width=14, joint="curve")
    d.ellipse((c - s * 0.62, c - 10 - s * 0.42, c - s * 0.34, c - 10 - s * 0.14), fill=(255, 255, 255, 160))
    return im


def polaroid(spec, tag, base, rot):
    """การ์ดรูปพระรองแบบโพลารอยด์ + ชื่อ + ป้ายปี"""
    w, h = 380, 470
    im = Image.new("RGBA", (w + 30, h + 30), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((14, 20, w + 14, h + 20), radius=26, fill=(0, 0, 0, 50))
    d.rounded_rectangle((0, 0, w, h), radius=26, fill=(255, 255, 255), outline=LINE, width=6)
    ph = photo_box(spec.get("photo"), w - 40, 320, base)
    im.alpha_composite(ph, (20, 20))
    f = fit_font(spec["name"], "Prompt-SemiBold.ttf", 52, w - 40)
    d.text((w / 2, 378), spec["name"], font=f, fill=INK, anchor="mm")
    old = "ตำนาน" in tag
    col = (255, 196, 64) if old else BLUE
    tf = F("Prompt-SemiBold.ttf", 32)
    tw = d.textlength(tag, font=tf)
    d.rounded_rectangle((w / 2 - tw / 2 - 22, 410, w / 2 + tw / 2 + 22, 456), radius=23, fill=col)
    d.text((w / 2, 433), tag, font=tf, fill=INK if old else (255, 255, 255), anchor="mm")
    return im.rotate(rot, resample=Image.BICUBIC, expand=True)


def render_cover(plan, out, mascot, base="."):
    """ปก: หน้าพระรองทุกเรื่อง (โพลารอยด์ 2x2) + หัวใจแตกกลางจอ + ฮุก — วางของสำคัญในช่วงกลาง 3:4"""
    fr = background()
    floating_hearts(fr, 3.0)
    d = ImageDraw.Draw(fr)
    if plan.get("series"):
        kicker_pill(d, f"{plan['series']} · EP.{plan.get('ep', 1)}", y=250)
    paste_center(fr, boxed(plan["hook"]["text"], 80, rot=-2), W / 2, 470)
    rounds = plan["rounds"][:4]
    has_photo = all(r["b"].get("photo") not in (None, "PLACEHOLDER") for r in rounds)
    if has_photo:
        spots = [(295, 885), (785, 885), (295, 1385), (785, 1385)][:len(rounds)]
        rots = [4, -3, -4, 3]
        for (x, y), r, rt in zip(spots, rounds, rots):
            parts = r.get("show_en", "").split("·")
            tag = parts[-1].strip() if len(parts) > 1 else r.get("show_th", "")
            paste_center(fr, polaroid(r["b"], tag, base, rt), x, y)
        paste_center(fr, broken_heart(230), W / 2, 1135)
        paste_center(fr, text_layer([("ทีมพระรอง หรือ ทีมพระเอก?", F("Prompt-SemiBold.ttf", 58), INK), ("เมนต์บอก!", F("Prompt-SemiBold.ttf", 70), PINK)]), W / 2 - 60, 1745)
        m = mascot.copy()
        m.thumbnail((220, 260))
        fr.alpha_composite(m, (W - m.width - 30, H - m.height - 20))
    else:
        for i, txt in enumerate(("A", "B")):
            col = PINK if txt == "A" else BLUE
            x = W / 2 + (-170 if i == 0 else 170)
            d.ellipse((x - 85, 790 - 85, x + 85, 790 + 85), fill=col, outline=LINE, width=8)
            d.text((x, 795), txt, font=F("Kanit-Bold.ttf", 110), fill=(255, 255, 255), anchor="mm")
        paste_center(fr, vs_badge(), W / 2, 790, 0.7)
        paste_center(fr, text_layer([("ทีมไหน? เมนต์บอก!", F("Prompt-SemiBold.ttf", 70), PINK)]), W / 2, 960)
        paste_center(fr, mascot, W / 2, 1330)
    fr.convert("RGB").save(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--music", default="heartbreak", choices=["heartbreak", "cute", "office", "chill", "none"])
    ap.add_argument("--vo", action="store_true", help="ใส่เสียงพากย์ด้วยเสียงเจ้าของช่อง (โคลน)")
    ap.add_argument("--cover", help="บันทึกภาพปกด้วย")
    ap.add_argument("--cover-only", action="store_true", help="ทำแค่ภาพปก ไม่ทำคลิป")
    a = ap.parse_args()
    plan = json.load(open(a.plan, encoding="utf-8"))
    base = os.path.dirname(os.path.abspath(a.plan))
    tmp = tempfile.mkdtemp(prefix="vs-")
    vo = None
    if a.vo:
        track, sr = make_voice(plan, os.path.join(tempfile.gettempdir(), "versus-vo-cache"))
        vo = os.path.join(tmp, "vo.wav")
        with wave.open(vo, "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(sr)
            w.writeframes((np.clip(track, -1, 1) * 32767).astype(np.int16).tobytes())
        json.dump(plan, open(os.path.splitext(a.plan)[0] + "-vo.json", "w", encoding="utf-8"),
                  ensure_ascii=False, indent=1)
    total = float(plan["duration"])
    rounds = plan["rounds"]
    bg = background()
    cards = [(card("a", r["a"], base), card("b", r["b"], base)) for r in rounds]
    vs = vs_badge()
    mascot = draw_nagaji(pose="think", face="think", height=430, outfit="school")
    mascot_cheer = draw_nagaji(pose="cheer", face="happy", height=430, outfit="school")
    mascot_wow = draw_nagaji(pose="point", face="surprised", height=430, outfit="school")
    if a.cover:
        render_cover(plan, a.cover, mascot_wow, base)
        if a.cover_only:
            print("ปก:", a.cover)
            return
    hook = plan.get("hook")
    hook_img = boxed(hook["text"]) if hook else None
    digits = {n: countdown_digit(n) for n in (1, 2, 3)}
    silent = os.path.join(tmp, "v.mp4")
    ff = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium",
                           "-crf", "20", "-pix_fmt", "yuv420p", silent], stdin=subprocess.PIPE)
    outro = plan.get("outro")
    for fi in range(int(round(total * FPS))):
        t = fi / FPS
        fr = bg.copy()
        floating_hearts(fr, t)
        d = ImageDraw.Draw(fr)
        shake = (0, 0)
        if hook and t < hook["until"]:
            k = ease(t / 0.35)
            if t < 0.25:
                shake = (math.sin(t * 90) * 14, math.cos(t * 70) * 10)
            if plan.get("series"):
                kicker_pill(d, f"{plan['series']} · EP.{plan.get('ep', 1)}")
            paste_center(fr, hook_img, W / 2, 780, (1.35 - 0.35 * k) * (1 + 0.02 * math.sin(t * 8)))
            paste_center(fr, mascot_wow, W / 2, 1250 + math.sin(t * 3) * 6)
            if t < 0.1:
                fr.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(200 * (1 - t / 0.1)))))
        elif outro and t >= outro["start"]:
            tl = t - outro["start"]
            k = ease_back(tl / 0.3)
            l1 = text_layer([(outro["line1"], fit_font(outro["line1"], "Prompt-SemiBold.ttf", 110, 960), PINK)])
            paste_center(fr, l1, W / 2, 560, 0.6 + 0.4 * k, min(1, tl / 0.1))
            if outro.get("line2"):
                l2 = text_layer([(ln, fit_font(ln, "Prompt-SemiBold.ttf", 60, 960), INK)
                                 for ln in outro["line2"].split("\n")])
                paste_center(fr, l2, W / 2, 740, 1.0, min(1, max(0, tl - 0.15) / 0.2))
            paste_center(fr, mascot_cheer, W / 2, 1120 + -abs(math.sin(tl * 6)) * 20)
            if outro.get("follow") and tl > 0.4:
                kk = ease_back((tl - 0.4) / 0.25)
                btn = Image.new("RGBA", (620, 150), (0, 0, 0, 0))
                bd = ImageDraw.Draw(btn)
                bd.rounded_rectangle((8, 12, 612, 142), radius=65, fill=(35, 26, 40))
                bd.rounded_rectangle((0, 0, 604, 130), radius=65, fill=(254, 44, 85), outline=(35, 26, 40), width=6)
                bd.text((302, 65), "+ ติดตาม", font=F("Prompt-SemiBold.ttf", 64), fill="white", anchor="mm")
                paste_center(fr, btn, W / 2, 1390, kk * (1 + 0.05 * math.sin(tl * 7)), min(1, kk))
                paste_center(fr, text_layer([(outro["follow"], F("Prompt-SemiBold.ttf", 44), INK)]), W / 2, 1500,
                             1.0, min(1, kk))
        else:
            ri = max([i for i, r in enumerate(rounds) if t >= r["start"]] or [0])
            r = rounds[ri]
            tl = t - r["start"]
            dur = r["end"] - r["start"]
            for k_ in range(len(rounds)):  # แถบความคืบหน้า
                x0 = W / 2 - 240 + k_ * 165
                done = 1.0 if k_ < ri else (min(1.0, tl / dur) if k_ == ri else 0.0)
                d.rounded_rectangle((x0, 220, x0 + 150, 236), radius=8, fill=(255, 255, 255))
                if done > 0:
                    d.rounded_rectangle((x0, 220, x0 + max(16, 150 * done), 236), radius=8, fill=PINK)
            rf = F("Prompt-SemiBold.ttf", 40)
            lab = f"รอบ {ri + 1}/{len(rounds)}"
            lw = d.textlength(lab, font=rf)
            d.rounded_rectangle((W / 2 - lw / 2 - 34, 256, W / 2 + lw / 2 + 34, 324), radius=34, fill=INK)
            d.text((W / 2, 290), lab, font=rf, fill=(255, 255, 255), anchor="mm")
            k = ease_back(tl / 0.3)
            th = text_layer([(r["show_th"], fit_font(r["show_th"], "Prompt-SemiBold.ttf", 86, 980), INK)])
            paste_center(fr, th, W / 2, 400, 0.7 + 0.3 * k, min(1, tl / 0.12))
            if r.get("show_en"):
                en = text_layer([(r["show_en"], F("Prompt-Medium.ttf", 40), (120, 96, 130))])
                paste_center(fr, en, W / 2, 478, 1.0, min(1, tl / 0.2))
            ca, cb = cards[ri]
            cy = 860 if "photo" in r["a"] else 820
            for side, cimg, delay, x_end, rot in (("a", ca, 0.25, 285, 3), ("b", cb, 0.5, 795, -3)):
                kk = (tl - delay) / SLAM
                if kk <= 0:
                    continue
                if 1.0 < kk < 1.5:
                    shake = (math.sin(t * 95) * 9, 0)
                paste_center(fr, cimg.rotate(rot, resample=Image.BICUBIC, expand=True), x_end,
                             cy + math.sin(t * 2 + (0 if side == "a" else 1)) * 6, 1.0 + 0.35 * (1 - ease(kk)),
                             min(1, kk * 2))
            if tl > 0.85:
                kv = ease_back((tl - 0.85) / 0.25)
                paste_center(fr, vs.rotate(math.sin(t * 3) * 8 + (1 - min(1, kv)) * 180, resample=Image.BICUBIC),
                             W / 2, 650, 0.85 * kv * (1 + 0.06 * math.sin(t * 8)))
            cd0 = dur - 1.5
            if tl > 1.0:
                q = text_layer([("ทีมไหน?", F("Prompt-SemiBold.ttf", 76), PINK)])
                paste_center(fr, q, W / 2, 1260, 1 + 0.04 * math.sin(t * 6), min(1, (tl - 1.0) / 0.2))
            if tl >= cd0:
                n = 3 - int((tl - cd0) / 0.5)
                ph = ((tl - cd0) % 0.5) / 0.5
                if 1 <= n <= 3:
                    paste_center(fr, digits[n], W / 2, 1410, 1.25 - 0.25 * ease(ph * 2))
            paste_center(fr, mascot, 930, 1430 + math.sin(t * 3) * 6, 0.55)
        if shake != (0, 0):
            fr2 = bg.copy()
            fr2.alpha_composite(fr, (int(shake[0]), int(shake[1])))
            fr = fr2
        ff.stdin.write(fr.convert("RGB").tobytes())
    ff.stdin.close()
    if ff.wait() != 0:
        raise SystemExit("ffmpeg failed")
    cues = []
    if hook:
        cues += ["hit@0.02", "whoosh@0.05"]
    for r in rounds:
        dur = r["end"] - r["start"]
        cues += [f"whoosh@{r['start']:.2f}", f"pop@{r['start'] + 0.25 + SLAM:.2f}",
                 f"pop@{r['start'] + 0.5 + SLAM:.2f}", f"boing@{r['start'] + 0.85:.2f}"]
        cues += [f"tick@{r['start'] + dur - 1.5 + k * 0.5:.2f}" for k in range(3)]
    if outro:
        cues += [f"yay@{outro['start']:.2f}", f"bell@{outro['start'] + 0.4:.2f}"]
    sfx = os.path.join(tmp, "sfx.wav")
    subprocess.run([sys.executable, os.path.join(HERE, "sfx.py"), "--duration", f"{total:.2f}", "--out", sfx,
                    "--cues", ",".join(cues)], check=True)
    ins, mix = [sfx], [0.5 if vo else 0.9]
    if a.music != "none":
        mus = os.path.join(tmp, "m.wav")
        subprocess.run([sys.executable, os.path.join(HERE, "make_music.py"), "--mood", a.music, "--duration",
                        f"{total:.2f}", "--out", mus], check=True)
        ins.append(mus)
        mix.append(0.25 if vo else 0.6)
    if vo:
        ins.append(vo)
        mix.append(1.0)
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", silent]
    for p in ins:
        cmd += ["-i", p]
    fc = "".join(f"[{i + 1}:a]aresample=44100,aformat=channel_layouts=stereo,volume={v}[a{i}];"
                 for i, v in enumerate(mix))
    fc += "".join(f"[a{i}]" for i in range(len(ins))) + \
        f"amix=inputs={len(ins)}:duration=longest:normalize=0,alimiter=limit=0.89[a]"
    cmd += ["-filter_complex", fc, "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
            "-t", f"{total:.3f}", "-movflags", "+faststart", a.out]
    subprocess.run(cmd, check=True)
    print(f"เสร็จ: {a.out} ({total:.1f} วิ)")


if __name__ == "__main__":
    main()
