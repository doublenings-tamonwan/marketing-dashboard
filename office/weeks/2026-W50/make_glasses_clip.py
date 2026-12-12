"""คลิปปักตะกร้า: "ทุกทริป มีสิ่งนี้ติดไปด้วยเสมอ" (แว่นตาแมว) — โพลารอยด์บนพื้นเบลอ + เฉลยท้ายคลิป
ใช้: python3 make_glasses_clip.py <out_dir> <รูป1> <รูป2> ... --reveal <รูปเต็ม> x0,y0,x1,y1
ป้ายแต่ละรูปกำหนดใน LABELS (ตามลำดับรูป) · รูปเจ้าของช่องไม่ commit"""
import os, sys, math
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps
sys.path.insert(0, os.path.dirname(__file__))
from make_shirt_slides import clear_skin, font, PILL_BG, PILL_FG

W, H = 1080, 1920
LABELS = ["ทริปทะเล", "ทริปเกาหลี", "ทริปเกาหลี", "คาเฟ่หัวหิน", "ทะเลไทย"]
TILTS = [-3, 2.5, -2, 3, -2.5]

def shadow_text(img, xy, text, f, fill="white"):
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((xy[0], xy[1] + 5), text, font=f, fill=(0, 0, 0, 160), anchor="mm")
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9)))
    ImageDraw.Draw(img).text(xy, text, font=f, fill=fill, anchor="mm", stroke_width=2, stroke_fill=(40, 20, 30))

def pill(img, cy, text, size=48):
    d = ImageDraw.Draw(img); f = font("Prompt-Medium.ttf", size)
    tw = d.textlength(text, font=f); h = size * 1.7; pw = tw + size * 1.4
    d.rounded_rectangle((W/2 - pw/2, cy - h/2, W/2 + pw/2, cy + h/2), radius=h/2, fill=PILL_BG)
    d.text((W/2, cy), text, font=f, fill=PILL_FG, anchor="mm")

def polaroid_frame(photo, tilt, pw=860):
    ph = int(photo.height * pw / photo.width)
    p = photo.resize((pw, ph), Image.LANCZOS)
    m = 34
    card = Image.new("RGBA", (pw + 2*m, ph + m + 120), (255, 253, 248, 255))
    card.paste(p, (m, m))
    sh = Image.new("RGBA", (card.width + 80, card.height + 80), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle((40, 50, card.width + 40, card.height + 50), fill=(0, 0, 0, 110))
    sh = sh.filter(ImageFilter.GaussianBlur(18))
    sh.alpha_composite(card, (40, 40))
    return sh.rotate(tilt, resample=Image.BICUBIC, expand=True)

def slide(photo, label, tilt, top=None, bottom=None):
    photo = clear_skin(ImageOps.exif_transpose(photo))
    bg = ImageOps.fit(photo, (W, H)).filter(ImageFilter.GaussianBlur(40)).convert("RGBA")
    bg.alpha_composite(Image.new("RGBA", (W, H), (255, 240, 245, 70)))
    card = polaroid_frame(photo, tilt)
    mh = 1240 if top else 1330
    if card.height > mh:
        s = mh / card.height; card = card.resize((int(card.width*s), mh), Image.LANCZOS)
    cy = 1080 if top else 1000
    bg.alpha_composite(card, (W//2 - card.width//2, cy - card.height//2))
    if label and not top:  # ป้ายไว้ด้านบน ไม่โดนแคปชัน/ปุ่มตะกร้าทับ
        pill(bg, 240, label)
    if top:
        for i, (t, s) in enumerate(top):
            shadow_text(bg, (W/2, 230 + i * 115), t, font("Prompt-SemiBold.ttf", s))
    if bottom:  # เขียนบนแถบขาวใต้รูปโพลารอยด์
        ImageDraw.Draw(bg).text((W/2, cy + card.height//2 - 95), bottom, font=font("Prompt-SemiBold.ttf", 62), fill=PILL_FG, anchor="mm")
    return bg.convert("RGB")

def main():
    args = sys.argv[1:]; out = args.pop(0)
    i = args.index("--reveal"); photos = args[:i]; rev, box = args[i+1], args[i+2]
    os.makedirs(out, exist_ok=True)
    for n, p in enumerate(photos):
        top = [("ทุกทริป", 96), ("มีสิ่งนี้ติดไปด้วยเสมอ", 74)] if n == 0 else None
        slide(Image.open(p), LABELS[n], TILTS[n], top=top).save(f"{out}/s{n+1}.jpg", quality=93)
    x0, y0, x1, y1 = map(int, box.split(","))
    r = ImageOps.exif_transpose(Image.open(rev)).crop((x0, y0, x1, y1))
    slide(r, None, 0, top=[("ใช่แล้ว... แว่นอันนี้", 84)], bottom="ไปมาแล้ว 2 ประเทศ").save(f"{out}/s{len(photos)+1}.jpg", quality=93)
    print("ok", len(photos) + 1)

if __name__ == "__main__":
    main()
