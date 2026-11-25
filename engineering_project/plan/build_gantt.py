import datetime as dt
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.formatting.rule import FormulaRule
from openpyxl.utils import get_column_letter as L
from openpyxl.comments import Comment
D=dt.date
F="Arial"
wb=Workbook()
# ---------- Team sheet ----------
tm=wb.active; tm.title="ทีม"
tm["A1"]="รายชื่อทีม (Joo ยืนยัน 25 พ.ย. 2026 — แก้ชื่อในช่องสีเหลือง แล้วชื่อในแผนจะเปลี่ยนเอง)"; tm["A1"].font=Font(name=F,bold=True,size=13)
hdr=["รหัส","ชื่อ (แก้ได้)","บทบาทหลัก (ร่าง)"]
for i,h in enumerate(hdr):
    c=tm.cell(3,i+1,h); c.font=Font(name=F,bold=True,color="FFFFFF"); c.fill=PatternFill("solid",fgColor="404040")
team=[("P1","Joo","หัวหน้าโครงการ, CAD, จัดซื้อ, พิมพ์ 3D/ประกอบ, ไฟฟ้า/เดินสาย, Drawing set"),
      ("P3","Sea","Firmware ESP32, ควบคุมมอเตอร์, นำทาง"),
      ("P4","Gun","ซอฟต์แวร์ Pi 5, OCR มิเตอร์, Dashboard"),
      ("ALL","ทั้งทีม","งานที่ทุกคนร่วม")]
yel=PatternFill("solid",fgColor="FFFF00")
for r,(k,n,role) in enumerate(team,4):
    tm.cell(r,1,k); c=tm.cell(r,2,n); c.fill=yel; tm.cell(r,3,role)
    for col in range(1,4): tm.cell(r,col).font=Font(name=F)
tm["A9"]="ทีม 3 คน: Joo, Sea, Gun (Joo 25 พ.ย. 2026: Joo รับงานส่วนของ Piam เดิม, Kan เปลี่ยนเป็น Gun)"; tm["A9"].font=Font(name=F,italic=True,color="C00000")
tm.column_dimensions["A"].width=8; tm.column_dimensions["B"].width=16; tm.column_dimensions["C"].width=60

