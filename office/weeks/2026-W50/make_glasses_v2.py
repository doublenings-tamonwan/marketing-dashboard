"""คลิปแว่น v2 — "แว่นอันเดียว ใส่มาแล้วกี่ลุค?" ตัดเร็วตามจังหวะ แว่นอยู่ตำแหน่งเดิมทุกช็อต (match cut)
ใช้: python3 make_glasses_v2.py <out.mp4> <spec.json>
spec: {"shots":[{"img":path,"gx":..,"gy":..,"gw":..,"label":"..."}], "end":{"img":..,"gx":..,"gy":..,"gw":..}}
gx,gy = กลางแว่นในรูปต้นฉบับ (หลังหมุนตาม EXIF) · gw = ความกว้างแว่น (px)"""
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageOps
sys.path.insert(0, os.path.dirname(__file__))
from make_shirt_slides import clear_skin, font, PILL_BG, PILL_FG

W, H, FPS = 1080, 1920, 30
AX, AY = 540, 820          # ตำแหน่งแว่นบนจอ (คงที่ทุกช็อต)
G = 170                    # ความกว้างแว่นบนจอ

def base(s):
    im = clear_skin(ImageOps.exif_transpose(Image.open(s["img"])))
    sc = max(G / s["gw"], W / im.width, H / im.height) * 1.02
    big = im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS)
    return big, s["gx"] * sc, s["gy"] * sc

def frame(b, z):
    big, gx, gy = b
    w, h = big.size
    cw, ch = W / z, H / z                    # กรอบที่ตัดจาก big ก่อนขยาย z เท่า
    x0 = gx - AX / z; y0 = gy - AY / z
    x0 = min(max(x0, 0), w - cw); y0 = min(max(y0, 0), h - ch)
    return big.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.BILINEAR).convert("RGBA")

def tile(b, tw, th, k=1.7):
    big, gx, gy = b
    cw, ch = tw * k, th * k
    x0 = min(max(gx - cw / 2, 0), big.width - cw); y0 = min(max(gy - ch * 0.42, 0), big.height - ch)
    return big.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((tw, th), Image.LANCZOS).convert("RGBA")

