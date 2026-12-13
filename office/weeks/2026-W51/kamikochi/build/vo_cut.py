import subprocess,numpy as np,json
SR=48000
a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','vo/raw.wav','-f','f32le','-ac','1','-ar','48000','-'],capture_output=True).stdout,np.float32)
P=[(1.52,4.28,.35),(4.72,7.75,.3),(8.25,9.95,.2),(10.35,13.15,.3),(13.55,16.35,.25),(16.75,19.85,.55),
   (20.25,22.45,.3),(23.25,25.68,.2),(25.92,28.15,.4),(29.15,33.95,.3),(34.35,37.55,.25),(38.35,39.05,.45),
   (39.85,42.15,.15),(42.25,45.35,.35),(45.75,47.45,0)]
out=[np.zeros(int(.25*SR),np.float32)];t=.25;marks=[]
for s,e,g in P:
  x=a[int(s*SR):int(e*SR)].copy();f=int(.02*SR);x[:f]*=np.linspace(0,1,f);x[-f:]*=np.linspace(1,0,f)
  marks.append((round(t,3),round(t+len(x)/SR,3)));out.append(x);t+=len(x)/SR
  out.append(np.zeros(int(g*SR),np.float32));t+=g
out.append(np.zeros(int(1.2*SR),np.float32))
y=np.concatenate(out);y.astype(np.float32).tofile('vo/cut.f32')
json.dump(marks,open('vo/marks.json','w'))
print(len(y)/SR);print(marks)
