# Read-only native v125 proof and independent audit exports; no CAD changes/save.
import hashlib
import json
from pathlib import Path
import adsk.core
import adsk.fusion
app=adsk.core.Application.get();doc=app.activeDocument
assert doc and doc.dataFile and doc.dataFile.name=='autoDrommate chassis v1'
assert doc.dataFile.versionNumber==doc.dataFile.latestVersion.versionNumber==125 and not doc.isModified
design=adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
assert design.timeline.count==design.timeline.markerPosition==1025
previous=json.loads(Path(RESULT_PREFIX).with_name('286_read_current_after_github_update.json').read_text(encoding='utf-8'))['documents'][0]
pre=json.loads(Path(RESULT_PREFIX).with_name('282_preflight_cleanup_catalog_aliases.json').read_text(encoding='utf-8'))
parts=[(o,b) for o in design.rootComponent.allOccurrences for b in o.bRepBodies if b.isSolid];assert len(parts)==378
def bounds(b):
    a=b.boundingBox
    return [[round(a.minPoint.x*10,6),round(a.maxPoint.x*10,6)],
            [round(-a.maxPoint.y*10,6),round(-a.minPoint.y*10,6)],
            [round(a.minPoint.z*10,6),round(a.maxPoint.z*10,6)]]
def snapshot():return {o.fullPathName+' | '+b.name:[bounds(b),round(b.volume*1000,6),b.faces.count,o.isLightBulbOn,b.isLightBulbOn] for o,b in parts}
before=snapshot();assert before==previous['snapshot']
changed={o.fullPathName+' | '+b.name for o,b in parts if b.name in pre['parts']}
assert len(changed)==5 and all(before[k]==v for k,v in pre['source_snapshot'].items() if k not in changed)
all_shown=all(v[3:]==[True,True] for v in before.values())
tbm=adsk.fusion.TemporaryBRepManager.get();INT=adsk.fusion.BooleanTypes.IntersectionBooleanType;UNI=adsk.fusion.BooleanTypes.UnionBooleanType
M=lambda x,y,z:adsk.core.Point3D.create(x/10,-y/10,z/10)
def intersection(a,b):
    c=tbm.copy(a);assert tbm.booleanOperation(c,tbm.copy(b),INT);return max(0.,c.volume*1000)
def primitive(p):
    axis='xyz'.index(p['axis']);a=list(p['axis_point_fusion_mm']);b=list(a);a[axis],b[axis]=p['extent_fusion_mm']
    return tbm.createCylinderOrCone(adsk.core.Point3D.create(*[v/10 for v in a]),p['radii_mm'][0]/10,
                                  adsk.core.Point3D.create(*[v/10 for v in b]),p['radii_mm'][1]/10)
