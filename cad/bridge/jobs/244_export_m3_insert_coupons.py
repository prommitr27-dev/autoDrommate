# Job244: finalize restored assembly display, then export local PETG coupons.
# Temporary coupon document only; no new robot project or old job replay.
import json
import math
import traceback
from pathlib import Path
import adsk.core
import adsk.fusion

app=adsk.core.Application.get()
robot_doc=app.activeDocument
robot=adsk.fusion.Design.cast(app.activeProduct)
if robot is None or robot_doc.dataFile is None or robot_doc.dataFile.name!='autoDrommate chassis v1':
    raise RuntimeError('Original chassis must be active')
if robot_doc.dataFile.versionNumber not in (115,116) or not robot.attributes.itemByName('autoDrommate','heatset_M3_OD4_L5_242'):
    raise RuntimeError('Requires confirmed insert design from job242')
verified=json.loads(Path(RESULT_PREFIX).with_name('243_verify_confirmed_heatsets.json').read_text(encoding='utf-8'))
if verified['status']!='verified':
    raise RuntimeError('Verify insert geometry first')
out=(Path(REPO_CAD)/'prototypes'/'heatset_M3_OD4_L5_2026-12-15').resolve()
if not out.is_relative_to(Path(REPO_CAD).resolve()):
    raise RuntimeError('Output outside repository CAD directory')
names=['M3_OD4_L5_THROUGH_5mm.stl','M3_OD4_L5_BLIND_6mm.stl','M3_OD4_L5_test_coupons.f3d','coupon_preview.png']
if any((out/n).exists() for n in names):
    raise RuntimeError('Coupon files already exist: do not overwrite or repeat')

def snapshot():
    return {o.fullPathName+' | '+b.name:(b.volume*1000,b.faces.count)
            for o in robot.rootComponent.allOccurrences for b in o.bRepBodies if b.isSolid}

before=snapshot()
if len(before)!=383:
    raise RuntimeError('Unexpected chassis solid count')
deck=next(b for o in robot.rootComponent.allOccurrences for b in o.bRepBodies if b.name=='Deck_Rear')
blue_source=deck.appearance
report={'status':'started','source_version':robot_doc.dataFile.versionNumber,
        'candidate_pilot_diameters_mm':[3.6,3.8,4.0],
        'candidates_are_assumptions':True,'confirmed_insert_mm':{'thread':'M3','OD':4,'L':5},
        'notch_code':{'1':3.6,'2':3.8,'3':4.0},
        'orientation':'Three holes left-to-right, front edge has 1/2/3 notches; 3x3 corner key at front-left',
        'purpose':'Installation/fit coupons only; not robot print release or certified pull-out strength',
        'files':names}
