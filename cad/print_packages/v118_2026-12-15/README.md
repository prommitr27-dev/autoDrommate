# autoDrommate v118 — ชุดเตรียมพิมพ์ 2026-12-15

> **ฐานปัจจุบัน24ธ.ค. v125:** ใช้[ชุดแทน5STLและทะเบียนปัจจุบัน32ตำแหน่ง](../v125_hole_cleanup_2026-12-23/README.md) ข้าม26_Top_Handle;N20ใช้v122/HeadHolderv121/ฝาแบตv120 Adapterใช้ตัวเก่าจริง ZIP/ไฟล์v118เป็นประวัติ ไม่สั่งชิ้นที่พิมพ์แล้วซ้ำ Floor_AรอRuby/J4และฝารอfitจริง M1เปิด

> **แผนล่าสุด22ธ.ค.:** ใช้Adapterตัวเก่า ไม่แก้/ไม่พิมพ์Adapterใหม่ และใช้[HeadHolderv121รุ่นใหม่](../v121_HeadHolder_12x11_2026-12-22/README.md)แทนSTL05เดิมเพื่อทดลองหัว12×11 ไม่พิมพ์05/07เดิมซ้ำ



> **ทะเบียนก่อนv125 (ประวัติv121):** Holder1v121 + Deck_Rear/ฝาแบต2v120 + N20holder1v119 + อีก29v118 จำนวนตำแหน่ง33เท่าเดิม เป็นreferenceไม่ใช่คำสั่งพิมพ์ทั้งหมด Adapterใช้ตัวเก่าจริงซึ่งไม่ใช่แบบØ5ในชุดนี้ ZIPฐานคงเดิม M1เปิด

> **ผลชิ้นเทสล่าสุด18ธ.ค.:** โจเลือกØ4.0(3ขีด)ทั้งรูตันและทะลุจากลองฝัง/ลองขันสกรู ดู[ภาพและNotebook](../../../engineering_project/21_ENGINEERING_NOTEBOOK_DRAFT.md) ไม่ใช่ผลแรงยึด โจไม่ทดสอบแรงยึดเพิ่ม ไม่ปิดM1 รูv118ตรงแล้ว ไม่แก้geometry/exportหรือสร้างZIPซ้ำ ข้อความในZIP17ธ.ค.เป็นsnapshotก่อนรับผล ให้ใช้ผลอัปเดตนี้ประกอบ


STL หุ่น **33ไฟล์ ชิ้นละ1** + ชิ้นทดสอบอินเสิร์ต **2ไฟล์** หน่วย **mm** จากCADฐานv118 ตรวจmeshทุกชิ้นแล้วว่าเป็นsolidปิด1ก้อน ขนาดตรงCAD/ใส่ฐาน200x200x200ตามทิศที่จัดไว้ และไม่รวมของซื้อหรือชุดPan-Tiltเดิม

นี่เป็นชุด **พร้อมนำเข้า slicer เพื่อตรวจและตั้งค่าพิมพ์** ยังไม่ใช่G-codeหรือผลทดสอบประกอบจริง CADv118แก้ขอบสัมผัสกันเฉพาะDeck_Rear/Cover_Frontให้meshปิด โดยคงขนาดและรูประกอบเดิม ไม่รันงานCADเก่าซ้ำ ไฟล์อยู่ที่ STL/ และ TEST_COUPONS/ เปิด START_HERE.html ดูรายการ หรือ PRINT_LIST.csv ในExcel

**คู่มือแก้ไข17ธ.ค.2026:** [ZIPฉบับคู่มือใหม่](autoDrommate_v118_PRINT_PREP_2026-12-17.zip) ใช้35STLเดิมทุกไบต์ เก็บZIP15ธ.ค.ต้นฉบับไว้ [ผลตรวจเทียบ](doc_revision_2026-12-17.json) ไม่ได้รันCAD/exportใหม่

