"""หน้าปกซีรีส์ "ออฟฟิศนี้มีบั๊ก" (ห้องไอโซเมตริก) 1080x1920

    python3 office/editor/make_iso_cover.py --out cover.png --ep 1 \
        --title '"ว่างไหม"' --title2 "ตอน 4 โมง 55" --pill "ทีม Dev ใช้ AI ช่วยแก้บั๊กทัน" \
        [--room meeting|desk] [--time day|evening|night] [--bubble "[ว่างไหม]\nมาห้องประชุมหน่อย"] [--speaker boss]

- แถบเข้มบนสุด "<ซีรีส์> · EP.N" → ชื่อตอน 2 บรรทัด (ดำ / ชมพู) → ห้อง + ทีม → แถบชมพูด้านล่าง
- ตรวจครอป 3:4 กลางภาพ (y 240–1680) ที่กริดโปรไฟล์โชว์ — ทุกอย่างต้องอยู่ในกรอบนี้
"""
import argparse
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import iso_room as ir  # noqa: E402
import office_vlog as ov  # noqa: E402
from character import draw_photo_me  # noqa: E402
from team import draw_teammate  # noqa: E402

ME = os.path.join(HERE, "..", "assets", "me", "smile.png")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--series", default="ออฟฟิศนี้มีบั๊ก")
    ap.add_argument("--ep", required=True)
    ap.add_argument("--title", required=True)
    ap.add_argument("--title2", default="")
    ap.add_argument("--pill", default="")
    ap.add_argument("--room", default="meeting", choices=["meeting", "desk"])
    ap.add_argument("--time", default="evening")
    ap.add_argument("--bubble", default="")
    ap.add_argument("--speaker", default="boss", help="boss|may|beam|po|pm|ba|sa|me")
    ap.add_argument("--look", default="iso", choices=["iso", "itroom"], help="itroom = ห้องทีมไอทีหน้าตรง (ซีรีส์ ไอทีไม่ได้มีแค่ Dev)")
    ap.add_argument("--theme", default="sky")
    ap.add_argument("--accent", default="team")
    ap.add_argument("--team", default="boss,may,beam", help="ทีมในห้องประชุม 3–4 คน เช่น po,pm,ba (4 คนได้เฉพาะ --look itroom)")
    ap.add_argument("--tags", default="", help="ป้ายตำแหน่งใต้แต่ละคน เรียงซ้าย→ขวา คั่นด้วย , เช่น BA,PO,Developer,SA,PM")
    a = ap.parse_args()

    team = a.team.split(",")[:4 if a.look == "itroom" else 3]
    if a.look == "itroom":
        import itroom
        bg, fg, sp = itroom.build(a.room, n_cows=3, accent=a.accent, theme=a.theme)
        fr = sp["grad"].copy()
        fr.alpha_composite(bg)
    else:
        bg, fg, sp = ir.build_room(a.room, a.time, n_cows=3, dev=True)
        fr = bg.copy()
    heads = {}

    def feet(im, p, key, hop=0):
        fr.alpha_composite(im, (int(p[0] - im.width / 2), int(p[1] - im.height + 18 + hop)))
        heads[key] = (p[0], p[1] - im.height + 40 + hop)

    me = draw_photo_me(Image.open(ME), pose="think" if a.room == "meeting" else "wave",
                       height=400 if a.room == "meeting" else 550, outfit="office")
    if a.room == "meeting":
        row = sp["row"]
        if len(team) == 4:  # 5 คน: ฉันอยู่กลาง
            y = row[0][1]
            row = [(x, y) for x in (120, 330, 540, 750, 960)]
            others = [row[0], row[1], row[3], row[4]]
            me = draw_photo_me(Image.open(ME), pose="think", height=370, outfit="office")
            ch = 300
        else:
            others = [row[0], row[2], row[3]]
            row = [row[0], row[1], row[2], row[3]]
            ch = 330
        for who, p in zip(team, others):
            feet(draw_teammate(who, talk=(who == a.speaker), height=ch), p, who, -10 if who == a.speaker else 0)
        mpos = row[2] if len(team) == 4 else row[1]
        feet(me, mpos, "me")
        order = sorted([(p[0], w) for w, p in zip(team, others)] + [(mpos[0], "me")])
    else:
        feet(me, sp["me"], "me")
    fr.alpha_composite(fg)
    if "glow" in sp:
        fr.alpha_composite(sp["glow"])
    if a.bubble and a.speaker in heads:
        hx, hy = heads[a.speaker]
        ir.place_bubble(fr, ir.bubble(a.bubble.replace("\\n", "\n"), mine=a.speaker == "me"), hx, hy - 10,
                        mine=a.speaker == "me")
    if a.tags and a.room == "meeting":
        dt = ImageDraw.Draw(fr)
        tg = ov.F("Prompt-SemiBold.ttf", 38)
        for (x, _), t in zip(order, a.tags.split(",")):
            w = dt.textlength(t, font=tg)
            dt.rounded_rectangle((x - w / 2 - 18, 1186, x + w / 2 + 18, 1240), radius=27, fill=(255, 255, 255),
                                 outline=(70, 58, 66), width=4)
            dt.text((x, 1213), t, font=tg, fill=(52, 44, 58), anchor="mm")
    if a.look == "itroom":  # แผ่นขาวโปร่งหลังชื่อตอน ให้อ่านง่ายบนผนังที่มีของตกแต่ง
        pan = Image.new("RGBA", fr.size, (0, 0, 0, 0))
        ImageDraw.Draw(pan).rounded_rectangle((70, 240, 1010, 590), radius=48, fill=(255, 255, 255, 246), outline=(150, 190, 235, 255), width=6)
        fr.alpha_composite(pan)
    d = ImageDraw.Draw(fr)
    tf, kf, sf = ov.F("Prompt-SemiBold.ttf", 104), ov.F("Prompt-SemiBold.ttf", 44), ov.F("Prompt-SemiBold.ttf", 50)
    k = f"{a.series} · EP.{a.ep}"
    kw = d.textlength(k, font=kf)
    d.rounded_rectangle((540 - kw / 2 - 34, 262, 540 + kw / 2 + 34, 334), radius=36, fill=(52, 44, 58),
                        outline=(255, 255, 255), width=5)
    d.text((540, 298), k, font=kf, fill=(255, 255, 255), anchor="mm")
    for txt, y, col in ((a.title, 405, (52, 44, 58)), (a.title2, 515, (232, 90, 150))):
        if txt:
            d.text((540, y), txt, font=tf, fill=col, anchor="mm", stroke_width=10, stroke_fill=(255, 255, 255))
    if a.pill:
        tw = d.textlength(a.pill, font=sf)
        d.rounded_rectangle((540 - tw / 2 - 36, 1560, 540 + tw / 2 + 36, 1640), radius=40, fill=(255, 214, 231),
                            outline=(70, 58, 66), width=4)
        d.text((540, 1600), a.pill, font=sf, fill=(122, 14, 59), anchor="mm")
    fr.convert("RGB").save(a.out)
    print(f"เสร็จ: {a.out}")


if __name__ == "__main__":
    main()
