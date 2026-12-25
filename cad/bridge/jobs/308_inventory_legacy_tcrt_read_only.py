import json
from pathlib import Path
import adsk.core,adsk.fusion
app=adsk.core.Application.get();docs=[d for d in app.documents if d.dataFile and d.dataFile.name=='autoDrommate chassis v1'];assert len(docs)==1
doc=docs[0];assert doc.dataFile.versionNumber==doc.dataFile.latestVersion.versionNumber==127
design=adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'));parts=[(o,b) for o in design.rootComponent.allOccurrences for b in o.bRepBodies if b.isSolid]
rows=[]
for o,b in parts:
 key=o.fullPathName+' | '+b.name
 if 'tcrt' in key.lower() or 'ir sensor' in key.lower():
  bb=b.boundingBox;rows.append({'key':key,'bounds_robot_mm':[[bb.minPoint.x*10,bb.maxPoint.x*10],[-bb.maxPoint.y*10,-bb.minPoint.y*10],[bb.minPoint.z*10,bb.maxPoint.z*10]],'volume_mm3':b.volume*1000,'faces':b.faces.count,'visible_occurrence':o.isLightBulbOn,'visible_body':b.isLightBulbOn})
report={'status':'legacy_tcrt_inventory_read_only','version':127,'rows':rows,'scope':'Read only; no delete/save'}
Path(RESULT_PREFIX+'.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(report,ensure_ascii=False))
