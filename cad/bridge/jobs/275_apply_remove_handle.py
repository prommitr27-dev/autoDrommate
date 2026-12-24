# Apply only validated handle removal/roof repair. Preserve user's show-all display.
import hashlib
import json
from pathlib import Path
import traceback
import adsk.core
import adsk.fusion
app=adsk.core.Application.get()
pre=json.loads(Path(RESULT_PREFIX).with_name('273_preflight_remove_handle.json').read_text(encoding='utf-8'))
shown=json.loads(Path(RESULT_PREFIX).with_name('274_show_all_existing_parts.json').read_text(encoding='utf-8'))
check=json.loads(Path(RESULT_PREFIX).with_name('273_no_handle_mesh_validation.json').read_text(encoding='utf-8'))
assert pre['status']=='no_handle_candidate_exported_source122_unchanged' and check['status']=='passed'
assert shown['status']=='all_existing_parts_shown_geometry_unchanged'
assert hashlib.sha256(Path(check['raw_file']).read_bytes()).hexdigest()==check['raw_sha256']==pre['raw_sha256']
assert hashlib.sha256(Path(check['print_file']).read_bytes()).hexdigest()==check['print_sha256']
doc=app.activeDocument;assert doc and doc.dataFile and doc.dataFile.name=='autoDrommate chassis v1'
assert doc.dataFile.versionNumber==doc.dataFile.latestVersion.versionNumber==122 and doc.isModified==shown['source_state'][0]
design=adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
root=design.rootComponent;tl=design.timeline;assert tl.count==tl.markerPosition==992
TAG='remove_top_handle_275';assert not design.attributes.itemByName('autoDrommate',TAG)
start=tl.count;camera=app.activeViewport.camera
tbm=adsk.fusion.TemporaryBRepManager.get();UNI=adsk.fusion.BooleanTypes.UnionBooleanType;DIF=adsk.fusion.BooleanTypes.DifferenceBooleanType
M=lambda x,y,z:adsk.core.Point3D.create(x/10,-y/10,z/10)
def parts():return [(o,b) for o in root.allOccurrences for b in o.bRepBodies if b.isSolid]
def bounds(b):
    a=b.boundingBox
    return [[round(a.minPoint.x*10,6),round(a.maxPoint.x*10,6)],
            [round(-a.maxPoint.y*10,6),round(-a.minPoint.y*10,6)],
            [round(a.minPoint.z*10,6),round(a.maxPoint.z*10,6)]]
def snapshot():return {o.fullPathName+' | '+b.name:[bounds(b),round(b.volume*1000,6),b.faces.count,o.isLightBulbOn,b.isLightBulbOn] for o,b in parts()}
def find(name):
    found=[(o,b) for o,b in parts() if b.name==name];assert len(found)==1,name
    o,b=found[0];assert o.transform2.isEqualTo(adsk.core.Matrix3D.create());return o,b
def op(a,b,kind):assert tbm.booleanOperation(a,tbm.copy(b),kind);return a
assert len(parts())==383 and snapshot()==shown['source_snapshot']
o,cover=find('Cover_Rear');c=o.component;key=o.fullPathName+' | Cover_Rear'
style=(cover.appearance,cover.material,cover.isLightBulbOn,o.isLightBulbOn)
expected=tbm.copy(cover);plugs=[]
for x,y in pre['spec']['hole_xy_mm']:
    p=tbm.createCylinderOrCone(M(x,y,112.6),.161,M(x,y,115),.161)
    assert p;plugs.append(p);op(expected,p,UNI)
report={'status':'validated_before_apply','source_version':122,'planned_saved_version':123,
        'save_requested':False,'spec':pre['spec']}
def write():Path(RESULT_PREFIX+'.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
try:
    bf=c.features.baseFeatures.add();bf.name='275 fill2former handle holes flush with roof';bf.startEdit()
    try:
        for p in plugs:assert c.bRepBodies.add(tbm.copy(p),bf)
    finally:bf.finishEdit()
    tools=adsk.core.ObjectCollection.create()
    for b in bf.bodies:tools.add(b)
    assert tools.count==2
    ci=c.features.combineFeatures.createInput(c.bRepBodies.itemByName('Cover_Rear'),tools)
    ci.operation=adsk.fusion.FeatureOperations.JoinFeatureOperation;ci.isKeepToolBodies=False
    f=c.features.combineFeatures.add(ci);f.name='275 close two former Top_Handle holes';assert f.bodies.count==1
    actual=f.bodies.item(0);actual.name='Cover_Rear'
    actual.appearance=style[0];actual.material=style[1];actual.isLightBulbOn=style[2];o.isLightBulbOn=style[3]
    assert actual.lumps.count==1 and bounds(actual)==pre['bounds_robot_mm']
    assert abs(actual.volume*1000-pre['candidate_mm3'])<.001
    assert op(tbm.copy(actual),expected,DIF).volume*1000+op(tbm.copy(expected),actual,DIF).volume*1000<.001
    for name in pre['spec']['removed_dummy_names']:
        occ,b=find(name);native=b.nativeObject or b
        f=occ.component.features.removeFeatures.add(native);assert f
        f.name='275 remove obsolete handle fastener '+name
    handle_occ,_=find('Top_Handle');f=root.features.removeFeatures.add(handle_occ);assert f
    f.name='275 remove Top_Handle occurrence per Joo'
    after=snapshot()
    removed=set(pre['removed_keys'])
    assert len(parts())==378 and set(after)==set(shown['source_snapshot'])-removed
    assert all(after[k]==v for k,v in shown['source_snapshot'].items() if k not in removed and k!=key)
    assert all(row[3:]==[True,True] for row in after.values())
    assert not [occ for occ in root.allOccurrences if occ.component.name=='Top_Handle v1']
    assert tl.count==tl.markerPosition==start+7
    design.attributes.add('autoDrommate',TAG,'Joo removed handle: remove occurrence+4dummy fasteners, fill2D3.2 holes at86/164,192 flush z112.6..115;32print parts;show all preserved.')
    app.activeViewport.camera=camera;app.activeViewport.refresh()
    report.update(status='validated_before_save',timeline_before=start,timeline_after=tl.count,
                  solids=378,unchanged_other_solids=377,removed_body_count=5,
                  all_remaining_parts_shown=True,added_cover_mm3=pre['added_mm3'])
    write()
    assert doc.save('Remove Top_Handle and4obsolete dummy fasteners; fill2roof holes flush, preserve all other geometry and show-all display (275)')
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
            report['rollback']='Removed only new275 features; original122 geometry and show-all state retained; no save requested'
        except Exception:report['rollback_error']=traceback.format_exc()
    report['status']='failed_requires_inspection_no_replay';write();raise
