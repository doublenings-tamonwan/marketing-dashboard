"""ทำเสียงพากย์ให้คลิปออฟฟิศการ์ตูน (style iso) แล้วจัดเวลาฟองแชตให้ตรงกับเสียง

    python3 office/editor/make_vo.py --plan plan.json --out-plan plan-vo.json --out-audio vo.wav \
        [--me-ref ref.wav --me-ref-text "ข้อความที่พูดในไฟล์อ้างอิง"]

- เสียงเจ้าของช่อง (speaker "me"): โคลนจากไฟล์เสียงของเจ้าของช่องเอง ด้วย F5-TTS-THAI (รันในเครื่อง)
  ไม่มี --me-ref → ใช้เสียงสังเคราะห์ผู้หญิงแทน
- ทีม (edge-tts เสียงไทย ปรับโทนตามนิสัย):
  boss (หัวหน้าเคน ดุ ห้วน): ชายเสียงต่ำ ช้านิด · may (น้องเมย์ ร่าเริง): หญิงเสียงสูง เร็ว
  beam (พี่บีม ใจสาว): ชายเสียงสูงขึ้น นุ่ม
- dialog ใส่ "emo": calm|happy|excited|tired|worried|angry|sassy|dramatic|cute = น้ำเสียงขึ้นลงตามอารมณ์
  (เจ้าของช่อง: ใช้เสียงต้นแบบคนละช่วงตามอารมณ์จาก --me-refs เช่น ช่วงตื่นเต้น "โอ้โห โคตรจะฟิน")
- dialog ใส่ "say": "คำอ่าน" ได้ ถ้าข้อความบนจอมีตัวเลข/อังกฤษ เช่น "6 โมง" → "หกโมง", "AI" → "เอไอ"
- จัดเวลาใหม่: ฟองแต่ละอันยาวตามเสียงจริง (ฟอง "•••" + เสียง + ค้าง 0.5 วิ) ฉากยืดตามเสียง
  แล้วเลื่อนฉากถัดไปให้อัตโนมัติ · ความเร็วพิมพ์ของฟองเท่ากับความเร็วพูด ("cps" ต่อฟอง)
- ทำให้ไม่แข็งแบบ AI (ค่าเริ่มต้น, ปิดด้วย --plain): สร้างเสียงโคลน 2 แบบต่อประโยคแล้วเลือกแบบที่ถอดคำตรงบทที่สุด ·
  cfg 1.8 (ขึ้นลงหลากหลายขึ้น) · ความเร็วต่างกันนิด ๆ · ก้องห้อง+อุ่นเสียง · หายใจก่อนประโยคอารมณ์ (tired/worried/excited/…)
  · บรรยากาศออฟฟิศเบา ๆ (แอร์ + คีย์บอร์ดไกล ๆ) · จังหวะเว้นระหว่างประโยคไม่เท่ากันเป๊ะ
- ห้ามโคลนเสียงคนอื่นที่ไม่ได้อนุญาต — ใช้เฉพาะเสียงของเจ้าของช่องเอง
"""
import argparse
import asyncio
import copy
import json
import os
import subprocess
import sys
import tempfile
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from office_vlog import DOTS, parse_dialog  # noqa: E402

