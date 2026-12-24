"""ใส่ซับภาษาไทยลงวิดีโอ โดยวาดตัวอักษรด้วย Pillow + raqm (วางวรรณยุกต์ไทยถูกต้อง)

ทำไมไม่ใช้ ffmpeg ass/subtitles: libass ในเครื่องนี้ทำวรรณยุกต์ที่ซ้อนบนสระบนหาย
(เช่น "เดี๋ยว" กลายเป็น "เดียว", "ที่" กลายเป็น "ที") จึงต้องวาดเป็นภาพแล้วซ้อนแทน

ตัวอย่าง:
    python3 office/editor/burn_subs.py --video in.mp4 --subs subs.json --out out.mp4 \
        [--audio music.wav | --mute] [--style clean|cute]

subs.json: [{"start": 0.0, "end": 2.0, "text": "บรรทัดแรก\nบรรทัดที่สอง"}, ...]
  ใส่ "rise": false / "fade_in": 0 / "fade_out": 0 = ไม่ลอย/ไม่จางเข้า-ออก (ทำซับ 2 จังหวะ: ประโยคก่อน แล้วคำสำคัญเด้งตาม)
  ใส่ "x": 70 = ชิดซ้ายที่ px นั้น (ไม่ใส่ = กึ่งกลาง) สำหรับแคปชันเล็กมุมซ้ายล่างแบบ travel recap
  ใส่ "y": 460 = วางซับที่ระดับนั้นเอง (เช่น หลบหน้าคน) · ใส่ "pos": "top" และ "size": 120 ได้ สำหรับหัวข้อตัวใหญ่ด้านบนจอ (ซ้อนพร้อมซับล่างได้)

สไตล์ประจำช่อง (--style clean, ค่าเริ่มต้น ตั้งแต่ 2026-11-08):
  Prompt Medium ตัวขาว เงาดำนุ่ม; ครอบคำสำคัญด้วย [วงเล็บเหลี่ยม] = แถบป้ายชมพู
  เช่น "เดินริมน้ำ…\n[ใจฟู]แบบงง ๆ" — ใช้ 1 คำต่อซับ
--style cute = แบบเดิม (Itim ขอบชมพูหนา) — ห้ามใส่อีโมจิทั้งสองแบบ
--style scrapbook (สไตล์ D, เพิ่ม 2026-11-23) = ซับ 2 ภาษาแบบภาพ ref 08:
  ไทย Kanit Bold ขาวขอบเข้ม คำใน [ ] สีชมพู #FF7DB5 + บรรทัดอังกฤษ (key "en") ตัวเล็ก คำใน { } สีฟ้า #5BC0DE
  เช่น {"start":0,"end":2,"text":"ซาชิมิชิ้น[หนา]","en":"fresh & {thick}","pos":"top"}
  "pos": "top" | "mid" (กลางจอ) | ไม่ใส่ = ล่าง · ใส่ "y" เองได้เหมือนเดิม
"""
import argparse
import json
import os
import re
import subprocess
import tempfile

from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONT_DIR = os.path.join(os.path.dirname(__file__), "..", "assets", "fonts")
W, H = 1080, 1920
SIDE = 70          # ระยะขอบซ้ายขวา
BOTTOM = 520       # ระยะจากขอบล่าง (เว้นที่ให้ปุ่มของ TikTok)
TOP = 260          # ระยะจากขอบบน สำหรับหัวข้อ (pos=top)
WHITE = (255, 255, 255, 255)
PINK = (255, 105, 180, 255)
SHADOW = (190, 40, 120, 170)
PILL_BG = (255, 214, 231, 255)    # #FFD6E7
PILL_FG = (122, 14, 59, 255)      # #7A0E3B


