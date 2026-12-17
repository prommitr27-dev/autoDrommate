"""Validate/orient job248 exports; create an inspectable STL package, no CAD edits."""
import argparse
import csv
import hashlib
import html
import json
import math
from pathlib import Path
import shutil
import zipfile
import numpy as np
import trimesh

ROOT=Path(__file__).resolve().parents[2]
parser=argparse.ArgumentParser()
parser.add_argument('--package',default='v118_2026-12-15')
args=parser.parse_args()
OUT=(ROOT/'cad/print_packages'/args.package).resolve()
assert OUT.is_relative_to((ROOT/'cad/print_packages').resolve())
SOURCE=json.loads((OUT/'fusion_export_manifest.json').read_text(encoding='utf-8'))
assert SOURCE['status']=='exported' and SOURCE['export_count']==33
VERSION=SOURCE['source_version']
STRUCT={'Floor_A','Floor_B','Deck_Front','Deck_Rear','Brush_Head_Holder','Brush_Motor_Holder_N20','Brush_Adapter','Debris_Tray','Brush_Guard','Cover_Post_L','Cover_Post_R'}
TRIM={'Face_Plate','Front_Grille','Fender_L','Fender_R','Wheel_Liner_L','Wheel_Liner_R','Fan_Cover'}
ACCENT={'Eye_L','Eye_R','Stripe_L','Stripe_R'}
HOLD={
 'Floor_A':'รอเลือกขนาดรูอินเสิร์ตและผล IR/ที่ยึดโมดูลครบก่อนพิมพ์แผ่นใหญ่',
 'Floor_B':'รอเลือกขนาดรูอินเสิร์ตล้อประคองจากชิ้นทดลอง',
 'Deck_Rear':'รอตรวจวาง power board/HW-517 ใต้บอร์ด แนวไทร์และทางสายจริง',
}
FIXED={
 **{p:(0,[0,0,1],'ใต้แผ่นลง ตามแผน14') for p in ['Floor_A','Floor_B','Deck_Front','Deck_Rear','Cover_Post_L','Cover_Post_R']},
 **{p:(180,[1,0,0],'คว่ำหลังคาลง ตามแผน14') for p in ['Cover_Front','Cover_Rear','PanTilt_Shroud']},
 **{p:(-90,[1,0,0],'หน้าด้านหน้าหุ่นลง ตามแผน14') for p in ['Face_Plate','Front_Grille','Camera_Window_Cap','Front_Bumper']},
 **{p:(90,[1,0,0],'หน้าด้านหลังหุ่น/ด้านข้างมือจับลง ตามแผน14') for p in ['Fan_Cover','Battery_Door','Top_Handle']},
 **{p:(-90,[0,1,0],'ด้านซ้ายหุ่นลง ตามแผน14') for p in ['Fender_L','Wheel_Liner_L']},
 **{p:(90,[0,1,0],'ด้านขวาหุ่นลง ตามแผน14') for p in ['Fender_R','Wheel_Liner_R']},
 'Debris_Tray':(-90,[0,1,0],'ตะแคงแกน X ตั้ง ตามแผน14; ตรวจ support/brim ใต้หูถาดใน slicer'),
 'Brush_Adapter':(-90,[0,1,0],'แกนรู D ตาม X ตั้งขึ้น; พิมพ์ทดลองสวมแกนก่อน'),
}

def load(path):
    mesh=trimesh.load_mesh(path,process=True)
    if not isinstance(mesh,trimesh.Trimesh) or not mesh.is_watertight or mesh.body_count!=1 or not mesh.is_volume:
        raise ValueError('Mesh must be one watertight positive solid: '+str(path))
    return mesh

def on_bed(mesh,matrix):
    m=mesh.copy();m.apply_transform(matrix)
    translation=-m.bounds[0]
    m.apply_translation(translation)
    transform=matrix.copy();transform[:3,3]+=translation
    return m,transform

def bed_area(mesh):
    mask=(mesh.triangles[:,:,2].max(axis=1)<.03)&(mesh.face_normals[:,2]<-.95)
    return float(mesh.area_faces[mask].sum())

