"""คลิป "พามารีวิว" จากรูปนิ่ง + การ์ดข้อมูล (ข้อความผ่าน fact-checker แล้วเท่านั้น)
ใช้: python3 make_travel_cards.py <out.mp4> <spec.json>
spec.segments[]: {"type":"hook"|"card"|"callout"|"end", "img", "cx","cy","z0","z1","cx1"(แพน), "dur",
                  "t","t2" (hook/end) · "title","lines" (card) · "top","items" (callout)}"""
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(__file__))
from make_product_minimal import photo_text, W, H, FPS, INK
from make_outfit_callout import fill, view, callout
from make_shirt_slides import font, PILL_BG, PILL_FG

def card(fr, title, lines, a, y=230):
    if a <= 0: return
    f = font("Itim-Regular.ttf", 54); ft = font("Prompt-SemiBold.ttf", 46)
    d0 = ImageDraw.Draw(fr)
    w = max(d0.textlength(l, font=f) for l in lines) + 90; h = 70 * len(lines) + 70
    x0 = (W - w) / 2
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    al = int(255 * a)
    d.rounded_rectangle((x0 + 4, y + 50 + 10, x0 + w + 4, y + 50 + h + 10), 36, fill=(0, 0, 0, int(60 * a)))
    lay = lay.filter(ImageFilter.GaussianBlur(10)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((x0, y + 50, x0 + w, y + 50 + h), 36, fill=(255, 253, 248, int(238 * a)))
    tw = d.textlength(title, font=ft)
    d.rounded_rectangle((W / 2 - tw / 2 - 34, y + 50 - 38, W / 2 + tw / 2 + 34, y + 50 + 38), 38, fill=PILL_BG + (al,))
    d.text((W / 2, y + 50), title, font=ft, fill=PILL_FG + (al,), anchor="mm")
    for i, l in enumerate(lines):
        d.text((W / 2, y + 50 + 70 + i * 70), l, font=f, fill=INK + (al,), anchor="mm")
    fr.alpha_composite(lay)

def main():
    out, spec = sys.argv[1], json.load(open(sys.argv[2]))
    pr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                           "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out],
                          stdin=subprocess.PIPE)
    cues, t = ["sparkle@0.1"], 0.0
    cache = {}
    for n, s in enumerate(spec["segments"]):
        if s["img"] not in cache: cache[s["img"]] = fill(s["img"])
        im, sc = cache[s["img"]]
        k = int(s["dur"] * FPS)
        if n: cues.append(f"whoosh@{t - 0.1:.2f}")
        if s["type"] == "callout":
            for j in range(len(s["items"])): cues.append(f"pop@{t + 0.5 + j * 0.55:.2f}")
        if s["type"] == "end": cues.append(f"sparkle@{t + 0.2:.2f}")
        for i in range(k):
            e = i / k; ee = 1 - (1 - e) ** 2
            z = s.get("z0", 1.0) + (s.get("z1", 1.0) - s.get("z0", 1.0)) * ee
            cx = s.get("cx", im.width / sc / 2); cx = cx + (s.get("cx1", cx) - cx) * ee
            cy = s.get("cy", im.height / sc / 2)
            fr = view(im, cx * sc, cy * sc, z)
            if s["type"] in ("hook", "end"):
                photo_text(fr, 330, s["t"], 100 if s["type"] == "hook" else 88)
                if e > 0.2 and s.get("t2"): photo_text(fr, 455, s["t2"], 64)
            elif s["type"] == "card":
                card(fr, s["title"], s["lines"], min(1, e * 5))
            elif s["type"] == "callout":
                if s.get("top"):
                    for li, l in enumerate(s["top"]): photo_text(fr, 300 + li * 90, l, 60)
                ts = i / FPS
                for j, it in enumerate(s["items"]):
                    a = (ts - 0.5 - j * 0.55) / 0.45
                    if a > 0: callout(fr, it, min(1, a))
            if i < 2 and n: fr.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, 100 - i * 45)))
            pr.stdin.write(fr.convert("RGB").tobytes())
        t += k / FPS
    pr.stdin.close(); pr.wait()
    here = os.path.dirname(os.path.abspath(__file__)); wav = out + ".sfx.wav"
    subprocess.run([sys.executable, "-I", os.path.join(here, "..", "..", "editor", "sfx.py"), "--duration", f"{t + 0.2:.2f}",
                    "--out", wav, "--cues", ",".join(cues)], check=True)
    tmp = out + ".tmp.mp4"; os.replace(out, tmp)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", out], check=True)
    os.remove(tmp); os.remove(wav); print("ok", out, f"{t:.1f}s")

if __name__ == "__main__":
    main()
