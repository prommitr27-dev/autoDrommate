# WORKLOG

## 2026-12-24 — N20 v122 สวมได้; ส่งไฟล์ถาดและฝาแบต

- โจรายงานผลจริงว่า **N20holderv122สวมมอเตอร์ได้แล้ว** ยืนยันเฉพาะการสวม ไม่อนุมานว่าแน่นพอดี/หมุนเงียบ/รับโหลดผ่าน หรือประกอบชุดแปรงครบ ไม่แก้CADและไม่สั่งพิมพ์N20ซ้ำ
- ส่งไฟล์เดิมที่ตรวจแฮชตรงทะเบียน: Debris_Trayv118 และ Battery_Doorv120 ชิ้นละ1 สำหรับนำไปSliceตามที่โจขอ ยังไม่รายงานเริ่มหรือพิมพ์เสร็จ ถาดจัดทิศตะแคงแกนXตั้ง สูง174มม. ต้องตรวจsupport/การยึดเตียงในPreview ไม่มีG-code/คำสั่งพิมพ์จากCodex
- ถัดไป: ลองถอดถาด/ฝาแบตและทางสายจริงหลังพิมพ์; HeadHolderยังรอผลสวม, Floor_AรอRuby/J4, Cover_Front/RearรอฐานPanTilt/สวิตช์/สายจริง **M1ยังเปิด** งานGantt/IRเดิมเก็บไว้

## 2026-12-24 — ใช้ฐาน v125 และรวมแผน Ruby จาก GitHub

- งาน273–276ถอด Top_Handle พร้อมสกรู/น็อตจำลอง4ชิ้นและอุดรูหลังคา2รูเป็นv123; งาน282/283เก็บรูเลิกใช้14จุดและเศษอุดใน Floor_B, Deck_Front/Rear, Cover_Front/Rear เป็นv124 จากนั้นv125เก็บรอยรู ESP32เดิมอีก4จุดบนDeck_Front รวม18จุดเลิกใช้ (ไม่ใช่จำนวนรูใช้งาน)
- ตรวจ289ยืนยัน **v125/latest125 ไม่มีแก้ค้าง 378solids/timeline1025**; ผิวรูใช้งาน176ผิวและช่องสายหลัก3ช่องไม่มีเนื้ออุดเพิ่ม เทียบ373solidsอื่นคงเดิม รักษาการซ่อนกลุ่มESP32ที่โจเปิดไว้ ไม่แก้หรือsaveต้นฉบับเพิ่ม คิวว่าง/สถานะงานเก่าคงเดิม [หลักฐาน native](../cad/bridge/results/289_verify_v125_preserve_display_export.json)
- mainเครื่องรับ2commitถึง4503df1แล้ว รวมแผน [Ruby 1 Pro](RUBY_1_PRO_FLOOR_A_PLAN.md); ชุดSTLv125ทั้ง5ชิ้นแก้ไฟล์ละเอียดในPR5ที่b7dac3fและตรวจผ่านแล้ว รวมประวัติPRในmainของเครื่องแล้ว ไม่ส่งออกชุดv124ซ้ำ งานค้างGantt/IRเก็บครบพร้อมสำเนาก่อนรวม
- ผลตรวจไฟล์สุดท้าย: ชุดเดิมในPR5ไม่ผ่านการเทียบผิว0.03มม.ในช่องวงกลมบางช่อง (รูน็อตเดิมผ่าน); แทนด้วยSTLละเอียดจากv125เดิมทั้ง5ชิ้นและแก้PRที่b7dac3fแล้ว ไม่แก้รูปทรงCAD ผลfreshผ่าน/ไม่มีfailures ตรวจรอยต่อ145คู่ไม่เพิ่มเกิน0.001มม.³ และตัวตรวจปฏิเสธการอุดรูน็อตESP32ปัจจุบันแบบจำลองได้ [รายงานเดิม/ใหม่](../cad/review/v125_pr_mesh_validation_2026-12-24.json) [ทะเบียนปัจจุบัน32ตำแหน่ง](../cad/print_packages/v125_hole_cleanup_2026-12-23/assembly_print_catalog.json)
- รับภาพDeck_Frontชิ้นจริง23ธ.ค. บันทึกพิมพ์แล้ว แต่ยังไม่มีผลfitบอร์ด/น็อตผ่าน; N20v122ยังรอผลลองสวม ไม่สั่งชิ้นที่มีแล้วพิมพ์ซ้ำเพียงเพราะเก็บรูเก่า [หลักฐานภาพ](evidence/deck_front_fit/README.md)
- **M1ยังเปิด:** Floor_AรอมิติRuby/JSTและJ4ที่5/8มม.; ฝาครอบรอลองสวิตช์/ปลั๊ก/ทางสายจริง; N20รอผลfitรุ่นใหม่ ใช้Adapterเก่าต่อ ไม่เริ่มทดสอบทั้งหุ่น

## 2026-12-23 — เลือก Ruby 1 Pro และร่างที่ยึด/ผังสาย

- โจเลือก Ruby 1 Pro สีแดง 2 ตัวพร้อมสาย JST 3 ขา 20 ซม. แทนชุด TCRT5000 เดิม สเปกร้านระบุบอร์ด 8.5 × 23 มม. รูรองรับ M3 และเอาต์พุตแอนะล็อก
- จัดทำ [ร่างแท่น Floor_A และผังสาย](RUBY_1_PRO_FLOOR_A_PLAN.md) ใช้ 3V3 / GND ร่วม / GPIO32–33 เดิม รอวัดตัวจริงและ ADC บนพื้นจริงที่ 5/8 มม. ก่อนปรับแท่นและเงื่อนไขตรวจเทป รอบนี้เป็นงานเอกสาร **M1 ยังเปิด**

## 2026-12-22 — N20ช่องกว้าง11.8เซฟv122; Deck_Front+N20รุ่นใหม่กำลังพิมพ์
- โจส่งภาพมอเตอร์/ที่ยึดและยืนยันว่าสวมได้แต่ต้องฝืนมาก แล้วสั่งเพิ่ม0.4รวม ขยายเฉพาะความกว้าง11.4→11.8(+0.2ต่อข้าง) คงสูง9.9/พื้นรอง/แนวเพลาy30,z10/รูยึดจริง(216,17.5),(216,42.5)/ขนาดนอก28×34×16.2 ไม่Scaleรวม ไม่แก้Adapterที่ใช้ตัวเก่า
- 269หยุดก่อนแตะแบบเพราะตำแหน่งและช่วงzของเครื่องมือตรวจรูยึดผิด;270อ่านรูจริงและตรวจcandidateโดยไม่แก้sourcev121 ตรวจSTLเทียบการตัดอิสระผ่านก่อน271แก้เฉพาะN20/save 272ยืนยันFusionv122/latest122ไม่มีแก้ค้าง383solids/timeline992 อีก382solids/การแสดงผลคงเดิม ไม่มีoldjobreplay/resetdone-state คิวว่าง
- ลบเฉพาะ95.04mm³ ไม่มีเนื้อเพิ่ม NativeFloor_A/ข้างเคียง0;STLหลังsave1solidปิด/ขนาดเดิม เทียบcutอิสระsymmetricdifference0/ผิวคลาด0.000000954mm ตรวจ32ชิ้นพิมพ์อื่นไม่มีชนเพิ่ม ไฟล์รุ่นเดิมSHAไม่เปลี่ยน [N20v122](../cad/print_packages/v122_N20_width11p8_2026-12-22/README.md)
- เลือก[Deck_Front200×130×14พิมพ์คู่N20v122](../cad/print_packages/night_DeckFront_N20_2026-12-22/README.md)2STL/2ชิ้น โจยืนยันล่าสุดว่า **กำลังพิมพ์ทั้ง2ชิ้น** ไม่ใช่พิมพ์เสร็จ/fitผ่าน ไม่มีเวลา/วัสดุจริงรอบนี้ ไม่ใช้3h22m/42.26gของรอบGuardแทน ไม่ปรับslicer/สั่งพิมพ์แทนโจ
- ถัดไป: หลังเย็น/ถอดsupport ลองN20ด้วยมือ รายงานแน่น/พอดี/หลวม พร้อมภาพ และลองDeck_Frontกับเสา/รูยึด ไม่ฝืนขัน ยังไม่ทดสอบทั้งหุ่น ไม่พิมพ์Floor_B/Guard/HeadHolder/หมุดซ้ำ Floor_AพักJ4ตามเดิม M1เปิด ไม่ทับGantt/IRอีกแชต

## 2026-12-22 — หมุด Floor_A/B และชุดแปรง: โจรายงานพิมพ์แล้ว
- โจยืนยัน Floor_B พิมพ์แล้ว จึงเอาออกจากชุดใหม่; ต่อมาโจส่ง Prepare/Preview และสั่งบันทึกว่าพิมพ์แล้วสำหรับ HeadHolder v121 + N20holder v119 + Brush_Guard v118 + หมุด2ตัว รวม4STL/5ชิ้น รายงานจากโจ ไม่ใช้ภาพPreviewแทนหลักฐานพิมพ์เสร็จหรือประกอบผ่าน
- งาน267อ่านขอบที่เลือกบนFloor_Aเป็นรูหมุดØ3.1@(178,190) ไม่ใช่ช่องหลบหัวน็อต;268ตรวจสองแกนx72/178,y190 ในv121: Floor_A z0–2.5 / Floor_B z2.5–5 รวม5mm ทั้งสองรูØ3.1
- สร้างหมุดพิมพ์ทดลองØ2.9×4.8 ลบคม0.3สองปลาย จำนวน2ในไฟล์เดียว เผื่อเส้นผ่านศูนย์กลาง0.2/เมื่อจัดกึ่งกลางจมด้านละ0.1mm [สมมติรอลองพิมพ์จริง] Nativeตรวจไม่ชน383solids และSTLตรวจFloor_A/B4คู่0mm³ ไม่แก้แบบเดิม/ไม่save/replay/reset; Fusionยังv121,383solids/timeline990 สถานะmodified=trueจากเดิมคงไว้ ไม่สรุปว่าแอปไม่มีแก้ค้างจากผล266ในอดีต
- ชุดไฟล์และผลตรวจ: [ชุดพิมพ์ต่อ](../cad/print_packages/next_print_floor_dowels_2026-12-22/README.md) สำเนาHolder/N20/GuardตรงSHAเดิม ไม่รวมFloor_B/Adapter/Deck_Rear/Floor_Aและcouponที่ไม่ต้องพิมพ์ซ้ำ
- ภาพSliceใช้โปรไฟล์PETG_Test_0.20mm,หัว0.4,ชั้นแรก/ชั้นปกติ0.2ที่มองเห็น มีSupport; ประเมิน3h22m,13.83m/42.26g รวมSupport (model12.45m/38.04g) ไม่ใช่ค่าจริงหลังพิมพ์ ไม่ได้ตรวจอุณหภูมิ/ผนัง/infillทุกหน้า ไม่เปลี่ยนsetting/ทิศ/scaleหรือกดพิมพ์แทนโจ
- ถัดไป: รอชิ้นเย็น/ถอดSupportแล้วลองหัวจริง12×11,มอเตอร์N20,แนวGuard และหมุดเมื่อประกบFloor_A/Bได้ ไม่ฝืนสวม ไม่สั่งพิมพ์Floor_Aข้ามJ4 ภาพผลหมุดเก็บevidence/floor_dowel_fit ส่วนแปรงเก็บevidence/brush_fit ยังไม่มีfitจริงรุ่นใหม่/ผลรับแรง M1เปิด ไม่ทับGantt/IRอีกแชต

