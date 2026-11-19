# PROJECT_STATE

- Project: หุ่นทำความสะอาดอ่านมิเตอร์น้ำและไฟ (หุ่นตัวใหม่)
- Version: 0.2 (ย้ายมา autoDrommate 2026-11-13)
- Phase: 1 (Requirements)
- Current gate: G1 — รอ Joo อนุมัติ (G0 approved 2026-10-26)
- Approved decisions: โครง 3D print PETG (เปลี่ยนจาก PLA+ 2026-11-13); ขนาด ≤ 25 x 25 cm (เป้าหมายของ Joo); ออกแบบใหม่ทั้งหมด ถอดง่าย บำรุงรักษาง่าย มีเปลือกปิด; แบต LiPo 3S 2,200mAh ก้อนเดิม; ตัวถังแบบรถยนต์ใกล้รูปคอนเซ็ปต์ ฝาเปิดช่องแบต อุปกรณ์มีช่องของตัวเอง; CAD ใน SolidWorks; ชิ้นโลหะ (น็อต แบริ่ง เพลา) ใช้ได้; ใช้อุปกรณ์ตัวเก่าต่อ ยกเว้นตัวแปลงไฟและโมดูลขับมอเตอร์ที่จะเปลี่ยนให้เล็กลง; กวาดฝุ่นอย่างเดียว; **ไม่ใช้ LiDAR → เคส B (encoder + IMU + ToF) — Joo ถามอาจารย์ 2026-11-19**; Brio 2 ตัว (หน้านำทาง + Pan-Tilt อ่านมิเตอร์) — Joo 2026-11-19
- Known values: กติกาจาก source/Mission_Specs_271391.pdf (3 นาที, สนาม L 3.5 m², ขยะ 30 ชิ้น, มิเตอร์น้ำ 3 จุดหน้าปัดกลม 10 cm, มิเตอร์ไฟ 3 ตัว 10x10 cm); มิเตอร์น้ำสูง 5 cm, มิเตอร์ไฟสูง 60 cm (หน้าปัดจากพื้น); งบ 6,000 ไม่รวม ESP32/Pi 5/กล้อง; เศษทดสอบฟิลาเมนต์ 5x5x5 mm; ปริ้นได้ 20x20 cm; กำแพงสนามสูง 40 cm; LiDAR ไม่ใช้ (กติกา); ต้องซื้อ IMU
- Latest drawings (2026-11-13): ผังไฟ v2 + ผังสัญญาณ v2 (wiring/), layout v3 (layout/), วิเคราะห์ใน 06_LAYOUT_V3_ANALYSIS.md; สคริปต์สร้างภาพอยู่ใน tools/; แบ่งชิ้นพิมพ์ + รอยต่อ v1 ใน 07_PRINT_SPLIT_JOINTS.md (print/print_split_v1.png)
- Assumptions: ดู 00_BRIEF.md ข้อ 5
- Open questions: ดู 00_BRIEF.md ข้อ 6
- Risks: ไม่มี LiDAR → ตำแหน่งคลาดสะสม ต้องแก้ค่ากับกำแพงด้วย ToF (02 เคส B); เปลือกปิดต้องระบายความร้อน; มิเตอร์น้ำสูงแค่ 5 cm อาจถ่ายยาก
- Requirement IDs: R-F01..14, R-P01..06, R-C01..08, R-S01..04, R-I01..03 (ดู 01_REQUIREMENTS.md)
- Branch/remote: main @ prommitr27-dev/autoDrommate (Private ตั้งแต่ 2026-11-13) — ประวัติเดิมอยู่ที่ dormmate-robot branch engineering/meter-cleaner-robot
- GitHub sync: ดู WORKLOG.md
