# Final read-only verification: saved chassis v116 and local test coupons.
import json
import hashlib
from pathlib import Path
import adsk.core
import adsk.fusion

app=adsk.core.Application.get()
matches=[]
for candidate in app.documents:
    if candidate.dataFile and candidate.dataFile.name=='autoDrommate chassis v1' and candidate.dataFile.versionNumber==116:
        matches.append(candidate)
if len(matches)!=1:
    raise RuntimeError('Expected one open saved v116; do not operate on historical tab')
doc=matches[0]
design=adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
if design is None or doc.isModified:
    raise RuntimeError('Saved v116 must be unmodified')
root=design.rootComponent
before=(doc.isModified,design.timeline.count,design.timeline.markerPosition)
solids=[(o,b) for o in root.allOccurrences for b in o.bRepBodies if b.isSolid]
assert len(solids)==383
inserts=[b for _,b in solids if b.name.startswith('heat-set M3 OD4 L5 ')]
assert len(inserts)==4
for b in inserts:
    k=b.boundingBox
    assert abs((k.maxPoint.x-k.minPoint.x)*10-4)<.01
    assert abs((k.maxPoint.y-k.minPoint.y)*10-4)<.01
    assert abs((k.maxPoint.z-k.minPoint.z)*10-5)<.01
assert json.loads(design.attributes.itemByName('autoDrommate','heatset_M3_OD4_L5_242').value)=={'thread':'M3','outside_diameter':4,'length':5}
audit=json.loads(Path(RESULT_PREFIX).with_name('241_probe_heatset_mounts.json').read_text(encoding='utf-8'))
for h in audit['heatset_seats']:
    b=next(b for _,b in solids if b.name==h['body'])
    assert abs(b.volume*1000-h['body_volume_mm3'])<.01
deck=next(b for _,b in solids if b.name=='Deck_Rear')
assert abs(deck.volume*1000-95892.03188014516)<.1
coupon=json.loads(Path(RESULT_PREFIX).with_name('244_export_m3_insert_coupons.json').read_text(encoding='utf-8'))
assert coupon['status']=='exported' and coupon['chassis_geometry_unchanged']
out=Path(REPO_CAD)/'prototypes'/'heatset_M3_OD4_L5_2026-12-15'
files=[]
for name in coupon['files']:
    p=out/name
    assert p.exists() and p.stat().st_size>0
    files.append({'file':name,'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
baseline=json.loads(Path(RESULT_PREFIX).with_name('239_bridge_guard.json').read_text())['unchanged_original_state']
state=json.loads((Path.home()/'.claudebridge_done.json').read_text(encoding='utf-8'))
assert all(state.get(k)==v for k,v in baseline.items())
pending=[p.name for p in (Path(REPO_CAD)/'bridge/jobs').glob('*.py') if state.get(p.name)!=hashlib.sha256(p.read_bytes()).hexdigest()]
assert not pending
assert before==(doc.isModified,design.timeline.count,design.timeline.markerPosition)
report={'status':'verified','version':doc.dataFile.versionNumber,'description':doc.dataFile.description,
        'document_modified':doc.isModified,'solid_count':383,'confirmed_insert_count':4,
        'confirmed_insert_mm':{'thread':'M3','OD':4,'length':5},
        'printed_floor_geometry_unchanged':True,'deck_rear_volume_mm3':deck.volume*1000,
        'original_bridge_entries_unchanged':True,'pending_jobs':pending,'coupon_files':files,
        'physical_tests':'Not yet recorded; coupon installation/fit and IR results remain pending',
        'scope':'No geometry, visibility, save, tab activation or old job replay in this verification'}
Path(RESULT_PREFIX+'.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(report,ensure_ascii=False))
