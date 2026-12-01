# autoDrommate
Conceptual Design — สร้างชุดเอกสารใหม่ 2026-11-10

หุ่นยนต์กวาดฝุ่นแบบ Sweep-in โครง PETG Modular ขนาดกว้าง × ยาวรวมไม่เกิน 25 × 25 ซม. ใช้ Brio 4K 1 ตัวบน Pan-Tilt แปรงลูกกลิ้ง V-Shape ด้านหน้าเพียงชุดเดียว ไม่มีแปรงข้างวงกลม และแบตเตอรี่ LiPo 3S 5,200mAh

![รูปคอนเซ็ปต์ล่าสุด](assets/concept_robot_sweep_in.png)

รูปเป็นภาพแนวคิด ไม่ใช่แบบผลิต: ขนาดยาว 26–28 ซม. และข้อความ Li-ion ในรูปเป็นข้อมูลเก่า ให้ยึดข้อกำหนดในเอกสารแทน ความสูงและอุปกรณ์ภายในที่เหลือยังต้องยืนยัน

## เอกสารหลัก
- [Engineering project (Brief, Requirements, System options, State, Worklog)](engineering_project/)
  - [แผนงานที่ทำได้ก่อน](engineering_project/NEXT_STEPS.md)
  - [03 คำนวณเวลากวาด](engineering_project/03_CALC_COVERAGE.md)
  - [ผังจัดวางอุปกรณ์ v2](engineering_project/layout/layout_draft_v2.png) · [v1](engineering_project/layout/layout_draft_v1.png)
  - [04 คำนวณ/เหตุผลเลือกอุปกรณ์](engineering_project/04_CALC_COMPONENTS.md)
  - [05 ผังไฟและการเดินสาย](engineering_project/05_POWER_WIRING.md) · [ผังวงจร](engineering_project/wiring/schematic_v1.png)
  - [00 Brief](engineering_project/00_BRIEF.md) · [01 Requirements](engineering_project/01_REQUIREMENTS.md) · [02 System options มี/ไม่มี LiDAR](engineering_project/02_SYSTEM_OPTIONS_LiDAR.md) · [State](engineering_project/PROJECT_STATE.md) · [Worklog](engineering_project/WORKLOG.md)
- [AI Context](AI_CONTEXT.md)
- [Project Log](PROJECT_LOG.md)
- [Requirements](docs/REQUIREMENTS.md)
- [Mechanical Design](docs/MECHANICAL_DESIGN.md)
- [Hardware](docs/HARDWARE.md)
- [Arena and Test Plan](docs/ARENA_AND_TEST_PLAN.md)
- [Roadmap](docs/ROADMAP.md)
- [Codex Handoff](CODEX_HANDOFF.md)
- [Image provenance](assets/README.md)
- [ของจากหุ่นตัวเก่าที่ใช้อ้างอิง (OCR, ผังไฟ)](reference/old_robot/README.md)

## งานส่งรายวิชา
- [Proposal](course_deliverables/01_Proposal/README.md)
- [Engineering Drawing](course_deliverables/02_Engineering_Drawing/README.md)
- [Engineering Notebook](course_deliverables/03_Engineering_Notebook/README.md)
- [Presentation File](course_deliverables/04_Presentation_File/README.md)
- [Final Gantt Chart](course_deliverables/05_Final_Gantt_Chart/README.md)

ทั้งหมดเป็นโครงร่าง ยังไม่มี CAD ที่ยืนยันว่าเสร็จ ผลทดสอบจริง หรือหลักฐานส่งงาน
Repository: prommitr27-dev/autoDrommate เป็น **Private** (เปลี่ยน 2026-11-13) ต้นฉบับกติกาอยู่ที่ engineering_project/source/ ห้ามใส่ token หรือรหัสผ่าน