# ---------- Gantt ----------
ws=wb.create_sheet("Gantt",0)
PROGRESS={"3.1":2/3,"1.5":1.0}  # 1.5 schematic done 2026-11-25 (jobs 134-136)
#  # J7 done (shaft 3 mm, E-stop 33x30) 2026-11-25; J3 XT60 side pending
START=D(2026,11,25); NDAY=98; DC=11  # day columns start at K
sections=[
 ("1. ออกแบบ / CAD","4472C4",[
  ("สรุปแบบ CAD + ตรวจชนรอบสุดท้าย","P1","",D(2026,11,25),D(2026,12,1),"NEXT_STEPS"),
  ("อัปเดต BOM + CG หลังเปลี่ยนเซนเซอร์/แบต 5200","P1","",D(2026,11,26),D(2026,11,30),"C1, C3"),
  ("แก้ที่ยึด ToF / ความสูง IR ตามบอร์ดจริง","P1","",D(2026,12,9),D(2026,12,12),"J2, J4"),
  ("แก้แบบ v2 จากผลประกอบ/ทดสอบ","P1","",D(2027,1,6),D(2027,1,12),""),
  ("ผังวงจร (schematic) ใน Fusion Electronics + เลือก PCA9685 ขับเซอร์โว","P1","",D(2026,11,25),D(2026,11,25),"doc 19, 22; job 134-136"),
 ]),
 ("2. จัดซื้อ","ED7D31",[
  ("สั่ง VL53L1X x4, TCRT5000, R, น็อต M2, เสา M3x45 x6, LED (~฿900)","P1","",D(2026,11,25),D(2026,11,27),"J1, doc 18"),
  ("ซื้อมอเตอร์แปรง 360–400 rpm","P1","",D(2026,11,25),D(2026,11,27),"J8"),
  ("ซื้อเส้น PETG 1 kg + ม้วนสำรอง","P1","",D(2026,11,25),D(2026,11,27),"doc 14: ใช้ ~0.9 kg"),
  ("รอของส่ง (เผื่อ 10 วัน)","P1","",D(2026,11,28),D(2026,12,8),"[สมมติ]"),
 ]),
 ("3. ทดสอบอุปกรณ์ที่มี (บนโต๊ะ)","A5A5A5",[
  ("วัด E-stop, ยืนยันสาย XT60, แกนมอเตอร์","P1","",D(2026,11,25),D(2026,11,28),"J3, J7"),
  ("ทดสอบ MDD3A ทั้ง 2 ตัว","P1","P3",D(2026,11,26),D(2026,11,29),"J5"),
  ("นับพัลส์ encoder (ตัวจานแม่เหล็กบิ่น)","P3","",D(2026,11,26),D(2026,11,29),"J6"),
  ("ทดสอบ TCRT5000 บนเทปดำ/กระเบื้อง 5 และ 8 mm","P3","",D(2026,12,9),D(2026,12,10),"J4"),
  ("ทดสอบ VL53L1X กับแผงเทาควัน + มิเตอร์น้ำ","P3","",D(2026,12,9),D(2026,12,13),"doc 18"),
 ]),
 ("4. พิมพ์ 3D + ประกอบโครง","70AD47",[
  ("พิมพ์ coupon รอยต่อ (heat-set/สลัก/แม่เหล็ก)","P1","",D(2026,12,2),D(2026,12,3),"doc 14 ข้อ 1"),
  ("พิมพ์ Floor_A + ติดมอเตอร์ เช็กล้อแบะ","P1","",D(2026,12,4),D(2026,12,7),"doc 14 ข้อ 2"),
  ("พิมพ์ Floor_B, Deck_Front/Rear + ประกอบโครง","P1","",D(2026,12,8),D(2026,12,13),"doc 14 ข้อ 3"),
  ("พิมพ์ชิ้นแปรง + ถาด + ฝาครอบ, ทดสอบกวาด","P1","",D(2026,12,14),D(2026,12,18),"doc 14 ข้อ 4"),
  ("พิมพ์กระโปรง + ฝาแบต, ทดสอบถอดแบต ≤ 30 s","P1","",D(2026,12,19),D(2026,12,23),"doc 14 ข้อ 5"),
  ("พิมพ์ฝาหน้า/หลัง + ติด Pan-Tilt","P1","",D(2026,12,24),D(2026,12,29),"doc 14 ข้อ 6"),
  ("พิมพ์ซ่อมชิ้นที่แก้ใน v2","P1","",D(2027,1,13),D(2027,1,19),""),
  ("พิมพ์ชิ้นตกแต่ง","P1","",D(2027,1,20),D(2027,1,26),"doc 14 ข้อ 7"),
 ]),
 ("5. ไฟฟ้า / เดินสาย","FFC000",[
  ("ผังไฟ+สัญญาณ: ToF XSHUT, IR ADC, BNO055, ขา ESP32","P1","",D(2026,11,26),D(2026,12,1),"C2, doc 05/13"),
  ("ประกอบชุดไฟบนโต๊ะ: ฟิวส์, E-stop, ตั้งแรงดัน buck","P1","",D(2026,12,2),D(2026,12,8),"doc 05"),
  ("เดินสายลงโครงจริง","P1","",D(2026,12,14),D(2026,12,20),"doc 13"),
  ("ตรวจไฟ: E-stop, ตัดไฟแรงดันต่ำ, ความร้อน","P1","",D(2026,12,21),D(2026,12,22),"R-S01"),
 ]),
 ("6. Firmware ESP32","5B9BD5",[
  ("ขับมอเตอร์ + encoder + PID ความเร็ว","P3","",D(2026,12,2),D(2026,12,15),""),
  ("BNO055: วิ่งตรง / เลี้ยวมุมแม่น","P3","",D(2026,12,16),D(2026,12,26),""),
  ("ToF x4 (XSHUT) + safety field <15 ชะลอ <6 cm หยุด","P3","",D(2026,12,16),D(2026,12,26),"doc 18"),
  ("สื่อสาร Pi↔ESP32 + watchdog 200 ms","P3","P4",D(2026,12,20),D(2027,1,2),"C4"),
  ("IR หยุดที่เทป + มอเตอร์แปรง + LED สถานะ","P3","",D(2026,12,27),D(2027,1,2),""),
 ]),
 ("7. ซอฟต์แวร์ Pi 5 / OCR","7030A0",[
  ("ย้าย OCR เดิม (PaddleOCR) มาอ่านมิเตอร์ไฟ","P4","",D(2026,12,2),D(2026,12,15),"ocr/"),
  ("OCR มิเตอร์น้ำ (หน้าปัดหงาย 4 หลัก)","P4","",D(2026,12,9),D(2026,12,29),""),
  ("Dashboard รับค่า 6 ค่า","P4","",D(2026,12,16),D(2027,1,5),"R-F07"),
  ("ควบคุม Pan-Tilt + ตั้งซูมจากระยะ ToF","P4","P3",D(2026,12,23),D(2027,1,5),""),
  ("ทดสอบ OCR 20 ครั้ง/ชนิด เป้า ≥ 95 %","P4","",D(2027,1,27),D(2027,2,2),"R-P01"),
 ]),
 ("8. นำทางแบบ AGV","C00000",[
  ("ออกแบบ state machine (เลียบขอบ → กวาดแถว 14 cm)","P3","P1",D(2026,11,30),D(2026,12,8),"C4"),
  ("เลียบขอบตามเข็ม 1 รอบ + กล้องหาเทป","P3","P4",D(2027,1,3),D(2027,1,16),""),
  ("หามิเตอร์น้ำด้วย ToF ข้าง + หยุดอ่าน","P3","P4",D(2027,1,10),D(2027,1,23),""),
  ("กวาดเป็นแถว 14 cm + ข้ามช่องเทปขาด","P3","",D(2027,1,17),D(2027,1,30),""),
  ("รวมภารกิจครบ เป้า ≤ 2:40 นาที","P3","ALL",D(2027,1,31),D(2027,2,9),"03 coverage"),
 ]),
 ("9. ทดสอบในสนาม","00B0F0",[
  ("สร้างสนามจำลอง (เทปดำ + มิเตอร์พิมพ์ตามสเปค)","P1","",D(2026,12,24),D(2026,12,30),"Mission Spec"),
  ("ทดสอบระบบย่อยบนสนามจำลอง","ALL","",D(2027,1,6),D(2027,1,26),""),
  ("วิ่งรอบเต็ม 3 นาที ซ้ำ ๆ + ปรับจูน","ALL","",D(2027,2,3),D(2027,2,16),""),
  ("ซ้อมสนามจริง (ถ้าเข้าได้)","ALL","",D(2027,2,10),D(2027,2,23),"[สมมติ]"),
  ("Freeze code + เตรียมอะไหล่/แบตสำรอง","P1","ALL",D(2027,2,17),D(2027,2,23),""),
 ]),
 ("10. เอกสาร / นำเสนอ","808080",[
  ("Engineering notebook (อัปเดตทุกสัปดาห์)","P1","ALL",D(2026,11,25),D(2027,3,2),""),
  ("Drawing set (SolidWorks)","P1","",D(2027,1,13),D(2027,1,26),""),
  ("รายงาน + สไลด์ + วิดีโอ","P1","ALL",D(2027,2,10),D(2027,2,26),""),
  ("ซ้อมนำเสนอ","ALL","",D(2027,2,24),D(2027,2,28),""),
 ]),
 ("จุดสำคัญ (Milestone)","000000",[
  ("M1 แบบ v1 เสร็จ พร้อมพิมพ์ชุดเต็ม","P1","",D(2026,12,12),D(2026,12,12),"M"),
  ("M2 โครงวิ่งได้ (ล้อ+ไฟ+มอเตอร์)","ALL","",D(2026,12,22),D(2026,12,22),"M"),
  ("M3 ประกอบครบทั้งตัว","ALL","",D(2027,1,5),D(2027,1,5),"M"),
  ("M4 ภารกิจครบรอบแรก","ALL","",D(2027,2,9),D(2027,2,9),"M"),
  ("M5 Code freeze / พร้อมแข่ง","ALL","",D(2027,2,23),D(2027,2,23),"M"),
  ("M6 แข่ง / ส่งงาน [สมมติ ยังไม่รู้วันจริง]","ALL","",D(2027,3,2),D(2027,3,2),"M"),
 ]),
]
thin=Side(style="thin",color="BFBFBF"); bd=Border(left=thin,right=thin,top=thin,bottom=thin)
ws["A1"]="Gantt chart โครงการหุ่น autoDrommate (14 สัปดาห์)"; ws["A1"].font=Font(name=F,bold=True,size=14)
ws["A2"]="วันเริ่มโครงการ"; ws["A2"].font=Font(name=F,bold=True)
ws["F2"]=START; ws["F2"].number_format="d mmm yyyy"; ws["F2"].fill=yel; ws["F2"].font=Font(name=F,bold=True)
ws["F2"].comment=Comment("แก้วันเริ่มได้ ตารางวันทั้งหมดเลื่อนตาม (แต่วันเริ่ม/สิ้นสุดของงานต้องแก้เอง)","Claude")
ws["G2"]="วันนี้:"; ws["H2"]="=TODAY()"; ws["H2"].number_format="d mmm yyyy"
ws["I2"]="ช่องเหลือง/คอลัมน์ C D F G I = แก้ได้"; 
for c in ("G2","H2","I2"): ws[c].font=Font(name=F,size=9,italic=True)
heads=["ลำดับ","งาน","หลัก","ช่วย","ผู้รับผิดชอบ","เริ่ม","สิ้นสุด","วัน","% เสร็จ","อ้างอิง"]
HR=6
for i,h in enumerate(heads,1):
    ws.merge_cells(start_row=3,start_column=i,end_row=HR,end_column=i)
    c=ws.cell(3,i,h); c.font=Font(name=F,bold=True,color="FFFFFF"); c.fill=PatternFill("solid",fgColor="404040")
    c.alignment=Alignment(horizontal="center",vertical="center",wrap_text=True)
