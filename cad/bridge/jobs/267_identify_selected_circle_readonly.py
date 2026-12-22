# Read the selected circular edge only. No geometry/view/save changes.
import json
from pathlib import Path
import adsk.core
import adsk.fusion

app = adsk.core.Application.get()
doc = app.activeDocument
design = adsk.fusion.Design.cast(app.activeProduct)
assert doc and doc.dataFile and doc.dataFile.name == 'autoDrommate chassis v1'
state = (doc.isModified, design.timeline.count, design.timeline.markerPosition)
selections = app.userInterface.activeSelections
rows = []
for i in range(selections.count):
    entity = selections.item(i).entity
    row = {'type': entity.objectType}
    edge = adsk.fusion.BRepEdge.cast(entity)
    if edge:
        row['body'] = edge.body.name
        row['component'] = edge.body.parentComponent.name
        context = edge.assemblyContext
        row['occurrence'] = context.fullPathName if context else None
        circle = adsk.core.Circle3D.cast(edge.geometry)
        if circle:
            p = circle.center
            row['center_robot_mm'] = [p.x * 10, -p.y * 10, p.z * 10]
            row['diameter_mm'] = circle.radius * 20
        faces = []
        for face in edge.faces:
            cylinder = adsk.core.Cylinder.cast(face.geometry)
            bb = face.boundingBox
            faces.append({'type': face.geometry.objectType,
                          'diameter_mm': cylinder.radius * 20 if cylinder else None,
                          'z_mm': [bb.minPoint.z * 10, bb.maxPoint.z * 10]})
        row['adjacent_faces'] = faces
    rows.append(row)
assert state == (doc.isModified, design.timeline.count, design.timeline.markerPosition)
report = {'saved_version': doc.dataFile.versionNumber, 'unchanged_state': list(state), 'selections': rows}
Path(RESULT_PREFIX + '.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
print(json.dumps(report))
