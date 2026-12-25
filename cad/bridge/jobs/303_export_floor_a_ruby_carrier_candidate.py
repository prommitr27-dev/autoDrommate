import json,hashlib
from pathlib import Path
import adsk.core,adsk.fusion
app=adsk.core.Application.get();docs=[d for d in app.documents if d.dataFile and d.dataFile.name=='autoDrommate chassis v1'];assert len(docs)==1
doc=docs[0];assert doc.dataFile.versionNumber==doc.dataFile.latestVersion.versionNumber==126
design=adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'));assert design.timeline.count==design.timeline.markerPosition==1025
parts=[(o,b) for o in design.rootComponent.allOccurrences for b in o.bRepBodies if b.isSolid];assert len(parts)==378
floor=next(b for o,b in parts if b.name=='Floor_A')
tbm=adsk.fusion.TemporaryBRepManager.get();D=adsk.fusion.BooleanTypes.DifferenceBooleanType;U=adsk.fusion.BooleanTypes.UnionBooleanType;I=adsk.fusion.BooleanTypes.IntersectionBooleanType
P=lambda x,y,z:adsk.core.Point3D.create(x/10,-y/10,z/10);V=adsk.core.Vector3D.create
def box(x0,y0,z0,x1,y1,z1):return tbm.createBox(adsk.core.OrientedBoundingBox3D.create(P((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),V(1,0,0),V(0,1,0),(x1-x0)/10,(y1-y0)/10,(z1-z0)/10))
def op(a,b,k):assert tbm.booleanOperation(a,tbm.copy(b),k);return a
def inter(a,b):
 if not a.boundingBox.intersects(b.boundingBox):return 0.
 c=tbm.copy(a);assert tbm.booleanOperation(c,tbm.copy(b),I);return max(0.,c.volume*1000)
# Correct rotated pockets from preflight302.
regions=[('L',49.0,.75,82.0,9.25),('R',164.0,.75,197.0,9.25)]
candidate=tbm.copy(floor);carriers=[]
for side,x0,y0,x1,y1 in regions:
 op(candidate,box(x0,y0,-4.3,x1,y1,3.3),D)
 # Edge carrier: two long side rails, shallow end stops, and cable-side guide.
 rail_a=box(x0,y0-0.35,-4.5,x1,y0+1.25,1.8)
 rail_b=box(x0,y1-1.25,-4.5,x1,y1+0.35,1.8)
 end_a=box(x0,y0+1.25,-4.5,x0+1.6,y1-1.25,1.8)
 end_b=box(x1-1.6,y0+1.25,-4.5,x1,y1-1.25,1.8)
 guide=box((x1-2 if side=='L' else x0),y0+1.25,-1.0,(x1+12 if side=='L' else x0+2),y1-1.25,1.8)
 for s in [rail_a,rail_b,end_a,end_b,guide]:
  op(candidate,s,U); carriers.append(s)
# Compare against every non-Floor body.
collisions=[]
for o,b in parts:
 if b.name=='Floor_A':continue
 v=inter(candidate,b)
 if v>.001:collisions.append({'body':o.fullPathName+' | '+b.name,'mm3':v})
assert not collisions,collisions
state=[doc.isModified,design.timeline.count,design.timeline.markerPosition]
# Export temp local candidate and carrier preview.
outdir=Path(REPO_CAD)/'print_candidates/Floor_A_Ruby_Carrier_2026-12-25';assert not outdir.exists();outdir.mkdir(parents=True)
temporary=None;camera=app.activeViewport.camera
try:
 temporary=app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType);target=adsk.fusion.Design.cast(temporary.products.itemByProductType('DesignProductType'));target.designType=adsk.fusion.DesignTypes.ParametricDesignType
 bf=target.rootComponent.features.baseFeatures.add();bf.startEdit()
 try:assert target.rootComponent.bRepBodies.add(tbm.copy(candidate),bf)
 finally:bf.finishEdit()
 body=bf.bodies.item(0);body.name='Floor_A_Ruby_Carrier_v126_TEST'
 stl=outdir/'Floor_A_Ruby_Carrier_v126_TEST.stl';opt=target.exportManager.createSTLExportOptions(body,str(stl));opt.unitType=adsk.fusion.DistanceUnits.MillimeterDistanceUnits;opt.meshRefinement=adsk.fusion.MeshRefinementSettings.MeshRefinementHigh;opt.sendToPrintUtility=False;assert target.exportManager.execute(opt)
 f3d=outdir/'Floor_A_Ruby_Carrier_v126_TEST.f3d';assert target.exportManager.execute(target.exportManager.createFusionArchiveExportOptions(str(f3d),target.rootComponent))
finally:
 if temporary:temporary.close(False)
 doc.activate();app.activeViewport.camera=camera;app.activeViewport.refresh()
# Source immutable check.
assert state==[doc.isModified,design.timeline.count,design.timeline.markerPosition]
report={'status':'floor_a_ruby_carrier_candidate_exported','source_version':126,'source_state_before_after':state,'source_solids':378,'source_unchanged':True,'candidate_bounds_robot_mm':[[candidate.boundingBox.minPoint.x*10,candidate.boundingBox.maxPoint.x*10],[-candidate.boundingBox.maxPoint.y*10,-candidate.boundingBox.minPoint.y*10],[candidate.boundingBox.minPoint.z*10,candidate.boundingBox.maxPoint.z*10]],'candidate_volume_mm3':candidate.volume*1000,'collision_checks':'all other native solids zero intersection','carrier_method':'edge rails/end stops/cable guide integrated into a temporary Floor_A copy; no new holes or source edits','files':[str(stl),str(f3d)],'release':'TEST CANDIDATE; inspect/print only after reviewing carrier fit. Source CAD not saved.'}
Path(RESULT_PREFIX+'.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(report,ensure_ascii=False))
