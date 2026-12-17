# Engineering Drawing

สถานะ: เตรียมแผน Drawing DRAFT-03 ตามชุดประกอบ/รายชิ้นและอ้างอิงรูปแบบชุดเก่าแล้ว (2026-12-17) — ยังไม่มีแผ่นแบบฉาย/PDF ฉบับส่งของ WARDEN และยังไม่ได้ส่ง

[แผนแผ่นแบบและรายการมิติในแม่แบบเดิม](TEMPLATE.md)

- **มี Drawing เก่าให้ดู:** [PDF ชุดเก่า15หน้า](<C:/Users/admin/Desktop/robot_archive_2026-12-15/pdf/ROBOT DRAWING SET 670610769.pdf>) · [SolidWorks ชุด Drawing](<C:/Users/admin/Desktop/robot_archive_2026-12-15/drawings/ROBOT DRAWINGS.SLDDRW>) · [SolidWorks ชุด BOM](<C:/Users/admin/Desktop/robot_archive_2026-12-15/drawings/ROBOT BOM.SLDDRW>) อยู่ใน archive นอกrepo ไม่ได้อยู่ในโฟลเดอร์งานส่งใหม่
- ใช้ชุดเก่าเป็นต้นแบบการจัดหน้า: A4แนวนอน, ภาพประกอบ+balloonและตารางชิ้นส่วน, แบบรายชิ้น Top/Front/Right-side พร้อมsectionเมื่อจำเป็น; มิติ/BOMของ WARDEN ต้องยึดv118 ไม่คัดค่าหุ่นเก่า
- ฐานอ้างอิง: Git `83f05d9`, Fusion v118 ตามผลตรวจ job251 วันที่ 2026-12-15; รอบนี้ตรวจเอกสาร/ไฟล์ ไม่ได้เปิด Fusion หรือคิว CAD
- ลำดับแบบ: **ทั้งหุ่น → ชุดใหญ่/ชั้นพร้อมตารางชิ้นส่วน → แบบรายละเอียดรายชิ้น** ใช้รหัส G/A/P และภาคผนวกT
- แบ่งชุดใหญ่เป็น **A01ฐานล่าง/ระบบกวาด, A02ชั้นบน/แท่นอุปกรณ์, A03เปลือก/ฝาครอบ** ทุกชุดมี BOM ของตัวเองและอ้างแบบ P โดยไม่เขียนชิ้นซ้ำ
- ชิ้นพิมพ์หุ่น33ตำแหน่งใช้ **29แบบรายชิ้น** หลังรวมคู่ Eye, Wheel_Liner, Stripe, Cover_Post เป็นแบบเดียวคู่ละ2ชิ้นตาม [ผลตรวจไฟล์](PART_REUSE_AUDIT.json); Fender_L/Rและกระโปรง4ชิ้นยังแยกแบบ
- ทะเบียนเสนอ2แบบภาพรวม + 3แบบชุดใหญ่ + 29แบบรายชิ้น + ภาคผนวกcoupon2ชิ้นหนึ่งชุด; จำนวนแผ่นจริงขึ้นกับการจัดหน้าและการยืนยัน native
- โจแจ้งว่าเริ่มทดลองพิมพ์ชิ้นเทสแล้ว ยังไม่มีผลฝังอินเสิร์ต; รูนำ/IR/fit ยังรอหลักฐาน และ **M1 ยังเปิด**
- งานถัดไปด้านเอกสาร: วาง G00/G01 แล้วจัด A01/A02/A03 พร้อม BOM ก่อนทำแบบ P รายชิ้นจาก native revision ที่ยืนยันแล้ว; ตรวจ feature/วัสดุ/toleranceของคู่ที่ใช้แบบร่วมก่อนออกแบบฉบับส่ง

สถานะกลาง: [FACTS](../../engineering_project/FACTS.md) · [PROJECT_STATE](../../engineering_project/PROJECT_STATE.md) · [NEXT_STEPS](../../engineering_project/NEXT_STEPS.md)