def box(x0,y0,z0,x1,y1,z1):
    return tbm.createBox(adsk.core.OrientedBoundingBox3D.create(M((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),adsk.core.Vector3D.create(1,0,0),adsk.core.Vector3D.create(0,1,0),(x1-x0)/10,(y1-y0)/10,(z1-z0)/10))
def rounded_rect(p):
    x0,y0,x1,y1=p['rect_xy_mm'];z0,z1=p['z_mm'];r=p['radius_mm']
    s=box(x0+r,y0,z0,x1-r,y1,z1)
    tools=[box(x0,y0+r,z0,x1,y1-r,z1)]
    for x in (x0+r,x1-r):
        for y in (y0+r,y1-r):tools.append(tbm.createCylinderOrCone(M(x,y,z0),r/10,M(x,y,z1),r/10))
    for t in tools:assert tbm.booleanOperation(s,t,UNI)
    return s
directory=Path(REPO_CAD)/'review/v125_native_verification_2026-12-24'
assert not directory.exists();(directory/'_raw_fusion').mkdir(parents=True)
manifest=json.loads((Path(REPO_CAD)/'print_packages/v125_hole_cleanup_2026-12-23/print_manifest.json').read_text(encoding='utf-8'))
catalog={p['part']:p for p in manifest['print_files']}
report={'status':'saved_v125_verified_audit_exported','version':125,'document_modified':False,'solid_count':378,
        'timeline_count':1025,'unchanged_other_solids':373,'all_parts_shown':all_shown,'source_snapshot':before,'parts':{},
        'retired_esp32_void_indices':[64,65,66,67],'preserved_functional_surfaces':0,'wire_passes_checked':0}
for name,p in pre['parts'].items():
    body=next(b for o,b in parts if b.name==name)
    assert abs(body.volume*1000-catalog[name]['native_volume_mm3'])<.000001 and body.lumps.count==1
    tests=[]
    for i,void in enumerate(p['protected_voids']):
        if name=='Deck_Front' and i in [64,65,66,67]:continue
        v=intersection(body,primitive(void));old=p['protected_void_checks'][i]['after_material_mm3']
        assert v<=old+.001,(name,i,v,old)
        tests.append({'index':i,'material_mm3':v,'baseline_mm3':old});report['preserved_functional_surfaces']+=1
    wire=[]
    for i,data in enumerate(p['wire_passes']):
        v=intersection(body,rounded_rect(data));old=p['protected_void_checks'][len(p['protected_voids'])+i]['after_material_mm3']
        assert v<=old+.001,(name,'wire',i,v,old)
        wire.append({'index':i,'material_mm3':v,'baseline_mm3':old});report['wire_passes_checked']+=1
    for item in json.loads(Path(RESULT_PREFIX).with_name('279_inspect_retired_holes.json').read_text(encoding='utf-8'))['source_proven_retired_hole_candidates']:
        if item['part']!=name:continue
        x,y=item['xy_mm']
        for f in body.faces:
            g=adsk.core.Cylinder.cast(f.geometry)
            assert not(g and abs(abs(g.axis.z)-1)<1e-8 and abs(g.origin.x*10-x)<.001 and abs(-g.origin.y*10-y)<.001 and abs(g.radius*20-item['old_d_mm'])<.001),('retired hole remains',item)
    path=directory/'_raw_fusion'/(name+'.stl')
    options=design.exportManager.createSTLExportOptions(body,str(path));options.unitType=adsk.fusion.DistanceUnits.MillimeterDistanceUnits
    options.meshRefinement=adsk.fusion.MeshRefinementSettings.MeshRefinementHigh;options.sendToPrintUtility=False
    assert design.exportManager.execute(options)
    report['parts'][name]={'raw_file':str(path),'raw_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
        'volume_mm3':body.volume*1000,'faces':body.faces.count,'lumps':body.lumps.count,'bounds_robot_mm':bounds(body),
        'functional_void_checks':tests,'wire_checks':wire}
assert report['preserved_functional_surfaces']==176 and report['wire_passes_checked']==3
assert before==snapshot() and not doc.isModified and design.timeline.count==design.timeline.markerPosition==1025
done=json.loads((Path.home()/'.claudebridge_done.json').read_text(encoding='utf-8'))
old=json.loads((Path(REPO_CAD)/'bridge/results/239_bridge_guard.json').read_text(encoding='utf-8'))['unchanged_original_state']
assert all(done.get(k)==v for k,v in old.items())
pending=[p.name for p in (Path(REPO_CAD)/'bridge/jobs').glob('*.py') if done.get(p.name)!=hashlib.sha256(p.read_bytes()).hexdigest()];assert not pending,pending
report.update(pending_jobs=pending,old_done_state_unchanged=True,source_unchanged=True,
              limitations='Audit exports only, no new print release, edits, save or old-job replay. Actual fitting and M1 remain open.')
for path in [directory/'native_manifest.json',Path(RESULT_PREFIX+'.json')]:
    path.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({k:v for k,v in report.items() if k not in ['parts','source_snapshot']},ensure_ascii=False))
