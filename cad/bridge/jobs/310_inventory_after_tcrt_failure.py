import json
from pathlib import Path
import adsk.core,adsk.fusion
app=adsk.core.Application.get();docs=[d for d in app.documents if d.dataFile and d.dataFile.name=='autoDrommate chassis v1'];assert len(docs)==1
doc=docs[0];design=adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'));parts=[(o,b) for o in design.rootComponent.allOccurrences for b in o.bRepBodies if b.isSolid]
rows=[]
for o,b in parts:
 key=o.fullPathName+' | '+b.name
 if 'tcrt' in key.lower() or 'ir sensor' in key.lower():rows.append(key)
print(json.dumps({'version':doc.dataFile.versionNumber,'latest':doc.dataFile.latestVersion.versionNumber,'modified':doc.isModified,'solids':len(parts),'legacy_rows':rows},ensure_ascii=False))
