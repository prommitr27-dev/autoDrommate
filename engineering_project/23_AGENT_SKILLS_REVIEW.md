# 23 คัดเลือก Agent Skills สำหรับ autoDrommate (2026-11-25)

Joo อนุมัติ 2026-11-25 (firmware = **Arduino**) → ติดตั้งใน repo ที่ `.claude/skills/` แล้ว

## 1. ฐานที่ใช้ตัดสิน (จากเอกสารในโปรเจกต์ ไม่ได้สมมติ)
- ESP32-WROOM-32 DevKit, Arduino (19, Joo) ทำงานเวลาจริง; Pi 5 Python ทำ FSM, กล้อง Brio, PaddleOCR, dashboard (20; โค้ดเก่าใช้ Flask)
- ไม่มี LiDAR / ROS / SLAM; นำทางแบบ AGV ด้วย encoder + BNO055 + เทป/แผง (18, 20)
- เศษเก็บด้วยแปรงอย่างเดียว ไม่มีระบบตรวจจับเศษในแผน (20 §4)
- หลัก Joo: ไม่ over-engineer เน้นคุ้ม, ห้ามเดา

## 2. สถานะ repo (โคลนอ่านเอง 2026-11-25; ยอดดาวดูไม่ได้เพราะ API ถูกบล็อกในเซสชัน)
| repo | commit ล่าสุด | skills | license | สรุป |
|---|---|---|---|---|
| arpitg1304/robotics-agent-skills | 2026-11-19 | 17 (ส่วนใหญ่ ROS2) | Apache-2.0 | ดูแลอยู่ |
| robotics-playground/skills | 2026-11-21 | 64 (53 เป็น bmad) | MIT | ดูแลอยู่, ผู้เขียนหลักคนเดียว |
| claudius-ars/embedded-agent-skills | 2026-02-07 | 1 (gpio-config) | MIT | คุณภาพดี หยุดอัปเดต |
| rovinax/embedded-skills | 2026-05-24 (commit เดียว) | 6 | MIT | ไม่มีคนดูแล |
| Jeffallan/claude-skills | 2026-11-23 | 71 (เว็บเป็นหลัก) | MIT | ดูแลอยู่ |
| anthropics/skills | 2026-11-16 | 20 | ทางการ | docx/xlsx/pdf/pptx/skill-creator ติดตั้งอยู่แล้ว |
| PaddlePaddle/PaddleOCR `skills/` (ค้นเพิ่ม) | 2026-09-16 | 2 | Apache-2.0 | ต้องใช้ PADDLEOCR_ACCESS_TOKEN (คลาวด์) |

## 3. จัดระดับ
- **Essential**: ที่มีอยู่แล้ว (skill-creator, pdf, docx, xlsx, /code-review, deep-research, haiku-scout-code) + custom `autodrommate-system`
- **Recommended (ติดตั้งแล้ว)**
  - `gpio-config` (claudius-ars @51039fe) — ตรวจขา ESP32/Pi 5, strapping, ขา 34–39 input-only, I2C ชน, สร้างโค้ด Arduino
  - `robotics-design-patterns` (arpitg @8a39029) — หลัก FSM, watchdog, safety layer, HAL (ใช้หลักคิด ไม่ใช้โค้ด ROS)
  - custom `hardware-validation`, `meter-ocr`
- **Optional (ลงเมื่อถึงงานนั้น)**: robotics-testing, robot-perception (60 KB) [arpitg]; embedded-isr-design, embedded-rtos-design [rovinax]; embedded-systems, debugging-wizard [Jeffallan, คัดลอกเฉพาะโฟลเดอร์]; cpp-embedded [playground]
- **Unnecessary**: ROS2/ros1/docker-ros2/ros2-web/robot-bringup, nav-slam, cv-detection (YOLO+ROS2), isaac/mujoco/gazebo, RL/lerobot/imitation, robotics-security (SROS2), robot-data-quality, bmad ทั้งชุด, photogrammetry/dim-diagram (torch+SAM), building-3d-hardware-guides, skill เว็บของ Jeffallan, PaddleOCR skill ทางการ (ส่งภาพขึ้นคลาวด์), design/art skills ของ anthropics

