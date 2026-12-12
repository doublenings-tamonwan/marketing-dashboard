"""ปกคลิปแว่น — photo dump บนกระดาษครีม · ข้อความอยู่ในโซน 3:4 กลางจอ (y 240–1680) ที่กริดโปรไฟล์ TikTok โชว์
ใช้: python3 make_glasses_cover.py <out.png> <spec.json>"""
import json, os, random, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
from make_glasses_v5 import base, polaroid, shadowed, paper, W, H, INK
from make_shirt_slides import font, PILL_BG, PILL_FG

def main():
    out, spec = sys.argv[1], json.load(open(sys.argv[2]))
    shots = spec["shots"] + ([spec["end"]] if "end" in spec else [])
    bases = [base(s) for s in shots]
    im = paper()
    random.seed(11)
    slots = [(275, 760), (805, 730), (270, 1250), (810, 1230), (300, 1640), (790, 1650)]
    for j, b in enumerate(bases[1:], 1):
        c = shadowed(polaroid(b, 380), random.uniform(-8, 8))
        x, y = slots[(j - 1) % len(slots)]
        im.alpha_composite(c, (int(x - c.width / 2), int(y - c.height / 2)))
    c = shadowed(polaroid(bases[0], 470), -3)        # รูปหลักกลางจอ
    im.alpha_composite(c, (int(540 - c.width / 2), int(1120 - c.height / 2)))
    d = ImageDraw.Draw(im)
    # หัวข้อ (ในโซน 3:4)
    d.text((W / 2, 330), "แว่นอันนี้", font=font("Prompt-SemiBold.ttf", 104), fill=INK, anchor="mm")
    f = font("Prompt-SemiBold.ttf", 78); t = "ไปมาแล้วกี่ที่?"
    tw = d.textlength(t, font=f); h = 120
    d.rounded_rectangle((W / 2 - tw / 2 - 50, 455 - h / 2, W / 2 + tw / 2 + 50, 455 + h / 2), radius=h / 2, fill=PILL_BG)
    d.text((W / 2, 455), t, font=f, fill=PILL_FG, anchor="mm")
    im.convert("RGB").save(out)
    # ตัวอย่างครอป 3:4 แบบกริดโปรไฟล์
    im.convert("RGB").crop((0, 240, W, 1680)).resize((540, 720)).save(out.replace(".png", "-grid.jpg"))
    print("ok", out)

if __name__ == "__main__":
    main()
