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
    HOOK, CUT, END = 1.5, 0.6, 2.2
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                          "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    def emit(img): p.stdin.write(img.convert("RGB").tobytes())
    # ช็อต 1 + ฮุก: ซูมออกจากแว่น
    k = int(HOOK * FPS)
    for i in range(k):
        t = i / k; z = 1.6 - 0.6 * min(1, t * 1.6)
        im = frame(bases[0], z)
        text(im, (W/2, 300), "แว่นอันเดียว", 100); text(im, (W/2, 425), spec.get("hook2", "ใส่มาแล้วกี่ลุค?"), 88)
        if t > 0.55: pill(im, H - 560, f"{U} 1 · {shots[0]['label']}")
        emit(im)
    # ช็อตถัดไป: ตัดเร็ว ซูมกระแทก + แฟลชขาว
    for j in range(1, n):
        k = int(CUT * FPS)
        for i in range(k):
            t = i / k; z = 1.14 - 0.14 * min(1, t * 3)
            im = frame(bases[j], z)
            pill(im, H - 560, f"{U} {j+1} · {shots[j]['label']}")
            text(im, (W/2, 330), str(j + 1), 190)
            if i < 2: im.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, 150 - i * 70)))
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
