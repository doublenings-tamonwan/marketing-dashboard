"""Storyboard for EP.1 travel dump: one panel per shot (actual chosen frame, colour option 3, strangers blurred).
Labels drawn in the white margin under each picture. Output storyboard-1.jpg / storyboard-2.jpg + frames/slotNN.png (full res).
run: python3 -I storyboard.py   (from any dir)
"""
import importlib.util, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from shots import SHOTS, D, TM  # noqa: E402

W, H = 1080, 1920
FONTS = "/home/user/marketing-dashboard/office/assets/fonts/"
MY1 = os.path.join(os.path.dirname(HERE), "my1")


def grab(src, t, tonemap=True):
    vf = (TM + ",") if tonemap else ""
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{t:.3f}", "-i", D + src, "-frames:v", "1",
                          "-vf", vf + "format=rgb24", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    return Image.fromarray(np.frombuffer(raw, np.uint8).reshape(H, W, 3).copy())


def photo(src):
    im = ImageOps.exif_transpose(Image.open(D + src)).convert("RGB")  # 6048x8064 (3:4) upright
    w, h = im.size
    cw = int(h * 9 / 16)
    x0 = (w - cw) // 2
    return im.crop((x0, 0, x0 + cw, h)).resize((W, H), Image.LANCZOS)


