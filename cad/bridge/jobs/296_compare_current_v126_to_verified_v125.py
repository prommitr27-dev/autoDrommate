# Revision reconciliation only; no geometry, display or save operations.
import json
from pathlib import Path
import adsk.core
import adsk.fusion
app=adsk.core.Application.get()
docs=[d for d in app.documents if d.dataFile and d.dataFile.name=='autoDrommate chassis v1']
assert len(docs)==1
doc=docs[0]
assert doc.dataFile.versionNumber==doc.dataFile.latestVersion.versionNumber==126
design=adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
state=[doc.isModified,design.timeline.count,design.timeline.markerPosition]
parts=[(o,b) for o in design.rootComponent.allOccurrences for b in o.bRepBodies if b.isSolid]
def snapshot():
    result={}
    for o,b in parts:
        bb=b.boundingBox
        result[o.fullPathName+' | '+b.name]=[[[bb.minPoint.x*10,bb.maxPoint.x*10],[-bb.maxPoint.y*10,-bb.minPoint.y*10],[bb.minPoint.z*10,bb.maxPoint.z*10]],b.volume*1000,b.faces.count,o.isLightBulbOn,b.isLightBulbOn]
    return result
before=snapshot()
old=json.loads(Path(REPO_CAD,'bridge/results/291_open_v125_ruby_interfaces_read_only.json').read_text(encoding='utf-8'))['source_snapshot']
changes=[]
display=[]
for key in sorted(set(old)|set(before)):
    if key not in old or key not in before:
        changes.append({'key':key,'reason':'added_or_removed'})
        continue
    a,b=before[key],old[key]
    error=max([abs(a[1]-b[1])]+[abs(a[0][i][j]-b[0][i][j]) for i in range(3) for j in range(2)])
    if error>1e-6 or a[2]!=b[2]: changes.append({'key':key,'max_numeric_delta':error,'faces':[a[2],b[2]]})
    if a[3:]!=b[3:]: display.append(key)
assert before==snapshot()
assert state==[doc.isModified,design.timeline.count,design.timeline.markerPosition]
report={'status':'current_v126_compared_read_only','version':126,'latest':126,'modified':doc.isModified,
    'timeline_count':design.timeline.count,'timeline_marker':design.timeline.markerPosition,
    'solid_count':len(parts),'geometry_differences_from_v125':changes,'visibility_differences_from_v125':display,
    'source_unchanged_during_check':True,
    'limits':'Comparison uses all body names, bounds, volume, face counts and visibility. No attribution of the126 save; no instruction to re-export unchanged print files.',
    'scope':'Read only; no edit, save, activation, export, old-job replay or print'}
Path(RESULT_PREFIX+'.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(report,ensure_ascii=False))