## 2026-12-22 — โจใช้ Adapter เก่า; HeadHolder สำหรับหัว12×11 เซฟ v121 และส่ง STL1ชิ้น
- โจเปลี่ยนscopeเป็นพิมพ์เฉพาะHeadHolder/Adapterใช้ตัวเก่า จึงถอนการรอวัด/แก้N20/Adapterและพิมพ์Adapterใหม่0 โจส่ง12×11และชี้แจงว่าเป็นหัวจริงกว้าง×สูง ไม่ใช่ช่องพิมพ์ เลือกช่อง12.2×11.2เผื่อเริ่ม0.1/ด้าน [สมมติรอลอง] โดยยังไม่ได้รับขนาดช่องพิมพ์เก่า
- พบFusionปิด เปิดแอปเดิมผ่านComputerUseและ264เปิดcloudfileเดิมprojectdโดยไม่สร้างproject/geometry/saveใหม่ ยืนยันv120/latest120ไม่มีแก้ค้าง383solids/timeline986 ก่อน263ตรวจcandidate ช่อง12.9เดิมชัดเจน เพิ่มเนื้อในช่อง312.585mm³ คงแกน/รูยึด/ลึก10.5/ขนาดนอก ไม่ชนFloor_A/ตัวแทนหัวใหม่12×11×10หรือชิ้นอื่น
- `verify_head_holder_fit.py`ตรวจcandidateผ่านก่อนแก้:หนึ่งsolid/watertight,เพิ่มmesh312.585382/ไม่มีเนื้อลบ,เทียบjoinอิสระsymmetricdifference0,maxsurface0.000001892mm,หัว12×11และ32คู่ไม่ชน
- 265joinHolderและลดตัวแทนหัวจาก12.5squareเป็น12×11 (คงlength10/ศูนย์เดิม),อีก381solidsคงbounds/volume/faces/visibility,รักษาappearance/material/camera ไม่เปลี่ยนAdapter/N20/จุดที่แก้แล้ว 266ยืนยันv121/latest121ไม่มีแก้ค้าง383solids/timeline990 คิวว่าง/entriesเก่าคงเดิม exportเฉพาะHolder
- [STLv121](../cad/print_packages/v121_HeadHolder_12x11_2026-12-22/README.md)หลังsaveตรวจผ่านและSHAตรงcandidate6e1574b907668c35d77dfc2b0c2343de20c6a7b65772b26ce349528fdeefa736 ทะเบียน33ตำแหน่งเป็นreferenceไม่ใช่คำสั่งพิมพ์ทั้งหมด Adapterใหม่0ใช้เก่า1 แต่ยังไม่อ้างตัวเก่าสวมผ่าน ไม่มีSlice/G-code/สั่งพิมพ์หรือfitจริงรุ่นใหม่ M1เปิด
- ตอบโจตามFACTSว่าอินเสิร์ตM3OD4L5มี4จุด:ถาดฝุ่นFloor_A2/ล้อประคองFloor_B2 น็อตล้อประคองM3×6หัวกลม2ตัว Holderไม่ใช้อินเสิร์ต คงรูสกรูทะลุเดิม
- แก้วันที่รับผลfitที่ลง21ตามcontextเก่าเป็น22ตามเวลาเครื่องและcommit8d0bdfb22ธ.ค.12:27+07 ย้ายfit report/แก้ลิงก์โดยไม่ทิ้งข้อมูล วันพิมพ์จริงยังไม่ระบุ วันที่CADv120และชุดเก่า21คงเดิม อัปเดตFACTS/STATE/NEXT/Notebook/BOM/07/คู่มือ/Drawingsource ไม่แตะGantt/IRที่ค้าง

## 2026-12-22 — รับผลลองสวมชุดแปรงและค่ารูจริง4mm/Adapterพิมพ์5mm (ก่อนเลือก Adapter เก่า)
- โจรายงานBrush_Adapterใหญ่จนสวมแปรงไม่เข้า,ฝั่งN20เล็ก,HeadHolderหลวม แล้วชี้แจงว่าN20หมายถึงรูDในAdapterแน่นจนเพลาไม่เข้า ไม่ใช่ตัวนอกหลวม
- ค่า4mmที่โจส่งเป็น**รูที่ปลายแปรง** และยืนยันว่าเป็นรูกลม (Dหมายถึงdiameterในข้อความนี้);ตัวนอกAdapterพิมพ์จริงวัด5mmตรงCADเดิม และโคนติดเตียงบาน บันทึกตามคำรายงาน ไม่เอา4ไปขยายรูN20 ไม่เดาสาเหตุอุณหภูมิ/flowหรือปรับprofile
- ตรวจsourceReviseBrushDrive/job232เทียบmanifestเดิม:AdapterOD5/รูD2.2ฝั่งแบน1.7ลึก8,Holderช่อง12.9×12.9ลึก10.5ยังคงในnativev120 จึงต้องแก้interfaceรูแปรงที่เดิมตีความ5และdummyที่ใช้ตรวจ พร้อมปรับfitเฉพาะจุด ไม่Scaleรวม/ย้ายแกน/ย้อนงานMotorHolderN20ที่ผ่านแล้ว
- โจมีเวอร์เนียร์และกำลังส่งค่าเพิ่ม ขอทวนเพลาโลหะN20โตสุด/แบนถึงโค้ง (เดิม2/1.5)เพราะรูพิมพ์ยังไม่เข้า และรอหัวลูกปืน/ช่องHolderกว้าง×สูงก่อนกำหนดCAD ไม่มีการแก้หรือคิวใหม่ในรอบรับข้อมูล Nativeที่เซฟยังv120
- สร้าง[fit report](tests/brush_fit/2026-12-22_fit_report.md)และ[evidenceปลายแปรง](evidence/brush_fit/README.md) อัปเดตFACTS/STATE/NEXT/Notebook/BOM/owner07และคำเตือนไฟล์พิมพ์ พักพิมพ์ซ้ำสองSTLเดิม ไม่สรุปFloor_Bหรือplate3เสร็จ ไม่แตะGantt/IR/วงจร **M1เปิด**

## 2026-12-21 — โจชี้แจงสถานะแก้ค้าง; ใช้ candidate และเซฟ Deck_Rear/ฝาแบต v120 สำเร็จ
- หลังพักapply โจตอบว่าเปลี่ยนเพียงซ่อน/แสดงชิ้นส่วนหรือมุมมอง จึงบันทึกคำชี้แจงใน261 ตรวจsource119/latest119/สถานะตรงpreflightและSHAcandidateสด รักษาทั้งbody/occurrencevisibility,appearance/materialและcameraไว้ก่อนsave ไม่discardหรือรีเซ็ต
- 261แก้เฉพาะDeck_RearและBattery_DoorตรงcandidateBRep(<0.001mm³),ขนาดและหนึ่งlumpเดิม อีก381solidsคงbounds/volume/faces/visibility สี่localcutเพิ่มtimeline978→986 ตรวจD7A/B/ฝาSkirt0และฐาน/บ่าน็อตคงเดิม แล้วsave [ผล261](../cad/bridge/results/261_apply_deck_door_clearance.json)
- 262ยืนยัน **v120/latest120,document_modified=false,383solids,timeline986** ตรวจ31printpartsที่ไม่เปลี่ยนตรงเดิม เก็บN20v119/Skirtและการแสดงผลไว้ คิวว่าง/entriesเก่าคงเดิม Exportเพียงสองชิ้นเข้า[ชุดv120](../cad/print_packages/v120_Deck_Door_clearance_2026-12-21/README.md) [ผล262](../cad/bridge/results/262_verify_v120_export_deck_door.json)
- ตรวจSTLหลังreloadผ่าน1solid/watertight/ขนาดเดิมทั้งคู่ ทรงตรงcandidateอิสระและSHAตรงcandidateที่ผ่านก่อนแก้:Deck8f2145db554dbc345e32d218e1520996dd5f55ac50e4e63ad12682194ddd09d0;ฝา85dbac5de1271fbf48d9febd9584a0ee71f901c13e7032c8e159362106086c36 คัดกรอง63คู่ไม่เพิ่มclashใหม่ แยกfaceterrorตามรายงาน NativeD7/ฝาSkirt0 ไม่ใช่ผลfitจริง
- ชุดไฟล์33ชิ้นใช้2v120+N20v119หนึ่ง+30v118และ2couponเดิม ไม่เขียนทับไฟล์/ZIP ไม่ทำZIPซ้ำ ไม่Slice/G-code/สั่งพิมพ์ใหม่ ไม่ให้ทิ้งหรือพิมพ์Deck_Rearเก่าใหม่อัตโนมัติ คงplate3เดิม อัปเดตFACTS/STATE/NEXT/Notebook/BOM/คู่มือ/แหล่งDrawing M1เปิด J4/fitจริงยังค้าง Gantt/IRอีกแชตคงเดิม

## 2026-12-21 — ตรวจ Deck_Rear/ฝาแบตก่อนแก้ ได้candidateที่ผ่านแต่พักapplyเพราะสถานะแก้ค้าง
- โจสั่งแก้สองจุด ตรวจGit16aba31และคิวเดิมว่าง รักษาGantt3ไฟล์/IR1ไฟล์ที่ค้างของแชตอื่น 258หยุดที่guardก่อนแตะต้นฉบับ 259ยืนยันFusionv119/latest119,modified=true,383solids,timeline978,33nativepartsvolume/faces/occurrenceยังตรงเดิม ไม่มีfeatureใหม่ ขอให้โจระบุสิ่งที่แก้ค้าง ไม่เดาหรือdiscard/saveทับ
- 260ทำcandidateในtemporarydocและตรวจsourcefullsnapshot/modified/timelineคงเดิมหลังปิดtemp:Deck_RearAตัดD7แนวดิ่งเหนือผิวz54,Bหลบรางขวาเต็ม2mmและเชื่อมช่องขาดเดิม ตัดรวม74.158006mm³คงฐาน/รูเสา/ช่องไทร์/บ่าน็อตยึดฝา ตรวจD3/6/6.4/7เหนือแผ่นผ่าน D7เป็นขนาดออกแบบไม่ใช่ผลวัดฮาร์ดแวร์จริง
- พบสาเหตุฝาแบตจากงาน168:plugอุดรูเริ่มy245.95ชนบ่าจบ246 วงแหวนØ6.4/รูØ3.2ล้ำ0.05mm=1.2063716mm³ต่อข้าง ตัดเฉพาะฝาด้วยSkirtเดิมรวม2.412743mm³ คงแกนM3และหน้าขันชิด ไม่เพิ่มgap/ไม่แก้Skirt
- `verify_deck_door_clearance.py`ตรวจcandidateexportผ่านหลังเทียบชนิดgeometryให้ถูก:STLfacetD6.98ติดเล็ก0.001076mm³จึงscreeninscribedD6.94ตามsurfaceTol0.03/nativeD7ยัง0,การแบ่งรูØ3.2ใหม่ต่างmeshฐาน0.008538แม้nativeฐานไม่เปลี่ยน,และreferenceฝาใช้ระนาบclamping246แทนmeshcylinderที่แบ่งผิวไม่ตรงกัน ไม่ลดเกณฑ์native ข้อจำกัดและค่าดิบอยู่[รายงาน](../cad/review/deck_door_candidate_2026-12-21.md)
- Candidateทั้งสองหนึ่งsolid/watertight/ขนาดเดิม ระยะผิวเทียบอิสระDeck0.010280mm/ฝา0.000052mm คัดกรอง63คู่ไม่เพิ่มclashใหม่ (แยกจุดmeshเล็กเดิมและฝา/RR0.009522ที่native0) SHA33ฐาน/N20v119คงเดิม สร้างภาพจุดหลบและ[ชุดcandidate](../cad/print_candidates/Deck_Door_clearance_2026-12-21/README.md)
- เตรียม261ในjobs_holdและตรวจsyntax คง381solids/การแสดงผลและมีrollbackเฉพาะfeatureใหม่ **ไม่เข้าคิว/ไม่แก้หรือsaveต้นฉบับ/ไม่มีv120ใหม่** รอคำตอบโจเรื่องสถานะแก้ค้างแล้วตรวจสดต่อ อัปเดตFACTS/STATE/NEXT/Notebook/BOM/Drawingแหล่งงานค้าง ไม่สั่งพิมพ์หรือข้ามทั้งหุ่น M1เปิด

## 2026-12-21 — ตรวจงานก่อนแก้ N20; Fusion v119 และ STL รุ่นแก้ผ่านตรวจ
- โจเปิดโมเดลแล้วสั่งตรวจงานก่อนแก้ ตรวจUIและBridge:253ยืนยันv118ไม่มีงานแก้ค้าง/latest118,383solids/timeline976,33nativepartsและSHAชุดฐานตรงครบ ผล[253](../cad/bridge/results/253_inspect_v118_before_n20_edit.json)
- NativeยืนยันN20/Floor_A30.6024mm³ที่z4.88–5.00; คู่เล็ก4คู่จากmeshauditมีnativeintersection0 จึงไม่ใช้เป็นเหตุพัก/พิมพ์ซ้ำ ฝาแบต/Skirt_RL,RRมีnativeซ้อนข้างละ1.2063716mm³ยังต้องจำแนกรอยต่อ ไม่แก้ในรอบนี้
- 252exporttemporaryไม่ผ่านเพราะชื่อbodyหลังBaseFeatureเป็นBody1;finallyปิดtempไม่saveต้นฉบับ 253ตรวจซ้ำคงเดิม 254ใช้resultbodyจริงexportcandidateผ่าน; ตัวตรวจmeshครั้งแรกหยุดจากการเทียบSTLกับBRepตรงๆ แก้ตรวจส่วนเปลี่ยนเทียบbaselineผิวโค้งv118ต่างBRep0.095462mm³ และcandidateอิสระ symmetricdifference0 จึงผ่าน ไม่ลดchecks
- 255หยุดที่relativepathguardก่อนแตะCAD งานใหม่256ระบุabsolutepathภายในrepo แก้เฉพาะN20ลบFloor_A30.6024mm³ ไม่เพิ่มเนื้อ/ย้ายรู/scale อีก382solidsคงbounds/volume/facesเดิม timeline976→978 แล้วsave งาน257ยืนยันv119latestcloudไม่มีงานแก้ค้างและexportเฉพาะN20 ไม่replay252/255หรือแก้done-state
- [ชุดdelta v119](../cad/print_packages/v119_N20_clearance_2026-12-21/README.md):หนึ่งSTLใหม่ ขนาด28×34×16.2mm,watertight/หนึ่งsolid,Floor_Aและ32คู่ซ้อน0 ไม่มีเนื้อเพิ่ม ตรงcandidateอิสระ SHA6009e50377e46467f376a5d9f10720e8340fd9316a228008c128ede93a7fff55;อีก32ชิ้นอ้างชุดฐานv118เดิม SHA33ฐานคงเดิม ไม่มีZIPซ้ำ/G-code/Slice/สั่งพิมพ์หรือfitจริง
- อัปเดตFACTS/STATE/NEXT/Notebook/BOM/คู่มือพิมพ์และแหล่งDrawingตามผลจริง M1เปิด แผนplate3ของโจคงFloor_B+Adapter+HeadHolderเดิม ไม่แตะGanttอีกแชต/IR/firmware/วงจรหรือทดสอบทั้งหุ่น ดู[รายงาน](../cad/review/v119_n20_clearance_2026-12-21.md)

