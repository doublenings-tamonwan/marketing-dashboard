"""EP.1 travel dump: render base-td.mp4 (no text from burn_subs yet, no audio).
Shot list = shots.py minus slot 4 (owner removed it 25 Dec) → 18 shots, 16.5 s, cuts on a 0.5 s grid.
Colour: every source in drive/ is SDR bt709 (Apple-converted) → no tonemap anywhere (tonemap only for real HDR);
VID_* = owner's own edit, untouched. No colour filters.
Strangers blurred (1619 crowd band with rembg walker mask, fixed/moving boxes elsewhere). Friends unblurred.
English title (PIL) over 0–1.5; Thai text later with burn_subs.py (subs.json).
"""
import importlib.util
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import shots as S  # noqa: E402
import storyboard as SB  # noqa: E402  (photo / blur_box / crowd_blur / strip / card helpers)

W, H, FPS = 1080, 1920, 30
FONTS = "/home/user/marketing-dashboard/office/assets/fonts/"

HDR_TRC = ("arib-std-b67", "smpte2084")


def is_hdr(src):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=color_transfer",
                          "-of", "csv=p=0", S.D + src], capture_output=True, text=True).stdout.strip()
    return out in HDR_TRC


def frames(src, t0, n, notm=False):
    vf = "fps=30,"
    if not notm and is_hdr(src):
        vf = S.TM + "," + vf
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{t0:.3f}", "-i", S.D + src, "-frames:v", str(n),
                          "-vf", vf + "format=rgb24", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    fr = [Image.fromarray(f.copy()) for f in np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)]
    while len(fr) < n:
        fr.append(fr[-1])
    return fr


def zoom(im, z, cx=540, cy=960):
    if z <= 1.0001:
        return im
    w, h = W / z, H / z
    l = min(max(cx - w / 2, 0), W - w)
    t = min(max(cy - h / 2, 0), H - h)
    return im.resize((W, H), Image.BICUBIC, box=(l, t, l + w, t + h))


# ---------- English title (PIL) ----------
def F(n, s):
    return ImageFont.truetype(FONTS + n, s)


def title_layer():
    """BANGKOK → MALAYSIA (Fraunces Bold; arrow from Playfair, Fraunces has no →) + by sleeper train (Playfair Italic)"""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    x0, y = 72, 258
    fb, fa = F("Fraunces-Bold.ttf", 62), F("PlayfairDisplay-Italic.ttf", 62)
    x = x0
    for txt, f in (("BANGKOK ", fb), ("→", fa), (" MALAYSIA", fb)):
        d.text((x, y), txt, font=f, fill=(255, 255, 255, 255), anchor="ls")
        x += d.textlength(txt, font=f)
    assert x < W * 0.85 - 10, f"title too wide: {x}"
    d.text((x0 + 2, y + 62), "by sleeper train", font=F("PlayfairDisplay-Italic.ttf", 48), fill=(255, 255, 255, 255), anchor="ls")
    return lay


def soft_text(im, lay, a):
    """white text + soft dark shadow/glow (reads on bright walls) · a = opacity 0..1"""
    if a <= 0:
        return im
    al = lay.split()[3]
    base = np.asarray(im).astype(np.float32)
    sh = np.asarray(al.filter(ImageFilter.GaussianBlur(9))).astype(np.float32) / 255 * 0.62
    gl = np.asarray(al.filter(ImageFilter.GaussianBlur(26))).astype(np.float32) / 255 * 0.45
    dark = (1 - (1 - sh) * (1 - gl)) * a
    base *= (1 - dark[..., None])
    t = np.asarray(al).astype(np.float32)[..., None] / 255 * a
    base = base * (1 - t) + 255 * t
    return Image.fromarray(np.clip(base, 0, 255).astype(np.uint8))


def fade_black(im, t, dur, fi, fo):
    a = 1.0
    if fi:
        a = min(a, (t + 1 / FPS) / fi)
    if fo:
        a = min(a, (dur - t) / fo)
    a = max(0.0, min(1.0, a))
    return im if a >= 1 else Image.blend(Image.new("RGB", (W, H)), im, a)


def shot_frames(sh, n):
    k = sh["kind"]
    if k == "card":
        bg = frames("IMG_7737.mov", 4.0, 1)[0]
        spec = importlib.util.spec_from_file_location("bd", os.path.join(SB.MY1, "build-diary.py"))
        bd = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(bd)
        bd.read_frames = lambda nn, t0, c: [bg] * c   # same route card, background from the new 7737 file
        dur = n / FPS
        return [fade_black(bd.card_frame(i / FPS, dur), i / FPS, dur, 0.2, 0.2) for i in range(n)]
    if k == "photo":
        base = SB.photo(sh["src"])
        return [zoom(base, 1.0 + 0.04 * i / n) for i in range(n)]
    if k == "still":
        base = frames(sh["src"], sh["at"], 1)[0]
        ts_list = [sh["at"]] * n
        seq = [base] * n
    else:
        t0, t1 = sh["io"]
        seq = frames(sh["src"], t0, n, notm=sh.get("notm", False))
        ts_list = [t0 + i / FPS for i in range(n)]
    out = []
    for i, (im, ts) in enumerate(zip(seq, ts_list)):
        im = im.copy()
        for a, b, box in sh.get("blur", []):
            if a <= ts <= b:
                im = SB.blur_box(im, box(ts) if callable(box) else box)
        if sh.get("crowd"):
            im = SB.crowd_blur(im)
        if k == "strip":
            im = SB.strip(im, sh["strip"])
        if k == "still":
            im = zoom(im, 1.0 + 0.04 * i / n)
        out.append(im)
    return out


def timeline():
    shots, t = [], 0.0
    for sh in S.SHOTS:
        if sh["slot"] == 4:   # removed by the owner (walk-to-lens)
            continue
        d = sh["t"][1] - sh["t"][0]
        shots.append(dict(sh, start=round(t, 3), dur=d))
        t += d
    return shots, t


def main():
    shots, total = timeline()
    title = title_layer()
    enc = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "12", "-preset", "medium",
                            "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                            os.path.join(HERE, "base-td.mp4")], stdin=subprocess.PIPE)
    lines = []
    for j, sh in enumerate(shots, 1):
        n = int(round(sh["dur"] * FPS))
        for i, im in enumerate(shot_frames(sh, n)):
            T = sh["start"] + i / FPS
            if T < 1.5:  # title over the 3 catwalk shots: in 0.12 s, out 1.32–1.5
                a = min(1.0, (T + 1 / FPS) / 0.12, (1.5 - T) / 0.18)
                im = soft_text(im, title, a)
            enc.stdin.write(im.tobytes())
        lines.append(f"{j:2d}  {sh['start']:5.1f}–{sh['start'] + sh['dur']:5.1f}  {sh['kind']:6s}  {sh['name']}")
        print(lines[-1], flush=True)
    enc.stdin.close()
    enc.wait()
    open(os.path.join(HERE, "timeline-td.txt"), "w").write("\n".join(lines) + f"\ntotal {total:.1f}\n")
    print("total", total)


if __name__ == "__main__":
    main()
