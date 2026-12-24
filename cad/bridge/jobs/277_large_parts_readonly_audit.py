# Fresh read-only123 audit: current geometry, purchased/reference bodies, hole map and anchored connector gauges.
import ast
import hashlib
import itertools
import json
import math
from pathlib import Path
import re
import adsk.core
import adsk.fusion
app=adsk.core.Application.get()
doc=app.activeDocument;assert doc and doc.dataFile and doc.dataFile.name=='autoDrommate chassis v1'
assert doc.dataFile.versionNumber==doc.dataFile.latestVersion.versionNumber==123
design=adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
assert design.timeline.count==design.timeline.markerPosition==999
parts=[(o,b) for o in design.rootComponent.allOccurrences for b in o.bRepBodies if b.isSolid]
assert len(parts)==378
def bounds(b):
    a=b.boundingBox
    return [[round(a.minPoint.x*10,6),round(a.maxPoint.x*10,6)],
            [round(-a.maxPoint.y*10,6),round(-a.minPoint.y*10,6)],
            [round(a.minPoint.z*10,6),round(a.maxPoint.z*10,6)]]
def snapshot():return {o.fullPathName+' | '+b.name:[bounds(b),round(b.volume*1000,6),b.faces.count,o.isLightBulbOn,b.isLightBulbOn] for o,b in parts}
before=snapshot();state=[doc.isModified,999,999]
def find(name):
    a=[(o,b) for o,b in parts if b.name==name];assert len(a)==1,name
    return a[0][1]
root=Path(REPO_CAD)/'print_packages'
original=json.loads((root/'v118_2026-12-15/fusion_export_manifest.json').read_text(encoding='utf-8'))['parts']
names=[p['body'] for p in original if p['part']!='Top_Handle'];assert len(names)==32
patch={}
for folder in ['v120_Deck_Door_clearance_2026-12-21','v121_HeadHolder_12x11_2026-12-22']:
    patch.update(json.loads((root/folder/'native_export_manifest.json').read_text(encoding='utf-8'))['candidate_exports'])
patch['Brush_Motor_Holder_N20']=json.loads((root/'v122_N20_width11p8_2026-12-22/native_export_manifest.json').read_text(encoding='utf-8'))
patch['Cover_Rear']=json.loads((root/'v123_NoHandle_2026-12-23/native_export_manifest.json').read_text(encoding='utf-8'))
for p in original:
    if p['part']=='Top_Handle':continue
    b=find(p['body']);meta=patch.get(p['part'])
    assert abs(b.volume*1000-(meta['brep_volume_mm3'] if meta else p['brep_volume_mm3']))<.01
    assert b.faces.count==(meta['brep_faces'] if meta else p['faces']) and b.lumps.count==1
targets=['Floor_A','Floor_B','Deck_Front','Deck_Rear','Cover_Front','Cover_Rear','Debris_Tray','Battery_Door','Skirt_FL','Skirt_FR','Skirt_RL','Skirt_RR']
tbm=adsk.fusion.TemporaryBRepManager.get();INT=adsk.fusion.BooleanTypes.IntersectionBooleanType
def intersection(a,b):
    if not a.boundingBox.intersects(b.boundingBox):return 0.
    c=tbm.copy(a);assert tbm.booleanOperation(c,tbm.copy(b),INT)
    return max(0.,c.volume*1000)
print_pairs=[];pair_count=0
for a,b in itertools.combinations(names,2):
    aa,bb=find(a),find(b)
    if not aa.boundingBox.intersects(bb.boundingBox):continue
    pair_count+=1;v=intersection(aa,bb)
    if v>.001:print_pairs.append({'parts':[a,b],'native_mm3':v})
# Keep all purchased/reference/stand-in collisions visible for classification.
# Exclude modeled fasteners and support posts: their intentional bearing contact is not a casing defect.
fastener=re.compile(r'fastener|screw|bolt|hex nut|washer|insert|standoff|spacer|dowel|tie reference',re.I)
hardware=[(o,b) for o,b in parts if b.name not in names and not fastener.search(o.fullPathName+' | '+b.name)]
contacts=[];near=[];hardware_candidates=0;distance_errors=[]
for name in targets:
    a=find(name);ab=a.boundingBox
    for o,b in hardware:
        bb=b.boundingBox
        if ab.intersects(bb):
            hardware_candidates+=1;v=intersection(a,b)
            if v>.01:contacts.append({'print_part':name,'hardware':o.fullPathName+' | '+b.name,'native_mm3':v,'hardware_bounds_robot_mm':bounds(b)})
        if name not in ['Cover_Front','Cover_Rear','Battery_Door','Debris_Tray']:continue
        separation=[max(0.,getattr(ab.minPoint,k)-getattr(bb.maxPoint,k),getattr(bb.minPoint,k)-getattr(ab.maxPoint,k))*10 for k in ('x','y','z')]
        if sum(t*t for t in separation)>1.:continue
        try:
            measure=app.measureManager.measureMinimumDistance(a,b)
            if measure.value*10<=1.:
                near.append({'print_part':name,'hardware':o.fullPathName+' | '+b.name,'minimum_gap_mm':measure.value*10,
                             'note':'Zero may be intended seating; not physical-fit acceptance.'})
        except Exception as exc:distance_errors.append({'part':name,'hardware':b.name,'error':str(exc)})