## 2026-12-21 — แก้สถานะplate4; เตรียมN20 candidate และเลือกพิมพ์3ชิ้นก่อน
- โจส่ง[Preview4ชิ้น](evidence/brush_print/2026-12-21_four_part_preview_NOT_STARTED.png) ยืนยันชิ้นเล็กคือAdapter/HeadHolder/N20 แต่แก้คำตอบจากกำลังพิมพ์เป็น**ยังไม่เริ่ม** แล้วเลือกFloor_B+Adapter+HeadHolderก่อน เอาN20ออก ยังไม่มีผลเริ่มหรือเสร็จชุดใหม่ Screenshotเก็บbyte-identical;9h43m/42.61mเป็นประมาณplate4 ไม่อ้างplate3
- สร้างcandidateด้วย`prepare_n20_floor_candidate.py`: holderลบactualFloor_Aจากmeshv118 ตัด30.602372mm³ที่x204.5–225,y23.78–36.22,z4.88–5.00 ไม่ย้าย/scale ไม่มีเนื้อเพิ่ม คงbounds28×34×16.2 หนึ่งsolid/watertight/windingถูกต้องหลังexport/reload ตรวจ32คู่ไม่เหลือintersectionและ33SHAเดิมไม่เปลี่ยน ดู[verification](../cad/print_candidates/N20_floor_clearance_2026-12-21/verification.json)
- Candidateไม่ใช่nativeรุ่นใหม่/ผลfitจริง โจเปิดFusionให้ พบUIHome/กล่องOpenมีโมเดลเดิม แต่การโฟกัสหน้าต่างล้มเหลวและลองกู้แล้วยังไม่ได้ ขอให้โจเปิดโมเดล ยังไม่แก้/saveต้นฉบับ เตรียมpreflight252แบบread-onlyในjobs_hold ตรวจsyntaxผ่าน **ไม่เปิดคิวและไม่แตะdone-state** ตรวจ120งานเดิมไม่มีhashค้างก่อนเตรียม
- GitHubmainตรวจตรง7e75f8aและไม่มีopenissueจากCLI;M1ยังเปิดตามสถานะโครงการ ไม่แก้Ganttอีกแชต/IRที่ค้าง ไม่ทำวงจร/ทดสอบทั้งหุ่น บันทึกNotebookและงานถัดไปตามผลจริง

## 2026-12-21 — ตรวจ mesh33ชิ้นและทางหัวสกรูหลังโจพบจุดบังรู
- โจระบุว่าน่าจะเป็นรูใต้ก้อนยึดฝาใกล้ถาดpower board ถึงฝืนใส่ได้ก็ควรไม่บัง ตรวจofflineSTLv118ครบ33 SHA/พิกัดประกอบ/meshผ่าน ไม่แก้CAD/export/คิวBridge
- [รายงาน](../cad/review/v118_offline_clearance_2026-12-21.md): A(210,182)ก้อนฝาและB(205,150)รางHW-517ไม่บังแกนØ3 แต่ชนพื้นที่สมมติØ6เหนือแผ่น5.166/14.914mm³ ตามลำดับ Aสอดคล้องรายงานโจ Bยังเป็นจุดคัดกรองไม่ใช่ผลขันจริง
- ตรวจ71คู่meshพบ7คู่มีปริมาตรซ้อน>0.01: N20holder/Floor_A30.602mm³หนา0.12mm; ฝาแบต/Skirtท้าย1.20/1.21mm³ต้องทบทวนnative; อีก4คู่เล็กใกล้ผิวmesh ไม่สรุปว่าชนจริงทุกคู่ ตรวจ221รายการจากแกนเก่าv108เป็นscreeningไม่ใช่รับรองรูv118ครบทุกตัวยึด
- พักคำแนะนำเริ่มพิมพ์N20holder/Floor_A/ฝาแบตและSkirtท้ายที่เกี่ยวจนทบทวนจุดพบ Deck_Rearชิ้นเดิมยังใช้ลองวางบอร์ดได้ ไม่ฝืนขัน M1ยังเปิด ภาพA/Bและรายงานเพิ่มNotebook/สถานะโดยไม่ทับGanttที่อีกแชตกำลังทำ



## 2026-12-21 — รูป Deck_Rear และรอยช่องแม่เหล็กเก่า
- โจส่งภาพชิ้นพิมพ์จริง เก็บ[evidence/deck_rear_fit/2026-12-21_top_as_printed.jpg](evidence/deck_rear_fit/2026-12-21_top_as_printed.jpg) เป็นหลักฐานการพิมพ์ ไม่ใช่ผลfitบอร์ดหรือขันฝาผ่าน
- ตรวจSTLv118พบผิวช่องØ8.2จากz50.9ถึง54ที่(31.5,231)/(218.5,231) ตรงตำแหน่งแม่เหล็กที่ReshapeCoverV2ย้ายไว้ แต่job156อุดพิกัดเดิม(31,240)/(219,240) จึงเหลือรอยช่องเก่า ไม่ใช่เบ้ารับเสาใหม่ การออกแบบปัจจุบันยังไม่ใช้แม่เหล็ก
- โจตัดสินใจคงใช้ชิ้นนี้ต่อโดยแจ้งว่า“น่าจะขันได้อยู่” **ยังไม่ใช่ผลขันจริง** พักการแก้CAD/อุดรู/พิมพ์ซ้ำ ไม่เพิ่มงานแก้จุดนี้เป็นตัวบล็อกการลองวางบอร์ด ไทร์ และสาย M1ยังเปิดตามIR/fitที่ค้าง



## 2026-12-21 — วางแผนวันนี้ตาม M1 (ยังไม่ใช่ผลปฏิบัติ)
- โจขอแผนวันนี้ ตรวจGitสถานะและเอกสารล่าสุดแล้ว ใช้Deck_Rearที่ยืนยันพิมพ์แล้วเป็นงานแรก: วางสามบอร์ด/ถ่ายบน-ข้าง → ลองไทร์/สายแบบไม่ต่อแบต → เตรียมพิมพ์ชิ้นยึดแปรง/N20/adapter → จัดหาIRทดแทนตามแผนเดิม
- เก็บลำดับในNEXT_STEPS แยกแผนจากงานเสร็จ ไม่เดาเวลาSlice/วันพิมพ์/เปอร์เซ็นต์ ไม่ข้ามM1หรือปิดfitก่อนมีหลักฐาน โค้ดIRและGanttแก้ค้างคงไว้ ไม่มีการเปิดCAD/สั่งพิมพ์/จ่ายไฟจากรอบวางแผน


## 2026-12-21 — ล้างไฟล์ชั่วคราวและสำเนาซ้ำตามคำสั่งโจ
- ตรวจrobotทั้งโฟลเดอร์ก่อนลบ พบขนาดรวมประมาณ6.77GiB ส่วนใหญ่เป็นvenvYOLO/OCRที่ยังใช้ในโปรเจกต์ จึงเก็บdependenciesไว้
- ลบcacheสร้างใหม่ได้3313โฟลเดอร์ และสำเนาที่ตรวจSHAตรงZIPต้นฉบับ: โฟลเดอร์แตกชุดพิมพ์v118วันที่15ธ.ค.(44ไฟล์) กับRaspberryPi5.stepที่gitignore เก็บZIPต้นฉบับและhashไว้ ตรวจพาธอยู่ในrepo/ไม่มีreparseก่อนลบ ไม่แตะ.git/pi/firmwareหรือไฟล์tracked
- ลบ24082ไฟล์ ขนาดรวม510161022bytes (~486.53MiB); เป็นlogical file sizes ไม่ใช่ผลวัดพื้นที่ดิสก์จริงหลังcompression เก็บ[receipt](environment/cleanup_2026-12-21.json) ไม่ลบvenv/โมเดล/ภาพหลักฐาน/ไฟล์พิมพ์ต้นฉบับหรือชุดย้ายเครื่อง
- ตรวจหลังลบไม่มีtracked deletion; Pythonหลักimportopenpyxl/numpy/matplotlib/trimeshผ่าน YOLOtorch2.11.0+cu128และOCRpaddle3.2.0importผ่าน โค้ดIR/Ganttที่แก้ค้างและExcellockที่กำลังเปิดคงไว้ ไม่เปลี่ยนสถานะฮาร์ดแวร์หรือM1


## 2026-12-21 — ส่งภาพตำแหน่งบอร์ด Deck_Rear ให้โจลองสวม
- สร้างrenders/2026-12-21_Deck_Rear_board_fit_map.pngด้วยtools/render_deck_rear_fit_map.py จากSTLv118ตรวจSHAและตำแหน่งในหลักฐาน239/238/247 มีหมายเลขpower board/MINI560servo/HW-517และช่องไทร์ ไม่แก้geometryหรือเปิดคิวCAD
- เพิ่มภาพ/ที่มาลงNotebookและลิงก์งานถัดไป เตรียมevidence/deck_rear_fitสำหรับรูปด้านบน/ด้านข้าง/ไทร์และสาย ยังไม่มีผลfitจริง ไม่ปิดM1 ไม่แก้โค้ดIRหรือไฟล์Ganttที่อีกแชตกำลังทำ


## 2026-12-21 — sync GitHub และยืนยันชิ้นพิมพ์ Deck_Rear
- ตรวจremote prommitr27-dev/autoDrommate และGitHubmain aa4ef72808f5ae20f06103070311c86af239e449 (mergePR4/63f019f) อ่านการเปลี่ยนแปลงAGENTS/skill/สถานะแล้ว fast-forwardจาก158231f โดยไม่stash/resetหรือทับโค้ดIRที่โจแก้ค้าง; ตรวจSHA256ก่อน/หลังตรงกัน โฟลเดอร์แตกSTLเดิมคงไว้
- โจยืนยันล่าสุดว่า **ชิ้นหุ่นที่พิมพ์แล้วคือDeck_Rear** แทนรายงานคาดว่าด้านล่าง ไม่ใช่ผลตรวจชิ้นงาน/ลองสวมผ่าน วันพิมพ์จริงและค่าพิมพ์ที่ใช้ไม่ได้ระบุ ไม่เหมาว่าใช้support/G-codeที่เคยSliceในแชต
- อัปเดตFACTS/STATE/NEXT/NotebookและGanttเฉพาะรายการส่งต่อวันที่21ธ.ค. ไม่เดาเปอร์เซ็นต์พิมพ์หรือวันทำจริงของชิ้นที่ไม่ทราบ ไม่แก้CAD/วงจร/firmware โจใช้ชิ้นพิมพ์ลองสวมบอร์ด/ไทร์/สายต่อได้; J4รอซื้อTCRT5000ใหม่ M1ยังเปิด


## 2026-12-21 — ส่งต่อสถานะ Deck_Rear และ J4

- แหล่งข้อมูลคือข้อความจากโจในแชตนี้ รายงานช่วงแรกยังไม่ยืนยันชื่อชิ้น ต่อมาโจยืนยันDeck_Rearพิมพ์แล้วตามรายการอัปเดตด้านบน; ยังไม่มีผลลองสวม
- โจแจ้งว่า J4 ต้องรอซื้อ TCRT5000 ตัวใหม่ เมื่อได้ของจึงวัด AO บนกระเบื้องและเทปดำที่ระยะ 5 และ 8 mm ก่อนตัดสินความสูง IR สำหรับ `Floor_A` ระหว่างรอใช้ชิ้น `Deck_Rear` ที่โจยืนยันแล้วลองสวมบอร์ด สายรัด และสายไฟจริง **M1 ยังเปิด**
- เพิ่มขั้นตอนรับช่วงและส่งต่องานใน [autodrommate-system](../.claude/skills/autodrommate-system/SKILL.md) และอัปเดต [สถานะ](PROJECT_STATE.md) กับ [งานถัดไป](NEXT_STEPS.md)

