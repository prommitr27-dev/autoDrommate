# Read-only recovery/inspection after 252's temporary export failed.
# No temporary document, source feature, visibility change, export, or save.
import hashlib
import json
from pathlib import Path
import adsk.core
import adsk.fusion

app = adsk.core.Application.get()
documents = [{'name': d.name, 'version': d.dataFile.versionNumber if d.dataFile else None,
              'modified': d.isModified} for d in app.documents]
docs = [d for d in app.documents if d.dataFile and d.dataFile.name == 'autoDrommate chassis v1'
        and d.dataFile.versionNumber == 118]
assert len(docs) == 1, documents
doc = docs[0]
design = adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
assert design and not doc.isModified
assert design.attributes.itemByName('autoDrommate', 'print_contact_topology_250')
assert design.timeline.markerPosition == design.timeline.count
state = (doc.isModified, design.timeline.count, design.timeline.markerPosition)
parts = [(o, b) for o in design.rootComponent.allOccurrences for b in o.bRepBodies if b.isSolid]
assert len(parts) == 383
tbm = adsk.fusion.TemporaryBRepManager.get()
DIF = adsk.fusion.BooleanTypes.DifferenceBooleanType
INT = adsk.fusion.BooleanTypes.IntersectionBooleanType


def bounds(body):
    bb = body.boundingBox
    return [[round(bb.minPoint.x*10, 5), round(bb.maxPoint.x*10, 5)],
            [round(-bb.maxPoint.y*10, 5), round(-bb.minPoint.y*10, 5)],
            [round(bb.minPoint.z*10, 5), round(bb.maxPoint.z*10, 5)]]


def snapshot():
    return {o.fullPathName+' | '+b.name: (bounds(b), round(b.volume*1000, 5), b.faces.count)
            for o, b in parts}


def find(name):
    matches = [(o, b) for o, b in parts if b.name == name]
    assert len(matches) == 1, name
    o, b = matches[0]
    assert o.transform2.isEqualTo(adsk.core.Matrix3D.create())
    return b


def boolean(a, b, kind):
    assert tbm.booleanOperation(a, tbm.copy(b), kind)
    return a


before = snapshot()
package = Path(REPO_CAD)/'print_packages/v118_2026-12-15'
native = json.loads((package/'fusion_export_manifest.json').read_text(encoding='utf-8'))
manifest = json.loads((package/'print_manifest.json').read_text(encoding='utf-8'))
assert native['source_version'] == 118 and len(native['parts']) == len(manifest['parts']) == 33
verified = []
for item in native['parts']:
    b = find(item['body'])
    assert abs(b.volume*1000-item['brep_volume_mm3']) < .01 and b.faces.count == item['faces']
    assert b.lumps.count == 1
    verified.append(item['part'])
for item in manifest['parts']:
    assert hashlib.sha256((package/item['file']).read_bytes()).hexdigest() == item['sha256']
audit = json.loads((Path(REPO_CAD)/'review/v118_offline_clearance_2026-12-21.json').read_text(encoding='utf-8'))
native_pairs = []
for pair in audit['part_intersections']:
    a, b = [find(n) for n in pair['parts']]
    cut = boolean(tbm.copy(a), b, INT)
    volume = max(0., cut.volume*1000)
    native_pairs.append({'parts': pair['parts'], 'native_intersection_mm3': volume,
                         'bounds_project_mm': bounds(cut) if volume > .00001 else None,
                         'mesh_intersection_mm3': pair['intersection_mm3']})
holder, floor = find('Brush_Motor_Holder_N20'), find('Floor_A')
candidate = boolean(tbm.copy(holder), floor, DIF)
removed = boolean(tbm.copy(holder), candidate, DIF)
assert candidate.lumps.count == 1 and bounds(candidate) == bounds(holder)
assert boolean(tbm.copy(candidate), floor, INT).volume*1000 < .001
assert boolean(tbm.copy(candidate), holder, DIF).volume*1000 < .001
assert 30.4 < removed.volume*1000 < 30.8
r = bounds(removed)
assert 204.49 <= r[0][0] <= r[0][1] <= 225.01
assert 23.77 <= r[1][0] <= r[1][1] <= 36.23
assert 4.87 <= r[2][0] <= r[2][1] <= 5.001
bridge = json.loads((Path.home()/'.claudebridge_done.json').read_text(encoding='utf-8'))
baseline = json.loads((Path(REPO_CAD)/'bridge/results/239_bridge_guard.json').read_text(encoding='utf-8'))['unchanged_original_state']
assert all(bridge.get(k) == v for k, v in baseline.items()), 'Old done entries changed'
pending = [p.name for p in (Path(REPO_CAD)/'bridge/jobs').glob('*.py')
           if bridge.get(p.name) != hashlib.sha256(p.read_bytes()).hexdigest()]
assert not pending, pending
assert before == snapshot()
assert state == (doc.isModified, design.timeline.count, design.timeline.markerPosition)
selected = ['Floor_B', 'Brush_Adapter', 'Brush_Head_Holder']
report = {'status': 'inspection_passed_source_v118_unchanged_no_edit_or_save',
          'open_documents': documents, 'version': 118, 'document_modified': doc.isModified,
          'timeline_count': state[1], 'timeline_marker': state[2],
          'solid_count': len(parts), 'native_print_parts_match_manifest': verified,
          'original_33_stl_sha256_verified': True, 'old_bridge_baseline_unchanged': True,
          'pending_jobs': pending, 'native_intersections_for_7_mesh_flagged_pairs': native_pairs,
          'n20_temporary_brep_candidate': {'before_mm3': holder.volume*1000,
              'candidate_mm3': candidate.volume*1000, 'removed_mm3': removed.volume*1000,
              'removed_bounds_project_mm': r, 'bounds_project_mm': bounds(candidate),
              'lumps': candidate.lumps.count, 'floor_intersection_after_mm3': 0.,
              'persisted_to_design': False, 'exported': False},
          'selected_print_parts_unchanged': selected,
          'related_motor_bodies': [o.fullPathName+' | '+b.name for o, b in parts
                                   if 'N20' in o.fullPathName or 'N20' in b.name],
          'limitations': ['Read-only BRep inspection; no physical fit, tolerance or strength result.',
                         '252 failed only at exporting a temporary candidate; it was not replayed.',
                         'No native fix or new saved revision; M1 remains open.']}
Path(RESULT_PREFIX+'.json').write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
print(json.dumps(report, ensure_ascii=False))
