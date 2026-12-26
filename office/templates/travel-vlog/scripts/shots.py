"""EP.1 travel dump — shot list (single source for storyboard.py now and build.py after approval).
All sources from SP/drive only. Grid: 0.5 s units. Total 17.0 s.
kind: motion (src in/out seconds) | still (frame time) | photo | card | strip (7783 sign band only)
blur: list of (t_from, t_to, box or box-function(t_src)) in source time — strangers only.
crowd: True = blur waiting-hall crowd band, keep the walker (rembg human mask) unblurred.
"""
import os
D = os.environ.get("FOOTAGE", "./footage/").rstrip("/") + "/"  # โฟลเดอร์ฟุตเทจ: FOOTAGE=/path/to/drive
TM = ("zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=mobius:param=0.5:desat=0,"
      "zscale=t=bt709:m=bt709:r=tv,format=yuv420p")   # colour option 3 (VID_* = owner edit: no tonemap)


def staff7730(ts):  # two shop staff, camera pans right → faces drift left ~220 px over 0–1 s
    return (790 - 220 * ts, 1130, 980 - 220 * ts, 1270)


SHOTS = [
    dict(slot=1, t=(0.0, 0.5), name="Catwalk 1: friend (jacket)", src="IMG_1619.mov", kind="motion", io=(2.0, 2.5),
         crowd=True, text="BANGKOK → MALAYSIA / by sleeper train / นั่งรถไฟนอนข้ามประเทศ · EP.1",
         why="Hook: kiss pose to camera, sharp"),
    dict(slot=2, t=(0.5, 1.0), name="Catwalk 2: friend (black tee)", src="IMG_1619.mov", kind="motion", io=(5.2, 5.7),
         crowd=True, text="(title continues)", why="Hook: 2nd walk-in, centred, sharp"),
    dict(slot=3, t=(1.0, 1.5), name="Catwalk 3: owner", src="IMG_1619.mov", kind="motion", io=(7.6, 8.1),
         crowd=True, text="(title continues, out at 1.5)", why="Hook: owner looks to camera at 7.9, sharp, looks good"),
    dict(slot=4, t=(1.5, 2.0), name="Walk to lens → hard cut", src="IMG_1619.mov", kind="motion", io=(12.6, 13.1),
         crowd=True, text="no text · hard cut at 13.1 → 3A", mid=12.85,
         why="Friend walks up to lens, face fills frame; cut on the most-filled frame into 3A (no true lens cover in the file)"),
    dict(slot=5, t=(2.0, 3.0), name="MRT Exit 3A", src="IMG_7718.mov", kind="motion", io=(0.3, 1.3),
         blur=[(0.0, 1.1, (0, 1080, 200, 1440))], text="-", why="Steady push down hall, sharp; stranger at left blurred"),
    dict(slot=6, t=(3.0, 3.5), name="Long-distance sign", src="IMG_7724.mov", kind="still", at=1.4, text="-",
         why="Video soft while walking; 1.4 is a sharp frame"),
    dict(slot=7, t=(3.5, 4.0), name="Departures · Gate E", src="IMG_7727.mov", kind="still", at=2.267,
         blur=[(0, 9, (215, 985, 385, 1115)), (0, 9, (515, 1005, 685, 1135)), (0, 9, (895, 1005, 1015, 1125))],
         text="-", why="Sharp frame; 4 seated strangers blurred"),
    dict(slot=8, t=(4.0, 5.0), name="Platform 7 · train 45 (photo)", src="IMG_7732.jpeg", kind="photo", text="-",
         why="Sharp photo replaces soft 7733 video"),
    dict(slot=9, t=(5.0, 6.0), name="Station food court", src="IMG_7730.mov", kind="motion", io=(0.0, 1.0),
         blur=[(0.0, 1.0, staff7730)], text="-", why="Sharpest 1 s of the pan; 2 shop staff blurred"),
    dict(slot=10, t=(6.0, 7.0), name="Cabin: seat + curtain", src="IMG_7737.mov", kind="still", at=3.933, text="-",
         why="Cabin video is soft (hand-held); best frame, no people"),
    dict(slot=11, t=(7.0, 8.5), name="Route card (fade in/out)", src="card", kind="card", text="route card (unchanged) / กรุงเทพอภิวัฒน์ → ปาดังเบซาร์",
         why="Story beat; reused card, quick fade"),
    dict(slot=12, t=(8.5, 9.0), name="Owner photo: pout", src="IMG_7745.jpeg", kind="photo", text="-", why="Sharp, cute"),
    dict(slot=13, t=(9.0, 9.5), name="Owner photo: smile", src="IMG_7747.jpeg", kind="photo", text="-", why="Sharp, cute"),
    dict(slot=14, t=(9.5, 10.5), name="Sleeper bed (night)", src="IMG_7753.mov", kind="still", at=0.267, text="-",
         why="Video shakes; still of the made-up bed"),
    dict(slot=15, t=(10.5, 12.0), name="Owner by the window", src="VID_25691225084751267.mp4", kind="motion", io=(2.5, 4.0),
         notm=True, text="-", why="Owner's own retouched version, as-is; calm head turn"),
    dict(slot=16, t=(12.0, 13.0), name="View: bridge + water", src="IMG_7766.mov", kind="still", at=1.1, text="-",
         why="Through glass the motion is soft; 1.1 is the sharpest frame"),
    dict(slot=17, t=(13.0, 14.0), name="Red-white locomotive", src="IMG_7778.mov", kind="motion", io=(0.0, 1.0), text="-",
         why="Sharpest second (0–1), loco rolls past"),
    dict(slot=18, t=(14.0, 15.0), name="Padang Besar: Platform 2 sign", src="IMG_7783.mov", kind="strip", io=(0.9, 1.9),
         strip=(120, 820, 950, 1230, 900), text="-", why="Sharpest second; sign band only, faces below cut away"),
    dict(slot=19, t=(15.0, 17.0), name="KTM train arrives (END)", src="IMG_7789.mov", kind="motion", io=(2.2, 4.2), mid=3.6,
         text="ถึง[ปาดังเบซาร์]แล้ว! / ฝั่งมาเลเซีย · EP.2 เร็ว ๆ นี้",
         why="Sharpest, most dynamic arrival; no faces in windows up to 4.2"),
]
