"""Verify a rear-cover STL with only its two handle holes filled."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import numpy as np
import trimesh
ROOT=Path(__file__).resolve().parents[2]
BASE=ROOT/'cad/print_packages'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--receipt',type=Path,required=True);ap.add_argument('--raw',type=Path)
    ap.add_argument('--output',type=Path,required=True);ap.add_argument('--report',type=Path,required=True)
    ap.add_argument('--manifold-dir',type=Path,required=True)
    args=ap.parse_args();sys.path.insert(0,str(args.manifold_dir));import manifold3d as mf
    def solid(m):
        s=mf.Manifold(mf.Mesh(np.asarray(m.vertices,dtype=np.float32),np.asarray(m.faces,dtype=np.uint32)))
        assert s.status()==mf.Error.NoError;return s
    def mesh(s):
        m=s.to_mesh();return trimesh.Trimesh(vertices=np.asarray(m.vert_properties)[:,:3],faces=np.asarray(m.tri_verts),process=False)
    pre=json.loads(args.receipt.read_text(encoding='utf-8'));spec=pre['spec']
    entries=json.loads((BASE/'v118_2026-12-15/print_manifest.json').read_text(encoding='utf-8'))['parts']
    entry=next(p for p in entries if p['part']=='Cover_Rear')
    oldpath=BASE/'v118_2026-12-15'/entry['file'];assert sha(oldpath)==entry['sha256']
    flip=np.diag([1.,-1.,1.,1.]);transform=np.array(entry['transform_from_fusion'])
    old=trimesh.load(oldpath,force='mesh');old.apply_transform(flip@np.linalg.inv(transform));original=solid(old)
    rawpath=args.raw or Path(pre['raw_file'])
    if not args.raw:assert sha(rawpath)==pre['raw_sha256']
    raw=trimesh.load(rawpath,force='mesh');assert raw.is_watertight and raw.is_winding_consistent
    world=raw.copy();world.apply_transform(flip);candidate=solid(world)
    assert len(candidate.decompose())==1 and np.allclose(world.bounds,old.bounds,atol=.001)
    expected=original
    z0,z1=spec['roof_z_mm']
    for x,y in spec['hole_xy_mm']:
        plug=trimesh.creation.cylinder(radius=spec['plug_diameter_mm']/2,height=z1-z0,sections=128)
        plug.apply_translation([x,y,(z0+z1)/2]);expected=expected+solid(plug)
    added=max(0.,(candidate-original).volume());removed=max(0.,(original-candidate).volume())
    # STL circular holes are polygons, so compare their polygon volumes rather
    # than incorrectly requiring the analytic BRep cylinder volume to match.
    polygon_holes=[]
    for x,y in spec['hole_xy_mm']:
        xyz=old.vertices
        radius=np.linalg.norm(xyz[:,:2]-[x,y],axis=1)
        mask=(abs(radius-spec['hole_diameter_mm']/2)<.0001)&(abs(xyz[:,2]-z0)<.0001)
        ring=np.unique(np.round(xyz[mask,:2],6),axis=0)
        assert len(ring)>=16,(x,y,len(ring))
        angles=np.arctan2(ring[:,1]-y,ring[:,0]-x);ring=ring[np.argsort(angles)]
        area=abs(np.sum(ring[:,0]*np.roll(ring[:,1],-1)-ring[:,1]*np.roll(ring[:,0],-1)))/2
        polygon_holes.append({'xy_mm':[x,y],'polygon_vertices':len(ring),'area_mm2':float(area),'volume_mm3':float(area*(z1-z0))})
    expected_polygon_volume=sum(p['volume_mm3'] for p in polygon_holes)
    analytic_volume=len(polygon_holes)*np.pi*(spec['hole_diameter_mm']/2)**2*(z1-z0)
    assert abs(analytic_volume-pre['added_mm3'])<.001
    assert abs(added-expected_polygon_volume)<.01 and removed<.01,(added,expected_polygon_volume,removed)
    sym=max(0.,(candidate-expected).volume())+max(0.,(expected-candidate).volume());assert sym<.05,sym
    ref=mesh(expected)
    error=max(trimesh.proximity.closest_point(ref,np.vstack([world.vertices,world.triangles_center]))[1].max(),
              trimesh.proximity.closest_point(world,np.vstack([ref.vertices,ref.triangles_center]))[1].max())
    assert error<.03,error
    current={p['part']:(BASE/'v118_2026-12-15'/p['file'],p) for p in entries if p['part'] not in ['Top_Handle','Cover_Rear']}
    for folder in ['v120_Deck_Door_clearance_2026-12-21','v121_HeadHolder_12x11_2026-12-22','v122_N20_width11p8_2026-12-22']:
        pkg=BASE/folder
        for p in json.loads((pkg/'print_manifest.json').read_text(encoding='utf-8'))['parts']:
            current[p['part']]=(pkg/p['file'],p)
    assert len(current)==31
    checks=[]
    for name,(path,p) in current.items():
        assert sha(path)==p['sha256']
        m=trimesh.load(path,force='mesh');m.apply_transform(flip@np.linalg.inv(np.array(p['transform_from_fusion'])))
        if np.any(m.bounds[0]>world.bounds[1]) or np.any(world.bounds[0]>m.bounds[1]):continue
        other=solid(m);before=max(0.,(original^other).volume());after=max(0.,(candidate^other).volume())
        assert after<=before+.001,(name,before,after)
        checks.append({'part':name,'before_mm3':before,'after_mm3':after})
    printed=raw.copy();printed.apply_transform(transform)
    assert np.allclose(printed.extents,[198,125,61],atol=.03)
    args.output.parent.mkdir(parents=True,exist_ok=True);payload=printed.export(file_type='stl')
    if args.output.exists():assert args.output.read_bytes()==payload
    else:args.output.write_bytes(payload)
    final=trimesh.load(args.output,force='mesh');assert final.is_watertight and final.is_winding_consistent and len(final.split(only_watertight=False))==1
    report={'status':'passed','raw_file':str(rawpath.resolve()),'raw_sha256':sha(rawpath),
            'print_file':str(args.output.resolve()),'print_sha256':sha(args.output),'size_mm':printed.extents.tolist(),
            'watertight':True,'solids':1,'added_mesh_mm3':added,'removed_mesh_mm3':removed,
            'original_hole_polygons':polygon_holes,'expected_polygon_fill_mm3':expected_polygon_volume,
            'analytic_brep_fill_mm3':float(analytic_volume),
            'independent_union_symmetric_difference_mm3':sym,'sampled_surface_difference_mm':float(error),
            'remaining_other_print_parts_checked':31,'nearby_pair_checks':checks,'spec':spec,
            'limitations':'Digital cover patch only; actual switch/connector/cable clearance and slicer preview still required. No print/fit pass or M1 closure.'}
    args.report.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in report.items() if k not in ['spec','nearby_pair_checks']},ensure_ascii=False))
if __name__=='__main__':main()