def blur_box(im, box, radius=9, feather=14):
    """soft stranger blur (owner 25 Dec: half strength, natural look): gaussian r=9 inside a feathered ellipse"""
    x0, y0, x1, y1 = [int(v) for v in box]
    pad = feather * 2
    X0, Y0, X1, Y1 = max(0, x0 - pad), max(0, y0 - pad), min(W, x1 + pad), min(H, y1 + pad)
    reg = im.crop((X0, Y0, X1, Y1))
    bl = reg.filter(ImageFilter.GaussianBlur(radius))
    mask = Image.new("L", reg.size, 0)
    ImageDraw.Draw(mask).ellipse((x0 - X0 - feather // 2, y0 - Y0 - feather // 2, x1 - X0 + feather // 2, y1 - Y0 + feather // 2), fill=255)
    im.paste(bl, (X0, Y0), mask.filter(ImageFilter.GaussianBlur(feather)))
    return im


_sess = None


def crowd_blur(im, y0=560, y1=1060, radius=11, edge=130):
    """blur the seated crowd band; keep the walker(s) sharp using rembg human mask (dilated)"""
    global _sess
    from rembg import new_session, remove
    from scipy import ndimage
    if _sess is None:
        _sess = new_session("u2net")  # general saliency: picks the walker only (human_seg also grabbed seated people)
    m = np.asarray(remove(im, session=_sess, only_mask=True)).astype(np.float32) / 255
    lab, n = ndimage.label(m > 0.5)
    if n > 1:  # keep the biggest person (the walker) only
        sizes = ndimage.sum(np.ones_like(m), lab, range(1, n + 1))
        m = (lab == (np.argmax(sizes) + 1)).astype(np.float32)
    m = ndimage.binary_dilation(m > 0.5, iterations=3).astype(np.float32)
    m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(7))) / 255.0  # feathered walker edge
    band = np.zeros((H, 1), np.float32)
    yy = np.arange(H)
    band[:, 0] = np.clip(np.minimum(yy - (y0 - edge // 2), (y1 + edge // 2) - yy) / edge, 0, 1)
    band = band * band * (3 - 2 * band)  # smoothstep: wide feather, no visible strip
    a = band * (1 - m)
    bl = np.asarray(im.filter(ImageFilter.GaussianBlur(radius))).astype(np.float32)
    o = np.asarray(im).astype(np.float32)
    return Image.fromarray((o * (1 - a[..., None]) + bl * a[..., None]).astype(np.uint8))


def strip(im, s):
    x0, y0, x1, y1, ty = s
    band = im.crop((x0, y0, x1, y1))
    bh = int(band.height * W / band.width)
    band = band.resize((W, bh), Image.LANCZOS)
    bg = im.crop((0, 0, W, y0 + 1)).resize((W, H), Image.BILINEAR).filter(ImageFilter.GaussianBlur(40))
    bg = Image.blend(bg, Image.new("RGB", (W, H), (0, 0, 0)), 0.45)
    bg.paste(band, (0, ty - bh // 2))
    return bg


def card(t=1.0, dur=1.5):
    spec = importlib.util.spec_from_file_location("bd", os.path.join(MY1, "build-diary.py"))
    bd = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bd)
    bd.read_frames = lambda n, t0, c: [grab("IMG_7737.mov", t0)] * c  # same card, background from the new 7737 file
    return bd.card_frame(t, dur)


def render(sh):
    k = sh["kind"]
    if k == "photo":
        return photo(sh["src"]), "photo"
    if k == "card":
        return card(), "card"
    ts = sh.get("at") if k == "still" else sh.get("mid", (sh["io"][0] + sh["io"][1]) / 2)
    im = grab(sh["src"], ts, tonemap=not sh.get("notm"))
    for a, b, box in sh.get("blur", []):
        if a <= ts <= b:
            im = blur_box(im, box(ts) if callable(box) else box)
    if sh.get("crowd"):
        im = crowd_blur(im)
    if k == "strip":
        im = strip(im, sh["strip"])
    return im, f"{ts:.3f}"


def font(n, s):
    return ImageFont.truetype(FONTS + n, s)


PW, PH, LAB, GAP = 300, 533, 190, 16


def panel(sh, im, ts):
    p = Image.new("RGB", (PW, PH + LAB), "white")
    p.paste(im.resize((PW, PH), Image.LANCZOS), (0, 0))
    d = ImageDraw.Draw(p)
    a, b = sh["t"]
    d.rounded_rectangle((6, PH + 8, 58, PH + 46), radius=12, fill=(255, 79, 154))
    d.text((32, PH + 27), str(sh["slot"]), font=font("Kanit-Bold.ttf", 28), fill="white", anchor="mm")
    d.text((68, PH + 27), f"{a:.1f}–{b:.1f} s  ({b - a:.1f})", font=font("Kanit-SemiBold.ttf", 25), fill=(40, 30, 40), anchor="lm")
    kind = {"motion": "MOTION", "still": "STILL", "photo": "PHOTO", "card": "CARD", "strip": "MOTION (sign strip)"}[sh["kind"]]
    io = f"{sh['io'][0]}–{sh['io'][1]}" if "io" in sh else (f"@{sh['at']}" if "at" in sh else "")
    d.text((8, PH + 56), sh["name"], font=font("Kanit-Medium.ttf", 21), fill=(40, 30, 40))
    d.text((8, PH + 84), f"{kind} · {sh['src'].replace('.mov', '').replace('.jpeg', '').replace('VID_25691225084751267.mp4', 'VID (owner edit)').replace('IMG_', '')} {io}", font=font("Kanit-Regular.ttf", 18),
           fill=(120, 110, 118))
    txt = sh["text"]
    y = PH + 110
    if txt and txt != "-":
        for line in txt.split(" / ")[:3]:
            d.text((8, y), line, font=font("Kanit-Medium.ttf", 19), fill=(214, 40, 120))
            y += 25
    return p


def sheet(panels, out, title):
    cols = 6
    rows = (len(panels) + cols - 1) // cols
    top = 64
    img = Image.new("RGB", (cols * PW + (cols + 1) * GAP, top + rows * (PH + LAB + GAP) + GAP), "white")
    d = ImageDraw.Draw(img)
    d.text((GAP, 32), title, font=font("Kanit-SemiBold.ttf", 34), fill=(40, 30, 40), anchor="lm")
    for i, p in enumerate(panels):
        x = GAP + (i % cols) * (PW + GAP)
        y = top + (i // cols) * (PH + LAB + GAP)
        img.paste(p, (x, y))
        d.rectangle((x - 1, y - 1, x + PW, y + PH + LAB), outline=(225, 220, 225))
    img.save(out, quality=90)


def main():
    os.makedirs(os.path.join(HERE, "frames"), exist_ok=True)
    panels = []
    for sh in SHOTS:
        im, ts = render(sh)
        im.save(os.path.join(HERE, "frames", f"slot{sh['slot']:02d}.png"))
        panels.append(panel(sh, im, ts))
        print(sh["slot"], sh["name"], ts, flush=True)
    total = SHOTS[-1]["t"][1]
    sheet(panels[:12], os.path.join(HERE, "storyboard-1.jpg"), f"EP.1 travel dump · storyboard 1/2 · slots 1–12 · total {total:.1f} s")
    sheet(panels[12:], os.path.join(HERE, "storyboard-2.jpg"), "EP.1 travel dump · storyboard 2/2 · slots 13–19 · no music/SFX in file")


if __name__ == "__main__":
    main()
