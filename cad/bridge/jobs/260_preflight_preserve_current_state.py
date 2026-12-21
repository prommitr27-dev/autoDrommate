# NEW260: preserve current unsaved view/state while doing READ-ONLY candidate checks.
# Read-only native v119 inspection and two temporary candidates. No source save/edit.
import hashlib
import json
from pathlib import Path
import adsk.core
import adsk.fusion

app = adsk.core.Application.get()
docs = [d for d in app.documents if d.dataFile and d.dataFile.name == 'autoDrommate chassis v1' and d.dataFile.versionNumber == 119]
assert len(docs) == 1, 'Open saved original v119'
doc = docs[0]
assert doc.dataFile.latestVersion.versionNumber == 119  # Preserve the observed unsaved state; read-only candidate work only
design = adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
assert design.attributes.itemByName('autoDrommate', 'n20_floor_clearance_256')
assert design.timeline.markerPosition == design.timeline.count == 978
parts = [(o, b) for o in design.rootComponent.allOccurrences for b in o.bRepBodies if b.isSolid]
assert len(parts) == 383
state = (doc.isModified, design.timeline.count, design.timeline.markerPosition)
tbm = adsk.fusion.TemporaryBRepManager.get()
INT = adsk.fusion.BooleanTypes.IntersectionBooleanType
DIF = adsk.fusion.BooleanTypes.DifferenceBooleanType
M = lambda x,y,z: adsk.core.Point3D.create(x/10, -y/10, z/10)
V = adsk.core.Vector3D.create


def bounds(b):
    k = b.boundingBox
    return [[round(k.minPoint.x*10, 6), round(k.maxPoint.x*10, 6)],
            [round(-k.maxPoint.y*10, 6), round(-k.minPoint.y*10, 6)],
            [round(k.minPoint.z*10, 6), round(k.maxPoint.z*10, 6)]]


def snap():
    return {o.fullPathName+' | '+b.name: (bounds(b), round(b.volume*1000, 6), b.faces.count) for o,b in parts}


def find(name):
    found = [(o,b) for o,b in parts if b.name == name]
    assert len(found) == 1, name
    o,b = found[0]
    assert o.transform2.isEqualTo(adsk.core.Matrix3D.create())
    return b


def op(a,b,kind):
    assert tbm.booleanOperation(a,tbm.copy(b),kind)
    return a


