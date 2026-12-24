# Read-only descriptors for rotated Ruby layout search. No source edit/export mesh/save.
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
state=[doc.isModified,design.timeline.count,design.timeline.markerPosition]
before=[(o.fullPathName,b.name,b.volume,b.faces.count,o.isLightBulbOn,b.isLightBulbOn) for o,b in parts]
guards=[]
for occurrence,body in parts:
    if body.name not in ['Floor_A','Skirt_FL','Skirt_FR']: continue
    for face in body.faces:
        g=adsk.core.Cylinder.cast(face.geometry) or adsk.core.Cone.cast(face.geometry)
        if not g: continue
        p=face.pointOnFace
        ok,n=face.evaluator.getNormalAtPoint(p)
        assert ok
        axis=[g.axis.x,g.axis.y,g.axis.z]
        delta=[p.x-g.origin.x,p.y-g.origin.y,p.z-g.origin.z]
        axial=sum(a*b for a,b in zip(axis,delta))
        radial=[delta[i]-axial*axis[i] for i in range(3)]
        if sum(radial[i]*[n.x,n.y,n.z][i] for i in range(3))>=-1e-8: continue
        bb=face.boundingBox
        guards.append({'part':body.name,'type':g.objectType,
            'origin_robot_mm':[g.origin.x*10,-g.origin.y*10,g.origin.z*10],
            'axis_robot':[g.axis.x,-g.axis.y,g.axis.z],
            'face_bounds_robot_mm':[[bb.minPoint.x*10,bb.maxPoint.x*10],[-bb.maxPoint.y*10,-bb.minPoint.y*10],[bb.minPoint.z*10,bb.maxPoint.z*10]],
            'guard_bounds_robot_mm':[[bb.minPoint.x*10-1,bb.maxPoint.x*10+1],[-bb.maxPoint.y*10-1,-bb.minPoint.y*10+1],[bb.minPoint.z*10-1,bb.maxPoint.z*10+1]],
            'area_mm2':face.area*100})
assert before==[(o.fullPathName,b.name,b.volume,b.faces.count,o.isLightBulbOn,b.isLightBulbOn) for o,b in parts]
assert state==[doc.isModified,design.timeline.count,design.timeline.markerPosition]
report={'status':'ruby_original_interface_guards_read_only','version':126,'source_state':state,
    'source_unchanged':True,'guards':guards,
    'limits':'Boxes conservatively retain original curved interface and 1mm surrounding material. Intersecting a guard box in 2D is not by itself proof of material loss; native Boolean guards must decide. Do not treat body AABBs as filled solids.'}
Path(RESULT_PREFIX+'.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'status':report['status'],'guard_surfaces':len(guards),'source_state':state}))