SR = 24000
# น้องเมย์: เสียงผู้หญิงสำเร็จรูปของ edge-tts (Premwadee) ใช้ไม่ได้ (2026-11-29 สร้างประโยคใหม่ไม่ได้)
# → ใช้ F5-TTS-THAI กับเสียงตัวอย่างที่มากับโมเดล (ชุดข้อมูลเปิด CC-BY-4.0) แล้วปรับเสียงสูงขึ้น +2 คีย์
F5_VOICES = {
    "may": {"repo_file": "sample/ref_audio.wav",
            "text": "ฉันเดินทางไปเที่ยวที่จังหวัดเชียงใหม่ในช่วงฤดูหนาวเพื่อสัมผัสอากาศเย็นสบาย",
            "semitones": 2.0, "speed": 1.0},
    # ซีรีส์ "ไอทีไม่ได้มีแค่ Dev" (13 ธ.ค. 2026): เสียงตัวอย่างเดียวกัน ปรับคีย์/ความเร็วให้ต่างจากเมย์
    "pm": {"repo_file": "sample/ref_audio.wav",  # พี่แพม: ต่ำกว่า เร็วกว่า (มั่นใจ คุมเวลา)
           "text": "ฉันเดินทางไปเที่ยวที่จังหวัดเชียงใหม่ในช่วงฤดูหนาวเพื่อสัมผัสอากาศเย็นสบาย",
           "semitones": 0.5, "speed": 1.06},
    "ba": {"repo_file": "sample/ref_audio.wav",  # น้องบัว: สูงกว่า (สาวช่างสงสัย)
           "text": "ฉันเดินทางไปเที่ยวที่จังหวัดเชียงใหม่ในช่วงฤดูหนาวเพื่อสัมผัสอากาศเย็นสบาย",
           "semitones": 3.5, "speed": 1.0},
}
VOICES = {  # edge-tts
    "boss": ("th-TH-NiwatNeural", "-8%", "-14Hz"),
    "beam": ("th-TH-NiwatNeural", "+6%", "+32Hz"),
    "po": ("th-TH-NiwatNeural", "+2%", "+6Hz"),    # พี่โอ (PO) เสียงกลาง ๆ สุภาพ
    "sa": ("th-TH-NiwatNeural", "-4%", "-24Hz"),   # พี่ซัน (SA) ทุ้ม ช้า ใจเย็น
    "me": ("th-TH-PremwadeeNeural", "+0%", "+0Hz"),
}
# อารมณ์ต่อประโยค ("emo" ใน dialog) → ปรับเสียงให้ขึ้นลงตามเรื่อง
# เจ้าของช่อง (โคลน): เลือกเสียงต้นแบบตามอารมณ์จาก --me-refs + ความเร็ว + คีย์
ME_EMO = {  # emo: (ref ที่ใช้, speed, semitones)
    # 13 ธ.ค. 2026 เจ้าของช่องเลือกแบบ B = ต้นแบบจากเสียงที่อัดเอง (real-*) + ขอให้มีอารมณ์ สูง/ต่ำ/ตื่นเต้น/ดีใจ
    "calm": ("real-warm", 0.97, 0), "happy": ("real-warm", 1.03, 0.6), "excited": ("real-drama", 1.08, 1.0),
    "surprised": ("real-drama", 1.05, 1.3), "dramatic": ("real-drama", 0.98, 0.5), "proud": ("real-warm", 1.0, 0.4),
    "high": ("real-warm", 1.02, 1.5), "low": ("real-tired", 0.92, -1.2), "cute": ("real-warm", 1.02, 1.1),
    "sassy": ("real-tired", 1.02, 0.3), "tired": ("real-tired", 0.9, -0.9), "worried": ("real-tired", 0.94, -0.5),
    "angry": ("real-drama", 1.0, -0.6),
}
ME_EMO_OLD = {  # ชุดเดิม (แบบ A: ต้นแบบจากคลิปรีวิวร้านปลาดิบ) เก็บไว้เผื่อเทียบ
    "calm": ("calm", 0.9, 0), "happy": ("happy", 0.95, 0.2), "excited": ("excited", 1.0, 0.4),
    "tired": ("calm", 0.8, -1.2), "worried": ("calm", 0.85, -0.6), "angry": ("excited", 0.95, -0.5),
    "sassy": ("happy", 1.0, 0.5), "dramatic": ("excited", 0.92, 0.3), "cute": ("cute", 0.95, 0.5),
}
# ทีม edge-tts: ปรับ rate/pitch เพิ่มจากค่าประจำตัว
EDGE_EMO = {
    "calm": (0, 0), "happy": (4, 6), "excited": (10, 12), "tired": (-12, -8), "worried": (-4, -4),
    "angry": (-6, -10), "sassy": (6, 8), "dramatic": (-6, 14), "cute": (4, 10),
    "surprised": (8, 16), "proud": (2, 6), "high": (4, 18), "low": (-8, -14),
}
MAY_EMO = {"calm": (1.0, 2.0), "happy": (1.0, 2.5), "excited": (1.08, 3.0), "tired": (0.85, 1.0),
           "worried": (0.9, 1.5), "angry": (1.0, 1.5), "sassy": (1.05, 2.5), "dramatic": (0.92, 2.5), "cute": (1.0, 3.0),
           "surprised": (1.06, 3.3), "proud": (1.0, 2.4), "high": (1.02, 3.5), "low": (0.9, 0.8)}
HOLD = 0.55  # ค้างฟองหลังพูดจบ
GAP = 0.15   # เว้นก่อนฟองถัดไป


def plain(text):
    return text.replace("[", "").replace("]", "").replace("\n", " ").strip()


