"""สร้างดนตรีประกอบไม่ติดลิขสิทธิ์ (แต่งด้วยโค้ด) สำหรับคลิปสั้น

ตัวอย่าง:
    python3 office/editor/make_music.py --duration 15.5 --out music.wav \
        --pops 2,4,6,9,11,13

- เสียงดีดแบบอูคูเลเล่ (Karplus-Strong) + เบส + เชคเกอร์เบา ๆ คอร์ด C-G-Am-F
- --pops: เวลา (วินาที) ที่ใส่เสียง "ป๊อป" น่ารัก ๆ ตอนซับเปลี่ยน
- --mood: cute (ค่าเริ่มต้น, 112 bpm) | chill (84 bpm, เสียงนุ่ม ดีดช้า เสียงป๊อปเบา)
          heartbreak (เปียโนหวานเศร้า + สตริง ค่อย ๆ ขึ้น กลองเข้าห้องที่ 3 — ซีรีส์ชวนเล่น/ทีมพระรอง)
          office (ลูฟายนุ่ม ๆ + เปียโนน่ารัก 76 bpm สวิงนิด ๆ — เจ้าของช่องเลือก 2026-11-29 สำหรับคลิปออฟฟิศการ์ตูน)
            คอร์ดแจ๊ส Fmaj7-Em7-Dm7-Cmaj7 เปียโนนุ่ม + ทำนองเปียโนเสียงสูงน่ารัก + กลองลูฟายเบา ๆ + เสียงแผ่นเสียงจาง ๆ
"""
import argparse
import wave

import numpy as np

SR = 44100
CHORDS = {  # MIDI notes (ukulele-ish voicings)
    "C": [60, 64, 67, 72],
    "G": [59, 62, 67, 71],
    "Am": [60, 64, 69, 72],
    "F": [60, 65, 69, 72],
}
BASS = {"C": 36, "G": 43, "Am": 45, "F": 41}
PROGRESSION = ["C", "G", "Am", "F"]


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def pluck(freq, dur, decay=0.996, bright=0.5, rng=None):
    """Karplus-Strong plucked string, vectorised per period."""
    n = int(SR * dur)
    p = max(2, int(SR / freq))
    rng = rng or np.random.default_rng()
    buf = rng.uniform(-1, 1, p)
    # soften the attack a little
    buf = bright * buf + (1 - bright) * np.convolve(buf, np.ones(3) / 3, "same")
    out = np.empty(n)
    out[:p] = buf[: min(p, n)] if n >= p else buf[:n]
    i = p
    prev = buf
    while i < n:
        nxt = decay * 0.5 * (prev + np.roll(prev, -1))
        k = min(p, n - i)
        out[i : i + k] = nxt[:k]
        prev = nxt
        i += p
    return out


def add(track, sig, start, gain=1.0):
    s = int(start * SR)
    if s >= len(track):
        return
    e = min(len(track), s + len(sig))
    track[s:e] += gain * sig[: e - s]


def pop_sfx(rng):
    t = np.arange(int(0.12 * SR)) / SR
    f = 900 + 900 * np.exp(-t * 40)  # quick upward-sounding blip
    env = np.exp(-t * 35)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env


# ---------------------------------------------------------------- lofi office
LOFI_PROG = [  # (คอร์ดเปียโน, เบส)
    ([53, 57, 60, 64], 41),   # Fmaj7
    ([52, 55, 59, 62], 40),   # Em7
    ([50, 53, 57, 60], 38),   # Dm7
    ([48, 52, 55, 59], 36),   # Cmaj7
]
# ทำนอง 2 ห้อง (beat, midi, ยาว) — เพนทาโทนิกเสียงสูง ใส่ห่าง ๆ ให้ฟังสบาย
LOFI_MEL = [
    [(0.0, 76, 1.0), (1.5, 79, 0.5), (2.0, 81, 1.0), (3.0, 79, 0.5)],
    [(0.5, 76, 0.5), (1.0, 74, 1.5), (3.0, 72, 1.0)],
    [(0.0, 74, 1.0), (1.5, 76, 0.5), (2.0, 77, 1.0), (3.5, 76, 0.5)],
    [(0.0, 72, 2.0), (2.5, 67, 0.5), (3.0, 69, 1.0)],
]


