# User explicitly requests showing all hidden parts; display only, no geometry/save.
import json
from pathlib import Path
import adsk.core
import adsk.fusion
app=adsk.core.Application.get()
doc=app.activeDocument;assert doc and doc.dataFile and doc.dataFile.name=='autoDrommate chassis v1'
assert doc.dataFile.versionNumber==doc.dataFile.latestVersion.versionNumber==122
design=adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
assert design.timeline.count==design.timeline.markerPosition==992
pre=json.loads(Path(RESULT_PREFIX).with_name('273_preflight_remove_handle.json').read_text(encoding='utf-8'))
parts=[(o,b) for o in design.rootComponent.allOccurrences for b in o.bRepBodies if b.isSolid]
assert len(parts)==383
def bounds(b):
    a=b.boundingBox
    return [[round(a.minPoint.x*10,6),round(a.maxPoint.x*10,6)],
            [round(-a.maxPoint.y*10,6),round(-a.minPoint.y*10,6)],
            [round(a.minPoint.z*10,6),round(a.maxPoint.z*10,6)]]
def snapshot():return {o.fullPathName+' | '+b.name:[bounds(b),round(b.volume*1000,6),b.faces.count,o.isLightBulbOn,b.isLightBulbOn] for o,b in parts}
before=snapshot();assert set(before)==set(pre['source_snapshot'])
assert all(before[k][:3]==v[:3] for k,v in pre['source_snapshot'].items())
camera=app.activeViewport.camera
shown_occ=0;shown_bodies=0
for o in design.rootComponent.allOccurrences:
    if not o.isLightBulbOn:o.isLightBulbOn=True;shown_occ+=1
    for b in o.bRepBodies:
        if not b.isLightBulbOn:b.isLightBulbOn=True;shown_bodies+=1
    for b in o.component.meshBodies:
        if not b.isLightBulbOn:b.isLightBulbOn=True;shown_bodies+=1
for b in design.rootComponent.bRepBodies:
    if not b.isLightBulbOn:b.isLightBulbOn=True;shown_bodies+=1
app.activeViewport.camera=camera;app.activeViewport.refresh()
after=snapshot()
assert all(after[k][:3]==v[:3] for k,v in before.items())
assert all(row[3:] == [True,True] for row in after.values())
assert design.timeline.count==design.timeline.markerPosition==992
report={'status':'all_existing_parts_shown_geometry_unchanged','version':122,'solid_count':383,
        'timeline_count':992,'source_state':[doc.isModified,992,992],'source_snapshot':after,
        'shown_occurrences':shown_occ,'shown_bodies':shown_bodies,
        'all_existing_solids_lightbulbs_on':True,'camera_preserved':True,'saved':False}
Path(RESULT_PREFIX+'.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({k:v for k,v in report.items() if k!='source_snapshot'},ensure_ascii=False))