def read_wav(path):
    out = os.path.join(tempfile.mkdtemp(), "x.wav")
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", path, "-ac", "1", "-ar", str(SR), out], check=True)
    w = wave.open(out)
    return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768


def trim(x, thr=0.01):
    idx = np.where(np.abs(x) > thr)[0]
    if not len(idx):
        return x
    return x[max(0, idx[0] - int(0.03 * SR)): idx[-1] + int(0.08 * SR)]


def edge_line(text, voice, rate, pitch, path):
    import certifi
    if os.path.exists("/root/.ccr/ca-bundle.crt"):  # เครื่องคลาวด์ของทีมผ่าน proxy
        certifi.where = lambda: "/root/.ccr/ca-bundle.crt"
    import edge_tts

    async def go():
        await edge_tts.Communicate(text, voice, rate=rate, pitch=pitch).save(path)
    asyncio.run(go())
    return trim(read_wav(path))


class Clone:
    def __init__(self, ref, ref_text):
        import soundfile as sf
        import torch
        import torchaudio

        def _load(path, *a, **k):  # torchaudio รุ่นใหม่ต้องใช้ torchcodec — อ่านด้วย soundfile แทน
            x, sr = sf.read(path, dtype="float32", always_2d=True)
            return torch.from_numpy(x.T.copy()), sr
        torchaudio.load = _load
        from f5_tts_th.tts import TTS
        self.tts = TTS(model="v1")
        self.ref, self.ref_text = ref, ref_text

    def line(self, text, speed=0.9, seed=1234, ref=None, ref_text=None, cfg=1.8):
        import torch
        torch.manual_seed(seed)
        wav = self.tts.infer(ref_audio=ref or self.ref, ref_text=ref_text or self.ref_text, gen_text=text,
                             step=32, cfg=cfg, speed=speed)
        return trim(np.asarray(wav, dtype=np.float32))

    def best(self, text, takes=4, good=0.9, **kw):
        """สร้างหลายแบบ แล้วเลือกแบบที่ถอดคำกลับมาตรงบทที่สุด (ตัดแบบที่พูดเพี้ยน/ตกคำทิ้ง)
        หยุดก่อนครบเมื่อได้แบบที่ชัดพอ (≥ good) · ข้อความผ่านพจนานุกรมออกเสียง (PRON) ก่อนเสมอ"""
        text = speakable(text)
        cands = []
        for k in range(takes):
            sp = kw.get("speed", 0.9) * (1 + (0.03 if k % 2 else -0.02))
            x = self.line(text, seed=1234 + 977 * k, **dict(kw, speed=sp))
            cands.append((similarity(x, text), k, x))
            if cands[-1][0] >= good:
                break
        cands.sort(key=lambda c: -c[0])
        return cands[0][2], cands[0][0]


# ---------------------------------------------------------------- พจนานุกรมออกเสียง (เฉพาะเสียง ไม่เปลี่ยนตัวหนังสือบนจอ)
# ชื่อเกาหลี/คำอังกฤษที่โมเดลไทยอ่านเพี้ยน → สะกดตามเสียงไทย · เพิ่มได้เรื่อย ๆ (ทดสอบด้วยการถอดคำกลับ)
PRON = {
    "…": ", ", "...": ", ",
    "ชเว": "เชว", "พโย": "เพียว", "โดซาน": "โด ซาน", "จีพยอง": "จี เพียง",
    "ทายาท": "ทา ยาด", "พันล้าน": "พัน ล้าน", "สตาร์ทอัพ": "สตาร์ท อัพ",
    "เดฟ": "ดีเวลลอปเปอร์",  # เจ้าของช่อง 13 ธ.ค.: "เดฟ" ฟังไม่ชัด ให้พูดเต็มว่า developer
    "เมนต์": "เม้น", "ซอนแจ": "ซอน แจ", "แทซอง": "แท ซอง", "ซูโฮ": "ซู โฮ", "ซอจุน": "ซอ จุน",
    "จีอุง": "จี อุง", "จางอุค": "จาง อุก", "ซอยุล": "ซอ ยุล", "รยูซอน": "รยู ซอน", "ดูชิก": "ดู ชิก", "ซองฮยอน": "ซอง ฮยอน",
}


def speakable(text):
    for k, v in PRON.items():
        text = text.replace(k, v)
    return " ".join(text.split())


_ASR = None


