import math,sys,os
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageOps
FD='/home/user/marketing-dashboard/office/assets/fonts/'
def F(n,s): return ImageFont.truetype(FD+n,s)
W,H=1080,1920;FPS=30;N=int(4.0*FPS)
PINK='#e64980';INK='#2b2b2b';CREAM='#fffaf3'
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def ph(n,size): return ImageOps.fit(ImageOps.exif_transpose(Image.open(f'src/{n}.jpg')).convert('RGB'),size)
def pill(d,xy,txt,f,fill,fg,anchor='mm'):
    b=d.textbbox((0,0),txt,font=f);w=b[2]-b[0]+44;h=b[3]-b[1]+26;x,y=xy
    d.rounded_rectangle([x-w/2,y-h/2,x+w/2,y+h/2],h/2,fill=fill);d.text((x,y),txt,font=f,fill=fg,anchor='mm')
def bus(d,x,y,c=PINK):
    d.rounded_rectangle([x-34,y-24,x+34,y+18],10,fill=c);d.rectangle([x-26,y-16,x+26,y-2],fill='white')
    d.ellipse([x-24,y+10,x-10,y+24],fill=INK);d.ellipse([x+10,y+10,x+24,y+24],fill=INK)

# B: เส้นทางแนวตั้ง แบบป้ายสายรถ
def B(t):
    im=ph('060',(W,H)).filter(ImageFilter.GaussianBlur(20));im=Image.blend(im,Image.new('RGB',(W,H),'white'),0.55)
    d=ImageDraw.Draw(im);a=ease(t/0.35)
    x0=int(-300*(1-a))
    d.rounded_rectangle([90+x0,300,990+x0,1560],40,fill='white')
    d.rectangle([90+x0,300,990+x0,440],fill=PINK);d.rounded_rectangle([90+x0,300,990+x0,360],40,fill=PINK)
    d.text((540+x0,372),'เส้นทางไปคามิโคจิ',font=F('Kanit-Bold.ttf',64),fill='white',anchor='mm')
    X=300+x0;ys=[600,960,1320]
    names=[('ทาคายามะ','Nohi Bus Center ข้างสถานี'),('ฮิรายุออนเซ็น','เปลี่ยนรถที่นี่'),('คามิโคจิ','ลานบัสคามิโคจิ')]
    durs=['~1 ชม.','~25 นาที']
    d.line([(X,ys[0]),(X,ys[2])],fill='#eee',width=22)
    p=ease((t-0.4)/2.2)
    yb=ys[0]+(ys[2]-ys[0])*p
    d.line([(X,ys[0]),(X,yb)],fill=PINK,width=22)
    for i,y in enumerate(ys):
        on=yb>=y-2
        d.ellipse([X-36,y-36,X+36,y+36],fill='white',outline=PINK if on else '#ccc',width=12)
        d.text((X+80,y-26),names[i][0],font=F('Kanit-Bold.ttf',58),fill=INK if on else '#bbb',anchor='lm')
        d.text((X+80,y+34),names[i][1],font=F('Kanit-Medium.ttf',36),fill='#888' if on else '#ccc',anchor='lm')
    for i,dur in enumerate(durs):
        ym=(ys[i]+ys[i+1])/2
        if yb>ym: pill(d,(X-120 if False else X+200,ym),'🚌 '+dur if False else dur,F('Kanit-Bold.ttf',40),'#fde3ec',PINK)
    bus(d,X,yb)
    if t>2.8:
        f=ease((t-2.8)/0.4)
        d.text((540+x0,1470+int(20*(1-f))),'รวม ~1.5 ชม. · ไป-กลับ 5,800 เยน (ราคาปี 2026)',font=F('Kanit-Bold.ttf',36),fill=INK,anchor='mm')
    return im

