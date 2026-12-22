# Read-only v120 preflight: only holder socket + measured bearing-head stand-in.
# Adapter is reused from Joo's old part; do not edit/print Adapter or N20 interfaces.
import hashlib
import json
from pathlib import Path
import adsk.core
import adsk.fusion
app=adsk.core.Application.get()
docs=[d for d in app.documents if d.dataFile and d.dataFile.name=='autoDrommate chassis v1' and d.dataFile.versionNumber==120]
assert len(docs)==1,'Open original saved v120'
doc=docs[0];assert doc.dataFile.latestVersion.versionNumber==120
design=adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
assert design.attributes.itemByName('autoDrommate','deck_door_clearance_261')
assert design.timeline.count==design.timeline.markerPosition==986
parts=[(o,b) for o in design.rootComponent.allOccurrences for b in o.bRepBodies if b.isSolid]
assert len(parts)==383
state=(doc.isModified,design.timeline.count,design.timeline.markerPosition)
tbm=adsk.fusion.TemporaryBRepManager.get()
DIF=adsk.fusion.BooleanTypes.DifferenceBooleanType
UNI=adsk.fusion.BooleanTypes.UnionBooleanType
INT=adsk.fusion.BooleanTypes.IntersectionBooleanType
M=lambda x,y,z:adsk.core.Point3D.create(x/10,-y/10,z/10)
V=adsk.core.Vector3D.create
def bounds(b):
    k=b.boundingBox
    return [[round(k.minPoint.x*10,6),round(k.maxPoint.x*10,6)],
            [round(-k.maxPoint.y*10,6),round(-k.minPoint.y*10,6)],
            [round(k.minPoint.z*10,6),round(k.maxPoint.z*10,6)]]
def snapshot():
    return {o.fullPathName+' | '+b.name:(bounds(b),round(b.volume*1000,6),b.faces.count,o.isLightBulbOn,b.isLightBulbOn) for o,b in parts}
def find(name):
    found=[(o,b) for o,b in parts if b.name==name];assert len(found)==1,name
    o,b=found[0];assert o.transform2.isEqualTo(adsk.core.Matrix3D.create())
    return b
def op(a,b,kind):
    assert tbm.booleanOperation(a,tbm.copy(b),kind)
    return a
