"""คลิป "ทีมพระเอก vs ทีมพระรอง" (แนวชวนคอมเมนต์) 1080x1920 — ไม่มีฟุตเทจ ไม่ใช้ภาพนักแสดง/ภาพจากซีรีส์

    python3 office/editor/versus.py --plan plan.json --out preview.mp4 [--music cute|office|chill|none]

plan.json:
{"duration": 18.0, "hook": {"text": "ซีรีส์ที่คนทั้งประเทศอกหักแทนพระรอง", "until": 2.0},
 "rounds": [{"start": 2.0, "end": 6.5, "show_th": "...", "show_en": "...",
   "a": {"label": "ทีมพระเอก", "name": "...", "trait": "...", "emoji": "🥰💼"},
   "b": {"label": "ทีมพระรอง", "name": "...", "trait": "...", "emoji": "🥺☂️"}}],
 "outro": {"start": 15.5, "line1": "เมนต์บอก!", "line2": "...", "follow": "ติดตามไว้ สัปดาห์หน้ามีอีก!"}}
- ฉาก: พื้นไล่สีชมพู → ลาเวนเดอร์ หัวใจลอย · การ์ด 2 ใบเลื่อนเข้าจากซ้าย/ขวา · ป้าย VS เด้ง · นับถอยหลัง "ทีมไหน?"
- น้องนางางิ (ชุดนักเรียน — ซีรีส์ "ซีรีส์ไม่ได้บอก") ทำท่าคิดด้านล่าง · ตอนจบปุ่ม "+ ติดตาม"
- ไม่มีตัวเลขผลโหวต (ห้ามแต่งตัวเลข)
"""
import argparse
import math
import os
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageFilter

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


def card(side, name, trait, emoji, label):
    """การ์ดตัวละคร (ข้อความ + อีโมจิ เท่านั้น)"""
    col, bg = (PINK, PINK_BG) if side == "a" else (BLUE, BLUE_BG)
    w, h = 470, 560
    im = Image.new("RGBA", (w + 20, h + 24), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 14, w + 10, h + 14), radius=40, fill=(0, 0, 0, 45))
    d.rounded_rectangle((0, 0, w, h), radius=40, fill=(255, 255, 255), outline=LINE, width=7)
    d.rounded_rectangle((0, 0, w, 96), radius=40, fill=col)
    d.rectangle((0, 56, w, 96), fill=col)
    d.line((0, 96, w, 96), fill=LINE, width=5)
    d.rounded_rectangle((0, 0, w, h), radius=40, outline=LINE, width=7)
    d.text((w / 2, 50), label, font=F("Prompt-SemiBold.ttf", 46), fill=(255, 255, 255), anchor="mm")
    em = emoji_strip(emoji, 120)
    im.alpha_composite(em, (int(w / 2 - em.width / 2), 130))
    nf = fit_font(name, "Prompt-SemiBold.ttf", 64, w - 50)
    d.text((w / 2, 330), name, font=nf, fill=INK, anchor="mm")
    tf = fit_font(trait, "Prompt-Medium.ttf", 40, w - 60)
    tw = d.textlength(trait, font=tf)
    d.rounded_rectangle((w / 2 - tw / 2 - 26, 400, w / 2 + tw / 2 + 26, 470), radius=35, fill=bg)
    d.text((w / 2, 435), trait, font=tf, fill=INK, anchor="mm")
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


