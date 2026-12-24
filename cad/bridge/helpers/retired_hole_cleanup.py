"""Temporary geometry only: reconstruct source-proven retired-hole repairs.

No mutation/save of the original document. Used by new guarded CAD jobs.
"""
import math
import adsk.core
import adsk.fusion


def bounds(body):
    b=body.boundingBox
    return [[round(b.minPoint.x*10,6),round(b.maxPoint.x*10,6)],
            [round(-b.maxPoint.y*10,6),round(-b.minPoint.y*10,6)],
            [round(b.minPoint.z*10,6),round(b.maxPoint.z*10,6)]]


def build(app,doc,design):
    tbm=adsk.fusion.TemporaryBRepManager.get()
    UNI=adsk.fusion.BooleanTypes.UnionBooleanType
    DIF=adsk.fusion.BooleanTypes.DifferenceBooleanType
    INT=adsk.fusion.BooleanTypes.IntersectionBooleanType
    M=lambda x,y,z:adsk.core.Point3D.create(x/10,-y/10,z/10)
    V=adsk.core.Vector3D.create
    def op(a,b,kind):
        assert tbm.booleanOperation(a,tbm.copy(b),kind)
        return a
    def box(x0,y0,z0,x1,y1,z1):
        return tbm.createBox(adsk.core.OrientedBoundingBox3D.create(M((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),V(1,0,0),V(0,1,0),(x1-x0)/10,(y1-y0)/10,(z1-z0)/10))
    def cylinder(x,y,z0,z1,d):return tbm.createCylinderOrCone(M(x,y,z0),d/20,M(x,y,z1),d/20)
    names=['Deck_Front','Deck_Rear','Cover_Front','Cover_Rear','Floor_B']
    found={}
    for o in design.rootComponent.allOccurrences:
        for b in o.bRepBodies:
            if b.isSolid and b.name in names:
                assert b.name not in found and o.transform2.isEqualTo(adsk.core.Matrix3D.create())
                found[b.name]=b
    assert set(found)==set(names)
    retired={name:[] for name in names}
    retired['Deck_Front']=[(x,y) for x in (115.475,134.525) for y in (40.06,95.94)]+[(31.5,21.),(218.5,21.)]
    retired['Deck_Rear']=[(45.,235.),(205.,235.),(31.5,231.),(218.5,231.)]
    retired['Cover_Front']=[(31.5,21.),(218.5,21.)]
    retired['Cover_Rear']=[(31.5,231.),(218.5,231.)]
    spec={name:{'joins':[],'protected_voids':[],'wire_passes':[],'wrong_plugs':[],'cap_slices':[]} for name in names}
    protected={name:[] for name in names}
    def primitive(data):
        axis='xyz'.index(data['axis']);p0=list(data['axis_point_fusion_mm']);p1=list(p0)
        p0[axis],p1[axis]=data['extent_fusion_mm']
        return tbm.createCylinderOrCone(adsk.core.Point3D.create(*[v/10 for v in p0]),data['radii_mm'][0]/10,
                                        adsk.core.Point3D.create(*[v/10 for v in p1]),data['radii_mm'][1]/10)
    # Protect current negative cylindrical/conical surfaces, including insert
    # bores, counterbores and active countersinks adjacent to old magnets.
    for name,body in found.items():
        for face in body.faces:
            cy=adsk.core.Cylinder.cast(face.geometry);co=adsk.core.Cone.cast(face.geometry);g=cy or co
            if not g:continue
            av=[g.axis.x,g.axis.y,g.axis.z];axis=max(range(3),key=lambda i:abs(av[i]))
            if abs(av[axis])<.999999:continue
            origin=[g.origin.x*10,g.origin.y*10,g.origin.z*10]
            if axis==2 and any(abs(origin[0]-x)<.001 and abs(-origin[1]-y)<.001 for x,y in retired[name]):continue
            p=face.pointOnFace;ok,n=face.evaluator.getNormalAtPoint(p)
            if not ok:raise RuntimeError('Cannot classify protected hole normal')
            delta=[p.x-g.origin.x,p.y-g.origin.y,p.z-g.origin.z]
            axial=sum(delta[i]*av[i] for i in range(3));radial=[delta[i]-axial*av[i] for i in range(3)]
            if sum(radial[i]*[n.x,n.y,n.z][i] for i in range(3))>=-1e-8:continue
            bb=face.boundingBox;lo=getattr(bb.minPoint,'xyz'[axis])*10;hi=getattr(bb.maxPoint,'xyz'[axis])*10
            if hi-lo<.00001:continue
            if cy:radii=[cy.radius*10,cy.radius*10]
            else:
                rings=[]
                for edge in face.edges:
                    circle=adsk.core.Circle3D.cast(edge.geometry) or adsk.core.Arc3D.cast(edge.geometry)
                    if not circle:continue
                    center=[circle.center.x*10,circle.center.y*10,circle.center.z*10]
                    if all(abs(center[i]-origin[i])<.001 for i in range(3) if i!=axis):rings.append((center[axis],circle.radius*10))
                radii=[]
                for level in (lo,hi):
                    a=[r for t,r in rings if abs(t-level)<.001]
                    if not a:
                        for vertex in face.vertices:
                            p=vertex.geometry;q=[p.x*10,p.y*10,p.z*10]
                            if abs(q[axis]-level)<.001:a.append(math.sqrt(sum((q[i]-origin[i])**2 for i in range(3) if i!=axis)))
                    assert a and max(a)-min(a)<.001,(name,'cone endpoint',lo,hi,a)
                    radii.append(sum(a)/len(a))
            data={'kind':'cylinder' if cy else 'cone','axis':'xyz'[axis],'axis_point_fusion_mm':origin,
                  'extent_fusion_mm':[lo,hi],'radii_mm':radii}
            tool=primitive(data);assert tool
            spec[name]['protected_voids'].append(data);protected[name].append(tool)
    def rounded_rect(data):
        x0,y0,x1,y1=data['rect_xy_mm'];z0,z1=data['z_mm'];r=data['radius_mm']
        t=box(x0+r,y0,z0,x1-r,y1,z1)
        op(t,box(x0,y0+r,z0,x1,y1-r,z1),UNI)
        for x in (x0+r,x1-r):
            for y in (y0+r,y1-r):op(t,cylinder(x,y,z0,z1,2*r),UNI)
        return t
    for name,rects in [('Deck_Front',[(112.,98.,138.,112.),(190.,83.,208.,93.)]),('Deck_Rear',[(140.,229.,170.,239.)])]:
        for rect in rects:
            data={'rect_xy_mm':list(rect),'radius_mm':3.,'z_mm':[49.,65.]}
            spec[name]['wire_passes'].append(data);protected[name].append(rounded_rect(data))
    candidates={name:tbm.copy(b) for name,b in found.items()}
    joins={name:[] for name in names};cuts={name:[] for name in names}
    def join(name,x,y,z0,z1,d):
        raw=cylinder(x,y,z0,z1,d);assert raw
        for keep in protected[name]:
            if raw.boundingBox.intersects(keep.boundingBox):op(raw,keep,DIF)
        assert raw.volume>0
        joins[name].append(raw);op(candidates[name],raw,UNI)
        spec[name]['joins'].append({'kind':'cylinder','xy_mm':[x,y],'z_mm':[z0,z1],'diameter_mm':d})
    for x in (115.475,134.525):
        for y in (40.06,95.94):join('Deck_Front',x,y,50.,54.,5.22)
    for x in (45.,205.):join('Deck_Rear',x,235.,50.,54.,3.22)
    for name,pts,zs in [('Deck_Front',[(31.5,21.),(218.5,21.)],[50.9,54.]),
                         ('Deck_Rear',[(31.5,231.),(218.5,231.)],[50.9,54.]),
                         ('Cover_Front',[(31.5,21.),(218.5,21.)],[54.,57.1]),
                         ('Cover_Rear',[(31.5,231.),(218.5,231.)],[54.,57.1])]:
        for x,y in pts:join(name,x,y,*zs,8.22)
    corner_planes=[([26.,17.6],[-1.,-1.]),([224.,17.6],[1.,-1.]),([224.,235.],[1.,1.]),([26.,235.],[-1.,1.])]
    def halfspace(p,n,z0,z1):
        L=500.;length=math.hypot(*n);nx,ny=n[0]/length,n[1]/length
        return tbm.createBox(adsk.core.OrientedBoundingBox3D.create(M(p[0]+nx*L/2,p[1]+ny*L/2,(z0+z1)/2),V(nx,-ny,0),V(-ny,-nx,0),L/10,L/10,(z1-z0)/10))
    def lower_shell(columns,z0,z1):
        outer=box(26.,7.6,z0,224.,245.,z1);inner=box(28.4,10.,z0,221.6,242.6,z1)
        for p,n in corner_planes:
            op(outer,halfspace(p,n,z0,z1),DIF)
            length=math.hypot(*n);inside_p=[p[i]-n[i]/length*2.4 for i in range(2)]
            op(inner,halfspace(inside_p,n,z0,z1),DIF)
        shell=op(tbm.copy(outer),inner,DIF)
        for x,y in columns:op(shell,cylinder(x,y,z0,z1,12.),UNI)
        return op(shell,outer,INT)
    for name,old_pts,new_pts in [('Cover_Front',[(31.,17.),(219.,17.)],[(31.5,21.),(218.5,21.)]),
                                  ('Cover_Rear',[(31.,240.),(219.,240.)],[(31.5,231.),(218.5,231.)])]:
        intended=lower_shell(new_pts,54.,57.2)
        for xy in old_pts:
            tool=op(cylinder(*xy,54.,57.2,8.4),intended,DIF)
            cuts[name].append(tool);op(candidates[name],tool,DIF)
            spec[name]['wrong_plugs'].append({'old_xy_mm':list(xy),'diameter_mm':8.4,'z_mm':[54.,57.2],
                    'new_column_xy_mm':[list(p) for p in new_pts],'column_d_mm':12.,
                    'outer_box_xy_mm':[26.,7.6,224.,245.],'wall_mm':2.4,'corner_mm':10.})
    # Extrude the exact exposed planar witness faces, not their bounding boxes.
    # This removes only0.01mm old fill/post/rail caps and preserves current posts.
    cap_requests=[('Deck_Front',54.01,[54.,54.01],1),('Deck_Rear',54.01,[54.,54.01],1),
                  ('Floor_B',5.01,[5.,5.01],1),('Floor_B',-.01,[-.01,0.],-1)]
    temp=None;camera=app.activeViewport.camera
    try:
        temp=app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
        td=adsk.fusion.Design.cast(app.activeProduct);td.designType=adsk.fusion.DesignTypes.ParametricDesignType
        c=td.rootComponent
        for name,level,zs,normal_sign in cap_requests:
            bf=c.features.baseFeatures.add();bf.startEdit()
            try:assert c.bRepBodies.add(tbm.copy(candidates[name]),bf)
            finally:bf.finishEdit()
            assert bf.bodies.count==1
            b=bf.bodies.item(0);faces=adsk.core.ObjectCollection.create();area=0.
            for face in b.faces:
                plane=adsk.core.Plane.cast(face.geometry)
                if not plane or abs(abs(plane.normal.z)-1)>1e-8:continue
                bb=face.boundingBox
                if abs(bb.minPoint.z*10-level)>1e-5 or abs(bb.maxPoint.z*10-level)>1e-5:continue
                ok,n=face.evaluator.getNormalAtPoint(face.pointOnFace);assert ok
                if n.z*normal_sign<.999:continue
                faces.add(face);area+=face.area*100
            assert faces.count>0,(name,level,'no exposed cap faces')
            thickness=zs[1]-zs[0]
            # Detach the planar profiles from their owning solid. Fusion can
            # return the owning solid for a multi-face extrusion; detached
            # one-face surface profiles produce unambiguous prism tools.
            profile_bf=c.features.baseFeatures.add();profile_bf.startEdit()
            try:
                for face in faces:assert c.bRepBodies.add(tbm.copy(face),profile_bf)
            finally:profile_bf.finishEdit()
            profiles=list(profile_bf.bodies);assert len(profiles)==faces.count
            total=0.
            for profile in profiles:
                assert not profile.isSolid and profile.faces.count==1
                settings=c.features.extrudeFeatures.createInput(profile.faces.item(0),adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
                assert settings.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(adsk.core.ValueInput.createByReal(thickness/10)),adsk.fusion.ExtentDirections.PositiveExtentDirection)
                feature=c.features.extrudeFeatures.add(settings);assert feature
                solids=[body for body in feature.bodies if body.isSolid];assert len(solids)==1,(name,level,len(solids))
                for body in solids:
                    t=tbm.copy(body);bb=t.boundingBox
                    assert abs((bb.maxPoint.z-bb.minPoint.z)*10-thickness)<1e-5,(name,level,body.name,bb.minPoint.z*10,bb.maxPoint.z*10)
                    matrix=adsk.core.Matrix3D.create();matrix.translation=V(0,0,zs[0]/10-bb.minPoint.z)
                    assert tbm.transform(t,matrix)
                    total+=t.volume*1000;cuts[name].append(t);op(candidates[name],t,DIF)
            assert abs(total-area*thickness)<.001,(name,level,total,area*thickness)
            spec[name]['cap_slices'].append({'plane_mm':level,'cut_z_mm':zs,'outward_normal_z':normal_sign,
                        'native_exposed_faces':faces.count,'native_area_mm2':area,'native_prism_mm3':total})
    finally:
        if temp:temp.close(False)
        doc.activate();app.activeViewport.camera=camera;app.activeViewport.refresh()
    # Ensure no current negative feature became more obstructed.
    for name,b in candidates.items():
        assert b.lumps.count==1,name
        checks=[]
        for i,tool in enumerate(protected[name]):
            if not b.boundingBox.intersects(tool.boundingBox):continue
            a=op(tbm.copy(found[name]),tool,INT).volume*1000
            after=op(tbm.copy(b),tool,INT).volume*1000
            assert after<=a+.001,(name,'protected void',i,a,after)
            checks.append({'index':i,'before_material_mm3':a,'after_material_mm3':after})
        spec[name]['protected_void_checks']=checks
        spec[name]['before_mm3']=found[name].volume*1000
        spec[name]['candidate_mm3']=b.volume*1000
        spec[name]['added_mm3']=op(tbm.copy(b),found[name],DIF).volume*1000
        spec[name]['removed_mm3']=op(tbm.copy(found[name]),b,DIF).volume*1000
        spec[name]['bounds_robot_mm']=bounds(b)
        spec[name]['candidate_faces']=b.faces.count
    return {'spec':spec,'candidates':candidates,'joins':joins,'cuts':cuts,'originals':found,
            'retired_xy_mm':retired,'protected_tools':protected}
