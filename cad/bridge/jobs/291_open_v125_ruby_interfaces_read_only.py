# Open the existing saved chassis and inspect only. Never save or alter geometry.
import json
import time
from pathlib import Path
import adsk.core
import adsk.fusion

app = adsk.core.Application.get()
docs = [d for d in app.documents if d.dataFile and d.dataFile.name == 'autoDrommate chassis v1']
assert len(docs) <= 1, 'Multiple chassis documents: inspect manually'
opened = False
if docs:
    doc = docs[0]
    assert not doc.isModified, 'Preserve unsaved user work; no inspection assumptions'
else:
    projects = [p for p in app.data.dataProjects if p.name == 'd']
    assert len(projects) == 1, 'Existing project d unavailable; do not create a project'
    files = [f for f in projects[0].rootFolder.dataFiles if f.name == 'autoDrommate chassis v1']
    assert len(files) == 1
    assert files[0].latestVersion.versionNumber == 125, 'Newer/different saved revision; stop for reconciliation'
    doc = app.documents.open(files[0].latestVersion)
    assert doc
    opened = True
assert doc.dataFile.versionNumber == 125
assert doc.dataFile.latestVersion.versionNumber == 125
assert doc.activate()
design = None
parts = []
for _ in range(100):
    design = adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
    if design:
        parts = [(o, b) for o in design.rootComponent.allOccurrences for b in o.bRepBodies if b.isSolid]
        if len(parts) == 378 and design.timeline.count == 1025:
            break
    adsk.doEvents()
    time.sleep(.25)
assert design and len(parts) == 378 and design.timeline.count == 1025
state = (doc.isModified, design.timeline.count, design.timeline.markerPosition)

def bounds(body):
    box = body.boundingBox
    return [[box.minPoint.x*10, box.maxPoint.x*10],
            [-box.maxPoint.y*10, -box.minPoint.y*10],
            [box.minPoint.z*10, box.maxPoint.z*10]]

def snapshot():
    return {o.fullPathName+' | '+b.name: [bounds(b), b.volume*1000, b.faces.count,
            o.isLightBulbOn, b.isLightBulbOn] for o, b in parts}

before = snapshot()
interfaces = []
for occurrence, body in parts:
    key = occurrence.fullPathName+' | '+body.name
    if body.name in ['Floor_A', 'Front_Bumper', 'Skirt_FL', 'Skirt_FR'] or any(t in key.lower() for t in ['tcrt', 'ruby', 'ir sensor', 'ground', 'wheel', 'caster']):
        item = {'key': key, 'bounds_robot_mm': bounds(body), 'volume_mm3': body.volume*1000}
        if body.name == 'Floor_A':
            cylinders = []
            planes = []
            for face in body.faces:
                cy = adsk.core.Cylinder.cast(face.geometry)
                if cy and abs(abs(cy.axis.z)-1) < 1e-8:
                    cylinders.append({'xy_robot_mm': [cy.origin.x*10, -cy.origin.y*10],
                        'diameter_mm': cy.radius*20, 'bounds_robot_mm': bounds(face)})
                plane = adsk.core.Plane.cast(face.geometry)
                if plane and abs(abs(plane.normal.z)-1) < 1e-8:
                    planes.append({'z_mm': plane.origin.z*10, 'area_mm2': face.area*100,
                        'bounds_robot_mm': bounds(face)})
            item['vertical_cylindrical_surfaces'] = cylinders
            item['horizontal_faces'] = planes
        interfaces.append(item)
assert before == snapshot()
assert state == (doc.isModified, design.timeline.count, design.timeline.markerPosition)
report = {'status': 'existing_v125_ruby_interfaces_read_only', 'opened_existing_file': opened,
    'version': doc.dataFile.versionNumber, 'latest': doc.dataFile.latestVersion.versionNumber,
    'modified': doc.isModified, 'solid_count': len(parts), 'timeline_count': design.timeline.count,
    'timeline_marker': design.timeline.markerPosition, 'source_geometry_display_unchanged': True,
    'interfaces': interfaces, 'source_snapshot': before,
    'measurements_source': 'engineering_project/tests/ir_surface_samples/2026-12-24_Joo_ruby_dimensions.json',
    'scope': 'No geometry edit, save, visibility/camera change, export, old job replay or done-state reset'}
Path(RESULT_PREFIX+'.json').write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
print(json.dumps({k: v for k, v in report.items() if k not in ['interfaces', 'source_snapshot']}, ensure_ascii=False))