def main():
    import json
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--music", default="cute", choices=["cute", "office", "chill", "none"])
    a = ap.parse_args()
    plan = json.load(open(a.plan, encoding="utf-8"))
    total = float(plan["duration"])
    rounds = plan["rounds"]
    bg = background()
    cards = [(card("a", r["a"]["name"], r["a"]["trait"], r["a"]["emoji"], r["a"].get("label", "ทีมพระเอก")),
              card("b", r["b"]["name"], r["b"]["trait"], r["b"]["emoji"], r["b"].get("label", "ทีมพระรอง")))
             for r in rounds]
    vs = vs_badge()
    mascot = draw_nagaji(pose="think", face="think", height=430, outfit="school")
    mascot_cheer = draw_nagaji(pose="cheer", face="happy", height=430, outfit="school")
    hook = plan.get("hook")
    hook_img = None
    if hook:
        lines = hook["text"].split("\n")
        f = fit_font(max(lines, key=len), "Prompt-SemiBold.ttf", 84, 900)
        hook_img = text_layer([(ln, f, INK) for ln in lines])
        pad = Image.new("RGBA", (hook_img.width + 80, hook_img.height + 60), (0, 0, 0, 0))
        dd = ImageDraw.Draw(pad)
        dd.rounded_rectangle((10, 16, pad.width - 4, pad.height - 4), radius=40, fill=(0, 0, 0, 45))
        dd.rounded_rectangle((0, 0, pad.width - 14, pad.height - 20), radius=40, fill=(255, 255, 255), outline=LINE,
                             width=7)
        pad.alpha_composite(hook_img, (26, 20))
        hook_img = pad.rotate(-3, resample=Image.BICUBIC, expand=True)
    tmp = tempfile.mkdtemp(prefix="vs-")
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
        if hook and t < hook["until"]:
            k = ease_back(t / 0.3)
            paste_center(fr, hook_img, W / 2, 780, (0.6 + 0.4 * k) * (1 + 0.02 * math.sin(t * 8)), min(1, t / 0.1))
            paste_center(fr, mascot, W / 2, 1250 + math.sin(t * 3) * 6)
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
            # หัวข้อ: รอบ + ชื่อเรื่อง
            rf = F("Prompt-SemiBold.ttf", 40)
            lab = f"รอบ {ri + 1}/{len(rounds)}"
            lw = d.textlength(lab, font=rf)
            d.rounded_rectangle((W / 2 - lw / 2 - 34, 250, W / 2 + lw / 2 + 34, 318), radius=34, fill=INK)
            d.text((W / 2, 284), lab, font=rf, fill=(255, 255, 255), anchor="mm")
            k = ease_back(tl / 0.3)
            th = text_layer([(r["show_th"], fit_font(r["show_th"], "Prompt-SemiBold.ttf", 86, 980), INK)])
            paste_center(fr, th, W / 2, 400, 0.7 + 0.3 * k, min(1, tl / 0.12))
            if r.get("show_en"):
                en = text_layer([(r["show_en"], F("Prompt-Medium.ttf", 40), (120, 96, 130))])
                paste_center(fr, en, W / 2, 478, 1.0, min(1, tl / 0.2))
            ca, cb = cards[ri]
            ka, kb = ease(tl / 0.35), ease((tl - 0.15) / 0.35)
            paste_center(fr, ca.rotate(3, resample=Image.BICUBIC, expand=True), 285 - (1 - ka) * 500,
                         820 + math.sin(t * 2) * 6, 1.0, min(1, ka * 1.5))
            paste_center(fr, cb.rotate(-3, resample=Image.BICUBIC, expand=True), 795 + (1 - kb) * 500,
                         820 + math.sin(t * 2 + 1) * 6, 1.0, min(1, kb * 1.5))
            if tl > 0.45:
                kv = ease_back((tl - 0.45) / 0.25)
                paste_center(fr, vs.rotate(math.sin(t * 3) * 8, resample=Image.BICUBIC), W / 2, 660,
                             0.85 * kv * (1 + 0.06 * math.sin(t * 8)))
            # ทีมไหน? + นับถอยหลัง
            if tl > 0.9:
                q = text_layer([("ทีมไหน?", F("Prompt-SemiBold.ttf", 76), PINK)])
                paste_center(fr, q, W / 2, 1180, 1 + 0.04 * math.sin(t * 6), min(1, (tl - 0.9) / 0.2))
                p = min(1.0, (tl - 0.9) / max(0.1, dur - 1.1))
                cx, cy, rr = W / 2, 1300, 40
                d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=(255, 255, 255), width=10)
                d.arc((cx - rr, cy - rr, cx + rr, cy + rr), -90, -90 + 360 * (1 - p), fill=PINK, width=10)
            paste_center(fr, mascot, 900, 1370 + math.sin(t * 3) * 6, 0.62)
        ff.stdin.write(fr.convert("RGB").tobytes())
    ff.stdin.close()
    if ff.wait() != 0:
        raise SystemExit("ffmpeg failed")
    # เสียง: เพลง + วู้บ/ป๊อป/ดึ๋ง
    cues = []
    if hook:
        cues.append("pop@0.05")
    for r in rounds:
        cues += [f"whoosh@{r['start']:.2f}", f"pop@{r['start'] + 0.15:.2f}", f"boing@{r['start'] + 0.45:.2f}"]
    if outro:
        cues += [f"yay@{outro['start']:.2f}", f"bell@{outro['start'] + 0.4:.2f}"]
    sfx = os.path.join(tmp, "sfx.wav")
    subprocess.run([sys.executable, os.path.join(HERE, "sfx.py"), "--duration", f"{total:.2f}", "--out", sfx,
                    "--cues", ",".join(cues)], check=True)
    ins, mix = [sfx], [0.9]
    if a.music != "none":
        mus = os.path.join(tmp, "m.wav")
        subprocess.run([sys.executable, os.path.join(HERE, "make_music.py"), "--mood", a.music, "--duration",
                        f"{total:.2f}", "--out", mus], check=True)
        ins.append(mus)
        mix.append(0.6)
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
