"""เติมสีปากให้ไม่ซีด (เฉพาะเจ้าของช่อง ตามที่สั่ง) — ทาสีชมพูกุหลาบอ่อน ๆ เฉพาะพิกเซลที่เป็นริมฝีปากในกรอบที่กำหนด
ไม่แตะฟัน (สว่าง+สีจาง) และขอบนุ่ม
ใช้: python3 office/editor/lip_tint.py <in> <out> x0,y0,x1,y1 [ความแรง 0-1 ค่าเริ่มต้น 0.45] [สี hex ค่าเริ่มต้น C8465F] [--poly "x,y x,y ...;x,y ..."]
--poly = รูปปากบน/ล่างที่วาดเอง (พิกัดเต็มภาพ คั่นปากแต่ละส่วนด้วย ;) แม่นกว่าการเดาจากสี"""
import sys
import numpy as np
from PIL import Image, ImageFilter, ImageOps

def main():
    args = sys.argv[1:]; poly = None
    if "--poly" in args:
        i = args.index("--poly"); poly = args[i + 1]; del args[i:i + 2]
    sys.argv = [sys.argv[0]] + args
    src, out, box = sys.argv[1:4]
    k = float(sys.argv[4]) if len(sys.argv) > 4 else 0.45
    col = sys.argv[5] if len(sys.argv) > 5 else "C8465F"
    x0, y0, x1, y1 = map(int, box.split(","))
    im = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
    a = np.asarray(im, dtype=np.float32)
    reg = a[y0:y1, x0:x1]
    r, g, b = reg[..., 0], reg[..., 1], reg[..., 2]
    mx, mn = reg.max(-1), reg.min(-1)
    sat = (mx - mn) / (mx + 1e-6)
    lip = (r > g + 18) & (r > b + 10) & (sat > 0.18) & (mx < 235)          # แดง/ชมพู ไม่ใช่ฟัน
    # วงรีจำกัดพื้นที่ปาก
    h, w = lip.shape; yy, xx = np.mgrid[0:h, 0:w]
    ell = ((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2 <= 1
    sel = lip & ell
    if poly:
        from PIL import ImageDraw
        pm = Image.new("L", (w, h), 0); dp = ImageDraw.Draw(pm)
        for part in poly.split(";"):
            pts = [tuple(map(float, q.split(","))) for q in part.split()]
            dp.polygon([(x - x0, y - y0) for x, y in pts], fill=255)
        teeth = (mx > 175) & (sat < 0.25)
        sel = (np.asarray(pm) > 0) & ~teeth
    m = Image.fromarray((sel * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(max(2, w / 80)))
    m = np.asarray(m, dtype=np.float32)[..., None] / 255 * k
    c = np.array([int(col[i:i + 2], 16) for i in (0, 2, 4)], dtype=np.float32)
    lum = reg.mean(-1, keepdims=True) / 255
    tinted = c * (0.55 + 0.75 * lum)                                         # คงแสงเงาเดิม
    reg[:] = reg * (1 - m) + np.clip(tinted, 0, 255) * m
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(out)
    print("ok", out, int(sel.sum()), "px")

if __name__ == "__main__":
    main()
