# New270: inspect saved121 and export a temporary candidate only; do not edit/save source.
import hashlib
import json
from pathlib import Path
import adsk.core
import adsk.fusion
app=adsk.core.Application.get()
docs=[d for d in app.documents if d.dataFile and d.dataFile.name=='autoDrommate chassis v1' and d.dataFile.versionNumber==121]
assert len(docs)==1, 'Open existing121; do not replay this job'
doc=docs[0];assert doc.dataFile.latestVersion.versionNumber==121
design=adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
assert design.timeline.count==design.timeline.markerPosition==990
assert design.attributes.itemByName('autoDrommate','head_holder_12x11_265')
parts=[(o,b) for o in design.rootComponent.allOccurrences for b in o.bRepBodies if b.isSolid]
assert len(parts)==383
tbm=adsk.fusion.TemporaryBRepManager.get()
DIF=adsk.fusion.BooleanTypes.DifferenceBooleanType;INT=adsk.fusion.BooleanTypes.IntersectionBooleanType
M=lambda x,y,z:adsk.core.Point3D.create(x/10,-y/10,z/10)
V=adsk.core.Vector3D.create
def bounds(b):
    bb=b.boundingBox
    return [[round(bb.minPoint.x*10,6),round(bb.maxPoint.x*10,6)],
            [round(-bb.maxPoint.y*10,6),round(-bb.minPoint.y*10,6)],
            [round(bb.minPoint.z*10,6),round(bb.maxPoint.z*10,6)]]
def snapshot():
    return {o.fullPathName+' | '+b.name:[bounds(b),round(b.volume*1000,6),b.faces.count,o.isLightBulbOn,b.isLightBulbOn] for o,b in parts}
def find(name):
    found=[(o,b) for o,b in parts if b.name==name];assert len(found)==1,name
    o,b=found[0];assert o.transform2.isEqualTo(adsk.core.Matrix3D.create());return b
def op(a,b,kind):
    assert tbm.booleanOperation(a,tbm.copy(b),kind);return a
