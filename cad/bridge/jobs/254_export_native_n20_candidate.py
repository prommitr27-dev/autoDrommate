# Fresh candidate export after successful read-only253; source remains unchanged.
import hashlib
import json
from pathlib import Path
import adsk.core
import adsk.fusion

app = adsk.core.Application.get()
pre = json.loads(Path(RESULT_PREFIX).with_name('253_inspect_v118_before_n20_edit.json').read_text(encoding='utf-8'))
assert pre['status'] == 'inspection_passed_source_v118_unchanged_no_edit_or_save'
docs = [d for d in app.documents if d.dataFile and d.dataFile.name == 'autoDrommate chassis v1'
        and d.dataFile.versionNumber == 118]
assert len(docs) == 1
doc = docs[0]
assert doc.dataFile.latestVersion.versionNumber == 118, 'A newer cloud revision exists: inspect it first'
design = adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
assert not doc.isModified and design.timeline.markerPosition == design.timeline.count == pre['timeline_count']
parts = [(o, b) for o in design.rootComponent.allOccurrences for b in o.bRepBodies if b.isSolid]
assert len(parts) == 383
state = (doc.isModified, design.timeline.count, design.timeline.markerPosition)
before = [(o.fullPathName, b.name, round(b.volume*1000, 5), b.faces.count) for o, b in parts]
holder = [(o, b) for o, b in parts if b.name == 'Brush_Motor_Holder_N20']
floor = [(o, b) for o, b in parts if b.name == 'Floor_A']
assert len(holder) == len(floor) == 1
for o, _ in holder+floor:
    assert o.transform2.isEqualTo(adsk.core.Matrix3D.create())
tbm = adsk.fusion.TemporaryBRepManager.get()
candidate = tbm.copy(holder[0][1])
assert tbm.booleanOperation(candidate, tbm.copy(floor[0][1]), adsk.fusion.BooleanTypes.DifferenceBooleanType)
assert abs(candidate.volume*1000-pre['n20_temporary_brep_candidate']['candidate_mm3']) < .001
assert candidate.lumps.count == 1
out = Path(REPO_CAD)/'print_candidates/N20_floor_clearance_2026-12-21/_native_preflight_254'
assert not out.exists()
out.mkdir(parents=True)
path = out/'Brush_Motor_Holder_N20_fusion_candidate_raw.stl'
temporary = None
try:
    temporary = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    target = adsk.fusion.Design.cast(app.activeProduct)
    target.designType = adsk.fusion.DesignTypes.ParametricDesignType
    c = target.rootComponent
    bf = c.features.baseFeatures.add()
    bf.startEdit()
    try:
        inserted = c.bRepBodies.add(tbm.copy(candidate), bf)
        assert inserted
        inserted.name = 'N20 candidate only'
    finally:
        bf.finishEdit()
    # Use the actual resulting body, not a transient editing-body name lookup.
    resulting = [b for b in c.bRepBodies if b.isSolid]
    assert len(resulting) == 1, 'Expected exactly one resulting candidate body'
    body = resulting[0]
    assert abs(body.volume*1000-candidate.volume*1000) < .001 and body.lumps.count == 1
    resulting_name = body.name
    options = target.exportManager.createSTLExportOptions(body, str(path))
    options.unitType = adsk.fusion.DistanceUnits.MillimeterDistanceUnits
    options.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
    options.sendToPrintUtility = False
    assert target.exportManager.execute(options)
finally:
    if temporary:
        temporary.close(False)
    doc.activate()
assert state == (doc.isModified, design.timeline.count, design.timeline.markerPosition)
assert before == [(o.fullPathName, b.name, round(b.volume*1000, 5), b.faces.count) for o, b in parts]
report = {'status': 'native_candidate_exported_source_unchanged', 'source_version': 118,
          'cloud_latest_version': doc.dataFile.latestVersion.versionNumber,
          'candidate_mm3': candidate.volume*1000, 'lumps': candidate.lumps.count,
          'exported_body_name_in_temporary_document': resulting_name,
          'candidate_raw_file': str(path), 'candidate_raw_sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
          'source_document_modified': doc.isModified, 'source_bodies_unchanged': 383,
          'next': 'Validate raw native candidate mesh before any source editing/save.'}
Path(RESULT_PREFIX+'.json').write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
print(json.dumps(report, ensure_ascii=False))
