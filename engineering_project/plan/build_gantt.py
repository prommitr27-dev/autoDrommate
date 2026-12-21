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
      ("P4","Gun","เว็บ (Start + อยู่มิเตอร์ไหน + ข้อมูลจากหุ่น)"),
      ("ALL","ทั้งทีม","งานที่ทุกคนร่วม")]
yel=PatternFill("solid",fgColor="FFFF00")
for r,(k,n,role) in enumerate(team,4):
    tm.cell(r,1,k); c=tm.cell(r,2,n); c.fill=yel; tm.cell(r,3,role)
    for col in range(1,4): tm.cell(r,col).font=Font(name=F)
tm["A9"]="ทีม 3 คน: Joo, Sea, Gun (Joo 25 พ.ย. 2026: Joo รับงานส่วนของ Piam เดิม, Kan เปลี่ยนเป็น Gun)"; tm["A9"].font=Font(name=F,italic=True,color="C00000")
tm.column_dimensions["A"].width=8; tm.column_dimensions["B"].width=16; tm.column_dimensions["C"].width=60

# ---------- Gantt ----------
ws=wb.create_sheet("Gantt",0)
PROGRESS={"3.1":2/3,"5.1":1.0,"1.2":1.0,"8.1":0.7,"1.3":0.5,"3.2":1.0,"3.3":0.8,"6.1":0.4,"2.1":0.9,"2.2":1.0,"1.1":0.9,"2.4":1.0,"2.3":1.0,"5.2":0.5}
# Joo 2026-12-12 "ของมาส่งครบแล้วเหลือแต่น็อต": all online orders received (MASSMORE, ATROBOT, ModuleMore) -> 2.4 = 100 %, actual ends 12 Dec (exact arrival day unknown); 2.1 stays 90 % until fasteners are bought (SHOPPING_LIST F)
# Joo 2026-12-09 (correction): the item that arrived 29/11 = PETG (2.3 done); "ของเหลือแค่น็อตที่คุยกันไว้" -> only fasteners left to buy, so 2.1 -> 90 %; 10:37 Joo: TCRT5000 modules (ModuleMore/ATROBOT) not arrived yet -> 2.4 = 80 % [weighting สมมติ]
# 2.4: Joo 2026-12-09 "ของมาถึงนานแล้ว ... มาตั้งแต่ 29/11" -> done, actual 28-29 Nov
# 2026-12-09 update: 2.1 -> 70%: MASSMORE ToF x4/MINI560/MOSFET/XT30 bill CA2026120090 in expense sheet; ATROBOT (standoffs M3x45/M3x8/M2.5, JP M3x10+nuts, perfboard, N20) + ModuleMore (TCRT5000 x4, R kit, LED, Mini360, Dupont) ordered 2026-12-08; fasteners (screws/nuts/heat-set) still to buy at a physical shop [weighting สมมติ]
# 2.2 N20 6V 300 rpm brush motor ordered in ATROBOT order 2026-12-08 -> 100% (ordered)
# 1.1 -> 90%: jobs 228/229 (2026-12-04) fastener check + design matched to bought fasteners, 2026-12-08 battery door M3x12 / camera cap M3x10 cut to 8; IR board spot (job 227) still open
# 2.1: ToF x4 ordered 2026-12-03 (Shopee, ETA 5 Dec; also MINI560 #2, AOD4184 MOSFET module, XT30 pair); TCRT5000, R, nuts, standoffs, LED still to buy -> 30% [สมมติ weighting]
# 3.2 MDD3A ok, 3.3 encoders ok (hand-turn CPR pending), 6.1 bench PID test passed 2026-12-02 (real firmware = Sea)
# 3.1: J7 done (shaft 3 mm, E-stop 33x30) 2026-11-25; J3 XT60 side pending. 5.1: schematic jobs 134-136. 1.2: BOM + CG v8 (doc 17)
T25=(D(2026,11,25),D(2026,11,25))
# ACTUAL = ช่วงวันที่ทำจริง [(เริ่ม, สิ้นสุด), ...] — เติมทุกครั้งที่ทำงานเสร็จ/คืบหน้า
T26=(D(2026,11,26),D(2026,11,26))
# 1.3: ToF mounts for bought 25x10.7 boards done in job 152 (2026-11-26); IR height waits for J4 test
# 8.1 -> 70%: FSM v2 with meter order, obstacle wait, web Start (2026-12-02)
# 8.1: + doc 20 v2 (meters 1->6, ToF tiers, phone page) 2026-12-02
# 8.1: + doc 26 feature feasibility 2026-12-01
# 8.1: doc 20 v1 + safety G1-G6 accepted by Joo 2026-11-26 (FSM draft done, transitions/timings still to detail)
T01=(D(2026,12,1),D(2026,12,1))
T02=(D(2026,12,2),D(2026,12,2))
T03=(D(2026,12,3),D(2026,12,3))
T04=(D(2026,12,4),D(2026,12,4))
T08=(D(2026,12,8),D(2026,12,8))
T15=(D(2026,12,15),D(2026,12,15))
T17=(D(2026,12,17),D(2026,12,17))
T18=(D(2026,12,18),D(2026,12,18))
T21=(D(2026,12,21),D(2026,12,21)) # Status/handoff recorded today; actual Deck_Rear print date not supplied.
# 10.1 actual 17 Dec: reconcile docs/coupons/profile/accounting; drawing plan and verified machine-transfer backup. No new physical test progress.
# Ten inserts received per Joo: six test holes plus four real locations; no physical test completion.
# 1.1/10.1 actual 15 Dec: saved v114 power-board edge tray + geometry verification/docs.
# Keep CAD progress 90%: real solder/tie fit, J4/J4b and print readiness remain open.
# 1.3/5.1: IR switched to 4-pin TCRT5000 module (sensor wired into old floor pocket), probe job 227 for board spot, schematic updated 2026-12-04
# 1.1/1.2: ชั้นบน v5e + ตรวจชน 374 ชิ้น + CG v10 (jobs 204-218) 2026-12-01
ACTUAL={"1.1":[T25,T26,T01,T04,T08,T15],"1.2":[T25,T01],"3.1":[T25],"5.1":[T25,T04],"10.1":[T25,T01,T02,T03,T04,T15,T17,T18,T21],"8.1":[T25,T26,T01,T02],"1.3":[T26,T04],"3.2":[T02],"3.3":[T02],"6.1":[T02],"2.1":[T03,T04,T08],"2.2":[T04,T08],"2.4":[(D(2026,11,28),D(2026,11,29)),(D(2026,12,4),D(2026,12,12))],"2.3":[(D(2026,11,29),D(2026,11,29))],"5.2":[(D(2026,12,12),D(2026,12,12))]}
START=D(2026,11,25); NDAY=98; DC=11  # day columns start at K
sections=[
 ("1. ออกแบบ / CAD","4472C4",[
  ("สรุปแบบ CAD + ตรวจชนรอบสุดท้าย","P1","",D(2026,11,25),D(2026,12,1),"NEXT_STEPS"),
  ("อัปเดต BOM + CG หลังเปลี่ยนเซนเซอร์/แบต 5200","P1","",D(2026,11,26),D(2026,11,30),"C1, C3"),
  ("แก้ที่ยึด ToF / ความสูง IR / ที่ยึดบอร์ดโมดูล IR ตามบอร์ดจริง","P1","",D(2026,12,9),D(2026,12,12),"J2, J4"),
  ("แก้แบบ v2 จากผลประกอบ/ทดสอบ","P1","",D(2027,1,6),D(2027,1,12),""),
 ]),
 ("2. จัดซื้อ","ED7D31",[
  ("สั่ง ToF (VL53L0X x2 + VL53L1X x2), โมดูล TCRT5000 4 ขา, R, น็อต M3x10, เสา M3x45 x6, LED","P1","",D(2026,11,25),D(2026,11,27),"J1, doc 18"),
  ("ซื้อมอเตอร์แปรง (ได้ N20 300 rpm)","P1","",D(2026,11,25),D(2026,11,27),"J8"),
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
  ("ผังไฟ+สัญญาณ: ToF XSHUT, IR ADC, BNO055, ขา ESP32 (ผังวงจร Fusion + PCA9685)","P1","",D(2026,11,26),D(2026,12,1),"doc 19, 22; job 134-136"),
  ("ประกอบชุดไฟบนโต๊ะ: ฟิวส์, E-stop, ตั้งแรงดัน buck","P1","",D(2026,12,2),D(2026,12,8),"doc 05"),
  ("เดินสายลงโครงจริง","P1","",D(2026,12,14),D(2026,12,20),"doc 13"),
  ("ตรวจไฟ: E-stop, ตัดไฟแรงดันต่ำ, ความร้อน","P1","",D(2026,12,21),D(2026,12,22),"R-S01"),
 ]),
 ("6. Firmware ESP32","5B9BD5",[
  ("ขับมอเตอร์ + encoder + PID ความเร็ว","P3","",D(2026,12,2),D(2026,12,15),""),
  ("BNO055: วิ่งตรง / เลี้ยวมุมแม่น","P3","",D(2026,12,16),D(2026,12,26),""),
  ("ToF x4 (XSHUT) + ชะลอ ≤180 / หยุดรอ ≤90 / ถอย ≤50 mm + S-curve","P3","",D(2026,12,16),D(2026,12,26),"doc 18"),
  ("สื่อสาร Pi↔ESP32 + watchdog 200 ms","P3","P4",D(2026,12,20),D(2027,1,2),"C4"),
  ("IR หยุดที่เทป + มอเตอร์แปรง + LED สถานะ (แดง-เขียวสลับ = รอของขวาง)","P3","",D(2026,12,27),D(2027,1,2),""),
 ]),
 ("7. ซอฟต์แวร์ Pi 5 / OCR","7030A0",[
  ("OCR มิเตอร์ไฟ + YOLO (Joo ทำเอง)","P1","",D(2026,12,2),D(2026,12,15),""),
  ("OCR มิเตอร์น้ำ (หน้าปัดหงาย 4 หลัก)","P1","",D(2026,12,9),D(2026,12,29),""),
  ("เว็บต่อจาก DormMate: Start/หยุด + อยู่มิเตอร์ไหน + ค่า 6 ค่า + รูป + สถานะ","P4","",D(2026,12,16),D(2027,1,5),"R-F07"),
  ("ควบคุม Pan-Tilt + ตั้งซูมจากระยะ ToF","P4","P3",D(2026,12,23),D(2027,1,5),""),
  ("ทดสอบ OCR 20 ครั้ง/ชนิด เป้า ≥ 95 %","P1","",D(2027,1,27),D(2027,2,2),"R-P01"),
 ]),
 ("8. นำทางแบบ AGV","C00000",[
  ("ออกแบบ state machine (เลียบขอบ → กวาดแถว 14 cm)","P3","P1",D(2026,11,30),D(2026,12,8),"C4"),
  ("เลียบขอบทวนเข็ม 1 รอบ มิเตอร์ 1→6 + กล้องหาเทป","P3","P4",D(2027,1,3),D(2027,1,16),""),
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
# ---------- รอพิมพ์ 3D (Joo 2026-12-09: "ตอนนี้ยัง print 3d ไม่ได้ ถ้าปริ้นได้จะแจ้ง") ----------
# PRINT_READY = วันที่ Joo แจ้งว่าพิมพ์ได้. None = ยังพิมพ์ไม่ได้ -> ทุกครั้งที่ build จะเลื่อนงานกลุ่มนี้ให้เริ่ม "พรุ่งนี้" (ไม่ขึ้นแดง)
# งานที่ต้องรอโครงพิมพ์ เลื่อนตามกันทั้งชุดเท่ากับระยะที่ coupon (4.1, เดิมเริ่ม 2 ธ.ค.) เลื่อนไป
PRINT_READY=None
WAIT_PRINT={"1. ออกแบบ / CAD":[4],"4. พิมพ์ 3D + ประกอบโครง":[1,2,3,4,5,6,7,8],"5. ไฟฟ้า / เดินสาย":[3,4],"จุดสำคัญ (Milestone)":[2,3]}
_ps=PRINT_READY or (dt.date.today()+dt.timedelta(1))
PRINT_SHIFT=max(0,(_ps-D(2026,12,2)).days)
for _sn,_c,_tasks in sections:
    for _i in WAIT_PRINT.get(_sn,[]):
        n,m,h,st,en,ref=_tasks[_i-1]
        tag="" if PRINT_READY else " [รอพิมพ์ได้]"
        _tasks[_i-1]=(n+tag,m,h,st+dt.timedelta(PRINT_SHIFT),en+dt.timedelta(PRINT_SHIFT),ref)
thin=Side(style="thin",color="BFBFBF"); bd=Border(left=thin,right=thin,top=thin,bottom=thin)
NW=14; TODAY=dt.date.today(); CUR=(TODAY-START).days//7+1
DC=12   # K = ป้าย แผน/จริง, วันเริ่มที่คอลัมน์ L
TH=["ม.ค.","ก.พ.","มี.ค.","เม.ย.","พ.ค.","มิ.ย.","ก.ค.","ส.ค.","ก.ย.","ต.ค.","พ.ย.","ธ.ค."]
TD=["จ","อ","พ","พฤ","ศ","ส","อา"]
def th(d): return f"{d.day} {TH[d.month-1]}"
# สี (แต้มสีลงช่องเอง ไม่ใช้สูตร): แผน = เขียว, ทำจริงตามแผน = ม่วง, ทำจริงเลยกำหนด = ส้ม, วันในแผนที่ผ่านไปแล้วไม่ได้ทำ = แดง
C_PLAN="A9D08E"; C_ACT="B4A7D6"; C_LATE="F4B183"; C_MISS="FF5B5B"; C_MS="404040"; C_TODAY="FFC7CE"
fill=lambda c: PatternFill("solid",fgColor=c)
ws["A1"]="Gantt chart โครงการหุ่น autoDrommate (14 สัปดาห์ · งานละ 2 แถว: บน = แผน, ล่าง = ทำจริง)"; ws["A1"].font=Font(name=F,bold=True,size=14)
ws["A2"]=f"อัปเดต {th(TODAY)} {TODAY.year} · สัปดาห์ปัจจุบัน = {CUR}"; ws["A2"].font=Font(name=F,size=10,italic=True)
heads=["ลำดับ","งาน","หลัก","ช่วย","ผู้รับผิดชอบ","เริ่ม","สิ้นสุด","วัน","% เสร็จ","อ้างอิง",""]
HR=6
for i,h in enumerate(heads,1):
    ws.merge_cells(start_row=3,start_column=i,end_row=HR,end_column=i)
    c=ws.cell(3,i,h); c.font=Font(name=F,bold=True,color="FFFFFF"); c.fill=fill("404040")
    c.alignment=Alignment(horizontal="center",vertical="center",wrap_text=True)
for w in range(NW):
    a=DC+7*w; ws0=START+dt.timedelta(7*w); we=ws0+dt.timedelta(6)
    ws.merge_cells(start_row=3,start_column=a,end_row=3,end_column=a+6)
    c=ws.cell(3,a,f"สัปดาห์ {w+1}"); c.font=Font(name=F,bold=True,color="FFFFFF",size=9)
    c.fill=fill("C00000" if w+1==CUR else "404040"); c.alignment=Alignment(horizontal="center")
    ws.merge_cells(start_row=4,start_column=a,end_row=4,end_column=a+6)
    c=ws.cell(4,a,f"{th(ws0)} – {th(we)}"); c.font=Font(name=F,size=8); c.fill=fill("D9D9D9"); c.alignment=Alignment(horizontal="center")
NDAY=7*NW
for d in range(NDAY):
    day=START+dt.timedelta(d); col=DC+d
    c=ws.cell(5,col,day.day); c.font=Font(name=F,size=8,bold=True); c.alignment=Alignment(horizontal="center")
    c=ws.cell(6,col,TD[day.weekday()]); c.font=Font(name=F,size=7); c.alignment=Alignment(horizontal="center")
    if day==TODAY:
        for rr in (5,6): ws.cell(rr,col).fill=fill(C_TODAY)
    ws.column_dimensions[L(col)].width=3.0
def inr(day,rngs): return any(a<=day<=b for a,b in rngs)
r=HR+1; first=r
for si,(sname,color,tasks) in enumerate(sections):
    for col in range(1,DC+NDAY): ws.cell(r,col).fill=fill(color)
    c=ws.cell(r,1,sname); c.font=Font(name=F,bold=True,color="FFFFFF")
    r+=1
    for ti,(name,main,help_,st,en,ref) in enumerate(tasks,1):
        ms= ref=="M"
        num = f"M{ti}" if sname.startswith("จุด") else f"{si+1}.{ti}"
        vals=[num,name,main,help_ or None,
              f'=IFERROR(INDEX(ทีม!$B:$B,MATCH(C{r},ทีม!$A:$A,0)),C{r})&IF(D{r}="",""," / "&IFERROR(INDEX(ทีม!$B:$B,MATCH(D{r},ทีม!$A:$A,0)),D{r}))',
              st,en,f"=G{r}-F{r}+1",PROGRESS.get(num,0),"" if ms else ref]
        for i,v in enumerate(vals,1):
            ws.merge_cells(start_row=r,start_column=i,end_row=r+1,end_column=i)
            c=ws.cell(r,i,v); c.font=Font(name=F,size=9); c.alignment=Alignment(vertical="center",horizontal="center" if i in (1,3,4,8,9) else None)
            for rr in (r,r+1): ws.cell(rr,i).border=bd
        ws.cell(r,6).number_format="d mmm yy"; ws.cell(r,7).number_format="d mmm yy"; ws.cell(r,9).number_format="0%"
        ws.cell(r,10).font=Font(name=F,size=8,color="7F7F7F")
        for k,t in ((0,"แผน"),(1,"จริง")):
            c=ws.cell(r+k,11,t); c.font=Font(name=F,size=7,color="595959"); c.alignment=Alignment(horizontal="center"); c.border=bd
        act=ACTUAL.get(num,[]); done=PROGRESS.get(num,0)>=1
        lastact=max([b for _,b in act],default=None)
        for d in range(NDAY):
            day=START+dt.timedelta(d); cp=ws.cell(r,DC+d); ca=ws.cell(r+1,DC+d)
            if st<=day<=en:
                if ms: cp.value="◆"; cp.font=Font(name=F,bold=True,color="FFFFFF",size=8); cp.fill=fill(C_MS); cp.alignment=Alignment(horizontal="center")
                else: cp.fill=fill(C_PLAN)
            if inr(day,act):
                ca.fill=fill(C_LATE if day>en else C_ACT)
                if ms: ca.value="◆"; ca.alignment=Alignment(horizontal="center")
            elif st<=day<=en and day<TODAY and not done and not (lastact and lastact>=day):
                ca.fill=fill(C_MISS)
            wk_edge = d%7==0
            cp.border=Border(left=Side(style="medium" if wk_edge else "hair",color="404040" if wk_edge else "D9D9D9"),top=Side(style="thin",color="808080"))
            ca.border=Border(left=Side(style="medium" if wk_edge else "hair",color="404040" if wk_edge else "D9D9D9"),bottom=Side(style="thin",color="808080"),top=Side(style="hair",color="D9D9D9"))
        r+=2
last=r-1
widths={"A":6,"B":46,"C":5,"D":5,"E":16,"F":10,"G":10,"H":5,"I":7,"J":13,"K":5}
for k,v in widths.items(): ws.column_dimensions[k].width=v
ws.freeze_panes=ws.cell(HR+1,DC)
ws.sheet_view.zoomScale=85
ws.page_setup.orientation="landscape"; ws.page_setup.fitToWidth=1; ws.page_setup.fitToHeight=0
ws.sheet_properties.pageSetUpPr.fitToPage=True
lr=last+2
ws.cell(lr,2,"สี (แต้มสีลงช่อง):").font=Font(name=F,size=9,bold=True)
for i,(col,t) in enumerate(((C_PLAN,"แผน (แถวบน)"),(C_ACT,"ทำจริง ตามแผน (แถวล่าง)"),(C_LATE,"ทำจริง เลยกำหนด"),(C_MISS,"วันในแผนที่ผ่านไปแล้ว ยังไม่ได้ทำ"),(C_MS,"◆ จุดสำคัญ"),(C_TODAY,"วันนี้ (หัวตาราง)"))):
    ws.cell(lr+1+i,3).fill=fill(col); c=ws.cell(lr+1+i,4,t); c.font=Font(name=F,size=9)
ws.cell(lr+8,2,"แต่ละงานมี 2 แถว: บน = แผน, ล่าง = ทำจริง · หัวสัปดาห์สีแดง = สัปดาห์ปัจจุบัน · แก้ได้โดยแต้มสีเองในช่อง").font=Font(name=F,size=9,italic=True)

# ---------- Assumptions ----------
a=wb.create_sheet("สมมติฐาน")
a["A1"]="ที่มาของตัวเลข / สมมติฐาน"; a["A1"].font=Font(name=F,bold=True,size=13)
rows=[("CAD 15 ธ.ค. 2026","Fusion v118: ถาด/อินเสิร์ต/HW-517ตรงขนาดจริง; แก้จุดสัมผัสพิมพ์2ชิ้นแล้ว เตรียม33STLหุ่น+2STLcoupon/ZIP/HTML/CSV ตรวจmeshครบ ยังรอslicer/รูนำ/fit/IRจริง M1เปิด CAD90%","FACTS; print packagev118"),
("สถานะพิมพ์ 21 ธ.ค.","โจยืนยันDeck_Rearพิมพ์แล้ว ยังไม่ทราบวันพิมพ์/ค่าที่ใช้ ไม่มีผลfitบอร์ด/ไทร์/สาย ชิ้นหุ่นอื่นยังไม่ยืนยัน; J4รอซื้อTCRT5000ใหม่ M1เปิด ไม่เดาเปอร์เซ็นต์พิมพ์หรือเลื่อนmilestone","FACTS; PROJECT_STATE; Notebook"),
("ผลอินเสิร์ต 18 ธ.ค.","โจเลือกรู4.0ทั้งตัน/ทะลุจากลองฝังและลองขันสกรู มีภาพในNotebook; ไม่ทดสอบแรงยึดเพิ่ม ไม่แก้CADเดิม4.0; โจรายงานต่อE-stop/KCD4ครบ; เตรียมโค้ดIR32/33แยกตามPinmap ยังไม่มีผลAO/จ่ายไฟจริง M1ยังเปิดรอIR/fitอื่น","Notebook; FACTS; NEXT_STEPS"),
("เอกสาร 17 ธ.ค.","แก้สถานะ/คู่มือ; FlashStudio1.7.24บันทึกโปรไฟล์ทดสอบAD5MPro0.4แล้ว; อินเสิร์ต10 ทดลอง6+ใช้จริง4 ไม่มีสำรอง ยังรอผลจริง; DrawingDRAFT-04รอtemplate; จัดชุดย้ายเครื่องพร้อมSHA256/restoreไม่ทับไฟล์; บัญชีGoogleSheetsภายนอกGit M1เปิด","FACTS; NEXT_STEPS; migration/RESTORE"),
("ช่วงเวลา","14 สัปดาห์ = 98 วัน นับจาก พ. 25 พ.ย. 2026 ถึง อ. 2 มี.ค. 2027 (สัปดาห์เริ่มวันพุธ)","Joo สั่ง 25 พ.ย."),
("วันแข่ง/ส่งงาน","ยังไม่รู้วันจริง วางไว้วันสุดท้ายของสัปดาห์ 14 (2 มี.ค. 2027)","[สมมติ] รอ Joo"),
("รอของส่ง","เผื่อ 10 วัน (ร้านจีนส่งไทย); ถ้าซื้อร้านไทยเร็วขึ้น ~2-3 วัน แผนข้อ 3.4, 1.3 เลื่อนมาได้","[สมมติ]"),
("เวลาพิมพ์ 3D","ชุดv118มี33ชิ้น + 2coupon ปริมาตรทึบ1053.0469cm³ ไม่ใช่ปริมาณเส้นจริง; เวลาต้องอ่านจากslicer ตัวเลข37-62ชม.เป็นประมาณของแบบเก่า ยังไม่ยืนยันชุดนี้","doc 14; print packagev118"),
("ลำดับพิมพ์","coupon → Floor_A → Floor_B/Decks → แปรง/ถาด → กระโปรง/ฝาแบต → ฝาหน้า/หลัง → ตกแต่ง (เสี่ยงก่อน)","doc 14 §3"),
("งานของ Joo","J1-J9 ใน NEXT_STEPS.md วางไว้สัปดาห์ 1-3","NEXT_STEPS 25 พ.ย."),
("เป้าเวลา","ภารกิจ ≤ 2:40 จาก 3:00 นาที, OCR ≥ 95 %, เก็บเศษ ≥ 27/30, ถอดแบต ≤ 30 s","01_REQUIREMENTS"),
("ทีม","3 คน: Joo (CAD/จัดซื้อ/พิมพ์/ประกอบ/ไฟฟ้า), Sea (ESP32/นำทาง), Gun (เว็บ); OCR + YOLO = Joo (2 ธ.ค. 2026)","Joo 25 พ.ย. 2026"),
("วันหยุด","ไม่ได้ตัดวันหยุดปีใหม่ (31 ธ.ค.-1 ม.ค.) หรือช่วงสอบออก เพราะยังไม่รู้ตารางเรียน","[สมมติ]")]
for i,h in enumerate(["หัวข้อ","ค่าที่ใช้","ที่มา"],1):
    c=a.cell(3,i,h); c.font=Font(name=F,bold=True,color="FFFFFF"); c.fill=PatternFill("solid",fgColor="404040")
for r,(x,y,z) in enumerate(rows,4):
    if x.startswith("CAD 15 ธ.ค."): a.row_dimensions[r].height=75
    if x.startswith("เอกสาร 17 ธ.ค."): a.row_dimensions[r].height=75
    for i,v in enumerate((x,y,z),1):
        c=a.cell(r,i,v); c.font=Font(name=F,size=10); c.alignment=Alignment(wrap_text=True,vertical="top")
a.column_dimensions["A"].width=16; a.column_dimensions["B"].width=90; a.column_dimensions["C"].width=26
import os as _os
wb.save("autoDrommate_Gantt_14wk.xlsx")
_dst = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..", "..", "course_deliverables", "05_Final_Gantt_Chart", "autoDrommate_Gantt_14wk.xlsx")
wb.save(_dst)  # สำเนาในโฟลเดอร์งานส่ง (Joo 2026-11-26)
print(last)
