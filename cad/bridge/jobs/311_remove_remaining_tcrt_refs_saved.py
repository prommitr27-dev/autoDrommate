import json
from pathlib import Path
import adsk.core,adsk.fusion
app=adsk.core.Application.get();docs=[d for d in app.documents if d.dataFile and d.dataFile.name=='autoDrommate chassis v1'];assert len(docs)==1
doc=docs[0];assert doc.dataFile.versionNumber==doc.dataFile.latestVersion.versionNumber==127
design=adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'));parts=[(o,b) for o in design.rootComponent.allOccurrences for b in o.bRepBodies if b.isSolid]
legacy=[(o,b,o.fullPathName+' | '+b.name) for o,b in parts if 'tcrt' in (o.fullPathName+' | '+b.name).lower() or 'ir sensor' in (o.fullPathName+' | '+b.name).lower()]
assert len(legacy)==2
removed=[x[2] for x in legacy]
for o,b,key in legacy: assert o.deleteMe()
parts2=[(o,b) for o in design.rootComponent.allOccurrences for b in o.bRepBodies if b.isSolid]
assert len(parts2)==374
assert not any('tcrt' in (o.fullPathName+' | '+b.name).lower() or 'ir sensor' in (o.fullPathName+' | '+b.name).lower() for o,b in parts2)
assert doc.save('Remove remaining obsolete TCRT5000 PCB references; Ruby replaces legacy IR (311)')
report={'status':'all_legacy_tcrt_removed_saved','version_before':127,'version_after':doc.dataFile.versionNumber,'latest_cloud':doc.dataFile.latestVersion.versionNumber,'removed':removed,'solid_count_after':len(parts2),'timeline_after':design.timeline.count,'scope':'Removed remaining two TCRT PCB reference occurrences after two dummy sensors were removed by previous failed job; Floor_A, Ruby carrier, holes and production bodies untouched'}
Path(RESULT_PREFIX+'.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(report,ensure_ascii=False))
