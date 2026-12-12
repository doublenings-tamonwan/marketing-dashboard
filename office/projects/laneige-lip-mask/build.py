"""สูตรตัดต่อคลิปปักตะกร้า LANEIGE Lip Sleeping Mask EX (Berry)

ใช้:
    python3 office/projects/laneige-lip-mask/build.py --src <clip.mov> --work <โฟลเดอร์งาน>

ขั้นตอน: ตัด 8 ช่วงตาม subs.json (src_start/src_end) -> 1080x1920 30fps ไม่มีเสียง
-> concat -> แสงฟุ้ง 0.2 + โทนอุ่น (glow.sh) -> วิ้งเบา (sparkles.py ค่าเริ่มต้น)
-> เพลงแต่งเอง mood cute + ป๊อปตอนซับเปลี่ยน + วิ้งเบา 2 จุด (sfx.py) -> burn_subs.py (clean)
-> หน้าปกจากเฟรม ~6.8 วิ
ไฟล์ผลลัพธ์: <work>/laneige-preview.mp4, <work>/laneige-cover.jpg (ไม่ commit ไฟล์วิดีโอ)
"""
import argparse
import json
import os
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
ED = os.path.join(HERE, "..", "..", "editor")
VF = "hflip,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,format=yuv420p,setsar=1"
COVER_T = 6.8
# ต้นฉบับถ่ายกล้องหน้าแบบกระจก (ตัวหนังสือ LANEIGE กลับด้าน) -> hflip ทั้งคลิปและหน้าปก


def run(cmd):
    print("+", " ".join(cmd))
    subprocess.run(cmd, check=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--work", required=True)
    a = ap.parse_args()
    os.makedirs(a.work, exist_ok=True)
    tmp = os.path.join(a.work, "work")
    os.makedirs(tmp, exist_ok=True)
    subs = json.load(open(os.path.join(HERE, "subs.json"), encoding="utf-8"))

    # 1) ตัดทีละช็อต (ความยาวช็อต = end-start ของซับ เพื่อให้เวลาตรงกัน)
    shots = []
    for i, s in enumerate(subs):
        dur = s["end"] - s["start"]
        out = os.path.join(tmp, f"shot{i + 1:02d}.mp4")
        run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", f"{s['src_start']}", "-i", a.src,
             "-t", f"{dur}", "-vf", VF, "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "17",
             "-r", "30", out])
        shots.append(out)
    lst = os.path.join(tmp, "list.txt")
    with open(lst, "w") as f:
        f.writelines(f"file '{p}'\n" for p in shots)
    base = os.path.join(tmp, "base.mp4")
    run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", base])
    total = subs[-1]["end"]

    # 2) เอฟเฟกต์: แสงฟุ้ง -> วิ้ง (ก่อนซับเสมอ)
    glow = os.path.join(tmp, "base-glow.mp4")
    run(["bash", os.path.join(ED, "glow.sh"), base, glow, "0.2"])
    changes = [s["start"] for s in subs[1:]]
    bursts = ",".join(f"{t:.2f}" for t in changes)
    fx = os.path.join(tmp, "base-fx.mp4")
    run(["python3", os.path.join(ED, "sparkles.py"), "--video", glow, "--out", fx, "--bursts", bursts])

    # 3) เสียง: เพลงน่ารัก + ป๊อปตอนซับเปลี่ยน, วิ้งเบา ๆ แค่ตอนโชว์สินค้ากับปิดท้าย
    music = os.path.join(tmp, "music.wav")
    run(["python3", os.path.join(ED, "make_music.py"), "--mood", "cute", "--duration", f"{total}",
         "--out", music, "--pops", bursts])
    sfx = os.path.join(tmp, "sfx.wav")
    run(["python3", os.path.join(ED, "sfx.py"), "--duration", f"{total}",
         "--cues", f"sparkle@{subs[2]['start']:.2f},sparkle@{subs[7]['start']:.2f}", "--out", sfx])
    mix = os.path.join(tmp, "mix.wav")
    run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", music, "-i", sfx, "-filter_complex",
         "[1:a]volume=0.35[s];[0:a][s]amix=inputs=2:duration=first:normalize=0,volume=0.8,alimiter=limit=0.7:level=0[a]",
         "-map", "[a]", "-ar", "48000", mix])

    # 4) ซับ (burn_subs.py เท่านั้น สไตล์ clean)
    subs_burn = os.path.join(tmp, "subs-burn.json")
    json.dump([{k: v for k, v in s.items() if k not in ("src_start", "src_end")} for s in subs],
              open(subs_burn, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    out = os.path.join(a.work, "laneige-preview.mp4")
    run(["python3", os.path.join(ED, "burn_subs.py"), "--video", fx, "--subs", subs_burn,
         "--out", out, "--audio", mix])

    # 5) หน้าปก
    frame = os.path.join(tmp, "cover-frame.png")
    run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", f"{COVER_T}", "-i", a.src, "-frames:v", "1", "-vf", "hflip", frame])
    cover_png = os.path.join(tmp, "laneige-cover.png")
    run(["python3", os.path.join(ED, "make_cover.py"), "--photo", frame, "--out", cover_png,
         "--title", "Berry Lip Night", "--pill", "ทาก่อนนอน ตื่นมาปากนุ่ม"])
    from PIL import Image
    Image.open(cover_png).convert("RGB").save(os.path.join(a.work, "laneige-cover.jpg"), quality=92)


if __name__ == "__main__":
    main()
