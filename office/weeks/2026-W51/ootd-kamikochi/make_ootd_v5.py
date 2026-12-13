"""ลุคคามิโคจิ OOTD v5 — ตาม /edit-tips + /sfx-guide
เปิดรัว 0.2 วิ/ภาพ (จบที่ภาพฮุก) → ซูมกระแทก + พาดหัว (sparkle) → ป้ายชี้ทีละชิ้น (pop) → ซูมกระแทกรายละเอียด
→ ภาพสวย 2 ช็อต (whoosh ครั้งเดียว) → ปิดคำถามให้คะแนน (chime = Score) · ไม่มีเพลง ไม่ใส่ฟิลเตอร์"""
import sys, os, glob, subprocess
sys.path.insert(0, '/home/user/marketing-dashboard/office/weeks/2026-W50')
from make_outfit_callout import fill, view, callout
from make_product_minimal import photo_text, W, H, FPS
from PIL import Image
FULL = sys.argv[2]; out = sys.argv[1]
g = lambda n: fill(sorted(glob.glob(f'{FULL}/*IMG_{n}.jpeg'))[0])
pr = subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
     "-c:v","libx264","-preset","medium","-crf","16","-pix_fmt","yuv420p","-movflags","+faststart",out],stdin=subprocess.PIPE)
emit = lambda f: pr.stdin.write(f.convert("RGB").tobytes())
t = 0.0; cues = []
def C(im): return (im.width/2, im.height/2)
# 1 เปิดรัว 5 ภาพ × 0.2 วิ
for n in ['8566', '8510', '8362', '8556', '8492']:
    im, _ = g(n)
    for i in range(int(0.2*FPS)): emit(view(im, *C(im), 1.04))
    t += 0.2
# 2 ภาพฮุก 8508: ซูมกระแทก + พาดหัว
hero, sc = g('8508'); hc = C(hero); cues.append(f"hit@{t:.2f}"); cues.append(f"sparkle@{t+0.15:.2f}")
k = int(1.3*FPS)
for i in range(k):
    e = min(1, i/(0.15*FPS)); z = 1.25 - 0.25*(1-(1-e)**3)
    f = view(hero, *hc, z); photo_text(f, 330, "ลุคเที่ยวญี่ปุ่น", 100)
    if i > 0.3*FPS: photo_text(f, 455, "วันฝนตกแต่ยังสดใส", 62)
    emit(f)
t += k/FPS
# 3 ป้ายชี้ 4 ชิ้น
items = [{"x":630,"y":935,"label":"หมวกแก๊ปสีขาว","lx":520,"ly":800},
         {"x":540,"y":1170,"label":"เสื้อคลุมลายทวีด","lx":460,"ly":1010},
         {"x":540,"y":1310,"label":"กระเป๋า + น้องหมี","lx":470,"ly":1200},
         {"x":670,"y":1500,"label":"ยีนส์ทรงกระบอก","lx":500,"ly":1400}]
per = 0.5; k = int((per*len(items)+0.5)*FPS)
for i in range(k):
    ts = i/FPS; f = view(hero, *hc, 1.0 + 0.015*ts)
    for j, it in enumerate(items):
        a = (ts - j*per)/0.4
        if a > 0: callout(f, it, min(1, a))
    emit(f)
cues += [f"pop@{t + j*per:.2f}" for j in range(len(items))]; t += k/FPS
# 4 ซูมกระแทกรายละเอียด: กระเป๋า+น้องหมี (แตก 1 ภาพเป็นช็อตใหม่)
bx, by = 580/sc*sc, 1330  # พิกัดบนจอ → ภาพ (ภาพเต็มความสูง จอ = ครอปกลาง)
ox = (hero.width - W)/2
k = int(0.9*FPS); cues.append(f"pop@{t:.2f}")
for i in range(k):
    e = min(1, i/(0.15*FPS)); z = 2.6 - 0.5*(1-(1-e)**3)
    f = view(hero, ox + 580, 1320, z); emit(f)
t += k/FPS
# 5 ภาพสวย 2 ช็อต (whoosh ครั้งเดียว)
cues.append(f"whoosh@{t-0.08:.2f}")
for n, z, cy, dur, txt in [('8510', 1.0, None, 1.0, None), ('8566', 1.0, None, 1.2, "คามิโคจิ · ญี่ปุ่น")]:
    im, s2 = g(n); k = int(dur*FPS)
    for i in range(k):
        e = i/k; f = view(im, im.width/2, im.height/2, 1.06 - 0.06*e)
        if txt: photo_text(f, 360, txt, 80)
        emit(f)
    t += dur
# 6 ปิด: ภาพยิ้มสวยสุด + คำถามให้คะแนน
im, _ = g('8362'); cues.append(f"chime@{t+0.1:.2f}")
k = int(2.3*FPS)
for i in range(k):
    e = i/k; f = view(im, im.width/2, im.height*0.48, 1.0 + 0.05*e)
    photo_text(f, 300, "ลุคนี้ให้กี่คะแนน?", 92)
    if e > 0.2: photo_text(f, 420, "เมนต์ 1–10 มาเลย", 60)
    emit(f)
t += k/FPS
pr.stdin.close(); pr.wait()
wav = out + ".sfx.wav"
subprocess.run([sys.executable, "/home/user/marketing-dashboard/office/editor/sfx.py", "--duration", f"{t+0.2:.2f}", "--out", wav, "--cues", ",".join(cues)], check=True)
tmp = out + ".tmp.mp4"; os.replace(out, tmp)
subprocess.run(["ffmpeg","-v","error","-y","-i",tmp,"-i",wav,"-map","0:v","-map","1:a","-c:v","copy","-c:a","aac","-b:a","192k","-shortest",out], check=True)
os.remove(tmp); os.remove(wav); print("ok", f"{t:.1f}s", cues)
