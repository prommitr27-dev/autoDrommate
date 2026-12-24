# Read-only123 candidate preparation from saved122; original unchanged until validated apply.
import hashlib
import json
from pathlib import Path
import adsk.core
import adsk.fusion
app=adsk.core.Application.get()
docs=[d for d in app.documents if d.dataFile and d.dataFile.name=='autoDrommate chassis v1']
assert len(docs)==1
doc=docs[0];assert doc.dataFile.versionNumber==doc.dataFile.latestVersion.versionNumber==122
design=adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
assert design.timeline.count==design.timeline.markerPosition==992
assert design.attributes.itemByName('autoDrommate','n20_channel_width11p8_271')
parts=[(o,b) for o in design.rootComponent.allOccurrences for b in o.bRepBodies if b.isSolid]
assert len(parts)==383
def bounds(b):
    a=b.boundingBox
    return [[round(a.minPoint.x*10,6),round(a.maxPoint.x*10,6)],
            [round(-a.maxPoint.y*10,6),round(-a.minPoint.y*10,6)],
            [round(a.minPoint.z*10,6),round(a.maxPoint.z*10,6)]]
def snapshot():return {o.fullPathName+' | '+b.name:[bounds(b),round(b.volume*1000,6),b.faces.count,o.isLightBulbOn,b.isLightBulbOn] for o,b in parts}
def find(name):
    a=[(o,b) for o,b in parts if b.name==name];assert len(a)==1,name
    o,b=a[0];assert o.transform2.isEqualTo(adsk.core.Matrix3D.create());return o,b
state=[doc.isModified,992,992];before=snapshot()
assert app.activeDocument==doc
camera=app.activeViewport.camera
root=Path(REPO_CAD)/'print_packages'
base=json.loads((root/'v118_2026-12-15/fusion_export_manifest.json').read_text(encoding='utf-8'))['parts']
patch={}
for folder in ['v120_Deck_Door_clearance_2026-12-21','v121_HeadHolder_12x11_2026-12-22']:
    patch.update(json.loads((root/folder/'native_export_manifest.json').read_text(encoding='utf-8'))['candidate_exports'])
patch['Brush_Motor_Holder_N20']=json.loads((root/'v122_N20_width11p8_2026-12-22/native_export_manifest.json').read_text(encoding='utf-8'))
for p in base:
    b=find(p['body'])[1];meta=patch.get(p['part'])
    volume=meta['brep_volume_mm3'] if meta else p['brep_volume_mm3']
    faces=meta['brep_faces'] if meta else p['faces']
    assert abs(b.volume*1000-volume)<.01 and b.faces.count==faces and b.lumps.count==1,p['part']
handle_occ,handle=find('Top_Handle');cover_occ,cover=find('Cover_Rear')
assert handle_occ.childOccurrences.count==0 and handle_occ.bRepBodies.count==1
dummy_names=[f'M3x10 bolt from under roof [ISO 4762] handle x{x}' for x in (86,164)]
dummy_names += [f'M3 hex nut [ISO 4032, round approx] in handle foot x{x}' for x in (86,164)]
removed_names=['Top_Handle']+dummy_names
removed_keys=[find(name)[0].fullPathName+' | '+name for name in removed_names]
for name in dummy_names:assert find(name)[0].component.name=='Style parts fasteners (dummy)'
tbm=adsk.fusion.TemporaryBRepManager.get();UNI=adsk.fusion.BooleanTypes.UnionBooleanType
DIF=adsk.fusion.BooleanTypes.DifferenceBooleanType;INT=adsk.fusion.BooleanTypes.IntersectionBooleanType
M=lambda x,y,z:adsk.core.Point3D.create(x/10,-y/10,z/10)
def op(a,b,kind):assert tbm.booleanOperation(a,tbm.copy(b),kind);return a
spec={'removed_part':'Top_Handle','removed_dummy_names':dummy_names,'hole_xy_mm':[[86.,192.],[164.,192.]],
      'hole_diameter_mm':3.2,'roof_z_mm':[112.6,115.],'plug_diameter_mm':3.22,
      'reason':'Joo removes handle, will carry chassis by supporting the robot; no handle required',
      'expected_catalog_print_parts':32,'expected_solids':378,'unchanged_other_solids':377}
candidate=tbm.copy(cover);plugs=[]
for x,y in spec['hole_xy_mm']:
    spans=[]
    for face in cover.faces:
        c=adsk.core.Cylinder.cast(face.geometry)
        if c and abs(abs(c.axis.z)-1)<1e-8 and abs(c.origin.x*10-x)<1e-6 and abs(-c.origin.y*10-y)<1e-6 and abs(c.radius*20-3.2)<1e-6:
            bb=face.boundingBox;spans.append([round(bb.minPoint.z*10,6),round(bb.maxPoint.z*10,6)])
    assert spans==[[112.6,115.]],spans
    plug=tbm.createCylinderOrCone(M(x,y,112.6),.161,M(x,y,115),.161);assert plug
    plugs.append(plug);op(candidate,plug,UNI)
assert candidate.lumps.count==1 and bounds(candidate)==bounds(cover)
added=op(tbm.copy(candidate),cover,DIF)
assert abs(added.volume*1000-38.6038905273)<.001
assert op(tbm.copy(cover),candidate,DIF).volume*1000<.001
clashes=[]
for o,b in parts:
    if b.name in ['Cover_Rear']+removed_names or not added.boundingBox.intersects(b.boundingBox):continue
    overlap=max(0.,op(tbm.copy(added),b,INT).volume*1000)
    if overlap>.001:clashes.append({'body':o.fullPathName+' | '+b.name,'mm3':overlap})
assert not clashes,clashes
out=Path(REPO_CAD)/'print_candidates/NoHandle_2026-12-23/_native_preflight_273'
assert not out.exists();out.mkdir(parents=True)
path=out/'Cover_Rear_no_handle_candidate_raw.stl';temporary=None
try:
    temporary=app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    td=adsk.fusion.Design.cast(app.activeProduct);td.designType=adsk.fusion.DesignTypes.ParametricDesignType
    c=td.rootComponent;bf=c.features.baseFeatures.add();bf.startEdit()
    try:assert c.bRepBodies.add(tbm.copy(candidate),bf)
    finally:bf.finishEdit()
    assert bf.bodies.count==1
    opts=td.exportManager.createSTLExportOptions(bf.bodies.item(0),str(path))
    opts.unitType=adsk.fusion.DistanceUnits.MillimeterDistanceUnits
    opts.meshRefinement=adsk.fusion.MeshRefinementSettings.MeshRefinementHigh;opts.sendToPrintUtility=False
    assert td.exportManager.execute(opts)
finally:
    if temporary:temporary.close(False)
    doc.activate();app.activeViewport.camera=camera;app.activeViewport.refresh()
assert before==snapshot() and state==[doc.isModified,design.timeline.count,design.timeline.markerPosition]
report={'status':'no_handle_candidate_exported_source122_unchanged','source_version':122,'source_state':state,
        'source_snapshot':before,'removed_keys':removed_keys,'spec':spec,
        'before_cover_mm3':cover.volume*1000,'candidate_mm3':candidate.volume*1000,'added_mm3':added.volume*1000,
        'candidate_faces':candidate.faces.count,'bounds_robot_mm':bounds(candidate),'added_material_clashes':clashes,
        'raw_file':str(path),'raw_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
        'next':'Validate candidate STL; apply/remove only handle+4dummies and fill2roof holes. Other large-parts audit remains read-only.'}
Path(RESULT_PREFIX+'.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({k:v for k,v in report.items() if k!='source_snapshot'},ensure_ascii=False))
