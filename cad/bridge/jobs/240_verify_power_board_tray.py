# Job 240: read-only verification/inspection mesh of saved job 239. No CAD edits/save.
import json
from pathlib import Path
import adsk.core
import adsk.fusion

app=adsk.core.Application.get()
doc=app.activeDocument
design=adsk.fusion.Design.cast(app.activeProduct)
if design is None or doc.dataFile is None or doc.dataFile.name!='autoDrommate chassis v1':
    raise RuntimeError('Original design is not active')
if doc.dataFile.versionNumber!=114 or doc.isModified:
    raise RuntimeError('Requires unmodified saved v114 after job 239')
attr=design.attributes.itemByName('autoDrommate','power_board_edge_tray_239')
if attr is None:
    raise RuntimeError('Tray tag is missing')
root=design.rootComponent
tbm=adsk.fusion.TemporaryBRepManager.get()
PC=adsk.fusion.PointContainment

def point(x,y,z):
    return adsk.core.Point3D.create(x/10,-y/10,z/10)

def bounds(b):
    k=b.boundingBox
    return [[round(k.minPoint.x*10,5),round(k.maxPoint.x*10,5)],
            [round(-k.maxPoint.y*10,5),round(-k.minPoint.y*10,5)],
            [round(k.minPoint.z*10,5),round(k.maxPoint.z*10,5)]]

solids=[(o,b) for o in root.allOccurrences for b in o.bRepBodies if b.isSolid]
def unique(name):
    found=[b for _,b in solids if b.name==name]
    if len(found)!=1:
        raise RuntimeError('Expected one '+name)
    return found[0]

deck=unique('Deck_Rear')
floor=unique('Floor_A')
assert abs(deck.volume*1000-95892.03188014516)<0.1
assert abs(floor.volume*1000-125983.09931)<0.1
assert deck.lumps.count==1
assert len(solids)==381
boards=[b for _,b in solids if b.name.startswith('Power board ')]
assert len(boards)==3
assert not [b.name for _,b in solids if ' power board @' in b.name]
checks=[]
for x in (158.5,201.5):
    for y in (168.5,203.5):
        for z in (50.1,52,54,58.9,61.4):
            empty=deck.pointContainment(point(x,y,z))==PC.PointOutsidePointContainment
            checks.append({'check':'tie slot through','xyz_mm':[x,y,z],'pass':empty})
for x,y in ((159,178),(201,178),(159,200),(201,200)):
    empty=deck.pointContainment(point(x,y,58))==PC.PointOutsidePointContainment
    checks.append({'check':'old post core removed','xyz_mm':[x,y,58],'pass':empty})
for x in (159,201):
    full=deck.pointContainment(point(x,200,52))==PC.PointInsidePointContainment
    checks.append({'check':'old mounting hole filled','xyz_mm':[x,200,52],'pass':full})
for x in (157.6,202.4):
    full=deck.pointContainment(point(x,185,58.9))==PC.PointInsidePointContainment
    checks.append({'check':'PCB edge support at z59','xyz_mm':[x,185,58.9],'pass':full})
assert all(c['pass'] for c in checks),str([c for c in checks if not c['pass']])
report={'status':'verified','version':doc.dataFile.versionNumber,
        'description':doc.dataFile.description,'document_modified':doc.isModified,
        'deck_volume_mm3':deck.volume*1000,'deck_lumps':deck.lumps.count,
        'deck_bounds_mm':bounds(deck),'solid_count':len(solids),
        'floor_a_volume_mm3':floor.volume*1000,
        'power_board_standins':[{'name':b.name,'bounds_mm':bounds(b)} for b in boards],
        'assumptions_mm':json.loads(attr.value),'geometry_point_checks':checks,
        'tcrt_refs':[{'name':b.name,'bounds_mm':bounds(b)} for _,b in solids if b.name.startswith('TCRT5000 PCB ')],
        'remaining':'Physical solder/perimeter/tie/connector fit and IR tests not done; M1 remains open.'}
# Inspection-only triangle mesh, not a print release or an STL export.
mesh_data=[]
for b in [deck]+boards:
    mc=b.meshManager.createMeshCalculator()
    mc.setQuality(adsk.fusion.TriangleMeshQualityOptions.NormalQualityTriangleMesh)
    mesh=mc.calculate()
    xyz=mesh.nodeCoordinatesAsDouble
    mesh_data.append({'name':b.name,'vertices_mm':[[xyz[k]*10,-xyz[k+1]*10,xyz[k+2]*10] for k in range(0,len(xyz),3)],
                      'triangles':[list(mesh.nodeIndices[k:k+3]) for k in range(0,len(mesh.nodeIndices),3)]})
Path(RESULT_PREFIX+'_inspection_mesh.json').write_text(json.dumps(mesh_data,separators=(',',':')),encoding='utf-8')
assert not doc.isModified
Path(RESULT_PREFIX+'.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(report,ensure_ascii=False))
print('READ ONLY verified; no edits or save, inspection mesh only')
