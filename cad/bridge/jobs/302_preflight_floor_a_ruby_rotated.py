import json
from pathlib import Path
import adsk.core
import adsk.fusion
app=adsk.core.Application.get()
docs=[d for d in app.documents if d.dataFile and d.dataFile.name=='autoDrommate chassis v1']
assert len(docs)==1
doc=docs[0]
assert doc.dataFile.versionNumber==doc.dataFile.latestVersion.versionNumber==126
design=adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
assert design.timeline.count==design.timeline.markerPosition==1025
parts=[(o,b) for o in design.rootComponent.allOccurrences for b in o.bRepBodies if b.isSolid]
assert len(parts)==378
def find(n):return next(b for o,b in parts if b.name==n)
floor=find('Floor_A')
tbm=adsk.fusion.TemporaryBRepManager.get();D=adsk.fusion.BooleanTypes.DifferenceBooleanType;I=adsk.fusion.BooleanTypes.IntersectionBooleanType
P=lambda x,y,z:adsk.core.Point3D.create(x/10,-y/10,z/10);V=adsk.core.Vector3D.create
def box(x0,y0,z0,x1,y1,z1):return tbm.createBox(adsk.core.OrientedBoundingBox3D.create(P((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),V(1,0,0),V(0,1,0),(x1-x0)/10,(y1-y0)/10,(z1-z0)/10))
def inter(a,b):
 if not a.boundingBox.intersects(b.boundingBox):return 0.
 c=tbm.copy(a);assert tbm.booleanOperation(c,tbm.copy(b),I);return max(0.,c.volume*1000)
state=[doc.isModified,design.timeline.count,design.timeline.markerPosition]
guards=[]
for face in floor.faces:
 g=adsk.core.Cylinder.cast(face.geometry) or adsk.core.Cone.cast(face.geometry)
 if not g:continue
 p=face.pointOnFace;ok,n=face.evaluator.getNormalAtPoint(p);assert ok
 av=[g.axis.x,g.axis.y,g.axis.z];d=[p.x-g.origin.x,p.y-g.origin.y,p.z-g.origin.z];axial=sum(av[i]*d[i] for i in range(3));rad=[d[i]-axial*av[i] for i in range(3)]
 if sum(rad[i]*[n.x,n.y,n.z][i] for i in range(3))>=-1e-8:continue
 bb=face.boundingBox;guards.append(box(bb.minPoint.x*10-1,-bb.maxPoint.y*10-1,bb.minPoint.z*10-1,bb.maxPoint.x*10+1,-bb.minPoint.y*10+1,bb.maxPoint.z*10+1))
attempts=[]
for side,x in [('L',53.5),('R',196.5)]:
 if side=='L':
  pocket=box(49.0,.75,-4.3,82.0,9.25,3.3);wire=box(80.0,2.0,-1,94.0,8.0,3.3)
 else:
  pocket=box(164.0,.75,-4.3,197.0,9.25,3.3);wire=box(152.0,2.0,-1,166.0,8.0,3.3)
 cut=tbm.copy(floor);assert tbm.booleanOperation(cut,tbm.copy(pocket),D);assert tbm.booleanOperation(cut,tbm.copy(wire),D)
 guard_losses=[]
 for g in guards:
  before=inter(floor,g);after=inter(cut,g)
  if before-after>.001:guard_losses.append(before-after)
 collisions=[]
 for o,b in parts:
  if b.name=='Floor_A':continue
  v=inter(pocket,b)+inter(wire,b)
  if v>.001:collisions.append({'body':o.fullPathName+' | '+b.name,'mm3':v})
 attempts.append({'side':side,'sensor_station_robot_mm':[x,5],'guard_losses_mm3':guard_losses,'other_body_collisions':collisions})
assert state==[doc.isModified,design.timeline.count,design.timeline.markerPosition]
report={'status':'floor_a_ruby_integration_preflight_rotated','version':126,'source_state':state,'solid_count':len(parts),'guard_regions':len(guards),'attempts':attempts,'source_unchanged':True,'scope':'Read only; no apply/save/export. A passing pocket still requires a separate carrier/fastener design before production Floor_A.'}
Path(RESULT_PREFIX+'.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(report,ensure_ascii=False))
