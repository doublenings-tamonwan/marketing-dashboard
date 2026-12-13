import math,sys
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageOps
FD='/home/user/marketing-dashboard/office/assets/fonts/'
def F(n,s): return ImageFont.truetype(FD+n,s)
W,H=1080,1920;FPS=30;N=int(3.0*FPS)
bg=ImageOps.fit(ImageOps.exif_transpose(Image.open('src/079.jpg')).convert('RGB'),(W,H)).filter(ImageFilter.GaussianBlur(18))
bg=Image.blend(bg,Image.new('RGB',(W,H),'#fff4f7'),0.35)
PINK='#e64980';INK='#2b2b2b';CREAM='#fffaf3'
# card
CX0,CY0,CX1,CY1=70,420,1010,1500
pts={'T':(230,1080),'H':(640,820),'K':(860,1180)}
def lerp(a,b,t): return (a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t)
def curve(a,b,bend,t):
    m=((a[0]+b[0])/2,(a[1]+b[1])/2);dx,dy=b[0]-a[0],b[1]-a[1];L=math.hypot(dx,dy)
    c=(m[0]-dy/L*bend,m[1]+dx/L*bend)
    return ((1-t)**2*a[0]+2*(1-t)*t*c[0]+t*t*b[0],(1-t)**2*a[1]+2*(1-t)*t*c[1]+t*t*b[1])
seg=[('T','H',-60),('H','K',-50)]
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def mountain(d,x,y,s,col):
    d.polygon([(x-s,y),(x,y-s*1.1),(x+s,y)],fill=col)
    d.polygon([(x-s*0.32,y-s*0.75),(x,y-s*1.1),(x+s*0.32,y-s*0.75),(x+s*0.12,y-s*0.68),(x,y-s*0.8),(x-s*0.14,y-s*0.66)],fill='white')
def bus(d,x,y):
    d.rounded_rectangle([x-34,y-24,x+34,y+18],10,fill=PINK);d.rectangle([x-26,y-16,x+26,y-2],fill='white')
    d.ellipse([x-24,y+10,x-10,y+24],fill=INK);d.ellipse([x+10,y+10,x+24,y+24],fill=INK)
def pill(d,xy,txt,f,fill,fg):
    b=d.textbbox((0,0),txt,font=f);w=b[2]-b[0]+44;h=b[3]-b[1]+26;x,y=xy
    d.rounded_rectangle([x-w/2,y-h/2,x+w/2,y+h/2],h/2,fill=fill);d.text((x,y),txt,font=f,fill=fg,anchor='mm')
for i in range(N):
    t=min(i/FPS/0.75,3.99)
    im=bg.copy();d=ImageDraw.Draw(im)
    a=ease(t/0.35)
    # card with slide-up
    oy=int((1-a)*120)
    sh=Image.new('RGBA',(W,H),(0,0,0,0));sd=ImageDraw.Draw(sh);sd.rounded_rectangle([CX0+8,CY0+18+oy,CX1+8,CY1+18+oy],46,fill=(0,0,0,60))
    im.paste(sh.filter(ImageFilter.GaussianBlur(14)),(0,0),sh.filter(ImageFilter.GaussianBlur(14)))
    d=ImageDraw.Draw(im)
    d.rounded_rectangle([CX0,CY0+oy,CX1,CY1+oy],46,fill=CREAM,outline=PINK,width=6)
    d.text((W/2,CY0+80+oy),'ไปคามิโคจิยังไง?',font=F('Kanit-Bold.ttf',72),fill=PINK,anchor='mm')
    d.text((W/2,CY0+160+oy),'นั่งบัส Nohi จากทาคายามะ',font=F('Kanit-Medium.ttf',40),fill=INK,anchor='mm')
    # mountains deco
    for (x,y,s) in [(470,1000,70),(560,1010,50),(780,960,80),(900,1000,55),(380,1240,55)]:
        mountain(d,x,y+oy,s,'#cfe3d4')
    # route progress
    p1=ease((t-0.5)/1.1); p2=ease((t-1.8)/0.9)
    for (a_,b_,bend),p in zip(seg,[p1,p2]):
        A,B=pts[a_],pts[b_]
        # dashed base
        for k in range(0,40,2):
            q0=curve(A,B,bend,k/40);q1=curve(A,B,bend,(k+1)/40)
            d.line([(q0[0],q0[1]+oy),(q1[0],q1[1]+oy)],fill='#e8c9d4',width=8)
        if p>0:
            L=[curve(A,B,bend,k/60*p) for k in range(61)]
            d.line([(x,y+oy) for x,y in L],fill=PINK,width=12,joint='curve')
    # bus position
    if t<0.5: bp=pts['T']
    elif p2<=0: bp=curve(pts['T'],pts['H'],-60,p1)
    else: bp=curve(pts['H'],pts['K'],-50,p2)
    # stops
    names={'T':('ทาคายามะ',(0,70)),'H':('ฮิรายุออนเซ็น',(0,-115)),'K':('คามิโคจิ',(0,80))}
    shown={'T':t>0.3,'H':p1>=0.98,'K':p2>=0.98}
    for k,(x,y) in pts.items():
        r=26 if shown[k] else 18
        d.ellipse([x-r,y-r+oy,x+r,y+r+oy],fill='white',outline=PINK if shown[k] else '#d9a5b8',width=8)
        if shown[k]:
            nm,(dx,dy)=names[k]
            pill(d,(x+dx,y+dy+oy),nm,F('Kanit-Bold.ttf',40),PINK if k!='T' else INK,'white')
    bus(d,bp[0],bp[1]-46+oy)
    if p1>=0.98: d.text((640,635+oy),'เปลี่ยนรถที่นี่',font=F('Kanit-Medium.ttf',32),fill=PINK,anchor='mm')
    # time labels
    if p1>0.6: pill(d,(330,860+oy),'~1 ชม.',F('Kanit-Bold.ttf',38),'white',PINK)
    if p2>0.6: pill(d,(905,960+oy),'~25 นาที',F('Kanit-Bold.ttf',38),'white',PINK)
    # bottom facts
    if t>2.8:
        f=ease((t-2.8)/0.4);yy=1390+oy+int((1-f)*30)
        d.text((W/2,yy-20),'รวม ~1.5 ชม. · ไป-กลับ 5,800 เยน',font=F('Kanit-Bold.ttf',44),fill=INK,anchor='mm')
        d.text((W/2,yy+36),'(ราคาปี 2026)',font=F('Kanit-Medium.ttf',32),fill='#888',anchor='mm')
    im.save(f'map3/f{i:03d}.png')
