# Read existing chassis interfaces only. No edit, save, new document or old-job replay.
import hashlib
import json
from pathlib import Path
import adsk.core
import adsk.fusion
app=adsk.core.Application.get()
docs=[d for d in app.documents if d.dataFile and d.dataFile.name=='autoDrommate chassis v1']
report={'scope':'Read-only Ruby mount preparation; do not infer unknown real board/hole/JST dimensions.',
        'design_selection':{'sensor_face_to_ground_nominal_mm':6,'measured_test_distance_mm':'approximately5–7, not fixed6',
                            'initial_raw_threshold_gpio32':1270,'initial_raw_threshold_gpio33':1220,'black_is_below_threshold':True},
        'documents':[]}
def bounds(b):
    a=b.boundingBox
    return [[round(a.minPoint.x*10,6),round(a.maxPoint.x*10,6)],
            [round(-a.maxPoint.y*10,6),round(-a.minPoint.y*10,6)],
            [round(a.minPoint.z*10,6),round(a.maxPoint.z*10,6)]]
for doc in docs:
    design=adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
    if not design:continue
    parts=[(o,b) for o in design.rootComponent.allOccurrences for b in o.bRepBodies if b.isSolid]
    def snapshot():return {o.fullPathName+' | '+b.name:[bounds(b),round(b.volume*1000,6),b.faces.count,o.isLightBulbOn,b.isLightBulbOn] for o,b in parts}
    before=snapshot();state=[doc.isModified,design.timeline.count,design.timeline.markerPosition]
    interfaces=[]
    for o,b in parts:
        key=o.fullPathName+' | '+b.name
        if b.name in ['Floor_A','Front_Bumper','Skirt_FL','Skirt_FR'] or any(x in key.lower() for x in ['tcrt','ruby','infrared','ir sensor']):
            row={'key':key,'bounds_robot_mm':bounds(b),'volume_mm3':b.volume*1000,'faces':b.faces.count}
            if b.name=='Floor_A':
                holes=[]
                for face in b.faces:
                    cy=adsk.core.Cylinder.cast(face.geometry)
                    if not cy or abs(abs(cy.axis.z)-1)>1e-8:continue
                    holes.append({'xy_robot_mm':[cy.origin.x*10,-cy.origin.y*10],'diameter_mm':cy.radius*20,'surface_bounds_robot_mm':bounds(face)})
                row['vertical_cylindrical_surfaces']=holes
            interfaces.append(row)
    assert before==snapshot() and state==[doc.isModified,design.timeline.count,design.timeline.markerPosition]
    report['documents'].append({'name':doc.dataFile.name,'version':doc.dataFile.versionNumber,'latest':doc.dataFile.latestVersion.versionNumber,
      'modified':doc.isModified,'solids':len(parts),'timeline_count':design.timeline.count,'timeline_marker':design.timeline.markerPosition,
      'interfaces':interfaces,'source_snapshot':before,'source_geometry_display_unchanged':True,
      'source_snapshot_sha256':hashlib.sha256(json.dumps(before,sort_keys=True).encode('utf-8')).hexdigest()})
report['status']='read_only_interfaces_recorded' if report['documents'] else 'existing_chassis_not_open_no_changes'
Path(RESULT_PREFIX+'.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'status':report['status'],'documents':[{k:v for k,v in d.items() if k not in ['interfaces','source_snapshot']} for d in report['documents']]},ensure_ascii=False))
