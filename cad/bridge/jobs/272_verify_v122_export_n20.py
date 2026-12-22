# Verify saved122; export changed holder only, without changing the source.
import hashlib
import json
from pathlib import Path
import time
import adsk.core
import adsk.fusion
app=adsk.core.Application.get()
pre=json.loads(Path(RESULT_PREFIX).with_name('270_preflight_n20_actual_mounts.json').read_text(encoding='utf-8'))
applied=json.loads(Path(RESULT_PREFIX).with_name('271_apply_n20_width_11p8.json').read_text(encoding='utf-8'))
assert applied['save_requested'] and applied['status']=='validated_save_requested_wait_for_version_verification'
doc=None
for _ in range(30):
    docs=[d for d in app.documents if d.dataFile and d.dataFile.name=='autoDrommate chassis v1' and d.dataFile.versionNumber==122 and not d.isModified]
    if len(docs)==1:doc=docs[0];break
    adsk.doEvents();time.sleep(1)
assert doc,'Save not verified; inspect current state instead of replay'
assert doc.dataFile.latestVersion.versionNumber==122
design=adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
assert design.attributes.itemByName('autoDrommate','n20_channel_width11p8_271')
assert design.timeline.count==design.timeline.markerPosition==992
parts=[(o,b) for o in design.rootComponent.allOccurrences for b in o.bRepBodies if b.isSolid]
assert len(parts)==383
def bounds(b):
    bb=b.boundingBox
    return [[round(bb.minPoint.x*10,6),round(bb.maxPoint.x*10,6)],
            [round(-bb.maxPoint.y*10,6),round(-bb.minPoint.y*10,6)],
            [round(bb.minPoint.z*10,6),round(bb.maxPoint.z*10,6)]]
def snapshot():return {o.fullPathName+' | '+b.name:[bounds(b),round(b.volume*1000,6),b.faces.count,o.isLightBulbOn,b.isLightBulbOn] for o,b in parts}
before=snapshot();state=(doc.isModified,992,992)
found=[(o,b) for o,b in parts if b.name=='Brush_Motor_Holder_N20'];assert len(found)==1
o,holder=found[0];key=o.fullPathName+' | '+holder.name
assert set(before)==set(pre['source_snapshot'])
assert all(before[k]==v for k,v in pre['source_snapshot'].items() if k!=key)
assert abs(holder.volume*1000-pre['candidate_mm3'])<.001 and holder.faces.count==pre['candidate_faces'] and holder.lumps.count==1
assert bounds(holder)==pre['bounds_robot_mm']
tbm=adsk.fusion.TemporaryBRepManager.get()
floor=next(b for _,b in parts if b.name=='Floor_A');cut=tbm.copy(holder)
assert tbm.booleanOperation(cut,tbm.copy(floor),adsk.fusion.BooleanTypes.IntersectionBooleanType) and cut.volume*1000<.001
out=Path(REPO_CAD)/'print_packages/v122_N20_width11p8_2026-12-22'
assert not out.exists();(out/'_raw_fusion').mkdir(parents=True)
path=out/'_raw_fusion/Brush_Motor_Holder_N20.stl'
opts=design.exportManager.createSTLExportOptions(holder,str(path))
opts.unitType=adsk.fusion.DistanceUnits.MillimeterDistanceUnits
opts.meshRefinement=adsk.fusion.MeshRefinementSettings.MeshRefinementHigh;opts.sendToPrintUtility=False
assert design.exportManager.execute(opts)
assert before==snapshot() and state==(doc.isModified,design.timeline.count,design.timeline.markerPosition)
done=json.loads((Path.home()/'.claudebridge_done.json').read_text(encoding='utf-8'))
baseline=json.loads((Path(REPO_CAD)/'bridge/results/239_bridge_guard.json').read_text(encoding='utf-8'))['unchanged_original_state']
assert all(done.get(k)==v for k,v in baseline.items())
pending=[p.name for p in (Path(REPO_CAD)/'bridge/jobs').glob('*.py') if done.get(p.name)!=hashlib.sha256(p.read_bytes()).hexdigest()]
assert not pending,pending
report={'status':'saved_v122_verified_changed_holder_exported_needs_final_mesh_check','saved_version':122,
        'latest_cloud':122,'document_modified':False,'solid_count':383,'timeline_count':992,
        'unrelated_solids_unchanged':382,'source_state_display_preserved':True,'spec':pre['spec'],
        'changed_part':'Brush_Motor_Holder_N20','brep_volume_mm3':holder.volume*1000,
        'brep_faces':holder.faces.count,'brep_lumps':holder.lumps.count,'bounds_robot_mm':bounds(holder),
        'raw_file':str(path),'raw_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
        'floor_a_intersection_mm3':0.,'pending_jobs':pending,'old_done_state_unchanged':True,
        'limitations':'Original tight part physically tried; new11.8-width holder not yet printed/fit tested. No Slice/G-code or M1 closure.'}
Path(RESULT_PREFIX+'.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(out/'native_export_manifest.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(report,ensure_ascii=False))
