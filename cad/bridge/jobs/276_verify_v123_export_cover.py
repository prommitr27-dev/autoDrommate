# Verify saved123, show-all, no handle or its fasteners; export only changed rear cover.
import hashlib
import json
from pathlib import Path
import time
import adsk.core
import adsk.fusion
app=adsk.core.Application.get()
pre=json.loads(Path(RESULT_PREFIX).with_name('273_preflight_remove_handle.json').read_text(encoding='utf-8'))
shown=json.loads(Path(RESULT_PREFIX).with_name('274_show_all_existing_parts.json').read_text(encoding='utf-8'))
applied=json.loads(Path(RESULT_PREFIX).with_name('275_apply_remove_handle.json').read_text(encoding='utf-8'))
assert applied['save_requested'] and applied['status']=='validated_save_requested_wait_for_version_verification'
doc=None
for _ in range(30):
    found=[d for d in app.documents if d.dataFile and d.dataFile.name=='autoDrommate chassis v1' and d.dataFile.versionNumber==123 and not d.isModified]
    if len(found)==1:doc=found[0];break
    adsk.doEvents();time.sleep(1)
assert doc,'Inspect save state; do not replay'
assert doc.dataFile.latestVersion.versionNumber==123
design=adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
assert design.attributes.itemByName('autoDrommate','remove_top_handle_275')
assert design.timeline.count==design.timeline.markerPosition==999
root=design.rootComponent
parts=[(o,b) for o in root.allOccurrences for b in o.bRepBodies if b.isSolid];assert len(parts)==378
def bounds(b):
    a=b.boundingBox
    return [[round(a.minPoint.x*10,6),round(a.maxPoint.x*10,6)],
            [round(-a.maxPoint.y*10,6),round(-a.minPoint.y*10,6)],
            [round(a.minPoint.z*10,6),round(a.maxPoint.z*10,6)]]
def snapshot():return {o.fullPathName+' | '+b.name:[bounds(b),round(b.volume*1000,6),b.faces.count,o.isLightBulbOn,b.isLightBulbOn] for o,b in parts}
before=snapshot();state=[doc.isModified,999,999]
found=[(o,b) for o,b in parts if b.name=='Cover_Rear'];assert len(found)==1
o,cover=found[0];key=o.fullPathName+' | Cover_Rear';removed=set(pre['removed_keys'])
assert set(before)==set(shown['source_snapshot'])-removed
assert all(before[k]==v for k,v in shown['source_snapshot'].items() if k not in removed and k!=key)
assert all(row[3:]==[True,True] for row in before.values())
assert not [o for o in root.allOccurrences if o.component.name=='Top_Handle v1']
assert cover.lumps.count==1 and abs(cover.volume*1000-pre['candidate_mm3'])<.001 and cover.faces.count==pre['candidate_faces']
assert bounds(cover)==pre['bounds_robot_mm']
PC=adsk.fusion.PointContainment
for x,y in pre['spec']['hole_xy_mm']:
    for z in (112.61,113.8,114.99):
        assert cover.pointContainment(adsk.core.Point3D.create(x/10,-y/10,z/10))==PC.PointInsidePointContainment
out=Path(REPO_CAD)/'print_packages/v123_NoHandle_2026-12-23'
assert not out.exists();(out/'_raw_fusion').mkdir(parents=True)
path=out/'_raw_fusion/Cover_Rear.stl'
opts=design.exportManager.createSTLExportOptions(cover,str(path))
opts.unitType=adsk.fusion.DistanceUnits.MillimeterDistanceUnits
opts.meshRefinement=adsk.fusion.MeshRefinementSettings.MeshRefinementHigh;opts.sendToPrintUtility=False
assert design.exportManager.execute(opts)
assert before==snapshot() and state==[doc.isModified,design.timeline.count,design.timeline.markerPosition]
done=json.loads((Path.home()/'.claudebridge_done.json').read_text(encoding='utf-8'))
old=json.loads((Path(REPO_CAD)/'bridge/results/239_bridge_guard.json').read_text(encoding='utf-8'))['unchanged_original_state']
assert all(done.get(k)==v for k,v in old.items())
pending=[p.name for p in (Path(REPO_CAD)/'bridge/jobs').glob('*.py') if done.get(p.name)!=hashlib.sha256(p.read_bytes()).hexdigest()]
assert not pending,pending
report={'status':'saved_v123_verified_cover_exported_needs_mesh_validation','saved_version':123,'latest_cloud':123,
        'document_modified':False,'solid_count':378,'timeline_count':999,'catalog_print_parts':32,
        'removed_print_part':'Top_Handle','removed_dummy_fasteners':pre['spec']['removed_dummy_names'],
        'spec':pre['spec'],'added_cover_mm3':pre['added_mm3'],'brep_volume_mm3':cover.volume*1000,
        'brep_faces':cover.faces.count,'brep_lumps':cover.lumps.count,'bounds_robot_mm':bounds(cover),
        'all_remaining_parts_shown':True,'unchanged_other_solids':377,'pending_jobs':pending,
        'old_done_state_unchanged':True,'raw_file':str(path),'raw_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
        'limitations':'Only authorized handle removal/roof patch. Other large-part analysis pending; actual switch/cable fits and M1 remain open. No slicing/printing.'}
Path(RESULT_PREFIX+'.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(out/'native_export_manifest.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(report,ensure_ascii=False))
