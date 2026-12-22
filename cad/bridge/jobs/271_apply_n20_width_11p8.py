# New271: apply only independently validated0.4-total channel widening; preserve all other work.
import hashlib
import json
from pathlib import Path
import traceback
import adsk.core
import adsk.fusion
app=adsk.core.Application.get()
pre=json.loads(Path(RESULT_PREFIX).with_name('270_preflight_n20_actual_mounts.json').read_text(encoding='utf-8'))
check=json.loads(Path(RESULT_PREFIX).with_name('270_n20_candidate_mesh_validation.json').read_text(encoding='utf-8'))
assert pre['status']=='candidate_exported_source121_unchanged' and check['status']=='passed'
assert hashlib.sha256(Path(check['raw_file']).read_bytes()).hexdigest()==check['raw_sha256']==pre['raw_sha256']
assert hashlib.sha256(Path(check['print_file']).read_bytes()).hexdigest()==check['print_sha256']
docs=[d for d in app.documents if d.dataFile and d.dataFile.name=='autoDrommate chassis v1' and d.dataFile.versionNumber==121]
assert len(docs)==1
doc=docs[0];assert doc.dataFile.latestVersion.versionNumber==121 and doc.isModified==pre['source_state'][0]
assert app.activeDocument==doc
design=adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
TAG='n20_channel_width11p8_271';assert not design.attributes.itemByName('autoDrommate',TAG)
tl=design.timeline;assert tl.count==tl.markerPosition==990
start=tl.count;camera=app.activeViewport.camera
tbm=adsk.fusion.TemporaryBRepManager.get();DIF=adsk.fusion.BooleanTypes.DifferenceBooleanType;INT=adsk.fusion.BooleanTypes.IntersectionBooleanType
M=lambda x,y,z:adsk.core.Point3D.create(x/10,-y/10,z/10);V=adsk.core.Vector3D.create
NAME='Brush_Motor_Holder_N20'
def parts():return [(o,b) for o in design.rootComponent.allOccurrences for b in o.bRepBodies if b.isSolid]
def bounds(b):
    bb=b.boundingBox
    return [[round(bb.minPoint.x*10,6),round(bb.maxPoint.x*10,6)],
            [round(-bb.maxPoint.y*10,6),round(-bb.minPoint.y*10,6)],
            [round(bb.minPoint.z*10,6),round(bb.maxPoint.z*10,6)]]
def snapshot():return {o.fullPathName+' | '+b.name:[bounds(b),round(b.volume*1000,6),b.faces.count,o.isLightBulbOn,b.isLightBulbOn] for o,b in parts()}
def find(name):
    found=[(o,b) for o,b in parts() if b.name==name];assert len(found)==1
    o,b=found[0];assert o.transform2.isEqualTo(adsk.core.Matrix3D.create());return o,b
def op(a,b,kind):assert tbm.booleanOperation(a,tbm.copy(b),kind);return a
assert len(parts())==383 and snapshot()==pre['source_snapshot']
o,body=find(NAME);key=o.fullPathName+' | '+NAME;c=o.component
appearance,material,body_on,occ_on=body.appearance,body.material,body.isLightBulbOn,o.isLightBulbOn
x0,y0,z0,x1,y1,z1=pre['spec']['cut_box_robot_mm']
tool=tbm.createBox(adsk.core.OrientedBoundingBox3D.create(M((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),V(1,0,0),V(0,1,0),(x1-x0)/10,(y1-y0)/10,(z1-z0)/10))
expected=op(tbm.copy(body),tool,DIF)
report={'status':'validated_before_apply','source_version':121,'planned_saved_version':122,
        'save_requested':False,'spec':pre['spec'],'candidate_mm3':pre['candidate_mm3']}
def write():Path(RESULT_PREFIX+'.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
try:
    bf=c.features.baseFeatures.add();bf.name='271 N20 width11.8 cut tool';bf.startEdit()
    try:assert c.bRepBodies.add(tbm.copy(tool),bf)
    finally:bf.finishEdit()
    tools=adsk.core.ObjectCollection.create()
    for b in bf.bodies:tools.add(b)
    assert tools.count==1
    ci=c.features.combineFeatures.createInput(c.bRepBodies.itemByName(NAME),tools)
    ci.operation=adsk.fusion.FeatureOperations.CutFeatureOperation;ci.isKeepToolBodies=False
    feature=c.features.combineFeatures.add(ci);feature.name='271 widen N20 channel0.4 total keep floor and axis'
    assert feature.bodies.count==1
    actual=feature.bodies.item(0);actual.name=NAME
    actual.appearance=appearance;actual.material=material;actual.isLightBulbOn=body_on;o.isLightBulbOn=occ_on
    assert actual.lumps.count==1 and bounds(actual)==pre['bounds_robot_mm']
    assert abs(actual.volume*1000-pre['candidate_mm3'])<.001
    assert op(tbm.copy(actual),expected,DIF).volume*1000+op(tbm.copy(expected),actual,DIF).volume*1000<.001
    assert op(tbm.copy(actual),find('Floor_A')[1],INT).volume*1000<.001
    after=snapshot();assert set(after)==set(pre['source_snapshot']) and len(parts())==383
    assert all(after[k]==v for k,v in pre['source_snapshot'].items() if k!=key)
    assert tl.count==tl.markerPosition==start+2
    design.attributes.add('autoDrommate',TAG,'Joo requested0.4mm total widening:11.4 to11.8; height9.9, floor/shaft axis/mounts unchanged. Trial physical fit pending.')
    app.activeViewport.camera=camera;app.activeViewport.refresh()
    report.update(status='validated_before_save',timeline_before=start,timeline_after=tl.count,
                  unrelated_solids_unchanged=382,display_preserved=True,total_solids=383,source_modified_preserved_until_save=pre['source_state'][0])
    write()
    assert doc.save('Widen N20 motor channel11.4 to11.8mm per Joo0.4 total after tight physical fit; keep height/floor/mounts/axis (271)')
    report.update(save_requested=True,status='validated_save_requested_wait_for_version_verification');write()
    print(json.dumps(report,ensure_ascii=False))
except Exception:
    report['error']=traceback.format_exc()
    if not report['save_requested']:
        try:
            attr=design.attributes.itemByName('autoDrommate',TAG)
            if attr:attr.deleteMe()
            if tl.count>start:tl.markerPosition=start;tl.deleteAllAfterMarker()
            app.activeViewport.camera=camera
            report['rollback']='Removed only new271 features; no save requested'
        except Exception:report['rollback_error']=traceback.format_exc()
    report['status']='failed_requires_inspection_no_replay';write();raise
