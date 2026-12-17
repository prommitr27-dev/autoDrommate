# ชุดย้ายเครื่อง WARDEN / JOOO — 2026-12-17

ใช้กับ repo เดิม `prommitr27-dev/autoDrommate` และ Fusion v118 ไม่สร้างโปรเจกต์ใหม่ ไม่ replay CAD jobs ไม่รีเซ็ต Bridge done-state งาน M1 ยังเปิดและยังไม่มีผลฝังอินเสิร์ตยืนยัน

## สิ่งที่เก็บ

- `print_jobs/`: โปรเจกต์ PETG_Test_0.20mm (.3mf), G-code และ verification receipt ที่ส่งออกจาก Flash Studio V1.7.24 สำหรับ Adventurer 5M Pro หัว0.4 / Textured PEI
- `slicer_profiles/`: Process และ Filament `PETG_Test_0.20mm` พร้อม .info ของตัวใหม่เท่านั้น ไม่ใช่ config บัญชีหรือเครื่องพิมพ์ที่เชื่อมต่อ
- `codex/`: Global Skill adaptive-model-router, agents amr_l0–l4, profiles amr-l0–l4 และ AGENTS.md ส่วนบุคคล ไม่รวม auth.json, API keys, sessions หรือ config.toml ทั้งไฟล์
- `settings_reference/model_defaults.toml`: เฉพาะชื่อโมเดลและ effort เดิม ใช้ดูประกอบ ไม่เขียนทับ config เครื่องปลายทาง
- `legacy_drawing_reference/`: Drawing/PDF/กรอบกระดาษเก่าที่อยู่ใน archive ใช้อ้างรูปแบบ ไม่ใช่แบบผลิต WARDEN หรือ template ใหม่ที่โจยังจะส่ง; dependent Part/Assembly นอกโฟลเดอร์ drawings ไม่ได้รวม และยังไม่ได้เปิดตรวจ native references ใน SolidWorks
- `cad_print_package/`: ZIP v118 ฉบับคู่มือ17ธ.ค. มี33STLหุ่น+2coupon เหมือน geometry เดิม ไม่ export ใหม่
- `repo_context/`: สำเนาสถานะ/คำสั่งงานหลัก ณจัดชุด ส่วนเอกสารล่าสุดให้ยึด GitHub main ที่อัปเดตแล้วเสมอ
- `MANIFEST.json`: SHA256 และขนาดไฟล์ทุก payload (ไม่รวมตัว manifest เอง)

ชุดนี้ไม่รวมไฟล์ native หุ่นเต็มจาก Fusion cloud, Python environments หรือโปรแกรมติดตั้ง ใช้บัญชี Autodesk/Codex ของโจและตั้ง dependencies ตามคู่มือ WINDOWS_SETUP ใน repo ไม่คัดลอกข้อมูลเข้าสู่ระบบข้ามเครื่อง

## กู้คืนบนเครื่องใหม่

1. ใช้ checkout ของ repo เดิม ตรวจ `git remote -v`, `git status -sb` และ commit ล่าสุดก่อนทำงาน อย่า pull ทับไฟล์แก้ค้าง; จัดการงานค้างก่อน sync โดยไม่ force/reset
2. แตก `WARDEN_JOOO_TRANSFER_2026-12-17.zip` ไปโฟลเดอร์ใหม่ เก็บ ZIP กับ MANIFEST ไว้ตรวจสอบ
3. ติดตั้ง Python ที่ใช้ได้ (แนะนำ3.12 ตาม environment เดิม) แล้วเรียก interpreter จริงแทน WindowsApps alias ที่เคยเปิดไม่สำเร็จบนJOOO
4. ปิด Codex และ Flash Studio ก่อนเขียนค่าลงตำแหน่งใช้งานจริง รัน `restore_personal_setup.py` แบบ dry-run ก่อน โดยใช้ Python executable ของเครื่องใหม่:

   ```powershell
   py -3.12 restore_personal_setup.py
   py -3.12 restore_personal_setup.py --slicer-user-dir "$env:APPDATA\Orca-Flashforge\user\default"
   ```

   ตัวอย่างใช้ `py` เมื่อมี Python Launcher; ถ้าไม่มีให้ใช้พาธเต็มของ python.exe ที่ติดตั้งแล้ว Script ตรวจSHAทุกไฟล์ก่อนทำงาน และไม่เขียนอะไรเมื่อไม่ใส่ `--apply`