## เริ่มจากชิ้นเล็ก
1. อินเสิร์ตได้รับ10ตัว [Joo17ธ.ค.] ทดลองครบ6รู+ใช้จริง4=10 ไม่มีสำรอง; [TEST_COUPONS/](TEST_COUPONS/README.md): รู3.6/3.8/4.0เป็นช่วงทดลองสมมติ สำหรับอินเสิร์ต M3 OD4 L5 โจเลือกØ4.0ทั้งสองแบบแล้ว ไม่ต้องทดลองเลือกรูซ้ำ
2. Brush_Adapter / Brush_Motor_Holder_N20: ทดลองสวมแกนD2/ตัวมอเตอร์จริงก่อนประกอบ
3. รูอินเสิร์ตเลือก4.0ตรงv118แล้ว; Floor_AยังรอIR, Floor_Bตรวจslicer/ประกอบตามปกติ, Deck_Rearรอวางบอร์ด/แนวไทร์/สายจริงก่อนพิมพ์แผ่นใหญ่ ไฟล์ที่เตรียมคงรูCADปัจจุบัน ถ้าผลทดลองทำให้แก้แบบต้องexportชิ้นนั้นใหม่
4. หลังผ่านจุดค้าง: Floor_A → Floor_B/Decks → ชิ้นแปรง/ถาด → กระโปรง/ฝาแบต → ฝา/Cover_Post/ชิ้นตกแต่ง ตามแผน14

