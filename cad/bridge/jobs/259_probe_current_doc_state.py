# Read-only diagnostic: 258 stopped at the clean/latest-version guard before edits.
import json
from pathlib import Path
import adsk.core
import adsk.fusion
app=adsk.core.Application.get()
out=[]
for doc in app.documents:
    if not doc.dataFile or doc.dataFile.name!='autoDrommate chassis v1':continue
    design=adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
    record={'name':doc.name,'version':doc.dataFile.versionNumber,
            'latest':doc.dataFile.latestVersion.versionNumber,'modified':doc.isModified}
    if design:
        solids=[(o,b) for o in design.rootComponent.allOccurrences for b in o.bRepBodies if b.isSolid]
        record.update(solid_count=len(solids),timeline_count=design.timeline.count,
                      marker=design.timeline.markerPosition,
                      last_items=[{'name':design.timeline.item(i).name,
                                   'health':str(design.timeline.item(i).healthState),
                                   'message':design.timeline.item(i).errorOrWarningMessage}
                                  for i in range(max(0,design.timeline.count-6),design.timeline.count)])
        base=Path(REPO_CAD)/'print_packages'
        old=json.loads((base/'v118_2026-12-15/fusion_export_manifest.json').read_text(encoding='utf-8'))
        patch=json.loads((base/'v119_N20_clearance_2026-12-21/native_export_manifest.json').read_text(encoding='utf-8'))
        checks=[]
        for p in old['parts']:
            found=[(o,b) for o,b in solids if b.name==p['body']]
            if len(found)!=1:
                checks.append({'part':p['part'],'matches':len(found)});continue
            o,b=found[0]
            expected=patch['brep_volume_mm3'] if p['part']=='Brush_Motor_Holder_N20' else p['brep_volume_mm3']
            faces=patch['brep_faces'] if p['part']=='Brush_Motor_Holder_N20' else p['faces']
            checks.append({'part':p['part'],'volume_mm3':b.volume*1000,
                           'delta_from_verified119_mm3':b.volume*1000-expected,
                           'faces':b.faces.count,'faces119':faces,
                           'occurrence_identity':o.transform2.isEqualTo(adsk.core.Matrix3D.create())})
        record['print_part_geometry_checks']=checks
    out.append(record)
report={'status':'read_only_runtime_probe','chassis_documents':out,
        'active_document':app.activeDocument.name if app.activeDocument else None,
        'action':'No geometry/visibility/timeline change, no save or old job replay.'}
Path(RESULT_PREFIX+'.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(report,ensure_ascii=False))
