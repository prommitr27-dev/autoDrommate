import json
from pathlib import Path
import adsk.core,adsk.fusion
app=adsk.core.Application.get();doc=next(d for d in app.documents if d.dataFile and d.dataFile.name=='autoDrommate chassis v1');assert doc.dataFile.versionNumber==doc.dataFile.latestVersion.versionNumber==128
design=adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'));parts=[(o,b) for o in design.rootComponent.allOccurrences for b in o.bRepBodies if b.isSolid];floor=next(b for o,b in parts if b.name=='Floor_A');tbm=adsk.fusion.TemporaryBRepManager.get();D=adsk.fusion.BooleanTypes.DifferenceBooleanType;I=adsk.fusion.BooleanTypes.IntersectionBooleanType
P=lambda x,y,z:adsk.core.Point3D.create(x/10,-y/10,z/10);V=adsk.core.Vector3D.create
def box(x0,y0,z0,x1,y1,z1):return tbm.createBox(adsk.core.OrientedBoundingBox3D.create(P((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),V(1,0,0),V(0,1,0),(x1-x0)/10,(y1-y0)/10,(z1-z0)/10))
def inter(a,b):
 if not a.boundingBox.intersects(b.boundingBox):return 0.
 c=tbm.copy(a);assert tbm.booleanOperation(c,tbm.copy(b),I);return max(0.,c.volume*1000)
guards=[]
for face in floor.faces:
 g=adsk.core.Cylinder.cast(face.geometry) or adsk.core.Cone.cast(face.geometry)
 if not g:continue
 p=face.pointOnFace;ok,n=face.evaluator.getNormalAtPoint(p);assert ok
 av=[g.axis.x,g.axis.y,g.axis.z];d=[p.x-g.origin.x,p.y-g.origin.y,p.z-g.origin.z];ax=sum(av[i]*d[i] for i in range(3));r=[d[i]-ax*av[i] for i in range(3)]
 if sum(r[i]*[n.x,n.y,n.z][i] for i in range(3))>=-1e-8:continue
 bb=face.boundingBox;guards.append(box(bb.minPoint.x*10-1,-bb.maxPoint.y*10-1,bb.minPoint.z*10-1,bb.maxPoint.x*10+1,-bb.minPoint.y*10+1,bb.maxPoint.z*10+1))
attempts=[]
for side,x in [('L',34.4),('R',215.6)]:
 # board long axis points inward: left +X, right -X
 if side=='L':pocket=box(x-4.5,.75,-4.3,x+28.5,9.25,3.3);wire=box(x+26,2,-1,x+40,8,3.3)
 else:pocket=box(x-28.5,.75,-4.3,x+4.5,9.25,3.3);wire=box(x-40,2,-1,x-26,8,3.3)
 cut=tbm.copy(floor);assert tbm.booleanOperation(cut,tbm.copy(pocket),D);assert tbm.booleanOperation(cut,tbm.copy(wire),D)
 losses=[inter(floor,g)-inter(cut,g) for g in guards if inter(floor,g)-inter(cut,g)>.001]
 collisions=[]
 for o,b in parts:
  if b.name=='Floor_A':continue
  v=inter(pocket,b)+inter(wire,b)
  if v>.001:collisions.append({'body':o.fullPathName+' | '+b.name,'mm3':v})
 attempts.append({'side':side,'station':[x,8],'guard_losses_mm3':losses,'collisions':collisions})
report={'status':'ruby_at_legacy_tcrt_corner_preflight','version':127,'attempts':attempts,'source_unchanged':True,'scope':'Read only; no move/apply/save'}
Path(RESULT_PREFIX+'.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(report,ensure_ascii=False))