def grid_layout(n):
    """ช่องโลโก้/ชื่อ 1 ช่อง + รูป n ช่อง เรียง 2 คอลัมน์"""
    cols, gap, top = 2, 14, 150
    rows = (n + 1 + cols - 1) // cols
    tw = (W - gap * 3) // 2; th = (H - top - 180 - gap * (rows - 1)) // rows
    return [(gap + (i % 2) * (tw + gap), top + (i // 2) * (th + gap), tw, th) for i in range(n + 1)]

def text(img, xy, t, size, w="SemiBold"):
    f = font(f"Prompt-{w}.ttf", size)
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((xy[0], xy[1] + 6), t, font=f, fill=(0, 0, 0, 170), anchor="mm")
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    ImageDraw.Draw(img).text(xy, t, font=f, fill="white", anchor="mm", stroke_width=3, stroke_fill=(40, 20, 30))

def pill(img, cy, t, size=52):
    d = ImageDraw.Draw(img); f = font("Prompt-SemiBold.ttf", size)
    tw = d.textlength(t, font=f); h = size * 1.7; pw = tw + size * 1.4
    d.rounded_rectangle((W/2 - pw/2, cy - h/2, W/2 + pw/2, cy + h/2), radius=h/2, fill=PILL_BG)
    d.text((W/2, cy), t, font=f, fill=PILL_FG, anchor="mm")

def main():
    out, spec = sys.argv[1], json.load(open(sys.argv[2]))
    shots = spec["shots"]; n = len(shots); U = spec.get("unit", "ลุค")
    bases = [base(s) for s in shots]; endb = base(spec["end"])
    HOOK, CUT, END = 1.5, 0.55, 2.2
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                          "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    def emit(img): p.stdin.write(img.convert("RGB").tobytes())
    # เปิด: รวมทุกที่บนจอเดียว (ช่องเด้งเข้าทีละช่อง) → พุ่งเข้าช่องแรก แล้วแตกเป็นทีละที่
    L = grid_layout(n)
    tiles = [tile(bases[j], L[j + 1][2], L[j + 1][3]) for j in range(n)]
    bg = Image.new("RGBA", (W, H), (255, 236, 244, 255))
    def grid(upto):
        g = bg.copy()
        x, y, tw, th = L[0]
        ImageDraw.Draw(g).rounded_rectangle((x, y, x + tw, y + th), 28, fill=PILL_BG)
        d = ImageDraw.Draw(g)
        d.text((x + tw/2, y + th/2 - 70), "แว่นอันเดียว", font=font("Prompt-SemiBold.ttf", 62), fill=PILL_FG, anchor="mm")
        d.text((x + tw/2, y + th/2 + 10), spec.get("hook2", "พาไปมาแล้ว"), font=font("Prompt-SemiBold.ttf", 50), fill=PILL_FG, anchor="mm")
        d.text((x + tw/2, y + th/2 + 80), "กี่ที่?", font=font("Prompt-SemiBold.ttf", 62), fill=PILL_FG, anchor="mm")
        for j in range(n):
            s = max(0.0, min(1.0, upto - j))
            if s <= 0: continue
            x, y, tw, th = L[j + 1]
            sc = 0.6 + 0.4 * (1 - (1 - s) ** 3) + (0.06 * (1 - s) * s * 4)
            tl = tiles[j].resize((max(1, int(tw * sc)), max(1, int(th * sc))))
            m = Image.new("L", tl.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, tl.width, tl.height), 24, fill=255)
            g.paste(tl, (int(x + (tw - tl.width) / 2), int(y + (th - tl.height) / 2)), m)
        return g
    k = int(1.8 * FPS)
    for i in range(k):
        emit(grid(i / FPS / 0.1))          # ช่องละ 0.1 วิ แล้วค้าง
    G0 = grid(99); x, y, tw, th = L[1]; full = frame(bases[0], 1.0)
    k = int(0.45 * FPS)
    for i in range(k):
        t = (i + 1) / k; e = t * t
        s = 1 + (max(W / tw, H / th) - 1) * e
        cx, cy = x + tw / 2, y + th / 2
        nw, nh = int(W * s), int(H * s)
        z = G0.resize((nw, nh), Image.BILINEAR)
        ox, oy = int(cx * s - W / 2 - (cx - W / 2) * e * 0), int(cy * s - H / 2)
        ox = int(cx * s - W / 2); im = bg.copy(); im.paste(z, (-ox, -oy))
        if t > 0.75: im = Image.blend(im, full, (t - 0.75) / 0.25)
        emit(im)
    # ทีละที่: ตัดเร็ว ซูมกระแทก + แฟลชขาว
    for j in range(0, n):
        k = int(CUT * FPS)
        for i in range(k):
            t = i / k; z = 1.14 - 0.14 * min(1, t * 3)
            im = frame(bases[j], z)
            pill(im, H - 560, f"{U} {j+1} · {shots[j]['label']}")
            text(im, (W/2, 330), str(j + 1), 190)
            if i < 2 and j > 0: im.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, 150 - i * 70)))
            emit(im)
    # จบ: ซูมเข้าแว่น + สรุป + ชวนเมนต์
    k = int(END * FPS)
    for i in range(k):
        t = i / k; z = 1.0 + 0.9 * min(1, t * 1.4)
        im = frame(endb, z)
        if i < 2: im.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, 150 - i * 70)))
        text(im, (W/2, 330), f"{n} {U} 2 ประเทศ", 104)
        if t > 0.35: text(im, (W/2, 1320), "ทริปหน้าพาไปไหนดี?", 76)
        if t > 0.55: pill(im, 1460, "เมนต์บอกหน่อย 👇".replace(" 👇", ""), 56)
        emit(im)
    p.stdin.close(); p.wait(); print("ok", out)

if __name__ == "__main__":
    main()