def similarity(x, text):
    """ถอดคำเสียงด้วย faster-whisper แล้วเทียบกับบท (0–1)"""
    global _ASR
    import difflib
    if _ASR is None:
        from faster_whisper import WhisperModel
        _ASR = WhisperModel("medium", device="cpu", compute_type="int8")
    y = np.interp(np.arange(0, len(x), SR / 16000), np.arange(len(x)), x).astype(np.float32)
    segs, _ = _ASR.transcribe(y, language="th")
    heard = "".join(sg.text for sg in segs)
    norm = lambda t: "".join(ch for ch in t if ch.isalnum())  # noqa: E731
    return difflib.SequenceMatcher(None, norm(heard), norm(text)).ratio()


# ---------------------------------------------------------------- ให้เสียงเป็นธรรมชาติ (ไม่แข็งแบบ AI)
ROOM = ("highpass=f=75,lowpass=f=10500,equalizer=f=220:t=q:w=1.2:g=1.5,equalizer=f=6500:t=q:w=2:g=-2,"
        "acompressor=threshold=-22dB:ratio=2.2:attack=8:release=140:makeup=1.5,"
        "aecho=0.85:0.6:18|31:0.10|0.06")


def room_chain(x):
    """อุ่นขึ้น นุ่มขึ้น + ก้องห้องเล็ก ๆ (เหมือนอัดในห้องจริง ไม่แห้งแบบสังเคราะห์)"""
    d = tempfile.mkdtemp()
    src, dst = os.path.join(d, "a.wav"), os.path.join(d, "b.wav")
    with wave.open(src, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", src, "-af", ROOM, dst], check=True)
    return read_wav(dst)


def breath(seed=0, dur=0.32, level=0.05):
    """เสียงหายใจเข้าเบา ๆ ก่อนพูด"""
    rng = np.random.default_rng(seed)
    n = int(SR * dur)
    X = np.fft.rfft(rng.standard_normal(n))
    f = np.fft.rfftfreq(n, 1 / SR)
    X *= np.exp(-((f - 1400) / 900) ** 2) + 0.3 * np.exp(-((f - 3500) / 1200) ** 2)
    y = np.fft.irfft(X, n)
    t = np.arange(n) / n
    y *= np.sin(np.pi * t) ** 1.5
    return (y / (np.abs(y).max() + 1e-9) * level).astype(np.float32)


def room_tone(n, seed=7, level=0.006):
    """บรรยากาศออฟฟิศเบา ๆ: เสียงแอร์ (noise ทุ้ม) + คีย์บอร์ดไกล ๆ เป็นช่วง ๆ — ไม่ให้มีช่วงเงียบสนิท"""
    rng = np.random.default_rng(seed)
    X = np.fft.rfft(rng.standard_normal(n))
    f = np.fft.rfftfreq(n, 1 / SR)
    X /= np.sqrt(np.maximum(f, 20) / 20)  # pink-ish
    X[f > 3000] *= 0.2
    hum = np.fft.irfft(X, n)
    hum = hum / (np.abs(hum).max() + 1e-9) * level
    taps = np.zeros(n, np.float32)
    t = 0.8
    while t < n / SR - 1:
        if rng.random() < 0.55:  # ช่วงพิมพ์ 1–2 วิ
            burst_end = t + rng.uniform(0.8, 1.8)
            while t < burst_end:
                s0 = int(t * SR)
                L = int(0.012 * SR)
                click = rng.standard_normal(L) * np.exp(-np.linspace(0, 9, L))
                taps[s0:s0 + L] += click[: max(0, min(L, n - s0))] * level * rng.uniform(0.6, 1.2)
                t += rng.uniform(0.07, 0.2)
        t += rng.uniform(1.5, 4.0)
    return (hum + taps).astype(np.float32)


BREATH_EMO = {"tired", "worried", "excited", "dramatic", "angry"}


def pitch_shift(x, semitones):
    """ปรับเสียงสูง/ต่ำ โดยคงความเร็วเดิม (ffmpeg asetrate + atempo)"""
    if not semitones:
        return x
    r = 2 ** (semitones / 12)
    d = tempfile.mkdtemp()
    src, dst = os.path.join(d, "a.wav"), os.path.join(d, "b.wav")
    with wave.open(src, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", src, "-af",
                    f"asetrate={SR * r:.0f},aresample={SR},atempo={1 / r:.4f}", dst], check=True)
    return read_wav(dst)


