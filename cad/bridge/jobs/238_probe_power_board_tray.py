# Job 238: read-only power-board tray survey on saved v113. Never edits or saves CAD.
import json
import hashlib
from pathlib import Path
import adsk.core
import adsk.fusion

app = adsk.core.Application.get()
doc = app.activeDocument
if doc is None or doc.dataFile is None or doc.dataFile.name != 'autoDrommate chassis v1':
    raise RuntimeError('Open the original saved autoDrommate chassis v1 first')
if doc.dataFile.versionNumber != 113 or doc.isModified:
    raise RuntimeError('Survey requires unmodified saved v113')
design = adsk.fusion.Design.cast(app.activeProduct)
root = design.rootComponent
tbm = adsk.fusion.TemporaryBRepManager.get()
INT = adsk.fusion.BooleanTypes.IntersectionBooleanType
PC = adsk.fusion.PointContainment


def point(x, y, z):
    return adsk.core.Point3D.create(x / 10, -y / 10, z / 10)


def box(x0, y0, z0, x1, y1, z1):
    return tbm.createBox(adsk.core.OrientedBoundingBox3D.create(
        point((x0+x1)/2, (y0+y1)/2, (z0+z1)/2),
        adsk.core.Vector3D.create(1,0,0), adsk.core.Vector3D.create(0,1,0),
        (x1-x0)/10, (y1-y0)/10, (z1-z0)/10))


def bounds(b):
    k=b.boundingBox
    return [[round(k.minPoint.x*10,4),round(k.maxPoint.x*10,4)],
            [round(-k.maxPoint.y*10,4),round(-k.minPoint.y*10,4)],
            [round(k.minPoint.z*10,4),round(k.maxPoint.z*10,4)]]


all_bodies=[]
deck=None
for occ in root.allOccurrences:
    for b in occ.bRepBodies:
        if not b.isSolid:
            continue
        all_bodies.append((occ,b))
        if b.name=='Deck_Rear':
            deck=b
if deck is None:
    raise RuntimeError('Deck_Rear is missing')
region=box(145,155,48,212,212,95)
near=[]
for occ,b in all_bodies:
    if region.boundingBox.intersects(b.boundingBox):
        near.append({'component':occ.component.name,'body':b.name,'bounds_mm':bounds(b)})
samples=[]
for x in (154,155,156,157,159,160,180,200,201,203,204,205,206):
    for y in (161,162,163,164,165,168,174,178,184,194,200,204,205,206,207):
        inside=[]
        for z in (49.5,50.5,52.0,53.5,54.5,56,58.5):
            if deck.pointContainment(point(x,y,z)) in (PC.PointInsidePointContainment,PC.PointOnPointContainment):
                inside.append(z)
        samples.append({'x':x,'y':y,'solid_at_z':inside})
report={'version':doc.dataFile.versionNumber,'is_modified':doc.isModified,
        'deck_bounds_mm':bounds(deck),'deck_volume_mm3':deck.volume*1000,
        'nearby_bodies':near,'deck_samples':samples}
Path(RESULT_PREFIX+'.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print('version',doc.dataFile.versionNumber,'deck',bounds(deck),'volume',round(deck.volume*1000,3))
for r in near:
    print(r['component'],'/',r['body'],r['bounds_mm'])
print('read-only survey complete; document modified=',doc.isModified)