coupon_doc=None
try:
    # UnisolateAll executes after the prior Bridge callback, leaving display dirty.
    # Persist that restored display now, with no new chassis geometry modifications.
    if robot_doc.isModified:
        if not robot_doc.save('Restore assembly display after confirmed M3 OD4 L5 inserts; geometry unchanged from 242 (244)'):
            raise RuntimeError('Could not finalize restored display')
        report['restored_display_save_requested']=True
    out.mkdir(parents=True,exist_ok=True)
    coupon_doc=app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    d=adsk.fusion.Design.cast(app.activeProduct)
    d.designType=adsk.fusion.DesignTypes.ParametricDesignType
    root=d.rootComponent
    # Fusion assigns the root component name; the archive filename identifies
    # this local test fixture without renaming the chassis or creating a project.
    tbm=adsk.fusion.TemporaryBRepManager.get()
    DIF=adsk.fusion.BooleanTypes.DifferenceBooleanType
    M=lambda x,y,z:adsk.core.Point3D.create(x/10,-y/10,z/10)
    V=adsk.core.Vector3D.create

    def box(x0,y0,z0,x1,y1,z1):
        return tbm.createBox(adsk.core.OrientedBoundingBox3D.create(M((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),V(1,0,0),V(0,1,0),
                            (x1-x0)/10,(y1-y0)/10,(z1-z0)/10))

    def cut(target,tool):
        if not tbm.booleanOperation(target,tool,DIF):
            raise RuntimeError('Coupon cut failed')

    planned=[]
    for kind,y0,height,depth,filename in [('THROUGH',0,5,5,names[0]),('BLIND',28,8,6,names[1])]:
        t=box(0,y0,0,64,y0+18,height)
        cut(t,box(0,y0,-.1,3,y0+3,height+.1))
        for n,(x,diameter) in enumerate(zip((12,32,52),(3.6,3.8,4.0)),1):
            z0=-.1 if kind=='THROUGH' else height-depth
            cut(t,tbm.createCylinderOrCone(M(x,y0+9,z0),diameter/20,M(x,y0+9,height+.1),diameter/20))
            for mark in range(n):
                xa=x-(n-1)+mark*2-.5
                cut(t,box(xa,y0,-.1,xa+1,y0+1,height+.1))
        expected=64*18*height-9*height-6*height-sum(math.pi*(diameter/2)**2*depth for diameter in (3.6,3.8,4.0))
        if t.lumps.count!=1 or abs(t.volume*1000-expected)>.05:
            raise RuntimeError('Coupon volume/topology differs from expected')
        planned.append((kind,t,filename,height,depth))
    bf=root.features.baseFeatures.add()
    bf.startEdit()
    try:
        for kind,t,_,height,depth in planned:
            root.bRepBodies.add(tbm.copy(t),bf).name='PETG '+kind+' coupon D3.6_3.8_4.0 height'+str(height)+' depth'+str(depth)
    finally:
        bf.finishEdit()
    blue=d.appearances.addByCopy(blue_source,'autoDrommate printed PETG blue')
    for b in bf.bodies:
        b.appearance=blue
    report['coupons']=[]
    for b,(kind,t,filename,height,depth) in zip(root.bRepBodies,planned):
        opt=d.exportManager.createSTLExportOptions(b,str(out/filename))
        opt.unitType=adsk.fusion.DistanceUnits.MillimeterDistanceUnits
        opt.isBinaryFormat=True
        opt.sendToPrintUtility=False
        opt.meshRefinement=adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
        if not d.exportManager.execute(opt):
            raise RuntimeError('STL export failed '+filename)
        report['coupons'].append({'kind':kind,'size_mm':[64,18,height],'hole_depth_mm':depth,
                                  'volume_mm3':b.volume*1000,'lumps':b.lumps.count,'filename':filename})
    archive=d.exportManager.createFusionArchiveExportOptions(str(out/names[2]))
    if not d.exportManager.execute(archive):
        raise RuntimeError('Local Fusion archive export failed')
    vp=app.activeViewport
    cam=vp.camera
    cam.target=M(32,23,4)
    cam.eye=M(110,105,110)
    cam.upVector=V(0,0,1)
    cam.isFitView=True
    vp.camera=cam
    vp.refresh()
    adsk.doEvents()
    if not vp.saveAsImageFile(str(out/names[3]),1600,1000):
        raise RuntimeError('Coupon preview export failed')
    report['status']='exported'
except Exception:
    report['status']='failed'
    report['error']=traceback.format_exc()
    raise
finally:
    # Only discard the temporary unsaved document created in this job.
    if coupon_doc is not None:
        coupon_doc.close(False)
    robot_doc.activate()
    after=snapshot()
    unchanged=set(before)==set(after) and all(before[k][1]==after[k][1] and abs(before[k][0]-after[k][0])<.01 for k in before)
    report['chassis_geometry_unchanged']=unchanged
    report['chassis_version_after']=robot_doc.dataFile.versionNumber
    report['chassis_modified_after']=robot_doc.isModified
    Path(RESULT_PREFIX+'.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    if not unchanged:
        raise RuntimeError('Original chassis changed during coupon export')
print(json.dumps(report,ensure_ascii=False))
