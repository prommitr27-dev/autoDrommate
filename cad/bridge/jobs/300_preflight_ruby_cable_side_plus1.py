# New trial generation only. Preserve every source body and pre-existing dirty state.
import hashlib
import importlib.util
import json
from pathlib import Path
import adsk.core
import adsk.fusion
app=adsk.core.Application.get()
docs=[d for d in app.documents if (d.dataFile and d.dataFile.name=='autoDrommate chassis v1') or d.name.startswith('autoDrommate chassis v1')]
assert len(docs)==1
doc=docs[0]
if doc.dataFile:
    assert doc.dataFile.versionNumber==doc.dataFile.latestVersion.versionNumber==126
design=adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
assert design.timeline.count==design.timeline.markerPosition==1025
parts=[(o,b) for o in design.rootComponent.allOccurrences for b in o.bRepBodies if b.isSolid]
assert len(parts)==378
def snapshot():
    result={}
    for o,b in parts:
        bb=b.boundingBox
        result[o.fullPathName+' | '+b.name]=[[[bb.minPoint.x*10,bb.maxPoint.x*10],[-bb.maxPoint.y*10,-bb.minPoint.y*10],[bb.minPoint.z*10,bb.maxPoint.z*10]],b.volume*1000,b.faces.count,o.isLightBulbOn,b.isLightBulbOn]
    return result
before=snapshot()
previous=json.loads(Path(REPO_CAD,'bridge/results/291_open_v125_ruby_interfaces_read_only.json').read_text(encoding='utf-8'))['source_snapshot']
assert before.keys()==previous.keys()
for key,a in before.items():
    b=previous[key]
    assert a[2]==b[2] and abs(a[1]-b[1])<1e-6,key
    assert all(abs(a[0][i][j]-b[0][i][j])<1e-6 for i in range(3) for j in range(2)),key
source_state=[doc.isModified,design.timeline.count,design.timeline.markerPosition]
helper_path=Path(REPO_CAD,'bridge/helpers/ruby_adjustable_trial_cable_side_plus1.py')
spec=importlib.util.spec_from_file_location('ruby_trial293',helper_path)
helper=importlib.util.module_from_spec(spec)
spec.loader.exec_module(helper)
shapes,analysis=helper.build(parts,cable_side_offset_mm=2.6)
analysis['cable_side_offset_mm']=2.6
analysis['additional_shift_from_299_mm']=1.0
analysis['shift_direction']='toward JST/cable channel'
directory=Path(REPO_CAD,'print_candidates/Ruby_Adjustable_2026-12-24/_native_preflight_300_cable_side_plus1')
assert not directory.exists()
directory.mkdir(parents=True)
camera=app.activeViewport.camera
temporary=None
files=[]
try:
    temporary=app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    target=adsk.fusion.Design.cast(app.activeProduct)
    target.designType=adsk.fusion.DesignTypes.ParametricDesignType
    tbm=adsk.fusion.TemporaryBRepManager.get()
    for name,shape in shapes.items():
        occurrence=target.rootComponent.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        component=occurrence.component
        component.name=name
        feature=component.features.baseFeatures.add()
        feature.startEdit()
        try: assert component.bRepBodies.add(tbm.copy(shape),feature)
        finally: feature.finishEdit()
        assert feature.bodies.count==1
        actual=feature.bodies.item(0)
        actual.name=name
        assert abs(actual.volume-shape.volume)<1e-6
        stl=directory/(name+'.stl')
        option=target.exportManager.createSTLExportOptions(actual,str(stl))
        option.unitType=adsk.fusion.DistanceUnits.MillimeterDistanceUnits
        option.meshRefinement=adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
        option.sendToPrintUtility=False
        assert target.exportManager.execute(option)
        f3d=None
        if 'Shim' not in name:
            f3d=directory/(name+'.f3d')
            assert target.exportManager.execute(target.exportManager.createFusionArchiveExportOptions(str(f3d),component))
        files.append({'name':name,'stl':str(stl),'sha256':hashlib.sha256(stl.read_bytes()).hexdigest(),
                      'native_volume_mm3':actual.volume*1000,'f3d':str(f3d) if f3d else None})
finally:
    if temporary: temporary.close(False)
    doc.activate()
    app.activeViewport.camera=camera
    app.activeViewport.refresh()
assert before==snapshot()
assert source_state==[doc.isModified,design.timeline.count,design.timeline.markerPosition]
report={'status':'ruby_adjustable_trials_exported_source_v125_preserved',
        'source_document_name':doc.name,'source_saved_version':doc.dataFile.versionNumber if doc.dataFile else None,
        'source_state_before_after':source_state,'source_geometry_visibility_unchanged':True,
        'source_solid_count':len(parts),'analysis':analysis,'files':files,
        'helper_sha256':hashlib.sha256(helper_path.read_bytes()).hexdigest(),
        'next':'Independent mesh checks; small fit stand only. Do not print full Floor_A candidate or apply source from this trial.'}
Path(RESULT_PREFIX+'.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(report,ensure_ascii=False))

