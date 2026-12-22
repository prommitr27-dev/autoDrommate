# Engineering Drawing

**แหล่งแบบล่าสุด:** Fusionv122/งาน272 (22ธ.ค.) N20ช่อง11.8×9.9เพิ่มรวม0.4 คงพื้น/แกน/รูยึด อีก382solidsเดิม กำลังพิมพ์คู่Deck_Front ยังรอfitจริง/templateโจ ไม่มีSTEPหรือDrawing/PDFใหม่

สถานะ: เตรียมแผน Drawing DRAFT-04 สำหรับ SolidWorks แล้ว (2026-12-17) — **รอ template จากโจและทำแผนไว้ก่อน** ยังไม่แปลงไฟล์หรือสร้างแผ่นแบบ/PDF ฉบับส่ง

[แผนแผ่นแบบและรายการมิติในแม่แบบเดิม](TEMPLATE.md)

- ปลายทางที่โจยืนยัน: **Fusion revision ที่ยืนยัน → STEP → SolidWorks Part/Assembly → SolidWorks Drawing ตาม template → PDF** รอบนี้บันทึกแผนเท่านั้น ยังไม่เปิดโปรแกรม/คิว CAD หรือส่งออกไฟล์
- Template ที่โจจะส่งเป็นตัวกำหนดกรอบ/กระดาษ/title block; Drawing เก่าใช้ดูรูปแบบและลำดับเนื้อหาไว้ก่อน
- **มี Drawing เก่าให้ดู:** [PDF ชุดเก่า15หน้า](<C:/Users/admin/Desktop/robot_archive_2026-12-15/pdf/ROBOT DRAWING SET 670610769.pdf>) · [SolidWorks ชุด Drawing](<C:/Users/admin/Desktop/robot_archive_2026-12-15/drawings/ROBOT DRAWINGS.SLDDRW>) · [SolidWorks ชุด BOM](<C:/Users/admin/Desktop/robot_archive_2026-12-15/drawings/ROBOT BOM.SLDDRW>) อยู่ใน archive นอกrepo ไม่ได้อยู่ในโฟลเดอร์งานส่งใหม่
- ชุดเก่าเป็น A4แนวนอน มีภาพประกอบ+balloonและตารางชิ้นส่วน แล้วตามด้วยแบบรายชิ้น Top/Front/Right-sideพร้อมsection ใช้อ้างอิงลำดับเนื้อหา; กรอบจริงรอtemplateใหม่ มิติ/BOMของ WARDENยึดv122ตามงาน272; v118ด้านล่างเป็นฐานประวัติ
- ฐานอ้างอิง: Git `83f05d9`, Fusion v118 ตามผลตรวจ job251 วันที่ 2026-12-15; รอบนี้ตรวจเอกสาร/ไฟล์ ไม่ได้เปิด Fusion หรือคิว CAD
- ลำดับแบบ: **ทั้งหุ่น → ชุดใหญ่/ชั้นพร้อมตารางชิ้นส่วน → แบบรายละเอียดรายชิ้น** ใช้รหัส G/A/P และภาคผนวกT
- แบ่งชุดใหญ่เป็น **A01ฐานล่าง/ระบบกวาด, A02ชั้นบน/แท่นอุปกรณ์, A03เปลือก/ฝาครอบ** ทุกชุดมี BOM ของตัวเองและอ้างแบบ P โดยไม่เขียนชิ้นซ้ำ
- ชิ้นพิมพ์หุ่น33ตำแหน่งใช้ **29แบบรายชิ้น** หลังรวมคู่ Eye, Wheel_Liner, Stripe, Cover_Post เป็นแบบเดียวคู่ละ2ชิ้นตาม [ผลตรวจไฟล์](PART_REUSE_AUDIT.json); Fender_L/Rและกระโปรง4ชิ้นยังแยกแบบ
- ทะเบียนเสนอ2แบบภาพรวม + 3แบบชุดใหญ่ + 29แบบรายชิ้น + ภาคผนวกcoupon2ชิ้นหนึ่งชุด; จำนวนแผ่นจริงขึ้นกับการจัดหน้าและการยืนยัน native
- โจแจ้งว่าเริ่มทดลองพิมพ์ชิ้นเทสแล้ว ยังไม่มีผลฝังอินเสิร์ต; รูนำ/IR/fit ยังรอหลักฐาน และ **M1 ยังเปิด**
- งานถัดไปเมื่อโจพร้อมให้เริ่ม: ตรวจtemplateและรุ่นSolidWorks ยืนยันnative revision/frame เตรียมSTEPและตรวจผลนำเข้า ก่อนวาง G00/G01 → A01/A02/A03+BOM → Pรายชิ้น; รายละเอียดและจุดตรวจอยู่ในแม่แบบ

สถานะกลาง: [FACTS](../../engineering_project/FACTS.md) · [PROJECT_STATE](../../engineering_project/PROJECT_STATE.md) · [NEXT_STEPS](../../engineering_project/NEXT_STEPS.md)