rows=[]
(OUT/'STL').mkdir(exist_ok=True)
for item in SOURCE['parts']:
    p=item['part'];raw=OUT/item['raw_file']
    assert hashlib.sha256(raw.read_bytes()).hexdigest()==item['sha256']
    m=load(raw)
    assert item['brep_lumps']==1
    expected=np.diff(np.asarray(item['source_bounds_fusion_mm']),axis=1).flatten()
    assert np.allclose(m.extents,expected,atol=.05),(p,m.extents,expected)
    assert abs(m.volume-item['brep_volume_mm3'])<max(1,.0025*item['brep_volume_mm3']),(p,m.volume,item['brep_volume_mm3'])
    automatic=p not in FIXED
    if not automatic:
        angle,axis,note=FIXED[p]
        oriented,matrix=on_bed(m,trimesh.transformations.rotation_matrix(math.radians(angle),axis))
    else:
        candidates=[];seen=set()
        for face in item['largest_planar_faces']:
            n=np.asarray(face['outward_normal'],dtype=float)
            key=tuple(np.round(n,3))
            if key in seen:continue
            seen.add(key)
            rotation=trimesh.geometry.align_vectors(n,[0,0,-1])
            candidate,transform=on_bed(m,rotation)
            fits=bool(np.all(candidate.extents<=200.05))
            candidates.append(((fits,bed_area(candidate),-candidate.extents[2]),candidate,transform))
        if not candidates:raise ValueError('No planar bed candidate '+p)
        _,oriented,matrix=max(candidates,key=lambda c:c[0])
        note='จัดจากผิวระนาบที่สัมผัสเตียงมากสุด; ต้องตรวจทิศรูและ support ใน slicer'
    assert np.all(oriented.extents<=200.05),(p,'exceeds 200 mm',oriented.extents)
    filename=f"STL/{item['index']:02d}_{p}.stl"
    (OUT/filename).write_bytes(oriented.export(file_type='stl'))
    reloaded=load(OUT/filename)
    assert np.allclose(reloaded.extents,oriented.extents,atol=.001)
    assert abs(reloaded.volume-m.volume)<max(.1,.0001*m.volume)
    full_bed=p in {'Floor_A','Floor_B','Deck_Front','Deck_Rear'}
    status='รอผลก่อนพิมพ์เต็ม' if p in HOLD else ('พิมพ์ทดลองสวม' if p in {'Brush_Adapter','Brush_Motor_Holder_N20'} else 'ตรวจใน slicer ก่อนพิมพ์')
    group='โครงสร้าง' if p in STRUCT else ('ตกแต่ง' if p in TRIM else ('สีเน้น' if p in ACCENT else 'เปลือก'))
    walls,infill=(4,40) if group=='โครงสร้าง' else ((2,10) if group=='ตกแต่ง' else ((3,100) if group=='สีเน้น' else (3,20)))
    order=1 if p=='Floor_A' else (2 if p in {'Floor_B','Deck_Front','Deck_Rear'} else (3 if p.startswith('Brush_') or p=='Debris_Tray' else (4 if p.startswith('Skirt_') or p=='Battery_Door' else (7 if group=='สีเน้น' else 5))))
    down=(reloaded.face_normals[:,2]<-.75)&(reloaded.triangles[:,:,2].max(axis=1)>.1)
    row={
      'index':item['index'],'part':p,'quantity':1,'file':filename,'source_version':VERSION,
      'status':status,'gate':HOLD.get(p,'ต้องตรวจผิวชั้นแรก/รู/การพาดสะพาน/support ใน slicer'),
      'size_mm':np.round(reloaded.extents,3).tolist(),'solid_volume_cm3':round(item['brep_volume_mm3']/1000,4),
      'group':group,'material':'PETG','nozzle_mm_assumption':.4,'layer_mm_assumption':.2,'walls_assumption':walls,'infill_percent_assumption':infill,
      'orientation':note,'automatic_orientation_requires_review':automatic,'transform_from_fusion':matrix.tolist(),
      'bed_contact_area_mm2':round(bed_area(reloaded),2),'potential_downward_surface_mm2':round(float(reloaded.area_faces[down].sum()),2),
      'supports':'ตรวจใน slicer (ไม่ได้สร้าง support/G-code)','brim':'ฐาน200: ไม่มีขอบเผื่อ brim/skirt; โปรไฟล์5MProฐาน220: ตรวจ usable bed/ทาง brim/skirt ใน preview ห้ามย่อสเกล' if full_bed else 'ตรวจการยึดเตียงใน slicer; ชิ้นสูง/หน้าสัมผัสน้อยอาจต้อง brim',
      'print_stage':order,'optional':p=='PanTilt_Shroud','watertight':True,'mesh_solids':1,
      'sha256':hashlib.sha256((OUT/filename).read_bytes()).hexdigest(),'bytes':(OUT/filename).stat().st_size,
    }
    rows.append(row)

coupon_src=ROOT/'cad/prototypes/heatset_M3_OD4_L5_2026-12-15'
tests=OUT/'TEST_COUPONS';tests.mkdir(exist_ok=True)
for name in ['M3_OD4_L5_THROUGH_5mm.stl','M3_OD4_L5_BLIND_6mm.stl','M3_OD4_L5_test_coupons.f3d','README.md','mesh_validation.json','coupon_preview.png']:
    shutil.copy2(coupon_src/name,tests/name)
