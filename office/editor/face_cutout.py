"""ไดคัทหน้าเจ้าของช่องจากรูปถ่าย → PNG พื้นโปร่ง (หัว + ผม + คอนิด ๆ) ใช้แทนตัวการ์ตูนในคลิปออฟฟิศการ์ตูน

ตัวอย่าง:
    python3 office/editor/face_cutout.py --photo selfie.jpg --out me-smile.png [--check check.png]
    # ทำหลายสีหน้าได้: me-smile.png, me-talk.png (อ้าปากพูด), me-wow.png (ตกใจ) ...

รูปที่ดี: หน้าตรงหรือเอียงนิด ๆ เห็นผมทั้งหัว พื้นหลังเรียบ แสงสว่าง (ถ่ายครึ่งตัว/เซลฟีได้)
ถ้าตัดหัวไม่พอดี: --head 1.2 (ยาวลงมามากขึ้น เห็นคอมากขึ้น) หรือ --head 0.9 (สั้นลง) ค่าเริ่มต้น 1.05
หรือกำหนดกรอบเองเป็นสัดส่วนของรูป: --box 0.2,0.05,0.8,0.6  (ซ้าย,บน,ขวา,ล่าง)
- ใช้ rembg (โมเดล u2net_human_seg ทำงานในเครื่อง ไม่ส่งรูปไปที่ไหน)
- ห้ามใช้รูปคนอื่นโดยไม่ได้รับอนุญาต และห้ามสร้างภาพ AI ของบุคคลจริง (กติกาช่องข้อ 4)
"""
import argparse

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps


def load(path):
    if path.lower().endswith((".heic", ".heif")):
        import pillow_heif
        pillow_heif.register_heif_opener()
    return ImageOps.exif_transpose(Image.open(path)).convert("RGB")


def despill(im):
    """ลบสีฉากหลังที่ติดขอบผม (เช่น ฉากชมพู/ม่วง) + ขอบให้คมขึ้น 1px"""
    a = im.getchannel("A")
    band = (np.array(a) > 0) & (np.array(a.filter(ImageFilter.MinFilter(13))) < 200)
    px = np.array(im).astype(float)
    r, g, b = px[..., 0], px[..., 1], px[..., 2]
    m = np.clip(np.minimum(r, b) - g, 0, None)          # ชมพู/ม่วงเกิน
    strong = m > 22                                        # ฉากชมพูที่โผล่ระหว่างช่องผม (ปากไม่โดน)
    r2, b2 = r - m, b - m
    b2 = np.minimum(b2, (r2 + g) / 2 + 6)                  # ฟ้า/ม่วงเกิน
    use = band | strong
    px[..., 0] = np.where(use, r2, r)
    px[..., 2] = np.where(use, b2, b)
    out = Image.fromarray(px.astype(np.uint8), "RGBA")
    out.putalpha(a.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.6)))
    return out


def cutout(photo, head=1.05, box=None, model="u2net_human_seg"):
    from rembg import new_session, remove
    im = load(photo)
    if max(im.size) > 1600:
        im.thumbnail((1600, 1600), Image.LANCZOS)
    if box:
        l, t, r, b = box
        W, H = im.size
        im = im.crop((int(l * W), int(t * H), int(r * W), int(b * H)))
    out = remove(im, session=new_session(model), post_process_mask=True)
    a = np.array(out.getchannel("A")) > 128
    rows = np.where(a.any(1))[0]
    if not len(rows):
        raise SystemExit("หาคนในรูปไม่เจอ ลองรูปที่พื้นหลังเรียบกว่านี้")
    y0, y1 = rows[0], rows[-1]
    if not box:
        # ความกว้างหัว = ความกว้างมากสุดช่วงบนของตัว (ก่อนถึงไหล่)
        top = a[y0:y0 + max(10, int((y1 - y0) * 0.30))]
        widths = top.sum(1)
        hw = int(np.percentile(widths, 90))
        cols = np.where(top.any(0))[0]
        cx = int(np.average(np.arange(a.shape[1]), weights=a[y0:y0 + len(top)].sum(0) + 1e-6))
        y_end = min(y1, y0 + int(hw * head))
        x_l, x_r = max(0, cx - int(hw * 0.75)), min(a.shape[1], cx + int(hw * 0.75))
        out = out.crop((x_l, y0, x_r, y_end + 1))
        del cols
    else:
        bb = out.getbbox()
        out = out.crop(bb)
    out = despill(out)
    # ลบเสื้อสีขาว/สายคล้องที่ติดมาช่วงล่าง (ไหล่) — ผมและผิวไม่ถูกลบ
    px = np.array(out).astype(int)
    hgt = px.shape[0]
    mx, mn = px[..., :3].max(2), px[..., :3].min(2)
    shirt = (mn > 185) & (mx - mn < 28)
    shirt[: int(hgt * 0.62)] = False
    px[..., 3][shirt] = 0
    out = Image.fromarray(px.astype(np.uint8), "RGBA")
    # ตัดมุมล่าง (ไหล่/เสื้อ) ออกด้วยวงรีนุ่ม ๆ ให้เหลือทรงหัว + ผม
    W_, H_ = out.size
    ell = Image.new("L", (W_ * 2, H_ * 2), 0)
    ImageDraw.Draw(ell).ellipse((W_ * 2 * 0.02, -H_ * 2 * 0.1, W_ * 2 * 0.98, H_ * 2 * 1.08), fill=255)
    ell = ell.resize((W_, H_), Image.LANCZOS).filter(ImageFilter.GaussianBlur(max(1, W_ // 60)))
    out.putalpha(Image.fromarray((np.array(out.getchannel("A")).astype(float) * np.array(ell) / 255).astype(np.uint8)))
    # ให้คอด้านล่างจางลงนิด ๆ (ซ้อนบนปกเสื้อการ์ตูนแล้วเนียน)
    alpha = np.array(out.getchannel("A")).astype(float)
    n = max(1, int(out.height * 0.03))
    alpha[-n:] *= np.linspace(1, 0.0, n)[:, None]
    out.putalpha(Image.fromarray(alpha.astype(np.uint8)))
    return out.crop(out.getbbox())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--photo", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--head", type=float, default=1.05, help="ความสูงที่ตัด เป็นกี่เท่าของความกว้างหัว")
    ap.add_argument("--box", help="กรอบเอง l,t,r,b เป็นสัดส่วน 0-1")
    ap.add_argument("--check", help="บันทึกภาพเช็ก (หัวบนพื้นชมพูอ่อน)")
    a = ap.parse_args()
    box = [float(v) for v in a.box.split(",")] if a.box else None
    head = cutout(a.photo, a.head, box)
    head.save(a.out)
    if a.check:
        bg = Image.new("RGBA", (head.width + 80, head.height + 80), (255, 230, 240, 255))
        ImageDraw.Draw(bg).rectangle((0, 0, bg.width - 1, bg.height - 1), outline=(200, 160, 180), width=3)
        bg.alpha_composite(head, (40, 40))
        bg.convert("RGB").save(a.check)
    print(f"เสร็จ: {a.out} ({head.width}x{head.height})")


if __name__ == "__main__":
    main()