# C: สแครปบุ๊ก รูปโพลารอยด์ 3 จุด
def C(t):
    im=Image.new('RGB',(W,H),'#f6efe4');d=ImageDraw.Draw(im)
    for y in range(0,H,60): d.line([(0,y),(W,y)],fill='#ece3d4',width=2)
    d.text((540,250),'คามิโคจิ ไปยังไง?',font=F('Mali-Bold.ttf',80),fill=PINK,anchor='mm')
    spots=[('017',(300,640),-6,'ทาคายามะ'),('055',(760,1000),5,'ฮิรายุ (เปลี่ยนรถ)'),('077',(330,1400),-4,'คามิโคจิ')]
    durs=[('~1 ชม.',(640,740)),('~25 นาที',(700,1300))]
    # dashed route
    pts=[s[1] for s in spots]
    for i in range(2):
        p=ease((t-0.6-i*1.0)/0.8)
        A,Bp=pts[i],pts[i+1]
        n=int(24*p)
        for k in range(0,n,2):
            q0=(A[0]+(Bp[0]-A[0])*k/24,A[1]+(Bp[1]-A[1])*k/24);q1=(A[0]+(Bp[0]-A[0])*(k+1)/24,A[1]+(Bp[1]-A[1])*(k+1)/24)
            d.line([q0,q1],fill=PINK,width=10)
        if p>0.7: pill(d,durs[i][1],durs[i][0],F('Mali-Bold.ttf',40),'white',PINK)
    for i,(n,(cx,cy),rot,lab) in enumerate(spots):
        s=ease((t-0.1-i*1.0)/0.35)
        if s<=0: continue
        card=Image.new('RGBA',(400,470),(0,0,0,0));cd=ImageDraw.Draw(card)
        cd.rectangle([0,0,399,469],fill='white');card.paste(ph(n,(360,360)),(20,20))
        cd.text((200,420),lab,font=F('Mali-Bold.ttf',34),fill=INK,anchor='mm')
        sc=0.6+0.4*s;card=card.resize((int(400*sc),int(470*sc))).rotate(rot,expand=True,resample=Image.BICUBIC)
        shd=Image.new('RGBA',card.size,(0,0,0,0));shd.paste((0,0,0,70),(0,0),card);shd=shd.filter(ImageFilter.GaussianBlur(10))
        im.paste(shd,(cx-card.width//2+8,cy-card.height//2+12),shd);im.paste(card,(cx-card.width//2,cy-card.height//2),card)
        d=ImageDraw.Draw(im);d.rectangle([cx-50,cy-card.height//2-14,cx+50,cy-card.height//2+22],fill='#f8c9d8')
    d=ImageDraw.Draw(im)
    if t>3.0:
        d.text((540,1760),'รวม ~1.5 ชม. · ไป-กลับ 5,800 เยน (ราคาปี 2026)',font=F('Mali-Bold.ttf',36),fill=INK,anchor='mm')
    return im

# D: ป้ายไฟบอกสายรถแบบญี่ปุ่น บนรูปจริง
def D(t):
    im=ph('060',(W,H));im=Image.blend(im,Image.new('RGB',(W,H),'black'),0.35);d=ImageDraw.Draw(im)
    a=ease(t/0.3)
    y0=700;bx0,bx1=60,1020
    d.rounded_rectangle([bx0,y0-int(40*(1-a)),bx1,y0+470],30,fill='#111',outline='#555',width=6)
    LED='#ffa31a'
    msgs=['ทาคายามะ → ฮิรายุ  ~1 ชม.','ฮิรายุ → คามิโคจิ  ~25 นาที','รวม ~1.5 ชม. · ไป-กลับ ¥5,800']
    for i,m in enumerate(msgs):
        p=(t-0.4-i*0.9)/0.5
        if p<=0: continue
        f=F('Kanit-Bold.ttf',54 if i<2 else 46)
        txt=m[:max(1,int(len(m)*min(1,p)))]
        y=y0+90+i*130
        d.text((bx0+60,y),txt,font=f,fill=LED,anchor='lm')
    # dot matrix overlay
    ov=Image.new('RGBA',(W,H),(0,0,0,0));od=ImageDraw.Draw(ov)
    for yy in range(y0+20,y0+460,8): od.line([(bx0+10,yy),(bx1-10,yy)],fill=(0,0,0,90),width=3)
    im.paste(ov,(0,0),ov);d=ImageDraw.Draw(im)
    pill(d,(540,y0-90),'ไปคามิโคจิ นั่งบัส Nohi',F('Kanit-Bold.ttf',56),PINK,'white')
    if t>3.0: d.text((540,y0+540),'(ราคาปี 2026 · เปลี่ยนรถที่ฮิรายุ)',font=F('Kanit-Medium.ttf',36),fill='white',anchor='mm')
    return im

for name,fn in [('B',B),('C',C),('D',D)]:
    os.makedirs(f'alt{name}',exist_ok=True)
    for i in range(N): fn(i/FPS).save(f'alt{name}/f{i:03d}.png')
