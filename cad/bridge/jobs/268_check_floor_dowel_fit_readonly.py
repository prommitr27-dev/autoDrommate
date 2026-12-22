# Inspect existing Floor_A/B holes; temporary tools only, no model/save/view changes.
import json
from pathlib import Path
import adsk.core
import adsk.fusion

app = adsk.core.Application.get()
doc = app.activeDocument
design = adsk.fusion.Design.cast(app.activeProduct)
assert doc and doc.dataFile and doc.dataFile.name == 'autoDrommate chassis v1'
assert doc.dataFile.versionNumber == doc.dataFile.latestVersion.versionNumber == 121
parts = [(o, b) for o in design.rootComponent.allOccurrences for b in o.bRepBodies if b.isSolid]
assert len(parts) == 383
def snapshot():
    return (doc.isModified, design.timeline.count, design.timeline.markerPosition,
            [(o.fullPathName, b.name, b.volume, b.faces.count, o.isLightBulbOn, b.isLightBulbOn) for o, b in parts])
before = snapshot()
tbm = adsk.fusion.TemporaryBRepManager.get()
def point(x, y, z):
    return adsk.core.Point3D.create(x/10, -y/10, z/10)
holes = []
for x in (72., 178.):
    spans = []
    for name in ('Floor_A', 'Floor_B'):
        found = [(o, b) for o, b in parts if b.name == name]
        assert len(found) == 1
        o, b = found[0]
        assert o.transform2.isEqualTo(adsk.core.Matrix3D.create())
        matches = []
        for f in b.faces:
            c = adsk.core.Cylinder.cast(f.geometry)
            if not c or abs(abs(c.axis.z)-1) > 1e-8:
                continue
            if abs(c.origin.x*10-x)<1e-5 and abs(-c.origin.y*10-190)<1e-5 and abs(c.radius*20-3.1)<1e-5:
                bb = f.boundingBox
                matches.append([bb.minPoint.z*10, bb.maxPoint.z*10])
        assert len(matches) == 1, (name, x, matches)
        spans.append({'part': name, 'diameter_mm': 3.1, 'z_mm': matches[0]})
    assert abs(spans[0]['z_mm'][0])<1e-5 and abs(spans[0]['z_mm'][1]-2.5)<1e-5
    assert abs(spans[1]['z_mm'][0]-2.5)<1e-5 and abs(spans[1]['z_mm'][1]-5)<1e-5
    pin = tbm.createCylinderOrCone(point(x,190,.1),.145,point(x,190,4.9),.145)
    assert pin
    collisions = []
    for o,b in parts:
        bb = b.boundingBox
        if bb.maxPoint.x*10 < x-1.45 or bb.minPoint.x*10 > x+1.45 or -bb.minPoint.y*10 <188.55 or -bb.maxPoint.y*10 >191.45 or bb.maxPoint.z*10 < .1 or bb.minPoint.z*10 >4.9:
            continue
        intersection = tbm.copy(pin)
        assert tbm.booleanOperation(intersection,tbm.copy(b),adsk.fusion.BooleanTypes.IntersectionBooleanType)
        volume = max(0., intersection.volume*1000)
        if volume > .001:
            collisions.append({'body': b.name, 'occurrence':o.fullPathName, 'mm3':volume})
    assert not collisions, (x, collisions)
    holes.append({'center_xy_robot_mm':[x,190.], 'holes':spans, 'assembly_thickness_mm':5.,
                  'pin_design_diameter_mm':2.9,'pin_length_mm':4.8,'pin_z_mm':[.1,4.9],
                  'axial_recess_each_end_mm_if_centered':.1, 'nominal_radial_clearance_mm':.1,
                  'native_intersections_above_0_001_mm3':collisions})
assert before == snapshot()
baseline=json.loads((Path(REPO_CAD)/'bridge/results/239_bridge_guard.json').read_text(encoding='utf-8'))['unchanged_original_state']
done=json.loads((Path.home()/'.claudebridge_done.json').read_text(encoding='utf-8'))
assert all(done.get(k)==v for k,v in baseline.items())
report={'status':'passed_readonly','source_version':121,'solid_count':383,
        'document_modified_preserved':doc.isModified,'timeline_preserved':[design.timeline.count,design.timeline.markerPosition],
        'geometry_display_unchanged':True,'old_done_state_unchanged':True,'positions':holes,
        'print_design':'2 separate pins, diameter2.9 x length4.8 mm with0.3mm end chamfers; trial print allowance, not physical-fit proof',
        'limitations':'No saved model edits, export replay, slicing, physical printing, strength claim, or M1 closure.'}
Path(RESULT_PREFIX+'.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(report,ensure_ascii=False))
