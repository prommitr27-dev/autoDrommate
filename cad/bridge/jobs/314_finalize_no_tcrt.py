import json
from pathlib import Path
import adsk.core,adsk.fusion
app=adsk.core.Application.get();doc=next(d for d in app.documents if d.dataFile and d.dataFile.name=='autoDrommate chassis v1');design=adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'));parts=[(o,b) for o in design.rootComponent.allOccurrences for b in o.bRepBodies if b.isSolid];assert not any('tcrt' in (o.fullPathName+' | '+b.name).lower() or 'ir sensor' in (o.fullPathName+' | '+b.name).lower() for o,b in parts);assert len(parts)==374
assert doc.save('Finalize removal of obsolete TCRT5000 references; Ruby is active IR sensor (314)')
report={'status':'saved_without_legacy_tcrt','version':doc.dataFile.versionNumber,'latest_cloud':doc.dataFile.latestVersion.versionNumber,'modified':doc.isModified,'solid_count':len(parts),'timeline':design.timeline.count,'legacy_tcrt_present':False}
Path(RESULT_PREFIX+'.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(report,ensure_ascii=False))
