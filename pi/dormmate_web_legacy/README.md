# dormmate_web_legacy — เว็บ DormMate ตัวเก่า (จุดเริ่มของเว็บ autoDrommate)

โฟลเดอร์นี้คือ **สำเนาโค้ดเว็บ DormMate ตัวเก่า** (ระบบจัดการหอพัก + หน้า Robot) จากวิชาเดิม
คัดลอกมาให้ **กัน** ใช้เป็นจุดเริ่มทำเว็บใหม่ของ **autoDrommate / WARDEN** — ยังไม่ได้แก้อะไรในโค้ด

- ที่มา: เครื่อง DESKTOP-QSI1HTA `C:\Users\promm\Downloads\dormitory management system\dormitory management system\`
  (ไฟล์แก้ล่าสุดราว 2026-09-11) — **โค้ดชุดนี้ไม่เคยอยู่บน GitHub** (repo `dormmate-robot` เก่ามีแค่ OCR บน Pi กับเอกสาร)
- คัดลอกเมื่อ 2026-11-27 โดย Claude ตามที่ Joo สั่ง
- 2026-11-30: เทียบกับสำเนาบนเครื่อง JOOO `C:\Users\admin\Downloads\dormitory management system\dormitory management system\` แล้ว โค้ดตรงกันทุกไฟล์ (134 ไฟล์) เพิ่มเฉพาะ `.env.demo.example` และ `frontend/.env.demo.example` ที่ตกไปรอบแรก (เป็นค่าตัวอย่าง ไม่มีความลับ)
- README เดิมของโปรเจกต์ (ภาษาอังกฤษ วิธีรันละเอียด): [`README_ORIGINAL.md`](README_ORIGINAL.md), คู่มือ demo: [`docs/local-demo.md`](docs/local-demo.md)

## ข้างในมีอะไร
| ส่วน | เทคโนโลยี | ที่อยู่ |
|---|---|---|
| Backend API | Python 3.12, FastAPI, SQLAlchemy 2, Alembic, PostgreSQL 17, JWT + Argon2 | `src/app/` (robot.py, meters.py, billing.py, ocr_service.py …) |
| ฐานข้อมูล | migration 0001 → 0013 (head = `0013_robot_server_ocr_candidate`) | `alembic/` |
| Frontend | React + TypeScript + Vite, i18n ไทย/อังกฤษ, LINE LIFF | `frontend/src/` (หน้า RobotPage, MetersPage, BillingPage, DashboardPage …) |
| ตัวจำลองหุ่น | ESP32 / Pi simulator | `scripts/robot/` |
| Test | pytest (backend), vitest (frontend) | `tests/`, `frontend/src/test/` |
| Deploy/demo | Docker, compose.yaml (Postgres), สคริปต์ PowerShell สำหรับ demo บน LAN + Cloudflare tunnel | `Dockerfile`, `compose.yaml`, `scripts/*.ps1`, `docs/` |

ฝั่ง Pi ของหุ่นเก่า (หน้า PaddleOCR ที่ส่งภาพเข้าเว็บนี้) อยู่ที่ `reference/old_robot/ocr/` แล้ว

## สิ่งที่ **ไม่ได้** คัดลอกมา (ตั้งใจ)
- `.env`, `.env.demo` (ค่าจริง/ความลับ) — ใช้ `.env.example`, `.env.demo.example` แทน แล้วสร้าง `.env` เองในเครื่อง ห้าม commit
- `.venv/`, `frontend/node_modules/`, `frontend/dist/`, `__pycache__/`, `.pytest_cache/`, `.ruff_cache/`, `*.egg-info/`, `.local/`
- `storage/meter-images/` (ภาพมิเตอร์ที่อัปโหลดตอนทดสอบ 4 ไฟล์)
- `.git/` ของโปรเจกต์เดิม (ประวัติ commit อยู่ในเครื่องนั้นเท่านั้น)

## รันเร็ว ๆ (ตาม README เดิม)
```powershell
copy .env.example .env      # แล้วแก้รหัสผ่าน DB และ JWT_SECRET_KEY
docker compose up -d        # Postgres
python -m venv .venv; .venv\Scripts\activate; pip install -e ".[dev]"
alembic upgrade head
uvicorn app.main:app --app-dir src --reload
cd frontend; npm install; npm run dev
```

## หมายเหตุสำหรับเว็บใหม่ (ให้กันพิจารณา)
- โค้ดนี้ออกแบบสำหรับหุ่นเก่า: คุมมือผ่านหน้า `/admin/robot` (ESP32 ผ่าน WebSocket/UDP) — หุ่นใหม่วิ่งเองแบบ AGV
  ดูหน้าที่ของ Pi ใน `engineering_project/20_SOFTWARE_AGV_PLAN.md`
- หุ่นใหม่อ่านทั้ง **มิเตอร์ไฟ 3 ตัว + มิเตอร์น้ำ** และเก็บลูกบาศก์ฟิลาเมนต์ ควรเพิ่มหน้าแสดงผลภารกิจ/สถานะ run
- `package.json` ใช้เวอร์ชัน `latest` หลายตัว ถ้า build พังให้ใช้ `package-lock.json` (`npm ci`)
- ไม่มี secret ในโฟลเดอร์นี้ ถ้าจะใส่ token (เช่น `ROBOT_PI_TOKEN`) ให้ใช้ environment variable
