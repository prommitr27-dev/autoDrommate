# Read-only check of v125 against previously protected voids; report changes, never repair.
import json
from pathlib import Path
import adsk.core
import adsk.fusion
app=adsk.core.Application.get();doc=app.activeDocument
assert doc and doc.dataFile and doc.dataFile.versionNumber==doc.dataFile.latestVersion.versionNumber==125 and not doc.isModified
design=adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
assert design.timeline.count==design.timeline.markerPosition==1025
pre=json.loads(Path(RESULT_PREFIX).with_name('282_preflight_cleanup_catalog_aliases.json').read_text(encoding='utf-8'))
tbm=adsk.fusion.TemporaryBRepManager.get();INT=adsk.fusion.BooleanTypes.IntersectionBooleanType
def intersection(a,b):
    c=tbm.copy(a);assert tbm.booleanOperation(c,tbm.copy(b),INT);return max(0.,c.volume*1000)
def primitive(p):
    axis='xyz'.index(p['axis']);a=list(p['axis_point_fusion_mm']);b=list(a)
    a[axis],b[axis]=p['extent_fusion_mm']
    return tbm.createCylinderOrCone(adsk.core.Point3D.create(*[v/10 for v in a]),p['radii_mm'][0]/10,
                                  adsk.core.Point3D.create(*[v/10 for v in b]),p['radii_mm'][1]/10)
parts=[(o,b) for o in design.rootComponent.allOccurrences for b in o.bRepBodies if b.isSolid]
before=[(o.fullPathName,b.name,b.volume,b.faces.count,o.isLightBulbOn,b.isLightBulbOn) for o,b in parts]
checks=[];changes=[]
for name,p in pre['parts'].items():
    found=[b for o,b in parts if b.name==name];assert len(found)==1;body=found[0]
    for i,void in enumerate(p['protected_voids']):
        volume=intersection(body,primitive(void));baseline=p['protected_void_checks'][i]['after_material_mm3']
        row={'part':name,'index':i,'void':void,'v124_material_mm3':baseline,'v125_material_mm3':volume,'increase_mm3':volume-baseline}
        checks.append(row)
        if volume>baseline+.001:changes.append(row)
assert before==[(o.fullPathName,b.name,b.volume,b.faces.count,o.isLightBulbOn,b.isLightBulbOn) for o,b in parts]
assert not doc.isModified and design.timeline.count==design.timeline.markerPosition==1025
report={'status':'v125_protected_voids_readonly_comparison','version':125,'checked_surfaces':len(checks),
        'material_increases_above_0p001_mm3':changes,'checks':checks,
        'source_unchanged':True,'scope':'Report only; changed voids require purpose/source review before accepting or repairing v125.'}
Path(RESULT_PREFIX+'.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({k:v for k,v in report.items() if k!='checks'},ensure_ascii=False))
