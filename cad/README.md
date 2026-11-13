# cad/ — แบบหุ่นใน Fusion 360 (Joo เลือก Fusion 2026-11-13)

สคริปต์สร้างชิ้นจากตัวเลขใน engineering_project/ (06 layout v3, 07 แบ่งชิ้นพิมพ์)

## วิธีรันสคริปต์
1. `git pull` repo นี้บนเครื่องที่มี Fusion
2. Fusion: **Utilities > Add-Ins > Scripts and Add-Ins** (หรือกด Shift+S)
3. แท็บ Scripts กดเครื่องหมาย **+** ข้าง "My Scripts" แล้วเลือกโฟลเดอร์ `cad/fusion_scripts/<ชื่อสคริปต์>`
4. เลือกสคริปต์แล้วกด **Run** → เปิดไฟล์ใหม่ที่ยังไม่บันทึก
5. บันทึกเป็น `autoDrommate chassis v1` บน cloud

| สคริปต์ | สร้างอะไร |
|---|---|
| `BuildFloorV1` | พื้น A (200x190) + B (200x60), รอยต่อซ้อน 20 mm, รูน็อต M3 8 รู + หัวจมใต้พื้น, รูหมุด 2 รู, ร่องหลบล้อ, บ่า + รูยึด bracket มอเตอร์ |
| `BuildMotorBracketV1` | bracket มอเตอร์ 25GA ตัว L x2 จาก drawing (26.3 x 32.5 x 34, หนา 3.1, แกนสูง 21) วางในบ่าพื้น A (รันหลัง BuildFloorV1) |
| `BuildUpperDeckV1` | ชั้นบน หน้า (200x120) + ท้าย (200x115) เพิ่มลงในแบบที่เปิดอยู่ (รันหลัง BuildFloorV1), ความสูง deck_z 45 mm [สมมติ] |
