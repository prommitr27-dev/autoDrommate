# Read current native state after GitHub PR5/PR6 discovery. Never edit/save/export.
import json
from pathlib import Path
import adsk.core
import adsk.fusion
app=adsk.core.Application.get()
docs=[d for d in app.documents if d.dataFile and d.dataFile.name=='autoDrommate chassis v1']
report={'scope':'Read only current model; no edit/save/export/replay','documents':[]}
for doc in docs:
    design=adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
    if not design:continue
    parts=[(o,b) for o in design.rootComponent.allOccurrences for b in o.bRepBodies if b.isSolid]
    def bounds(b):
        a=b.boundingBox
        return [[round(a.minPoint.x*10,6),round(a.maxPoint.x*10,6)],
                [round(-a.maxPoint.y*10,6),round(-a.minPoint.y*10,6)],
                [round(a.minPoint.z*10,6),round(a.maxPoint.z*10,6)]]
    snap={o.fullPathName+' | '+b.name:[bounds(b),round(b.volume*1000,6),b.faces.count,o.isLightBulbOn,b.isLightBulbOn] for o,b in parts}
    rows={}
    for name in ['Floor_B','Deck_Front','Deck_Rear','Cover_Front','Cover_Rear']:
        bodies=[b for o,b in parts if b.name==name]
        if len(bodies)!=1:rows[name]={'matches':len(bodies)};continue
        b=bodies[0];holes=[]
        for face in b.faces:
            cy=adsk.core.Cylinder.cast(face.geometry)
            if cy and abs(abs(cy.axis.z)-1)<1e-8:
                holes.append({'xy_mm':[cy.origin.x*10,-cy.origin.y*10],'diameter_mm':cy.radius*20})
        rows[name]={'volume_mm3':b.volume*1000,'faces':b.faces.count,'lumps':b.lumps.count,'bounds_robot_mm':bounds(b),'vertical_cylinders':holes}
    report['documents'].append({'name':doc.dataFile.name,'version':doc.dataFile.versionNumber,'latest':doc.dataFile.latestVersion.versionNumber,
        'modified':doc.isModified,'solids':len(parts),'timeline_count':design.timeline.count,'timeline_marker':design.timeline.markerPosition,
        'cleanup283_tag_present':bool(design.attributes.itemByName('autoDrommate','retired_hole_cleanup_283')),
        'parts':rows,'snapshot':snap})
Path(RESULT_PREFIX+'.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'documents':[{k:v for k,v in d.items() if k not in ['snapshot','parts']} for d in report['documents']]},ensure_ascii=False))
