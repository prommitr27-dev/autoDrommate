# N20 × Floor_A — candidate 21 DEC 2026

**เก็บเป็นหลักฐานcandidateก่อนแก้ — รุ่นใช้งานต่อคือ [native v119 ที่เซฟและตรวจแล้ว](../../print_packages/v119_N20_clearance_2026-12-21/README.md)** ตัวcandidateนี้ไม่ใช่ไฟล์แทนรุ่นใหม่

สร้าง `06_Brush_Motor_Holder_N20_floor_clearance_CANDIDATE.stl` จาก STL v118 เดิม โดยลบเฉพาะเนื้อที่ซ้อน Floor_A ไม่ย้าย/หมุน/ย่อขยาย ไม่เพิ่มค่าเผื่อหรือเนื้อใหม่ ขนาดยัง 28 × 34 × 16.2 mm เดิม ไม่เขียนทับชุดพิมพ์ v118

ผลตรวจหลัง export/reload: หนึ่ง solid, watertight, winding ถูกต้อง; ซ้อน Floor_A เหลือ 0 mm³ จาก 30.602372 mm³; เนื้อที่ลบอยู่ x204.5–225, y23.78–36.22, z4.88–5.00 mm ในพิกัดประกอบ และไม่มีคู่ซ้อนใหม่กับอีก32ชิ้น ส่วนด้านบน z>5 รวมตำแหน่งช่องมอเตอร์/แกนคงเดิม ขนาด nominal นี้ไม่ใช่ผลรับรอง tolerance/แรงยึด/ประกอบจริง

[ผลตรวจและ SHA256](verification.json) · [เครื่องมือสร้าง](../../../engineering_project/tools/prepare_n20_floor_candidate.py)

ผลต่อเนื่อง: ตรวจnative253/254 → แก้/save256 → ยืนยันv119/export257แล้ว ไม่ต้องรัน252ซ้ำ (252หยุดที่temporaryexportและเก็บlogไว้) ใช้STLv119จากลิงก์ด้านบนเพื่อตรวจSlice ไม่ใช้candidateนี้แทนไฟล์จากnative ชุด3ชิ้นของโจคงเดิม

M1 ยังเปิด; จุด Deck_Rear/ฝาแบต/Skirt และ J4 คงค้างตาม NEXT_STEPS ไม่ใช่ส่วนที่แก้ใน candidate นี้