5. ถ้ารายการ dry-run ถูกต้องจึงเพิ่ม `--apply` ตัวอย่าง:

   ```powershell
   py -3.12 restore_personal_setup.py --apply --slicer-user-dir "$env:APPDATA\Orca-Flashforge\user\default"
   ```

   CODEX_HOME ใช้ค่าจาก environment ถ้าตั้งไว้ มิฉะนั้นเป็น `~/.codex`; เปลี่ยนได้ด้วย `--codex-home PATH` Scriptไม่ทับไฟล์เดิมที่ต่างกัน ถ้าเกิด conflict ให้ตรวจและ merge ส่วนที่ต้องการเอง ไม่ต้องลบ Skill/Agent เดิม
6. Flash Studio อาจใช้ user folder ที่ต่างจาก `default` เมื่อเข้าสู่ระบบ หรือใช้โฟลเดอร์ต่างกันในรุ่นอื่น ตรวจโฟลเดอร์ configuration ของโปรแกรมจริงก่อนระบุ `--slicer-user-dir` ใช้ Flash Studio V1.7.24 ที่มีฐาน `Flashforge PETG Basic` และ `0.20mm Standard @Flashforge AD5M Pro 0.4 Nozzle` หรือเปิด3MFเพื่ออ่านค่าที่ฝังไว้ แล้วตรวจ compatibility ก่อนย้ายไป Orca รุ่นอื่น
7. เปิด Codex ใหม่ ตรวจว่า Skill และ agent/profile พบจริง รายชื่อโมเดลอาจต่างตามบัญชี/เครื่อง/เวอร์ชัน ต้องตรวจใหม่ ไม่ถือว่า snapshot ใน Skill เป็นรายการถาวร Global instructions และ profile ไม่ได้ย้ายแชต local หรือเปลี่ยนโมเดลของแชตที่กำลังรัน
8. เปิด3MF เลือกเครื่อง Adventurer5MPro หัว0.4 / Textured PEI ตรวจสเกล100%, ทั้งสองชิ้นเดิม, PETG240°C/เตียง75°C, ชั้น0.2,4walls,top/bottom5,Gyroid40%,fanปิด2ชั้นแรกแล้ว30%,support/raft/brimปิด,hole compensation0 แล้ว Slice ใหม่ก่อนพิมพ์ อย่าส่ง G-code ไปเครื่องอื่นหรือหัวขนาดอื่นโดยไม่ตรวจใหม่
9. Drawing เก่าให้เปิดจาก `legacy_drawing_reference/`; พาธC:/Users/admin/Desktop/robot_archive...ในแผนเดิมเป็นพาธเครื่องJOOO ให้เลือกไฟล์จากชุดนี้แทนเมื่อย้ายเครื่อง ไม่แก้ geometry จากมิติแบบเก่าทับv118

## จุดส่งต่องาน

- สถานะหลัก: PROJECT_STATE.md / NEXT_STEPS.md / WORKLOG.md ใน repo ที่ syncแล้ว
- Threadเอกสาร: Drawing DRAFT-04 วางแผนไว้ รอ template จากโจ ยังไม่เริ่ม STEP/SolidWorks/PDF จริง
- Threadพิมพ์/CAD: โจแจ้งเริ่มทดลองพิมพ์แล้ว ยังรอผลเสมอผิว/หมุน/แตกของรู3.6/3.8/4.0 แยกTHROUGH/BLIND อินเสิร์ตได้รับ10ตัว ทดลอง6+ใช้จริง4ไม่มีสำรอง
- บัญชีเป็น Google Sheets ภายนอกGit ตามลิงก์ในSHOPPING_LIST ไม่ใช่ข้อมูลที่รวมในZIPนี้
- ต้นฉบับ236/237ยังไม่พบในjobs/results/jobs_hold ไม่ขวางใช้v118 ห้ามรันซ้ำเพื่อกู้ประวัติ
- Local threads อยู่กับเครื่องเดิม ชุดนี้เก็บไฟล์และสถานะเพื่อเริ่มแชตใหม่ ไม่อ้างว่าซิงก์ประวัติสนทนาแล้ว

## ตรวจ archive

`python restore_personal_setup.py` ตรวจSHAทั้งหมดก่อนเสนอไฟล์ที่จะติดตั้ง (dry-run) การทดสอบกู้คืนที่ทำบนJOOOใช้ปลายทางชั่วคราวเท่านั้น ไม่ใช่หลักฐานว่าFusion/SolidWorksหรือเครื่องพิมพ์บนเครื่องใหม่ถูกติดตั้งหรือทดสอบแล้ว