hfill=PatternFill("solid",fgColor="404040"); hfill2=PatternFill("solid",fgColor="D9D9D9")
for w in range(14):
    a=DC+w*7; b=a+6
    ws.merge_cells(start_row=3,start_column=a,end_row=3,end_column=b)
    c=ws.cell(3,a,f"สัปดาห์ {w+1}"); c.font=Font(name=F,bold=True,color="FFFFFF"); c.fill=hfill; c.alignment=Alignment(horizontal="center")
    ws.merge_cells(start_row=4,start_column=a,end_row=4,end_column=b)
    c=ws.cell(4,a,f"={L(a)}5"); c.number_format='d mmm yy'; c.font=Font(name=F,size=9); c.fill=hfill2; c.alignment=Alignment(horizontal="center")
for d in range(NDAY):
    col=DC+d; cl=L(col)
    c=ws.cell(5,col,"=$F$2" if d==0 else f"={L(col-1)}5+1"); c.number_format="d"
    c.font=Font(name=F,size=8,bold=True); c.alignment=Alignment(horizontal="center")
    c=ws.cell(6,col,f'=CHOOSE(WEEKDAY({cl}5),"อา","จ","อ","พ","พฤ","ศ","ส")')
    c.font=Font(name=F,size=7); c.alignment=Alignment(horizontal="center")
    ws.column_dimensions[cl].width=3.2
    if d%7==0:
        for rr in (5,6): ws.cell(rr,col).border=Border(left=Side(style="medium",color="404040"))
