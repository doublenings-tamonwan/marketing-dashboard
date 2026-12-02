"""คลิปลุคเที่ยว v3 "OOTD callout" — ฮุกซูมกระแทก → หยุดภาพ ป้ายชี้ของทีละชิ้น (แบบนิตยสาร) → ตัดเร็วตามบีต → ปิดด้วยคำถามตอบเลขเดียว
ใช้: python3 make_outfit_callout.py <out.mp4> <spec.json>
spec: {"hero": {"img","t"}, "items":[{"x","y","label","lx","ly"}] (พิกัดบนจอ 1080x1920 หลังครอปเต็มจอ),
       "montage":[{"img","cx","cy","z"}], "end":{"img","t","t2"}}"""
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageOps
sys.path.insert(0, os.path.dirname(__file__))
from make_product_minimal import photo_text, sparkle, W, H, FPS, INK
from make_shirt_slides import font, PILL_BG, PILL_FG

def fill(path):
    im = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    sc = max(W / im.width, H / im.height)
    return im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS), sc

def view(im, cx, cy, z):
    cw, ch = W / z, H / z
    x0 = min(max(cx - cw / 2, 0), im.width - cw); y0 = min(max(cy - ch / 2, 0), im.height - ch)
    return im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.LANCZOS).convert("RGBA")

def callout(fr, it, a):
    """a = 0..1 ความคืบหน้าแอนิเมชัน"""
    d = ImageDraw.Draw(fr)
    x, y, lx, ly = it["x"], it["y"], it["lx"], it["ly"]
    r = 16 * min(1, a * 3)
    if r > 1:
        d.ellipse((x - r - 6, y - r - 6, x + r + 6, y + r + 6), fill=PILL_BG + (255,) if len(PILL_BG) == 3 else PILL_BG)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, 255))
    la = max(0.0, min(1.0, (a - 0.2) / 0.4))
    if la > 0:
        ex, ey = x + (lx - x) * la, y + (ly - y) * la
        d.line([(x, y), (ex, ey)], fill=(255, 255, 255, 255), width=5)
    ta = max(0.0, min(1.0, (a - 0.5) / 0.4))
    if ta > 0:
        f = font("Itim-Regular.ttf", 50)
        tw = d.textlength(it["label"], font=f); w, h = tw + 56, 92
        bx0 = lx - w / 2 if abs(lx - x) < 40 else (lx - w if lx < x else lx)
        box = Image.new("RGBA", (int(w) + 30, h + 30), (0, 0, 0, 0)); bd = ImageDraw.Draw(box)
        bd.rounded_rectangle((15, 15, 15 + w, 15 + h), radius=46, fill=(255, 255, 255, int(240 * ta)))
        bd.text((15 + w / 2, 15 + h / 2), it["label"], font=f, fill=INK + (int(255 * ta),), anchor="mm")
        sh = Image.new("RGBA", box.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((18, 22, 18 + w, 22 + h), radius=46, fill=(0, 0, 0, int(70 * ta)))
        fr.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)), (int(bx0) - 15, int(ly - h / 2) - 15))
        fr.alpha_composite(box, (int(bx0) - 15, int(ly - h / 2) - 15))

def main():
    out, spec = sys.argv[1], json.load(open(sys.argv[2]))
    pr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                           "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out],
                          stdin=subprocess.PIPE)
    emit = lambda f: pr.stdin.write(f.convert("RGB").tobytes())
    cues, t = ["hit@0.02"], 0.0
    hero, _ = fill(spec["hero"]["img"]); hc = (hero.width / 2, hero.height / 2)
    # 1 ฮุก: ซูมกระแทก + พาดหัว
    k = int(1.1 * FPS)
    for i in range(k):
        e = min(1, i / (0.25 * FPS)); z = 1.22 - 0.22 * (1 - (1 - e) ** 3)
        f = view(hero, *hc, z)
        photo_text(f, 330, spec["hero"]["t"], 96)
        if "t2" in spec["hero"]: photo_text(f, 450, spec["hero"]["t2"], 60)
        emit(f)
    t += k / FPS
    # 2 ป้ายชี้ของทีละชิ้น (ภาพนิ่ง ซูมช้ามาก)
    items = spec["items"]; per = 0.55
    k = int((per * len(items) + 0.6) * FPS)
    for i in range(k):
        ts = i / FPS; f = view(hero, *hc, 1.0 + 0.02 * ts)
        for j, it in enumerate(items):
            a = (ts - j * per) / 0.45
            if a > 0: callout(f, it, min(1, a))
        emit(f)
    for j in range(len(items)): cues.append(f"pop@{t + j * per:.2f}")
    t += k / FPS
    # 3 ตัดเร็วตามบีต
    for m in spec["montage"]:
        im, sc = fill(m["img"]); cues.append(f"whoosh@{t - 0.1:.2f}")
        k = int(m.get("dur", 0.6) * FPS)
        for i in range(k):
            e = i / k; z = m.get("z", 1.0) * (1.08 - 0.08 * min(1, e * 2))
            cx = (m["cx"] + (m.get("cx1", m["cx"]) - m["cx"]) * e) * sc
            f = view(im, cx, m["cy"] * sc, z)
            if m.get("t"): photo_text(f, 360, m["t"], 80)
            if i < 2: f.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, 110 - i * 50)))
            emit(f)
        t += k / FPS
    # 4 ปิด: คำถามตอบเลขเดียว
    im, sc = fill(spec["end"]["img"]); cues.append(f"sparkle@{t:.2f}")
    k = int(2.2 * FPS)
    for i in range(k):
        e = i / k; f = view(im, im.width / 2, im.height / 2, 1.0 + 0.05 * e)
        photo_text(f, 330, spec["end"]["t"], 92)
        if e > 0.25: photo_text(f, 450, spec["end"]["t2"], 60)
        emit(f)
    t += k / FPS
    pr.stdin.close(); pr.wait()
    here = os.path.dirname(os.path.abspath(__file__)); wav = out + ".sfx.wav"
    subprocess.run([sys.executable, "-I", os.path.join(here, "..", "..", "editor", "sfx.py"), "--duration", f"{t + 0.2:.2f}",
                    "--out", wav, "--cues", ",".join(cues)], check=True)
    tmp = out + ".tmp.mp4"; os.replace(out, tmp)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", out], check=True)
    os.remove(tmp); os.remove(wav); print("ok", out, f"{t:.1f}s")

if __name__ == "__main__":
    main()
