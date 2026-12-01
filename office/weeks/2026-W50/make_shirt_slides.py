"""สไลด์รูป 'เซฟไว้ก่อน! เสื้อตัวเดียว ถ่ายรอดทุกมุม' (ปักตะกร้าเสื้อปาดไหล่)
ใช้: python3 make_shirt_slides.py <โฟลเดอร์รูป> <โฟลเดอร์ผลลัพธ์>
รูปของเจ้าของช่องไม่ commit — เก็บไว้นอก repo"""
import os, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

FONTS = os.path.join(os.path.dirname(__file__), "..", "..", "assets", "fonts")
PILL_BG, PILL_FG = (255, 214, 231), (122, 14, 59)
W, H = 1080, 1440

def font(n, s): return ImageFont.truetype(os.path.join(FONTS, n), s, layout_engine=ImageFont.Layout.RAQM)

def fit(img, box=None):
    img = ImageOps.exif_transpose(img).convert("RGB")
    if box: img = img.crop(box)
    return ImageOps.fit(img, (W, H), Image.LANCZOS)

def clear_skin(img, glow=0.22, bright=1.09, smooth=0.28):
    """ฟิลเตอร์หน้าใสแบบช่อง: แสงฟุ้ง (เหมือน glow.sh 0.2) + สว่างขึ้นนิด + ผิวเนียนเบา ๆ + โทนอุ่น
    ไม่ปรับสีเสื้อเกินจริง (สีสินค้าต้องตรงกับของจริง)"""
    from PIL import ImageChops, ImageEnhance
    img = img.convert("RGB")
    soft = img.filter(ImageFilter.GaussianBlur(3))
    img = Image.blend(img, soft, smooth)
    lut = [int(255 * (max(0, i/255 - 0.55) / 0.45) ** 1.0 * 1.0) if i > 140 else int(i * 0.45) for i in range(256)]
    hi = img.point(lut * 3).filter(ImageFilter.GaussianBlur(28))
    img = Image.blend(img, ImageChops.screen(img, hi), glow)
    img = ImageEnhance.Brightness(img).enhance(bright)
    r, g, b = img.split()
    r = r.point(lambda v: min(255, int(v * 1.015))); b = b.point(lambda v: int(v * 0.99))
    return ImageEnhance.Color(Image.merge("RGB", (r, g, b))).enhance(1.04)

def shadow_text(img, xy, text, f, fill="white"):
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((xy[0], xy[1] + 5), text, font=f, fill=(0, 0, 0, 150), anchor="mm")
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    d = ImageDraw.Draw(img)
    d.text(xy, text, font=f, fill=fill, anchor="mm", stroke_width=2, stroke_fill=(40, 20, 30))

def pill(img, cy, text, size=50):
    d = ImageDraw.Draw(img); f = font("Prompt-Medium.ttf", size)
    tw = d.textlength(text, font=f); h = size * 1.7; pw = tw + size * 1.4
    d.rounded_rectangle((W/2 - pw/2, cy - h/2, W/2 + pw/2, cy + h/2), radius=h/2, fill=PILL_BG)
    d.text((W/2, cy), text, font=f, fill=PILL_FG, anchor="mm")

def main(src, out):
    os.makedirs(out, exist_ok=True)
    P = lambda n: Image.open(os.path.join(src, n))
    slides = [
        (fit(P("9d445c14-image.jpg")), "มุม 1 · สถานีรถไฟหัวหิน"),
        (fit(P("001e574b-image.jpg")), "มุม 2 · ผนังแผ่นเสียง"),
        (fit(P("5c631b12-image.jpg")), "มุม 3 · กระจกในร้าน"),
        (fit(P("749226f1-image.jpg")), "มุม 4 · หน้าร้าน"),
    ]
    for i, (im, label) in enumerate(slides, 1):
        im = clear_skin(im).convert("RGBA")
        if i == 1:
            pill(im, 170, "เซฟไว้ก่อน!", 54)
            shadow_text(im, (W/2, 300), "เสื้อตัวเดียว", font("Prompt-SemiBold.ttf", 104))
            shadow_text(im, (W/2, 425), "ถ่ายรอดทุกมุม", font("Prompt-SemiBold.ttf", 104))
            shadow_text(im, (W/2, 535), "ปัดดูลุคถัดไป →", font("Prompt-Medium.ttf", 42))
        pill(im, H - 150, label)
        if i > 1:
            shadow_text(im, (W/2, H - 255), "S'MORE Cafe หัวหิน", font("Prompt-Medium.ttf", 46))
        im.convert("RGB").save(os.path.join(out, f"slide{i}.jpg"), quality=93)
    print("ok", out)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