## 2026-12-18 — E-stop/KCD4 ต่อครบตามโจ; เตรียมทดสอบ IR J4
- โจรายงานต่อวงจรE-stopและKCD4ครบแล้ว เป็นรายงานการต่อสาย ไม่ใช่ผลจ่ายไฟ/ฟิวส์/E-stopผ่านการทดสอบ ยังไม่ปิดM1
- เตรียม[sketchIRแยก](tests/ir_tcrt5000_bench/README.md): VCC3V3/GND,AOซ้ายGPIO32/ขวาGPIO33,DOไม่ต่อ ตามPinmap19§4 ใช้ESP32USBอย่างเดียว ถอดแบต/ไฟภายนอก ไม่ทดสอบทั้งหุ่น
- รอค่าAOบนกระเบื้อง/เทปดำที่5/8mmจริง ไม่มีthresholdเดา ไม่แก้firmwareหลักหรือCAD



## 2026-12-18 — เตรียมวงจรและส่งไฟล์พิมพ์ตามคำสั่งโจ
- เตรียม[NEXT_SESSION_WIRING_AND_PRINT](NEXT_SESSION_WIRING_AND_PRINT.md) อ้างคู่มือ22/ผัง/Pinmap/ประวัติทดสอบเดิม เริ่มขั้น1แบบไม่ต่อแบต ไม่ออกแบบหรือทดสอบวงจรใหม่ ไม่แตะfirmware/CAD
- ส่งลิงก์ZIP/STL v118เดิม ไม่exportหรือทำZIPซ้ำ แก้READMEภายนอกZIPให้ทราบผลเลือก4.0แล้ว; G-codeที่สำรองเป็นcoupon ไม่ใช่ชิ้นหุ่น M1ยังเปิด IR/fitอื่นยังค้าง ไม่มีการสั่งพิมพ์หรือจ่ายไฟจริง


## 2026-12-18 — บันทึกผลชิ้นเทสอินเสิร์ตและภาพในNotebook
- โจส่งภาพและผลจริง เลือกØ4.0(3ขีด)ทั้งรูตัน/ทะลุ; ตัน3.6/3.8เอียงหรือเบี้ยว ทะลุ3.6/3.8มีPETGเข้าเกลียวมากกว่า4.0ซึ่งเริ่มขันดันเศษออกได้ เก็บภาพต้นฉบับในevidenceและตารางผลNotebook
- ไม่ใช่ผลแรงยึด โจไม่ทดสอบแรงยึดเพิ่ม ไม่เพิ่มเป็นงานค้าง ไม่ปิดM1; รูCADเดิม4.0อยู่แล้ว ไม่เปิดFusion/export/คิวBridgeหรือแตะวงจร อัปเดตFACTS/สถานะ/งานค้าง/Ganttเฉพาะบันทึกผล ไม่เพิ่มเปอร์เซ็นต์CADหรือประกอบ


## 2026-12-17 — สำรองย้ายเครื่องตามคำสั่งโจ
- ตรวจ4commit20a2021/7350bbe/ed9a186/f18ff6c: เฉพาะDrawing/สถานะ5ไฟล์ ไม่มีวงจร/CAD; check_staleผ่านและpushถึงf18ff6cแล้ว
- เก็บโปรเจกต์3MF/G-code/verificationที่อยู่นอกrepo, Process+FilamentPETG_Test_0.20mmจริง4ไฟล์, GlobalSkillพร้อมagent/profile/AGENTS, Drawing/PDFเก่าที่แผนใหม่อ้าง และZIPชุดพิมพ์v118เข้าtransferZIPพร้อมSHA256รายไฟล์
- เพิ่มวิธีกู้และscriptdry-run: ตรวจhashทุกpayloadก่อนเขียน ไม่ทับไฟล์เดิมที่ต่างกัน ไม่รวมauth.json/config.tomlทั้งไฟล์หรือsessions; ค่าmodel/effortเดิมเก็บเฉพาะ2fieldเป็นreferenceไม่restoreอัตโนมัติ
- ทดสอบกู้คืนในtemporarytarget รวมdry-run/apply/idempotence/conflict และตรวจZIP/manifest/ต้นฉบับคงเดิม ผลตรวจอยู่ในโฟลเดอร์migration ไม่มีการติดตั้งลงเครื่องปลายทางจริงหรือเปิดคิวCAD
- โจแจ้งเริ่มลองพิมพ์แล้ว ไม่ได้หมายถึงรูนำ/ประกอบผ่าน M1ยังเปิด งานSolidWorksยังรอtemplate ไม่มีการทำวงจรหรือreplay236/237

## 2026-12-17 — แก้เอกสารสถานะ/ชิ้นทดลองและเชื่อมบัญชี
- Jooอนุญาตแก้หลังรอบอ่านอย่างเดียว: ตรวจmain8112ea5ตรงGitHub, trackedสะอาด, โฟลเดอร์แตกZIP44ไฟล์ตรงต้นฉบับ; 236/237ไม่พบเฉพาะjobs/results/jobs_hold ไม่รันซ้ำ ไม่ขวางv118
- แก้NEXT_STEPSให้ใช้v118/ผลjob251แทนข้อความเก่า และอธิบายตารางcouponว่าเป็นผลฝังจริงซึ่งยังรอ ไม่ใช่meshผ่าน=พิมพ์ผ่าน; มี2ชิ้น x3รูสำหรับFloor_A/Bอยู่แล้ว
- Jooยืนยันอินเสิร์ตM3OD4L5ได้รับ10ตัว: ทดสอบครบ6รู+หุ่น4=10พอดี ไม่มีสำรอง อัปเดตFACTS/รายการซื้อ ไม่บันทึกผลใช้จริง
- ภาพFlashPrintยืนยันเฉพาะชื่อโปรไฟล์Adventurer5MProหัว0.4NormalMode; ตรวจสเปกผู้ผลิต220³ แก้คำแนะนำbrimที่เคยเหมารวมฐาน200 เก็บSTL/ZIP15ธ.ค.เดิม ทำZIPฉบับ17ธ.ค.และreceiptยืนยัน35STLbyte-identical ไม่มีCADแก้/คิว/คำสั่งพิมพ์
- อ่านGoogle Sheetsที่Jooส่ง: ตารางบันทึกรายจ่าย_หาร3 มี2แท็บ พบMASSMORE CA2026120090จ่าย729/ราคาในใบ778ตรงSHOPPING_LISTA0 เพิ่มลิงก์ในเอกสาร/รายการซื้อ ไม่เปลี่ยนยอดหรือสูตร ไม่กระทบยอดทั้งชีต
- อัปเดตnotebook/Ganttเฉพาะงานเอกสาร10.1 ไม่เพิ่มเปอร์เซ็นต์CADหรือปิดM1/บันทึกว่าพิมพ์หรือทดสอบจริงผ่าน

## 2026-12-15 — เตรียมชุดพิมพ์33+2 STLจากv118แล้ว
- Jooสั่งเตรียมไฟล์ก่อนมีผลIR/รูนำ/fitครบ จึงexportตามคำสั่งและติดสถานะรอผล ไม่ปิดM1/ไม่ถือว่าพิมพ์จริงแล้ว
- 248export33ชิ้นจากv117 ไม่รวมของซื้อ/Pan-Tiltเดิม พบmeshnon-manifold2ชิ้น: Deck_Rear2ขอบจากcapรูเก่าสูง0.01 และCover_Front1ขอบที่นอกเบ้าเสาสัมผัสผนังพอดี
- 249ทำcandidateในเอกสารชั่วคราวและตรวจmeshก่อนแก้จริง; 250shaveเฉพาะcap −0.513258mm³/เพิ่มwebนอกเบ้า +0.111318mm³ ขนาดและรูสวมD12.4คงเดิม ชิ้นอื่น381คงเดิม บันทึกv118/exportใหม่เฉพาะ2ชิ้น ใช้31ไฟล์เดิมที่ตรวจไม่เปลี่ยนต่อ
- เตรียมSTLหุ่น33ไฟล์ชิ้นละ1 +2STLcoupon มีZIPประมาณ1.3MB/HTML/CSV/manifestหน่วยmmและSHA จัดทิศ/ตรวจกรอบ200³/mesh1solidปิดครบ ทุกชิ้นต้องตรวจslicerต่อ ไม่มีG-code
- 251ยืนยันsavedv118 document_modified=false,383solids,printed33ตรงnative,ZIPCRC/hashผ่าน คิวว่างhashก่อน238คงเดิม ไม่มีCADเก่าถูกรันซ้ำ
- ปริมาตรทึบรวม1053.0469cm³ไม่ใช่น้ำหนักเส้น/เวลาจริง Floor_A/B/Deck_Rearรอผลก่อนพิมพ์เต็ม; เริ่มcouponและทดลองสวมN20ชิ้นเล็กเมื่อพร้อมพิมพ์ ดูcad/print_packages/v118_2026-12-15/README.md และcad/review/250_print_preparation_2026-12-15.md

## 2026-12-15 — HW-517ตรงของจริงในv117
- งาน246เปลี่ยนเฉพาะตัวแทนMOSFETเป็น33x16x14ตามJoo9ธ.ค. คงสายรัดในช่องเดิมตามJoo12ธ.ค. ไม่สร้างแท่นM3ใหม่
- ตรวจราง/ช่องไทร์10จุดผ่าน ไม่พบinterference>0.5mm³กับsolidรวมฝา ชิ้นอื่น382ไม่เปลี่ยน รวม383; 247ยืนยันsavedv117 document_modified=false และคิวBridgeว่าง hashงานเดิมคงเดิม
- ตำแหน่งz54สืบจากเดิมเป็นสมมติ ใต้PCB/ไทร์/สายต้องลองจริง ไม่ปิดM1 ไม่คำนวณCGใหม่ ดูcad/review/246_hw517_2026-12-15.md
- Jooสั่งเตรียมไฟล์พิมพ์แล้ว ขั้นถัดไปคือส่งออกเฉพาะชิ้นพิมพ์จากv117 โดยไม่รันงานCADเก่าหรือรวมชิ้นซื้อ/Pan-Tiltเดิม

## 2026-12-15 — แก้M3 OD4 L5ครบ4 และทำชิ้นทดลองรู (v116)
- หลังJooยืนยันขนาดและสั่งทำต่อ งาน242แทนdummyเก่า2ด้วย4ringrefs OD4 L5 สร้างcomponentชื่อชัด บันทึกv115; ชิ้นอื่น379ไม่เปลี่ยน ไม่มีชน>0.5mm³กับรูปทรงที่แทนไว้
- 243ตรวจshaftผิวจริงในCAD ระยะซ้อน5mmทั้ง4; 244เก็บdisplayที่คืนUnisolateเป็นv116 และสร้างcouponเอกสารชั่วคราว/ส่งออกSTL2,F3D,previewแล้วปิด ไม่แตะgeometryหุ่น ไม่สร้างโปรเจกต์หุ่นใหม่
- 245ตรวจsavedv116 document_modified=false,383solids/insert4,Floor_A/BและDeck_Rearคงเดิม entry/hashงานก่อน238คงเดิม คิวว่าง ไม่รันงานเก่าซ้ำ
- Coupon3.6/3.8/4.0เป็นช่วงทดลองสมมติ ทั้งแบบทะลุ5และตัน6ลึกในบล็อก8 meshwatertight/ขนาด64x18x5หรือ8/รูและก้น/volumeตรงBRepภายใน0.1% ยังไม่มีผลพิมพ์/แรงยึด รูในหุ่นØ4.0คงไว้รอเลือกจากผลจริง
- rootเอกสารชั่วคราวห้ามrenameในFusionจึงแก้เฉพาะsourceงาน244ใหม่หลังfailก่อนสร้างชิ้น ไม่มีchassisgeometryเปลี่ยน เก็บpreflightlogs; ครั้งสำเร็จส่งออกครบ
- Jooระบุใต้powerPCBประมาณ3 ขอบสองฝั่งด้าน46เหลือ2.5/2mm และแก้ความหมาย“เสร็จแล้ว”ว่าลิมิตใช้งานไม่ขวาง ไม่ใช่IR/fitผ่าน จึงM1ยังเปิด CADรวมยัง90%; Ganttวันจริง15ธ.ค.คงเดิมและเพิ่มcheckpointv116/coupon
- หลักฐานcad/review/242_confirmed_inserts_2026-12-15.md และcad/prototypes/heatset_M3_OD4_L5_2026-12-15/README.md


