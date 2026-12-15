# Read-only final verification after job246; no CAD/visibility edits or save.
import json
import hashlib
from pathlib import Path
import adsk.core
import adsk.fusion

app=adsk.core.Application.get()
found=[]
for d in app.documents:
    if d.dataFile and d.dataFile.name=='autoDrommate chassis v1' and d.dataFile.versionNumber>=117:
        design=adsk.fusion.Design.cast(d.products.itemByProductType('DesignProductType'))
        if design and design.attributes.itemByName('autoDrommate','hw517_real_33_16_14_246'):
            found.append((d,design))
if len(found)!=1:
    raise RuntimeError('Expected one saved chassis after job246')
doc,design=found[0]
if doc.isModified:
    raise RuntimeError('Finish pending edits/save before handoff verification')
before=(doc.isModified,design.timeline.count,design.timeline.markerPosition)
root=design.rootComponent
solids=[(o,b) for o in root.allOccurrences for b in o.bRepBodies if b.isSolid]
assert len(solids)==383
new=[b for _,b in solids if b.name.startswith('Brush MOSFET HW-517 33x16x14 ')]
assert len(new)==1
b=new[0]
k=b.boundingBox
bounds=[[round(k.minPoint.x*10,5),round(k.maxPoint.x*10,5)],
        [round(-k.maxPoint.y*10,5),round(-k.minPoint.y*10,5)],
        [round(k.minPoint.z*10,5),round(k.maxPoint.z*10,5)]]
assert bounds==[[184.7,200.7],[126.7,159.7],[54.0,68.0]]
assert abs(b.volume*1000-7392)<.01
assert not [b for _,b in solids if b.name.startswith('Brush MOSFET module 34x17x12 ')]
inserts=[b for _,b in solids if b.name.startswith('heat-set M3 OD4 L5 ')]
assert len(inserts)==4
audit=json.loads(Path(RESULT_PREFIX).with_name('241_probe_heatset_mounts.json').read_text(encoding='utf-8'))
for h in audit['heatset_seats']:
    body=next(b for _,b in solids if b.name==h['body'])
    assert abs(body.volume*1000-h['body_volume_mm3'])<.01
deck=next(b for _,b in solids if b.name=='Deck_Rear')
assert abs(deck.volume*1000-95892.03188014516)<.1
r=json.loads(Path(RESULT_PREFIX).with_name('246_hw517_real_envelope.json').read_text())
assert r['status']=='validated_save_requested' and not r['actual_clashes'] and r['unrelated_geometry_unchanged']
baseline=json.loads(Path(RESULT_PREFIX).with_name('239_bridge_guard.json').read_text())['unchanged_original_state']
state=json.loads((Path.home()/'.claudebridge_done.json').read_text(encoding='utf-8'))
assert all(state.get(n)==h for n,h in baseline.items())
pending=[p.name for p in (Path(REPO_CAD)/'bridge/jobs').glob('*.py') if state.get(p.name)!=hashlib.sha256(p.read_bytes()).hexdigest()]
assert not pending
assert before==(doc.isModified,design.timeline.count,design.timeline.markerPosition)
report={'status':'verified','version':doc.dataFile.versionNumber,'description':doc.dataFile.description,
        'document_modified':doc.isModified,'solid_count':383,'module_bounds_mm':bounds,'module_volume_mm3':b.volume*1000,
        'confirmed_insert_count':4,'printed_floor_geometry_unchanged':True,'deck_rear_volume_mm3':deck.volume*1000,
        'original_bridge_entries_unchanged':True,'pending_jobs':pending,
        'remaining':['Physical insert coupon/pilot-hole selection','Power-board tie/lead fit',
                     'HW-517 underside/tie/lead fit at assumed z54','TCRT AO/height tests and populated module/screw/lead fit',
                     'Recover original source/logs 236/237 from old machine/copy','Joo print readiness'],
        'scope':'Read only; no edits, visibility changes, tab activation, save or old job replay'}
Path(RESULT_PREFIX+'.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(report,ensure_ascii=False))
