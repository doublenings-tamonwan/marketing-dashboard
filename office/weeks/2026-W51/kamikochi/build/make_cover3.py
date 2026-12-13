exec(open('cover2.py').read().split('out=[]')[0])
def base(z,fy):
    im=fit('fx_8362.jpg',0.55,fy,z);grad(im,a=120,hh=820);return im
# A1-a: หน้าใหญ่ขึ้น ขยับขึ้น ลดฟ้าว่าง + ป้ายใหญ่ขึ้น
a=base(1.30,0.30)
text(a,(540,270),'Kamikochi',F('PlayfairDisplay-Italic.ttf',200),'#FFF8EC')
pill(a,(540,450),'วันเดียวจบ ไปยังไง?',F('Mali-Bold.ttf',64),'#F7A8C4','#5A1030')
a.save('cover3-a.jpg',quality=93)
# A1-b: + บรรทัดเล็ก JAPAN · TAKAYAMA + ดาววิ้ง
b=base(1.30,0.30)
spaced(b,(540,150),'JAPAN · TAKAYAMA',F('Kanit-Medium.ttf',40),'#FFE3EE',6)
text(b,(540,290),'Kamikochi',F('PlayfairDisplay-Italic.ttf',200),'#FFF8EC')
pill(b,(540,470),'วันเดียวจบ ไปยังไง?',F('Mali-Bold.ttf',64),'#F7A8C4','#5A1030')
d=ImageDraw.Draw(b)
def star(x,y,r,c):
    d.polygon([(x,y-r),(x+r*0.22,y-r*0.22),(x+r,y),(x+r*0.22,y+r*0.22),(x,y+r),(x-r*0.22,y+r*0.22),(x-r,y),(x-r*0.22,y-r*0.22)],fill=c)
star(905,215,34,'#FFF8EC');star(950,275,16,'#F7A8C4');star(150,360,22,'#FFF8EC')
b.save('cover3-b.jpg',quality=93)
sh=Image.new('RGB',(3*540+40,960),'white')
for i,f in enumerate(['cover2-A1.jpg','cover3-a.jpg','cover3-b.jpg']): sh.paste(Image.open(f).resize((540,960)),(i*560,0))
d=ImageDraw.Draw(sh)
for i,l in enumerate(['เดิม','ปรับ 1','ปรับ 2']): d.rounded_rectangle([i*560+12,880,i*560+170,948],14,fill=PINK);d.text((i*560+91,914),l,font=F('Kanit-Bold.ttf',40),fill='white',anchor='mm')
sh.save('covers3.jpg',quality=88)
