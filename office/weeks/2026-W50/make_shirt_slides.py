"""สไลด์รูป 'เซฟไว้ก่อน! เสื้อตัวเดียว เที่ยวได้ 4 ที่' (ปักตะกร้าเสื้อปาดไหล่)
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
        (fit(P("9d445c14-image.jpg")), "ที่ 1 · สถานีรถไฟ"),
        (fit(P("001e574b-image.jpg")), "ที่ 2 · คาเฟ่แผ่นเสียง"),
        (fit(P("5c631b12-image.jpg")), "ที่ 3 · มุมกระจกคาเฟ่"),
        # ครอปป้ายรูปดาราด้านบนออก
        (fit(P("dc9c0fce-image.jpg"), (532, 1250, 1532, 2583)), "ที่ 4 · หน้าร้านชิล ๆ"),
    ]
    for i, (im, label) in enumerate(slides, 1):
        im = im.convert("RGBA")
        if i == 1:
            pill(im, 170, "เซฟไว้ก่อน!", 54)
            shadow_text(im, (W/2, 300), "เสื้อตัวเดียว", font("Prompt-SemiBold.ttf", 104))
            shadow_text(im, (W/2, 425), "เที่ยวได้ 4 ที่", font("Prompt-SemiBold.ttf", 104))
            shadow_text(im, (W/2, 535), "ปัดดูลุคถัดไป →", font("Prompt-Medium.ttf", 42))
        pill(im, H - 150, label)
        if i == 4:
            shadow_text(im, (W/2, H - 260), "พิกัดเสื้ออยู่ในตะกร้า", font("Prompt-SemiBold.ttf", 64))
        im.convert("RGB").save(os.path.join(out, f"slide{i}.jpg"), quality=93)
    print("ok", out)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
