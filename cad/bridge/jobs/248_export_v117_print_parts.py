# New read-only STL snapshot from saved v117. No old script/job replay, CAD edits or save.
import json
import hashlib
import traceback
from pathlib import Path
import adsk.core
import adsk.fusion

PARTS=['Floor_A','Floor_B','Deck_Front','Deck_Rear','Brush_Head_Holder','Brush_Motor_Holder_N20',
       'Brush_Adapter','Debris_Tray','Brush_Guard','Cover_Front','Cover_Rear','Skirt_FL','Skirt_FR',
       'Skirt_RL','Skirt_RR','Battery_Door','Face_Plate','Eye_L','Eye_R','Front_Grille','Fender_L','Fender_R',
       'Camera_Window_Cap','Front_Bumper','PanTilt_Shroud','Top_Handle','Wheel_Liner_L','Wheel_Liner_R',
       'Fan_Cover','Stripe_L','Stripe_R','Cover_Post_L','Cover_Post_R']
app=adsk.core.Application.get()
docs=[d for d in app.documents if d.dataFile and d.dataFile.name=='autoDrommate chassis v1' and d.dataFile.versionNumber==117]
if len(docs)!=1:
    raise RuntimeError('Expected one saved original v117')
doc=docs[0]
design=adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
if design is None or doc.isModified:
    raise RuntimeError('Requires unmodified v117')
root=design.rootComponent
before=(doc.isModified,design.timeline.count,design.timeline.markerPosition)
allb=[(o,b) for o in root.allOccurrences for b in o.bRepBodies if b.isSolid]
if len(allb)!=383:
    raise RuntimeError('Unexpected source solid count')
out=(Path(REPO_CAD)/'print_packages'/'v117_2026-12-15').resolve()
if not out.is_relative_to(Path(REPO_CAD).resolve()):
    raise RuntimeError('Output outside repository CAD directory')
raw=out/'_raw_fusion'
raw.mkdir(parents=True,exist_ok=True)
manifest_path=out/'fusion_export_manifest.json'
if manifest_path.exists():
    raise RuntimeError('Export manifest already exists; inspect/continue packaging rather than repeating export')

def bounds(b):
    k=b.boundingBox
    return [[k.minPoint.x*10,k.maxPoint.x*10],[k.minPoint.y*10,k.maxPoint.y*10],[k.minPoint.z*10,k.maxPoint.z*10]]

def linked(o):
    while o:
        if o.isReferencedComponent:
            return True
        o=o.assemblyContext
    return False

def match(name,key):
    return name==key or name.startswith(key+' ') or name.startswith(key+'_v')

report={'status':'inventory','source_design':'autoDrommate chassis v1','source_version':117,
        'units':'mm','expected_printed_parts':len(PARTS),'parts':[],
        'excludes':'All bought parts, electronics/fasteners/stand-ins, reused old Pan-Tilt; no G-code',
        'release_status':'STL preparation snapshot, physical fit/IR/insert pilot selection still pending'}
def write():
    manifest_path.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')

selected=[]
missing=[]
for i,key in enumerate(PARTS,1):
    matches=[(o,b) for o,b in allb if match(b.name,key) and not linked(o)]
    if len(matches)!=1:
        missing.append({'part':key,'matches':[o.fullPathName+' | '+b.name for o,b in matches]})
        continue
    o,b=matches[0]
    planar=[]
    for f in b.faces:
        p=adsk.core.Plane.cast(f.geometry)
        if p:
            n=p.normal
            sign=-1 if f.isParamReversed else 1
            planar.append({'area_mm2':f.area*100,'outward_normal':[n.x*sign,n.y*sign,n.z*sign]})
    planar.sort(key=lambda f:f['area_mm2'],reverse=True)
    filename=f'{i:02d}_{key}.stl'
    row={'index':i,'part':key,'quantity':1,'component':o.component.name,'occurrence':o.fullPathName,
         'body':b.name,'source_bounds_fusion_mm':bounds(b),'brep_volume_mm3':b.volume*1000,
         'brep_lumps':b.lumps.count,'faces':b.faces.count,'largest_planar_faces':planar[:8],
         'raw_file':'_raw_fusion/'+filename,'exported':False}
    report['parts'].append(row)
    selected.append((b,row))
report['missing_or_ambiguous']=missing
if missing:
    report['related_bodies']=[{'component':o.component.name,'body':b.name} for o,b in allb
                              if any(match(o.component.name,key) or match(b.name,key) for key in PARTS)]
    write()
    raise RuntimeError('Resolve printed-body inventory before export: '+str(missing))
write()
try:
    for b,row in selected:
        target=out/row['raw_file']
        if target.exists():
            raise RuntimeError('Refusing to overwrite '+str(target))
        opt=design.exportManager.createSTLExportOptions(b,str(target))
        opt.unitType=adsk.fusion.DistanceUnits.MillimeterDistanceUnits
        opt.isBinaryFormat=True
        opt.sendToPrintUtility=False
        opt.meshRefinement=adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
        if not design.exportManager.execute(opt):
            raise RuntimeError('STL export failed '+row['part'])
        row.update({'exported':True,'bytes':target.stat().st_size,'sha256':hashlib.sha256(target.read_bytes()).hexdigest()})
        write()
    if before!=(doc.isModified,design.timeline.count,design.timeline.markerPosition):
        raise RuntimeError('Document state changed during export')
    report.update({'status':'exported','source_document_modified_after':doc.isModified,'export_count':len(selected)})
    write()
    Path(RESULT_PREFIX+'.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print('Read-only exported',len(selected),'printed parts from saved v117; excludes bought/reused parts; no save or old job replay')
except Exception:
    report.update({'status':'failed','error':traceback.format_exc()})
    write()
    raise
