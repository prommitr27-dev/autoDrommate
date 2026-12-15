# Apply independently mesh-tested local topology repairs; export only two changed STLs.
import copy
import hashlib
import json
import shutil
import traceback
from pathlib import Path
import adsk.core
import adsk.fusion

app=adsk.core.Application.get()
docs=[d for d in app.documents if d.dataFile and d.dataFile.name=='autoDrommate chassis v1' and d.dataFile.versionNumber==117]
if len(docs)!=1:raise RuntimeError('Expected original v117')
doc=docs[0]
design=adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
TAG='print_contact_topology_250'
if design is None or doc.isModified or design.attributes.itemByName('autoDrommate',TAG):raise RuntimeError('Requires unmodified v117 before job250')
assert doc.activate()
root=design.rootComponent;tl=design.timeline;start=tl.markerPosition
assert start==tl.count
pre=json.loads(Path(RESULT_PREFIX).with_name('249_preflight_print_topology.json').read_text())
check=json.loads(Path(RESULT_PREFIX).with_name('249_candidate_mesh_validation.json').read_text())
assert pre['status']=='preflight_candidates_exported' and check['status']=='passed'
tbm=adsk.fusion.TemporaryBRepManager.get()
M=lambda x,y,z:adsk.core.Point3D.create(x/10,-y/10,z/10)
V=adsk.core.Vector3D.create
FO=adsk.fusion.FeatureOperations
DIF=adsk.fusion.BooleanTypes.DifferenceBooleanType
UNI=adsk.fusion.BooleanTypes.UnionBooleanType
changed={'Deck_Rear','Cover_Front'}
report={'status':'preflight','source_version':117,'planned_saved_version':118,'repairs':pre['repairs']}

