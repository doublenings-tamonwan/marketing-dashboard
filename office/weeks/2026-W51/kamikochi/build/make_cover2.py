exec(open('cover.py').read().split('# A:')[0])
def spaced(im,xy,t,f,fill,sp,shadow=True):
    d=ImageDraw.Draw(im);ws=[d.textlength(c,font=f) for c in t];tot=sum(ws)+sp*(len(t)-1);x=xy[0]-tot/2
    for c,w in zip(t,ws):
        text(im,(x+w/2,xy[1]),c,f,fill,shadow=shadow);x+=w+sp
def style(im,s):
    if s==1:  # นิตยสาร: Playfair Italic ขาวครีม + ป้ายชมพู
        text(im,(540,300),'Kamikochi',F('PlayfairDisplay-Italic.ttf',190),'#FFF8EC')
        pill(im,(540,470),'วันเดียวจบ ไปยังไง?',F('Mali-Bold.ttf',56),'#F7A8C4','#5A1030')
    elif s==2:  # ตัวพิมพ์ใหญ่ห่าง ๆ สีเหลืองพาสเทล (เข้ากับกระเป๋า)
        spaced(im,(540,300),'KAMIKOCHI',F('Fraunces-Bold.ttf',118),'#FFE7A0',10)
        d=ImageDraw.Draw(im);d.line([(330,410),(750,410)],fill='#FFE7A0',width=4)
        text(im,(540,480),'วันเดียวจบ · ญี่ปุ่น',F('Kanit-Medium.ttf',60),'white')
    elif s==3:  # ลายมือ น่ารัก ชมพูขอบขาว
        text(im,(540,300),'Kamikochi',F('DancingScript-Bold.ttf',210),'#FF7FA8',sw=8,sc='white')
        text(im,(540,480),'วันเดียวจบ',F('Mali-Bold.ttf',80),'white',sw=4,sc='#FF7FA8')
out=[]
for s in (1,2,3):
    for nm,(p,fx,fy,z) in {'B':('fx_8508b.jpg',0.62,0.45,1.15),'A':('fx_8362.jpg',0.55,0.35,1.12)}.items():
        im=fit(p,fx,fy,z);grad(im,a=100);style(im,s);fn=f'cover2-{nm}{s}.jpg';im.save(fn,quality=93);out.append(fn)
sheet=Image.new('RGB',(3*400+40,2*711+20),'white');d=ImageDraw.Draw(sheet)
for i,s in enumerate((1,2,3)):
    for j,nm in enumerate('BA'):
        x,y=i*420,j*731;sheet.paste(Image.open(f'cover2-{nm}{s}.jpg').resize((400,711)),(x,y))
        d.rounded_rectangle([x+10,y+640,x+90,y+700],12,fill=PINK);d.text((x+50,y+670),f'{nm}{s}',font=F('Kanit-Bold.ttf',38),fill='white',anchor='mm')
sheet.save('covers2.jpg',quality=88)