def f5_ref(spec):
    from huggingface_hub import hf_hub_download
    return hf_hub_download("VIZINTZOR/F5-TTS-THAI", spec["repo_file"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan", required=True)
    ap.add_argument("--out-plan", required=True)
    ap.add_argument("--out-audio", required=True)
    ap.add_argument("--me-ref")
    ap.add_argument("--me-ref-text")
    ap.add_argument("--me-speed", type=float, default=0.9)
    ap.add_argument("--me-refs", default=os.path.join(HERE, "..", "assets", "me", "voice", "me-refs.json"), help='JSON {"calm": {"wav": ..., "text": ...}, "excited": ..., "happy": ...} เสียงต้นแบบตามอารมณ์')
    ap.add_argument("--takes", type=int, default=2, help="สร้างเสียงโคลนกี่แบบต่อประโยค แล้วเลือกแบบที่ตรงบทที่สุด")
    ap.add_argument("--plain", action="store_true", help="ปิดการปรับให้เป็นธรรมชาติ (ไม่ใส่ก้องห้อง/หายใจ/บรรยากาศ)")
    ap.add_argument("--cache", help="โฟลเดอร์เก็บเสียงรายประโยค (รันซ้ำไม่ต้องสร้างใหม่ + ส่งให้เจ้าของช่องฟังทีละประโยค)")
    a = ap.parse_args()
    plan = json.load(open(a.plan, encoding="utf-8"))
    new = copy.deepcopy(plan)
    clone = None
    refs = json.load(open(a.me_refs, encoding="utf-8")) if a.me_refs else None
    if refs:  # path ใน me-refs.json นับจากโฟลเดอร์ของไฟล์ json
        base = os.path.dirname(os.path.abspath(a.me_refs))
        for r in refs.values():
            if not os.path.isabs(r["wav"]):
                r["wav"] = os.path.join(base, r["wav"])
    if refs and not a.me_ref:
        a.me_ref, a.me_ref_text = refs["calm"]["wav"], refs["calm"]["text"]
    cache = a.cache
    if cache:
        os.makedirs(cache, exist_ok=True)
    import hashlib
    tmp = tempfile.mkdtemp(prefix="vo-")
    placed = []  # (เวลาเริ่มในคลิป, เสียง)
    shift = 0.0
    for si, sc in enumerate(new["scenes"]):
        old_start, old_end = sc["start"], sc["end"]
        sc["start"] = old_start + shift
        cursor = None
        for di, dg in enumerate(sc.get("dialog", [])):
            spk = dg.get("speaker", "me")
            text = dg.get("say") or plain(dg["text"])
            emo = dg.get("emo", "calm")
            use_clone = (spk == "me" and a.me_ref) or spk in F5_VOICES
            key = hashlib.md5(f"{spk}|{text}|{use_clone}|{a.me_speed}|{VOICES.get(spk) or (F5_VOICES[spk]["semitones"] if spk in F5_VOICES and spk != "may" else None)}|{emo}|{dg.get("speed")}|{dg.get("pitch")}|{a.me_refs}|v3|{a.takes}|{a.plain}".encode()).hexdigest()[:10]
            cpath = os.path.join(cache, f"s{si + 1}-{di + 1}-{spk}-{key}.wav") if cache else None
            if dg.get("wav"):  # เสียงจริงที่เจ้าของช่องอัดเอง (path นับจากโฟลเดอร์ของ plan) — ใช้ตรง ๆ ไม่โคลน
                wp = dg["wav"] if os.path.isabs(dg["wav"]) else os.path.join(os.path.dirname(os.path.abspath(a.plan)), dg["wav"])
                audio = trim(read_wav(wp), 0.006)
                audio = audio * (0.7 / max(1e-6, float(np.abs(audio).max())))
            elif cpath and os.path.exists(cpath):
                audio = read_wav(cpath)
            else:
                if use_clone:
                    if clone is None:
                        clone = Clone(a.me_ref, a.me_ref_text)
                    if spk in F5_VOICES:
                        fv = F5_VOICES[spk]
                        sp_, st_ = MAY_EMO.get(emo, (1.0, 2.0))
                        sp_, st_ = sp_ * fv["speed"], st_ - 2.0 + fv["semitones"]  # อิงเมย์ แล้วเลื่อนคีย์ตามตัวละคร
                        x_, sc_ = clone.best(text, takes=a.takes, speed=sp_, ref=f5_ref(fv), ref_text=fv["text"])
                        audio = pitch_shift(x_, st_)
                    elif refs:
                        rk, sp_, st_ = ME_EMO.get(emo, ME_EMO["calm"])
                        sp_ *= float(dg.get("speed", 1.0))      # ปรับต่อบรรทัดได้: "speed": 1.1
                        st_ += float(dg.get("pitch", 0))        # "pitch": +1 = สูงขึ้น 1 คีย์ / -1 = ต่ำลง
                        r_ = refs.get(rk) or refs["calm"]
                        x_, sc_ = clone.best(text, takes=a.takes, speed=sp_, ref=r_["wav"], ref_text=r_["text"])
                        audio = pitch_shift(x_, st_)
                    else:
                        audio = clone.line(text, speed=a.me_speed)
                else:
                    v, r, p = VOICES.get(spk, VOICES["me"])
                    dr, dp = EDGE_EMO.get(emo, (0, 0))
                    r = f"{int(r.rstrip('%')) + dr:+d}%"
                    p = f"{int(p.rstrip('Hz')) + dp:+d}Hz"
                    audio = edge_line(text, v, r, p, os.path.join(tmp, f"{si}-{di}.mp3"))
                if not a.plain:
                    audio = room_chain(audio)
                if cpath:
                    with wave.open(cpath, "wb") as w:
                        w.setnchannels(1)
                        w.setsampwidth(2)
                        w.setframerate(SR)
                        w.writeframes((np.clip(audio, -1, 1) * 32767).astype(np.int16).tobytes())
            dur = len(audio) / SR
            at = dg["at"] if cursor is None else max(dg["at"], cursor)
            if cursor is not None:
                at = cursor
            dg["at"] = round(at, 2)
            dg["until"] = round(at + DOTS + dur + HOLD, 2)
            n_units = len(parse_dialog(dg["text"]))
            dg["cps"] = round(n_units / max(0.4, dur * 0.92), 2)
            gap = GAP + (0.12 * ((si * 7 + di * 3) % 5) / 4 if not a.plain else 0)  # เว้นจังหวะไม่เท่ากันเป๊ะ
            cursor = dg["until"] + gap
            placed.append((sc["start"] + at + DOTS, audio))
            if not a.plain and emo in BREATH_EMO:
                b = breath(seed=si * 31 + di, level=0.045 if emo != "tired" else 0.06)
                placed.append((max(0.0, sc["start"] + at + DOTS - 0.34), b))
            print(f"ฉาก {si + 1} {spk:5s} {emo:8s} {dur:4.1f} วิ  {text}")
        fxs = sc.get("fx", [])
        cheers = [f for f in fxs if f["type"] == "cheers"]
        if cheers and cursor is not None:  # ฉากฉลอง: เริ่มหลังฟองสุดท้ายจบ (เสียงพากย์ยาวขึ้น ต้องเลื่อนตาม)
            T = round(sc["dialog"][-1]["until"], 2)
            d0 = cheers[0]["at"]
            for f in fxs:
                f["at"] = round(T + (f["at"] - d0), 2)
            if sc.get("team_pop"):
                sc["team_pop"]["at"] = round(T - 0.55, 2)
            for c in sc.get("cards", []):
                if "until" in c:
                    c["until"] = T
        need = (cursor - GAP + 0.25) if cursor is not None else (old_end - old_start)
        for c in sc.get("cards", []):
            need = max(need, c.get("at", 0) + 1.2)
        for fx in sc.get("fx", []):  # เอฟเฟกต์ฉลองต้องเล่นจบในฉาก
            need = max(need, fx["at"] + fx.get("dur", 2.4))
        length = max(old_end - old_start, need)
        sc["end"] = round(sc["start"] + length, 2)
        shift = sc["end"] - old_end
    new["duration"] = round(new["scenes"][-1]["end"], 2)
    track = np.zeros(int((new["duration"] + 1) * SR), np.float32)
    for t0, au in placed:
        s = int(t0 * SR)
        track[s:s + len(au)] += au[: len(track) - s]
    peak = np.abs(track).max() + 1e-9
    track = track / peak * 0.89
    if not a.plain:
        track += room_tone(len(track))
    with wave.open(a.out_audio, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((track[: int(new["duration"] * SR)] * 32767).astype(np.int16).tobytes())
    json.dump(new, open(a.out_plan, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"เสร็จ: {a.out_audio} · {a.out_plan} · ยาว {new['duration']} วิ")


if __name__ == "__main__":
    main()
