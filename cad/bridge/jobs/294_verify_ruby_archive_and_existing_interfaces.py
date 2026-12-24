# Read-only verification before any chassis edit. Imports only a temporary local archive.
import hashlib
import json
from pathlib import Path
import adsk.core
import adsk.fusion
app=adsk.core.Application.get()
docs=[d for d in app.documents if d.name.startswith('autoDrommate chassis v1')]
assert len(docs)==1
source=docs[0]
design=adsk.fusion.Design.cast(source.products.itemByProductType('DesignProductType'))
assert design and design.timeline.count==design.timeline.markerPosition==1025
parts=[(o,b) for o in design.rootComponent.allOccurrences for b in o.bRepBodies if b.isSolid]
assert len(parts)==378
def snapshot():
    return {o.fullPathName+' | '+b.name:[b.volume,b.faces.count,o.isLightBulbOn,b.isLightBulbOn,
        [b.boundingBox.minPoint.x,b.boundingBox.minPoint.y,b.boundingBox.minPoint.z,
         b.boundingBox.maxPoint.x,b.boundingBox.maxPoint.y,b.boundingBox.maxPoint.z]] for o,b in parts}
before=snapshot()
state=[source.isModified,design.timeline.count,design.timeline.markerPosition]
names=['Floor_A','Brush_Head_Holder','Brush_Motor_Holder_N20','Skirt_FL','Skirt_FR']
bodies={name:next(b for o,b in parts if b.name==name) for name in names}
tbm=adsk.fusion.TemporaryBRepManager.get()
def intersection(a,b):
    if not a.boundingBox.intersects(b.boundingBox): return 0.
    c=tbm.copy(a)
    assert tbm.booleanOperation(c,tbm.copy(b),adsk.fusion.BooleanTypes.IntersectionBooleanType)
    return max(0.,c.volume*1000)
pairs=[('Floor_A','Brush_Head_Holder'),('Floor_A','Brush_Motor_Holder_N20'),
       ('Floor_A','Skirt_FL'),('Floor_A','Skirt_FR'),
       ('Brush_Head_Holder','Skirt_FL'),('Brush_Motor_Holder_N20','Skirt_FR')]
baseline=[{'parts':[a,b],'existing_intersection_mm3':intersection(bodies[a],bodies[b])} for a,b in pairs]
interfaces=[]
targets=[(38,16.5),(38,43.5),(216,17.5),(216,42.5)]
for name in names[:3]:
    for face in bodies[name].faces:
        cy=adsk.core.Cylinder.cast(face.geometry)
        co=adsk.core.Cone.cast(face.geometry)
        g=cy or co
        if not g or abs(abs(g.axis.z)-1)>1e-8: continue
        x,y=g.origin.x*10,-g.origin.y*10
        if not any(abs(x-a)<.001 and abs(y-b)<.001 for a,b in targets): continue
        bb=face.boundingBox
        interfaces.append({'part':name,'xy_robot_mm':[x,y],'type':g.objectType,
            'diameter_mm':cy.radius*20 if cy else None,
            'z_span_mm':[bb.minPoint.z*10,bb.maxPoint.z*10]})
receipt=json.loads(Path(REPO_CAD,'bridge/results/293_preflight_ruby_adjustable_trial.json').read_text(encoding='utf-8'))
archives=[]
camera=app.activeViewport.camera
temporary=None
try:
    for item in receipt['files']:
        if not item['f3d']: continue
        path=Path(item['f3d'])
        options=app.importManager.createFusionArchiveImportOptions(str(path))
        assert options
        options.isViewFit=False
        temporary=app.importManager.importToNewDocument(options)
        assert temporary
        target=adsk.fusion.Design.cast(temporary.products.itemByProductType('DesignProductType'))
        found=list(target.rootComponent.bRepBodies)
        found.extend(b for o in target.rootComponent.allOccurrences for b in o.bRepBodies)
        solids=[b for b in found if b.isSolid]
        assert len(solids)==1
        body=solids[0]
        assert abs(body.volume*1000-item['native_volume_mm3'])<1e-5
        bb=body.boundingBox
        dims=[(bb.maxPoint.x-bb.minPoint.x)*10,(bb.maxPoint.y-bb.minPoint.y)*10,(bb.maxPoint.z-bb.minPoint.z)*10]
        assert all(abs(a-b)<1e-5 for a,b in zip(dims,[14.9,38.4,15]))
        archives.append({'name':item['name'],'f3d':str(path),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
            'native_import_passed':True,'solid_count':len(solids),'size_mm':dims,'volume_mm3':body.volume*1000})
        temporary.close(False)
        temporary=None
finally:
    if temporary: temporary.close(False)
    source.activate()
    app.activeViewport.camera=camera
    app.activeViewport.refresh()
assert before==snapshot()
assert state==[source.isModified,design.timeline.count,design.timeline.markerPosition]
report={'status':'existing_interfaces_and_local_f3d_verified_read_only',
    'source_name':source.name,'source_state_before_after':state,'source_solids':len(parts),
    'source_geometry_visibility_unchanged':True,'original_interface_surfaces':interfaces,
    'existing_pair_intersections':baseline,'archives':archives,
    'scope':'No chassis geometry edit, source save, production apply, old-job replay, cloud project creation or print action'}
Path(RESULT_PREFIX+'.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(report,ensure_ascii=False))