def piano(freq, dur, vel=1.0, bright=1.0):
    """เปียโนนุ่ม: ฮาร์มอนิกหลายชั้น เสียงสูงจางเร็วกว่า + เสียงค้อนเบา ๆ"""
    t = np.arange(int(SR * dur)) / SR
    y = np.zeros_like(t)
    for h, a in ((1, 1.0), (2, 0.42 * bright), (3, 0.16 * bright), (4, 0.07 * bright), (5, 0.03 * bright)):
        f = freq * h * (1 + 0.0004 * h * h)  # inharmonic นิด ๆ เหมือนสายจริง
        if f > SR / 2.2:
            break
        y += a * np.sin(2 * np.pi * f * t + h) * np.exp(-t * (1.1 + 0.9 * h) * (freq / 440) ** 0.3)
    y *= np.minimum(1, t / 0.006)
    rel = int(0.08 * SR)
    if len(y) > rel:
        y[-rel:] *= np.linspace(1, 0, rel)
    return vel * y


def lowpass(x, cutoff):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / np.sqrt(1 + (f / cutoff) ** 4)
    return np.fft.irfft(X, len(x))


def lofi_office(total, rng):
    bpm = 76
    beat = 60 / bpm
    swing = 0.16 * beat  # 8 ตัวหลังช้านิด ๆ
    L = np.zeros(int(total * SR))
    R = np.zeros_like(L)
    bar = 4 * beat
    t0, bi = 0.0, 0
    while t0 < total:
        notes, bass = LOFI_PROG[bi % 4]
        # คอร์ดเปียโนนุ่ม: ตีจังหวะ 1 และแอบตีก่อนจังหวะ 3 (ฟีลลูฟาย)
        for b, vel in ((0, 0.20), (2.5, 0.12)):
            st = t0 + b * beat + (swing if b % 1 else 0)
            for j, m in enumerate(notes):
                sig = piano(hz(m), 2.6, vel * (1 - 0.06 * j), bright=0.7)
                pan = 0.4 + 0.07 * j
                add(L, sig, st + j * 0.018, 1 - pan)
                add(R, sig, st + j * 0.018, pan)
        # เบสนุ่ม (sine)
        for b, d in ((0, 1.6), (2.5, 1.2)):
            t = np.arange(int(SR * d)) / SR
            sig = np.sin(2 * np.pi * hz(bass) * t) * np.minimum(1, t / 0.01) * np.exp(-t * 1.5)
            st = t0 + b * beat + (swing if b % 1 else 0)
            add(L, sig, st, 0.30)
            add(R, sig, st, 0.30)
        # ทำนองเปียโนน่ารัก (เริ่มห้องที่ 2 ให้ฮุกคลิปไม่รก)
        if bi >= 1:
            for b, m, d in LOFI_MEL[bi % 4]:
                st = t0 + b * beat + (swing if b % 1 else 0)
                sig = piano(hz(m), d * beat + 0.9, 0.17, bright=1.0)
                add(L, sig, st, 0.45)
                add(R, sig, st, 0.55)
                # เสียงสะท้อนจาง ๆ (delay) ให้ฟุ้ง
                add(L, sig, st + beat * 0.75, 0.10)
                add(R, sig, st + beat * 0.75 + 0.02, 0.08)
        # กลองลูฟายเบา ๆ
        for b in (0, 2.5):  # kick
            t = np.arange(int(SR * 0.35)) / SR
            f = 48 + 60 * np.exp(-t * 30)
            k = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)
            st = t0 + b * beat + (swing if b % 1 else 0)
            add(L, k, st, 0.34)
            add(R, k, st, 0.34)
        for b in (1, 3):  # snare แบบแปรง นุ่ม ๆ
            n = rng.normal(0, 1, int(SR * 0.22))
            n = lowpass(n, 3500) * np.exp(-np.linspace(0, 9, len(n)))
            add(L, n, t0 + b * beat, 0.06)
            add(R, n, t0 + b * beat, 0.07)
        for e in range(8):  # hi-hat สวิง
            n = np.diff(rng.normal(0, 1, int(SR * 0.04)), prepend=0) * np.exp(-np.linspace(0, 10, int(SR * 0.04)))
            st = t0 + e * beat / 2 + (swing if e % 2 else 0)
            g = 0.016 if e % 2 else 0.024
            add(L, n, st, g)
            add(R, n, st, g * 0.8)
        t0 += bar
        bi += 1
    # ลดเสียงแหลม (ฟีลเทปเก่า) + เสียงแผ่นเสียงจาง ๆ
    L, R = lowpass(L, 5200), lowpass(R, 5200)
    hiss = lowpass(rng.normal(0, 1, len(L)), 6000) * 0.004
    crackle = np.zeros(len(L))
    idx = rng.integers(0, len(L), int(total * 6))
    crackle[idx] = rng.uniform(-1, 1, len(idx)) * 0.05
    L += hiss + crackle
    R += hiss + np.roll(crackle, 37)
    return L, R


