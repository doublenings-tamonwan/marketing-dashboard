"""ปกคลิปแว่น v3 — มินิมอล ข้อความน้อย (เจ้าของช่องเลือก 1 ธ.ค.)
รูปสวยสุด 1 รูปเต็มจอ · ตัวเอียง Playfair แบบนิตยสาร + ภาษาไทยบรรทัดเล็ก · ไม่มีวงกลม/ลูกศร/กรอบ · สีจริง
ใช้: python3 make_glasses_cover3.py <out.png> <img> <gx> <gy> <scale> [ay]"""
import os, sys
from PIL import Image, ImageDraw, ImageFilter, ImageOps
sys.path.insert(0, os.path.dirname(__file__))
from make_glasses_cover2 import crop_to, grid_preview, W, H
from make_shirt_slides import font

def soft(im, xy, t, f, fill=(255, 255, 255), a=110):
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((xy[0], xy[1] + 3), t, font=f, fill=(0, 0, 0, a), anchor="mm")
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    ImageDraw.Draw(im).text(xy, t, font=f, fill=fill, anchor="mm")

def main():
    out, src, gx, gy, sc = sys.argv[1:6]; ay = float(sys.argv[6]) if len(sys.argv) > 6 else 1100
    im, _ = crop_to(ImageOps.exif_transpose(Image.open(src)).convert("RGB"), float(gx), float(gy), float(sc), 540, ay)
    f1 = font("PlayfairDisplay-Italic.ttf", 118)
    soft(im, (W / 2, 420), "one pair,", f1)
    soft(im, (W / 2, 545), "six places", f1)
    soft(im, (W / 2, 660), "แว่นอันนี้ ไปมาแล้วกี่ที่?", font("Prompt-Medium.ttf", 46))
    im.convert("RGB").save(out); grid_preview(im, out.replace(".png", "-grid.jpg")); print("ok", out)

if __name__ == "__main__":
    main()
