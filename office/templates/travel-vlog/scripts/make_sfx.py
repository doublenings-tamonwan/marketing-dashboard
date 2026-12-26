"""EP.1 SFX track (sfx.py sounds only, no music) → sfx-td.wav · 8 key moments, each lands 1–2 frames before its visual.
level = gain on sfx.py's own sound (sounds peak ~0.5–0.6) → about 30–40% (peaks -14..-18 dBFS) so a song in the app sits on top."""
import os, subprocess, wave, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
SFX = "/home/user/marketing-dashboard/office/editor/sfx.py"
SR, DUR, PRE = 48000, 16.5, 0.05          # PRE = 1.5 frames early
# (visual time, sound, gain, peak offset inside the sound: whoosh peaks ~0.22 s in)
CUES = [(0.0, "hit", 0.22, 0.0), (0.0, "sparkle", 0.35, 0.0),   # title in
        (1.5, "whoosh", 0.40, 0.22),                            # into Exit 3A
        (3.5, "shutter", 0.30, 0.0),                            # platform 7 / train 45 photo (camera click)
        (6.5, "pop", 0.35, 0.0),                                # route card pops in
        (8.0, "shutter", 0.30, 0.0), (8.5, "shutter", 0.30, 0.0),  # pout, smile (camera clicks)
        (9.0, "shutter", 0.24, 0.0),                            # bed still reads like a snapshot (lighter)
        (10.0, "sparkle", 0.25, 0.0),                           # owner by the window
        (14.8, "chime", 0.35, 0.0)]                             # "ถึงปาดังเบซาร์แล้ว!" appears

def load(name):
    p = os.path.join(HERE, "chk", f"sfx_{name}.wav")
    subprocess.run(["python3", "-I", SFX, "--duration", "3.0", "--cues", f"{name}@0", "--out", p], check=True)
    with wave.open(p) as w:
        return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64) / 32767

track = np.zeros(int(SR * DUR))
rows = []
for vis, name, g, peak in CUES:
    y = load(name) * g
    st = max(0.0, vis - PRE - peak)
    s = int(st * SR)
    n = min(len(y), len(track) - s)
    track[s:s + n] += y[:n]
    rows.append(f"{st:6.2f}s  {name:8s} gain {g:.2f}  peak {20*np.log10(np.abs(y).max()+1e-9):6.1f} dBFS  (visual {vis})")
f = int(0.35 * SR); track[-f:] *= np.linspace(1, 0, f) ** 2   # last chime rings past the end → fade, no click
track[:48] *= np.linspace(0, 1, 48)
st = np.stack([track, track], 1)
with wave.open(os.path.join(HERE, "sfx-td.wav"), "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(st, -1, 1) * 32767).astype(np.int16).tobytes())
open(os.path.join(HERE, "sfx-cues.txt"), "w").write("\n".join(rows) + "\n")
print("\n".join(rows)); print("track peak dBFS", round(20*np.log10(np.abs(track).max()), 1),
      "max sample jump", round(np.abs(np.diff(track)).max(), 4))