r=HR+1; first=r; secranges=[]; msrows=[]
lastcol=L(DC+NDAY-1)
for si,(sname,color,tasks) in enumerate(sections):
    for col in range(1,DC+NDAY):
        ws.cell(r,col).fill=PatternFill("solid",fgColor=color)
    c=ws.cell(r,1,sname); c.font=Font(name=F,bold=True,color="FFFFFF")
    ws.cell(r,6,f"=MIN(F{r+1}:F{r+len(tasks)})").number_format="d mmm"
    ws.cell(r,7,f"=MAX(G{r+1}:G{r+len(tasks)})").number_format="d mmm"
    for cc in (6,7): ws.cell(r,cc).font=Font(name=F,bold=True,color="FFFFFF",size=9)
    r+=1; s0=r
    for ti,(name,main,help_,st,en,ref) in enumerate(tasks,1):
        ms= ref=="M"
        num = f"M{ti}" if sname.startswith("จุด") else f"{si+1}.{ti}"
        vals=[num,name,main,help_ or None,
              f'=IFERROR(INDEX(ทีม!$B:$B,MATCH(C{r},ทีม!$A:$A,0)),C{r})&IF(D{r}="",""," / "&IFERROR(INDEX(ทีม!$B:$B,MATCH(D{r},ทีม!$A:$A,0)),D{r}))',
              st,en,f"=G{r}-F{r}+1",PROGRESS.get(num,0),"" if ms else ref]
        for i,v in enumerate(vals,1):
            c=ws.cell(r,i,v); c.font=Font(name=F,size=9); c.border=bd
        ws.cell(r,6).number_format="d mmm yy"; ws.cell(r,7).number_format="d mmm yy"
        ws.cell(r,9).number_format="0%"
        ws.cell(r,10).font=Font(name=F,size=8,color="7F7F7F")
        for i in (1,3,4,8,9): ws.cell(r,i).alignment=Alignment(horizontal="center")
        if ms:
            for d in range(NDAY):
                cl=L(DC+d)
                c=ws.cell(r,DC+d,f'=IF({cl}$5=$F{r},"◆","")'); c.font=Font(name=F,bold=True,color="C00000"); c.alignment=Alignment(horizontal="center")
            msrows.append(r)
        r+=1
    secranges.append((s0,r-1,color))
