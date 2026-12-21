# Verify saved NEW revision and export ONLY the changed N20; no CAD edits/save.
import hashlib
import json
from pathlib import Path
import time
import adsk.core
import adsk.fusion

app = adsk.core.Application.get()
applied = json.loads(Path(RESULT_PREFIX).with_name('256_apply_n20_with_absolute_paths.json').read_text(encoding='utf-8'))
assert applied['status'] == 'validated_save_requested_wait_for_version_verification' and applied['save_requested']
doc = None
for _ in range(30):
    docs = [d for d in app.documents if d.dataFile and d.dataFile.name == 'autoDrommate chassis v1'
            and d.dataFile.versionNumber == 119 and not d.isModified]
    if len(docs) == 1:
        doc = docs[0]
        break
    adsk.doEvents()
    time.sleep(1)
assert doc, 'Save not verified yet; inspect current state instead of replaying this job'
assert doc.dataFile.latestVersion.versionNumber == 119
design = adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
assert design.attributes.itemByName('autoDrommate', 'n20_floor_clearance_256')
assert design.timeline.count == design.timeline.markerPosition == applied['timeline_after']
state = (doc.isModified, design.timeline.count, design.timeline.markerPosition)
parts = [(o, b) for o in design.rootComponent.allOccurrences for b in o.bRepBodies if b.isSolid]
assert len(parts) == 383


def find(name):
    matches = [(o, b) for o, b in parts if b.name == name]
    assert len(matches) == 1, name
    o, b = matches[0]
    assert o.transform2.isEqualTo(adsk.core.Matrix3D.create())
    return b


before = [(o.fullPathName, b.name, b.volume, b.faces.count) for o, b in parts]
base = Path(REPO_CAD)/'print_packages/v118_2026-12-15'
native = json.loads((base/'fusion_export_manifest.json').read_text(encoding='utf-8'))
manifest = json.loads((base/'print_manifest.json').read_text(encoding='utf-8'))
reused = []
name = 'Brush_Motor_Holder_N20'
for item in native['parts']:
    body = find(item['body'])
    assert body.lumps.count == 1
    if item['part'] != name:
        assert abs(body.volume*1000-item['brep_volume_mm3']) < .01 and body.faces.count == item['faces']
        p = next(p for p in manifest['parts'] if p['part'] == item['part'])
        assert hashlib.sha256((base/p['file']).read_bytes()).hexdigest() == p['sha256']
        reused.append({'part': item['part'], 'unchanged_file': '../v118_2026-12-15/'+p['file'], 'sha256': p['sha256']})
assert len(reused) == 32
body = find(name)
assert abs(body.volume*1000-applied['candidate_mm3']) < .001
tbm = adsk.fusion.TemporaryBRepManager.get()
cut = tbm.copy(body)
assert tbm.booleanOperation(cut, tbm.copy(find('Floor_A')), adsk.fusion.BooleanTypes.IntersectionBooleanType)
assert cut.volume*1000 < .001
out = Path(REPO_CAD)/'print_packages/v119_N20_clearance_2026-12-21'
assert not out.exists(), 'Do not overwrite an existing saved revision export'
(out/'_raw_fusion').mkdir(parents=True)
path = out/'_raw_fusion/Brush_Motor_Holder_N20.stl'
options = design.exportManager.createSTLExportOptions(body, str(path))
options.unitType = adsk.fusion.DistanceUnits.MillimeterDistanceUnits
options.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
options.sendToPrintUtility = False
assert design.exportManager.execute(options)
assert before == [(o.fullPathName, b.name, b.volume, b.faces.count) for o, b in parts]
assert state == (doc.isModified, design.timeline.count, design.timeline.markerPosition)
bridge = json.loads((Path.home()/'.claudebridge_done.json').read_text(encoding='utf-8'))
baseline = json.loads((Path(REPO_CAD)/'bridge/results/239_bridge_guard.json').read_text(encoding='utf-8'))['unchanged_original_state']
assert all(bridge.get(k) == v for k, v in baseline.items())
pending = [p.name for p in (Path(REPO_CAD)/'bridge/jobs').glob('*.py')
           if bridge.get(p.name) != hashlib.sha256(p.read_bytes()).hexdigest()]
assert not pending
bb = body.boundingBox
report = {'status': 'saved_v119_verified_changed_part_exported_needs_mesh_validation',
          'saved_version': 119, 'cloud_latest_version': doc.dataFile.latestVersion.versionNumber,
          'document_modified': doc.isModified, 'solid_count': 383,
          'timeline_count': design.timeline.count, 'changed_part': name,
          'brep_volume_mm3': body.volume*1000, 'brep_faces': body.faces.count, 'brep_lumps': body.lumps.count,
          'source_bounds_fusion_mm': [[bb.minPoint.x*10, bb.maxPoint.x*10],
              [bb.minPoint.y*10, bb.maxPoint.y*10], [bb.minPoint.z*10, bb.maxPoint.z*10]],
          'raw_file': str(path), 'raw_sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
          'base_package': '../v118_2026-12-15', 'unchanged_parts_reuse': reused,
          'pending_jobs': pending, 'old_bridge_baseline_unchanged': True,
          'release_scope': 'N20 delta only; physical fit and slicer review pending; M1 open'}
Path(RESULT_PREFIX+'.json').write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
(out/'native_export_manifest.json').write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
print(json.dumps({k: v for k, v in report.items() if k != 'unchanged_parts_reuse'}, ensure_ascii=False))
