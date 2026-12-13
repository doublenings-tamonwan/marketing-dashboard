import sys,json,os,wave,numpy as np
sys.path.insert(0,'/home/user/marketing-dashboard/office/editor')
os.environ['HF_HUB_DISABLE_XET']='1'
import make_vo as M
V='/home/user/marketing-dashboard/office/assets/me/voice/'
refs=json.load(open(V+'me-refs.json'))
L=[("excited","เดี๋ยวนะ! ซง เฮ เคียว กับ กง ยู"),
("excited","เล่นด้วยกันครั้งแรก!"),
("happy","เรื่อง ทัน ทา ร่า"),
("happy","เพื่อนสมัยเด็ก ไต่เต้าในวงการบันเทิง"),
("calm","แต่เรารู้จักเขามาก่อนแล้วนะ"),
("happy","ซง เฮ เคียว จาก ดีเซนแดนส์ ออฟ เดอะ ซัน"),
("happy","กง ยู จาก ก็อบ ลิน"),
("cute","รู้จักใครก่อน? เม้นมาเลย"),
("happy","กดติดตามไว้ ดูแล้วมาคุยกัน")]
c=M.Clone(V+refs['happy']['wav'],refs['happy']['text'])
out=[]
for i,(emo,t) in enumerate(L):
    r,sp,st=M.ME_EMO[emo]
    x,score=c.best(t,takes=3,good=0.85,speed=sp*1.05,ref=V+refs[r]['wav'],ref_text=refs[r]['text'])
    x=M.pitch_shift(x,st)
    w=wave.open(f'l{i+1}.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(M.SR)
    w.writeframes((np.clip(x,-1,1)*32767).astype(np.int16).tobytes());w.close()
    print(i+1,emo,round(score,2),round(len(x)/M.SR,2),flush=True)
