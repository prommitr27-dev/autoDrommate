# Verify saved native revision and protected voids; export only five changed parts.
import hashlib
import json
from pathlib import Path
import adsk.core
import adsk.fusion
app=adsk.core.Application.get();doc=app.activeDocument
assert doc and doc.dataFile and doc.dataFile.name=='autoDrommate chassis v1'
assert doc.dataFile.versionNumber==doc.dataFile.latestVersion.versionNumber==124 and not doc.isModified
design=adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
assert design.timeline.count==design.timeline.markerPosition==1017
assert design.attributes.itemByName('autoDrommate','retired_hole_cleanup_283')
pre=json.loads(Path(RESULT_PREFIX).with_name('282_preflight_cleanup_catalog_aliases.json').read_text(encoding='utf-8'))
applied=json.loads(Path(RESULT_PREFIX).with_name('283_apply_obsolete_cleanup.json').read_text(encoding='utf-8'))
assert applied['save_requested']
parts=[(o,b) for o in design.rootComponent.allOccurrences for b in o.bRepBodies if b.isSolid]
assert len(parts)==378
def bounds(b):
    a=b.boundingBox
    return [[round(a.minPoint.x*10,6),round(a.maxPoint.x*10,6)],
            [round(-a.maxPoint.y*10,6),round(-a.minPoint.y*10,6)],
            [round(a.minPoint.z*10,6),round(a.maxPoint.z*10,6)]]
def snapshot():return {o.fullPathName+' | '+b.name:[bounds(b),round(b.volume*1000,6),b.faces.count,o.isLightBulbOn,b.isLightBulbOn] for o,b in parts}
before=snapshot();assert set(before)==set(pre['source_snapshot'])
changed={o.fullPathName+' | '+b.name for o,b in parts if b.name in pre['parts']}
assert len(changed)==5
assert all(before[k]==v for k,v in pre['source_snapshot'].items() if k not in changed)
assert all(v[3:]==[True,True] for v in before.values())
assert not [o for o in design.rootComponent.allOccurrences if o.component.name=='Top_Handle v1']
tbm=adsk.fusion.TemporaryBRepManager.get();INT=adsk.fusion.BooleanTypes.IntersectionBooleanType
def intersection(a,b):
    c=tbm.copy(a);assert tbm.booleanOperation(c,tbm.copy(b),INT);return max(0.,c.volume*1000)
def primitive(p):
    axis='xyz'.index(p['axis']);a=list(p['axis_point_fusion_mm']);b=list(a)
    a[axis],b[axis]=p['extent_fusion_mm']
    return tbm.createCylinderOrCone(adsk.core.Point3D.create(*[v/10 for v in a]),p['radii_mm'][0]/10,
                                  adsk.core.Point3D.create(*[v/10 for v in b]),p['radii_mm'][1]/10)
out=Path(REPO_CAD)/'print_packages/v124_CAD_cleanup_2026-12-23'
assert not out.exists();(out/'_raw_fusion').mkdir(parents=True)
report={'status':'saved_v124_verified_exports_need_mesh_validation','saved_version':124,'latest_cloud':124,
        'document_modified':False,'solid_count':378,'timeline_count':1017,'catalog_print_parts':32,
        'all_remaining_parts_shown':True,'unchanged_other_solids':373,'retired_holes':14,'parts':{}}
for name,p in pre['parts'].items():
    found=[b for o,b in parts if b.name==name];assert len(found)==1
    body=found[0]
    assert body.lumps.count==1 and body.faces.count==p['candidate_faces']
    assert abs(body.volume*1000-p['candidate_mm3'])<.001 and bounds(body)==p['bounds_robot_mm']
    checks=[]
    for i,void in enumerate(p['protected_voids']):
        intrusion=intersection(body,primitive(void))
        assert intrusion<=p['protected_void_checks'][i]['before_material_mm3']+.001,(name,i,intrusion)
        checks.append(intrusion)
    for xy in pre['retired_xy_mm'][name]:
        for f in body.faces:
            g=adsk.core.Cylinder.cast(f.geometry)
            if g and abs(abs(g.axis.z)-1)<1e-8:
                assert not(abs(g.origin.x*10-xy[0])<.001 and abs(-g.origin.y*10-xy[1])<.001),('retired hole remains',name,xy)
    path=out/'_raw_fusion'/(name+'.stl')
    options=design.exportManager.createSTLExportOptions(body,str(path))
    options.unitType=adsk.fusion.DistanceUnits.MillimeterDistanceUnits
    options.meshRefinement=adsk.fusion.MeshRefinementSettings.MeshRefinementHigh;options.sendToPrintUtility=False
    assert design.exportManager.execute(options)
    report['parts'][name]={'raw_file':str(path),'raw_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
        'volume_mm3':body.volume*1000,'faces':body.faces.count,'lumps':body.lumps.count,'bounds_robot_mm':bounds(body),
        'protected_void_intrusion_mm3':checks}
assert before==snapshot() and not doc.isModified and design.timeline.count==design.timeline.markerPosition==1017
done=json.loads((Path.home()/'.claudebridge_done.json').read_text(encoding='utf-8'))
old=json.loads((Path(REPO_CAD)/'bridge/results/239_bridge_guard.json').read_text(encoding='utf-8'))['unchanged_original_state']
assert all(done.get(k)==v for k,v in old.items())
pending=[p.name for p in (Path(REPO_CAD)/'bridge/jobs').glob('*.py') if done.get(p.name)!=hashlib.sha256(p.read_bytes()).hexdigest()]
assert not pending,pending
report.update(protected_functional_surfaces=sum(len(v['protected_void_intrusion_mm3']) for v in report['parts'].values()),
              old_done_state_unchanged=True,pending_jobs=pending,
              limitations='Static CAD verification only. Actual switch/cable fit and M1 open. No print started; no automatic reprint of existing parts.')
for path in [Path(RESULT_PREFIX+'.json'),out/'native_export_manifest.json']:
    path.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({k:v for k,v in report.items() if k!='parts'},ensure_ascii=False))
