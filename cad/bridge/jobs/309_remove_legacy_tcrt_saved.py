import json
from pathlib import Path
import adsk.core,adsk.fusion
app=adsk.core.Application.get();docs=[d for d in app.documents if d.dataFile and d.dataFile.name=='autoDrommate chassis v1'];assert len(docs)==1
doc=docs[0];assert doc.dataFile.versionNumber==doc.dataFile.latestVersion.versionNumber==127
design=adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'));assert design.timeline.count==design.timeline.markerPosition==1049
parts=[(o,b) for o in design.rootComponent.allOccurrences for b in o.bRepBodies if b.isSolid]
keys=[o.fullPathName for o,b in parts if 'tcrt' in (o.fullPathName+' | '+b.name).lower() or 'ir sensor' in (o.fullPathName+' | '+b.name).lower()]
assert len(keys)==4
before=[(o.fullPathName,b.name,b.volume,b.faces.count,o.isLightBulbOn,b.isLightBulbOn) for o,b in parts if 'tcrt' not in (o.fullPathName+' | '+b.name).lower() and 'ir sensor' not in (o.fullPathName+' | '+b.name).lower()]
removed=[]
for o,b in list(parts):
 key=o.fullPathName+' | '+b.name
 if 'tcrt' in key.lower() or 'ir sensor' in key.lower():
  removed.append(key);assert o.deleteMe()
parts2=[(o,b) for o in design.rootComponent.allOccurrences for b in o.bRepBodies if b.isSolid]
after=[(o.fullPathName,b.name,b.volume,b.faces.count,o.isLightBulbOn,b.isLightBulbOn) for o,b in parts2]
assert len(removed)==4 and len(parts2)==374 and set((a[0],a[1]) for a in before)==set((a[0],a[1]) for a in after)
for a,b in zip(sorted(before),sorted(after)):assert a[0:4]==b[0:4] and a[4:]==b[4:]
assert doc.save('Remove obsolete TCRT5000 dummy and PCB reference bodies; Ruby replaces legacy IR (309)')
report={'status':'obsolete_tcrt_removed_saved','version_before':127,'version_after':doc.dataFile.versionNumber,'latest_cloud':doc.dataFile.latestVersion.versionNumber,'removed':removed,'solid_count_after':len(parts2),'timeline_after':design.timeline.count,'other_solids_unchanged':True,'scope':'Removed only four legacy TCRT/IR dummy/reference occurrences; Floor_A holes, Ruby carrier, wiring and production solids untouched'}
Path(RESULT_PREFIX+'.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(report,ensure_ascii=False))
