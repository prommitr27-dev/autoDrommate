# Read metadata only after the recovered-tab state changed between293 and294.
import json
from pathlib import Path
import adsk.core
import adsk.fusion
app=adsk.core.Application.get()
docs=[d for d in app.documents if d.name.startswith('autoDrommate chassis v1')]
assert len(docs)==1
doc=docs[0]
design=adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
assert design
state=[doc.isModified,design.timeline.count,design.timeline.markerPosition]
report={'status':'current_revision_metadata_read_only','name':doc.name,
    'data_file_name':doc.dataFile.name if doc.dataFile else None,
    'version':doc.dataFile.versionNumber if doc.dataFile else None,
    'latest':doc.dataFile.latestVersion.versionNumber if doc.dataFile else None,
    'modified':doc.isModified,'timeline_count':design.timeline.count,'timeline_marker':design.timeline.markerPosition,
    'scope':'Metadata only; no edit, save, open, activation, old-job replay or print'}
assert state==[doc.isModified,design.timeline.count,design.timeline.markerPosition]
Path(RESULT_PREFIX+'.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(report,ensure_ascii=False))
