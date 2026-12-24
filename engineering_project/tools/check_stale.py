"""Find retired values still written as current facts in the repo docs.

Usage: python engineering_project/tools/check_stale.py   (exit 1 if anything is found)
Add a retired value to RETIRED whenever a fact in engineering_project/FACTS.md changes.
A line that only records history may stay: end it with <!--hist--> (hidden on GitHub).
"""
import os, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]

# Installed dependencies are generated machine files, not project facts. Prune
# them before traversal so a configured development checkout stays quick to check.
GENERATED_DIRS = {
    ".git", ".venv", "venv", "node_modules", "__pycache__",
    ".pytest_cache", ".ruff_cache",
}


def markdown_files():
    for directory, children, filenames in os.walk(ROOT):
        children[:] = sorted(name for name in children if name not in GENERATED_DIRS)
        for filename in filenames:
            if filename.endswith(".md"):
                yield pathlib.Path(directory) / filename

# (regex, what replaced it)
RETIRED = [
    (r"^\| ตรวจประกอบ native ล่าสุด \| \*\*v125|^# NEXT STEPS .*— ใช้v125;", "Current saved/latest native126 verified296 matches all378 body fingerprints/visibility of125, timeline1025; keep accepted exports125, no source Ruby apply or duplicate print release."),
    (r"^\| สถานะ Fusion ที่เปิดอยู่ \|.*ตรวจnative292ผ่าน", "Latest new293 generated local Ruby fit trials from recovered document associated with savedv125, preserving original378 solids/timeline1025 and dirty state; no source apply/save."),
    (r"รอระยะผิวPCBด้านหัวอ่านถึงหน้าเซนเซอร์เพื่อกำหนดบ่ารอง", "Joo explicitly confirmed PCB sensor-side surface to sensor face5mm; total solder-tip-to-sensor-face7mm remains separate. Record earlier pending-height notes as history."),
    (r"Fusionไม่ได้เปิด ณ ตรวจ24ธ\.ค\.รอบเตรียมแท่นRuby", "Fusion reopened; new read-only job291 verified saved/latestv125, 378 solids/timeline1025 unchanged. Mark earlier closed-app observations as history."),
    (r"N20v122ยังไม่มีรายงานผลใหม่หลัง22ธ\.ค\.|N20v122ยังไม่มีผลเสร็จ/ลองสวมรุ่นใหม่", "Joo confirmed N20 holder v122 accepts the motor on 2026-12-24; this is insertion fit only, not powered/load/full brush testing"),
    (r"\*\*v122เซฟ/ตรวจแล้ว\*\*|v122/latest122 ไม่มีแก้ค้าง|ทะเบียนCADล่าสุดv121", "Current CAD baseline is saved/verified v125, 378 solids/timeline1025; 32 active catalog positions, Top_Handle retired; old version entries must be marked historical (2026-12-24)"),
    (r"nativeล่าสุดFusionv121|Nativeล่าสุดFusionv121", "Current native122 verified272; N20 width11.8x9.9, other382 solids preserved. Mark genuine history explicitly."),
    (r"^\| WARDEN-P06 \|.*อุโมงค์11\.4x9\.9", "N20 P06 current channel11.8x9.9 after Joo requested0.4 total widening; physical revised fit pending."),
    (r"^\| ชิ้นหุ่นที่พิมพ์แล้ว \|.*ชิ้นหุ่นอื่นยังไม่มีรายงานพิมพ์ยืนยัน", "Joo confirmed Floor_B printed22Dec and reported the Holder/N20/Guard/dowel plate printed; distinguish report from physical fit or completion proof."),
    (r"^\| ผลลองสวมชุดแปรง \|.*ยังไม่ยืนยันFloor_B/plateครบหรือfitรุ่นใหม่ผ่าน", "Floor_B printed confirmed22Dec; new plate reported printed, physical fit still pending."),
    (r"^## ทำก่อนพิมพ์ซ้ำ — แก้ fit Adapter / HeadHolder", "Joo narrowed scope to Holder1 for measured12x11 head, socket12.2x11.2 trial; reuse old Adapter, no N20/Adapter measurements or new printing required. Native121 verified22Dec."),
    (r"รู Ø5 ของปลายแปรง", "Joo measured the BRUSH round socket at4mm and printed Adapter outside at5mm on2026-12-21. This is not the N20 D-bore. Adapter/HeadHolder failed physical fit; source geometry remains unchanged pending measurements. Historical design lines must be labelled hist."),
    (r"\| สถานะ Fusion ที่เปิดอยู่ \| 259/260: v119/latest119|nativeล่าสุดFusionv119|Nativeล่าสุดคือv119", "Native v120 is saved/latest and verified by262; display-only unsaved state was clarified by Joo and preserved. Deck_Rear/Battery_Door v120, N20 v119, other30 v118; physical fit and M1 remain open."),
    (r"\| ตรวจประกอบ native ล่าสุด \| ตรวจv118ก่อนแก้ผ่านงาน253:", "Current inspection260 has verified Deck_Rear/Battery_Door candidates; source remains v119 with pre-existing unsaved state. Hold apply261 until Joo identifies those changes; no physical fit or M1 closure."),
    (r"^- autoDrommate อยู่ในขั้น Conceptual Design$", "Current M1 print/fit work with saved Fusion v119; use PROJECT_STATE/NEXT_STEPS, not the old conceptual-design status."),
    (r"\| N20 รุ่นแก้จุดซ้อน Floor_A \| \*\*mesh candidate เท่านั้น\*\*|ล่าสุด Fusion v118|ชิ้นพิมพ์ล่าสุด v118, 2026-12-15", "N20 native repair saved and verified as Fusion v119 (256/257, 2026-12-21); use the v119 N20 STL plus the 32 unchanged v118 parts. Digital geometry only; slicer/physical fit and M1 remain open."),
    (r"โจแจ้งว่าคาดว่าพิมพ์แล้ว|โจคาดว่าพิมพ์ `Deck_Rear` แล้ว", "Joo confirmed Deck_Rear has been printed on 2026-12-21. Actual print date/settings and physical fit are unverified; do not request part-name confirmation again. M1 stays open."),
    (r"รู Ø4\.0 เป็นแบบปัจจุบัน ไม่ใช่ขนาดรูนำที่ยืนยันกับอินเสิร์ตจริง", "Joo selected 4.0 mm for blind and through coupons on 2026-12-18; insertion/screw-start evidence only, no strength test requested, M1 remains open."),
    (r"ยังไม่ได้สั่ง[^\n|]*(?:ฟิวส์ใบมีด[^\n|]*กระบอกฟิวส์|ตัวเก็บประจุ)|ซื้อพร้อมกันได้[^\n]*(?:ตัวเก็บประจุ|กระบอกฟิวส์)|เหลือซื้อ:[^\n]*(?:ตัวเก็บประจุ|กระบอก)", "Joo confirmed receipt against the existing list on 2026-12-18: ATO 10 A fuse plus holder (one set), 1000 uF 16 V and 470 uF 16 V capacitors (one each). Connections are documented in guide22; physical dimensions and fit remain pending, with no new installation or test result."),
    (r"สเปก/จำนวนรับรอตรวจของจริง|จำนวนรับรอยืนยัน|ค่า/แรงดัน/จำนวนของจริงยังไม่ยืนยัน|พิกัด/รุ่น/ขนาดและจำนวนรับยังไม่ยืนยัน", "Joo clarified 2026-12-18 that existing fuse/capacitor specifications, counts and connection points are already known; only physical dimensions remain to be measured for fit."),
    (r"\| โปรไฟล์พิมพ์ที่เห็นล่าสุด \|", "Saved test presets now use Flash Studio V1.7.24 PETG_Test_0.20mm; UI/G-code verified 2026-12-17, migration kit preserves originals. Earlier FlashPrint screenshot is historical evidence."),
    (r"จำนวนที่ซื้อแล้วไม่ได้ยืนยัน|4 ในแบบ \(ซื้อ ≥ 10 เผื่อเสีย\)", "Joo confirmed 10 M3 OD4 L5 inserts received 2026-12-17; six coupon holes plus four robot locations consume ten, leaving zero spare if all six are tested once."),
    (r"PETG, เครื่องพิมพ์ 200³|Printer 200 x 200 x 200, PETG|แบบ CAD ตอนนี้ \(job 125\)|ความสูงช่อง IR → ขวาง export STL|Claude ทำที่ยึดบอร์ดบนพื้น A \(ตำแหน่งจาก job 227\)", "Current v118 STL files are prepared; 200 mm is the design envelope, selected Adventurer 5M Pro profile has 220 mm spec bed (FACTS/14, 2026-12-17); TCRT237 exists, recovery does not block v118; physical IR/insert/fit results still pending."),
    (r"STL ทุกชิ้น \(31 ไฟล์\) export แล้ว|\*\*27 ชิ้นพิมพ์ใหม่\*\*|## 1\. ชิ้นพิมพ์ .* — 16 ชิ้น", "Current v118 print preparation has 33 robot STL parts plus 2 insert-test STLs; job248/250/251, 2026-12-15. Older print counts are historical."),
    (r"ไม่มีรูยึด → ต้องทำแท่นล็อกด้วย M3 \(รอแก้ CAD\)|แก้ราง 34 x 17 x 12 เป็นแท่นล็อก M3|ต้องทำแท่นล็อก M3", "MOSFET/MINI560 retain existing tie channels per Joo 2026-12-12; HW-517 actual 33x16x14 reference/clearance audit, not a new M3 clamp"),
    (r"heat-set M3x4 โต 5|heat-set insert M3x4x5|insert 5x4 \(OD 5\)|heat-set M3: ถาดฝุ่น 2 \+ ครอบล้อ 4|heat-set M3 \| 8 \(ครอบล้อ 4", "Joo confirmed M3 thread, OD 4 mm, length 5 mm (2026-12-15); 4 inserts in current CAD: debris tray 2 + caster 2, fenders through-bolted since job 160"),
    (r"power board 50 x (30|40)|แผ่นปรุ 50 x 30|จะตัดเหลือ 50 x 40|ตัดเหลือ 50 x 30 ได้", "power board measured 46 x 40 x 14 including solder; edge-supported tray + 2 ties, no PCB mounting holes (Joo 2026-12-15)"),
    (r"บอร์ดโมดูลบนพื้น A: \*\*ที่ว่าง \(job 230, v110\)", "TCRT PCB mounts exist in Fusion v113/job 237 at (97,115)/(153,115), long axis Y; recovery audit 2026-12-15"),
    (r"ร่องยาว 19\.5–22\.5", "ToF holes stay at 20 mm pitch, no slot (Joo 2026-12-12)"),
    (r"Mini360 x 158–176 y 84–95", "Mini360 rail now 17x16 y 84.2-100.2 (job 233)"),
    (r"แกนกลม Ø2", "N20 shaft is D Ø2, not round (Joo 2026-12-12)"),
    (r"N20 6 V \*\*300 rpm\*\* แกน 3", "N20 แกนจริง Ø2 กลม (Joo 2026-12-12)"),
    (r"MOSFET[^|\n]{0,40}ขนาดจริงรอวัด", "MOSFET module measured: HW-517 33 x 16 x 14, no mounting holes (Joo 2026-12-09, FACTS)"),
    (r"CG หลังแกน 25\.8|2,427 g|2\.43 kg|2,593 g|2\.59 kg|CG v9", "CG v10: 2,582 g, 24.8 mm behind axle (FACTS, 06)"),
    (r"Pi 5?[^|\n]{0,12}x 30[–-]115|ESP32[^|\n]{0,30}53\.4 ?x ?68\.2|68\.2 ?x ?53\.4", "Pi 5 is at x 33-118, ESP32 expansion board is 64 x 50 turned 180 (jobs 204/217, FACTS)"),
    (r"heat-set M4|เม็ดฝังร้อน M4|M4x8 x2", "caster: M3x6 + heat-set M3, holes 37.5 apart (job 196, FACTS)"),
    (r"แม่เหล็ก Ø6|Ø6 ?x ?3", "battery door uses 2 M3 thumb screws (job 168), no magnets (FACTS)"),
    (r"แม่เหล็ก Ø8|magnet Ø8|Ø8 ?x ?3", "cover is bolted with M3 (job 156), no Ø8 magnets (FACTS)"),
    (r"ระยะรู ~19\.3|ที่ยึดใน CAD ยังเป็นขนาด Pololu", "ToF board holes are 20 apart, mounts fixed in job 152 (FACTS)"),
    (r"VL53L1X x ?4|VL53L1X \| 4\b", "ToF = front VL53L0X x2 + side VL53L1X x2, Chinese 25 x 10.7 boards (FACTS, NEXT_STEPS J1b)"),
    (r"2,?200 ?mAh|LiPo 3S 2200\b", "battery is 5,200 mAh (FACTS, doc 17)"),
    (r"Brio (x2|สองตัว)|Brio 4K จำนวนสองตัว|Brio 2 ตัว", "1 Brio fitted on pan-tilt (FACTS, doc 18)"),
    (r"\b220 rpm ที่ 6 V", "wheel motors are 280 rpm (FACTS)"),
    (r"\(30, 7\.6\)|\(220, 7\.6\)", "IR now (34.4, 8.0)/(215.6, 8.0), long axis x (FACTS, job 141)"),
    (r"หน้า x 34\.5 และ 215\.75|ToF.*x 34 / x 216", "front ToF now x 39 / 211 (FACTS, job 141)"),
    (r"(แม่เหล็ก|magnet)[^|]*x ?221", "battery-door right magnet now x 212 (FACTS, job 141)"),
    (r"XL4005", "6 V motor rail is now XL4015 #1 with display (FACTS, doc 25, job 178)"),
    (r"XL4015 ?(x|×) ?2|XL4015 มีจอ x ?2|XL4015 #2|XL4015 ทั้ง ?2|XL4015 ทั้งสอง|XL4015 สองตัว", "5 V servo rail back to MINI560 (Joo 2026-12-01 16:20); one XL4015 only, 6 V motors (FACTS, 05)"),
    (r"โมดูลตัดไฟ|ตัดไฟ IRF4905|IRF4905|MOT_SW", "no software power kill: E-stop only (Joo 2026-12-01, FACTS, 05 §2b)"),
    (r"MINI560 #2|ขา EN ของ buck|ตัดระบบด้วยขา EN", "software kill is a high-side MOSFET module before both XL4015 (FACTS, 05 §2b, Joo 2026-12-01)"),
    (r"กระจัง[^|]*43\.5–206\.5|grille[^|]*43\.5[–-]206\.5", "grille now x 49–201 (FACTS, job 141)"),
    (r"<\s?15 cm ชะลอ|ToF หน้า < 15 cm|< ?6 cm หยุด", "ToF tiers now slow ≤180 / stop+wait ≤90 / back off ≤50 mm (FACTS, 20 §4, 26)"),
    (r"ตามเข็มนาฬิกา|แผงอยู่ \*\*ซ้าย", "perimeter is counter-clockwise, panel on the right, meters 1→6 no skip (Joo 2026-12-02, FACTS, 20 §4.2)"),
    (r"ภาพกล้อง / หยุด / ไปมิเตอร์|ย้าย OCR เดิม|from reference/old_robot/ocr|PaddleOCR จากหุ่น(เก่า|ตัวแรก)|ระบบ Pi ใหม่ทั้งหมด|Pi system from scratch|Gun \(Pi ?/ ?OCR|ปุ่มไปมิเตอร์ใช้ตอนซ้อม", "Gun = web only (Start + which meter + data from robot); OCR + YOLO = Joo (Joo 2026-12-02 19:50, pi/GUN_TASK.md)"),
    (r"M2 ?x ?10 \+ น็อต|น็อต M2 ?x ?10|M2x10 x8", "ToF boards are held by M3x10 countersunk + nut (job 152, FACTS)"),
    (r"ToF[^|\n]{0,40}~฿408|MOSFET D4184[^|\n]{0,40}\[ต้องหาราคา\]", "ToF x4, MOSFET module AOD4184, MINI560 #2, XT30 pair ordered 2026-12-03 (SHOPPING_LIST A0)"),
    (r"TCRT5000 ?\(?ตัวเปล่า|TCRT5000 \(bare|R 220 ?Ω|220 ?Ω ?x ?4|220Ω─LED|ตัวเปล่า \+ R|ตัวเปล่า 5\.8", "front IR = blue 4-pin TCRT5000 module (AO to ADC, 3V3), sensor desoldered and wired into the old floor pocket (Joo 2026-12-04, FACTS, 18, 19 §4)"),
    (r"สกรูมือหมุน M3x10|thumb screw M3x10|M3x10 knurled", "battery door thumb screws are M3x12 (Joo 2026-12-08, FACTS); CAD dummy names may still say M3x10"),
    (r"M3x8 หัวจม \(countersunk\) ฝาปิดช่องกล้อง", "camera window cap uses M3x7 countersunk (Joo 2026-12-08, FACTS)"),
    (r"M3x7 เตเปอร์", "camera window cap: M3x10 countersunk cut to 8 (no M3x7/M3x8 in stock, Joo 2026-12-08, FACTS)"),
    (r"360[–-]400 rpm", "brush motor bought: N20 6 V 300 rpm (ATROBOT, received 2026-12-12, SHOPPING_LIST B)"),
    (r"ETA 5 ธ\.ค\.|ของมา 5 ธ\.ค", "MASSMORE order received and measured 2026-12-09 (SHOPPING_LIST A0)"),
    (r"M2\.5x5 หัวกลม|M2\.5x8 หัวกลม", "Pi 5 bottom M2.5x6 + top M2.5x4, MDD3A top M2.5x4 (screws met inside the h6 standoffs, 2026-12-12, SHOPPING_LIST F)"),
    (r"สกรูมือหมุน \*\*M3x12|M3x10 เตเปอร์ ตัดเหลือ 8|ตัดปลายเหลือยาว 8", "battery door M3x12 socket, camera cap M3x8 countersunk from LESTPRO (2026-12-12, SHOPPING_LIST F)"),
    (r"ฝั่งขา header ~7[–-]8 mm", "TCRT5000 module M3 hole: hole edge 5 mm from the pin-side board edge (Joo 2026-12-12, FACTS)"),
    (r"31[–-]32 x 14", "TCRT5000 module board measured 30.5 x 13.5, 12 high (Joo 2026-12-12, FACTS)"),
    (r"GPIO27 = buzzer|buzzer \(GPIO27\)|ว่าง 2 ขา", "no buzzer (Joo 2026-12-02): status by LED colour only, GPIO12/13/27 free (FACTS, 19 §7)"),
]