## 2026-12-15 — ยืนยันอินเสิร์ต M3 OD4 L5 และอ่านรูเดิม
- Joo ยืนยันลำดับขนาด: เกลียวM3 โตนอก4 ยาว5 mm แทนข้อมูลเลือกซื้อเดิม OD5 L4; ไม่ถือว่ารูนำควรเท่าOD
- งานใหม่241อ่าน v114 รวมชิ้นซ่อน: ถาดฝุ่น2 รู Ø4 ทะลุ z0–5; ล้อประคอง2 รู Ø4 z4–10; dummy ถาดยัง OD4.6 L4 ไม่มี caster insert dummy; จำนวนใช้งานจริง4ไม่ใช่8 (ครอบล้อเปลี่ยนเป็นน็อตทะลุ160แล้ว)
- before/after isModified=true (จากมุมมอง isolate เดิม), timeline963/963 และ381solidsคงเดิม ไม่มีCAD edits/save/replay; หยุดCUทันทีเมื่อ JooกดEsc ไม่มี jobแก้ geometry ถูกส่งเข้าคิว
- Jooแจ้ง power board ใต้PCBประมาณ3 ขอบสองฝั่งด้าน46เหลือ2.5/2 mm ไม่ระบุแกน; ระยะยก5ในแบบเหลือใต้บัดกรีประมาณ2 mm; IRรอ Jooทดสอบ ยังไม่มีผลใหม่
- แก้FACTS/SHOPPING/BOM/คำนวณ/แผนพิมพ์/สถานะ/สมุด; CAD dummyและรูนำยังค้างตามaudit241 GanttคงCAD90%/M1เปิดและวันทำจริง15ธ.ค.ที่มีอยู่แล้ว ไม่เพิ่มเปอร์เซ็นต์จากการอ่านอย่างเดียว


## 2026-12-15 — ถาด power board ตามขนาดจริง ไม่เจาะ PCB
- Joo เลือกช่องวางและแก้ขนาดเป็น 46 x 40 สูงรวม 14 mm รวมบัดกรี; ทำงานใหม่ 238 read-only survey, 239 ถาดรวม Deck_Rear และ 240 read-only verify cloud v114
- เอาเสา 4/สกรู 2/น็อต 2 เดิมออก เติมรูเดิม; รองริมยก 5, ช่องใน 46.6 x 40.6, 4 ช่องรัดไทร์ 2 เส้น; ใต้ PCB 3/ขอบว่าง 1.5/ความหนา PCB 1.6 เป็นสมมติ ไม่ใช่ผลวัดแยก
- พื้นรองครบ, ไม่พบเนื้อชน >0.5 mm³ ตาม solid ที่แทนไว้, ชิ้นอื่น 377 คงเดิม, Floor_A/TCRT237 คงเดิม; Deck_Rear 1 lump 95892.03188 mm³; 28 จุดตรวจผ่าน v114 document_modified=false
- 239 preflight ครั้งแรกหยุดด้วย material-delta guard ก่อน live edits/save เก็บหลักฐานแยกแล้ว; ครั้งแก้ผ่าน ไม่รีเซ็ต Bridge ไม่รันงานเก่าซ้ำ; source236/237 ยังรอคอมเดิม
- FACTS/BOM/คู่มือ22/25/คำนวณ04/สถานะ/ภาพ/สมุด/Gantt อัปเดตตามผลจริง ไม่เปลี่ยน % CAD 90 หรือปิด M1 เพราะยังมี fit, J4/J4b และความพร้อมพิมพ์
- รายละเอียด: cad/review/239_power_board_tray_2026-12-15.md


## 2026-12-15 — กู้สถานะ CAD งาน 236/237 จาก v113 โดยไม่ replay
- ไม่พบ source/results 236/237 ใน checkout, Git history/branches, GitHub และแหล่งไฟล์/ประวัติที่เข้าถึงได้; Joo ยังไม่แน่ใจว่าสำเนาอยู่ที่ไหน จึงยังไม่อ้างว่ากู้ต้นฉบับสำเร็จ
- รัน diagnostic ใหม่ CompareRecoveredVersions นอกคิว jobs อ่าน v112/v113: solid 382 → 384 เพิ่ม PCB references 2, Floor_A เปลี่ยน 125016.76566 → 125983.09931 mm³ และ faces 219 → 245; timeline มี TCRT mount/countersink LEFT/RIGHT (237)
- ศูนย์ PCB (97,115)/(153,115), แกนยาว y, z 9–10.6; เนื้อเพิ่ม 1083.53626 ลบ 117.20261 mm³; ตรวจ temporary BRep ไม่พบ overlap >0.5 mm³ ไม่มี error ทั้งสอง document ไม่ถูกแก้ และ done-state hash ไม่เปลี่ยน
- ไม่ได้ทดสอบชิ้นจริงหรือยืนยันโมดูลประกอบครบ/สกรู/ทางสาย ไม่ปิด M1; power board รูจริง + J4/J4b/การพิมพ์ยังค้าง
- เพิ่ม collector สำหรับคอมเดิม (copy + SHA256 + ZIP; ไม่รัน CAD/ไม่แก้ checkout) และทดสอบ archive hashes ด้วย fixture ที่ติดป้ายชัดเจน; ผลจริงอยู่ environment/CAD_RECOVERY_236_237_2026-12-15.md และ JSON คู่กัน

## 2026-12-15 — ตั้งค่า Windows เพื่อทำงานต่อ โดยไม่รัน CAD เก่าซ้ำ
- ติดตั้ง Python 3.12 แยก `.venv` (เอกสาร/CAD คำนวณ/backend), `venv/ocr` (PaddleOCR CPU), `venv/yolo` (PyTorch CUDA + Ultralytics); frontend ใช้ npm ci ตาม lock เดิม; เพิ่ม lock ที่ตรวจแล้ว, VS Code interpreter และ `scripts/Enter-Project.ps1`
- ผล: geometry + pip check ผ่าน; backend 26 ผ่าน/82 ข้ามเพราะไม่มีบริการทดสอบภายนอก; frontend build + 34 tests ผ่าน; Paddle CPU tensor/import ผ่าน; RTX 3060 ใช้ CUDA 12.8 และ torchvision NMS ผ่าน; ESP32 core 3.3.7 คอมไพล์ชุดไลบรารี BNO055/PCA9685/ToF ผ่าน ไม่มีการ flash
- Fusion 2707.1.23: เปิด `autoDrommate chassis v1` v112 จาก history แบบอ่านอย่างเดียว; API รายงาน isModified=false ก่อน/หลังตรวจ; ClaudeBridge โหลดจาก checkout นี้และ polling=true, pending=0 จาก 106 jobs, done-state hash เดิมและผล CAD เก่าไม่เปลี่ยน
- พบ cloud v113 ที่เซฟอยู่ก่อนแล้ว 15 ธ.ค. ~06:13 น.: `TCRT5000: mount two remote PCBs on Floor_A from v112 probe (237)` แต่ Git ไม่มี source/results 236/237 → ต้องกู้และเทียบก่อนเขียน TCRT mount ซ้ำ; ไม่ย้อนทับ v113 ไม่รัน CAD job เพิ่ม
- เพิ่ม CheckEnvironmentV1 เป็น diagnostic อ่านอย่างเดียว แยกจาก Bridge jobs; หลักฐานและข้อจำกัดอยู่ใน environment/WINDOWS_SETUP_2026-12-15.md และ fusion-readiness-2026-12-15.json
- Tesseract executable (optional ของเว็บเดิม) ติดตั้งไม่เสร็จ: winget คืน 0x800704c7 operation canceled; PaddleOCR หลักใช้งานได้ ไม่ลอง installer ซ้ำ
- ปรับ check_stale ให้ข้าม generated environments/node_modules ก่อนเดินไฟล์; ไม่มีการเพิ่มผลทดสอบฮาร์ดแวร์หรือเปลี่ยนเปอร์เซ็นต์งานพิมพ์/Gantt จากงานตั้งค่าเครื่องนี้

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
- ซุ้มล้อ Fender_L/R ต่อแผ่นปิดข้างล้อครึ่งบน (Joo เลือก ข "ปิดแค่ครึ่งล้อ" + "ยอมกว้าง"): job 157 อ่านรูปซุ้ม, job 158 save: แผ่นครึ่งวงกลม R47 หนา 1.6 ห่างยาง 0.8 เหนือแนวเพลา z 24 ต่อติดซุ้ม → ถอดได้ทั้งชิ้นด้วย heat-set/M3 เดิมของซุ้ม; หุ่นกว้าง 247.6 → 252.4; ตรวจชนไม่มี; FACTS/01/BOM/14 อัปเดต
- ปิดช่องข้างซุ้มล้อทั้งสองฝั่ง (Joo ส่งรูป): job 159 save: ผนังโค้ง R43.6–47 ต่อจากแผ่นข้างถึง x 22.3 / 227.7 (ห่างกระโปรง 0.3) ลงถึงแนวเพลา z 24 → ครอบครึ่งบนล้อเป็นอุโมงค์ ห่างยาง ≥ 9.6; ซุ้ม 23.0 cm³/ชิ้น; ตรวจชนไม่มี
- ซุ้มล้อยึดฝาด้วยรูทะลุ + M3 (Joo "เจาะทะลุเลยใช้น็อต M3"): job 160 save: อุดรู heat-set เดิม, รู Ø3.2 ทะลุแท่นซุ้ม + ผนังฝาที่ y 100 / 122 z 74 (122 เลื่อนจาก 120 ให้อยู่ในฝาหลังทั้งรู), M3x14 หัวกลมด้านนอก + น็อตในฝา; ลบ dummy heat-set 4; ตรวจชนไม่มี; BOM แก้
- ช่องกล้องหน้า: ไม่มีกล้องหน้าแล้ว (Joo) → job 161 อ่านช่อง, job 162 save: ชิ้นใหม่ Camera_Window_Cap (ปลั๊กเต็มช่องผนัง หน้าเรียบหน้ากาก + ปีกหลังผนัง + ขาวางบนแท่นกล้อง) ยึด M3x10 หัวจม 2 ตัวลงพื้นแท่น + น็อตใต้แท่น; ไม่แก้ช่องในฝา/หน้ากาก จึงถอดใส่ Brio ได้; ลบ dummy Brio หน้า; ตรวจชนไม่มี
- แก้รูยึดซุ้มล้อไม่ตรง (Joo): job 163 พบงาน 160 ไม่ได้อุดรูเดิม z 72 ในผนังฝา → รูยาว/รูเลข 8 + โพรง heat-set เหลือในแท่นซุ้ม; job 164 save: อุดรูเดิมและโพรง แล้วเจาะ Ø3.2 ที่ z 74 (y 100/122) ใหม่ ตรวจแนวแล้วโล่งตรงกันทั้ง 4 จุด
- เพิ่มรายละเอียดหน้าตา (Joo "โอเคหมด ลองดู"): job 166 อ่านแบบ, job 167 save (รอบแรกชนเพราะยังไม่เจาะฐาน Pan-Tilt → เพิ่มรู): Front_Bumper x 52–198 z 18–30 ยื่น 4 (M3x10 x2 ผ่านกระจัง), PanTilt_Shroud ครอบโครงเซอร์โว pan z 145–193 (M3x12 x2 ผ่านฐาน Pan-Tilt เดิม ต้องเจาะ 2 รู), Top_Handle บนฝาหลัง y 185–199 ช่องมือ 66 x 25 (M3x10 x2 จากใต้หลังคา), เส้นแบ่งแผงข้างฝา (ร่อง 1 x 0.8 คาด z 88 + ตั้ง y 25/195); หุ่นยาว 254; ตรวจชนไม่มี; ชื่อใหม่รอ Joo เลือก
- ชื่อหุ่น WARDEN (Joo) + ฝาแบตเลิกแม่เหล็ก ("เปลี่ยนเป็น M3 แต่ทำให้แกะง่าย"): job 168 save (รอบ 3, รอบแรกชน Floor_B/ข้อความยาวเกิน): ฝาแบตสกรูมือหมุน M3x10 x2 ที่ x 45/212 z 30 + น็อตขังในช่องบ่า (บ่าหนาขึ้นด้านใน ตัดหลบ Floor_B), อุดหลุมแม่เหล็ก, ลบ dummy; ข้อความ WARDEN จม 0.6 สูง 10 บนแผ่นปิดล้อ (จมเพราะผิวนอกคือผิวติดเตียงตอนพิมพ์); job 169 แก้ตัวอักษรกลับด้าน (กระจก); FACTS/BOM/SHOPPING/NEXT_STEPS อัปเดต; RETIRED "แม่เหล็ก Ø6"
- ย้ายช่องลมหน้า (ถูกหน้ากากบัง, Joo) ไปข้างฝาหน้า: job 170 save: อุดช่อง 5 ช่อง 3 x 40 ที่ผนังหน้า, เจาะผนังข้างซ้าย/ขวาข้างละ 5 ช่อง 3 x 18 ที่ y 46–73 z 66–84 (หลบก้อนรับน็อต เส้นแบ่งแผง ซุ้มล้อ) พื้นที่ 540 mm²; แนวผ่านช่องโล่ง
- 2026-12-01 ตรวจที่เว้นเสียบสายรอบบอร์ดชั้นบน (Joo ถาม): โมเดลยังไม่มีหัวปลั๊ก/รัศมีงอ → เจอ 5 จุดชน/เบียด (USB ESP32 ห่างผนังหน้า 2 mm, Dupont ใต้แท่นกล้องหน้า, USB-C Pi ถ้าหันหลังชนพัดลม, USB-A Pi เบียด power board, ขั้ว XL4005 ช่อง ~6 mm); พอร์ต Pi 5 วัดจาก STEP ทางการ; ทางแก้รอ Joo → 25_CONNECTOR_CLEARANCE_2026-12-01.md
- 2026-12-01 Fusion: v94 (10:30 "User Saved") ทับด้วยแบบเก่า → promote v93 เป็น v95 (Joo "แก้เลย"); job 171 รันบน v95 ยืนยันตัวเลขเอกสาร 25 (พื้นแท่นกล้อง z 79, XL4005 เหลือ 4.7/4.9)
- 2026-12-01 XL4015 x2 ยืนยัน (Joo "1.ถูก 2.จัดมา") + ตัดไฟด้วยซอฟต์แวร์เปลี่ยนเป็นโมดูล MOSFET ฝั่งบวก (Joo เลือก, XL4015 ไม่มีขา EN): แก้ FACTS, 04, 05 §2b, 10, 13, 19, 22 (สร้างใหม่จาก wiring_v1.py), docs/HARDWARE, PROJECT_STATE, SHOPPING_LIST; RETIRED เพิ่ม XL4005/MINI560 servo/EN ของ buck; job 178 รอบแรกล้ม (box อาร์กิวเมนต์ผิด, ไม่ได้ save) แก้แล้วรอรันใหม่
- 2026-12-01 ผังชั้นบน v5b ลง Fusion แล้ว (งาน 187 → v97, ไม่ชน): งาน 181/183 เจอเสาฝา (100,77)/(150,77) → XL4015 #2 ย้ายไปชั้นหลัง x 130–191 y 123–160, PCA9685 ที่เดิม, MINI560 Pi หน้าซ้าย; งาน 185 หยุดที่ตรวจพื้น (หัวจมสกรูกระจัง (100,14)) → เลื่อน #1 ไป y 16–53. ดู 25
- 2026-12-01 Joo: ไม่ทำวงจรตัดไฟซอฟต์แวร์ เหลือ E-stop อย่างเดียว (หลังพิจารณาโมดูล MOSFET ฝั่งบวก/IRF4905): แก้ FACTS, 04, 05 §2b, 10, 19 (GPIO12 ว่าง), 22 (สร้างใหม่: ตัดเส้น EN, สาย S6), docs/HARDWARE, SHOPPING, PROJECT_STATE; RETIRED เพิ่ม IRF4905/โมดูลตัดไฟ

