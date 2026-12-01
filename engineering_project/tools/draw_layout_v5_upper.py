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
d.text((20,15),"WARDEN ชั้นบน v5 (เสนอ) ใช้ XL4015 x2  มองจากบน หน้าหุ่นอยู่ด้านบน  หน่วย mm",font=fb,fill="black")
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
for a in [(37.6,13,50,50),(111,13,127,50),(37.6,56,50,93),(111,56,127,93),(158,80.2,212,84),(118,172,153,204)]:
    R(*a,fill="#d6eaf8",outline="#aed6f1",w=1)
# parts
O="#f0a35e"; G="#c8c8c8"
R(50,13,111,50,fill=O); T(80.5,28,"XL4015 #1  6V มอเตอร์"); T(80.5,40,"IN ซ้าย / OUT ขวา",fs)
R(50,56,111,93,fill=O); T(80.5,71,"XL4015 #2  5V เซอร์โว"); T(80.5,83,"IN ซ้าย / OUT ขวา",fs)
R(127,35,152.4,97,fill=O); T(139.7,60,"PCA",f); T(139.7,72,"9685",f); T(139.7,86,"ใช้หัวหลัง",fs)
R(158,12,211.4,80.2,fill=G); T(184.7,40,"ESP32 + บอร์ดขยาย"); T(184.7,54,"(ที่เดิม) USB หันหลัง",fs)
R(162,84,179,95,fill=O); T(170.5,89.5,"Mini360",fs)
R(160,100,194,117,fill=G); T(177,108.5,"MOSFET แปรง",fs)
R(30,150,115,206,fill=G); T(72.5,172,"Pi 5"); T(72.5,186,"USB-C หันหน้า / USB-A หัน +x",fs)
R(122,141,155,159,fill=O); T(138.5,150,"MINI560 Pi",fs)
R(162,141,212,171,fill=O,outline="black"); T(187,152,"power board",fs); T(187,163,"50x30 (ร่าง)",fs)
T(135.5,188,"ปลั๊ก USB-A",fs,"#2471a3")
# notes
nx=OX+250*S+10; ny=OY
notes=["เปลี่ยนจากผังปัจจุบัน",
"1 XL4005 เป็น XL4015 #1 (6V) แถวหน้าซ้าย",
"   ใต้แท่นกล้อง: บอร์ดสูงสุด z ~75 [สมมติ]",
"   ใต้พื้นแท่นกล้อง (ขีดแดงบน) z 79 เหลือ ~4",
"2 MINI560 servo เป็น XL4015 #2 (5V servo)",
"3 PCA9685 เลื่อนขวา x 127-152 y 35-97",
"   (ยังอยู่ใต้รูสาย Pan-Tilt บางส่วน)",
"4 ESP32 ที่เดิม: ตัดแท่นกล้องส่วน x > 158",
"   (เก็บน็อตฝาปิดช่องกล้องที่ x 155)",
"   หัน USB ไปหลัง + สายงอฉาก",
"5 Mini360 ไปหลัง ESP32 (ใกล้ ESP32)",
"6 MINI560 Pi ไปชั้นหลัง หน้า Pi",
"   x 122-155 y 141-159 (พ้นหัวน็อตรอยต่อ)",
"7 power board (ยังไม่อยู่ในโมเดล)",
"   x 162-212 y 141-171",
"",
"ที่เสียบสาย (ฟ้าอ่อน)",
"- XL4015 ซ้าย 12.5 ถึงก้อนมุม/ก้อนน็อต",
"- XL4015 ขวา 16 ถึง PCA9685",
"- USB-A Pi ยาวถึง x 153 ไม่ชนอะไร",
"",
"ยังต้องรู้",
"- ระยะรู XL4015 จริง (วัดก่อนพิมพ์)",
"- USB บอร์ดขยาย ESP32 อยู่ขอบไหน",
"- ตัวมินิที่ชน ชนอะไร"]
for i,t in enumerate(notes): d.text((nx,ny+i*30),t,font=f,fill="black")
im.save("engineering_project/layout/layout_upper_v5_xl4015.png")
