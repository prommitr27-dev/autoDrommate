# N20 × Floor_A — candidate 21 DEC 2026

**ยังไม่ใช่รุ่น Fusion ที่เซฟแล้ว และยังไม่อนุมัติให้ใส่ใน plate ใช้งานจริง**

สร้าง `06_Brush_Motor_Holder_N20_floor_clearance_CANDIDATE.stl` จาก STL v118 เดิม โดยลบเฉพาะเนื้อที่ซ้อน Floor_A ไม่ย้าย/หมุน/ย่อขยาย ไม่เพิ่มค่าเผื่อหรือเนื้อใหม่ ขนาดยัง 28 × 34 × 16.2 mm เดิม ไม่เขียนทับชุดพิมพ์ v118

ผลตรวจหลัง export/reload: หนึ่ง solid, watertight, winding ถูกต้อง; ซ้อน Floor_A เหลือ 0 mm³ จาก 30.602372 mm³; เนื้อที่ลบอยู่ x204.5–225, y23.78–36.22, z4.88–5.00 mm ในพิกัดประกอบ และไม่มีคู่ซ้อนใหม่กับอีก32ชิ้น ส่วนด้านบน z>5 รวมตำแหน่งช่องมอเตอร์/แกนคงเดิม ขนาด nominal นี้ไม่ใช่ผลรับรอง tolerance/แรงยึด/ประกอบจริง

[ผลตรวจและ SHA256](verification.json) · [เครื่องมือสร้าง](../../../engineering_project/tools/prepare_n20_floor_candidate.py)

ขั้นถัดไป: เปิด original `autoDrommate chassis v1` ที่เซฟ v118 และไม่มีงานแก้ค้าง → รัน **งานใหม่** preflight252 ที่เตรียมใน jobs_hold เมื่อพร้อม → ตรวจ native candidate → งาน apply/save แยกที่มี guard → export ชิ้นเปลี่ยนเข้ารุ่นใหม่ ตรวจ Slice ก่อนส่งพิมพ์ ห้ามรันงานเก่า/รีเซ็ต done-state ชุด 3 ชิ้น Floor_B + Brush Adapter + Brush_Head_Holder ใช้ v118 เดิมตามโจได้ โดยยังต้องตรวจ Preview ของ plate ใหม่

M1 ยังเปิด; จุด Deck_Rear/ฝาแบต/Skirt และ J4 คงค้างตาม NEXT_STEPS ไม่ใช่ส่วนที่แก้ใน candidate นี้