## 2026-12-01 — XL4015 ขนาดจริง (งาน 190 → Fusion v99) + เตรียมงานล้อประคอง 196
- Action: Joo วัด XL4015 65 x 35, รู 61 x 31, สูง 16; งาน 190 ย้ายเสา (รู Ø3.6), PCA9685 +7 x, สกรูฝาปิดช่องกล้อง M3x10 → M3x8; รอบแรกหาชื่อสกรูไม่เจอ ย้อนเองไม่ save, แก้ชื่อแล้วรอบสองสำเร็จ ไม่ชน
- Joo วัดล้อประคอง: หน้าแปลน 50 x 31 หนา 1, รู Ø3.5 ห่าง 36, ถ้วย Ø27.5, สูง 20 → เขียนงาน 196 (อุดรู M4 เดิม, heat-set M3 ห่าง 36, ผิวยึด z 11 → ดิน + 20) กำลังรัน
- Files: cad/bridge/jobs/190, 196; FACTS.md; SHOPPING_LIST.md; 25
- Next: ผล 196 → FACTS/07/SHOPPING (heat-set M3 +2, M3x6 x2, ตัด M4); วาดผังชั้นบน v5c ใหม่; schematic

## 2026-12-01 — ล้อประคองขนาดจริง (งาน 196 → Fusion v100)
- Action: Joo วัดล้อประคอง 50 x 31 หนา 1, รูขอบนอก 41.5 / ขอบใน 33.5 (→ ห่าง 37.5, รู Ø4), ถ้วย Ø27.5, สูง 20; งาน 196 อุดช่องน็อต M4 เดิม (+618.5 mm3), ผิวยึด z 11 → 10, รู heat-set M3 ที่ x 106.25/143.75, ชิ้นจำลองใหม่ ไม่ชน; รอบแรกล้มที่ขั้นอุด (itemByName คืน null) ย้อนครบ แก้แล้วรอบสองสำเร็จ
- Files: cad/bridge/jobs/196; FACTS.md; 07; SHOPPING_LIST.md; tools/check_stale.py
- Next: วาดผังชั้นบน v5c ใหม่, schematic/pinout ให้ตรง v5c + E-stop อย่างเดียว, ตรวจ CG ใหม่

## 2026-12-01 — ผังชั้นบน v5c + ผังวงจรตรง v100
- Action: วาด layout/layout_upper_v5c_xl4015.png; schematic_v1 ตัด EN/Q1/R5/R6/PI_KILL, XL4005 → XL4015 #1 (6 V), MINI560 #2 → XL4015 #2 (5 V), ToF หน้า = VL53L0X; ขา ESP32 ใช้ 20 ว่าง GPIO12/13/27; 05 ชี้ผังล่าสุด
- ยังไม่ได้: วาดผังใน Fusion Electronics ใหม่ (ไฟล์ .scr อัปเดตแล้ว รันได้เมื่อจำเป็น), เส้นทางสาย 3D ยังเป็นตำแหน่ง v4

## 2026-12-01 — CG v9 (Fusion v100)
- Action: job 202 dump 364 body (อ่านอย่างเดียว); tools/cg_v9.py: 2,593 g (ทึบ 2,954), CG หลังแกน 24.7 mm, สูง 70.2, หน้าทิ่มที่ 3.46 m/s², ล้อขับ 79 %
- 04 §1: กรณีหนักสุด 2.95 kg → แรงบิดเร่ง 0.51 kg·cm/ล้อ (2.5 เท่า ✓), วิ่งคงที่ SF 2.0
- Files: FACTS, 04, 06, 20, NEXT_STEPS C3, notebook 21, proposal, check_stale

## 2026-12-01 (23:40–24:00, DESKTOP-QSI1HTA) — ชั้นบน v5e ครบในแบบ (Fusion v102–v105)
- Joo: "ตอนนี้อยู่บนdesktop เช็คงานก่อน ... ทำต่อได้โดยไม่ต้องถามซ้ำ". Fusion เครื่องนี้ 2706 เปิดไฟล์ 2707 ไม่ได้ → อัปเดตตัวเองแล้วรีสตาร์ต; v101 (เผลอ Save) ตรงกับ v100 ทั้ง 364 ชิ้น (งาน 210)
- พลาด: mark hash งานเก่าแบบ CRLF ทำให้งาน 149–170 ถูกสั่งรันซ้ำ แต่ไม่มีแบบเปิด ทุกงานล้มทันที แบบไม่เปลี่ยน (คืน log แล้ว)
- งาน 204 → v102 (ESP32 หมุน 180, Mini360 x 158.3) · งาน 209 → v103 (ถอด XL4015 ตัวที่สอง, รางสวม MINI560 เซอร์โว) · งาน 214 → v104 (power board + MOSFET แปรง) · งาน 215 ตรวจชน 374 ชิ้น + ที่เสียบสาย 18 จุด → เจอปลั๊ก USB-C Pi ชนผนังซุ้มล้อ · งาน 217 → v105 (Pi +3 x)
- schematic_v1 / pinout / 22: ไฟเซอร์โว = MINI560, XL4015 ตัวเดียว; ผัง v5e; CG v10 2,582 g
- Files: cad/bridge/jobs/204, 208–218; tools/cg_v10.py, draw_layout_v5e_upper.py; FACTS, 04, 06, 10, 20, 21, 22, 25, NEXT_STEPS, SHOPPING
- Next: export STL ชุดพิมพ์ (รอ Joo), เดินเส้นทางสาย 3D ใหม่
- 2026-12-02 งาน 219: ตรวจชน + ที่เสียบสายซ้ำบน v105 (25)

## 2026-12-02 — รวมเข้า main + ปิดงานค้างชั้นบน (Fusion v106)
- Joo "ได้ รวมแล้วก็แก้อะไรที่ยังค้างอยู่" → main = 0b760b6; งาน 220 ย้ายสกรู power board, งาน 221–226 เส้นทางสายใหม่ + ตรวจชนซ้ำ, 22 สร้างใหม่
- Next: export STL (รอผลทดสอบ IR), เช็กโมดูล MOSFET จริง

## 2026-12-01 (คืน) — ตรวจความเป็นไปได้ฟีเจอร์ใหม่ (doc 26)
- Joo: "ลองคำนวณงานทั้งหมดว่าทำได้จริงและไม่ผิดพลาด" → S-curve, ToF 3 ระดับ, หยุดรอสิ่งกีดขวาง + buzzer, ArUco, WS2812, Pi 5 load, หน้าจอมือถือ + ปุ่มไปมิเตอร์ (ไม่มีบังคับมือ, Joo 17:58)
- ผลหลัก: เกณฑ์ ToF ต้องเป็น ช้า ≤180 / หยุด ≤90 / ถอย ≤50 mm (VL53L0X ไม่มี ROI ลำแสงแตะพื้นที่ 205 mm); ToF หน้ามีจุดบอดกลางใกล้กว่า 388 mm → ใช้กล้องช่วย; มิเตอร์น้ำ 5 cm อยู่ในลำแสง ToF หน้า → ต้องยกเว้นด้วยผังสนาม; ปุ่มสั่งงานระหว่างแข่งเสี่ยงผิดกติกา "อัตโนมัติ"
- Files: 26_NEW_FEATURES_FEASIBILITY_2026-12-01.md, tools/calc_new_features.py, NEXT_STEPS, 21, plan/build_gantt.py
- Next: Joo ตัดสินเวลารอ (แนะนำ 5 s แล้วข้าม), WS2812 เอาไหม, ถามอาจารย์เรื่องป้าย ArUco + ปุ่มสั่งระหว่างแข่ง, ยืนยันตำแหน่งมิเตอร์ไฟ

## 2026-12-02 (09:20) — ลงผล 26 ในแบบ + ลำดับมิเตอร์ 1 → 6
- Joo: "ทำงานไล่สเต็ปไป 1 2 3 4 5 6" / "หมายถึงไล่มิเตอร์ไปไม่มีการข้าม"
- เส้นทาง: เลียบขอบทวนเข็มนาฬิกา (แผงขวา) รอบเดียวผ่าน W1 → W2 → W3 → มิเตอร์ไฟ 4–6 ตามลำดับ (~7.4 m, ~75 s) แล้วกวาด; รอสิ่งกีดขวางไม่ข้ามมิเตอร์
- 20 v2: S-curve, ToF ≤180/≤90/≤50 mm, OBSTACLE_WAIT, แยกมิเตอร์/แผง/ลูกบาศก์, AI ทีละโหมด, หน้าจอมือถือ + กราฟจุด, ลบเรื่อง EN buck ที่เลิกแล้ว · 19 §8 + 22 S6: buzzer GPIO27 · FACTS 4 แถวใหม่ · check_stale: 3 ค่าเก่า
- Files: 18, 19, 20, 22, 26, FACTS, PROJECT_STATE, NEXT_STEPS, SHOPPING_LIST, QUESTIONS_2026-12-02, tools/check_stale.py, 21, plan
- Next: Joo ตอบ QUESTIONS_2026-12-02; C11 buzzer ลง CAD + schematic
- 09:22 Joo "buzzer ไม่ต้อง เอาแค่สีไฟ" → เอา buzzer ออกจาก 19/20/22/FACTS/SHOPPING; รอสิ่งกีดขวาง = LED แดง-เขียวสลับ 2 Hz (19 §7); GPIO27 ว่างอีกครั้ง
- 09:23 Joo "เจอของขวางหยุดรอไปเรื่อยๆ ทำแบบโรงงาน" → OBSTACLE_WAIT รอไม่จำกัดทุก state (เลิก 5 s ข้ามแถว) — 20, FACTS, 26, QUESTIONS ข้อ 5
- 09:24 Joo "ตัวซ้ายสุดเป็น 1" (มิเตอร์ไฟ) → จอดจุดเดียวหน้าตัวกลาง Pan ซ้าย → ขวา (เงย 38–43°, Pan ±32°) แทนจอด 3 จุด; ใช้ได้ไม่ว่าแผงอยู่ผนังไหน
- 09:25 Joo: รูปสนามถ่ายจากอีกด้าน → มิเตอร์ไฟอยู่ผนังขวาล่างตามกติกา; แก้ 16 (หมุน 180°), 20, 26, QUESTIONS ข้อ 4, FACTS — ทางวิ่งทวนเข็ม 1 → 6 ใช้ได้ตามเดิม
- 09:27 Joo "ติดได้แต่ไม่ใช้ เอาไว้เป็นทางออกสุดท้าย กดผ่านเว็บให้ start" → 20 §10/§10.2, FACTS, 26, QUESTIONS ข้อ 1–2 ปิด
- 09:29 Joo "ยังไม่ต้องเขียนลง ค่อยเอาลงทีหลัง ... aruco น่ะ" → เอา ArUco ออกจาก 20/FACTS, จดไว้ NEXT_STEPS C12