## ตั้งค่าใน slicer
- PETG, หัว0.4 ชั้น0.2 [สมมติจากแผน14]; โครงสร้าง4ผนัง/40%gyroid เปลือก3/20% ตกแต่ง2/10% สีเน้น100% ต้องใช้โปรไฟล์เครื่องจริง
- Floor_A/B และ Deck_Front/Rear กว้าง200mmในกรอบออกแบบ: ฐาน200: ไม่มีขอบเผื่อ brim/skirt; โปรไฟล์5MProฐาน220: ตรวจ usable bed/ทาง brim/skirt ใน preview ห้ามย่อสเกล รุ่นในภาพมีฐาน220x220x220mmตาม[สเปก Flashforge](https://www.flashforge.com/products/adventurer-5m-pro-3d-printer) ภาพไม่แสดงวัสดุ/อุณหภูมิ/ชั้น
- ไฟล์จัดทิศตามแผนเดิมหรือระนาบสัมผัสเตียงที่ตรวจจากCADแล้ว; รายการที่จัดอัตโนมัติระบุไว้ในmanifest ต้องดูชั้นแรก รูสำคัญ และsupportก่อนพิมพ์ โดยเฉพาะถาดฝุ่นที่ตะแคงแกนXตั้ง/หูถาด และส่วนคว่ำฝา
- ตรวจหน่วยmm/สเกล100%และขนาดในตารางก่อนslice ใช้previewทุกชั้นเพื่อดูรูตัน/ทางสกรู/การพาดสะพาน เวลาและน้ำหนักเส้นต้องอ่านจากslicer ไม่ได้คำนวณเป็นผลจริงในชุดนี้

## รายการไฟล์
| # | ชิ้น | จำนวน | ขนาดวางบนเตียง X×Y×Z mm | สถานะ |
|---|---|---|---|---|
| 1 | [Floor_A](STL/01_Floor_A.stl) | 1 | 200 × 200 × 17 | รอผลก่อนพิมพ์เต็ม |
| 2 | [Floor_B](STL/02_Floor_B.stl) | 1 | 200 × 70 × 30.01 | รอผลก่อนพิมพ์เต็ม |
| 3 | [Deck_Front](STL/03_Deck_Front.stl) | 1 | 200 × 130 × 14 | ตรวจใน slicer ก่อนพิมพ์ |
| 4 | [Deck_Rear](STL/04_Deck_Rear.stl) | 1 | 200 × 125 × 14 | รอผลก่อนพิมพ์เต็ม |
| 5 | [Brush_Head_Holder](STL/05_Brush_Head_Holder.stl) | 1 | 17.7 × 37 × 13.5 | ตรวจใน slicer ก่อนพิมพ์ |
| 6 | [Brush_Motor_Holder_N20](STL/06_Brush_Motor_Holder_N20.stl) | 1 | 28 × 34 × 16.2 | พิมพ์ทดลองสวม |
| 7 | [Brush_Adapter](STL/07_Brush_Adapter.stl) | 1 | 5 × 4.999 × 10.01 | พิมพ์ทดลองสวม |
| 8 | [Debris_Tray](STL/08_Debris_Tray.stl) | 1 | 22.5 × 53.706 × 174 | ตรวจใน slicer ก่อนพิมพ์ |
| 9 | [Brush_Guard](STL/09_Brush_Guard.stl) | 1 | 170 × 49.353 × 28.992 | ตรวจใน slicer ก่อนพิมพ์ |
| 10 | [Cover_Front](STL/10_Cover_Front.stl) | 1 | 198 × 120.4 × 65 | ตรวจใน slicer ก่อนพิมพ์ |
| 11 | [Cover_Rear](STL/11_Cover_Rear.stl) | 1 | 198 × 125 × 61 | ตรวจใน slicer ก่อนพิมพ์ |
| 12 | [Skirt_FL](STL/12_Skirt_FL.stl) | 1 | 54 × 72 × 26.4 | ตรวจใน slicer ก่อนพิมพ์ |
| 13 | [Skirt_FR](STL/13_Skirt_FR.stl) | 1 | 54 × 72 × 34.4 | ตรวจใน slicer ก่อนพิมพ์ |
| 14 | [Skirt_RL](STL/14_Skirt_RL.stl) | 1 | 54 × 102 × 27.4 | ตรวจใน slicer ก่อนพิมพ์ |
| 15 | [Skirt_RR](STL/15_Skirt_RR.stl) | 1 | 54 × 98 × 20.4 | ตรวจใน slicer ก่อนพิมพ์ |
| 16 | [Battery_Door](STL/16_Battery_Door.stl) | 1 | 181.398 × 38.8 × 4.8 | ตรวจใน slicer ก่อนพิมพ์ |
| 17 | [Face_Plate](STL/17_Face_Plate.stl) | 1 | 170 × 51 × 5.6 | ตรวจใน slicer ก่อนพิมพ์ |
| 18 | [Eye_L](STL/18_Eye_L.stl) | 1 | 8 × 28 × 3.6 | ตรวจใน slicer ก่อนพิมพ์ |
| 19 | [Eye_R](STL/19_Eye_R.stl) | 1 | 8 × 28 × 3.6 | ตรวจใน slicer ก่อนพิมพ์ |
| 20 | [Front_Grille](STL/20_Front_Grille.stl) | 1 | 152 × 35 × 18 | ตรวจใน slicer ก่อนพิมพ์ |
| 21 | [Fender_L](STL/21_Fender_L.stl) | 1 | 54.498 × 94 × 27.2 | ตรวจใน slicer ก่อนพิมพ์ |
| 22 | [Fender_R](STL/22_Fender_R.stl) | 1 | 54.498 × 94 × 27.2 | ตรวจใน slicer ก่อนพิมพ์ |
| 23 | [Camera_Window_Cap](STL/23_Camera_Window_Cap.stl) | 1 | 101.2 × 26 × 24 | ตรวจใน slicer ก่อนพิมพ์ |
| 24 | [Front_Bumper](STL/24_Front_Bumper.stl) | 1 | 146 × 12 × 4 | ตรวจใน slicer ก่อนพิมพ์ |
| 25 | [PanTilt_Shroud](STL/25_PanTilt_Shroud.stl) | 1 | 71 × 80 × 48 | ตรวจใน slicer ก่อนพิมพ์ |
| 26 | [Top_Handle](STL/26_Top_Handle.stl) | 1 | 90 × 33 × 14 | ตรวจใน slicer ก่อนพิมพ์ |
| 27 | [Wheel_Liner_L](STL/27_Wheel_Liner_L.stl) | 1 | 45 × 79.2 × 18.8 | ตรวจใน slicer ก่อนพิมพ์ |
| 28 | [Wheel_Liner_R](STL/28_Wheel_Liner_R.stl) | 1 | 45 × 79.2 × 18.8 | ตรวจใน slicer ก่อนพิมพ์ |
| 29 | [Fan_Cover](STL/29_Fan_Cover.stl) | 1 | 48 × 47.4 × 4 | ตรวจใน slicer ก่อนพิมพ์ |
| 30 | [Stripe_L](STL/30_Stripe_L.stl) | 1 | 31.35 × 54.515 × 1.2 | ตรวจใน slicer ก่อนพิมพ์ |
| 31 | [Stripe_R](STL/31_Stripe_R.stl) | 1 | 31.35 × 54.515 × 1.2 | ตรวจใน slicer ก่อนพิมพ์ |
| 32 | [Cover_Post_L](STL/32_Cover_Post_L.stl) | 1 | 12 × 11.998 × 58.6 | ตรวจใน slicer ก่อนพิมพ์ |
| 33 | [Cover_Post_R](STL/33_Cover_Post_R.stl) | 1 | 12 × 11.998 × 58.6 | ตรวจใน slicer ก่อนพิมพ์ |

จำนวน33มาจากinventoryจริงล่าสุด รวมCover_Post_L/R และชิ้นเสริมที่เพิ่มหลังตารางเดิม27ชิ้น ไฟล์manifestมีSHA256และทิศที่แปลงเพื่อสอบกลับ ไม่ใช้STLเก่างาน103/107แทนชุดนี้