def write():Path(RESULT_PREFIX+'.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
def solids():return [(o,b) for o in root.allOccurrences for b in o.bRepBodies if b.isSolid]
def bounds(b):
    k=b.boundingBox
    return [[round(k.minPoint.x*10,5),round(k.maxPoint.x*10,5)],[round(k.minPoint.y*10,5),round(k.maxPoint.y*10,5)],[round(k.minPoint.z*10,5),round(k.maxPoint.z*10,5)]]
def snap(skip):return {o.fullPathName+' | '+b.name:(bounds(b),b.volume*1000,b.faces.count) for o,b in solids() if b.name not in skip}
def find(name):
    found=[(o,b) for o,b in solids() if b.name==name]
    assert len(found)==1
    o,b=found[0];assert o.transform2.isEqualTo(adsk.core.Matrix3D.create())
    return o.component,b
def box(v):
    x0,y0,z0,x1,y1,z1=v
    return tbm.createBox(adsk.core.OrientedBoundingBox3D.create(M((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),V(1,0,0),V(0,1,0),(x1-x0)/10,(y1-y0)/10,(z1-z0)/10))
def boolean(a,b,operation):
    assert tbm.booleanOperation(a,tbm.copy(b),operation)
    return a
def combine(c,name,tool,operation,label):
    bf=c.features.baseFeatures.add();bf.name=label+' tool';bf.startEdit()
    try:c.bRepBodies.add(tbm.copy(tool),bf).name=label+' tool'
    finally:bf.finishEdit()
    col=adsk.core.ObjectCollection.create()
    for b in bf.bodies:col.add(b)
    ci=c.features.combineFeatures.createInput(c.bRepBodies.itemByName(name),col);ci.operation=operation;ci.isKeepToolBodies=False
    f=c.features.combineFeatures.add(ci);f.name=label

assert len(solids())==383
before=snap(changed)
expected={}
for name in changed:
    _,b=find(name);assert abs(b.volume*1000-pre['repairs'][name]['before_mm3'])<.01
    expected[name]=tbm.copy(b)
for v in pre['deck_cut_boxes_project_mm']:boolean(expected['Deck_Rear'],box(v),DIF)
boolean(expected['Cover_Front'],box(pre['cover_bridge_project_mm']),UNI)
old_dir=Path(REPO_CAD)/'print_packages/v117_2026-12-15'
out=Path(REPO_CAD)/'print_packages/v118_2026-12-15'
assert not out.exists(),'Output exists; inspect instead of overwriting'
source=json.loads((old_dir/'fusion_export_manifest.json').read_text())
assert source['status']=='exported' and len(source['parts'])==33
for item in source['parts']:
    p=old_dir/item['raw_file'];assert p.exists() and hashlib.sha256(p.read_bytes()).hexdigest()==item['sha256']

try:
    c,_=find('Deck_Rear')
    for n,v in enumerate(pre['deck_cut_boxes_project_mm'],1):combine(c,'Deck_Rear',box(v),FO.CutFeatureOperation,'250 shave tangent fill cap '+str(n))
    c,_=find('Cover_Front');combine(c,'Cover_Front',box(pre['cover_bridge_project_mm']),FO.JoinFeatureOperation,'250 finite web at outer post socket tangent')
    after=snap(changed)
    assert set(before)==set(after)
    for key,a in before.items():
        b=after[key];assert a[0]==b[0] and abs(a[1]-b[1])<.01 and a[2]==b[2],key
    for name in changed:
        _,actual=find(name);target=expected[name]
        delta=boolean(tbm.copy(actual),target,DIF).volume*1000+boolean(tbm.copy(target),actual,DIF).volume*1000
        assert delta<.01 and actual.lumps.count==1
        assert abs(actual.volume*1000-pre['repairs'][name]['candidate_mm3'])<.01
    assert len(solids())==383
    manifest=copy.deepcopy(source)
    manifest.update({'source_version':118,'status':'exported','repairs_job':250,'source_export_job':248,'source_document_modified_after':False})
    (out/'_raw_fusion').mkdir(parents=True)
    for item in manifest['parts']:
        _,b=find(item['body'])
        if item['part'] in changed:
            target=out/item['raw_file']
            opt=design.exportManager.createSTLExportOptions(b,str(target));opt.unitType=adsk.fusion.DistanceUnits.MillimeterDistanceUnits
            opt.meshRefinement=adsk.fusion.MeshRefinementSettings.MeshRefinementHigh;opt.sendToPrintUtility=False
            assert design.exportManager.execute(opt)
            planar=[]
            for face in b.faces:
                p=adsk.core.Plane.cast(face.geometry)
                if p:
                    n=p.normal;s=-1 if face.isParamReversed else 1
                    planar.append({'area_mm2':face.area*100,'outward_normal':[n.x*s,n.y*s,n.z*s]})
            planar.sort(key=lambda f:f['area_mm2'],reverse=True)
            item.update({'source_bounds_fusion_mm':bounds(b),'brep_volume_mm3':b.volume*1000,'brep_lumps':b.lumps.count,'faces':b.faces.count,
                         'largest_planar_faces':planar[:8],'exported_from_version':118,'export_job':250,
                         'bytes':target.stat().st_size,'sha256':hashlib.sha256(target.read_bytes()).hexdigest()})
        else:
            assert abs(b.volume*1000-item['brep_volume_mm3'])<.01 and b.faces.count==item['faces']
            shutil.copy2(old_dir/item['raw_file'],out/item['raw_file'])
            item.update({'exported_from_version':117,'export_job':248,'geometry_verified_unchanged_in_version':118})
    (out/'fusion_export_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
    design.attributes.add('autoDrommate',TAG,'Three zero-thickness contacts healed; Deck rear -0.5133 mm3, Cover front +0.1113 mm3; fit bores/bounds retained')
    report.update({'status':'validated_save_requested','unrelated_bodies_unchanged':len(before),'solid_count':383,
                   'reexported_parts':sorted(changed),'unchanged_exports_reused':31,'package_directory':str(out)})
    write()
    assert doc.save('Print topology: shave 0.01mm tangent caps on Deck_Rear and join finite outer socket web on Cover_Front; preserve bore fits (250)')
    print('Validated candidate repairs applied; saved requested v118; only 2 STLs reexported, 31 unchanged exports reused')
except Exception:
    report['status']='failed';report['error']=traceback.format_exc()
    try:
        a=design.attributes.itemByName('autoDrommate',TAG)
        if a:a.deleteMe()
        if tl.markerPosition>start:tl.markerPosition=start;tl.deleteAllAfterMarker()
        report['rollback']='source geometry restored, not saved'
    except Exception:report['rollback_error']=traceback.format_exc()
    write();raise