# ---------------------------------------------------------------- heartbreak (ซีรีส์ชวนเล่น: อกหักแทนพระรอง)
HB_PROG = [([57, 60, 64], 45), ([53, 57, 60], 41), ([48, 52, 55], 48), ([55, 59, 62], 43)]  # Am F C G
HB_MEL = [[(0, 76, 1.5), (1.5, 74, 0.5), (2, 72, 1.0), (3, 74, 1.0)],
          [(0, 72, 2.0), (2.5, 69, 0.5), (3, 72, 1.0)],
          [(0, 67, 1.0), (1, 72, 1.0), (2, 76, 1.5), (3.5, 74, 0.5)],
          [(0, 74, 2.0), (2.5, 71, 0.5), (3, 74, 1.0)]]


def heartbreak(total, rng):
    """เปียโนหวานเศร้า Am-F-C-G + สตริงนุ่ม ๆ ค่อย ๆ ขึ้น แล้วกลองเบา ๆ เข้าเพิ่มพลังตั้งแต่ห้องที่ 3 (ดึงคนดูให้อยู่ต่อ)"""
    bpm = 88
    beat = 60 / bpm
    L = np.zeros(int(total * SR))
    R = np.zeros_like(L)
    bar = 4 * beat
    t0, bi = 0.0, 0
    while t0 < total:
        notes, bass = HB_PROG[bi % 4]
        energy = min(1.0, 0.45 + 0.18 * bi)
        for k in range(8):  # อาร์เปจโจเปียโน 8 ตัว/ห้อง
            m = notes[[0, 1, 2, 1, 0, 1, 2, 1][k]] + (12 if k in (2, 6) else 0)
            sig = piano(hz(m), 1.6, 0.11 * energy, bright=0.8)
            add(L, sig, t0 + k * beat / 2, 0.55)
            add(R, sig, t0 + k * beat / 2, 0.45)
        t = np.arange(int(SR * bar * 1.05)) / SR  # สตริงนุ่ม (ฟุ้ง ๆ)
        pad = sum(np.sin(2 * np.pi * hz(m - 12 if i == 0 else m) * t + i) for i, m in enumerate(notes))
        pad *= np.minimum(1, t / 0.6) * np.minimum(1, (bar * 1.05 - t) / 0.4) * 0.035 * energy
        add(L, pad, t0, 0.9)
        add(R, pad, t0, 1.0)
        tb = np.arange(int(SR * bar)) / SR
        b = np.sin(2 * np.pi * hz(bass) * tb) * np.exp(-tb * 1.2) * 0.22
        add(L, b, t0, 1.0)
        add(R, b, t0, 1.0)
        for bb, m, d in HB_MEL[bi % 4]:  # ทำนองเปียโนเสียงสูง
            sig = piano(hz(m), d * beat + 0.8, 0.16, bright=1.0)
            add(L, sig, t0 + bb * beat, 0.5)
            add(R, sig, t0 + bb * beat, 0.5)
        if bi >= 2:  # กลองเบา ๆ เข้า = จังหวะเร่ง
            for b_ in (0, 2):
                tk = np.arange(int(SR * 0.3)) / SR
                kk = np.sin(2 * np.pi * np.cumsum(50 + 70 * np.exp(-tk * 30)) / SR) * np.exp(-tk * 10)
                add(L, kk, t0 + b_ * beat, 0.3)
                add(R, kk, t0 + b_ * beat, 0.3)
            for b_ in (1, 3):
                n = rng.normal(0, 1, int(SR * 0.15)) * np.exp(-np.linspace(0, 12, int(SR * 0.15)))
                add(L, lowpass(n, 5000), t0 + b_ * beat, 0.08)
                add(R, lowpass(n, 5000), t0 + b_ * beat, 0.09)
        t0 += bar
        bi += 1
    return lowpass(L, 9000), lowpass(R, 9000)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--duration", type=float, required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--mood", choices=["cute", "chill", "office", "heartbreak"], default="cute")
    ap.add_argument("--pops", default="", help="comma-separated seconds")
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args()

    rng = np.random.default_rng(a.seed)
    if a.mood in ("office", "heartbreak"):
        total = a.duration + 1.0
        L, R = (lofi_office if a.mood == "office" else heartbreak)(total, rng)
        for p in filter(None, a.pops.split(",")):
            sp = pop_sfx(rng)
            add(L, sp, float(p), 0.08)
            add(R, sp, float(p), 0.08)
        return write(a, L, R)
    bpm = 112 if a.mood == "cute" else 84
    chord_bright = 0.5 if a.mood == "cute" else 0.25
    chord_decay = 0.995 if a.mood == "cute" else 0.997
    pop_gain = 0.22 if a.mood == "cute" else 0.12
    beat = 60 / bpm
    total = a.duration + 1.0
    L = np.zeros(int(total * SR))
    R = np.zeros_like(L)

    # strum pattern per bar (in beats): D . D U . U D U
    pattern = [0, 1, 1.5, 2.5, 3, 3.5] if a.mood == "cute" else [0, 1.5, 2, 3]
    bar = 4 * beat
    t0, bar_i = 0.0, 0
    while t0 < total:
        ch = PROGRESSION[bar_i % len(PROGRESSION)]
        for k, b in enumerate(pattern):
            st = t0 + b * beat
            up = k % 2 == 1
            notes = CHORDS[ch][::-1] if up else CHORDS[ch]
            for j, m in enumerate(notes):
                g = (0.16 if not up else 0.11) * (1 - 0.08 * j)
                sig = pluck(hz(m), 1.6, decay=chord_decay, bright=chord_bright, rng=rng)
                pan = 0.35 + 0.1 * j
                add(L, sig, st + j * 0.012, g * (1 - pan))
                add(R, sig, st + j * 0.012, g * pan)
        # bass on beats 1 and 3
        for b in (0, 2):
            sig = pluck(hz(BASS[ch]), 1.4, decay=0.998, bright=0.2, rng=rng)
            add(L, sig, t0 + b * beat, 0.32)
            add(R, sig, t0 + b * beat, 0.32)
        # soft shaker on 8ths
        if a.mood == "cute":
            for e in range(8):
                n = rng.normal(0, 1, int(0.05 * SR))
                n = np.diff(n, prepend=0) * np.exp(-np.linspace(0, 8, len(n)))
                g = 0.035 if e % 2 else 0.02
                add(L, n, t0 + e * beat / 2, g * 0.6)
                add(R, n, t0 + e * beat / 2, g)
        t0 += bar
        bar_i += 1

    for p in filter(None, a.pops.split(",")):
        s = pop_sfx(rng)
        add(L, s, float(p), pop_gain)
        add(R, s, float(p), pop_gain)

    return write(a, L, R)


def write(a, L, R):
    n = int(a.duration * SR)
    L, R = L[:n], R[:n]
    fade = np.ones(n)
    fi, fo = int(0.05 * SR), int(1.2 * SR)
    fade[:fi] = np.linspace(0, 1, fi)
    fade[-fo:] = np.linspace(1, 0, fo)
    st = np.stack([L * fade, R * fade], axis=1)
    st = st / (np.abs(st).max() + 1e-9) * 0.8
    pcm = (st * 32767).astype("<i2")
    with wave.open(a.out, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


if __name__ == "__main__":
    main()