## 4. ซ้ำซ้อน / ขัดกัน
- rovinax `embedded-architecture` บังคับแบ่ง 5 ชั้น APP→MODULE→INTERFACE→BSP→PLATFORM → เกินจำเป็นกับ ESP32 ตัวเดียว
- `cpp-embedded` (C++17 + ETL, สั่งให้พูดเรื่อง DRAM/PSRAM ทุกคำตอบ ESP32) ขัดกับ `embedded-cstyle` (C99) → เลือกอย่างเดียว
- `code-reviewer` (Jeffallan) ซ้ำ /code-review; anthropics docx/xlsx/pdf ซ้ำของที่มี (ชื่อชนกัน)
- `robotics-design-patterns` แนะนำ behavior tree/SMACH → โปรเจกต์ใช้ FSM แบบ switch-case ตาม 20 §4 (เขียนกำกับไว้ใน UPSTREAM.md)

## 5. ความปลอดภัย
- Jeffallan **plugin**: hooks PreToolUse/PostToolUse/Stop/SessionStart รัน `uv run runtime/guard.pyz` (zipapp อ่านไม่ได้) ทุก Write/Edit/Bash เมื่อมี marker → ห้ามลงทั้ง plugin
- robotics-playground: `.claude/settings.json` เปิด plugin 4 ตัว (context7, pyright-lsp, clangd-lsp, superpowers) ถ้าโคลนทั้ง repo เป็นโปรเจกต์
- arpitg `install.sh`: `rm -rf "${target:?}/${skill}"` ก่อน cp (มีกันค่าว่าง) → ทับโฟลเดอร์ชื่อซ้ำ; เราคัดลอกเอง
- gpio-config scripts: อ่านไฟล์ JSON อย่างเดียว ไม่มี network/subprocess (ตรวจด้วย grep); ไม่ได้รันเทสต์ (ระบบไม่อนุญาตรันโค้ดที่ดาวน์โหลด)
- rovinax: markdown ล้วน ไม่มีสคริปต์
- วิธีติดตั้งที่ใช้: คัดลอกเฉพาะ `skills/<ชื่อ>` + LICENSE + UPSTREAM.md (ระบุ commit) เข้า `.claude/skills/`

## 6. Context / token
- skill ที่ติดตั้งกิน context ตลอดเฉพาะ description (~50–150 token/ตัว); เนื้อหาเต็มโหลดเมื่อถูกเรียก
- ชุดที่ติดตั้ง 5 ตัว: always-on < 1k token; เมื่อเรียก: gpio-config ~3.5k (+references ตามเงื่อนไข), robotics-design-patterns ~6k, custom 3 ตัว ~0.6–1k ต่อตัว
- ถ้าลงทั้ง Jeffallan + playground (~135 ตัว) ≈ 10k token ทุกเซสชัน + เรียก skill ผิดบ่อย

## 7. Custom skills
| skill | ระดับ | รวมอะไรไว้ |
|---|---|---|
| autodrommate-system | Essential | แผนที่ doc ที่เป็นเจ้าของข้อมูล, สถาปัตยกรรม, ป้าย [จริง]/[สเปก]/[สมมติ], กฎ CAD/ClaudeBridge, commit+push+Gantt+notebook (แทน project-memory, robot-power-management, robot-communication) |
| hardware-validation | Recommended | ลำดับทดสอบ 20 §6 + J4–J6 + ตรวจไฟ 22, เกณฑ์ผ่านจาก doc, แบบฟอร์ม log (รวม motor-control) |
| meter-ocr | Recommended | PaddleOCR จากหุ่นเก่า (ค่าที่จูนแล้ว), หมุนป้ายน้ำ, จับ 4 หลัก, เกณฑ์ R-P01 |
| boundary-navigation (+ mission FSM) | ทำทีหลัง | เมื่อเริ่มเขียนโค้ดนำทาง |
| debris-detection | ไม่ทำ | แผนกวาดอย่างเดียว |

## แหล่งที่มา
repo ทั้ง 6 + https://github.com/PaddlePaddle/PaddleOCR/tree/main/skills · https://www.paddleocr.ai/latest/en/version3.x/integrations/skills.html · https://snyk.io/articles/claude-skills-embedded-systems-engineers
