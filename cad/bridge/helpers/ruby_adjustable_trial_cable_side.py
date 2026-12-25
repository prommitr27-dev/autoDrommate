"""Build temporary Ruby pocket trials, not a production release or source repair."""
import math
import adsk.core
import adsk.fusion


def build(parts, cable_side_offset_mm=1.6):
    tbm = adsk.fusion.TemporaryBRepManager.get()
    U = adsk.fusion.BooleanTypes.UnionBooleanType
    D = adsk.fusion.BooleanTypes.DifferenceBooleanType
    I = adsk.fusion.BooleanTypes.IntersectionBooleanType
    P = lambda x,y,z: adsk.core.Point3D.create(x/10,-y/10,z/10)
    V = adsk.core.Vector3D.create
    def box(x0,y0,z0,x1,y1,z1):
        return tbm.createBox(adsk.core.OrientedBoundingBox3D.create(
            P((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),V(1,0,0),V(0,1,0),
            (x1-x0)/10,(y1-y0)/10,(z1-z0)/10))
    def cyl(x,y,z0,z1,d):
        return tbm.createCylinderOrCone(P(x,y,z0),d/20,P(x,y,z1),d/20)
    def op(a,b,kind):
        assert tbm.booleanOperation(a,tbm.copy(b),kind)
        return a
    def intersection(a,b):
        if not a.boundingBox.intersects(b.boundingBox): return 0.
        c=tbm.copy(a)
        assert tbm.booleanOperation(c,tbm.copy(b),I)
        return max(0.,c.volume*1000)
    def slot(x,y,z0,z1,length=8.9,width=3.2):
        half=(length-width)/2
        a=box(x-half,y-width/2,z0,x+half,y+width/2,z1)
        op(a,cyl(x-half,y,z0,z1,width),U)
        return op(a,cyl(x+half,y,z0,z1,width),U)
    floor=next(b for o,b in parts if b.name=='Floor_A')
    # Guard original inward cylindrical/conical faces plus a 1mm surrounding
    # material box. This checks removal of screw seats/walls, not merely filling.
    guards=[]
    for face in floor.faces:
        g=adsk.core.Cylinder.cast(face.geometry) or adsk.core.Cone.cast(face.geometry)
        if not g: continue
        point=face.pointOnFace
        ok,n=face.evaluator.getNormalAtPoint(point)
        assert ok
        av=[g.axis.x,g.axis.y,g.axis.z]
        delta=[point.x-g.origin.x,point.y-g.origin.y,point.z-g.origin.z]
        axial=sum(a*b for a,b in zip(delta,av))
        radial=[delta[i]-axial*av[i] for i in range(3)]
        if sum(radial[i]*[n.x,n.y,n.z][i] for i in range(3)) >= -1e-8: continue
        bb=face.boundingBox
        guard=box(bb.minPoint.x*10-1,-bb.maxPoint.y*10-1,bb.minPoint.z*10-1,
                  bb.maxPoint.x*10+1,-bb.minPoint.y*10+1,bb.maxPoint.z*10+1)
        guards.append((guard,intersection(floor,guard),{
            'type':g.objectType,'origin_robot_mm':[g.origin.x*10,-g.origin.y*10,g.origin.z*10],
            'face_area_mm2':face.area*100}))
    assert guards, 'No protected original interfaces identified'
    attempts=[]
    selected=None
    selected_floor=None
    for head_y in [8.,24.,26.,28.,30.,32.]:
        candidate=tbm.copy(floor)
        proxies=[]
        for x in [34.4,215.6]:
            # Entire board and up to the full 9mm connector length beyond PCB.
            # Actual transverse head/hole position is not assumed centered.
            op(candidate,box(x-4.45,head_y-4.7,-4.3,x+4.45,head_y+27.7,3.3),D)
            op(candidate,box(x-2.25,head_y+27.5,-4.3,x+2.25,head_y+39.7,3.3),D)
            op(candidate,slot(x,head_y+5,-4.5,5.2),D)
            proxies.append(('module',box(x-4.25,head_y-4.5,-4,x+4.25,head_y+27.5,3)))
            proxies.append(('wire_allowance',box(x-2,head_y+27.4,-1,x+2,head_y+39.5,3)))
            proxies.append(('tool_first15mm',slot(x,head_y+5,5.01,20,length=13.7,width=8)))
        losses=[]
        for guard,original,info in guards:
            remaining=intersection(candidate,guard)
            if remaining < original-.001:
                losses.append(dict(info,removed_material_mm3=original-remaining))
        clashes=[]
        if not losses:
            for tag,proxy in proxies:
                for occurrence,body in parts:
                    if body.name=='Floor_A' or 'TCRT5000 IR tape sensor FRONT' in body.name:
                        continue
                    if not proxy.boundingBox.intersects(body.boundingBox): continue
                    volume=intersection(proxy,body)
                    if volume>.001:
                        clashes.append({'envelope':tag,'other':occurrence.fullPathName+' | '+body.name,'mm3':volume})
        attempts.append({'nominal_head_y_mm':head_y,'protected_material_losses':losses,'conservative_envelope_clashes':clashes})
        if not losses and not clashes:
            selected=head_y
            selected_floor=candidate
            break
    # A small inverted-printing fit stand reproduces the same roof, pocket and
    # transverse screw slot without reprinting Floor_A. Ground datum is z=-10.
    w,l=14.9,38.4
    coupon=box(0,0,0,w,l,5)
    for x0 in [0,w-3]:
        for y0 in [0,l-3]: op(coupon,box(x0,y0,-10,x0+3,y0+3,.1),U)
    op(coupon,box(3,3,-4.3,w-3,l-3,3.3),D)
    op(coupon,box(w/2-2.25,l-3.2,-4.3,w/2+2.25,l+.1,3.3),D)
    # Pocket front is nominal sensor-end minus0.2; head is 4.7mm from front.
    op(coupon,slot(w/2,3+4.7+5+cable_side_offset_mm,-4.5,5.2),D)
    matrix=adsk.core.Matrix3D.create()
    matrix.setToRotation(math.pi,V(1,0,0),adsk.core.Point3D.create(0,0,0))
    matrix.translation=V(0,0,.5)
    assert tbm.transform(coupon,matrix)
    shapes={'Ruby_Pocket_Fit_Stand_CABLE_SIDE_SHIFTED_TEST':coupon}
    if selected_floor: shapes['Floor_A_Ruby_TEST_ONLY_NOT_FOR_FULL_PRINT']=selected_floor
    for thickness in [.4,.8,1.2]:
        ring=cyl(3,3,0,thickness,6)
        op(ring,cyl(3,3,-.1,thickness+.1,3.2),D)
        shapes['Ruby_Shim_'+str(thickness).replace('.','p')+'mm_TEST']=ring
    return shapes,{
        'selected_nominal_head_y_mm':selected,'layout_attempts':attempts,
        'protected_original_curved_faces_checked':len(guards),
        'floor_original_volume_mm3':floor.volume*1000,
        'floor_candidate_volume_mm3':selected_floor.volume*1000 if selected_floor else None,
        'fit_stand_size_mm':[w,l,15], 'slot_overall_length_width_mm':[8.9,3.2],
        'slot_center_travel_mm':5.7,'board_width_mm':8.5,
        'slot_coverage_reason':'M3 circular hole wholly within an8.5mm PCB has possible centers1.5..7.0mm from its edge; slot center travel1.4..7.1mm covers this range without assuming a centered hole.',
        'roof_thickness_mm':1.7,'pocket_width_length_depth_mm':[8.9,32.4,3.3],
        'wire_channel_width_extra_length_mm':[4.5,12],
        'pcb_to_head_mm':5,'nominal_head_and_jst_to_ground_mm':6,
        'ground_in_source_mm':-10,'ground_limit':'Assumed CAD datum, not measured assembled clearance',
        'physical_checks_required':['Actual PCB/JST/solder insertion and screw/washer contact','Choose shim/washer stack to set actual face clearance6mm','Plug removal and wire bend/retention','Confirm optical locations and floor/black at6mm; no driving release'],
        'release_status':'TRIAL ONLY; no source apply, no full Floor_A print, no new production version or M1 closure',
        'orientation':'Fit stand STL is upside down for support-free printing on its flat roof. Flip after printing; four feet then define the nominal ground.'}