last=r-1
grid=f"{L(DC)}{first}:{lastcol}{last}"
# conditional formats: progress (dark), bars per section, today, weekend
for s0,s1,color in secranges:
    rng=f"{L(DC)}{s0}:{lastcol}{s1}"
    if color=="000000": continue
    dark=PatternFill("solid",fgColor="262626",bgColor="262626")
    ws.conditional_formatting.add(rng,FormulaRule(formula=[f"AND({L(DC)}$5>=$F{s0},{L(DC)}$5<$F{s0}+$I{s0}*$H{s0})"],fill=PatternFill("solid",fgColor=color,bgColor="595959"),stopIfTrue=True))
    ws.conditional_formatting.add(rng,FormulaRule(formula=[f"AND({L(DC)}$5>=$F{s0},{L(DC)}$5<=$G{s0})"],fill=PatternFill("solid",fgColor=color,bgColor=color),stopIfTrue=True))
ws.conditional_formatting.add(f"{L(DC)}3:{lastcol}{last}",FormulaRule(formula=[f"{L(DC)}$5=TODAY()"],fill=PatternFill("solid",bgColor="FFC7CE")))
for s0,s1,_ in secranges:
    ws.conditional_formatting.add(f"{L(DC)}{s0}:{lastcol}{s1}",FormulaRule(formula=[f"WEEKDAY({L(DC)}$5,2)>5"],fill=PatternFill("solid",bgColor="F2F2F2")))
hdrrows={s0-1 for s0,_,_ in secranges}
for rr in range(first,last+1):
    if rr in hdrrows: continue
    for d in range(NDAY):
        c=ws.cell(rr,DC+d)
        c.border=Border(left=Side(style="medium" if d%7==0 else "hair",color="404040" if d%7==0 else "D9D9D9"),bottom=Side(style="hair",color="D9D9D9"))
