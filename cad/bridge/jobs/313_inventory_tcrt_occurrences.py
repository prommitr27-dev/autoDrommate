import json
from pathlib import Path
import adsk.core,adsk.fusion
app=adsk.core.Application.get();doc=next(d for d in app.documents if d.dataFile and d.dataFile.name=='autoDrommate chassis v1');design=adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'));parts=[(o,b) for o in design.rootComponent.allOccurrences for b in o.bRepBodies if b.isSolid];rows=[]
for o,b in parts:
 key=o.fullPathName+' | '+b.name
 if 'tcrt' in key.lower() or 'ir sensor' in key.lower():rows.append({'occ':o.fullPathName,'body':b.name})
print(json.dumps({'version':doc.dataFile.versionNumber,'modified':doc.isModified,'rows':rows},ensure_ascii=False))
