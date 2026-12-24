# Read-only123: locate two hardware overlaps and tight Pi gap; screen actual current M3 axes.
import json
from pathlib import Path
import re
import adsk.core
import adsk.fusion
app=adsk.core.Application.get();doc=app.activeDocument
assert doc and doc.dataFile and doc.dataFile.name=='autoDrommate chassis v1'
assert doc.dataFile.versionNumber==doc.dataFile.latestVersion.versionNumber==123
design=adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
assert design.timeline.count==design.timeline.markerPosition==999
parts=[(o,b) for o in design.rootComponent.allOccurrences for b in o.bRepBodies if b.isSolid];assert len(parts)==378
def bounds(b):
    a=b.boundingBox
    return [[round(a.minPoint.x*10,6),round(a.maxPoint.x*10,6)],
            [round(-a.maxPoint.y*10,6),round(-a.minPoint.y*10,6)],
            [round(a.minPoint.z*10,6),round(a.maxPoint.z*10,6)]]
def snap():return [(o.fullPathName,b.name,bounds(b),b.volume,b.faces.count,o.isLightBulbOn,b.isLightBulbOn) for o,b in parts]
before=snap();state=[doc.isModified,999,999]
def find(name):
    a=[b for o,b in parts if b.name==name];assert len(a)==1,name;return a[0]
tbm=adsk.fusion.TemporaryBRepManager.get();INT=adsk.fusion.BooleanTypes.IntersectionBooleanType
def cut(a,b):
    c=tbm.copy(a);assert tbm.booleanOperation(c,tbm.copy(b),INT);return c
def xyz(p):return [p.x*10,-p.y*10,p.z*10]
contacts=[]
for p,h in [('Deck_Front','MINI560 buck (5V Pi 5) 33x18 [datasheet drawing]'),('Cover_Rear','Body1')]:
    if p=='Cover_Rear':
        found=[b for o,b in parts if o.component.name=='KCD4_ROCKET_SWITCH' and b.name=='Body1'];assert len(found)==1;hardware=found[0]
    else:hardware=find(h)
    intersection=cut(find(p),hardware)
    contacts.append({'print_part':p,'hardware':h,'native_mm3':intersection.volume*1000,
                     'intersection_bounds_robot_mm':bounds(intersection),
                     'connected_regions':[bounds(l) for l in intersection.lumps],
                     'hardware_bounds_robot_mm':bounds(hardware)})
pi=find('Raspberry Pi 5 board 85x56');cover=find('Cover_Rear')
distance=app.measureManager.measureMinimumDistance(cover,pi)
gap={'minimum_gap_mm':distance.value*10,'cover_point_robot_mm':xyz(distance.positionOne),
     'pi_point_robot_mm':xyz(distance.positionTwo),'note':'PCB reference corner gap; no printing/hardware tolerance allowance proven.'}
old=json.loads((Path(REPO_CAD)/'print_packages/v118_2026-12-15/print_manifest.json').read_text(encoding='utf-8'))
print_names={p['part'] for p in old['parts'] if p['part']!='Top_Handle'}
targets=['Floor_A','Cover_Front','Cover_Rear','Debris_Tray']
screens=[]
for name in targets:
    body=find(name);groups={}
    for face in body.faces:
        cylinder=adsk.core.Cylinder.cast(face.geometry);cone=adsk.core.Cone.cast(face.geometry)
        c=cylinder or cone
        if not c:continue
        a=c.axis;axis=[a.x,a.y,a.z];index=max(range(3),key=lambda i:abs(axis[i]))
        if abs(axis[index])<.999999:continue
        p=face.pointOnFace;ok,n=face.evaluator.getNormalAtPoint(p)
        if not ok:continue
        delta=[p.x-c.origin.x,p.y-c.origin.y,p.z-c.origin.z]
        dot=sum(delta[i]*axis[i] for i in range(3));radial=[delta[i]-dot*axis[i] for i in range(3)]
        if sum(radial[i]*[n.x,n.y,n.z][i] for i in range(3))>=-1e-8:continue
        origin=[c.origin.x*10,c.origin.y*10,c.origin.z*10]
        key=(index,)+tuple(round(origin[i],5) for i in range(3) if i!=index)
        bb=face.boundingBox;lo=getattr(bb.minPoint,'xyz'[index])*10;hi=getattr(bb.maxPoint,'xyz'[index])*10
        g=groups.setdefault(key,{'origin_fusion_mm':origin,'axis':index,'lo':lo,'hi':hi,'shaft_d3p2':False})
        g['lo']=min(g['lo'],lo);g['hi']=max(g['hi'],hi)
        if cylinder and abs(cylinder.radius*20-3.2)<1e-5:g['shaft_d3p2']=True
    for group in groups.values():
        if not group['shaft_d3p2']:continue
        axis=group['axis'];ends={}
        for sign in (-1,1):
            start=group['lo']-.02 if sign<0 else group['hi']+.02
            end=start+sign*12
            p0=list(group['origin_fusion_mm']);p1=list(p0);p0[axis]=start;p1[axis]=end
            a=adsk.core.Point3D.create(*[v/10 for v in p0]);b=adsk.core.Point3D.create(*[v/10 for v in p1])
            tool=tbm.createCylinderOrCone(a,.35,b,.35);assert tool
            blocked=[]
            for o,other in parts:
                if other.name not in print_names or not tool.boundingBox.intersects(other.boundingBox):continue
                volume=cut(tool,other).volume*1000
                if volume>.01:blocked.append({'part':other.name,'mm3':volume,'self':other.name==name})
            ends['negative' if sign<0 else 'positive']={'blocked_print_parts':blocked,
                'start_point_robot_mm':[p0[0],-p0[1],p0[2]],'end_point_robot_mm':[p1[0],-p1[1],p1[2]]}
        origin=group['origin_fusion_mm'];origin=[origin[0],-origin[1],origin[2]]
        screens.append({'part':name,'axis':'xyz'[axis],'axis_point_robot_mm':origin,
                        'hole_chain_axis_extent_fusion_mm':[group['lo'],group['hi']],
                        'D7_12mm_design_screen_only':ends,
                        'self_blocked_both_sides':all(any(b['self'] for b in e['blocked_print_parts']) for e in ends.values()),
                        'assembly_blocked_both_sides':all(e['blocked_print_parts'] for e in ends.values())})
assert before==snap() and state==[doc.isModified,design.timeline.count,design.timeline.markerPosition]
report={'status':'readonly_contact_and_access_screen_complete_source123_unchanged','version':123,
        'geometry_contacts':contacts,'pi_cover_gap':gap,'current_M3_axis_screens':screens,
        'assumptions':'D7 straight cylinder12mm outside concave hole/countersink ends; not measured screw/tool. Assembly blockers can require assembly order, not a geometry defect.',
        'limitations':'No full installation path, flexible-latch simulation, hardware measurement, print/physical-fit acceptance, edits or save.'}
Path(RESULT_PREFIX+'.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'status':report['status'],'contacts':contacts,'pi_cover_gap':gap,'current_M3_axes':len(screens),
                  'self_blocked_both_sides':[{'part':s['part'],'axis':s['axis'],'point':s['axis_point_robot_mm']} for s in screens if s['self_blocked_both_sides']]},ensure_ascii=False))