# Files that are history by nature (logs, old options, superseded studies, upstream skills)
SKIP = [
    "engineering_project/WORKLOG.md", "PROJECT_LOG.md", "engineering_project/02_SYSTEM_OPTIONS_LiDAR.md",
    "engineering_project/15_LIDAR_REEVAL.md", "engineering_project/17_BATTERY_5200_RAISE.md",
    "engineering_project/21_ENGINEERING_NOTEBOOK_DRAFT.md", "engineering_project/23_AGENT_SKILLS_REVIEW.md",
    "engineering_project/tools/check_stale.py", "cad/review/", "reference/", "course_deliverables/",
    ".claude/skills/gpio-config/", ".claude/skills/robotics-design-patterns/",
]

def main() -> int:
    hits = 0
    for path in sorted(markdown_files()):
        rel = path.relative_to(ROOT).as_posix()
        if rel.startswith(".git/") or any(rel == s or rel.startswith(s) for s in SKIP):
            continue
        for n, line in enumerate(path.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
            if "<!--hist-->" in line:
                continue
            for rx, now in RETIRED:
                if re.search(rx, line):
                    hits += 1
                    print(f"{rel}:{n}: '{re.search(rx, line).group(0)}' -> {now}")
    print(f"{hits} stale line(s)" if hits else "OK: no stale facts")
    return 1 if hits else 0

if __name__ == "__main__":
    sys.exit(main())
