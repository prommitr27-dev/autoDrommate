# Open the existing cloud chassis only. No new project/document, edit or save.
import json
from pathlib import Path
import time
import adsk.core
import adsk.fusion
app=adsk.core.Application.get()
docs=[d for d in app.documents if d.dataFile and d.dataFile.name=='autoDrommate chassis v1']
assert len(docs)<=1
opened=False
if docs:
    doc=docs[0]
else:
    projects=[p for p in app.data.dataProjects if p.name=='d']
    assert len(projects)==1,'Expected the already observed existing project d; do not create a project'
    files=[f for f in projects[0].rootFolder.dataFiles if f.name=='autoDrommate chassis v1']
    assert len(files)==1,'Expected one existing chassis file'
    doc=app.documents.open(files[0].latestVersion)
    assert doc;opened=True
assert doc.activate()
design=None
for _ in range(120):
    design=adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
    if design and design.timeline.count>=986:
        solids=[b for o in design.rootComponent.allOccurrences for b in o.bRepBodies if b.isSolid]
        if len(solids)>=383:break
    adsk.doEvents();time.sleep(.25)
report={'status':'existing_chassis_opened_read_only','opened_existing_file':opened,
        'file':doc.dataFile.name,'version':doc.dataFile.versionNumber,
        'latest':doc.dataFile.latestVersion.versionNumber,'modified':doc.isModified,
        'timeline_count':design.timeline.count if design else None,
        'solid_count':len(solids) if design and 'solids' in globals() else None,
        'scope':'Opened existing cloud file; no geometry/visibility edit, save, new project or old job replay.'}
Path(RESULT_PREFIX+'.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(report,ensure_ascii=False))
