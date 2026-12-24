# Engineering Drawing

**24 ธ.ค. — สถานะ CAD:** งาน 289 ตรวจแบบอ่านอย่างเดียวว่า Fusion บันทึก v125 และเป็นรุ่นล่าสุด ไม่มีงานแก้ค้าง รวม 378 solids และ timeline 1025 โดยถอด Top_Handle และอุดรูยึด Ø3.2 สองรูบน Cover_Rear ตั้งแต่ v123 งาน 283 รักษาผิวรูใช้งาน 180 ผิวระหว่างเก็บรูเลิกใช้ 14 จุดใน v124 ส่วน v125 อุดรู ESP32 เก่าบน Deck_Front เพิ่ม 4 รู งาน 289 ยืนยันรูเลิกใช้รวม 18 จุดใน 4 ชิ้น พร้อมเก็บผิวปลั๊กบน Floor_B ตรวจผ่านผิวทรงกระบอก/ทรงกรวยของช่องใช้งาน 176 ส่วนและช่องร้อยสาย 3 ช่อง อีก 373 solids คงเดิม

STL ละเอียดจาก native v125 ผ่านการตรวจทั้งห้าชิ้น และรวมไฟล์แก้จาก [PR #5](https://github.com/prommitr27-dev/autoDrommate/pull/5) ที่ commit `b7dac3f` เข้า main ของเครื่องแล้ว ตรวจ SHA ครบ 32 ตำแหน่งใน [ทะเบียนชุดประกอบ](../../cad/print_packages/v125_hole_cleanup_2026-12-23/assembly_print_catalog.json) ดู [คู่มือชุด v125](../../cad/print_packages/v125_hole_cleanup_2026-12-23/README.md) และ [ผลตรวจ mesh](../../cad/print_packages/v125_hole_cleanup_2026-12-23/mesh_verification.json) งานเก็บผิวไม่สั่งพิมพ์ชิ้นเดิมซ้ำ

โจส่งภาพ Deck_Front ที่พิมพ์เสร็จแล้ววันที่ 23 ธ.ค. ส่วน N20 v122 มีรายงานกำลังพิมพ์วันที่ 22 ธ.ค. และยังรอผลลองสวม

ทะเบียนปัจจุบันมี 32 ตำแหน่ง ใช้ 28 แบบรายชิ้นหลังรวม 4 คู่ เลิกใช้ P26 และคงเลขอื่นตามเดิม รอ template ของโจเพื่อออก Drawing จาก v125 อ้าง [ทะเบียนตำแหน่งและหน้าที่ของรู](../../cad/review/v125_hole_register_2026-12-24.json)


**ประวัติแหล่งแบบ:** Fusionv122/งาน272 (22ธ.ค.) N20ช่อง11.8×9.9เพิ่มรวม0.4 คงพื้น/แกน/รูยึด อีก382solidsเดิม กำลังพิมพ์คู่Deck_Front ยังรอfitจริง/templateโจ ไม่มีSTEPหรือDrawing/PDFใหม่

สถานะ: เตรียมแผน Drawing DRAFT-04 สำหรับ SolidWorks แล้ว (2026-12-17) — **รอ template จากโจและทำแผนไว้ก่อน** ยังไม่แปลงไฟล์หรือสร้างแผ่นแบบ/PDF ฉบับส่ง

[แผนแผ่นแบบและรายการมิติในแม่แบบเดิม](TEMPLATE.md)

- ปลายทางที่โจยืนยัน: **Fusion revision ที่ยืนยัน → STEP → SolidWorks Part/Assembly → SolidWorks Drawing ตาม template → PDF** รอบนี้บันทึกแผนเท่านั้น ยังไม่เปิดโปรแกรม/คิว CAD หรือส่งออกไฟล์
- Template ที่โจจะส่งเป็นตัวกำหนดกรอบ/กระดาษ/title block; Drawing เก่าใช้ดูรูปแบบและลำดับเนื้อหาไว้ก่อน
- **มี Drawing เก่าให้ดู:** [PDF ชุดเก่า15หน้า](<C:/Users/admin/Desktop/robot_archive_2026-12-15/pdf/ROBOT DRAWING SET 670610769.pdf>) · [SolidWorks ชุด Drawing](<C:/Users/admin/Desktop/robot_archive_2026-12-15/drawings/ROBOT DRAWINGS.SLDDRW>) · [SolidWorks ชุด BOM](<C:/Users/admin/Desktop/robot_archive_2026-12-15/drawings/ROBOT BOM.SLDDRW>) อยู่ใน archive นอกrepo ไม่ได้อยู่ในโฟลเดอร์งานส่งใหม่
- ชุดเก่าเป็น A4แนวนอน มีภาพประกอบ+balloonและตารางชิ้นส่วน แล้วตามด้วยแบบรายชิ้น Top/Front/Right-sideพร้อมsection ใช้อ้างอิงลำดับเนื้อหา; กรอบจริงรอtemplateใหม่ มิติ/BOM ของ WARDEN อ้างสถานะ native ข้างต้น; v118ด้านล่างเป็นฐานประวัติ
- ฐานอ้างอิง: Git `83f05d9`, Fusion v118 ตามผลตรวจ job251 วันที่ 2026-12-15; รอบนี้ตรวจเอกสาร/ไฟล์ ไม่ได้เปิด Fusion หรือคิว CAD
- ลำดับแบบ: **ทั้งหุ่น → ชุดใหญ่/ชั้นพร้อมตารางชิ้นส่วน → แบบรายละเอียดรายชิ้น** ใช้รหัส G/A/P และภาคผนวกT
- แบ่งชุดใหญ่เป็น **A01ฐานล่าง/ระบบกวาด, A02ชั้นบน/แท่นอุปกรณ์, A03เปลือก/ฝาครอบ** ทุกชุดมี BOM ของตัวเองและอ้างแบบ P โดยไม่เขียนชิ้นซ้ำ
- ชิ้นพิมพ์หุ่น 32 ตำแหน่งใช้ **28 แบบรายชิ้น** หลังรวมคู่ Eye, Wheel_Liner, Stripe, Cover_Post เป็นแบบเดียวคู่ละ2ชิ้นตาม [ผลตรวจไฟล์](PART_REUSE_AUDIT.json); Fender_L/Rและกระโปรง4ชิ้นยังแยกแบบ
- ทะเบียนเสนอ2แบบภาพรวม + 3แบบชุดใหญ่ + 28 แบบรายชิ้น + ภาคผนวกcoupon2ชิ้นหนึ่งชุด; จำนวนแผ่นจริงขึ้นกับการจัดหน้าและการยืนยัน native
- โจแจ้งว่าเริ่มทดลองพิมพ์ชิ้นเทสแล้ว ยังไม่มีผลฝังอินเสิร์ต; รูนำ/IR/fit ยังรอหลักฐาน และ **M1 ยังเปิด**
- งานถัดไปเมื่อโจพร้อมให้เริ่ม: ตรวจtemplateและรุ่นSolidWorks ยืนยันnative revision/frame เตรียมSTEPและตรวจผลนำเข้า ก่อนวาง G00/G01 → A01/A02/A03+BOM → Pรายชิ้น; รายละเอียดและจุดตรวจอยู่ในแม่แบบ

สถานะกลาง: [FACTS](../../engineering_project/FACTS.md) · [PROJECT_STATE](../../engineering_project/PROJECT_STATE.md) · [NEXT_STEPS](../../engineering_project/NEXT_STEPS.md)