## 2026-12-02 (13:00–14:10) — ทดสอบ MDD3A + encoder + PID ล้อบนโต๊ะ
- Joo "จะเทสencoder 2ตัว" / "จูนให้มอเตอร์วิ่งเท่ากัน" → tests/encoder_bench + tests/wheel_pid_bench (โฟลเดอร์ Joo ไม่แตะ firmware/)
- ผล [จริง]: MDD3A ใช้ได้; encoder 2 ตัว bad 0, ripple ≤ 1 % (จานบิ่น = ซ้าย ใช้ได้); สายสั่งงาน 17/19 สลับ → แก้; ขวากลับทิศในโปรแกรม; PID 70/120 rpm คลาด ≤ 0.2 % 2 ล้อต่าง ≤ 0.02 %
- Files: tests/*, FACTS, NEXT_STEPS (J5 ✓, J6 เหลือหมุนมือ), 21, plan/build_gantt.py (3.2, 3.3, 6.1)
- Next: หมุนมือ 10 รอบ x3 (ค่านับต่อรอบจริง); Sea ใช้ค่า FF/PI/ทิศเป็นค่าตั้งต้นใน firmware

## 2026-12-02 (19:50) — งานใหม่ของกัน + กฎ AI ถามตัวตน
- Joo "ให้กันเริ่มทำใหม่หมดเลยทำระบบใหม่ยกเว้นเว็บ" + "ให้ ai ตัวอื่นถามก่อนว่ากันคือใคร ผมโจหรือว่าซี" (Joo ขอให้เขียนใน pi/ เอง)
- pi/GUN_TASK.md ใหม่ · pi/README.md, pi/AGENTS.md ชี้ไปงานใหม่ (ลบเรื่อง GPIO17 EN ที่เลิกแล้ว) · AGENTS.md §0 + CLAUDE.md: AI ต้องถาม "คุณคือใคร: กัน, โจ หรือ ซี?" ก่อนเสมอ
- OCR เขียนใหม่หรือ PaddleOCR ต่อ: ยังไม่ตัดสิน → QUESTIONS_2026-12-02 ข้อ 6, NEXT_STEPS J14 · FACTS แถวใหม่ · 20 §1/§9 · Gantt 7.1 เปลี่ยนชื่อ · notebook 2 DEC · skill meter-ocr หมายเหตุ · check_stale +1
- Next: Joo ตอบข้อ 6

## 2026-12-02 (19:50) — แก้งานกัน: เว็บอย่างเดียว, OCR + YOLO = Joo
- Joo "ให้ผมทำโอซีอาร์เองดีกว่ากับโยโร ให้กันทำเว็บเหมือนเดิม ... ทำต่อจากที่ตัวเองเคยทำ ... หน้าเว็บเฉยๆ ดึงข้อมูลจากหุ่นไปใช้อย่างเดียว มีปุ่มสตาร์ต แล้วก็ดูว่าอยู่มิเตอร์ไหนแล้ว" (แทนรอบก่อน "ทำระบบใหม่ยกเว้นเว็บ")
- pi/GUN_TASK.md เขียนใหม่ · pi/README, pi/AGENTS, AGENTS §0 + ตารางโฟลเดอร์, CLAUDE.md · FACTS 2 แถว · 20 §1/§9/§10 · Gantt หมวด 7 (7.1/7.2/7.5 → P1 Joo, 7.3 เว็บ) + บทบาท P4 · notebook · skill meter-ocr, autodrommate-system · QUESTIONS ข้อ 6 ✓ ข้อ 7 ใหม่ · NEXT_STEPS J14 · check_stale
- Next: Joo ตอบข้อ 7 (ใครทำ link/state machine ฝั่ง Pi; เว็บยังมีภาพกล้อง/หยุด/ไปมิเตอร์ไหม; "...แล้วเชื่อ" หมายถึงอะไร)

- 19:53 Joo ตอบข้อ 7: (ก) ระบบ Pi ส่วนอื่น Joo ทำเอง ถ้าเยอะจะโยกให้ (ค) "แล้วเชื่อ" ไม่มีอะไร (ข) ให้ Claude เสนอปุ่มบนเว็บ → GUN_TASK, FACTS, AGENTS, QUESTIONS, NEXT_STEPS
- 19:54 Joo "ได้" กับเว็บที่ Claude เสนอ: Start + หยุด, มิเตอร์ไหน + 6 ค่า, รูปมิเตอร์เล็ก, สถานะ + แบต + เวลาล่าสุด; ไม่มีภาพสด/ปุ่มไปมิเตอร์ → GUN_TASK, FACTS, 20 §10, QUESTIONS 7ข, Gantt 7.3

## 2026-12-03 — สั่งของรอบแรก (Shopee MASSMORE, ETA 5 ธ.ค.)
- Joo ส่งรูปออเดอร์: VL53L1X x2 ฿245/ตัว, VL53L0X x2 ฿89/ตัว, MINI560 5V/5A x1 ฿45, โมดูล MOSFET AOD4184 (3.3–20 V / 5–36 V 15 A) x1 ฿29, XT30U-F + XT30U-M ฿18/ตัว — ยอดออเดอร์ 8 ชิ้น ฿729 (ราคาต่อชิ้นรวมได้ ฿778, ส่วนต่างน่าจะเป็นส่วนลด ยังไม่ยืนยัน)
- SHOPPING_LIST: หมวดใหม่ A0 สั่งแล้ว; ตัดแถว ToF / MINI560 / MOSFET / XT30 ออกจากที่ต้องซื้อ (ขั้ว 6.3 mm ยังต้องซื้อ); แก้น็อต ToF M2x10 → M3x10 หัวจม ให้ตรง job 152 (SHOPPING, 10, 18) + เพิ่มใน check_stale
- build_shopping_xlsx.py รองรับ A0 (✔ + ราคาจริง) → SHOPPING_LIST.xlsx ใหม่; FACTS แถวผังชั้นบน (MOSFET = AOD4184 รอวัด); NEXT_STEPS C8; PROJECT_STATE; Gantt 2.1 = 30 % (3 ธ.ค.); notebook 3 DEC
- Next: ของมา 5 ธ.ค. → วัดบอร์ด ToF / MINI560 / MOSFET เทียบราง CAD
- 10:23 Joo: XL4015 มีแล้ว → ย้ายจาก A2 ไปหมวด D มีแล้ว

## 2026-12-04 — IR มุมหน้า: เปลี่ยนเป็นโมดูล TCRT5000 4 ขา
- Joo "ใช้เป็นโมดูลไม่ง่ายกว่าหรอ" → "ได้" → (ที่มุมไม่พอวางบอร์ด) "เลือกเองเลย ที่ทำให้หุ่นทำงานได้" → เลือก: ถอดเซนเซอร์จากบอร์ด ต่อสาย 4 เส้น ~15 cm ลงช่องเดิม (job 123/141) บอร์ดวางบนพื้น A
- ขนาดบอร์ด 31–32 x 14 รู M3 [สเปก ผู้ขาย theengineerstore / abra]; ตำแหน่งรูไม่มีร้านไหนบอก → NEXT_STEPS J4b วัดเมื่อของมา
- Files: 18, 19 §4/§5 (3V3 เท่านั้น, AO → GPIO32/33, รวม 3.3 V ~240 mA), 22 T1/T1i/T2/T2i, FACTS 2 แถว, SHOPPING_LIST (+xlsx; ตัด R 220 Ω, 10 kΩ เหลือ x4), 10, PROJECT_STATE, NEXT_STEPS, 21, Gantt (1.3, 5.1, 2.1), schematic_v1.py (โมดูล M9/M10 แทน R9–R12) + svg/pdf/scr, skill hardware-validation, check_stale (RETIRED ตัวเปล่า/220 Ω)
- CAD: cad/bridge/jobs/227_probe_ir_module_spot.py (อ่านอย่างเดียว) หาที่ว่าง 44 x 16 x 16 บนพื้น A ใกล้มุม รอเครื่อง DESKTOP เปิด
- Next: ผล 227 + วัดบอร์ดจริง → งานที่ยึด (M3 หัวจมใต้พื้น + น็อตบน, รั้วกันหมุน)

## 2026-12-04 — ตรวจตะกร้า Shopee เทียบแบบ v108 (job 228)
- Action: job 228 อ่านอย่างเดียว สแกนรู/เคาเตอร์ซิงก์/ความหนาทุกแกนรู เทียบตะกร้าน็อต ฿1,393
- Files: cad/bridge/jobs/228_probe_fasteners_cart.py, results/228_*, SHOPPING_LIST.md
- ผล: M3x10 เตเปอร์ขาด ~35, น็อต M3 ขาด ~35, Pi ต้อง M2.5x8 หัวกลม 4, ฝาพัดลมต้อง M3x20 เตเปอร์ 2, heat-set รู Ø4.0 vs OD 5, N20 200 rpm ช้าเกิน (ควร 300–400), รอยต่อชั้นบน (200,136) อยู่ใต้โมดูล MOSFET
- Next: Joo ตัดสินใจเรื่องรู heat-set / รอบแปรง


## 2026-12-08 — สกรูหมด: ฝาแบต M3x12, ฝาปิดช่องกล้อง M3x7
- Joo: knurled thumb screw M3x10 หมด → "3*12"; M3x8 เตเปอร์หมด (ร้านมี M3x7/10/12)
- ตรวจจาก job 168 log + job 228 (v108): ฝาแบต y 246–250 (4) + บ่า Skirt_RL/RR รู y 238–246 (8), น็อต 241.1–243.5 → M3x12 ปลาย y 238.0 = เสมอผิวในบ่า (ไม่โผล่), M3x10 เดิมปลาย 240; หลังบ่าที่ x 212 คือทางสาย XT60 (y 233–246 เดิม) ไม่ชน; หัวจม socket M3x12 แทนได้ (รูฝา Ø3.2 ไม่มีเคาเตอร์ซิงก์ → ห้ามเตเปอร์)
- ฝาปิดช่องกล้อง (95,20)/(155,20): หัวบน z 84.4, น็อต z 76.5–79.0, XL4015 ยอด z 75 → M3x7 ปลาย z 77.4 กินน็อต 1.6 mm ✓, M3x10 ปลาย 74.4 ชน XL4015 ✗
- ถาดฝุ่น: หูมีรู Ø3.2 ไม่มีเคาเตอร์ซิงก์ → ยังใช้สกรูมือหมุน/หัวกลม M3x8 (ไม่ใช้เตเปอร์); "ฝาบน แถบต่อ M3x8" ไม่มีในแบบ v108 (job 228 ไม่เจอ)
- Files: FACTS, 10 BOM, SHOPPING_LIST (+xlsx), NEXT_STEPS J12, check_stale; dummy ใน CAD ยังชื่อ M3x10 (ยังไม่แก้ Fusion)
- 14:42 Joo: ร้านไม่มี M3x7 → ฝาปิดช่องกล้องใช้ M3x10 เตเปอร์ตัดเหลือ 8 (ปลาย z 76.4, กินน็อตเต็ม 2.4, ห่างยอด XL4015 z 75 0.6 mm); M3x6 กินน็อตแค่ 0.6 ไม่พอ

## 2026-12-09 — Gantt อัปเดต + พักงานพิมพ์ 3D
- อัปเดต PROGRESS/ACTUAL ตามหลักฐาน (2.1 70 %, 2.2 100 %, 1.1 90 %, วันที่ notebook 1–4 ธ.ค.); เพิ่ม tools/render_gantt_png.py ทำภาพ plan/gantt_preview.png
- Joo: "ตอนนี้ยัง print 3d ไม่ได้ ถ้าปริ้นได้จะแจ้ง" → PRINT_READY=None เลื่อน 1.4, 4.1–4.8, 5.3, 5.4, M2, M3 ให้เริ่มพรุ่งนี้ทุกครั้งที่ build
- Joo: PETG มาถึงตั้งแต่ 29 พ.ย. → 2.3 = 100 %; ของเหลือแค่น็อต (ซื้อหน้าร้าน) → 2.1 = 90 %, 2.4 = 100 %
- 10:26 Joo วัดโมดูล MOSFET ที่ได้มา: บอร์ด HW-517 V0.0.1 (MOSFET คู่ + ขั้วสกรู 2 ชุด) 33 x 16 สูง 14 mm, **ไม่มีรูยึด** → FACTS, SHOPPING A0, NEXT_STEPS C8, check_stale; งานต่อ: แท่นล็อก M3 แทนราง 34 x 17 x 12 (job 214)
- 10:29–10:31 Joo วัด ToF (บอร์ด VL53L0/1XV2 V265): ตัวบอร์ด 10 x 15, ระยะรู "วงใน 20 / วงนอก 22" (ยังไม่ลงกัน; จากรูปเทียบขา 2.54 ได้ศูนย์กลาง ~19.9), **รู Ø2.5 → M3 ไม่เข้า** → เปลี่ยนเป็น M2x10 เตเปอร์ + น็อต M2 x8, งาน CAD: รู M2 เป็นร่องยาว 19.5–22.5; FACTS, 18, 08, 10, SHOPPING (+ บรรทัดซื้อ M2), NEXT_STEPS J1b, check_stale (ลบ RETIRED M2x10 เก่า)
- 10:33 Joo แก้: **ลองแล้ว M3 สอดเข้ารู ToF ได้** (ค่า 2.5 คือที่วัดได้ ไม่ใช่ขนาดจริง) → ย้อนการเปลี่ยนเป็น M2 (revert), คง M3x10 + น็อต เดิม; งาน CAD เหลือแค่ทำรูเป็นร่องยาว 19.5–22.5
- 10:34 Joo วัด MINI560 ตัวใหม่: PCB 29.5 x 17.5 ไม่มีรูยึด → เข้าราง 33 x 18 (job 209) ได้, งาน CAD: ตัวกั้นปลายราง; FACTS, SHOPPING, NEXT_STEPS C8
- 10:37 Joo: โมดูล TCRT5000 ยังไม่มา → Gantt 2.4 = 80 %, NEXT_STEPS C8
- 10:40 Joo ขอ notebook เป็น Word อิงเล่มเก่า → tools/build_notebook_docx.py (pandoc + python-docx, TH Sarabun New, รูปสมาชิกจากเล่มเก่า) → notebook_docx/Engineering_Notebook_WARDEN.docx 46 หน้า; ร่าง md: แยก Week 2 / Week 3, เพิ่ม Weekly Summary 1–2, ใส่ภาพ Gantt, รูปวัด 9 DEC เป็นรูปจริงพร้อมคำบรรยาย

## 2026-12-12 — รีเช็คงานค้างหลังของมาครบ + รายการน็อตหน้าร้าน
- Joo: "ของมาส่งครบแล้วเหลือแต่น็อตที่คุยกันไว้ยังไม่ได้สั่ง"
- SHOPPING_LIST: A0 → ได้รับแล้ว; ติ๊กของ ATROBOT/ModuleMore ที่ได้รับ; ของที่ไม่ซื้อ (JST, สายไฟ, USB, 6.3 mm, dowel) ปิด; **หมวด F ใหม่ = น็อตซื้อหน้าร้าน** นับจาก job 228 + แก้ 8 ธ.ค. + job 229 (M3x10 เตเปอร์ 65/ใช้ 59, น็อต M3 80 (+10 ATROBOT)/ใช้ 74, ไนล่อน 20/16, แหวน 25/20, heat-set OD 4.2–4.6 10/4 ฯลฯ); JP M3x10 x8 ATROBOT → รอยต่อชั้นบน; M3x16 พัดลมคู่ล่างไม่มีในแบบแล้ว
- build_shopping_xlsx.py อ่านหมวด F → SHOPPING_LIST.xlsx
- 06:55 Joo: ModuleMore มี M2.5x14 x5 + ไนล่อน M3 2 แพ็กมาแล้ว (ตัดจากหมวด F); พัดลม 40x40, ตัวเก็บประจุ, ฟิวส์ ATO + กระบอก ยังไม่ได้สั่ง (ใส่ท้ายหมวด F ให้ซื้อพร้อมกัน); ยังถาม: เทปโฟม, สายรัด
- NEXT_STEPS: หัวข้อ "ตัวขวางงาน" 6 ข้อ (น็อต, TCRT5000 J4/J4b, รัน job 227+229, job CAD ร่อง ToF/MOSFET/MINI560, วัด N20 + Mini360, พร้อมพิมพ์); J1/J8 ปิด · PROJECT_STATE สถานะ 12 ธ.ค. · FACTS แถวใหม่ · check_stale: 360–400 rpm, ETA 5 ธ.ค. · Gantt 2.4 = 100 % · notebook 12 DEC · proposal draft แก้รอบแปรง
- 07:00 Joo: ไนล่อน M3 มี 19 (พอ 16); เทปโฟม/สายรัดซื้อเองทีหลัง; ให้หาร้าน LESTPRO (Shopee) → เช็กตัวเลือก/ราคา 9 สินค้า ลง SHOPPING_LIST F1 (≈ ฿266 + ค่าส่ง, ไม่ได้ใส่ตะกร้า); เจอสกรูเสาบอร์ดชนกันในเสา (Pi x8+x5, MDD3A x5, ESP32 x8 ของ job 229) → แก้เป็น Pi M2.5x6 + x4, MDD3A บน x4, ESP32 M3x6 ทั้งคู่; heat-set ร้านมีแค่โต 4/5 → แนะนำ M3x4x5 + พิมพ์ชิ้นทดลองรูก่อนแก้แบบ; ไม่มีสกรูมือหมุน → หัวจม M3x12 (ฝาแบต), หัวกลม M3x8 (ถาด); M3x8 เตเปอร์มี → ฝาช่องกล้องไม่ต้องตัด
- 07:07 Joo วัดโมดูล TCRT5000: 30.5 x 13.5 สูง 12 (รูป 2 ใบ → source/photos_2026-12-12) → FACTS, 18, NEXT_STEPS J4b, notebook, check_stale (31–32 x 14); ถามต่อ Ø รู + ตำแหน่งรู + ความสูง 12 รวมอะไร
- 07:15 ใส่ตะกร้า LESTPRO ครบ 17 รายการ ฿261 (ยังไม่สั่ง) · Joo วัด N20: ตัว 11 x 9.5 แกนกลม Ø2 (ร้านเขียน 3) → แก้ adapter/ช่อง N20 งาน CAD ถัดไป; บอร์ดเขียว 16 x 17 (น่าจะ Mini360) ไม่ลงราง 18 x 11 → FACTS, NEXT_STEPS J8, SHOPPING, 07, 24, notebook, check_stale; ถามต่อ: ยาว N20 + แกน, บอร์ด 16x17 คืออะไร สูงเท่าไร
- 07:16 Joo: N20 ยาวรวม 35, แกนยื่น 10 → ตัว+เกียร์ ~25 (ที่ยึดเดิมยาว 26 ใช้ความยาวได้; แก้แค่หน้าตัด 11 x 9.5 + รู adapter Ø2) · รอ: บอร์ด 16x17 คืออะไร + สูง
- 07:17 Joo แก้: แกน N20 เป็น D (Ø2 วัดฝั่งกลม) ไม่ใช่แกนกลม → adapter รู D2; บอร์ด 16x17 = Mini360 สูง 3.5 → แก้ราง CAD; รอ: ระยะฝั่งตัดแกน D
- 07:21 Joo: แกน D N20 ฝั่งตัด ~1.5 → รู adapter D2.2/1.7 (เผื่อ 0.2) ในงาน CAD ถัดไป; ข้อมูล N20 + Mini360 ครบ
- 07:30 ผังบัดกรี power board บนแผ่นปรุ 40x60 (ใช้เลข 1–16, จะตัด 60→50 เก็บกว้าง 40; Joo ตกลง) → wiring/power_board_layout_2026-12-12.png; ช่อง CAD ต้องแก้เป็น 50 x 40 + รู 4 มุม
- 09:14 Joo บัดกรีเสร็จ: power board (แผ่นปรุ 40x60, ตัวแบ่ง 20k+10k อนุกรม/10k, วัดได้ F5→GND 10k ✓) + สาย E-stop ผ่าน XT30 (ตัวเมียฝั่ง board) → ต่อข้อ 3 สวิตช์ KCD4
- 10:12 ใส่ตะกร้า: ชุดคีมย้ำ HSC8 + ferrule 400 ชิ้น ฿194 (MARKURA Mall) ตาม Joo; แนะนำ Joo ไม่เคลือบตะกั่วปลายสายเข้าขั้วสกรู
- 10:16 Joo บัดกรีชุดไฟเสร็จ + วัด (รูป 6): BUS+/MOT+→GND 18.1–19.7k, กลาง→GND 8.63k = ตรงกับการคำนวณเมื่อ E-stop ต่ออยู่ ✓; E-stop ผ่าน; KCD4 ต่อแล้ว → 22 as-built, FACTS (power board จริง 50x40 รอแก้ CAD), notebook, Gantt 5.2 = 50 % [สมมติ: เหลือฟิวส์ + ตั้งแรงดัน buck]
- 10:25 RC บน JOOO: 229 รันแล้วตั้งแต่ 2026-12-04 (v108, log ไม่เคย push — push แล้ว) → เหลือรัน 227 (รอ Joo เปิด Fusion); dummy ESP32 ชื่อ M3x8 แก้กลับในงานถัดไป
- 10:40 job 227 หมดเวลา (v110, ลอง 314 ตำแหน่งฝั่งซ้าย ไม่เจอ) → เขียน job 230: แผนที่ช่องว่างด้วย pointContainment ตาราง 2 mm แล้วค่อยยืนยันด้วย boolean, กรอบบอร์ดจริง 36.5 x 15.5; Fusion บน JOOO เป็น v110 (v109/v110 รอ Joo บอกว่าใครเซฟ)
- 10:50 job 230 (18 s, v110, อ่านอย่างเดียว): ที่ว่างบอร์ด TCRT ซ้าย/ขวา สมมาตร #1 ศูนย์ (71,63)/(179,63) กรอบ x 52.8–89.2 / 160.8–197.2 y 55.2–70.8 ห่าง IR 50.7 mm, ไม่ชน body/สาย; พื้นใต้จุดกลางไม่เต็มทุกจุด → ยึดที่ปลายบอร์ด; 381 body + Floor_A = 382 ตรงกับ 227
- 10:44 Joo: บอร์ด TCRT รู M3 ขอบรูห่างขอบฝั่งขา 5 mm (ศูนย์ ~6.6); v109/v110 Joo ไม่รู้ใครเซฟ → job 231 (อ่านอย่างเดียว) ดูประวัติเวอร์ชัน
- 11:00 job 231: v109 = 229 (04 ธ.ค. 14:52), v110 = เซฟ 'Updates to…' 12 ธ.ค. 17:21 ตอนเปิด Fusion (ไม่ใช่งานของเรา) → ถาม Joo ว่ากด Save ไหม
- 11:05 job 232 เขียนแล้ว: อุโมงค์ N20 → 11.4 x 9.9, Brush_Adapter รู D2.2/1.7, dummy N20 จริง, คืนชื่อ dummy ESP32 M3x6 (ต่อจาก v110 — Joo ไม่ได้กด Save, v110 = v109)
- 11:15 job 232 ผ่าน (v111 คาด; log อ่านเลขก่อนเซฟ): อุโมงค์ N20 11.4x9.9 (holder 4583.6 → 4917.6 mm3), adapter รู D2.2/1.7 (138.4 → 171.2), dummy N20 ขนาดจริง, dummy ESP32 คืน M3x6 x4, ไม่ชน; รอบแรกล้มเพราะรูเดิมเป็น D3 (เนื้อ flat 4.15 mm3) ย้อนกลับเอง
- 11:30 job 233 เขียนแล้ว: ราง Mini360 17x16 (รางหลัง y 100.4–102.4), dummy 17x16 h3.5
- 11:40 job 233 ผ่าน (v112 คาด): ราง Mini360 17x16 บน Deck_Front, dummy 17x16 h3.5, ไม่ชน · เหลือ CAD: ช่อง power board 50x40 (รอ Joo วัดรู 4 มุมหลังตัด), ร่อง/รู ToF (ระยะรู 20/22 ยังไม่ลงกัน), ที่ยึด TCRT, MOSFET/MINI560 ใช้สายรัดในช่องเดิม
- 10:55 Joo: รู **ToF** ใส่ M3 ได้มีเผื่อ (ไม่ได้วัด Ø → ใช้ Ø3.2 [สมมติ]; รอวัดขอบนอก-ขอบนอกรู) [แก้: เดิมบันทึกผิดเป็นรู TCRT]; job 233 Mini360 16x17 เซฟแล้ว (น่าจะ v112)
- 10:56 Joo: ToF ให้คำนวณระยะรูจากขอบนอกถึงขา (ไม่วัดเพิ่ม) → ใช้ 20 (สเปก + รูปเทียบขา 2.54 ~19.9) คงรู Ø3.2 เดิม ไม่ทำร่อง · เขียน job 234 ที่ยึดบอร์ด TCRT (เสา Ø7 h4 + M3x14 เตเปอร์ปลาย header, แท่นมีขอบกันหมุนปลายเซนเซอร์)
- 2026-12-12: job 234 หยุดก่อนแก้ (จุดจาก job 230 ไม่มีพื้นใต้) → เขียน job 235 (อ่านอย่างเดียว) ทำแผนที่ความสูงพื้น Floor_A + หาช่องว่าง 36.5x15.5 ที่มีพื้นเต็มใต้รูและแผ่นรอง
