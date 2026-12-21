# New read-only preflight. Do not replay previous jobs or edit done-state.
# Export a temporary native candidate; never modify/save the source document.
import hashlib
import json
from pathlib import Path
import adsk.core
import adsk.fusion

app = adsk.core.Application.get()
docs = [d for d in app.documents if d.dataFile and
        d.dataFile.name == 'autoDrommate chassis v1' and d.dataFile.versionNumber == 118]
assert len(docs) == 1, 'Open original saved v118 before running this NEW job'
doc = docs[0]
design = adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
assert design and not doc.isModified
assert design.attributes.itemByName('autoDrommate', 'print_contact_topology_250')
assert design.timeline.markerPosition == design.timeline.count
root = design.rootComponent
state = (doc.isModified, design.timeline.count, design.timeline.markerPosition)
tbm = adsk.fusion.TemporaryBRepManager.get()
DIF = adsk.fusion.BooleanTypes.DifferenceBooleanType
INT = adsk.fusion.BooleanTypes.IntersectionBooleanType
parts = [(o, b) for o in root.allOccurrences for b in o.bRepBodies if b.isSolid]
assert len(parts) == 383


def bounds(body):
    k = body.boundingBox
    return [[round(k.minPoint.x*10, 5), round(k.maxPoint.x*10, 5)],
            [round(-k.maxPoint.y*10, 5), round(-k.minPoint.y*10, 5)],
            [round(k.minPoint.z*10, 5), round(k.maxPoint.z*10, 5)]]


def snapshot():
    return {o.fullPathName + ' | ' + b.name:
            (bounds(b), round(b.volume*1000, 5), b.faces.count) for o, b in parts}


def find(name):
    matches = [(o, b) for o, b in parts if b.name == name]
    assert len(matches) == 1, name
    o, b = matches[0]
    assert o.transform2.isEqualTo(adsk.core.Matrix3D.create())
    return b


def boolean(a, b, operation):
    assert tbm.booleanOperation(a, tbm.copy(b), operation)
    return a


before = snapshot()
package = Path(REPO_CAD) / 'print_packages/v118_2026-12-15'
manifest = json.loads((package / 'print_manifest.json').read_text(encoding='utf-8'))
for item in manifest['parts']:
    assert hashlib.sha256((package / item['file']).read_bytes()).hexdigest() == item['sha256']
native = json.loads((package / 'fusion_export_manifest.json').read_text(encoding='utf-8'))
for item in native['parts']:
    b = find(item['body'])
    assert abs(b.volume*1000-item['brep_volume_mm3']) < .01 and b.faces.count == item['faces']
holder, floor = find('Brush_Motor_Holder_N20'), find('Floor_A')
candidate = boolean(tbm.copy(holder), floor, DIF)
removed = boolean(tbm.copy(holder), candidate, DIF)
overlap = boolean(tbm.copy(holder), floor, INT).volume*1000
assert 30.4 < overlap < 30.8, overlap
assert abs(removed.volume*1000-overlap) < .001
assert bounds(candidate) == bounds(holder) and candidate.lumps.count == 1
assert boolean(tbm.copy(candidate), floor, INT).volume*1000 < .001
assert boolean(tbm.copy(candidate), holder, DIF).volume*1000 < .001
r = bounds(removed)
assert 204.49 <= r[0][0] <= r[0][1] <= 225.01
assert 23.77 <= r[1][0] <= r[1][1] <= 36.23
assert 4.87 <= r[2][0] <= r[2][1] <= 5.001
out = Path(REPO_CAD) / 'print_candidates/N20_floor_clearance_2026-12-21/_native_preflight_252'
assert not out.exists(), 'Do not overwrite a prior candidate'
out.mkdir(parents=True)
temporary = None
target_path = out / 'Brush_Motor_Holder_N20_fusion_candidate_raw.stl'
try:
    temporary = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    target = adsk.fusion.Design.cast(app.activeProduct)
    target.designType = adsk.fusion.DesignTypes.ParametricDesignType
    c = target.rootComponent
    bf = c.features.baseFeatures.add()
    bf.startEdit()
    try:
        c.bRepBodies.add(tbm.copy(candidate), bf).name = 'Brush_Motor_Holder_N20'
    finally:
        bf.finishEdit()
    body = c.bRepBodies.itemByName('Brush_Motor_Holder_N20')
    options = target.exportManager.createSTLExportOptions(body, str(target_path))
    options.unitType = adsk.fusion.DistanceUnits.MillimeterDistanceUnits
    options.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
    options.sendToPrintUtility = False
    assert target.exportManager.execute(options)
finally:
    if temporary:
        temporary.close(False)
    doc.activate()
assert state == (doc.isModified, design.timeline.count, design.timeline.markerPosition)
assert before == snapshot()
report = {'status': 'native_preflight_candidate_only_source_unchanged', 'source_version': 118,
          'before_mm3': holder.volume*1000, 'candidate_mm3': candidate.volume*1000,
          'removed_mm3': removed.volume*1000, 'removed_bounds_project_mm': r,
          'bounds_project_mm': bounds(candidate), 'candidate_lumps': candidate.lumps.count,
          'source_solids_unchanged': 383, 'source_document_modified': doc.isModified,
          'native_candidate_file': str(target_path),
          'native_candidate_sha256': hashlib.sha256(target_path.read_bytes()).hexdigest(),
          'next': 'Validate exported native candidate mesh before a separate guarded apply/save job.'}
Path(RESULT_PREFIX + '.json').write_text(json.dumps(report, indent=2, ensure_ascii=False)+'\n', encoding='utf-8')
print(json.dumps(report, ensure_ascii=False))
