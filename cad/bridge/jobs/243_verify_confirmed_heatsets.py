# New read-only verification of saved v115. Does not alter geometry/visibility/save.
import json
import math
from pathlib import Path
import adsk.core
import adsk.fusion

app=adsk.core.Application.get()
doc=app.activeDocument
design=adsk.fusion.Design.cast(app.activeProduct)
print('LIVE PRECONDITION',doc.name,doc.dataFile.versionNumber if doc.dataFile else None,doc.isModified)
for candidate in app.documents:
    print('OPEN DOCUMENT',candidate.name,candidate.dataFile.versionNumber if candidate.dataFile else None,candidate.isModified)
if design is None or doc.dataFile is None or doc.dataFile.name!='autoDrommate chassis v1':
    raise RuntimeError('Original design must be active')
if doc.dataFile.versionNumber!=115:
    raise RuntimeError('Requires v115; any pending display state is recorded and preserved')
if not design.attributes.itemByName('autoDrommate','heatset_M3_OD4_L5_242'):
    raise RuntimeError('Missing confirmed insert tag')
root=design.rootComponent
before=(doc.isModified,design.timeline.count,design.timeline.markerPosition)
solids=[(o,b) for o in root.allOccurrences for b in o.bRepBodies if b.isSolid]
assert len(solids)==383

def bounds(b):
    k=b.boundingBox
    return [[round(k.minPoint.x*10,5),round(k.maxPoint.x*10,5)],
            [round(-k.maxPoint.y*10,5),round(-k.minPoint.y*10,5)],
            [round(k.minPoint.z*10,5),round(k.maxPoint.z*10,5)]]

def shaft_faces(b,x,y):
    out=[]
    for f in b.faces:
        c=adsk.core.Cylinder.cast(f.geometry)
        if c and abs(c.axis.z)>.99999 and abs(c.origin.x*10-x)<.02 and abs(-c.origin.y*10-y)<.02 and 2.8<c.radius*20<3.1:
            out.append({'diameter_mm':c.radius*20,'z_mm':bounds(f)[2]})
    return out

inserts=[b for _,b in solids if b.name.startswith('heat-set M3 OD4 L5 ')]
assert len(inserts)==4
assert not [b for _,b in solids if b.name in ('heat-set M3 @x41','heat-set M3 @x209')]
fit=[]
for label,x,y,z0,z1 in [('debris tray left',41,65,0,5),('debris tray right',209,65,0,5),
                       ('caster left',106.25,230,5,10),('caster right',143.75,230,5,10)]:
    b=next(b for b in inserts if label+' (242)' in b.name)
    assert bounds(b)==[[x-2,x+2],[y-2,y+2],[z0,z1]]
    assert abs(b.volume*1000-math.pi*(2**2-1.5**2)*5)<.01
    if 'tray' in label:
        screw=next(b for _,b in solids if b.name=='thumb screw M3x8 @x'+str(x))
    else:
        screw=next(b for _,b in solids if b.name.startswith('M3x6 pan head bolt caster') and abs((b.boundingBox.minPoint.x+b.boundingBox.maxPoint.x)*5-x)<.02)
    faces=shaft_faces(screw,x,y)
    assert faces
    engagement=max(max(0,min(f['z_mm'][1],z1)-max(f['z_mm'][0],z0)) for f in faces)
    assert abs(engagement-5)<.02
    fit.append({'insert':b.name,'bounds_mm':bounds(b),'shaft':screw.name,'shaft_faces':faces,
                'nominal_axial_overlap_mm':engagement,'limit':'Not a real thread strength or installation test'})
audit=json.loads(Path(RESULT_PREFIX).with_name('241_probe_heatset_mounts.json').read_text(encoding='utf-8'))
for h in audit['heatset_seats']:
    b=next(b for _,b in solids if b.name==h['body'])
    assert abs(b.volume*1000-h['body_volume_mm3'])<.01
deck=next(b for _,b in solids if b.name=='Deck_Rear')
assert abs(deck.volume*1000-95892.03188014516)<.1
assert before==(doc.isModified,design.timeline.count,design.timeline.markerPosition)
report={'status':'verified','version':doc.dataFile.versionNumber,'description':doc.dataFile.description,
        'document_modified':doc.isModified,'solid_count':383,'insert_fit_checks':fit,
        'printed_floor_volumes_unchanged':True,'power_board_deck_volume_mm3':deck.volume*1000,
        'power_board_user_approx_mm':json.loads(design.attributes.itemByName('autoDrommate','power_board_user_measurements_2026_12_15').value),
        'pilot_holes':'D4 unchanged, pending PETG coupon/manufacturer recommendation',
        'limits':'No physical thread engagement, insert pull-out, thermal installation or IR test performed'}
Path(RESULT_PREFIX+'.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(report,ensure_ascii=False))
print('Read-only verification complete; no edits/save')
