import json
from pathlib import Path
import adsk.core,adsk.fusion
app=adsk.core.Application.get();docs=[d for d in app.documents if d.dataFile and d.dataFile.name=='autoDrommate chassis v1'];assert len(docs)==1
doc=docs[0];design=adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'));assert design
parts=[(o,b) for o in design.rootComponent.allOccurrences for b in o.bRepBodies if b.isSolid];d=doc.dataFile
fb=next(b for o,b in parts if b.name=='Floor_A');report={'status':'verify_floor_a_ruby_carrier_after_apply','version':d.versionNumber,'latest':d.latestVersion.versionNumber,'modified':doc.isModified,'solid_count':len(parts),'timeline_count':design.timeline.count,'timeline_marker':design.timeline.markerPosition,'floor_bounds':[[fb.boundingBox.minPoint.x*10,fb.boundingBox.maxPoint.x*10],[-fb.boundingBox.maxPoint.y*10,-fb.boundingBox.minPoint.y*10],[fb.boundingBox.minPoint.z*10,fb.boundingBox.maxPoint.z*10]],'scope':'Read only after job304 save'}
Path(RESULT_PREFIX+'.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(report,ensure_ascii=False))