def box(v):
    x0,y0,z0,x1,y1,z1=v
    return tbm.createBox(adsk.core.OrientedBoundingBox3D.create(M((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),V(1,0,0),V(0,1,0),(x1-x0)/10,(y1-y0)/10,(z1-z0)/10))
before=snapshot()
base=Path(REPO_CAD)/'print_packages/v118_2026-12-15'
native=json.loads((base/'fusion_export_manifest.json').read_text(encoding='utf-8'))
old=json.loads((base/'print_manifest.json').read_text(encoding='utf-8'))
n20=json.loads((Path(REPO_CAD)/'print_packages/v119_N20_clearance_2026-12-21/native_export_manifest.json').read_text(encoding='utf-8'))
patch=json.loads((Path(REPO_CAD)/'print_packages/v120_Deck_Door_clearance_2026-12-21/native_export_manifest.json').read_text(encoding='utf-8'))
for p in native['parts']:
    b=find(p['body']);r=patch['candidate_exports'].get(p['part'])
    expected=r['brep_volume_mm3'] if r else n20['brep_volume_mm3'] if p['part']=='Brush_Motor_Holder_N20' else p['brep_volume_mm3']
    faces=r['brep_faces'] if r else n20['brep_faces'] if p['part']=='Brush_Motor_Holder_N20' else p['faces']
    assert abs(b.volume*1000-expected)<.01 and b.faces.count==faces and b.lumps.count==1
for p in old['parts']:assert hashlib.sha256((base/p['file']).read_bytes()).hexdigest()==p['sha256']
name='Brush_Head_Holder';old_head_name='bearing head 12.5x12.5x10'
holder,old_head=find(name),find(old_head_name)
assert bounds(old_head)==[[38.,48.],[23.75,36.25],[3.75,16.25]]
PC=adsk.fusion.PointContainment
def inside(b,xyz):return b.pointContainment(M(*xyz)) in (PC.PointInsidePointContainment,PC.PointOnPointContainment)
for xyz in [(42.,23.56,10.),(42.,36.44,10.),(42.,30.,3.56),(42.,30.,16.44)]:assert not inside(holder,xyz),xyz
for xyz in [(42.,23.50,10.),(42.,36.50,10.),(42.,30.,3.50),(42.,30.,16.50)]:assert inside(holder,xyz),xyz
spec={'measured_head_width_height_mm':[12.,11.],'preserved_head_length_mm':10.,
      'design_clearance_per_side_mm':.1,'new_socket_width_height_mm':[12.2,11.2],
      'socket_depth_preserved_mm':10.5,'axis_yz_mm':[30.,10.],
      'outer_fill_box_project_mm':[37.5,23.50,3.50,48.,36.50,16.50],
      'inner_socket_tool_project_mm':[37.49,23.90,4.40,48.01,36.10,15.60],
      'new_head_box_project_mm':[38.,24.,4.5,48.,36.,15.5],
      'holder_bolt_xy_mm':[[38.,16.5],[38.,43.5]],
      'scope':'Print holder only; reuse Joo old Adapter. No Adapter/N20 edits or measurements required.',
      'allowance_status':'0.1mm/side is a design allowance for trial; old printed socket dimensions were not supplied.'}
filler=op(box(spec['outer_fill_box_project_mm']),box(spec['inner_socket_tool_project_mm']),DIF)
candidate=op(tbm.copy(holder),filler,UNI)
new_head=box(spec['new_head_box_project_mm'])
assert candidate.lumps.count==1 and bounds(candidate)==bounds(holder)
assert abs(candidate.volume*1000-holder.volume*1000-312.585)<.001
assert op(tbm.copy(holder),candidate,DIF).volume*1000<.001
assert op(tbm.copy(candidate),new_head,INT).volume*1000<.001
added=op(tbm.copy(candidate),holder,DIF)
assert abs(added.volume*1000-312.585)<.001
clashes=[]
for o,b in parts:
    if b.name in [name,old_head_name]:continue
    if added.boundingBox.intersects(b.boundingBox):
        volume=op(tbm.copy(added),b,INT).volume*1000
        if volume>.001:clashes.append({'body':o.fullPathName+' | '+b.name,'mm3':volume,'kind':'added_holder'})
    if new_head.boundingBox.intersects(b.boundingBox):
        volume=op(tbm.copy(new_head),b,INT).volume*1000
        if volume>.001:clashes.append({'body':o.fullPathName+' | '+b.name,'mm3':volume,'kind':'measured_head'})
assert not clashes,clashes
for x,y in spec['holder_bolt_xy_mm']:
    tool=tbm.createCylinderOrCone(M(x,y,4.9),.1575,M(x,y,9.1),.1575)
    assert op(tbm.copy(candidate),tool,INT).volume*1000<.001
for xyz in [(42.,23.7,10.),(42.,36.3,10.),(42.,30.,4.),(42.,30.,16.)]:assert inside(candidate,xyz),xyz
for xyz in [(42.,23.91,10.),(42.,36.09,10.),(42.,30.,4.41),(42.,30.,15.59)]:assert not inside(candidate,xyz),xyz
out=Path(REPO_CAD)/'print_candidates/HeadHolder_12x11_2026-12-22/_native_preflight_263'
assert not out.exists();out.mkdir(parents=True)
temporary=None;path=out/'Brush_Head_Holder_candidate_raw.stl'
try:
    temporary=app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    target=adsk.fusion.Design.cast(app.activeProduct);target.designType=adsk.fusion.DesignTypes.ParametricDesignType
    c=target.rootComponent;bf=c.features.baseFeatures.add();bf.startEdit()
    try:assert c.bRepBodies.add(tbm.copy(candidate),bf)
    finally:bf.finishEdit()
    bodies=[b for b in c.bRepBodies if b.isSolid];assert len(bodies)==1
    b=bodies[0];assert abs(b.volume*1000-candidate.volume*1000)<.001
    opt=target.exportManager.createSTLExportOptions(b,str(path))
    opt.unitType=adsk.fusion.DistanceUnits.MillimeterDistanceUnits
    opt.meshRefinement=adsk.fusion.MeshRefinementSettings.MeshRefinementHigh;opt.sendToPrintUtility=False
    assert target.exportManager.execute(opt)
finally:
    if temporary:temporary.close(False)
    doc.activate()
assert state==(doc.isModified,design.timeline.count,design.timeline.markerPosition) and before==snapshot()
report={'status':'holder_candidate_exported_source_v120_unchanged','source_version':120,
        'source_modified':doc.isModified,'solid_count':383,'timeline_count':986,'spec':spec,
        'holder':{'before_mm3':holder.volume*1000,'candidate_mm3':candidate.volume*1000,'added_mm3':added.volume*1000,
                  'bounds_project_mm':bounds(candidate),'candidate_lumps':candidate.lumps.count},
        'head_dummy':{'old_name':old_head_name,'new_name':'bearing head 12x11x10 [Joo measured 2026-12-22]',
                      'before_mm3':old_head.volume*1000,'candidate_mm3':new_head.volume*1000,
                      'bounds_project_mm':bounds(new_head)},
        'added_material_and_measured_head_clashes':clashes,
        'candidate_exports':{'Brush_Head_Holder':{'file':str(path),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}},
        'next':'Validate candidate mesh before guarded apply/save; export and print only the holder. M1 open.'}
Path(RESULT_PREFIX+'.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(report,ensure_ascii=False))
