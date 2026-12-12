from PIL import Image, ImageDraw, ImageFont
import glob
F=['/usr/share/fonts/opentype/tlwg/Loma.otf']
fp=F[0]; f=ImageFont.truetype(fp,22); fs=ImageFont.truetype(fp,18); fb=ImageFont.truetype(fp,28)
P=50; X0=120; Y0=150  # pitch px
W=X0+20*P+380; H=Y0+14*P+330
im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
rows='ABCDEFGHIJKLMN'
def c(col,row): return (X0+(col-1)*P, Y0+rows.index(row)*P)
# cut zone
d.rectangle([X0+16*P-P//2+P//2, Y0-P, X0+19*P+P, Y0+13*P+P], fill=(255,225,225))
d.text((X0+16.6*P, Y0-P-40),"ห้ามใช้ 17–20 (จะตัดทิ้ง)",font=fs,fill='red')
for i in range(20):
  d.text((X0+i*P-8,Y0-45),str(i+1),font=fs,fill='gray')
for j,r in enumerate(rows): d.text((X0-55,Y0+j*P-12),r,font=fs,fill='gray')
for i in range(1,21):
  for r in rows:
    x,y=c(i,r); d.ellipse([x-6,y-6,x+6,y+6],outline=(150,150,150),width=2)
# new holes
for r in 'AN':
  x,y=c(17.5,r); d.ellipse([x-16,y-16,x+16,y+16],outline='black',width=3)
d.text((X0+16*P,Y0+14*P),"รูยึดใหม่ (เจาะทีหลัง)",font=fs,fill='black')
def bus(a,b,r,col,label):
  (x1,y),(x2,_)=c(a,r),c(b,r); d.line([x1,y,x2,y],fill=col,width=9)
def block(pins,r,col,names,below):
  xs=[c(p,r)[0] for p in pins]; y=c(pins[0],r)[1]
  oy=30 if below else -30
  d.rectangle([xs[0]-40,y-22+(10 if below else -10),xs[-1]+40,y+22+(10 if below else -10)],outline=col,width=4)
  for p,n in zip(pins,names):
    x,_=c(p,r); d.ellipse([x-9,y-9,x+9,y+9],fill=col)
    ty=y+50 if below else y-75
    d.text((x-30,ty),n,font=fs,fill=col)
red=(200,0,0); org=(230,120,0); blk=(30,30,30); blu=(0,90,200); grn=(0,140,60)
# back wires
bus(3,7,'N',red,''); bus(10,12,'N',org,''); bus(3,7,'A',blk,'')
block([3,5,7],'N',red,['BUS+ IN','ไป buck','ไป E-stop'],True)
for p_,n_ in [(10,'MOT+ IN (จาก E-stop)'),(12,'MOT+ OUT (ไป buck)')]:
  x_,y_=c(p_,'N'); d.ellipse([x_-11,y_-11,x_+11,y_+11],fill=org); d.text((x_-40,y_+50+(30 if p_==12 else 0)),n_,font=fs,fill=org)
x_,y_=c(10,'N'); d.text((x_-40,y_+115),"ไม่มีขั้วสกรู: บัดกรีสายตรงลงรู N10 / N12",font=fs,fill=org)
block([3,5,7],'A',blk,['GND','GND','GND'],False)
def jumper(a,b,col):
  d.line([*c(*a),*c(*b)],fill=col,width=5)
def res(a,b,label,col):
  (x1,y1),(x2,y2)=c(*a),c(*b); d.line([x1,y1,x2,y2],fill=col,width=4)
  my=(y1+y2)//2; d.rectangle([x1-14,my-38,x1+14,my+38],fill=(240,220,170),outline=col,width=3)
  d.text((x1+20,my-12),label,font=f,fill=col)
jumper((3,'K'),(3,'N'),red); jumper((3,'A'),(3,'C'),blk)
res((3,'G'),(3,'K'),'30k',blk); res((3,'C'),(3,'G'),'10k',blk)
jumper((10,'K'),(10,'N'),org); jumper((3,'C'),(10,'C'),blk)
res((10,'G'),(10,'K'),'30k',blk); res((10,'C'),(10,'G'),'10k',blk)
for col,lab in [(3,'A ไป GPIO36 (วัดแบต)'),(10,'B ไป GPIO39 (E-stop)')]:
  x,y=c(col,'G'); d.ellipse([x-10,y-10,x+10,y+10],fill=grn)
  x2,_=c(col+2,'G'); d.rectangle([x2-12,y-12,x2+12,y+12],fill=grn); d.line([x+10,y,x2-12,y],fill=grn,width=6)
  d.text((x2+20,y-40),"ขาก้าง "+lab,font=fs,fill=grn)
d.text((X0,0),"Power board — มองจากด้านหน้า (ด้านใส่ชิ้นส่วน)",font=fb,fill='black')
ly=Y0+14*P+150
for t,cl in [("เส้นหนา = ลวดเปลือย 16 AWG ด้านหลัง (ไฟแรง 10 A) ห้ามใช้แค่ตะกั่ว",blk),
  ("แดง BUS+ : N3–N5–N7 ถึงกัน · ส้ม MOT+ : N10–N12 ถึงกัน (บัดกรีสายตรง ไม่ใช้ขั้วสกรู) · ดำ GND : A3–A5–A7 ถึงกัน",blk),
  ("R ตั้ง/นอนตามแนวตั้ง: 30k จาก K ไป G, 10k จาก G ไป C · สายเชื่อม K3–N3, K10–N10, C3–A3, C3–C10 (ด้านหลัง)",blk),
  ("จุด G3 / G10 = จุดกลางตัวแบ่ง เชื่อมไปขาก้าง G5 / G12 · BUS+ กับ MOT+ ต้องไม่ถึงกัน",red)]:
  d.text((X0-60,ly),t,font=fs,fill=cl); ly+=40
im.save('/tmp/pb/power_board_layout.png')
