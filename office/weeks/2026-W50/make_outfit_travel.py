"""คลิปปักตะกร้าแบบ "รูปเที่ยวล้วน" — ซูมจากรูปทริปจริงเข้าไปที่ของแต่ละชิ้น (เสื้อ/กระเป๋า) แล้วถอยออก · ไม่มีพื้นหลังสตูดิโอ
ใช้: python3 make_outfit_travel.py <out.mp4> <spec.json>
spec: {"shots":[{"img":..,"cx":..,"cy":..,"z0":..,"z1":..,"dur":..,"t":"ข้อความ","t2":"บรรทัดเล็ก"}]}
cx,cy = จุดที่ซูม (พิกัดรูปต้นฉบับ) · z0→z1 = ซูมเริ่ม→จบ"""
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageOps
sys.path.insert(0, os.path.dirname(__file__))
from make_product_minimal import photo_text, sparkle, W, H, FPS

def main():
    out, spec = sys.argv[1], json.load(open(sys.argv[2]))
    cache = {}
    pr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                           "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out],
                          stdin=subprocess.PIPE)
    cues, t0 = [], 0.0
    for n, s in enumerate(spec["shots"]):
        if s["img"] not in cache:
            im = ImageOps.exif_transpose(Image.open(s["img"])).convert("RGB")
            sc = max(W / im.width, H / im.height)
            cache[s["img"]] = (im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS), sc)
        im, sc = cache[s["img"]]
        cx, cy = s["cx"] * sc, s["cy"] * sc
        k = int(s["dur"] * FPS)
        if n: cues.append(f"whoosh@{t0 - 0.12:.2f}")
        for i in range(k):
            t = i / k; e = 1 - (1 - t) ** 2
            z = s["z0"] + (s["z1"] - s["z0"]) * e
            # ยิ่งซูมออกยิ่งกลับเข้ากลางภาพ
            f = max(0.0, min(1.0, (s["z0"] - z) / max(1e-6, s["z0"] - 1))) if s["z0"] > s["z1"] else 0.0
            fx = cx + (im.width / 2 - cx) * f; fy = cy + (im.height / 2 - cy) * f
            if "cx1" in s: fx = (s["cx"] + (s["cx1"] - s["cx"]) * e) * sc   # แพนซ้าย-ขวา (รูปแนวนอน)
            cw, ch = W / z, H / z
            x0 = min(max(fx - cw / 2, 0), im.width - cw); y0 = min(max(fy - ch / 2, 0), im.height - ch)
            fr = im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.LANCZOS).convert("RGBA")
            if t > 0.12:
                ty = s.get("ty", 360)
                photo_text(fr, ty, s["t"], 88)
                if s.get("t2") and t > 0.3: photo_text(fr, ty + 110, s["t2"], 56)
                d = ImageDraw.Draw(fr); sparkle(d, 140, ty - 30, 20, (255, 255, 255)); sparkle(d, 950, ty + 40, 16, (255, 255, 255))
            pr.stdin.write(fr.convert("RGB").tobytes())
        t0 += k / FPS
    pr.stdin.close(); pr.wait()
    cues = ["sparkle@0.15"] + cues + [f"pop@{t0 - 2.0:.2f}"]
    here = os.path.dirname(os.path.abspath(__file__)); wav = out + ".sfx.wav"
    subprocess.run([sys.executable, "-I", os.path.join(here, "..", "..", "editor", "sfx.py"), "--duration", f"{t0 + 0.2:.2f}",
                    "--out", wav, "--cues", ",".join(cues)], check=True)
    tmp = out + ".tmp.mp4"; os.replace(out, tmp)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", out], check=True)
    os.remove(tmp); os.remove(wav); print("ok", out, f"{t0:.1f}s")

if __name__ == "__main__":
    main()