def box(v):
    x0,y0,z0,x1,y1,z1=v
    return tbm.createBox(adsk.core.OrientedBoundingBox3D.create(M((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),V(1,0,0),V(0,1,0),(x1-x0)/10,(y1-y0)/10,(z1-z0)/10))
before=snapshot();state=[doc.isModified,990,990]
assert app.activeDocument==doc
camera=app.activeViewport.camera
base=Path(REPO_CAD)/'print_packages'
original=json.loads((base/'v118_2026-12-15/fusion_export_manifest.json').read_text(encoding='utf-8'))
n20=json.loads((base/'v119_N20_clearance_2026-12-21/native_export_manifest.json').read_text(encoding='utf-8'))
patch=json.loads((base/'v120_Deck_Door_clearance_2026-12-21/native_export_manifest.json').read_text(encoding='utf-8'))['candidate_exports']
patch.update(json.loads((base/'v121_HeadHolder_12x11_2026-12-22/native_export_manifest.json').read_text(encoding='utf-8'))['candidate_exports'])
for p in original['parts']:
    b=find(p['body']);meta=patch.get(p['part'])
    volume=meta['brep_volume_mm3'] if meta else n20['brep_volume_mm3'] if p['part']=='Brush_Motor_Holder_N20' else p['brep_volume_mm3']
    faces=meta['brep_faces'] if meta else n20['brep_faces'] if p['part']=='Brush_Motor_Holder_N20' else p['faces']
    assert abs(b.volume*1000-volume)<.01 and b.faces.count==faces and b.lumps.count==1,p['part']
holder=find('Brush_Motor_Holder_N20')
# Widen only the original232 filler span; preserve floor z5.05, roof z14.95 and end stop.
spec={'old_tunnel_width_height_mm':[11.4,9.9],'new_tunnel_width_height_mm':[11.8,9.9],
      'width_increase_total_mm':.4,'width_increase_each_side_mm':.2,'axis_yz_mm':[30.,10.],
      'cut_box_robot_mm':[204.49,24.1,5.05,228.51,35.9,14.95],
      'mount_xy_mm':[],
      'evidence':'Joo photo22Dec confirms body fits with excessive force; Joo requests increase0.4 total. Trial clearance, not calibrated printed measurement.'}
tool=box(spec['cut_box_robot_mm'])
candidate=op(tbm.copy(holder),tool,DIF)
removed=op(tbm.copy(holder),candidate,DIF)
assert candidate.lumps.count==1 and bounds(candidate)==bounds(holder)
assert 90<removed.volume*1000<100,removed.volume*1000
assert op(tbm.copy(candidate),holder,DIF).volume*1000<.001
assert op(tbm.copy(candidate),find('Floor_A'),INT).volume*1000<.001
outside=op(tbm.copy(removed),tool,DIF);assert outside.volume*1000<.001
PC=adsk.fusion.PointContainment
def inside(b,xyz):return b.pointContainment(M(*xyz))==PC.PointInsidePointContainment
for x in (205.,215.,227.):
    for y in (24.11,35.89):assert not inside(candidate,(x,y,10.))
    for y in (24.09,35.91):assert inside(candidate,(x,y,10.))
    for z in (5.04,14.96):assert inside(candidate,(x,30.,z))
# Read actual cylindrical holes and their z spans instead of assuming a full-height tool.
mounts={}
for face in holder.faces:
    cylinder=adsk.core.Cylinder.cast(face.geometry)
    if cylinder and abs(abs(cylinder.axis.z)-1)<1e-8 and abs(cylinder.radius*20-3.2)<1e-5:
        bb=face.boundingBox
        key=(round(cylinder.origin.x*10,6),round(-cylinder.origin.y*10,6))
        mounts[key]=[bb.minPoint.z*10,bb.maxPoint.z*10]
assert len(mounts)==2,mounts
spec['mount_xy_mm']=[list(k) for k in sorted(mounts)]
spec['mount_hole_z_mm']=[mounts[k] for k in sorted(mounts)]
for (x,y),(z0,z1) in mounts.items():
    hole=tbm.createCylinderOrCone(M(x,y,z0+.001),.1575,M(x,y,z1-.001),.1575)
    assert op(tbm.copy(candidate),hole,INT).volume*1000<.001
spec['previous_probe269']='Stopped before source edits/export: its test cylinder extended below the existing flange hole. This new job reads real cylindrical spans.'
pairs=[]
for o,b in parts:
    if b.name=='Brush_Motor_Holder_N20' or not candidate.boundingBox.intersects(b.boundingBox):continue
    old=max(0.,op(tbm.copy(holder),b,INT).volume*1000)
    new=max(0.,op(tbm.copy(candidate),b,INT).volume*1000)
    assert new<=old+.001,(b.name,old,new)
    if new>.001:pairs.append({'part':o.fullPathName+' | '+b.name,'before_mm3':old,'candidate_mm3':new})
directory=Path(REPO_CAD)/'print_candidates/N20_width11p8_2026-12-22/_native_preflight_270'
assert not directory.exists();directory.mkdir(parents=True)
path=directory/'Brush_Motor_Holder_N20_candidate_raw.stl'
temporary=None
try:
    temporary=app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    target=adsk.fusion.Design.cast(app.activeProduct);target.designType=adsk.fusion.DesignTypes.ParametricDesignType
    c=target.rootComponent;bf=c.features.baseFeatures.add();bf.startEdit()
    try:assert c.bRepBodies.add(tbm.copy(candidate),bf)
    finally:bf.finishEdit()
    bodies=[b for b in c.bRepBodies if b.isSolid];assert len(bodies)==1
    b=bodies[0];assert abs(b.volume*1000-candidate.volume*1000)<.001
    opts=target.exportManager.createSTLExportOptions(b,str(path))
    opts.unitType=adsk.fusion.DistanceUnits.MillimeterDistanceUnits
    opts.meshRefinement=adsk.fusion.MeshRefinementSettings.MeshRefinementHigh;opts.sendToPrintUtility=False
    assert target.exportManager.execute(opts)
finally:
    if temporary:temporary.close(False)
    doc.activate();app.activeViewport.camera=camera;app.activeViewport.refresh()
assert before==snapshot() and state==[doc.isModified,design.timeline.count,design.timeline.markerPosition]
report={'status':'candidate_exported_source121_unchanged','source_version':121,'source_state':state,
        'source_snapshot':before,'solid_count':383,'spec':spec,
        'before_mm3':holder.volume*1000,'candidate_mm3':candidate.volume*1000,'removed_mm3':removed.volume*1000,
        'candidate_faces':candidate.faces.count,'bounds_robot_mm':bounds(candidate),
        'floor_a_intersection_mm3':0.,'existing_nonzero_pairs':pairs,'no_new_interferences':True,
        'raw_file':str(path),'raw_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
        'next':'Validate independent STL cut before apply/save; no original CAD edit or printing performed.'}
Path(RESULT_PREFIX+'.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({k:v for k,v in report.items() if k!='source_snapshot'},ensure_ascii=False))
