from PIL import Image, ImageDraw, ImageFont
S=4.0; OX=60; OY=150
W=int(250*S+OX+560); H=int(250*S+OY+120)
im=Image.new("RGB",(W,H),"white"); d=ImageDraw.Draw(im)
import os
F,FB=("C:/Windows/Fonts/LeelawUI.ttf","C:/Windows/Fonts/LeelaUIb.ttf") if os.name=="nt" else ("/usr/share/fonts/opentype/tlwg/Loma.otf","/usr/share/fonts/opentype/tlwg/Loma-Bold.otf")
f=ImageFont.truetype(F,19); fs=ImageFont.truetype(F,16); fb=ImageFont.truetype(FB,28)
def R(x0,y0,x1,y1,fill=None,outline="black",w=2,dash=False):
    a=(OX+x0*S,OY+y0*S,OX+x1*S,OY+y1*S)
    if dash:
        for t in range(int(a[0]),int(a[2]),12): d.line([(t,a[1]),(min(t+6,a[2]),a[1])],fill=outline,width=w); d.line([(t,a[3]),(min(t+6,a[2]),a[3])],fill=outline,width=w)
        for t in range(int(a[1]),int(a[3]),12): d.line([(a[0],t),(a[0],min(t+6,a[3]))],fill=outline,width=w); d.line([(a[2],t),(a[2],min(t+6,a[3]))],fill=outline,width=w)
        if fill: pass
    else: d.rectangle(a,fill=fill,outline=outline,width=w)
def T(x,y,t,font=f,c="black",anchor="mm"): d.text((OX+x*S,OY+y*S),t,font=font,fill=c,anchor=anchor)
d.text((20,15),"WARDEN ชั้นบน v5e (Fusion v106)  มองจากบน หน้าหุ่นอยู่ด้านบน  หน่วย mm",font=fb,fill="black")
d.text((20,55),"ส้ม = ย้าย/ใหม่   เทา = คงที่เดิม   แดงขีด = ห้ามวางของสูง/สิ่งกีดขวาง   ฟ้าอ่อน = พื้นที่เสียบสายที่เว้นไว้",font=f,fill="#444")
d.text((20,85),"XL4015 65x35 รู 61x31 สูง 16 [จริง Joo วัด 2026-12-01] รูเสา Ø3.6 เผื่อ; สกรูฝาปิดช่องกล้อง M3x8",font=f,fill="#444")
# shell inner
R(28.4,10,221.6,242.6,outline="#1f5f8b",w=3); T(125,6,"ผนังหน้าในฝา y 10",fs,"#1f5f8b")
d.line([(OX+25*S,OY+120*S),(OX+225*S,OY+120*S)],fill="#999",width=2); T(222,116,"รอยต่อชั้น y120",fs,"#777","rm")
# obstacles
for a in [(26.1,9,37.5,27),(26,30,37.3,38),(212.5,9,223.9,27),(212.7,30,224,38),(64,108,76,120),(169,108,181,120),(26,206,36.8,218)]:
    R(*a,fill="#f5b7b1",outline="#c0392b")
R(71.6,7.6,178.4,41.5,outline="#c0392b",w=2,dash=True); pass
d.line([(OX+158*S,OY+8*S),(OX+158*S,OY+41.5*S)],fill="#c0392b",width=3)
R(112,98,138,112,fill="#eeeeee",outline="#777"); T(125,105,"W1",fs)
R(190,83,208,93,fill="#eeeeee",outline="#777"); T(199,88,"W3",fs)
R(42,232.6,82,242.6,fill="#dddddd",outline="#777"); T(62,237.6,"พัดลม",fs)
R(97,216,137,236,fill="#dddddd",outline="#777"); T(117,226,"ฟิวส์",fs)
R(168.5,195,201.5,225,outline="#c0392b",dash=True); T(185,210,"E-stop บนฝา z 77 ขึ้นไป",fs,"#c0392b")
# wire-space zones
for a in [(37.6,16,46,51),(111,16,118.7,51),(176,84,193,96),(37.9,125,50.5,150),(121,190,156,204),(157.5,166,202.5,174),(136,147,146,161),(179,147,182,161),(186,118,200,126)]:
    R(*a,fill="#d6eaf8",outline="#aed6f1",w=1)
# parts
O="#f0a35e"; G="#c8c8c8"
for (cx,cy) in [(100,77),(150,77)]:
    R(cx-4,cy-4,cx+4,cy+4,fill="#f5b7b1",outline="#c0392b")
T(100,66,"เสาฝา Ø8",fs,"#c0392b"); T(150,66,"เสาฝา Ø8",fs,"#c0392b")
R(92.2,17.2,97.8,22.8,fill="#f5b7b1",outline="#c0392b")
R(46,16,111,51,fill=O); T(72,29,"XL4015  6V มอเตอร์"); T(72,41,"ยอด z 75 / ปลาย M3x8 z 76.4",fs,"#c0392b")
R(42,58,75,76,fill=O); T(58.5,67,"MINI560 Pi",fs)
R(119.3,36.9,144.7,99.1,fill=O); T(132,60,"PCA",f); T(132,72,"9685",f); T(132,86,"+7 x",fs)
R(159.5,18,209.5,82,fill=O); T(184.5,40,"ESP32 + บอร์ดขยาย 64x50"); T(184.5,56,"พอร์ตหันหลัง",fs)
T(184.5,90,"USB-C งอฉาก",fs,"#2471a3")
R(158.5,84.2,175.5,95.2,fill=O); T(167,89.5,"Mini360",fs)
R(184.2,126.2,201.2,160.2,fill=O); T(192.7,138,"MOSFET",fs); T(192.7,147,"แปรง",fs)
R(33,150,118,206,fill=O); T(75.5,172,"Pi 5 (+3 x)"); T(75.5,186,"USB-C หันหน้า / USB-A หัน +x",fs)
R(146.2,145.2,179.2,163.2,fill=O); T(162.7,154,"MINI560 เซอร์โว",fs)
R(155,174,205,204,fill=O); R(157.5,183,202.5,193,fill="#e59866"); T(180,179,"power board 50x30",fs); T(180,188,"ขั้วสกรู สายออกหน้า",fs)
T(138,197,"USB-A",fs,"#2471a3"); T(44,137,"USB-C",fs,"#2471a3")
# notes
nx=OX+250*S+10; ny=OY
notes=["v5e = Fusion v106 (งาน 204, 209, 214, 217, 220)",
"1 ESP32 หมุน 180 พอร์ตหันหลัง y 82 (งาน 204)",
"2 XL4015 เหลือ 1 ตัว (6 V มอเตอร์)",
"3 MINI560 เซอร์โว 5 V x 146-179 y 145-163 (งาน 209)",
"4 power board x 155-205 y 174-204 (งาน 214)",
"5 MOSFET แปรง 34x17 [สเปก ยังไม่ซื้อ] (งาน 214)",
"6 Pi 5 เลื่อน +3: USB-C พ้นผนังซุ้มล้อ x 37",
"   1.0 mm (งาน 217)",
"7 ตัดไฟ = E-stop อย่างเดียว",
"",
"ตรวจแล้ว (งาน 226): 374 ชิ้น + ที่เสียบสาย 18 จุด",
"ระวัง: ปลั๊ก USB-A ยาวเกิน 35 ใช้หัวงอฉาก"]
for i,t in enumerate(notes): d.text((nx,ny+i*30),t,font=f,fill="black")
im.save("engineering_project/layout/layout_upper_v5e.png")
