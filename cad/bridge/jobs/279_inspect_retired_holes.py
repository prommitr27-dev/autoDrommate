# Current123 inspection only: confirm source-proven retired bores/pockets and proud fill remnants.
import json
import math
from pathlib import Path
import adsk.core
import adsk.fusion
app=adsk.core.Application.get();doc=app.activeDocument
assert doc and doc.dataFile and doc.dataFile.name=='autoDrommate chassis v1'
assert doc.dataFile.versionNumber==doc.dataFile.latestVersion.versionNumber==123
design=adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
assert design.timeline.count==design.timeline.markerPosition==999
parts=[(o,b) for o in design.rootComponent.allOccurrences for b in o.bRepBodies if b.isSolid];assert len(parts)==378
def bounds(b):
    q=b.boundingBox
    return [[round(q.minPoint.x*10,6),round(q.maxPoint.x*10,6)],
            [round(-q.maxPoint.y*10,6),round(-q.minPoint.y*10,6)],
            [round(q.minPoint.z*10,6),round(q.maxPoint.z*10,6)]]
def snapshot():return {o.fullPathName+' | '+b.name:[bounds(b),round(b.volume*1000,6),b.faces.count,o.isLightBulbOn,b.isLightBulbOn] for o,b in parts}
before=snapshot();state=[doc.isModified,999,999]
def find(name):
    a=[(o,b) for o,b in parts if b.name==name];assert len(a)==1,name
    o,b=a[0];assert o.transform2.isEqualTo(adsk.core.Matrix3D.create());return b
candidates=[]
for x in (115.475,134.525):
    for y in (40.06,95.94):candidates.append({'part':'Deck_Front','xy_mm':[x,y],'old_d_mm':2.7,'kind':'retired_PCA_bore','source':'137 old PCA ->190 x+7 relocation; old holes expressly left'})
for x in (45.,205.):candidates.append({'part':'Deck_Rear','xy_mm':[x,235.],'old_d_mm':3.2,'kind':'retired_rear_post','source':'RaiseDeckBattery5200V1 moves post to40/210,182; deck old hole not filled'})
for deck,cover,pts in [('Deck_Front','Cover_Front',[(31.5,21.),(218.5,21.)]),('Deck_Rear','Cover_Rear',[(31.5,231.),(218.5,231.)])]:
    for name in (deck,cover):
        for x,y in pts:candidates.append({'part':name,'xy_mm':[x,y],'old_d_mm':8.2,'kind':'retired_magnet_pocket','source':'ReshapeCoverV2 relocated center;156 fills obsolete centers; magnets retired'})
for item in candidates:
    b=find(item['part']);x,y=item['xy_mm'];faces=[]
    for f in b.faces:
        c=adsk.core.Cylinder.cast(f.geometry);cone=adsk.core.Cone.cast(f.geometry);g=c or cone
        if not g or abs(abs(g.axis.z)-1)>1e-8 or abs(g.origin.x*10-x)>.001 or abs(-g.origin.y*10-y)>.001:continue
        faces.append({'type':f.geometry.objectType,'diameter_mm':c.radius*20 if c else None,
                      'bounds_robot_mm':bounds(f),'area_mm2':f.area*100})
    item['actual_faces']=faces
    item['old_cylinder_present']=any(f['diameter_mm'] is not None and abs(f['diameter_mm']-item['old_d_mm'])<.001 for f in faces)
    if item['kind']=='retired_magnet_pocket':
        z=54.05 if item['part'].startswith('Cover_') else 53.95
        outside=[]
        for angle in range(0,360,10):
            p=adsk.core.Point3D.create((x+4.2*math.cos(math.radians(angle)))/10,-(y+4.2*math.sin(math.radians(angle)))/10,z/10)
            if b.pointContainment(p)==adsk.fusion.PointContainment.PointOutsidePointContainment:outside.append(angle)
        item['surrounding_material_missing_at_angles_4p2mm']=outside