def render_clean(text, font_path, size, path):
    """ตัวขาวเงานุ่ม + คำใน [ ] เป็นแถบป้ายชมพู"""
    lines = [[(seg[1:-1], True) if seg.startswith("[") else (seg, False)
              for seg in re.split(r"(\[[^\]]+\])", ln) if seg]
             for ln in text.split("\n")]
    while True:
        font = ImageFont.truetype(font_path, size, layout_engine=ImageFont.Layout.RAQM)
        padx, pady = int(size * 0.32), int(size * 0.06)
        widths = [sum(font.getlength(t) + (2 * padx + 8 if pill else 0) for t, pill in ln)
                  for ln in lines]
        if max(widths) <= W - 2 * SIDE or size <= 44:
            break
        size -= 4
    asc, desc = font.getmetrics()
    lh = int((asc + desc) * 1.32)  # ระยะบรรทัดโปร่งขึ้น (เจ้าของช่องบอกว่า 1.12 เบียด)
    pad = 40
    tw = int(max(widths)) + 2 * pad
    th = lh * len(lines) + 2 * pad
    shadow = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    top = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    ds, dt = ImageDraw.Draw(shadow), ImageDraw.Draw(top)
    for li, (ln, lw) in enumerate(zip(lines, widths)):
        x = (tw - lw) / 2
        base = pad + li * lh + asc
        for t, pill in ln:
            w = font.getlength(t)
            if pill:
                x += 4
                dt.rounded_rectangle((x, base - asc + pady, x + w + 2 * padx, base + desc - pady),
                                     radius=(asc + desc) // 2, fill=PILL_BG)
                dt.text((x + padx, base), t, font=font, fill=PILL_FG, anchor="ls")
                x += w + 2 * padx + 4
            else:
                ds.text((x, base + 3), t, font=font, fill=(0, 0, 0, 215), anchor="ls",
                        stroke_width=max(2, size // 22), stroke_fill=(0, 0, 0, 215))
                dt.text((x, base), t, font=font, fill=WHITE, anchor="ls")
                x += w
    # เงานุ่มกว้าง + ขอบเข้มบาง ๆ → อ่านออกแม้บนพื้นขาว (ผนังตึก/เสื้อขาว)
    soft = shadow.filter(ImageFilter.GaussianBlur(size * 0.16))
    edge = shadow.filter(ImageFilter.GaussianBlur(1.6))
    out = Image.alpha_composite(Image.alpha_composite(Image.alpha_composite(soft, soft), edge), top)
    out.save(path)
    return tw, th


def render_cute(text, font_path, size, path):
    while True:
        font = ImageFont.truetype(font_path, size, layout_engine=ImageFont.Layout.RAQM)
        probe = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
        box = probe.multiline_textbbox((0, 0), text, font=font, stroke_width=8,
                                       align="center", spacing=12)
        if box[2] - box[0] <= W - 2 * SIDE or size <= 50:
            break
        size -= 4  # ย่อฟอนต์อัตโนมัติถ้าบรรทัดยาวเกินจอ
    pad = 30
    box = [int(round(v)) for v in box]
    tw, th = box[2] - box[0] + 2 * pad, box[3] - box[1] + 2 * pad + 8
    im = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    org = (tw // 2, pad - box[1])
    kw = dict(font=font, anchor="ma", align="center", spacing=12)
    d.multiline_text((org[0], org[1] + 6), text, fill=SHADOW, stroke_width=8,
                     stroke_fill=SHADOW, **kw)
    d.multiline_text(org, text, fill=WHITE, stroke_width=8, stroke_fill=PINK, **kw)
    im.save(path)
    return tw, th


SB_PINK = (255, 125, 181, 255)   # #FF7DB5 คำเด่นไทย
SB_BLUE = (91, 192, 222, 255)    # #5BC0DE คำเด่นอังกฤษ
SB_EDGE = (58, 32, 48, 255)      # #3A2030 ขอบเข้ม


def render_scrapbook(text, en, font_path, size, path):
    """สไตล์สแครปบุ๊ก (ภาพ 08): ไทยตัวหนาขาวขอบเข้ม คำใน [ ] สีชมพู
    + บรรทัดอังกฤษตัวเล็กขาวขอบเข้ม คำใน { } สีฟ้า (ไม่มีแถบป้าย)"""
    def parse(s, opener, closer):
        pat = re.escape(opener) + r"[^" + re.escape(closer) + r"]+" + re.escape(closer)
        return [[(seg[1:-1], True) if seg.startswith(opener) else (seg, False)
                 for seg in re.split("(" + pat + ")", ln) if seg] for ln in s.split("\n")]

    th_lines = parse(text, "[", "]") if text else []
    en_lines = parse(en, "{", "}") if en else []
    en_path = os.path.join(FONT_DIR, "Kanit-SemiBold.ttf")
    while True:
        fth = ImageFont.truetype(font_path, size, layout_engine=ImageFont.Layout.RAQM)
        fen = ImageFont.truetype(en_path, int(size * 0.62), layout_engine=ImageFont.Layout.RAQM)
        sw_th, sw_en = max(4, size // 10), max(3, size // 14)
        rows = [(ln, fth, sw_th, SB_PINK) for ln in th_lines] + [(ln, fen, sw_en, SB_BLUE) for ln in en_lines]
        widths = [sum(f.getlength(t) for t, _ in ln) + 2 * sw for ln, f, sw, _ in rows]
        if max(widths) <= W - 2 * SIDE or size <= 44:
            break
        size -= 4
    pad = 40
    heights = []
    for ln, f, sw, _ in rows:
        asc, desc = f.getmetrics()
        heights.append((asc, int((asc + desc) * (1.06 if f is fth else 1.12))))
    tw = int(max(widths)) + 2 * pad
    th = sum(h for _, h in heights) + 2 * pad
    shadow = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    top = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    ds, dt = ImageDraw.Draw(shadow), ImageDraw.Draw(top)
    y = pad
    for (ln, f, sw, hi), lw, (asc, lh) in zip(rows, widths, heights):
        x = (tw - lw) / 2 + sw
        base = y + asc
        for t, key in ln:
            ds.text((x, base + 5), t, font=f, fill=(0, 0, 0, 120), anchor="ls",
                    stroke_width=sw, stroke_fill=(0, 0, 0, 120))
            dt.text((x, base), t, font=f, fill=hi if key else WHITE, anchor="ls",
                    stroke_width=sw, stroke_fill=SB_EDGE)
            x += f.getlength(t)
        y += lh
    out = Image.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(6)), top)
    out.save(path)
    return tw, th


def _hex(h):
    h = h.strip().lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)


def main():
    global PILL_BG, PILL_FG
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", required=True)
    ap.add_argument("--subs", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--style", choices=["clean", "cute", "scrapbook"], default="clean")
    ap.add_argument("--bottom", type=int, default=BOTTOM, help="ระยะจากขอบล่างถึงซับ (px) ค่าเริ่มต้น 520")
    ap.add_argument("--font", help="ค่าเริ่มต้น: clean=Prompt-Medium.ttf, cute=Itim-Regular.ttf")
    ap.add_argument("--pill", help="สีแถบป้ายคำสำคัญ 'พื้น,ตัวอักษร' เช่น FF6363,FFFFFF (ค่าเริ่มต้นชมพู FFD6E7,7A0E3B)")
    ap.add_argument("--size", type=int, help="ค่าเริ่มต้น: clean=74, cute=96")
    ap.add_argument("--crf", type=int, default=21, help="คุณภาพวิดีโอ (ต่ำ = ชัดขึ้น) ค่าเริ่มต้น 21 · ฟุตเทจจริงใช้ 16")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--audio", help="ไฟล์เสียงที่จะใส่แทนเสียงเดิม")
    g.add_argument("--mute", action="store_true", help="ใส่แทร็กเสียงเงียบ")
    ap.add_argument("--pill-bg", help="สีพื้นแถบป้ายคำสำคัญ (hex) ค่าเริ่มต้น #FFD6E7 ชมพู")
    ap.add_argument("--pill-fg", help="สีตัวหนังสือในแถบป้าย (hex) ค่าเริ่มต้น #7A0E3B")
    a = ap.parse_args()
    if a.pill:  # --pill "bg,fg"
        PILL_BG, PILL_FG = (_hex(c) for c in a.pill.split(","))
    if a.pill_bg:
        PILL_BG = _hex(a.pill_bg)
    if a.pill_fg:
        PILL_FG = _hex(a.pill_fg)

    clean = a.style == "clean"
    scrap = a.style == "scrapbook"
    a.font = a.font or ("Kanit-Bold.ttf" if scrap else "Prompt-Medium.ttf" if clean else "Itim-Regular.ttf")
    a.size = a.size or (80 if scrap else 74 if clean else 96)
    render = render_clean if clean else render_cute
    font_path = a.font if os.path.isabs(a.font) else os.path.join(FONT_DIR, a.font)
    subs = json.load(open(a.subs, encoding="utf-8"))
    tmp = tempfile.mkdtemp(prefix="subs-")

    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", a.video]
    chain, last = [], "0:v"
    for i, s in enumerate(subs):
        png = os.path.join(tmp, f"s{i}.png")
        if scrap:
            tw, th = render_scrapbook(s.get("text", ""), s.get("en", ""), font_path, s.get("size", a.size), png)
        else:
            tw, th = render(s["text"], font_path, s.get("size", a.size), png)
        dur = s["end"] - s["start"]
        cmd += ["-loop", "1", "-t", f"{dur:.3f}", "-i", png]
        st = s["start"]
        fi, fo = float(s.get("fade_in", 0.15)), float(s.get("fade_out", 0.1))
        fades = (f"fade=in:st=0:d={fi}:alpha=1," if fi > 0 else "") + \
                (f"fade=out:st={max(0, dur - fo):.3f}:d={fo}:alpha=1," if fo > 0 else "")
        chain.append(f"[{i + 1}:v]format=rgba,{fades}setpts=PTS+{st:.3f}/TB[t{i}]")
        if "y" in s:  # กำหนดตำแหน่งบนเองได้ (px จากขอบบน)
            base_y = int(s["y"])
        elif scrap and s.get("pos") == "mid":
            base_y = (H - th) // 2
        else:
            base_y = TOP if s.get("pos") == "top" else H - a.bottom - th
        y = f"{base_y}+max(0\\,(0.18-(t-{st:.3f}))*160)"  # ลอยขึ้นตอนเข้า
        if s.get("rise") is False:  # ไม่ลอย (ใช้กับซับท่อนต่อที่ต้องอยู่ตำแหน่งเดิม)
            y = str(base_y)
        xpos = str(int(s["x"])) if "x" in s else "(W-w)/2"  # "x": ชิดซ้ายที่ px นั้น (เช่น แคปชันมุมซ้ายล่าง)
        chain.append(
            f"[{last}][t{i}]overlay=x={xpos}:y='{y}':eof_action=pass:eval=frame[v{i}]"
        )
        last = f"v{i}"

    n = len(subs) + 1
    if a.audio:
        cmd += ["-i", a.audio]
        amap = f"{n}:a"
    elif a.mute:
        cmd += ["-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo"]
        amap = f"{n}:a"
    else:
        amap = "0:a?"
    cmd += ["-filter_complex", ";".join(chain), "-map", f"[{last}]", "-map", amap,
            "-c:v", "libx264", "-preset", "medium", "-crf", str(a.crf), "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", a.out]
    subprocess.run(cmd, check=True)


if __name__ == "__main__":
    main()
