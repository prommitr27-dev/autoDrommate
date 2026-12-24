# Reopen the existing saved chassis; no geometry edit/save or old job replay.
import json
from pathlib import Path
import time
import adsk.core
import adsk.fusion
app=adsk.core.Application.get()
docs=[d for d in app.documents if d.dataFile and d.dataFile.name=='autoDrommate chassis v1']
assert len(docs)<=1
opened=False
if docs:doc=docs[0]
else:
    projects=[p for p in app.data.dataProjects if p.name=='d'];assert len(projects)==1
    files=[f for f in projects[0].rootFolder.dataFiles if f.name=='autoDrommate chassis v1'];assert len(files)==1
    assert files[0].latestVersion.versionNumber==124,'Unexpected newer revision; inspect before continuing'
    doc=app.documents.open(files[0].latestVersion);assert doc;opened=True
assert doc.activate()
for _ in range(100):
    design=adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
    if design and design.timeline.count==1017:
        solids=[b for o in design.rootComponent.allOccurrences for b in o.bRepBodies if b.isSolid]
        if len(solids)==378:break
    adsk.doEvents();time.sleep(.25)
assert design and len(solids)==378 and design.timeline.count==1017
report={'status':'existing_saved_v124_reopened_read_only','opened_existing_file':opened,
        'version':doc.dataFile.versionNumber,'latest':doc.dataFile.latestVersion.versionNumber,
        'modified':doc.isModified,'solid_count':len(solids),'timeline_count':design.timeline.count,
        'scope':'Existing project d, existing chassis only; no geometry/visibility edit, save or replay.'}
Path(RESULT_PREFIX+'.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
print(json.dumps(report))
