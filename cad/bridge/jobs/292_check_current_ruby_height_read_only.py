# Read only: preserve the current document, including existing unsaved display work.
import hashlib
import json
from pathlib import Path
import adsk.core
import adsk.fusion

app = adsk.core.Application.get()
docs = [d for d in app.documents if d.dataFile and d.dataFile.name == 'autoDrommate chassis v1']
assert len(docs) == 1, 'Existing chassis must be open; do not create/open/save a document'
doc = docs[0]
design = adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
assert design
parts = [(o, b) for o in design.rootComponent.allOccurrences for b in o.bRepBodies if b.isSolid]

def bounds(body):
    box = body.boundingBox
    return [[box.minPoint.x*10, box.maxPoint.x*10],
            [-box.maxPoint.y*10, -box.minPoint.y*10],
            [box.minPoint.z*10, box.maxPoint.z*10]]

def snapshot():
    return {o.fullPathName+' | '+b.name: [bounds(b), b.volume*1000, b.faces.count,
            o.isLightBulbOn, b.isLightBulbOn] for o, b in parts}

before = snapshot()
before_state = [doc.isModified, design.timeline.count, design.timeline.markerPosition]
previous = json.loads(Path(REPO_CAD, 'bridge/results/291_open_v125_ruby_interfaces_read_only.json').read_text(encoding='utf-8'))['source_snapshot']
geometry_differences = []
visibility_differences = []
for key in sorted(set(previous) | set(before)):
    if key not in previous or key not in before:
        geometry_differences.append({'key': key, 'reason': 'added_or_removed'})
        continue
    a, b = before[key], previous[key]
    error = max([abs(a[1]-b[1])] + [abs(a[0][i][j]-b[0][i][j]) for i in range(3) for j in range(2)])
    if a[2] != b[2] or error > 1e-6:
        geometry_differences.append({'key': key, 'max_numeric_delta': error, 'faces_current_previous': [a[2], b[2]]})
    if a[3:] != b[3:]:
        visibility_differences.append(key)
assert before == snapshot()
assert before_state == [doc.isModified, design.timeline.count, design.timeline.markerPosition]
report = {
    'status': 'read_only_current_ruby_height_check',
    'version': doc.dataFile.versionNumber, 'latest': doc.dataFile.latestVersion.versionNumber,
    'modified_before_after': [before_state[0], doc.isModified],
    'timeline_count': design.timeline.count, 'timeline_marker': design.timeline.markerPosition,
    'solid_count': len(parts), 'geometry_differences_from_291': geometry_differences,
    'visibility_differences_from_291': visibility_differences,
    'geometry_and_display_unchanged_during_job': True,
    'source_snapshot_sha256': hashlib.sha256(json.dumps(before, sort_keys=True).encode('utf-8')).hexdigest(),
    'confirmed_measurement_mm': {'pcb_sensor_side_surface_to_sensor_face': 5, 'solder_tip_to_sensor_face_total': 7},
    'height_calculation_mm': {'sensor_face_to_ground_selected': 6, 'pcb_sensor_side_surface_to_ground': 11,
        'solder_tip_to_ground_envelope': 13, 'pcb_and_rear_solder_combined_beyond_front_pcb_surface': 2},
    'calculation_limits': '11=6+5 and13=6+7; 2=7-5 includes PCB thickness plus rear solder, not isolated solder height. Ground offset in native is a design assumption, not measured assembled ground.',
    'scope': 'No document creation, opening, activation, save, geometry/display edit, old-job replay, done-state reset or print action'
}
Path(RESULT_PREFIX+'.json').write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
print(json.dumps(report, ensure_ascii=False))
