"""คลิปแว่น v5 — photo dump สแครปบุ๊ก → แตกทีละที่ (match cut) → ซูมเข้าแว่น · สีจริง ไม่ใส่ฟิลเตอร์
ใช้: python3 make_glasses_v5.py <out.mp4> <spec.json>  (ดู clip-glasses/edit-blueprint.md)"""
import json, math, os, random, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageOps
sys.path.insert(0, os.path.dirname(__file__))
from make_shirt_slides import font, PILL_FG

W, H, FPS = 1080, 1920, 30
AX, AY, G = 540, 820, 170
PAPER = (246, 241, 234)
INK = (60, 40, 45)

def base(s):
    im = ImageOps.exif_transpose(Image.open(s["img"])).convert("RGB")
    sc = max(G / s["gw"], W / im.width, H / im.height) * 1.02
    big = im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS)
    return big, s["gx"] * sc, s["gy"] * sc

def frame(b, z):
    big, gx, gy = b
    cw, ch = W / z, H / z
    x0 = min(max(gx - AX / z, 0), big.width - cw); y0 = min(max(gy - AY / z, 0), big.height - ch)
    return big.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.BILINEAR).convert("RGBA")

def polaroid(b, w=400):
    h = int(w * 4 / 3)
    big, gx, gy = b
    cw, ch = w * 2.2, h * 2.2
    x0 = min(max(gx - cw / 2, 0), big.width - cw); y0 = min(max(gy - ch * 0.4, 0), big.height - ch)
    ph = big.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((w, h), Image.LANCZOS)
    m = 16
    card = Image.new("RGBA", (w + 2 * m, h + m + 54), (255, 255, 255, 255))
    card.paste(ph, (m, m))
    return card

def shadowed(card, ang):
    pad = 40
    c = Image.new("RGBA", (card.width + pad * 2, card.height + pad * 2), (0, 0, 0, 0))
    sh = Image.new("RGBA", c.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle((pad + 6, pad + 12, pad + card.width + 6, pad + card.height + 12), fill=(0, 0, 0, 70))
    c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)))
    c.alpha_composite(card, (pad, pad))
    return c.rotate(ang, resample=Image.BICUBIC, expand=True)

def paper():
    random.seed(3)
    p = Image.new("RGB", (W, H), PAPER)
    n = Image.effect_noise((W // 4, H // 4), 18).resize((W, H)).convert("L")
    p = Image.composite(Image.new("RGB", (W, H), (236, 229, 220)), p, n.point(lambda v: int(max(0, v - 128) * 0.6)))
    return p.convert("RGBA")

def label(im, num, place):
    d = ImageDraw.Draw(im)
    x, y = 70, H - 600
    f1 = font("PlayfairDisplay-Italic.ttf", 120); f2 = font("Prompt-SemiBold.ttf", 56)
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
    ds.text((x, y + 5), num, font=f1, fill=(0, 0, 0, 170)); ds.text((x + 4, y + 150), place, font=f2, fill=(0, 0, 0, 170))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    d = ImageDraw.Draw(im)
    d.text((x, y), num, font=f1, fill="white")
    d.text((x + 4, y + 145), place, font=f2, fill="white", stroke_width=2, stroke_fill=(40, 20, 30))

def centered(im, y, t, f, fill="white", shadow=True):
    if shadow:
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).text((W / 2, y + 5), t, font=f, fill=(0, 0, 0, 150), anchor="mm")
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9)))
    ImageDraw.Draw(im).text((W / 2, y), t, font=f, fill=fill, anchor="mm")

