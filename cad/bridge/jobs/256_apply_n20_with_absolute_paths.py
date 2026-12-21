# NEW256 after 255 stopped at a file-path guard BEFORE any CAD change.
# Apply ONLY the independently checked N20 minus Floor_A repair; save new revision.
# Never replay this job, overwrite v118 exports, or reset done-state.
import hashlib
import json
from pathlib import Path
import traceback
import adsk.core
import adsk.fusion

app = adsk.core.Application.get()
pre = json.loads(Path(RESULT_PREFIX).with_name('253_inspect_v118_before_n20_edit.json').read_text(encoding='utf-8'))
export = json.loads(Path(RESULT_PREFIX).with_name('254_export_native_n20_candidate.json').read_text(encoding='utf-8'))
checked = json.loads(Path(RESULT_PREFIX).with_name('254_candidate_mesh_validation.json').read_text(encoding='utf-8'))
assert pre['status'] == 'inspection_passed_source_v118_unchanged_no_edit_or_save'
assert export['status'] == 'native_candidate_exported_source_unchanged' and checked['status'] == 'passed'
def repo_path(value):
    project = Path(REPO_CAD).resolve().parent
    path = Path(value)
    path = (path if path.is_absolute() else project/path).resolve()
    assert path.is_relative_to(project), 'Candidate must remain inside this repository'
    return path

assert checked['raw_sha256'] == export['candidate_raw_sha256']
assert hashlib.sha256(repo_path(checked['raw_file']).read_bytes()).hexdigest() == checked['raw_sha256']
assert hashlib.sha256(repo_path(checked['print_file']).read_bytes()).hexdigest() == checked['print_sha256']
docs = [d for d in app.documents if d.dataFile and d.dataFile.name == 'autoDrommate chassis v1'
        and d.dataFile.versionNumber == 118]
assert len(docs) == 1
doc = docs[0]
assert doc.dataFile.latestVersion.versionNumber == 118
design = adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
TAG = 'n20_floor_clearance_256'
assert not doc.isModified and not design.attributes.itemByName('autoDrommate', TAG)
timeline = design.timeline
assert timeline.markerPosition == timeline.count == pre['timeline_count']
start = timeline.markerPosition
assert doc.activate()
tbm = adsk.fusion.TemporaryBRepManager.get()
DIF = adsk.fusion.BooleanTypes.DifferenceBooleanType
INT = adsk.fusion.BooleanTypes.IntersectionBooleanType
name = 'Brush_Motor_Holder_N20'


def parts():
    return [(o, b) for o in design.rootComponent.allOccurrences for b in o.bRepBodies if b.isSolid]


def bounds(body):
    k = body.boundingBox
    return [[round(k.minPoint.x*10, 5), round(k.maxPoint.x*10, 5)],
            [round(-k.maxPoint.y*10, 5), round(-k.minPoint.y*10, 5)],
            [round(k.minPoint.z*10, 5), round(k.maxPoint.z*10, 5)]]


def find(label):
    found = [(o, b) for o, b in parts() if b.name == label]
    assert len(found) == 1, label
    o, b = found[0]
    assert o.transform2.isEqualTo(adsk.core.Matrix3D.create())
    return o.component, b


def snapshot():
    return {o.fullPathName+' | '+b.name: (bounds(b), b.volume*1000, b.faces.count)
            for o, b in parts() if b.name != name}


def boolean(a, b, operation):
    assert tbm.booleanOperation(a, tbm.copy(b), operation)
    return a


assert len(parts()) == 383
c, holder = find(name)
_, floor = find('Floor_A')
expected = pre['n20_temporary_brep_candidate']
assert abs(holder.volume*1000-expected['before_mm3']) < .001
old_bounds = bounds(holder)
candidate = boolean(tbm.copy(holder), floor, DIF)
assert abs(candidate.volume*1000-expected['candidate_mm3']) < .001
before = snapshot()
assert len(before) == 382
package = Path(REPO_CAD)/'print_packages/v118_2026-12-15'
manifest = json.loads((package/'print_manifest.json').read_text(encoding='utf-8'))
for item in manifest['parts']:
    assert hashlib.sha256((package/item['file']).read_bytes()).hexdigest() == item['sha256']
report = {'status': 'preflight_passed', 'source_version': 118, 'planned_saved_version': 119,
          'changed_part': name, 'before_mm3': holder.volume*1000,
          'candidate_mm3': candidate.volume*1000, 'removed_mm3': expected['removed_mm3'],
          'bounds_project_mm': old_bounds, 'physical_fit': 'not tested', 'save_requested': False}


def write():
    Path(RESULT_PREFIX+'.json').write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')


try:
    base = c.features.baseFeatures.add()
    base.name = '256 Floor_A clearance tool for N20 only'
    base.startEdit()
    try:
        assert c.bRepBodies.add(tbm.copy(floor), base)
    finally:
        base.finishEdit()
    tools = adsk.core.ObjectCollection.create()
    for body in base.bodies:
        tools.add(body)
    assert tools.count == 1
    target = c.bRepBodies.itemByName(name)
    assert target
    settings = c.features.combineFeatures.createInput(target, tools)
    settings.operation = adsk.fusion.FeatureOperations.CutFeatureOperation
    settings.isKeepToolBodies = False
    feature = c.features.combineFeatures.add(settings)
    feature.name = '256 remove 0.12mm N20 overlap with Floor_A'
    assert feature.bodies.count == 1
    feature.bodies.item(0).name = name
    _, actual = find(name)
    assert actual.lumps.count == 1 and bounds(actual) == old_bounds
    assert abs(actual.volume*1000-expected['candidate_mm3']) < .001
    symmetric = boolean(tbm.copy(actual), candidate, DIF).volume*1000 + boolean(tbm.copy(candidate), actual, DIF).volume*1000
    assert symmetric < .001
    assert boolean(tbm.copy(actual), floor, INT).volume*1000 < .001
    after = snapshot()
    assert len(parts()) == 383 and set(before) == set(after)
    for key, a in before.items():
        b = after[key]
        assert a[0] == b[0] and abs(a[1]-b[1]) < .001 and a[2] == b[2], key
    assert timeline.markerPosition == timeline.count == start+2
    design.attributes.add('autoDrommate', TAG,
                          'N20 only minus Floor_A; removed 30.6024mm3 below z5; axes/bounds unchanged; preflight253/254')
    report.update({'status': 'validated_before_save', 'unrelated_solids_unchanged': 382,
                   'total_solids': 383, 'timeline_before': start, 'timeline_after': timeline.count,
                   'floor_intersection_after_mm3': 0., 'native_candidate_difference_mm3': symmetric})
    write()
    assert doc.save('N20 holder: remove 0.12mm overlap with Floor_A only; preserve motor/bolt axes and other 382 solids (256)')
    report['save_requested'] = True
    report['status'] = 'validated_save_requested_wait_for_version_verification'
    write()
    print(json.dumps(report, ensure_ascii=False))
except Exception:
    report['error'] = traceback.format_exc()
    if not report['save_requested']:
        try:
            attribute = design.attributes.itemByName('autoDrommate', TAG)
            if attribute:
                attribute.deleteMe()
            if timeline.count > start:
                timeline.markerPosition = start
                timeline.deleteAllAfterMarker()
            report['rollback'] = 'Restored pre-256 feature timeline; no save requested'
        except Exception:
            report['rollback_error'] = traceback.format_exc()
    report['status'] = 'failed_requires_inspection_no_replay'
    write()
    raise
