# Verify saved v120 and export only Deck_Rear/Battery_Door. No edit or save.
import hashlib
import json
from pathlib import Path
import time
import adsk.core
import adsk.fusion
app=adsk.core.Application.get()
applied=json.loads(Path(RESULT_PREFIX).with_name('261_apply_deck_door_clearance.json').read_text(encoding='utf-8'))
pre=json.loads(Path(RESULT_PREFIX).with_name('260_preflight_preserve_current_state.json').read_text(encoding='utf-8'))
assert applied['save_requested'] and applied['status']=='validated_save_requested_wait_for_version_verification'
doc=None
for _ in range(30):
    found=[d for d in app.documents if d.dataFile and d.dataFile.name=='autoDrommate chassis v1' and d.dataFile.versionNumber==120 and not d.isModified]
    if len(found)==1:doc=found[0];break
    adsk.doEvents();time.sleep(1)
assert doc,'Saved v120 not verified: inspect current state instead of replaying'
assert doc.dataFile.latestVersion.versionNumber==120
design=adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
assert design.attributes.itemByName('autoDrommate','deck_door_clearance_261')
assert design.timeline.count==design.timeline.markerPosition==applied['timeline_after']==986
state=(doc.isModified,design.timeline.count,design.timeline.markerPosition)
parts=[(o,b) for o in design.rootComponent.allOccurrences for b in o.bRepBodies if b.isSolid]
assert len(parts)==383
before=[(o.fullPathName,b.name,b.volume,b.faces.count,o.isLightBulbOn,b.isLightBulbOn) for o,b in parts]
def find(name):
    found=[(o,b) for o,b in parts if b.name==name];assert len(found)==1,name
    o,b=found[0];assert o.transform2.isEqualTo(adsk.core.Matrix3D.create())
    return b
tbm=adsk.fusion.TemporaryBRepManager.get()
INT=adsk.fusion.BooleanTypes.IntersectionBooleanType
M=lambda x,y,z:adsk.core.Point3D.create(x/10,-y/10,z/10)
for x,y in [(210,182),(205,150)]:
    t=tbm.copy(find('Deck_Rear'))
    tool=tbm.createCylinderOrCone(M(x,y,54.001),.35,M(x,y,70),.35)
    assert tbm.booleanOperation(t,tool,INT) and t.volume*1000<.001
for name in ['Skirt_RL','Skirt_RR']:
    t=tbm.copy(find('Battery_Door'))
    assert tbm.booleanOperation(t,tbm.copy(find(name)),INT) and t.volume*1000<.001
base=Path(REPO_CAD)/'print_packages/v118_2026-12-15'
old_native=json.loads((base/'fusion_export_manifest.json').read_text(encoding='utf-8'))
old=json.loads((base/'print_manifest.json').read_text(encoding='utf-8'))
n20_dir=Path(REPO_CAD)/'print_packages/v119_N20_clearance_2026-12-21'
n20_native=json.loads((n20_dir/'native_export_manifest.json').read_text(encoding='utf-8'))
n20_print=json.loads((n20_dir/'print_manifest.json').read_text(encoding='utf-8'))['parts'][0]
changed=set(pre['repairs'])
reuse=[]
for p in old_native['parts']:
    b=find(p['body']);assert b.lumps.count==1
    if p['part'] in changed:
        assert abs(b.volume*1000-pre['repairs'][p['part']]['candidate_mm3'])<.001
    elif p['part']=='Brush_Motor_Holder_N20':
        assert abs(b.volume*1000-n20_native['brep_volume_mm3'])<.001 and b.faces.count==n20_native['brep_faces']
        assert hashlib.sha256((n20_dir/n20_print['file']).read_bytes()).hexdigest()==n20_print['sha256']
        reuse.append({'part':p['part'],'source_version':119,'file':'../v119_N20_clearance_2026-12-21/'+n20_print['file'],'sha256':n20_print['sha256']})
    else:
        assert abs(b.volume*1000-p['brep_volume_mm3'])<.01 and b.faces.count==p['faces']
        entry=next(q for q in old['parts'] if q['part']==p['part'])
        assert hashlib.sha256((base/entry['file']).read_bytes()).hexdigest()==entry['sha256']
        reuse.append({'part':p['part'],'source_version':118,'file':'../v118_2026-12-15/'+entry['file'],'sha256':entry['sha256']})
assert len(reuse)==31
out=Path(REPO_CAD)/'print_packages/v120_Deck_Door_clearance_2026-12-21'
assert not out.exists(),'Do not overwrite existing exports'
(out/'_raw_fusion').mkdir(parents=True)
exports={}
for name in sorted(changed):
    b=find(name);path=out/'_raw_fusion'/(name+'.stl')
    opt=design.exportManager.createSTLExportOptions(b,str(path))
    opt.unitType=adsk.fusion.DistanceUnits.MillimeterDistanceUnits
    opt.meshRefinement=adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
    opt.sendToPrintUtility=False
    assert design.exportManager.execute(opt)
    bb=b.boundingBox
    exports[name]={'file':str(path),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
                  'brep_volume_mm3':b.volume*1000,'brep_faces':b.faces.count,'brep_lumps':b.lumps.count,
                  'source_bounds_fusion_mm':[[bb.minPoint.x*10,bb.maxPoint.x*10],[bb.minPoint.y*10,bb.maxPoint.y*10],[bb.minPoint.z*10,bb.maxPoint.z*10]]}
assert state==(doc.isModified,design.timeline.count,design.timeline.markerPosition)
assert before==[(o.fullPathName,b.name,b.volume,b.faces.count,o.isLightBulbOn,b.isLightBulbOn) for o,b in parts]
bridge=json.loads((Path.home()/'.claudebridge_done.json').read_text(encoding='utf-8'))
baseline=json.loads((Path(REPO_CAD)/'bridge/results/239_bridge_guard.json').read_text(encoding='utf-8'))['unchanged_original_state']
assert all(bridge.get(k)==v for k,v in baseline.items())
pending=[p.name for p in (Path(REPO_CAD)/'bridge/jobs').glob('*.py') if bridge.get(p.name)!=hashlib.sha256(p.read_bytes()).hexdigest()]
assert not pending,pending
report={'status':'saved_v120_verified_two_exports_needs_mesh_validation','saved_version':120,
        'latest_cloud':doc.dataFile.latestVersion.versionNumber,'document_modified':doc.isModified,
        'solid_count':383,'timeline_count':design.timeline.count,'spec':pre['spec'],'repairs':pre['repairs'],
        'candidate_exports':exports,'unchanged_31_parts_reuse':reuse,
        'unrelated_solids_unchanged_in_apply':381,'head_access_native_D7_clear':True,
        'door_skirt_native_intersections_mm3':[0.,0.],'display_state_preserved':True,
        'old_bridge_baseline_unchanged':True,'pending_jobs':pending,
        'physical_fit':'not tested','milestone':'M1 open'}
Path(RESULT_PREFIX+'.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(out/'native_export_manifest.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({k:v for k,v in report.items() if k not in ['unchanged_31_parts_reuse','spec','repairs']},ensure_ascii=False))
