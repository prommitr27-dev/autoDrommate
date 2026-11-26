# WORKLOG

## 2026-10-26 — G0 brief
- Action: รับโจทย์หุ่นตัวใหม่จาก Joo และเขียน brief
- Files: 00_BRIEF.md, PROJECT_STATE.md, WORKLOG.md
- Evidence checked: ข้อความของ Joo ในแชท, CLAUDE.md ของ repo (รายการอุปกรณ์ตัวเก่า)
- Decisions: ยังไม่มีการเลือกอุปกรณ์ (ตามกฎ G0)
- Next: รอ Approve G0 แล้วทำ Requirements (G1)

## 2026-10-26 — G0 brief อัปเดต
- Action: ใส่คำตอบของ Joo (มิเตอร์น้ำ 2x2 cm, ขนาดหุ่นไม่จำกัด, ระยะเข้าใกล้ >=10 cm, กำหนดส่ง/rubric ยังไม่รู้)
- Files: 00_BRIEF.md, WORKLOG.md
- Next: รอ Approve G0

## 2026-10-26 — G0 ยืนยันคำตอบ
- Action: Joo ยืนยันระยะจอด >=10 cm และมิเตอร์น้ำเป็นตัวเลขพิมพ์
- Files: 00_BRIEF.md, WORKLOG.md
- Next: รอ Approve G0

## 2026-10-26 — G0 approved, G1 draft
- Action: Joo พิมพ์ Approve G0; เขียน Requirements draft
- Files: 01_REQUIREMENTS.md, PROJECT_STATE.md, WORKLOG.md
- Evidence checked: คำตอบของ Joo, CLAUDE.md ของ repo
- Decisions: ค่าเป้าหมายที่มีป้าย (เสนอ) ยังไม่ยืนยัน
- Next: รอ Approve G1 และคำตอบ Q1-Q4

## 2026-10-26 — G1 rev 0.2 จากเอกสารกติกา
- Action: Joo ส่งเอกสาร Mission Specs; เขียน Requirements ใหม่ตามกติกา และแก้ข้อมูลมิเตอร์น้ำใน brief
- Files: source/Mission_Specs_271391.pdf, 01_REQUIREMENTS.md, 00_BRIEF.md, PROJECT_STATE.md, WORKLOG.md
- Evidence checked: Mission Specs ทั้ง 9 หน้า
- Next: รอคำตอบ Q1-Q5 และ Approve G1

## 2026-10-26 — G1 rev 0.3
- Action: ใส่คำตอบของ Joo (ส่งผลเข้า dashboard, จุดเริ่มโซนขวาล่าง, ไม่บังคับกลับ, หน้าปัดน้ำหันขึ้น, ค่าเป้าหมาย OK, ArUco ยังไม่รู้)
- Files: 01_REQUIREMENTS.md, source/start_area_from_Joo.png, WORKLOG.md
- Next: รอ Approve G1

## 2026-11-13 — เทียบกับ repo autoDrommate
- Action: Joo ยืนยัน โครงเปลี่ยนเป็น PETG (ต้องการความแข็งแรง), แบตใช้ LiPo 3S 2,200mAh ก้อนเดิม, จำนวนกล้อง (1 หรือ 2) จะคุยกันอีกครั้ง
- Files: 00_BRIEF.md, 01_REQUIREMENTS.md (R-C03, R-C04), WORKLOG.md
- Open: ขนาด 25 x 25 cm ใน autoDrommate มาจากไหน, จำนวนกล้อง
- Update 2026-11-13: ขนาด 25 x 25 cm เป็นเป้าหมายออกแบบที่ Joo ตั้งเอง (ไม่ใช่กติกา) ใส่ใน R-C07 และ brief แล้ว ที่ยังเปิดคือจำนวนกล้อง
- Update 2026-11-13: Joo เพิ่มปัญหาตัวเก่าข้อ 3 อุปกรณ์ภายในกระจาย สายไฟพันกัน -> brief ข้อ 3 และ R-F11 (Must)
- Update 2026-11-13: Joo เพิ่มปัญหาตัวเก่าข้อ 4 แปรงเสียงดัง -> brief ข้อ 4 และ R-F12 (ค่า dB TBD)
- Update 2026-11-13: Joo ต้องการออกแบบใหม่ทั้งหมด ถอดง่าย บำรุงรักษาง่าย สวยงามมีเปลือกปิด -> R-F13, R-F14
- Update 2026-11-13: ขยะไม่บังคับครบ 30 ข้ามชิ้นที่เสี่ยงออกนอกสนาม (R-P02); เสียงดังมาจาก N20 (R-F12, brief)
- Update 2026-11-13: กำแพงสูง 40 cm, มี LiDAR (รุ่นไม่รู้), จะซื้อ IMU, กติกา LiDAR ไม่รู้ -> ร่าง 02_SYSTEM_OPTIONS_LiDAR.md (เคส A มี / B ไม่มี LiDAR)