holes=[]
for name in targets:
    body=find(name)
    for face in body.faces:
        c=adsk.core.Cylinder.cast(face.geometry)
        if not c or not 2.9<=c.radius*20<=7.1:continue
        axis=c.axis;components=[axis.x,axis.y,axis.z];index=max(range(3),key=lambda i:abs(components[i]))
        if abs(components[index])<.999999:continue
        p=face.pointOnFace;ok,normal=face.evaluator.getNormalAtPoint(p)
        if not ok:continue
        delta=[p.x-c.origin.x,p.y-c.origin.y,p.z-c.origin.z]
        dot=sum(delta[i]*components[i] for i in range(3))
        radial=[delta[i]-dot*components[i] for i in range(3)]
        # Negative radial normal identifies a concave cylindrical hole surface.
        if sum(radial[i]*[normal.x,normal.y,normal.z][i] for i in range(3))>=-1e-8:continue
        bb=face.boundingBox
        center=[c.origin.x*10,-c.origin.y*10,c.origin.z*10]
        holes.append({'part':name,'axis':'xyz'[index],'axis_point_robot_mm':center,
                      'diameter_mm':c.radius*20,'face_bounds_robot_mm':bounds(face),
                      'axis_extent_fusion_mm':[getattr(bb.minPoint,'xyz'[index])*10,getattr(bb.maxPoint,'xyz'[index])*10]})
# Historical gauge shapes are reused as declared design envelopes only after PCB anchors are confirmed current.
assert bounds(find('Raspberry Pi 5 board 85x56'))==[[33.,118.],[150.,206.],[60.,61.6]]
assert bounds(find('ESP32 expansion board HW-777 PCB 64x50 ports rear [measured Joo]'))==[[159.5,209.5],[18.,82.],[62.,63.6]]
tree=ast.parse((Path(REPO_CAD)/'bridge/jobs/226_interference_v106.py').read_text(encoding='utf-8'))
keep=next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='KEEP' for t in n.targets))
selected=[k for k in keep if k[0].startswith(('ESP32 USB-C','Pi USB-C','Pi USB-A','Pi LAN','ESP32 top'))]
gauges=[];M=lambda x,y,z:adsk.core.Point3D.create(x/10,-y/10,z/10);V=adsk.core.Vector3D.create
for label,x0,y0,z0,x1,y1,z1 in selected:
    t=tbm.createBox(adsk.core.OrientedBoundingBox3D.create(M((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),V(1,0,0),V(0,1,0),(x1-x0)/10,(y1-y0)/10,(z1-z0)/10))
    blocked=[]
    for name in names:
        if name in ['Brush_Adapter']:continue
        v=intersection(t,find(name))
        if v>.01:blocked.append({'part':name,'native_mm3':v})
    gauges.append({'design_envelope':label,'box_robot_mm':[x0,y0,z0,x1,y1,z1],'printed_part_intersections':blocked,
                   'limitations':'Current PCB anchors checked; actual plug model, cable bend and installation movement not measured.'})
assert before==snapshot() and state==[doc.isModified,design.timeline.count,design.timeline.markerPosition]
report={'status':'readonly_audit_complete_source123_unchanged','version':123,'solid_count':378,'catalog_print_parts':32,
        'timeline_count':999,'document_modified':doc.isModified,'all_parts_shown_preserved':all(v[3:]==[True,True] for v in before.values()),
        'current_32_print_parts_match_canonical_brep':True,'native_print_pair_candidates':pair_count,
        'native_print_intersections_over_0_001_mm3':print_pairs,'hardware_candidate_count':hardware_candidates,
        'purchased_reference_intersections_over_0_01_mm3':contacts,'hardware_gaps_up_to_1mm':near,
        'minimum_distance_errors':distance_errors,'concave_circular_hole_faces':holes,
        'current_anchor_design_connector_screens':gauges,
        'limitations':['Static snapshot only; contacts and small gaps need intent classification.','Hardware mixes measured/vendor/reference/assumed geometry; preserve those labels.','No blanket screwdriver access approval: current hole map does not prove actual driver/assembly path.','No servo sweep, battery extraction, physical fit, slicing, print-start or M1 closure.']}
Path(RESULT_PREFIX+'.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'status':report['status'],'native_print_intersections':print_pairs,'hardware_contacts':contacts,
                  'near_hardware_count':len(near),'hole_faces':len(holes),'connector_screens':gauges,
                  'distance_errors':len(distance_errors)},ensure_ascii=False))