caps=[]
for name,levels in [('Deck_Front',[50.,54.,54.01]),('Deck_Rear',[50.,54.,54.01]),('Floor_B',[-.01,0.,5.,5.01])]:
    for f in find(name).faces:
        p=adsk.core.Plane.cast(f.geometry)
        if not p or abs(abs(p.normal.z)-1)>1e-8:continue
        bb=bounds(f)
        if not any(abs(bb[2][0]-z)<.00001 for z in levels):continue
        if f.area*100>160:continue
        caps.append({'part':name,'z_mm':bb[2][0],'area_mm2':f.area*100,'bounds_robot_mm':bb,'normal_z':p.normal.z})
# Source-defined outer XY chamfer planes, used only to locate wrong156 plugs outside the original shell.
tbm=adsk.fusion.TemporaryBRepManager.get();INT=adsk.fusion.BooleanTypes.IntersectionBooleanType
M=lambda x,y,z:adsk.core.Point3D.create(x/10,-y/10,z/10);V=adsk.core.Vector3D.create
def halfspace(p,n,z0,z1):
    L=500.;length=math.hypot(*n);nx,ny=n[0]/length,n[1]/length
    return tbm.createBox(adsk.core.OrientedBoundingBox3D.create(M(p[0]+nx*L/2,p[1]+ny*L/2,(z0+z1)/2),V(nx,-ny,0),V(-ny,-nx,0),L/10,L/10,(z1-z0)/10))
def cut(a,b):assert tbm.booleanOperation(a,tbm.copy(b),INT);return a
wrong=[]
for name,xy,plane,n in [('Cover_Front',[31.,17.],[26.,17.6],[-1.,-1.]),('Cover_Front',[219.,17.],[224.,17.6],[1.,-1.]),('Cover_Rear',[31.,240.],[26.,235.],[-1.,1.]),('Cover_Rear',[219.,240.],[224.,235.],[1.,1.])]:
    plug=tbm.createCylinderOrCone(M(*xy,54.),.42,M(*xy,57.2),.42)
    tool=cut(plug,halfspace(plane,n,54.,57.2));actual=cut(tbm.copy(find(name)),tool)
    wrong.append({'part':name,'old_xy_mm':xy,'plane_xy_mm':plane,'outward_xy':n,'source_plug_d_mm':8.4,'source_z_mm':[54.,57.2],
                  'material_outside_original_chamfer_mm3':actual.volume*1000,'bounds_robot_mm':bounds(actual) if actual.volume>1e-8 else None})
# A narrow straight driver screen distinguishes the older overly broad D7 screen from a real shaft path.
guard=[]
for x in (43.5,206.5):
    tool=tbm.createCylinderOrCone(M(x,6.3,-.02),.15,M(x,6.3,-12.02),.15)
    volume=cut(tbm.copy(find('Floor_A')),tool).volume*1000
    guard.append({'xy_mm':[x,6.3],'D3_straight_driver_below_floor_native_mm3':volume,
                  'source':'AddBrushGuardV1: M3x12 countersunkD6.3 flush under Floor_A; D7 cylinder is not that conical head.'})
assert before==snapshot() and state==[doc.isModified,design.timeline.count,design.timeline.markerPosition]
report={'status':'retired_hole_inspection_complete_source123_unchanged','version':123,'state':state,
        'source_snapshot':before,'source_proven_retired_hole_candidates':candidates,
        'small_horizontal_caps':caps,'wrong_old_cover_plug_protrusions':wrong,'guard_fastener_driver_screen':guard,
        'protected':'Keep active board/post/cover/caster/tray M3/insert holes, tie holes2.2, wiring slots, alignment pegs and nut pockets. No old job replay or source edit.'}
Path(RESULT_PREFIX+'.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'status':report['status'],'retired_candidates':len(candidates),'confirmed_cylinders':sum(c['old_cylinder_present'] for c in candidates),
                  'missing_candidates':[c for c in candidates if not c['old_cylinder_present']],
                  'wrong_cover_plug_protrusions':wrong,'guard_driver_screens':guard},ensure_ascii=False))
