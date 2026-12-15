# Read-only audit of current heat-set seats. Does not edit/save or rerun old jobs.
# The user's M3x5x4 notation is recorded verbatim; OD/length order is not inferred.
import json
from pathlib import Path
import adsk.core
import adsk.fusion

app=adsk.core.Application.get()
doc=app.activeDocument
design=adsk.fusion.Design.cast(app.activeProduct)
if design is None or doc.dataFile is None or doc.dataFile.name!='autoDrommate chassis v1':
    raise RuntimeError('Original design must be active')
if doc.dataFile.versionNumber!=114:
    raise RuntimeError('Requires current v114, not a historical tab')
root=design.rootComponent
before=(doc.isModified,design.timeline.count,design.timeline.markerPosition)
solids=[(o,b) for o in root.allOccurrences for b in o.bRepBodies if b.isSolid]
if len(solids)!=381:
    raise RuntimeError('Solid count differs from verified v114')

def bb(b):
    k=b.boundingBox
    return [[round(k.minPoint.x*10,5),round(k.maxPoint.x*10,5)],
            [round(-k.maxPoint.y*10,5),round(-k.minPoint.y*10,5)],
            [round(k.minPoint.z*10,5),round(k.maxPoint.z*10,5)]]

targets=[('Floor_A',41,65),('Floor_A',209,65),('Floor_B',106.25,230),('Floor_B',143.75,230)]
holes=[]
for name,x,y in targets:
    found=[(o,b) for o,b in solids if b.name==name]
    if len(found)!=1:
        raise RuntimeError('Ambiguous body '+name)
    o,b=found[0]
    if not o.transform2.isEqualTo(adsk.core.Matrix3D.create()):
        raise RuntimeError('Nonidentity transform '+o.fullPathName)
    faces=[]
    for f in b.faces:
        cylinder=adsk.core.Cylinder.cast(f.geometry)
        if cylinder is None or abs(cylinder.axis.z)<0.99999:
            continue
        p=cylinder.origin
        if abs(p.x*10-x)<0.02 and abs(-p.y*10-y)<0.02:
            faces.append({'diameter_mm':round(cylinder.radius*20,5),'bounds_mm':bb(f)})
    if not faces:
        raise RuntimeError('Insert seat not found at '+str((name,x,y)))
    holes.append({'body':name,'xy_mm':[x,y],'cylindrical_faces':faces,'body_volume_mm3':b.volume*1000})
dummies=[{'component':o.component.name,'body':b.name,'bounds_mm':bb(b)}
         for o,b in solids if 'heat-set' in b.name.lower() or 'insert' in b.name.lower()]
after=(doc.isModified,design.timeline.count,design.timeline.markerPosition)
if before!=after:
    raise RuntimeError('Audit changed document state')
report={'status':'read_only_complete','version':doc.dataFile.versionNumber,
        'input_user_notation':'M3*5*4; OD and length order pending clarification',
        'before_modified_timeline':before,'after_modified_timeline':after,
        'solid_count':len(solids),'heatset_seats':holes,'insert_standins':dummies,
        'limits':'No insert pilot size selected; PETG coupon/manufacturer recommendation still required.'}
Path(RESULT_PREFIX+'.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(report,ensure_ascii=False))
print('Read only: no CAD edits, visibility changes, save or old job replay')
