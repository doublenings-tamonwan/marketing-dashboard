"""Owner-edit EP.1: soft (~50%, feathered) blur on strangers' faces → blurred.mp4 (video only, crf 12)
- 0.0–4.1   waiting hall: crowd band blur, owner kept sharp (u2net saliency mask) — same method the owner approved
- 4.1–7.93  corridor: people walking toward camera → soft blur on every person (u2net_human_seg mask, feathered)
- 19.1–23.17 food court: shop staff / customers → same person blur
Everything else untouched (owner's cut, colour, transitions).
"""
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageFilter
from rembg import new_session, remove
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "td1"))
import storyboard as SB  # noqa: E402  (crowd_blur: approved soft version)

W, H, FPS = 1080, 1920, 30
_hs = None


def people_blur(im, radius=11, feather=9):
    global _hs
    if _hs is None:
        _hs = new_session("u2net_human_seg")
    m = np.asarray(remove(im, session=_hs, only_mask=True)) > 100
    if not m.any():
        return im
    m = ndimage.binary_dilation(m, iterations=10)
    a = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(feather))).astype(np.float32)[..., None] / 255
    o = np.asarray(im).astype(np.float32)
    bl = np.asarray(im.filter(ImageFilter.GaussianBlur(radius))).astype(np.float32)
    return Image.fromarray((o * (1 - a) + bl * a).astype(np.uint8))


def lerp_keys(keys, t):
    for (t0, *a), (t1, *b) in zip(keys, keys[1:]):
        if t0 <= t <= t1:
            u = (t - t0) / (t1 - t0)
            return [p + (q - p) * u for p, q in zip(a, b)]
    return list(keys[0][1:] if t < keys[0][0] else keys[-1][1:])


# (t, y_centre, x0, x1) — head height of walkers (corridor) / staff + customers (food court)
CORRIDOR = [(4.1, 1200, 330, 720), (4.8, 1235, 350, 740), (5.3, 1300, 350, 760), (5.8, 1385, 340, 780),
            (6.3, 1480, 330, 820), (6.8, 1560, 340, 860), (7.3, 1610, 330, 920), (7.93, 1660, 300, 960)]
FOOD = [(19.1, 1185, 0, 1080), (23.17, 1185, 0, 1080)]


def band_blur(im, yc, x0, x1, half=95, edge=70, radius=10):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    ay = np.clip((half + edge / 2 - np.abs(yy - yc)) / edge, 0, 1)
    ax = np.clip(np.minimum(xx - (x0 - edge / 2), (x1 + edge / 2) - xx) / edge, 0, 1)
    a = ay * ax
    a = (a * a * (3 - 2 * a))[..., None]
    o = np.asarray(im).astype(np.float32)
    bl = np.asarray(im.filter(ImageFilter.GaussianBlur(radius))).astype(np.float32)
    return Image.fromarray((o * (1 - a) + bl * a).astype(np.uint8))


def main():
    src = os.path.join(HERE, "up.mp4")
    dec = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-i", src, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                           stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "12", "-preset", "medium", "-pix_fmt", "yuv420p",
                            "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                            os.path.join(HERE, "blurred.mp4")], stdin=subprocess.PIPE)
    n = 0
    while True:
        b = dec.stdout.read(W * H * 3)
        if len(b) < W * H * 3:
            break
        t = n / FPS
        im = Image.frombytes("RGB", (W, H), b)
        if t < 4.1:
            im = SB.crowd_blur(im, y0=640, y1=1080)
        elif t < 7.93:
            im = band_blur(im, *lerp_keys(CORRIDOR, t), half=110)
            im = band_blur(im, 1420, 60, 260, half=70)  # seated man, left wall
        elif 19.1 <= t < 23.17:
            im = band_blur(im, *lerp_keys(FOOD, t), half=85)
        enc.stdin.write(im.tobytes())
        n += 1
        if n % 60 == 0:
            print("frame", n, flush=True)
    enc.stdin.close()
    enc.wait()
    print("frames", n)


if __name__ == "__main__":
    main()
