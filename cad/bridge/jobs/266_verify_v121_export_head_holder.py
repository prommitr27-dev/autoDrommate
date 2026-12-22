# Verify saved v121; export only the holder, not the reused Adapter/head stand-in.
import hashlib
import json
from pathlib import Path
import time
import adsk.core
import adsk.fusion
app=adsk.core.Application.get()
pre=json.loads(Path(RESULT_PREFIX).with_name('263_preflight_head_holder_12x11.json').read_text(encoding='utf-8'))
applied=json.loads(Path(RESULT_PREFIX).with_name('265_apply_head_holder_12x11.json').read_text(encoding='utf-8'))
assert applied['save_requested'] and applied['status']=='validated_save_requested_wait_for_version_verification'
doc=None
for _ in range(30):
    found=[d for d in app.documents if d.dataFile and d.dataFile.name=='autoDrommate chassis v1' and d.dataFile.versionNumber==121 and not d.isModified]
    if len(found)==1:doc=found[0];break
    adsk.doEvents();time.sleep(1)
assert doc,'Save not verified; inspect state rather than replay this job'
assert doc.dataFile.latestVersion.versionNumber==121
design=adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
assert design.attributes.itemByName('autoDrommate','head_holder_12x11_265')
assert design.timeline.count==design.timeline.markerPosition==990
state=(doc.isModified,design.timeline.count,design.timeline.markerPosition)
parts=[(o,b) for o in design.rootComponent.allOccurrences for b in o.bRepBodies if b.isSolid]
assert len(parts)==383
before=[(o.fullPathName,b.name,b.volume,b.faces.count,o.isLightBulbOn,b.isLightBulbOn) for o,b in parts]
def find(name):
    found=[(o,b) for o,b in parts if b.name==name];assert len(found)==1,name
    o,b=found[0];assert o.transform2.isEqualTo(adsk.core.Matrix3D.create());return b
holder=find('Brush_Head_Holder');head=find(pre['head_dummy']['new_name'])
assert abs(holder.volume*1000-pre['holder']['candidate_mm3'])<.001 and holder.lumps.count==1
assert abs(head.volume*1000-1320.)<.001 and head.lumps.count==1
assert not [b for _,b in parts if b.name==pre['head_dummy']['old_name']]
tbm=adsk.fusion.TemporaryBRepManager.get();cut=tbm.copy(holder)
assert tbm.booleanOperation(cut,tbm.copy(head),adsk.fusion.BooleanTypes.IntersectionBooleanType) and cut.volume*1000<.001
root=Path(REPO_CAD)/'print_packages';base=root/'v118_2026-12-15'
native=json.loads((base/'fusion_export_manifest.json').read_text(encoding='utf-8'))
manifest=json.loads((base/'print_manifest.json').read_text(encoding='utf-8'))
reuse=[]
patches={}
for directory in ['v119_N20_clearance_2026-12-21','v120_Deck_Door_clearance_2026-12-21']:
    pkg=root/directory
    nm=json.loads((pkg/'native_export_manifest.json').read_text(encoding='utf-8'))
    pm=json.loads((pkg/'print_manifest.json').read_text(encoding='utf-8'))
    for p in pm['parts']:
        meta=nm if p['part']=='Brush_Motor_Holder_N20' else nm['candidate_exports'][p['part']]
        patches[p['part']]=(directory,p,meta)
for item in native['parts']:
    if item['part']=='Brush_Head_Holder':continue
    b=find(item['body']);assert b.lumps.count==1
    if item['part'] in patches:
        directory,p,meta=patches[item['part']]
        assert abs(b.volume*1000-meta['brep_volume_mm3'])<.01 and b.faces.count==meta['brep_faces']
        path=root/directory/p['file'];version=p['source_version'];relative='../'+directory+'/'+p['file']
    else:
        p=next(p for p in manifest['parts'] if p['part']==item['part'])
        assert abs(b.volume*1000-item['brep_volume_mm3'])<.01 and b.faces.count==item['faces']
        path=base/p['file'];version=118;relative='../v118_2026-12-15/'+p['file']
    assert hashlib.sha256(path.read_bytes()).hexdigest()==p['sha256']
    reuse.append({'part':item['part'],'source_version':version,'file':relative,'sha256':p['sha256'],
                  'physical_plan':'reuse Joo old part; do not print this Adapter STL' if item['part']=='Brush_Adapter' else 'reference only; not a new print order'})
assert len(reuse)==32
out=root/'v121_HeadHolder_12x11_2026-12-22';assert not out.exists()
(out/'_raw_fusion').mkdir(parents=True);path=out/'_raw_fusion/Brush_Head_Holder.stl'
options=design.exportManager.createSTLExportOptions(holder,str(path))
options.unitType=adsk.fusion.DistanceUnits.MillimeterDistanceUnits
options.meshRefinement=adsk.fusion.MeshRefinementSettings.MeshRefinementHigh;options.sendToPrintUtility=False
assert design.exportManager.execute(options)
assert state==(doc.isModified,design.timeline.count,design.timeline.markerPosition)
assert before==[(o.fullPathName,b.name,b.volume,b.faces.count,o.isLightBulbOn,b.isLightBulbOn) for o,b in parts]
bridge=json.loads((Path.home()/'.claudebridge_done.json').read_text(encoding='utf-8'))
baseline=json.loads((Path(REPO_CAD)/'bridge/results/239_bridge_guard.json').read_text(encoding='utf-8'))['unchanged_original_state']
assert all(bridge.get(k)==v for k,v in baseline.items())
pending=[p.name for p in (Path(REPO_CAD)/'bridge/jobs').glob('*.py') if bridge.get(p.name)!=hashlib.sha256(p.read_bytes()).hexdigest()]
assert not pending,pending
report={'status':'saved_v121_verified_holder_exported_needs_mesh_validation','saved_version':121,
        'latest_cloud':doc.dataFile.latestVersion.versionNumber,'document_modified':doc.isModified,
        'solid_count':383,'timeline_count':990,'spec':pre['spec'],'holder':pre['holder'],'head_dummy':pre['head_dummy'],
        'candidate_exports':{'Brush_Head_Holder':{'file':str(path),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
                              'brep_volume_mm3':holder.volume*1000,'brep_faces':holder.faces.count,'brep_lumps':holder.lumps.count}},
        'unrelated_solids_unchanged':381,'print_scope':'Holder1; Adapter0 new prints, reuse Joo old Adapter',
        'unchanged_32_cad_file_references':reuse,'measured_head_intersection_mm3':0.,
        'pending_jobs':pending,'old_bridge_baseline_unchanged':True,'physical_fit':'not tested','milestone':'M1 open'}
Path(RESULT_PREFIX+'.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(out/'native_export_manifest.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({k:v for k,v in report.items() if k not in ['unchanged_32_cad_file_references','spec']},ensure_ascii=False))
