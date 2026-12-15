# Read-only chassis preflight: candidate repairs for three zero-thickness contacts.
# Exports temporary candidates; original v117 geometry is not changed or saved.
import json
from pathlib import Path
import adsk.core
import adsk.fusion

app=adsk.core.Application.get()
docs=[d for d in app.documents if d.dataFile and d.dataFile.name=='autoDrommate chassis v1' and d.dataFile.versionNumber==117]
if len(docs)!=1:raise RuntimeError('Expected original v117')
doc=docs[0]
design=adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
if design is None or doc.isModified:raise RuntimeError('Source v117 must be unmodified')
root=design.rootComponent
tbm=adsk.fusion.TemporaryBRepManager.get()
DIF=adsk.fusion.BooleanTypes.DifferenceBooleanType
UNI=adsk.fusion.BooleanTypes.UnionBooleanType
INT=adsk.fusion.BooleanTypes.IntersectionBooleanType
M=lambda x,y,z:adsk.core.Point3D.create(x/10,-y/10,z/10)
V=adsk.core.Vector3D.create
allb=[(o,b) for o in root.allOccurrences for b in o.bRepBodies if b.isSolid]
assert len(allb)==383
state=(doc.isModified,design.timeline.count,design.timeline.markerPosition)

def box(x0,y0,z0,x1,y1,z1):
    return tbm.createBox(adsk.core.OrientedBoundingBox3D.create(M((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),V(1,0,0),V(0,1,0),(x1-x0)/10,(y1-y0)/10,(z1-z0)/10))

def op(a,b,kind):
    if not tbm.booleanOperation(a,tbm.copy(b),kind):raise RuntimeError('Candidate boolean failed')
    return a

def bounds(b):
    k=b.boundingBox
    return [[round(k.minPoint.x*10,5),round(k.maxPoint.x*10,5)],[round(-k.maxPoint.y*10,5),round(-k.minPoint.y*10,5)],[round(k.minPoint.z*10,5),round(k.maxPoint.z*10,5)]]

sources={name:next((o,b) for o,b in allb if b.name==name) for name in ['Deck_Rear','Cover_Front']}
deck=tbm.copy(sources['Deck_Rear'][1])
cuts=[box(183.99,y-3.51,54,191.01,y+3.51,54.021) for y in (126.5,156.5)]
for cut in cuts:op(deck,cut,DIF)
cover=tbm.copy(sources['Cover_Front'][1])
bridge=box(183.8,113,109.6,184.2,115,112.6)
op(cover,bridge,UNI)
added=op(tbm.copy(cover),sources['Cover_Front'][1],DIF)
hard=[]
for o,b in allb:
    if b.name=='Cover_Front' or not added.boundingBox.intersects(b.boundingBox):continue
    amount=op(tbm.copy(added),b,INT).volume*1000
    if amount>.01:hard.append({'body':o.fullPathName+' / '+b.name,'mm3':amount})
assert not hard,hard
changes={}
for name,t in [('Deck_Rear',deck),('Cover_Front',cover)]:
    old=sources[name][1]
    assert bounds(t)==bounds(old) and t.lumps.count==1
    delta=(t.volume-old.volume)*1000
    assert (-1.5<delta<-.4) if name=='Deck_Rear' else (.001<delta<1)
    changes[name]={'before_mm3':old.volume*1000,'candidate_mm3':t.volume*1000,'delta_mm3':delta,'bounds_mm':bounds(t),'lumps':t.lumps.count}
out=Path(REPO_CAD)/'print_packages/v117_2026-12-15/_topology_preflight'
out.mkdir(parents=True,exist_ok=True)
temporary=None
try:
    temporary=app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    target=adsk.fusion.Design.cast(app.activeProduct)
    target.designType=adsk.fusion.DesignTypes.ParametricDesignType
    c=target.rootComponent
    bf=c.features.baseFeatures.add();bf.startEdit()
    try:
        c.bRepBodies.add(tbm.copy(deck),bf).name='Deck_Rear'
        c.bRepBodies.add(tbm.copy(cover),bf).name='Cover_Front'
    finally:bf.finishEdit()
    for b in c.bRepBodies:
        path=out/(b.name+'.stl')
        opt=target.exportManager.createSTLExportOptions(b,str(path))
        opt.unitType=adsk.fusion.DistanceUnits.MillimeterDistanceUnits
        opt.meshRefinement=adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
        opt.sendToPrintUtility=False
        assert target.exportManager.execute(opt)
finally:
    if temporary:temporary.close(False)
    doc.activate()
assert state==(doc.isModified,design.timeline.count,design.timeline.markerPosition)
report={'status':'preflight_candidates_exported','source_version':117,'document_modified':doc.isModified,
        'repairs':changes,'cover_added_material_clashes_gt_0_01_mm3':hard,
        'deck_cut_boxes_project_mm':[[183.99,y-3.51,54,191.01,y+3.51,54.021] for y in (126.5,156.5)],
        'cover_bridge_project_mm':[183.8,113,109.6,184.2,115,112.6],
        'reason':'Deck: 0.01mm high old hole-fill caps tangent to rail at x184; cover: outside of D18 post socket tangent to opening wall at x184,y114. Preserve all functional bore dimensions.',
        'candidate_directory':str(out),'chassis_unchanged':True}
Path(RESULT_PREFIX+'.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(report,ensure_ascii=False))