## 2026-11-13 — ย้ายมา autoDrommate
- Action: Joo สั่งย้ายงานหุ่นตัวใหม่มาที่ repo autoDrommate; ไม่ย้าย source/ (Mission Specs ต้นฉบับอาจารย์ + รูปสนาม) เพราะ repo นี้เป็น Public
- Files: engineering_project/*
- Update 2026-11-13: Joo เปลี่ยน repo เป็น Private (ตรวจแล้ว) แล้วย้าย source/ (Mission Specs + รูปจุดเริ่ม) มาด้วย
- Update 2026-11-13: ร่าง 03_CALC_COVERAGE.md (G3) แปรง 16 cm แถวตามยาว -> ~0.20 m/s, ~60 rpm ที่ล้อ (สมมติฐานหลายค่า)
- Update 2026-11-13: Joo บรีฟรูปลักษณ์: ใกล้รูปคอนเซ็ปต์, เฟรม+แผงปิดแบบรถยนต์, ฝาช่องแบต, อุปกรณ์มีช่องของตัวเอง, SolidWorks -> R-F15, R-F16
- Update 2026-11-13: GA370 = 220 rpm -> ~0.75 m/s สูงสุด พอ (ใช้ ~27-41%); ทำ SolidWorks ร่วมกัน Joo + Claude; ร่างผังจัดวาง layout/layout_draft_v1 (ขนาดสมมติ)
- Update 2026-11-13: Joo ถามเรื่องบาลานส์ (ล้อประคองท้าย) -> เสนอ CG หลังเพลา ~15-20 mm (ล้อขับรับ ~80%), แบตท้ายเป็นตัวถ่วง, ตัวกันทิ่มหน้าลอย ~2 mm ถ้าจำเป็น; รอน้ำหนักจริงเพื่อคำนวณ CG. Joo ถาม Pan-Tilt บัง LiDAR -> เสนอ LiDAR สูงสุด Pan-Tilt ย้ายหน้าต่ำกว่า (รอ Joo เลือก)
- Update 2026-11-13: Joo อยากให้หุ่นมีเชป ไม่เหลี่ยม -> เสนอ fillet R25-35, จมูกลาด, ซุ้มล้อ, หลังคาโค้ง, สองสี, รอยต่อแผงตามเส้นสไตล์ (รอ Joo ตอบว่าจะเอาภาพร่างทรงเปลือก v2 ไหม)
- Update 2026-11-13: ใช้ MG996R ต่อ (แรงสู้สายกล้อง); ตัวเก่ามีอาการ servo กระตุก -> เสนอไฟแยก+ตัวเก็บประจุ, กราวด์ร่วม, PWM จาก ESP32 ที่นิ่ง, เดินสาย USB ผ่านแกนหมุน, ทดสอบหาสาเหตุ
- Update 2026-11-13: Joo ยืนยันว่า servo กระตุกตอนสายกล้องรั้ง -> R-F17 + แนวทางกลไก Pan-Tilt ใน docs/MECHANICAL_DESIGN.md
- Update 2026-11-13: driver เสนอ Cytron MDD3A; Joo เลือกราง 6 V แยกด้วย buck สำหรับมอเตอร์ล้อ+แปรง
- Update 2026-11-13: servo ใช้ MINI560 5 V 5 A แยกอีกตัว (ลองก่อน)
- Update 2026-11-13: IMU ยังไม่ซื้อ เว้นที่ยึด + ขั้วต่อ I2C ไว้ (Joo)
- Update 2026-11-13: ToF = VL53L0X (Joo OK); Joo ตั้งกฎ: ทุกอุปกรณ์/ทุกขั้นต้องมีการคำนวณ -> เริ่ม 04_CALC_COMPONENTS.md
- Update 2026-11-13: stall GA370 = 2 A (Joo) -> เลือก MDD3A; หาน้ำหนักจากเว็บ; CG: ต้องย้ายเพลาล้อมา y≈115-120 mm (ร่าง v1 หน้าทิ่ม)
- Update 2026-11-13: ใช้แปรงลูกกลิ้งตัวเดิม (ขนาดยังไม่รู้ drawing เก่าไม่มีมิติ)
- Update 2026-11-13: แปรงเดิมยาว 160 mm -> 03 ใช้กรณี 16 cm (0.20 m/s, 59 rpm)
- Update 2026-11-13: N20 เดิม 80 rpm 6 V -> ปลายขน 0.17 m/s < ความเร็วหุ่น 0.20 m/s แปรงจะดันขยะ; ต้องการ ~290 rpm
- Update 2026-11-13: Joo หามอเตอร์แปรงเอง ออกแบบตามขนาด N20; เสนอรางมอเตอร์ MINI560 5 V แทน 6 V
- Update 2026-11-13: รางมอเตอร์ = XL4005 6 V (Joo เลือก)
- Update 2026-11-13: ESP32 มี buck แยก (Joo); ผังจัดวาง v2: เพลา y=110, Pan-Tilt หน้า, LiDAR เสาท้ายสูงสุด, buck x4
- Update 2026-11-13: buck 4 ตัว (Joo OK); ESP32 เสนอ Mini360 5 V
- Update 2026-11-13: ESP32 = Mini360 5 V (Joo OK); ผังไฟและสัญญาณ v1 (05_POWER_WIRING.md) ฟิวส์ 10 A, XT60, E-stop ตัดราง servo+มอเตอร์, ตัวแบ่งแรงดัน 30k/10k, MOSFET แปรง (รอ Joo ยืนยัน)
- Update 2026-11-13: Joo ต้องการตัดระบบ 2 ทาง -> ปุ่มกด + สวิตช์ MOSFET kill (ESP32 EN fail-safe + Pi GPIO)
- Update 2026-11-13: Joo ยืนยัน MOSFET แปรง + ตัดระบบ 2 ทาง
- 2026-11-13: recap วงจรเทียบแหล่งข้อมูลภายนอก (05 หัวข้อ 6) แยกจำเป็น/ลดได้; MDD3A ใหญ่ 84.5x62 ต้องแก้ layout; รอ Joo ตัดสิน L1 (ใช้ EN ของ buck แทน MOSFET kill)
- 2026-11-13: Joo เลือก L1 (ตัดระบบด้วยขา EN ของ buck แทน MOSFET kill); เพิ่มพัดลมเป่าลมเข้า คำนวณ ~13.5 W → ~2.4 CFM → เสนอ 40 mm 5 V (05 หัวข้อ 7)
- 2026-11-13: พัดลมหมุนเต็มรอบตลอด ต่อตรงราง 5 V (Joo เลือก ไม่ใช้ขา ESP32)
- 2026-11-13: พัดลมเปลี่ยนเป็น PWM เปิดปิดเอง คุมจาก GPIO ของ Pi (ไม่ใช้ขา ESP32); นับขา ESP32 = 18-20 จาก ~23
- 2026-11-13: วาดผังไฟ v2, ผังสัญญาณ v2, layout v3 + วิเคราะห์ (06); สคริปต์ใน tools/
- 2026-11-13: แบ่งชิ้นพิมพ์ 11 ชิ้น (≤190) + คำนวณรอยต่อ/ความตรงล้อ (07)
- 2026-11-13: Joo ยืนยันพิมพ์ได้เต็ม 200 → แผ่นหลักกว้าง 200 (07 v1.1)
- 2026-11-13: Joo เลือก Fusion; สคริปต์ cad/fusion_scripts/BuildFloorV1 (พื้น A/B v1); รอยต่อพื้นเปลี่ยนเป็นน็อตทะลุ + nyloc
- 2026-11-13: BuildFloorV1 + หัวจมใต้พื้น; เพิ่ม BuildUpperDeckV1 (ชั้นบน 2 ชิ้น)
- 2026-11-19: Joo ถามอาจารย์แล้ว ไม่ใช้ LiDAR → เคส B (encoder + IMU + ToF); ตัดเสา LiDAR ท้ายออกจากแผน (ยังไม่เคยสร้างใน Fusion); IMU ต้องซื้อ; จำนวน Brio รอเลือก
- 2026-11-19: Joo เลือก Brio 2 ตัว (B1): ตัวหน้านำทาง + ตัวบน Pan-Tilt อ่านมิเตอร์
- 2026-11-20: Job 102 ใน Fusion ผ่าน (ชน 11 คู่ที่รู้แล้วเท่านั้น); ตรวจมุมมอง ToF/Brio นำทาง/Brio มิเตอร์ (12_FOV_CHECK.md)
- 2026-11-20: ช่องร้อยสาย 3 ช่องในชั้นบน (AddWirePassV1, job 106 ไม่มีชนใหม่), แผนเดินสาย 13, CG v7 จากตำแหน่ง Fusion (2154 g, หลังแกน 13.1, สูง 71), แผนพิมพ์ 14 (~850 g, 37–62 ชม.), สีชิ้นตกแต่ง + STL 31 ไฟล์ (job 103)
- 2026-11-20 23:42: Joo สั่งขยายช่องล้อ (WidenWheelNotchV1: ยาง-พื้น A 1.75 → 2.75 mm) + ใส่ KCD4/ฟิวส์ (AddFuseSwitchV1) job 108 ไม่มีชนใหม่; Fan_Cover หายจากแบต (ไม่ใช่จากสคริปต์) รอ Joo
- 2026-11-20 23:55: ยกขอบบนกระโปรง/ฝาแบตขึ้นถึงผิวบนชั้นบน (AddSkirtCapsV1, job 109) ปิดช่องข้าง/หน้า/ท้าย ไม่มีชนใหม่ ยิงเส้นตรวจไม่มีช่องทะลุ
- 2026-11-21: Joo ลบฝาพัดลมเดิม (ตัน ลมเข้าแค่ร่องล่าง ~90 mm²) → Fan_Cover v2 บานเกล็ด 45° ระยะ 4 หนา 1.2 x11 ≈ 770 mm² (~80 % ของพัดลม) ตรวจเส้นมองแนวนอน/ก้ม 20° ไม่ทะลุ; job 110
- 2026-11-22: ที่ยึดแผงเซอร์โว (AddServoHubMountV1, job 111) ไม่มีชน ขอบแผ่นห่างเสาฝา 1 mm
- 2026-11-22: จุดยึดสายรัด 4 จุด (AddTieAnchorsV1, job 112) ไม่มีชน
- 2026-11-23: Joo: ขอบสนาม = เทปดำตามผังกติกา, กำแพงอยู่นอกเทป 10–15 cm (R-C08 แก้แล้ว); ToF ซ้ายเพิ่มแล้วถอนออก (job 113/114) ตาม Joo

## 2026-11-25 — ร่าง Engineering Notebook
- Action: ร่าง 21_ENGINEERING_NOTEBOOK_DRAFT.md ตามโครงเล่ม DormMate (Week 0–1 เขียนแล้ว, Week 2–14 รวมสัปดาห์ตามงาน + ช่องรอผล, ภาคผนวก A คำนวณ A1–A16, ตารางทดสอบ T1–T14)
- Found: เศษคาด ~26/30 < เป้า 27; เวลารวมประมาณ 162 s > เป้า 160 s (A12)
- Open: ชื่อบนเอกสาร, วันส่ง, รูปแบบไฟล์ส่ง

## 2026-11-25 — คัดเลือก Agent Skills
- Action: ตรวจ 6 repo + PaddleOCR skills; ติดตั้ง gpio-config, robotics-design-patterns และสร้าง autodrommate-system, hardware-validation, meter-ocr ใน .claude/skills/ (Joo อนุมัติ, firmware = Arduino)
- Report: 23_AGENT_SKILLS_REVIEW.md
- Open: boundary-navigation skill เมื่อเริ่มเขียนโค้ดนำทาง

## 2026-11-25 — เช็ค repo ซ้ำด้วย skill ที่ลงใหม่
- gpio-config: validate ผังขา 19 → ผ่าน 0 error, 6 warning (มีใน 19 แล้ว); เพิ่มข้อเช็คแรงดันเส้น EN ก่อนต่อ GPIO12 (19)
- robotics-design-patterns: เจอช่องโหว่ 6 ข้อ (ESP32 ค้างเอง, เงื่อนไข Pi ตัด EN, FAULT, เวลาในเฟรม, config, log) → 20 §8 ข้อเสนอรอ Joo/Sea
- แก้ข้อมูลเก่า: แบต 5200 / Brio ติด 1 ตัว / Arduino ใน PROJECT_STATE, AI_CONTEXT, README
- meter-ocr: ย้ายโค้ด OCR หุ่นเก่าตัวเต็ม + คำอธิบายเข้า reference/old_robot/ocr/

## 2026-11-26 — กันเอกสารเก่าตกค้าง
- Joo: เอกสารเก่าตกค้างเพราะลืมอัป → ทำ FACTS.md (ค่าปัจจุบันที่เดียว), tools/check_stale.py (หาค่าที่เลิกใช้), CLAUDE.md (กฎโหลดทุกเซสชัน), GitHub Action รันตัวเช็คทุก push
- แก้ค่าเก่า 14 จุด: แบต 2200 → 5200 (05, 01, 04 §7 คำนวณเวลาใหม่ 46.2 Wh, 10, docs/, assets/), มอเตอร์ 220 → 280 rpm (docs/HARDWARE), Brio 2 → 1

## 2026-11-26 — Joo รับข้อเสนอ safety G1–G6
- doc 20 §1/§2/§4/§8: watchdog ESP32 0.5 s, Pi ตัด EN เมื่อ ESP32 เงียบ > 300 ms, FAULT ไม่ฟื้นเอง, t_ms ในเฟรม, config ไฟล์เดียว, log CSV
- Gantt 8.1 (state machine) 50 %, notebook Week 1 เพิ่มบันทึก 26 NOV

## 2026-11-26 — แยกโฟลเดอร์ Sea / Gun
- เพิ่ม AGENTS.md (กฎสำหรับ AI ทุกตัว), firmware/ (Sea), pi/ (Gun) พร้อม AGENTS.md + README; CLAUDE.md ระบุว่า Claude ไม่แก้ 2 โฟลเดอร์นี้; ให้ทำงานบน branch sea/* gun/* แล้วเปิด PR

## 2026-11-26 — ตรวจโมเดลด้วย skill ใหม่ (doc 24)
- ตรวจชนทุกคู่ (tools/check_model_clash.py): ไม่มีจุดชนที่ไม่ตั้งใจ; ขนาด/ความสูงเซนเซอร์ตรงแบบ
- ต้องทำต่อ: ตั้งชื่อชิ้นนำเข้า 6 ชิ้น, ใส่ที่ยึด MOSFET แปรง + power board + C2, PCA9685 จาก datasheet
- job 137: ที่ยึด PCA9685 (ขนาดจาก Adafruit 815 rev C .brd) แทนแผ่นปรุ ไม่ชน save แล้ว (รันบน JOOO); job 138 ภาพ (อ่านอย่างเดียว)

## 2026-11-26 — ฐานล่างมุมโค้ง R15 (Joo เลือก "โค้ง 15 มม.")
- job 139 ย้อนกลับ ไม่ save (ชน 0.5 mm³ ที่มุม IR + ตัวตรวจชนไม่ใส่ transform ของ occurrence) → job 141 ผ่าน save แล้ว; job 142 ดึง mesh ใหม่
- ToF หน้า x 39 / 211, กระจัง x 49–201, IR หมุนแกน x ที่ (34.4, 8.0)/(215.6, 8.0), แม่เหล็กฝาแบตขวา x 212; FACTS + doc 18 + doc 24 อัปเดต, RETIRED เพิ่ม 4 แบบ

## 2026-11-26 — โมเดลจริงแทน dummy (Joo: "โหลดได้")
- job 146 (save แล้ว ไม่ชน): PCA9685 Adafruit 815, BNO055 Adafruit 2472, MDD3A, MG996R pan, พัดลม 40 จาก STEP ใน cad/imports/vendor (ที่มา/สัญญาอนุญาตใน SOURCES.md); 143–145 ย้อนกลับเองระหว่างแก้วิธีวางชิ้น
- Pi 5 (raspberrypi.com) + VL53L1X Pololu โหลดแล้ว; job 147 ค้างใน Fusion (Pi STEP 77 MB) ไม่ได้ save → Joo จะใส่เอง ตำแหน่งที่คำนวณอยู่หัวไฟล์ job 147

## 2026-11-26 — ToF ที่ซื้อจริง (Joo สั่งจาก Shopee)
- หน้า VL53L0X บอร์ดม่วง CJVL53L0XV2 x2, ข้างต่ำ VL53L1X บอร์ดดำ x2 (ข้างต้องใช้ ROI แคบ เพราะติดสูง 27.5 mm)
- ขนาดจากหน้าร้าน [สเปก]: 25 x 10.7, รู Ø3 x2, ระยะรู ~19.3 [ไม่ยืนยัน]; ไม่มีแบบมีมิติจากผู้ผลิต → แผนแก้ที่ยึดเขียนไว้ใน NEXT_STEPS J1b ยังไม่รัน Fusion (Joo: "เขียนไว้ก่อน" จะทำที่อีกเครื่อง) <!--hist-->
- FACTS, doc 08/10/18/19, SHOPPING_LIST, PROJECT_STATE อัปเดต; RETIRED เพิ่ม "VL53L1X x4"

## 2026-11-26 (เย็น, DESKTOP-QSI1HTA) — เสาที่ Joo ถาม + งานเก่ารันซ้ำ
- เสาที่ Joo เลือกใน Fusion (job 149 อ่าน selection) = เสาแม่เหล็กฝาหน้า Cover_Front ที่ (70,114) Ø12 z 54–112.6: ปลายล่างฝังแม่เหล็ก Ø8x3 [สมมติ] ประกบหลุมในชั้นบน (AddUpperCoverV1 MAGS_F)
- git pull บนเครื่องนี้ทำให้ ClaudeBridge รันงาน 137–146 ซ้ำ (เครื่องนี้ไม่เคยรัน, done.json อยู่นอก repo): 139/141/143–146 ข้ามเอง แต่ 137 สร้าง dummy PCA9685 board/headers/terminal กลับมาซ้อนโมเดลจริง + save → job 149 ลบออก ยก C1 +0.6 ตรวจชนไม่มี save แล้ว; 147 (Pi STEP ค้าง) ไม่ได้รัน มาร์กว่าทำแล้ว
- กันซ้ำ: ก่อน pull บนเครื่องที่ไม่ได้รันงานล่าสุด ให้มาร์ก hash งานเก่าใน %USERPROFILE%\.claudebridge_done.json ก่อน
- J1b: ค้นเว็บอีกรอบ (Cytron, Electropeak GY-530 double hole) ไม่มีใครบอกระยะรู/ตำแหน่งชิปของบอร์ด 25 x 10.7 → รอของมาแล้ววัด (ถาม Joo แล้ว)
- เสาแม่เหล็กฝาหน้า 2 ต้นกลางฝา (70,114) (175,114) แยกชิ้นตาม Joo ("แยกเลยครับ"): job 150 (น็อตจากบนหลังคา) ย้อนกลับ เพราะหัวน็อตชนฐานเซอร์โว Pan-Tilt เดิมบนหลังคา → job 151 save: เบ้า Ø18 ลึก 12 ใต้หลังคา (ตัดที่รอยต่อ y 120) + เสา Cover_Post_L/R Ø12 x 58.6 + M3x25 แนวนอนที่ z 105.6 + น็อต, ตรวจชนไม่มี; อีก 6 ต้นติดผนังฝา คงไว้; BOM 10 + แผนพิมพ์ 14 อัปเดต
- ToF 4 ตัว แก้ที่ยึดเป็นบอร์ดจริง (job 152, Joo ส่งแบบหน้าร้าน: 25 x 10.7 รู Ø3 ห่าง 20 ชิปเยื้องแนวรู ~1.5): หน้าตั้ง รู x 40.5/209.5 z 25.5/45.5, ข้างนอน รู y 158/178 z 16; M3x10 หัวจม + น็อต เสา Ø6 สูง 3; ช่องมอง 9x11; ตรวจชนไม่มี save; FACTS/NEXT_STEPS/18/10/SHOPPING/Gantt 1.3 (50 %, เหลือ IR)/notebook อัปเดต
- ฝาบนเลิกใช้แม่เหล็ก (Joo "เปลี่ยนจากแม่เหล็กเป็นน็อต M3"): job 154/155 อ่านแบบ พบหลังคาโค้ง R ~22.7 ที่ขอบ + มุมฝาโค้ง R ~15 → ใส่น็อตแนวดิ่งที่หัวเสาขอบไม่ได้ → job 156 save: M3x10 หัวจมแนวนอน 5 จุดที่ผนังฝาเข้าก้อนรับบนชั้นบน (ช่องหย่อนน็อต), เสากลาง 2 ต้นยึดจากใต้ชั้นบน, อุดหลุมแม่เหล็ก 16 จุด, ลบ dummy แม่เหล็ก; FACTS/BOM/SHOPPING/13/14 อัปเดต; RETIRED "แม่เหล็ก Ø8"
