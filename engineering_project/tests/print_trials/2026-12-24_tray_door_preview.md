# ถาด/ฝาแบต — ตรวจ Preview 24 ธันวาคม 2026

สถานะ: **Slice/Previewเท่านั้น ยังไม่มีรายงานเริ่มพิมพ์หรือพิมพ์เสร็จ** ภาพที่โจส่งเป็นภาพโปรแกรม ไม่ใช่ภาพชิ้นงานจริง

![ภาพPreviewที่โจส่ง](../../evidence/tray_door_print/2026-12-24_Joo_preview.png)

Codexตรวจ UI โปรแกรมที่เปิดอยู่ชื่อ **Flash Studio** (ยังไม่ยืนยันเลขเวอร์ชัน) พบโปรไฟล์เครื่อง Flashforge Adventurer5MPro/หัว0.4/TexturedPEI และสองชิ้น `08_Debris_Tray.stl` / `16_Battery_Door_v120.stl` ชิ้นละ1

| ค่าที่อ่านได้ | ผล |
|---|---|
| Infillรายชิ้นทั้งสอง | 30% |
| PatternในGlobal | Gyroid |
| Wall loopsรายชิ้น | 4 |
| Top/Bottom layersในGlobal | 5 / 5 |
| Layer/First layerในGlobal | 0.20 / 0.20มม. |
| Layerรายชิ้น | 0.20มม. |
| Nozzle first/other layers | 240 / 240°C |
| TexturedPEI first/other layers | 75 / 75°C |
| Supportรายชิ้น | Onทั้งสอง |
| Raft layersในGlobal | 0 |
| Previewเวลาโดยประมาณ | 4ชม.48นาที (model4ชม.47นาที) |
| เส้นรวมโดยประมาณ | 19.89ม./60.74กรัม |
| เนื้อชิ้นงานโดยประมาณ | 59.48กรัม |
| Support+interfaceโดยประมาณ | 0.98+0.28=1.26กรัม |

ค่าเวลา/วัสดุมาจากPreviewของplateนี้ ไม่ใช่ผลชั่งหรือจับเวลาจริง ไม่มีการยืนยันค่าBrimหรือspeed/coolingทุกหน้าในรอบนี้ ไม่ใช่การรับรองความแข็งแรงหรือfit

ใช้เพียงการเลือกแท็บ/ชิ้นงานและอ่านMaterialsettingsแล้วปิด ไม่เปลี่ยนพารามิเตอร์ ขนาด ทิศ ตำแหน่ง จำนวน ไม่Sliceซ้ำ ไม่บันทึกprofileใหม่/3MF/G-code และไม่กดPrintplate กลับไว้หน้าPreview

N20v122โจยืนยันสวมได้แล้วตามบันทึกแยก Floor_A/RubyJ4และfitฝาครอบยังค้าง M1เปิด
