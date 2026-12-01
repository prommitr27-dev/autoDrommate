from PIL import Image, ImageDraw, ImageFont
S=4.0; OX=60; OY=150
W=int(250*S+OX+560); H=int(250*S+OY+120)
im=Image.new("RGB",(W,H),"white"); d=ImageDraw.Draw(im)
F="/usr/share/fonts/opentype/tlwg/Loma.otf"; FB="/usr/share/fonts/opentype/tlwg/Loma-Bold.otf"
f=ImageFont.truetype(F,19); fs=ImageFont.truetype(F,16); fb=ImageFont.truetype(FB,28)
def R(x0,y0,x1,y1,fill=None,outline="black",w=2,dash=False):
    a=(OX+x0*S,OY+y0*S,OX+x1*S,OY+y1*S)
    if dash:
        for t in range(int(a[0]),int(a[2]),12): d.line([(t,a[1]),(min(t+6,a[2]),a[1])],fill=outline,width=w); d.line([(t,a[3]),(min(t+6,a[2]),a[3])],fill=outline,width=w)
        for t in range(int(a[1]),int(a[3]),12): d.line([(a[0],t),(a[0],min(t+6,a[3]))],fill=outline,width=w); d.line([(a[2],t),(a[2],min(t+6,a[3]))],fill=outline,width=w)
        if fill: pass
    else: d.rectangle(a,fill=fill,outline=outline,width=w)
def T(x,y,t,font=f,c="black",anchor="mm"): d.text((OX+x*S,OY+y*S),t,font=font,fill=c,anchor=anchor)
d.text((20,15),"WARDEN ชั้นบน v5b (เสนอ) XL4015 #2 ย้ายไปชั้นหลัง  มองจากบน หน้าหุ่นอยู่ด้านบน  หน่วย mm",font=fb,fill="black")
d.text((20,55),"ส้ม = ย้าย/ใหม่   เทา = คงที่เดิม   แดงขีด = ห้ามวางของสูง/สิ่งกีดขวาง   ฟ้าอ่อน = พื้นที่เสียบสายที่เว้นไว้",font=f,fill="#444")
d.text((20,85),"ขนาด XL4015 61x37 รู Ø3.2 [สเปก tinytronics]; ระยะรู ~54x30 สูงสุด ~18 [สมมติ ต้องวัดก่อนพิมพ์]",font=f,fill="#444")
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
for a in [(37.6,16,47,53),(108,16,112.3,53),(158,80.2,212,84),(118,172,153,204),(129.5,123,130,160),(191,123,197,160)]:
    R(*a,fill="#d6eaf8",outline="#aed6f1",w=1)
# parts
O="#f0a35e"; G="#c8c8c8"
for (cx,cy) in [(100,77),(150,77)]:
    R(cx-4,cy-4,cx+4,cy+4,fill="#f5b7b1",outline="#c0392b")
T(100,66,"เสาฝา Ø8",fs,"#c0392b"); T(150,66,"เสาฝา Ø8",fs,"#c0392b")
R(92.2,17.2,97.8,22.8,fill="#f5b7b1",outline="#c0392b")
R(47,16,108,53,fill=O); T(70,30,"XL4015 #1  6V มอเตอร์"); T(70,42,"สูงไม่เกิน 15 ตรงน็อต (95,20)",fs,"#c0392b")
R(42,58,75,76,fill=O); T(58.5,67,"MINI560 Pi",fs)
R(112.3,36.9,137.7,99.1,fill=G); T(125,60,"PCA",f); T(125,72,"9685",f); T(125,86,"ที่เดิม",fs)
R(158,12,211.4,80.2,fill=G); T(184.7,40,"ESP32 + บอร์ดขยาย"); T(184.7,54,"(ที่เดิม) USB หันหลัง",fs)
R(162,84,179,95,fill=O); T(170.5,89.5,"Mini360",fs)
R(160,100,194,117,fill=G); T(177,108.5,"MOSFET แปรง",fs)
R(30,150,115,206,fill=G); T(72.5,172,"Pi 5"); T(72.5,186,"USB-C หันหน้า / USB-A หัน +x",fs)
R(130,123,191,160,fill=O); T(160.5,136,"XL4015 #2  5V เซอร์โว"); T(160.5,148,"IN ซ้าย / OUT ขวา",fs)
R(158,170,208,200,fill=O,outline="black"); T(183,180,"power board",fs); T(183,191,"(ร่าง)",fs)
T(135.5,188,"ปลั๊ก USB-A",fs,"#2471a3")
# notes
nx=OX+250*S+10; ny=OY
notes=["v5b แก้จาก v5 (งาน 181/183 เจอเสาฝา)",
"1 เสาฝาหน้า Ø8 ที่ (100,77) และ (150,77)",
"   ลงมาถึงชั้นบน จึงวาง XL4015 #2 หน้าซ้ายไม่ได้",
"   และ PCA9685 ย้ายขวาไม่ได้ ให้อยู่ที่เดิม",
"2 XL4015 #1 (6V) หน้าซ้าย x 47-108 y 16-53",
"   ปลายสกรูฝาปิดช่องกล้อง (95,20) ลงถึง z 74.4",
"   บอร์ดตรงนั้นสูงจากใต้ PCB ได้ไม่เกิน 15 mm",
"3 XL4015 #2 (5V เซอร์โว) ชั้นหลัง",
"   x 130-191 y 123-160 (หน้า Pi, ห่างปลั๊ก USB-A)",
"   ตรวจแล้วว่างถึง z 79 (งาน 183)",
"4 MINI560 Pi มาหน้าซ้าย x 42-75 y 58-76",
"5 power board (ร่าง) x 158-208 y 170-200",
"6 ESP32 / Mini360 / ตัดแท่นกล้อง x>158 เหมือน v5",
"",
"ยังต้องรู้ (วัดของจริง)",
"- XL4015 สูงรวมเท่าไร ตรงไหนสูงสุด",
"- ระยะรู XL4015 จริง",
"- ระยะรู/ความสูง XL4015 (ขนาด 60.6 x 37.2 จากรูปร้าน)",
"- USB บอร์ดขยาย ESP32 อยู่ขอบไหน"]
for i,t in enumerate(notes): d.text((nx,ny+i*30),t,font=f,fill="black")
im.save("engineering_project/layout/layout_upper_v5b_xl4015.png")
