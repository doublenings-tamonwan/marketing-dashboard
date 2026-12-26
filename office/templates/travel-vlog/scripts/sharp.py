"""ความคมเต็มความละเอียด: Laplacian variance ต่อเฟรม (gray 1080x1920) · พิมพ์ทุกเฟรมเป็น csv"""
import subprocess, sys, numpy as np
import os
D = os.environ.get("FOOTAGE", "./footage/").rstrip("/") + "/"  # โฟลเดอร์ฟุตเทจ: FOOTAGE=/path/to/drive
def lap(f):
    l = f[1:-1,1:-1]*4-f[:-2,1:-1]-f[2:,1:-1]-f[1:-1,:-2]-f[1:-1,2:]
    return l.var()
for name in sys.argv[1:]:
    w,h=1080,1920
    p=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-i',D+name,'-vf','fps=30,format=gray','-f','rawvideo','-'],stdout=subprocess.PIPE)
    i=0; out=[]
    while True:
        b=p.stdout.read(w*h)
        if len(b)<w*h: break
        f=np.frombuffer(b,np.uint8).reshape(h,w).astype(np.float32)
        out.append((i/30, lap(f))); i+=1
    with open('chk/sharp-'+name.split('.')[0]+'.csv','w') as fo:
        for t,v in out: fo.write(f'{t:.3f},{v:.1f}\n')
    vals=np.array([v for _,v in out])
    print(name, 'frames',len(out),'max',vals.max().round(1),'med',np.median(vals).round(1))
