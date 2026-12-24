# New283: apply validated five-part cleanup; preserve every unrelated solid and user's show-all view.
import hashlib
import importlib.util
import json
from pathlib import Path
import traceback
import adsk.core
import adsk.fusion
app=adsk.core.Application.get()
pre=json.loads(Path(RESULT_PREFIX).with_name('282_preflight_cleanup_catalog_aliases.json').read_text(encoding='utf-8'))
check_path=Path(RESULT_PREFIX).with_name('282_cleanup_mesh_envelope_validation.json')
assert hashlib.sha256(check_path.read_bytes()).hexdigest()=='fe4b969e1471b66c8d687aff3fb0b0e68f2cd7d2bfaa7f27d3299676975ba81f'
check=json.loads(check_path.read_text(encoding='utf-8'))
assert pre['status']=='obsolete_cleanup_candidates_exported_source123_unchanged'
assert check['status'] in ['passed','passed_with_tessellation_diagnostics'] and check['source_hashes_unchanged'] and not check['failures']
assert set(check['parts'])==set(pre['parts'])
for name,p in check['parts'].items():
    assert hashlib.sha256(Path(p['raw_file']).read_bytes()).hexdigest()==p['raw_sha256']==pre['parts'][name]['raw_sha256']
    assert hashlib.sha256(Path(p['print_file']).read_bytes()).hexdigest()==p['print_sha256']
helper_path=Path(REPO_CAD)/'bridge/helpers/retired_hole_cleanup.py'
assert hashlib.sha256(helper_path.read_bytes()).hexdigest()==pre['helper_sha256']
module_spec=importlib.util.spec_from_file_location('retired_cleanup283',helper_path)
helper=importlib.util.module_from_spec(module_spec);module_spec.loader.exec_module(helper)
doc=app.activeDocument;assert doc and doc.dataFile and doc.dataFile.name=='autoDrommate chassis v1'
assert doc.dataFile.versionNumber==doc.dataFile.latestVersion.versionNumber==123 and doc.isModified==pre['source_state'][0]
design=adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
tl=design.timeline;assert tl.count==tl.markerPosition==999;start=tl.count
TAG='retired_hole_cleanup_283';assert not design.attributes.itemByName('autoDrommate',TAG)
def parts():return [(o,b) for o in design.rootComponent.allOccurrences for b in o.bRepBodies if b.isSolid]
def snapshot():return {o.fullPathName+' | '+b.name:[helper.bounds(b),round(b.volume*1000,6),b.faces.count,o.isLightBulbOn,b.isLightBulbOn] for o,b in parts()}
def find(name):
    found=[(o,b) for o,b in parts() if b.name==name];assert len(found)==1,name
    return found[0]
assert len(parts())==378 and snapshot()==pre['source_snapshot']
camera=app.activeViewport.camera
tools=helper.build(app,doc,design)
assert snapshot()==pre['source_snapshot'] and doc.isModified==pre['source_state'][0]
for name,p in tools['spec'].items():
    assert abs(p['candidate_mm3']-pre['parts'][name]['candidate_mm3'])<.001
    assert p['bounds_robot_mm']==pre['parts'][name]['bounds_robot_mm']
tbm=adsk.fusion.TemporaryBRepManager.get();DIF=adsk.fusion.BooleanTypes.DifferenceBooleanType
def difference(a,b):
    q=tbm.copy(a);assert tbm.booleanOperation(q,tbm.copy(b),DIF);return max(0.,q.volume*1000)
before=snapshot();changed_keys={find(n)[0].fullPathName+' | '+n for n in tools['candidates']}
expected_steps=sum(2*(int(bool(tools['joins'][n]))+int(bool(tools['cuts'][n]))) for n in tools['candidates'])
report={'status':'validated_before_apply','source_version':123,'planned_saved_version':124,'save_requested':False,
        'part_names':list(tools['candidates']),'protected_functional_surfaces':sum(len(p['protected_voids']) for p in pre['parts'].values()),
        'retired_holes':14,'mesh_acceptance_status':check['status'],'display_all_preserved':True}
def write():Path(RESULT_PREFIX+'.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def combine(name,items,operation,label):
    if not items:return
    o,b=find(name);c=o.component;style=(b.appearance,b.material,b.isLightBulbOn,o.isLightBulbOn)
    bf=c.features.baseFeatures.add();bf.name=label+' tools';bf.startEdit()
    try:
        for item in items:assert c.bRepBodies.add(tbm.copy(item),bf)
    finally:bf.finishEdit()
    collection=adsk.core.ObjectCollection.create()
    for body in bf.bodies:collection.add(body)
    assert collection.count>0
    settings=c.features.combineFeatures.createInput(c.bRepBodies.itemByName(name),collection)
    settings.operation=operation;settings.isKeepToolBodies=False
    feature=c.features.combineFeatures.add(settings);feature.name=label
    assert feature.bodies.count==1
    actual=feature.bodies.item(0);actual.name=name
    actual.appearance=style[0];actual.material=style[1];actual.isLightBulbOn=style[2];o.isLightBulbOn=style[3]
    assert feature.healthState!=adsk.fusion.FeatureHealthStates.ErrorFeatureHealthState
try:
    for name in tools['candidates']:
        combine(name,tools['joins'][name],adsk.fusion.FeatureOperations.JoinFeatureOperation,'283 fill retired holes on '+name)
        combine(name,tools['cuts'][name],adsk.fusion.FeatureOperations.CutFeatureOperation,'283 remove old plug protrusions and witness caps on '+name)
        actual=find(name)[1];expected=tools['candidates'][name]
        assert actual.lumps.count==1 and helper.bounds(actual)==pre['parts'][name]['bounds_robot_mm']
        assert abs(actual.volume*1000-pre['parts'][name]['candidate_mm3'])<.001
        assert difference(actual,expected)+difference(expected,actual)<.001
    after=snapshot();assert len(parts())==378 and set(before)==set(after)
    assert all(after[k]==v for k,v in before.items() if k not in changed_keys)
    assert len(before)-len(changed_keys)==373
    assert tl.count==tl.markerPosition==start+expected_steps
    design.attributes.add('autoDrommate',TAG,'Joo authorized all confirmed obsolete-hole cleanup for Drawing;14holes on4parts plus witness caps/Floor_B flush;180functional void surfaces preserved;no automatic reprint.')
    app.activeViewport.camera=camera;app.activeViewport.refresh()
    report.update(status='validated_before_save',timeline_before=start,timeline_after=tl.count,
                  changed_solids=5,unchanged_other_solids=373,total_solids=378,
                  parts={n:{'volume_mm3':find(n)[1].volume*1000,'faces':find(n)[1].faces.count,'bounds_robot_mm':helper.bounds(find(n)[1])} for n in tools['candidates']})
    write()
    assert doc.save('Clean14retired holes and incomplete fills; preserve180functional hole surfaces;flush witness caps on5parts for Drawing; no reprint needed solely for cleanup (283)')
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
            report['rollback']='Removed only new283 features; original123 geometry/display retained; no save requested'
        except Exception:report['rollback_error']=traceback.format_exc()
    report['status']='failed_requires_inspection_no_replay';write();raise
