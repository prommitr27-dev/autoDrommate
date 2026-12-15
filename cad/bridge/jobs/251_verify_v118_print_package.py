# Final read-only v118/native-part/package integrity verification.
import hashlib
import json
import zipfile
from pathlib import Path
import adsk.core
import adsk.fusion

app=adsk.core.Application.get()
docs=[d for d in app.documents if d.dataFile and d.dataFile.name=='autoDrommate chassis v1' and d.dataFile.versionNumber==118]
assert len(docs)==1
doc=docs[0];design=adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
assert design and not doc.isModified and design.attributes.itemByName('autoDrommate','print_contact_topology_250')
before=(doc.isModified,design.timeline.count,design.timeline.markerPosition)
solids=[(o,b) for o in design.rootComponent.allOccurrences for b in o.bRepBodies if b.isSolid]
assert len(solids)==383
out=Path(REPO_CAD)/'print_packages/v118_2026-12-15'
native=json.loads((out/'fusion_export_manifest.json').read_text(encoding='utf-8'))
manifest=json.loads((out/'print_manifest.json').read_text(encoding='utf-8'))
assert native['source_version']==118 and len(native['parts'])==33
assert manifest['robot_stl_count']==33 and manifest['test_stl_count']==2
for item in native['parts']:
    bodies=[b for _,b in solids if b.name==item['body']]
    assert len(bodies)==1
    b=bodies[0];assert abs(b.volume*1000-item['brep_volume_mm3'])<.01 and b.faces.count==item['faces']
    assert b.lumps.count==1
for item in manifest['parts']:
    assert item['source_version']==118 and item['watertight'] and item['mesh_solids']==1 and max(item['size_mm'])<=200.05
    p=out/item['file'];assert hashlib.sha256(p.read_bytes()).hexdigest()==item['sha256']
# Socket fit surfaces retain the original nominal ID12.4.
cover=next(b for _,b in solids if b.name=='Cover_Front')
bore=[]
for f in cover.faces:
    c=adsk.core.Cylinder.cast(f.geometry)
    if c and abs(c.axis.z)>.9999 and abs(c.origin.x*10-175)<.01 and abs(-c.origin.y*10-114)<.01 and abs(c.radius*20-12.4)<.01:
        bore.append(c.radius*20)
assert bore
archive=out/'autoDrommate_v118_PRINT_PREP_2026-12-15.zip'
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    assert len([n for n in z.namelist() if n.startswith('STL/') and n.endswith('.stl')])==33
    assert len([n for n in z.namelist() if n.startswith('TEST_COUPONS/') and n.endswith('.stl')])==2
    for item in manifest['parts']:assert hashlib.sha256(z.read(item['file'])).hexdigest()==item['sha256']
baseline=json.loads(Path(RESULT_PREFIX).with_name('239_bridge_guard.json').read_text())['unchanged_original_state']
state=json.loads((Path.home()/'.claudebridge_done.json').read_text(encoding='utf-8'))
assert all(state.get(k)==v for k,v in baseline.items())
pending=[p.name for p in (Path(REPO_CAD)/'bridge/jobs').glob('*.py') if state.get(p.name)!=hashlib.sha256(p.read_bytes()).hexdigest()]
assert not pending and before==(doc.isModified,design.timeline.count,design.timeline.markerPosition)
report={'status':'verified','version':118,'document_modified':doc.isModified,'solid_count':383,
        'robot_print_parts':33,'test_stl_files':2,'all_native_print_parts_match_manifest':True,
        'archive_crc_and_stl_hashes_valid':True,'archive_bytes':archive.stat().st_size,'archive_sha256':hashlib.sha256(archive.read_bytes()).hexdigest(),
        'socket_ID_preserved_mm':12.4,'solid_print_volume_cm3':manifest['total_solid_volume_cm3'],
        'original_bridge_entries_unchanged':True,'pending_jobs':pending,
        'release_status':'Prepared for slicer review; pilot/IR/fit tests still pending; no G-code or final hardware release',
        'scope':'No CAD edits, visibility/tab changes, save or old job replay'}
Path(RESULT_PREFIX+'.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(report,ensure_ascii=False))