widths={"A":6,"B":46,"C":5,"D":5,"E":16,"F":10,"G":10,"H":5,"I":7,"J":13}
for k,v in widths.items(): ws.column_dimensions[k].width=v
ws.freeze_panes=ws.cell(HR+1,DC)
ws.sheet_view.zoomScale=85
ws.page_setup.orientation="landscape"; ws.page_setup.fitToWidth=1; ws.page_setup.fitToHeight=0
ws.sheet_properties.pageSetUpPr.fitToPage=True
# legend
lr=last+2
ws.cell(lr,2,"วิธีอ่าน: แถบสี = ช่วงทำงาน, สีเข้มในแถบ = ส่วนที่เสร็จตาม % เสร็จ, ◆ = จุดสำคัญ, คอลัมน์ชมพู = วันนี้, เทาอ่อน = เสาร์-อาทิตย์").font=Font(name=F,size=9,italic=True)
ws.cell(lr+1,2,"แก้วันเริ่ม/สิ้นสุด (F,G) หรือ % เสร็จ (I) แล้วแถบเลื่อนเอง; เปลี่ยนคนรับผิดชอบที่รหัส C/D หรือแก้ชื่อในแผ่น 'ทีม'").font=Font(name=F,size=9,italic=True)
ws.cell(lr+2,2,"ตัวอย่างกรอก: งาน 2.1 ถ้าสั่งของเสร็จแล้ว ใส่ 100% ที่คอลัมน์ I").font=Font(name=F,size=9,italic=True)

# ---------- Assumptions ----------
a=wb.create_sheet("สมมติฐาน")
a["A1"]="ที่มาของตัวเลข / สมมติฐาน"; a["A1"].font=Font(name=F,bold=True,size=13)
rows=[("ช่วงเวลา","14 สัปดาห์ = 98 วัน นับจาก พ. 25 พ.ย. 2026 ถึง อ. 2 มี.ค. 2027 (สัปดาห์เริ่มวันพุธ)","Joo สั่ง 25 พ.ย."),
("วันแข่ง/ส่งงาน","ยังไม่รู้วันจริง วางไว้วันสุดท้ายของสัปดาห์ 14 (2 มี.ค. 2027)","[สมมติ] รอ Joo"),
("รอของส่ง","เผื่อ 10 วัน (ร้านจีนส่งไทย); ถ้าซื้อร้านไทยเร็วขึ้น ~2-3 วัน แผนข้อ 3.4, 1.3 เลื่อนมาได้","[สมมติ]"),
("เวลาพิมพ์ 3D","ชิ้นพิมพ์ 27 ชิ้น 671 cm³ ใช้ 37-62 ชม. (ที่ 5 และ 3 mm³/s) วางไว้ ~4 สัปดาห์ (2-29 ธ.ค.) รวมเวลาประกอบ/ทดสอบระหว่างชุด","doc 14 [สมมติ อัตราไหล]"),
("ลำดับพิมพ์","coupon → Floor_A → Floor_B/Decks → แปรง/ถาด → กระโปรง/ฝาแบต → ฝาหน้า/หลัง → ตกแต่ง (เสี่ยงก่อน)","doc 14 §3"),
("งานของ Joo","J1-J9 ใน NEXT_STEPS.md วางไว้สัปดาห์ 1-3","NEXT_STEPS 25 พ.ย."),
("เป้าเวลา","ภารกิจ ≤ 2:40 จาก 3:00 นาที, OCR ≥ 95 %, เก็บเศษ ≥ 27/30, ถอดแบต ≤ 30 s","01_REQUIREMENTS"),
("ทีม","3 คน: Joo (CAD/จัดซื้อ/พิมพ์/ประกอบ/ไฟฟ้า), Sea (ESP32/นำทาง), Gun (Pi/OCR/Dashboard)","Joo 25 พ.ย. 2026"),
("วันหยุด","ไม่ได้ตัดวันหยุดปีใหม่ (31 ธ.ค.-1 ม.ค.) หรือช่วงสอบออก เพราะยังไม่รู้ตารางเรียน","[สมมติ]")]
for i,h in enumerate(["หัวข้อ","ค่าที่ใช้","ที่มา"],1):
    c=a.cell(3,i,h); c.font=Font(name=F,bold=True,color="FFFFFF"); c.fill=PatternFill("solid",fgColor="404040")
for r,(x,y,z) in enumerate(rows,4):
    for i,v in enumerate((x,y,z),1):
        c=a.cell(r,i,v); c.font=Font(name=F,size=10); c.alignment=Alignment(wrap_text=True,vertical="top")
a.column_dimensions["A"].width=16; a.column_dimensions["B"].width=90; a.column_dimensions["C"].width=26
wb.save("autoDrommate_Gantt_14wk.xlsx")
print(last)
