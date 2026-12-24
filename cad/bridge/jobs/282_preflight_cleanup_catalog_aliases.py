# New282: build/export temporary cleanup candidates; do not edit/save original123.
import hashlib
import importlib.util
import itertools
import json
from pathlib import Path
import adsk.core
import adsk.fusion
app=adsk.core.Application.get();doc=app.activeDocument
assert doc and doc.dataFile and doc.dataFile.name=='autoDrommate chassis v1'
assert doc.dataFile.versionNumber==doc.dataFile.latestVersion.versionNumber==123
design=adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
assert design.timeline.count==design.timeline.markerPosition==999
pre=json.loads(Path(RESULT_PREFIX).with_name('279_inspect_retired_holes.json').read_text(encoding='utf-8'))
assert all(x['old_cylinder_present'] for x in pre['source_proven_retired_hole_candidates'])
helper_path=Path(REPO_CAD)/'bridge/helpers/retired_hole_cleanup.py'
module_spec=importlib.util.spec_from_file_location('retired_cleanup282',helper_path)
helper=importlib.util.module_from_spec(module_spec);module_spec.loader.exec_module(helper)
parts=[(o,b) for o in design.rootComponent.allOccurrences for b in o.bRepBodies if b.isSolid];assert len(parts)==378
def snapshot():return {o.fullPathName+' | '+b.name:[helper.bounds(b),round(b.volume*1000,6),b.faces.count,o.isLightBulbOn,b.isLightBulbOn] for o,b in parts}
before=snapshot();state=[doc.isModified,999,999]
assert set(before)==set(pre['source_snapshot'])
assert all(before[k][:3]==v[:3] for k,v in pre['source_snapshot'].items())
result=helper.build(app,doc,design)
assert before==snapshot() and state==[doc.isModified,design.timeline.count,design.timeline.markerPosition]
tbm=adsk.fusion.TemporaryBRepManager.get();INT=adsk.fusion.BooleanTypes.IntersectionBooleanType
def intersection(a,b):
    if not a.boundingBox.intersects(b.boundingBox):return 0.
    c=tbm.copy(a);assert tbm.booleanOperation(c,tbm.copy(b),INT);return max(0.,c.volume*1000)
catalog=json.loads((Path(REPO_CAD)/'print_packages/v123_NoHandle_2026-12-23/assembly_print_catalog.json').read_text(encoding='utf-8'))
native_map={p['part']:p['body'] for p in json.loads((Path(REPO_CAD)/'print_packages/v118_2026-12-15/fusion_export_manifest.json').read_text(encoding='utf-8'))['parts']}
current={p['part']:next(b for o,b in parts if b.name==native_map[p['part']]) for p in catalog['parts']};assert len(current)==32
updated=dict(current);updated.update(result['candidates'])
clashes=[]
for a,b in itertools.combinations(updated,2):
    if a not in result['candidates'] and b not in result['candidates']:continue
    old=intersection(current[a],current[b]);new=intersection(updated[a],updated[b])
    assert new<=old+.001,(a,b,old,new)
    if new>.001:clashes.append({'parts':[a,b],'native_mm3':new})
assert not clashes,clashes
hardware=[]
for name,candidate in result['candidates'].items():
    for o,b in parts:
        if b.name in {native_map[n] for n in current}:continue
        if not candidate.boundingBox.intersects(b.boundingBox):continue
        old=intersection(current[name],b);new=intersection(candidate,b)
        assert new<=old+.001,(name,o.fullPathName,b.name,old,new)
        if old>.001 or new>.001:hardware.append({'print_part':name,'hardware':o.fullPathName+' | '+b.name,'before_mm3':old,'candidate_mm3':new})
# Verify the fourteen explicit retired circular surfaces are gone, while
# protected-hole obstruction checks in helper passed for all five parts.
for item in pre['source_proven_retired_hole_candidates']:
    body=result['candidates'][item['part']];x,y=item['xy_mm']
    for f in body.faces:
        g=adsk.core.Cylinder.cast(f.geometry)
        if not g or abs(abs(g.axis.z)-1)>1e-8:continue
        if abs(g.origin.x*10-x)<.001 and abs(-g.origin.y*10-y)<.001 and abs(g.radius*20-item['old_d_mm'])<.001:
            raise AssertionError(('retired cylinder remains',item['part'],x,y,item['old_d_mm']))
directory=Path(REPO_CAD)/'print_candidates/ObsoleteCleanup_2026-12-23/_native_preflight_282'
assert not directory.exists();directory.mkdir(parents=True)
temporary=None;camera=app.activeViewport.camera
try:
    temporary=app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    target=adsk.fusion.Design.cast(app.activeProduct);target.designType=adsk.fusion.DesignTypes.ParametricDesignType
    c=target.rootComponent
    for name,b in result['candidates'].items():
        bf=c.features.baseFeatures.add();bf.startEdit()
        try:assert c.bRepBodies.add(tbm.copy(b),bf)
        finally:bf.finishEdit()
        assert bf.bodies.count==1
        actual=bf.bodies.item(0);assert abs(actual.volume-b.volume)<1e-6
        path=directory/(name+'_candidate_raw.stl')
        options=target.exportManager.createSTLExportOptions(actual,str(path))
        options.unitType=adsk.fusion.DistanceUnits.MillimeterDistanceUnits
        options.meshRefinement=adsk.fusion.MeshRefinementSettings.MeshRefinementHigh;options.sendToPrintUtility=False
        assert target.exportManager.execute(options)
        result['spec'][name].update(raw_file=str(path),raw_sha256=hashlib.sha256(path.read_bytes()).hexdigest())
finally:
    if temporary:temporary.close(False)
    doc.activate();app.activeViewport.camera=camera;app.activeViewport.refresh()
assert before==snapshot() and state==[doc.isModified,design.timeline.count,design.timeline.markerPosition]
report={'status':'obsolete_cleanup_candidates_exported_source123_unchanged','source_version':123,
        'source_state':state,'source_snapshot':before,'helper_sha256':hashlib.sha256(helper_path.read_bytes()).hexdigest(),
        'parts':result['spec'],'confirmed_retired_hole_count':14,'retired_xy_mm':result['retired_xy_mm'],
        'protected_holes_checked':True,'current_print_part_intersections':clashes,
        'hardware_comparison':hardware,'next':'Independent mesh validation before guarded apply/save. Do not reprint already printed parts automatically.'}
Path(RESULT_PREFIX+'.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'status':report['status'],'parts':{n:{k:v for k,v in p.items() if k in ['before_mm3','candidate_mm3','added_mm3','removed_mm3','candidate_faces','bounds_robot_mm','cap_slices']} for n,p in report['parts'].items()},
                  'hardware_comparison':hardware},ensure_ascii=False))