manifest={'package':f'autoDrommate v{VERSION} print preparation 2026-12-15','status':'prepared_for_slicer_review_not_hardware_release',
          'robot_stl_count':33,'test_stl_count':2,'all_robot_stl_one_watertight_solid':True,'all_fit_200mm_by_checked_orientation':True,
          'units':'mm','source':f'saved Fusion v{VERSION}; exports job248/250, contact topology repairs preflight249/apply250; no geometry edits during export',
          'total_solid_volume_cm3':round(sum(r['solid_volume_cm3'] for r in rows),4),'parts':rows,
          'physical_tests_not_recorded':['PETG insert pilot choice','IR AO/height/populated-module/screws/leads','Power board/HW-517 underside/tie/lead fit']}
(OUT/'print_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
with (OUT/'PRINT_LIST.csv').open('w',encoding='utf-8-sig',newline='') as f:
    fields=['index','part','quantity','file','size_mm','status','gate','print_stage','group','walls_assumption','infill_percent_assumption','orientation','brim']
    w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
    for r in rows:w.writerow({k:r[k] for k in fields})

intro='''# autoDrommate v117 — ชุดเตรียมพิมพ์ 2026-12-15

STL หุ่น **33ไฟล์ ชิ้นละ1** + ชิ้นทดสอบอินเสิร์ต **2ไฟล์** หน่วย **mm** จากCADล่าสุดv117 ตรวจmeshทุกชิ้นแล้วว่าเป็นsolidปิด1ก้อน ขนาดตรงCAD/ใส่ฐาน200x200x200ตามทิศที่จัดไว้ และไม่รวมของซื้อหรือชุดPan-Tiltเดิม

นี่เป็นชุด **พร้อมนำเข้า slicer เพื่อตรวจและตั้งค่าพิมพ์** ยังไม่ใช่G-codeหรือผลทดสอบประกอบจริง CADv118แก้ขอบสัมผัสกันเฉพาะDeck_Rear/Cover_Frontให้meshปิด โดยคงขนาดและรูประกอบเดิม ไม่รันงานCADเก่าซ้ำ ไฟล์อยู่ที่ STL/ และ TEST_COUPONS/ เปิด START_HERE.html ดูรายการ หรือ PRINT_LIST.csv ในExcel

## เริ่มจากชิ้นเล็ก
1. TEST_COUPONS/: รู3.6/3.8/4.0เป็นช่วงทดลองสมมติ สำหรับอินเสิร์ต M3 OD4 L5 ยังไม่เลือกรูจริง
2. Brush_Adapter / Brush_Motor_Holder_N20: ทดลองสวมแกนD2/ตัวมอเตอร์จริงก่อนประกอบ
3. Floor_A รอผลรูอินเสิร์ตและIR, Floor_Bรอรูอินเสิร์ต, Deck_Rearรอวางบอร์ด/แนวไทร์/สายจริงก่อนพิมพ์แผ่นใหญ่ ไฟล์ที่เตรียมคงรูCADปัจจุบัน ถ้าผลทดลองทำให้แก้แบบต้องexportชิ้นนั้นใหม่
4. หลังผ่านจุดค้าง: Floor_A → Floor_B/Decks → ชิ้นแปรง/ถาด → กระโปรง/ฝาแบต → ฝา/Cover_Post/ชิ้นตกแต่ง ตามแผน14

## ตั้งค่าใน slicer
- PETG, หัว0.4 ชั้น0.2 [สมมติจากแผน14]; โครงสร้าง4ผนัง/40%gyroid เปลือก3/20% ตกแต่ง2/10% สีเน้น100% ต้องใช้โปรไฟล์เครื่องจริง
- Floor_A/B และ Deck_Front/Rear กว้าง200mmในกรอบออกแบบ: ฐาน200: ไม่มีขอบเผื่อ brim/skirt; โปรไฟล์5MProฐาน220: ตรวจ usable bed/ทาง brim/skirt ใน preview ห้ามย่อสเกล
- ไฟล์จัดทิศตามแผนเดิมหรือระนาบสัมผัสเตียงที่ตรวจจากCADแล้ว; รายการที่จัดอัตโนมัติระบุไว้ในmanifest ต้องดูชั้นแรก รูสำคัญ และsupportก่อนพิมพ์ โดยเฉพาะถาดฝุ่นที่ตะแคงแกนXตั้ง/หูถาด และส่วนคว่ำฝา
- ตรวจหน่วยmm/สเกล100%และขนาดในตารางก่อนslice ใช้previewทุกชั้นเพื่อดูรูตัน/ทางสกรู/การพาดสะพาน เวลาและน้ำหนักเส้นต้องอ่านจากslicer ไม่ได้คำนวณเป็นผลจริงในชุดนี้

## รายการไฟล์
| # | ชิ้น | จำนวน | ขนาดวางบนเตียง X×Y×Z mm | สถานะ |
|---|---|---|---|---|
'''
table='\n'.join(f"| {r['index']} | [{r['part']}]({r['file']}) | 1 | {' × '.join(f'{v:g}' for v in r['size_mm'])} | {r['status']} |" for r in rows)
(OUT/'README.md').write_text(intro.replace('v117',f'v{VERSION}')+table+'\n\nจำนวน33มาจากinventoryจริงล่าสุด รวมCover_Post_L/R และชิ้นเสริมที่เพิ่มหลังตารางเดิม27ชิ้น ไฟล์manifestมีSHA256และทิศที่แปลงเพื่อสอบกลับ ไม่ใช้STLเก่างาน103/107แทนชุดนี้\n',encoding='utf-8')
trs=''.join('<tr>'+''.join('<td>'+html.escape(str(v))+'</td>' for v in [r['index'],r['part'],1,' × '.join(f'{v:g}' for v in r['size_mm']),r['status'],r['gate']])+'</tr>' for r in rows)
page='''<!doctype html><html lang="th"><meta charset="utf-8"><title>autoDrommate v117 — เตรียมพิมพ์</title><style>body{font:15px Tahoma,sans-serif;margin:30px;color:#222;line-height:1.6}table{border-collapse:collapse;width:100%;font-size:12px}td,th{border:1px solid #bbb;padding:6px;text-align:left}th{background:#e9f1f7}h1{font-size:24px}strong{color:#8b351b}@media print{body{margin:12mm}tr{break-inside:avoid}thead{display:table-header-group}}</style><h1>autoDrommate v117 — ชุดเตรียมพิมพ์</h1><p>33 STL ชิ้นละ 1 + ชิ้นทดสอบอินเสิร์ต 2 STL · หน่วย mm · ตรวจ mesh/ขนาดแล้ว · ยังต้องตรวจใน slicer</p><p><strong>เริ่มที่ TEST_COUPONS และชิ้นแปรงทดลองสวมก่อน รอผลรูนำ/IR/fit ก่อนพิมพ์ Floor_A, Floor_B, Deck_Rear เต็มชิ้น</strong></p><p>เปิดไฟล์ใน STL/ ด้วย slicer ที่ใช้กับเครื่องจริง: PETG หัว0.4 ชั้น0.2 เป็นค่าตั้งต้นสมมติ สเกล100% รู/support/ชั้นแรกต้องตรวจทุกชิ้น Floor_A/B และ Deck_Front/Rear กว้าง200mmในกรอบออกแบบ ฐาน200: ไม่มีขอบเผื่อ brim/skirt; โปรไฟล์5MProฐาน220: ตรวจ usable bed/ทาง brim/skirt ใน preview ห้ามย่อสเกล</p><p>อ่าน README.md / PRINT_LIST.csv / print_manifest.json สำหรับทิศวาง การตั้งค่าและผลตรวจ ชุดนี้ไม่มี G-code และไม่รวมของซื้อ/Pan-Tiltเดิม</p><table><thead><tr><th>#</th><th>ชิ้น</th><th>จำนวน</th><th>X × Y × Z mm</th><th>สถานะ</th><th>ตรวจต่อ</th></tr></thead><tbody>'''+trs+'</tbody></table></html>'
(OUT/'START_HERE.html').write_text(page.replace('v117',f'v{VERSION}'),encoding='utf-8')
(OUT/'.gitignore').write_text(f'_raw_fusion/\n!autoDrommate_v{VERSION}_PRINT_PREP_2026-12-15.zip\n',encoding='utf-8')
archive=OUT/f'autoDrommate_v{VERSION}_PRINT_PREP_2026-12-15.zip'
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for p in sorted(OUT.rglob('*')):
        rel=p.relative_to(OUT)
        if not p.is_file() or p==archive or rel.parts[0]=='_raw_fusion' or p.name=='.gitignore':continue
        z.write(p,rel.as_posix())
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    assert len([n for n in z.namelist() if n.startswith('STL/') and n.endswith('.stl')])==33
    assert len([n for n in z.namelist() if n.startswith('TEST_COUPONS/') and n.endswith('.stl')])==2
print(json.dumps({'status':'prepared','robot_stl':33,'coupon_stl':2,'solid_volume_cm3':manifest['total_solid_volume_cm3'],
                  'zip_bytes':archive.stat().st_size,'zip':str(archive)},ensure_ascii=False))
