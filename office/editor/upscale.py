"""ขยายรูปเล็กให้คมขึ้น 4 เท่า ด้วย Real-ESRGAN (ONNX, รันบน CPU)
ใช้: python3 office/editor/upscale.py <model.onnx> <in.jpg> <out.png>
โมเดล: huggingface.co/Meeperomi/RealESRGAN_x4-onnx (RealESRGAN_x4.onnx) — โหลดเก็บไว้ใน scratchpad ไม่ commit
⚠️ AI เติมรายละเอียดเอง: ใช้กับรูปบรรยากาศ/คนได้ แต่ห้ามใช้ขยายรูปสินค้าจนรายละเอียดสินค้าเปลี่ยน"""
import sys
import numpy as np
import onnxruntime as ort
from PIL import Image, ImageOps

def main(model, src, out, tile=192, pad=12):
    s = ort.InferenceSession(model, providers=["CPUExecutionProvider"])
    im = np.asarray(ImageOps.exif_transpose(Image.open(src)).convert("RGB"), dtype=np.float32) / 255.0
    h, w, _ = im.shape
    res = np.zeros((h * 4, w * 4, 3), dtype=np.float32)
    for y in range(0, h, tile):
        for x in range(0, w, tile):
            y0, x0 = max(y - pad, 0), max(x - pad, 0)
            y1, x1 = min(y + tile + pad, h), min(x + tile + pad, w)
            inp = im[y0:y1, x0:x1].transpose(2, 0, 1)[None]
            o = s.run(None, {"input": inp})[0][0].transpose(1, 2, 0)
            ty, tx = (y - y0) * 4, (x - x0) * 4
            th, tw = (min(y + tile, h) - y) * 4, (min(x + tile, w) - x) * 4
            res[y*4:y*4+th, x*4:x*4+tw] = o[ty:ty+th, tx:tx+tw]
    Image.fromarray((np.clip(res, 0, 1) * 255).round().astype(np.uint8)).save(out)
    print("ok", out, res.shape[1], res.shape[0])

if __name__ == "__main__":
    main(*sys.argv[1:4])