def box(v):
    x0,y0,z0,x1,y1,z1 = v
    return tbm.createBox(adsk.core.OrientedBoundingBox3D.create(M((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),V(1,0,0),V(0,1,0),(x1-x0)/10,(y1-y0)/10,(z1-z0)/10))


def cyl(x,y,z0,z1,diameter):
    return tbm.createCylinderOrCone(M(x,y,z0),diameter/20,M(x,y,z1),diameter/20)


before = snap()
base = Path(REPO_CAD)/'print_packages/v118_2026-12-15'
native = json.loads((base/'fusion_export_manifest.json').read_text(encoding='utf-8'))
old = json.loads((base/'print_manifest.json').read_text(encoding='utf-8'))
patch = json.loads((Path(REPO_CAD)/'print_packages/v119_N20_clearance_2026-12-21/native_export_manifest.json').read_text(encoding='utf-8'))
for p in native['parts']:
    b = find(p['body'])
    expected = patch['brep_volume_mm3'] if p['part']=='Brush_Motor_Holder_N20' else p['brep_volume_mm3']
    faces = patch['brep_faces'] if p['part']=='Brush_Motor_Holder_N20' else p['faces']
    assert abs(b.volume*1000-expected)<.01 and b.faces.count==faces and b.lumps.count==1
for p in old['parts']:
    assert hashlib.sha256((base/p['file']).read_bytes()).hexdigest()==p['sha256']
deck, door = find('Deck_Rear'), find('Battery_Door')
skirt_names = ['Skirt_RL','Skirt_RR']
# D7 is a DESIGN clearance envelope, not a measured screw/tool diameter.
# Actual fasteners/tools must fit this envelope. The original axis/countersink is retained.
spec = {'head_access_design_diameter_mm':7., 'A_vertical_cylinder_project_mm':[210.,182.,54.,70.,7.],
        'B_rail_notch_box_project_mm':[201.3,145.6,54.,203.5,154.,58.],
        'B_notch_reason':'Remove full 2mm rail width; join its existing tie-slot interruption, avoiding 0.1/0.3mm leftover ribs.',
        'battery_method':'Door minus original Skirt_RL and Skirt_RR only; restore clamping contact plane at y246; no added gap.',
        'original_tie_slot_project_mm':[201.15,140.7,50.,203.65,145.7,54.],
        'protected_cover_nut_bearing_region_project_mm':[216.5,181.8,55.,220.,188.2,64.]}
tools = [cyl(*spec['A_vertical_cylinder_project_mm']),box(spec['B_rail_notch_box_project_mm'])]
dc = tbm.copy(deck)
for tool in tools:
    op(dc,tool,DIF)
bc = tbm.copy(door)
door_intersections = []
for name in skirt_names:
    other = find(name)
    overlap = op(tbm.copy(door),other,INT)
    assert abs(overlap.volume*1000-1.20637157898)<.001
    door_intersections.append({'part':name,'before_mm3':overlap.volume*1000,'bounds_mm':bounds(overlap)})
    op(bc,other,DIF)
    assert op(tbm.copy(bc),other,INT).volume*1000<.001
repairs = {}
removed = {}
for name,original,candidate in [('Deck_Rear',deck,dc),('Battery_Door',door,bc)]:
    assert candidate.lumps.count==1 and bounds(candidate)==bounds(original)
    assert op(tbm.copy(candidate),original,DIF).volume*1000<.001
    r = op(tbm.copy(original),candidate,DIF)
    removed[name]=r
    repairs[name]={'before_mm3':original.volume*1000,'candidate_mm3':candidate.volume*1000,
                   'removed_mm3':r.volume*1000,'removed_bounds_project_mm':bounds(r),
                   'bounds_project_mm':bounds(candidate),'lumps':candidate.lumps.count}
assert 0 < repairs['Deck_Rear']['removed_mm3'] < 150
assert abs(repairs['Battery_Door']['removed_mm3']-2.41274315796)<.001
assert op(tbm.copy(removed['Deck_Rear']),box([24,119,49,226,246,54]),INT).volume*1000<.001
assert op(tbm.copy(removed['Deck_Rear']),box(spec['protected_cover_nut_bearing_region_project_mm']),INT).volume*1000<.001
assert op(tbm.copy(removed['Deck_Rear']),box(spec['original_tie_slot_project_mm']),INT).volume*1000<.001
access = []
for x,y in [(210.,182.),(205.,150.)]:
    for diameter in [3.,6.,6.4,7.]:
        tool = cyl(x,y,54.001,70.,diameter)
        a = op(tbm.copy(deck),tool,INT).volume*1000
        b = op(tbm.copy(dc),tool,INT).volume*1000
        assert b<.001
        access.append({'xy_mm':[x,y],'diameter_mm':diameter,'before_mm3':a,'after_mm3':b})
contain = adsk.fusion.PointContainment
rail_points=[]
for xyz in [(183.,133.,55.),(183.,153.,55.),(202.4,133.,55.),(202.4,156.,55.)]:
    ok = dc.pointContainment(M(*xyz)) in (contain.PointInsidePointContainment,contain.PointOnPointContainment)
    assert ok,xyz
    rail_points.append({'xyz_mm':xyz,'retained':ok})
for x in [45.,212.]:
    t = tbm.createCylinderOrCone(M(x,246.,30.),.1575,M(x,251.,30.),.1575)
    assert op(tbm.copy(bc),t,INT).volume*1000<.001
out = Path(REPO_CAD)/'print_candidates/Deck_Door_clearance_2026-12-21/_native_preflight_260'
assert not out.exists()
out.mkdir(parents=True)
temporary = None
exports = {}
try:
    temporary = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    target = adsk.fusion.Design.cast(app.activeProduct)
    target.designType = adsk.fusion.DesignTypes.ParametricDesignType
    c = target.rootComponent
    bf = c.features.baseFeatures.add()
    bf.startEdit()
    try:
        for body in [dc,bc]:
            assert c.bRepBodies.add(tbm.copy(body),bf)
    finally:
        bf.finishEdit()
    resulting = [b for b in c.bRepBodies if b.isSolid]
    assert len(resulting)==2
    for name in repairs:
        matches = [b for b in resulting if abs(b.volume*1000-repairs[name]['candidate_mm3'])<.001]
        assert len(matches)==1
        b=matches[0];b.name=name+' candidate'
        path=out/(name+'_candidate_raw.stl')
        option=target.exportManager.createSTLExportOptions(b,str(path))
        option.unitType=adsk.fusion.DistanceUnits.MillimeterDistanceUnits
        option.meshRefinement=adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
        option.sendToPrintUtility=False
        assert target.exportManager.execute(option)
        exports[name]={'file':str(path),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
finally:
    if temporary:temporary.close(False)
    doc.activate()
assert state==(doc.isModified,design.timeline.count,design.timeline.markerPosition)
assert before==snap()
report={'status':'native_candidates_exported_source_v119_unchanged','source_version':119,
        'latest_cloud':doc.dataFile.latestVersion.versionNumber,'source_modified':doc.isModified,
        'solid_count':383,'timeline_count':978,'native_33_print_parts_verified':True,
        'spec':spec,'repairs':repairs,'access_checks':access,'retained_rail_points':rail_points,
        'door_intersections':door_intersections,'candidate_exports':exports,
        'limitations':['D7 is a design envelope, not hardware measured by Joo; driver/fastener fit requires actual check.',
                       'No source edit/save, physical fit or strength result; M1 remains open.']}
Path(RESULT_PREFIX+'.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(report,ensure_ascii=False))