def main():
    out, spec = sys.argv[1], json.load(open(sys.argv[2]))
    shots = spec["shots"]; n = len(shots)
    bases = [base(s) for s in shots]
    endb = base(spec["end"]) if "end" in spec else None
    total = n + (1 if endb else 0)
    PRE = spec.get("pre", 3)            # การ์ดที่อยู่บนจอตั้งแต่เฟรมแรก
    cues = []
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "16",
                          "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    emit = lambda im: p.stdin.write(im.convert("RGB").tobytes())
    pap = paper()
    # ตำแหน่งการ์ด (กระจายทั่วจอใต้หัวข้อ) — ใบแรกอยู่กลางบนสุดของกอง
    random.seed(7)
    slots = [(260, 800), (820, 760), (280, 1300), (800, 1260), (540, 1640), (230, 1720), (850, 1700)][:n]
    order = list(range(1, n)) + [0]            # ใบแรกวางท้ายสุด = อยู่บนสุด
    slots_by = {0: (540, 1120)}
    for k, j in enumerate(range(1, n)): slots_by[j] = slots[k]
    angs = {j: random.uniform(-9, 9) for j in range(n)}; angs[0] = -3
    cards = {j: shadowed(polaroid(bases[j]), angs[j]) for j in range(n)}
    def collage(upto, title=True):
        im = pap.copy()
        if title:
            d = ImageDraw.Draw(im)
            d.text((W / 2, 190), spec.get("title1", "แว่นอันนี้"), font=font("Prompt-SemiBold.ttf", 92), fill=INK, anchor="mm")
            d.text((W / 2, 305), spec.get("title2", "ไปมาแล้วกี่ที่?"), font=font("Prompt-SemiBold.ttf", 84), fill=PILL_FG, anchor="mm")
        for k, j in enumerate(order):
            s = max(0.0, min(1.0, upto - k))
            if s <= 0: continue
            sc = 1.25 - 0.25 * (1 - (1 - s) ** 3)
            c = cards[j].resize((int(cards[j].width * sc), int(cards[j].height * sc)), Image.BILINEAR)
            if s < 1: c.putalpha(c.getchannel("A").point(lambda a: int(a * min(1, s * 2))))
            cx, cy = slots_by[j]
            im.alpha_composite(c, (int(cx - c.width / 2), int(cy - c.height / 2)))
        return im
    k = int(spec.get("collage", 1.2) * FPS)
    for j in range(PRE, n): cues.append(f"pop@{(j - PRE) * 0.1 + 0.02:.2f}")
    for i in range(k):
        emit(collage(PRE + i / FPS / 0.1))
    cues.append(f"whoosh@{k / FPS - 0.1:.2f}")
    tnow = k / FPS
    # แตก: ใบอื่นปลิวออก ใบแรกขยายเต็มจอ
    full0 = frame(bases[0], 1.0)
    k = int(0.4 * FPS)
    for i in range(k):
        t = (i + 1) / k; e = t * t
        im = pap.copy()
        for j in order[:-1]:
            cx, cy = slots_by[j]
            dx, dy = cx - 540, cy - 1120
            L = math.hypot(dx, dy) or 1
            ox, oy = cx + dx / L * 1600 * e, cy + dy / L * 1600 * e
            c = cards[j]
            im.alpha_composite(c, (int(ox - c.width / 2), int(oy - c.height / 2)))
        c0 = polaroid(bases[0])
        s = 1 + (H / c0.height * 1.05 - 1) * e
        c = shadowed(c0, -3 * (1 - e)).resize((int(cards[0].width * s), int(cards[0].height * s)), Image.BILINEAR)
        im.alpha_composite(c, (int(540 - c.width / 2), int(1120 - (1120 - 960) * e - c.height / 2)))
        if t > 0.88: im = full0.copy()
        emit(im)
    tnow += k / FPS
    # ทีละที่
    CUT = spec.get("cut", 0.55)
    for j in range(n):
        k = int(CUT * FPS)
        if j: cues.append(f"tick@{tnow:.2f}")
        tnow += k / FPS
        for i in range(k):
            t = i / k; z = 1.06 - 0.06 * min(1, t * 2.5)
            im = frame(bases[j], z)
            label(im, f"{j+1:02d}", shots[j]["label"])
            emit(im)
    # ปิด: ซูมเข้าแว่นช็อตสุดท้าย
    eb = endb or bases[-1]
    k = int(spec.get("end_dur", 1.3) * FPS)
    cues.append(f"sparkle@{tnow:.2f}")
    for i in range(k):
        t = i / k; z = 1.0 + 0.25 * t
        im = frame(eb, z)
        if i < 2: im.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, 120 - i * 55)))
        centered(im, 300, spec.get("end1", f"{total} ที่ 2 ประเทศ"), font("Prompt-SemiBold.ttf", 96))
        if t > 0.3: centered(im, 420, spec.get("end2", "ทริปหน้า ไปไหนดี?"), font("Prompt-Medium.ttf", 58))
        emit(im)
    tnow += k / FPS
    p.stdin.close(); p.wait()
    # เสียงประกอบ (sfx.py ทำเอง ไม่ติดลิขสิทธิ์) → รวมเข้าไฟล์
    here = os.path.dirname(os.path.abspath(__file__))
    sfx = os.path.join(here, "..", "..", "editor", "sfx.py")
    wav = out + ".sfx.wav"
    subprocess.run([sys.executable, "-I", sfx, "--duration", f"{tnow + 0.3:.2f}", "--out", wav, "--cues", ",".join(cues)], check=True)
    tmp = out + ".tmp.mp4"; os.replace(out, tmp)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", out], check=True)
    os.remove(tmp); os.remove(wav); print("ok", out, f"{tnow:.2f}s", cues)

if __name__ == "__main__":
    main()
