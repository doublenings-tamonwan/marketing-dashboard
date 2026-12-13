from PIL import Image,ImageOps,ImageDraw,ImageFont,ImageFilter
FD='/home/user/marketing-dashboard/office/assets/fonts/'
def F(n,s): return ImageFont.truetype(FD+n,s)
W,H=1080,1920;PINK='#e64980'
def fit(p,fx=0.5,fy=0.5,zoom=1.0):
    im=ImageOps.exif_transpose(Image.open(p)).convert('RGB');w,h=im.size
    s=max(W/w,H/h)*zoom;im=im.resize((int(w*s),int(h*s)),Image.LANCZOS)
    x=int((im.width-W)*fx);y=int((im.height-H)*fy);return im.crop((x,y,x+W,y+H))
def text(im,xy,t,f,fill='white',sw=0,sc='black',anchor='mm',shadow=True):
    if shadow:
        sh=Image.new('RGBA',im.size,(0,0,0,0));d=ImageDraw.Draw(sh);d.text((xy[0]+4,xy[1]+6),t,font=f,fill=(0,0,0,150),anchor=anchor);sh=sh.filter(ImageFilter.GaussianBlur(8));im.paste(sh,(0,0),sh)
    ImageDraw.Draw(im).text(xy,t,font=f,fill=fill,anchor=anchor,stroke_width=sw,stroke_fill=sc)
def pill(im,xy,t,f,bg=PINK,fg='white'):
    d=ImageDraw.Draw(im);b=d.textbbox((0,0),t,font=f);w=b[2]-b[0]+60;h=b[3]-b[1]+34;x,y=xy
    d.rounded_rectangle([x-w/2,y-h/2,x+w/2,y+h/2],h/2,fill=bg);d.text((x,y),t,font=f,fill=fg,anchor='mm')
def grad(im,top=True,a=110,hh=700):
    g=Image.new('L',(1,hh));[g.putpixel((0,i),int(a*(1-i/hh))) for i in range(hh)];g=g.resize((W,hh))
    blk=Image.new('RGB',(W,hh),'black')
    if top: im.paste(blk,(0,0),g)
    else: im.paste(blk,(0,H-hh),g.transpose(Image.FLIP_TOP_BOTTOM))
# A: หน้าว้าว
a=fit('fx_8362.jpg',0.55,0.35,1.12);grad(a)
text(a,(540,250),'คามิโคจิ',F('Kanit-Bold.ttf',150));text(a,(540,420),'วันเดียวจบ',F('Kanit-Bold.ttf',120))
pill(a,(540,580),'ไปยังไง? เซฟไว้เลย',F('Kanit-SemiBold.ttf',54));a.save('cover-A.jpg',quality=93)
# B: บนสะพาน
b=fit('fx_8508b.jpg',0.62,0.45,1.15);grad(b)
pill(b,(540,200),'ญี่ปุ่น · ทาคายามะ',F('Kanit-SemiBold.ttf',48),'white',PINK)
text(b,(540,370),'คามิโคจิ',F('Kanit-Bold.ttf',150));text(b,(540,530),'วันเดียวจบ',F('Kanit-Bold.ttf',110))
b.save('cover-B.jpg',quality=93)
# C: มินิมอล + การ์ดแผนที่เล็ก
c=fit('fx_8482.jpg',0.35,0.45,1.1);grad(c,a=90,hh=600)
text(c,(540,260),'คามิโคจิ วันเดียวจบ',F('Kanit-Bold.ttf',96))
mp=Image.open('map-card-final.png').crop((70,420,1010,1500)).resize((470,540),Image.LANCZOS)
m=Image.new('L',mp.size,0);ImageDraw.Draw(m).rounded_rectangle([0,0,mp.width-1,mp.height-1],30,fill=255)
mp=mp.rotate(-5,expand=True,resample=Image.BICUBIC,fillcolor=(0,0,0));m=m.rotate(-5,expand=True,resample=Image.BICUBIC)
sh=Image.new('RGBA',c.size,(0,0,0,0));sh.paste((0,0,0,110),(560+10,1280+14),m);sh=sh.filter(ImageFilter.GaussianBlur(14));c.paste(sh,(0,0),sh)
c.paste(mp,(560,1280),m);c.save('cover-C.jpg',quality=93)
sheet=Image.new('RGB',(3*540+40,960),'white')
for i,n in enumerate('ABC'): sheet.paste(Image.open(f'cover-{n}.jpg').resize((540,960)),(i*560,0))
d=ImageDraw.Draw(sheet)
for i,n in enumerate('ABC'): d.rounded_rectangle([i*560+12,880,i*560+80,948],14,fill=PINK);d.text((i*560+46,914),n,font=F('Kanit-Bold.ttf',44),fill='white',anchor='mm')
sheet.save('covers.jpg',quality=88)
