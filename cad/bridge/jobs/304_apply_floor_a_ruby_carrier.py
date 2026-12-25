import json,hashlib,traceback
from pathlib import Path
import adsk.core,adsk.fusion
app=adsk.core.Application.get();docs=[d for d in app.documents if d.dataFile and d.dataFile.name=='autoDrommate chassis v1'];assert len(docs)==1
doc=docs[0];assert doc.dataFile.versionNumber==doc.dataFile.latestVersion.versionNumber==126
design=adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'));assert design.timeline.count==design.timeline.markerPosition==1025
parts=[(o,b) for o in design.rootComponent.allOccurrences for b in o.bRepBodies if b.isSolid];assert len(parts)==378
fo=next((o,b) for o,b in parts if b.name=='Floor_A');occ,floor=fo;assert occ.transform2.isEqualTo(adsk.core.Matrix3D.create())
comp=occ.component
tbm=adsk.fusion.TemporaryBRepManager.get();D=adsk.fusion.BooleanTypes.DifferenceBooleanType;U=adsk.fusion.BooleanTypes.UnionBooleanType;I=adsk.fusion.BooleanTypes.IntersectionBooleanType
P=lambda x,y,z:adsk.core.Point3D.create(x/10,-y/10,z/10);V=adsk.core.Vector3D.create
def box(x0,y0,z0,x1,y1,z1):return tbm.createBox(adsk.core.OrientedBoundingBox3D.create(P((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),V(1,0,0),V(0,1,0),(x1-x0)/10,(y1-y0)/10,(z1-z0)/10))
def op(a,b,k):assert tbm.booleanOperation(a,tbm.copy(b),k);return a
def inter(a,b):
 if not a.boundingBox.intersects(b.boundingBox):return 0.
 c=tbm.copy(a);assert tbm.booleanOperation(c,tbm.copy(b),I);return max(0.,c.volume*1000)
def add_tool(shape,label):
 bf=comp.features.baseFeatures.add();bf.name=label;bf.startEdit()
 try:assert comp.bRepBodies.add(tbm.copy(shape),bf)
 finally:bf.finishEdit()
 assert bf.bodies.count==1;return bf.bodies.item(0)
def combine(tool,operation,label):
 inp=comp.features.combineFeatures.createInput(floor,adsk.core.ObjectCollection.create());inp.operation=operation;inp.isKeepToolBodies=False
 inp.toolBodies.add(tool);f=comp.features.combineFeatures.add(inp);f.name=label;return f
# non-floor snapshot to preserve
before={o.fullPathName+' | '+b.name:(b.volume,b.faces.count,b.isLightBulbOn,o.isLightBulbOn) for o,b in parts if b.name!='Floor_A'}
# cut correct rotated pockets
for side,x0,y0,x1,y1 in [('L',49,.75,82,9.25),('R',164,.75,197,9.25)]:
 for shape,label in [(box(x0,y0,-4.3,x1,y1,3.3),f'Ruby {side} pocket')]:
  tool=add_tool(shape,label);f=combine(tool,adsk.fusion.FeatureOperations.CutFeatureOperation,label+' cut');assert f.bodies.count==1
# add edge rails/end stops/cable guides
for side,x0,y0,x1,y1 in [('L',49,.75,82,9.25),('R',164,.75,197,9.25)]:
 shapes=[(box(x0,y0-.35,-4.5,x1,y0+1.25,1.8),'rail front'),(box(x0,y1-1.25,-4.5,x1,y1+.35,1.8),'rail rear'),(box(x0,y0+1.25,-4.5,x0+1.6,y1-1.25,1.8),'stop front'),(box(x1-1.6,y0+1.25,-4.5,x1,y1-1.25,1.8),'stop rear')]
 shapes.append((box(x1-2,y0+1.25,-1,x1+12,y1-1.25,1.8),'cable guide') if side=='L' else (box(x0-12,y0+1.25,-1,x0+2,y1-1.25,1.8),'cable guide'))
 for shape,label in shapes:
  tool=add_tool(shape,f'Ruby {side} {label}');f=combine(tool,adsk.fusion.FeatureOperations.JoinFeatureOperation,f'Ruby {side} {label} join');assert f.bodies.count==1
parts_after=[(o,b) for o in design.rootComponent.allOccurrences for b in o.bRepBodies if b.isSolid];floor=next(b for o,b in parts_after if b.name=='Floor_A')
collisions=[]
for o,b in parts_after:
 if b.name=='Floor_A':continue
 v=inter(floor,b)
 if v>.001:collisions.append({'body':o.fullPathName+' | '+b.name,'mm3':v})
assert not collisions,collisions
for o,b in parts_after:
 if b.name=='Floor_A':continue
 key=o.fullPathName+' | '+b.name
 if key in before:assert abs(b.volume-before[key][0])<1e-5 and b.faces.count==before[key][1] and b.isLightBulbOn==before[key][2] and o.isLightBulbOn==before[key][3]
assert floor.lumps.count==1
outdir=Path(REPO_CAD)/'cad/print_packages/v127_Ruby_carrier_2026-12-25';outdir.mkdir(parents=True,exist_ok=True);stl=outdir/'STL/01_Floor_A_Ruby_Carrier_v127.stl';stl.parent.mkdir(parents=True,exist_ok=True)
opt=design.exportManager.createSTLExportOptions(floor,str(stl));opt.unitType=adsk.fusion.DistanceUnits.MillimeterDistanceUnits;opt.meshRefinement=adsk.fusion.MeshRefinementSettings.MeshRefinementHigh;opt.sendToPrintUtility=False;assert design.exportManager.execute(opt)
report={'status':'floor_a_ruby_carrier_applied_validated_save_requested','source_version_before':126,'solid_count_before':378,'solid_count_after':len(parts_after),'timeline_after':design.timeline.count,'collisions':collisions,'other_solids_unchanged':True,'floor_bounds_robot_mm':[[floor.boundingBox.minPoint.x*10,floor.boundingBox.maxPoint.x*10],[-floor.boundingBox.maxPoint.y*10,-floor.boundingBox.minPoint.y*10],[floor.boundingBox.minPoint.z*10,floor.boundingBox.maxPoint.z*10]],'stl':str(stl),'sha256':hashlib.sha256(stl.read_bytes()).hexdigest()}
assert doc.save('Integrate Ruby edge carrier into Floor_A; preserve existing holes and other solids (304)')
report['saved_version']=doc.dataFile.versionNumber;report['latest_cloud']=doc.dataFile.latestVersion.versionNumber;report['document_modified']=doc.isModified;Path(RESULT_PREFIX+'.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(report,ensure_ascii=False))
