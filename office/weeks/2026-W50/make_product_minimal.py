"""คลิปสินค้ามินิมอล (แนว template โทนครีม) จาก "ของจริง" ของเจ้าของช่อง — ไม่มีภาพ AI
ฉาก: สินค้าไดคัทลอยบนพื้นครีม → ซูมรายละเอียด → รูปจริงที่ใส่/ใช้ → รูปจริงอีกรูป + คำถามปิด
ใช้: python3 make_product_minimal.py <out.mp4> <spec.json>
spec: {"product": png ไดคัท, "detail": [x0,y0,x1,y1] ส่วนที่ซูมในฉาก 2,
       "photos": [{"img":..,"cx":..,"cy":..}], "t1","t1b","t2","t3","t4","t4b": ข้อความ}"""
import json, math, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageOps
sys.path.insert(0, os.path.dirname(__file__))
from make_shirt_slides import font

W, H, FPS = 1080, 1920, 30
INK = (90, 70, 54)

def backdrop():
    bg = Image.new("RGB", (W, H))
    top, bot = (247, 242, 235), (226, 214, 198)
    px = bg.load()
    for y in range(H):
        t = y / H; c = tuple(int(top[i] * (1 - t) + bot[i] * t) for i in range(3))
        for x in range(0, W): px[x, y] = c
    bg = bg.convert("RGBA")
    # เงาแสงหน้าต่างนุ่ม ๆ
    l = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(l)
    for i in range(4): d.polygon([(120 + i * 200, 0), (260 + i * 200, 0), (560 + i * 200, H), (420 + i * 200, H)], fill=(255, 255, 255, 26))
    bg.alpha_composite(l.filter(ImageFilter.GaussianBlur(30)))
    return bg

def sparkle(d, x, y, r, col=(200, 160, 120)):
    d.line([(x - r, y), (x + r, y)], fill=col, width=4); d.line([(x, y - r), (x, y + r)], fill=col, width=4)
    d.line([(x - r * .45, y - r * .45), (x + r * .45, y + r * .45)], fill=col, width=3)

def hand_text(im, y, t, size, sp=True):
    d = ImageDraw.Draw(im); f = font("Itim-Regular.ttf", size)
    d.text((W / 2, y), t, font=f, fill=INK, anchor="mm")
    if sp:
        w = d.textlength(t, font=f)
        sparkle(d, W / 2 - w / 2 - 50, y - 20, 18); sparkle(d, W / 2 + w / 2 + 45, y + 10, 14)

def photo_text(im, y, t, size):
    f = font("Itim-Regular.ttf", size)
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((W / 2, y), t, font=f, fill=(255, 255, 255, 235), anchor="mm", stroke_width=14, stroke_fill=(255, 255, 255, 235))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    ImageDraw.Draw(im).text((W / 2, y), t, font=f, fill=INK, anchor="mm")

def place(bg, prod, cx, cy, h, bob=0.0):
    s = h / prod.height; p = prod.resize((int(prod.width * s), int(prod.height * s)), Image.LANCZOS)
    sh = Image.new("RGBA", bg.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse((cx - p.width * .38, cy + h / 2 - 45, cx + p.width * .38, cy + h / 2 + 5), fill=(80, 60, 40, 80))
    bg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(25)))
    bg.alpha_composite(p, (int(cx - p.width / 2), int(cy - h / 2 + bob)))

def photo_frame(im, cx, cy, z):
    cw, ch = W / z, H / z
    x0 = min(max(cx - cw / 2, 0), im.width - cw); y0 = min(max(cy - ch / 2, 0), im.height - ch)
    return im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.LANCZOS).convert("RGBA")

def main():
    out, spec = sys.argv[1], json.load(open(sys.argv[2]))
    prod = Image.open(spec["product"]).convert("RGBA")
    bgb = backdrop()
    pics = []
    for p in spec["photos"]:
        im = ImageOps.exif_transpose(Image.open(p["img"])).convert("RGB")
        s = max(W / im.width, H / im.height); im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
        pics.append((im, p["cx"] * s, p["cy"] * s))
    pr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                           "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out],
                          stdin=subprocess.PIPE)
    emit = lambda im: pr.stdin.write(im.convert("RGB").tobytes())
    cues, t0 = ["sparkle@0.05"], 0.0
    # 1 สินค้าลอย
    k = int(2.4 * FPS)
    for i in range(k):
        t = i / k; im = bgb.copy()
        place(im, prod, 560, 1060, 860 * (0.92 + 0.08 * min(1, t * 3)), bob=math.sin(t * math.pi * 2) * 10)
        hand_text(im, 380, spec["t1"], 92)
        if t > 0.25: hand_text(im, 500, spec["t1b"], 54, sp=False)
        emit(im)
    t0 += k / FPS; cues.append(f"whoosh@{t0 - 0.12:.2f}")
    # 2 ซูมรายละเอียด
    x0, y0, x1, y1 = spec["detail"]; det = prod.crop((x0, y0, x1, y1))
    k = int(2.0 * FPS)
    for i in range(k):
        t = i / k; im = bgb.copy()
        place(im, det, 540, 1020, 900 * (1.0 + 0.06 * t))
        hand_text(im, 380, spec["t2"], 80)
        emit(im)
    t0 += k / FPS; cues.append(f"whoosh@{t0 - 0.12:.2f}")
    # 3 รูปจริง ซูมออกจากสินค้า
    (im3, cx, cy) = pics[0]
    k = int(2.4 * FPS)
    for i in range(k):
        t = i / k; e = 1 - (1 - min(1, t * 1.4)) ** 3; z = 2.6 - 1.6 * e
        fcx = cx + (im3.width / 2 - cx) * e; fcy = cy + (im3.height / 2 - cy) * e
        im = photo_frame(im3, fcx, fcy, z)
        if t > 0.35: photo_text(im, 360, spec["t3"], 84)
        emit(im)
    t0 += k / FPS; cues.append(f"pop@{t0:.2f}")
    # 4 รูปจริงอีกรูป + คำถาม
    (im4, cx, cy) = pics[1]
    k = int(2.4 * FPS)
    for i in range(k):
        t = i / k; z = 1.0 + 0.06 * t
        im = photo_frame(im4, im4.width / 2, im4.height / 2, z)
        photo_text(im, 360, spec["t4"], 84)
        if t > 0.4: photo_text(im, 470, spec["t4b"], 56)
        emit(im)
    t0 += k / FPS
    pr.stdin.close(); pr.wait()
    here = os.path.dirname(os.path.abspath(__file__))
    wav = out + ".sfx.wav"
    subprocess.run([sys.executable, "-I", os.path.join(here, "..", "..", "editor", "sfx.py"), "--duration", f"{t0 + 0.2:.2f}",
                    "--out", wav, "--cues", ",".join(cues)], check=True)
    tmp = out + ".tmp.mp4"; os.replace(out, tmp)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", out], check=True)
    os.remove(tmp); os.remove(wav); print("ok", out, f"{t0:.1f}s")

if __name__ == "__main__":
    main()
