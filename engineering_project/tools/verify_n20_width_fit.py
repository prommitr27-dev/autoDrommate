"""Independently check a widened N20 holder against the immutable v119 STL."""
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
    ap.add_argument('--receipt',type=Path,required=True)
    ap.add_argument('--raw',type=Path)
    ap.add_argument('--output',type=Path,required=True)
    ap.add_argument('--report',type=Path,required=True)
    ap.add_argument('--manifold-dir',type=Path,required=True)
    args=ap.parse_args();sys.path.insert(0,str(args.manifold_dir))
    import manifold3d as mf
    def solid(m):
        s=mf.Manifold(mf.Mesh(np.asarray(m.vertices,dtype=np.float32),np.asarray(m.faces,dtype=np.uint32)))
        assert s.status()==mf.Error.NoError;return s
    def mesh(s):
        a=s.to_mesh();return trimesh.Trimesh(vertices=np.asarray(a.vert_properties)[:,:3],faces=np.asarray(a.tri_verts),process=False)
    receipt=json.loads(args.receipt.read_text(encoding='utf-8'));spec=receipt['spec']
    old_pkg=BASE/'v119_N20_clearance_2026-12-21'
    entry=json.loads((old_pkg/'print_manifest.json').read_text(encoding='utf-8'))['parts'][0]
    old_file=old_pkg/entry['file'];assert sha(old_file)==entry['sha256']
    flip=np.diag([1.,-1.,1.,1.]);transform=np.array(entry['transform_from_fusion'])
    original_mesh=trimesh.load(old_file,force='mesh');original_mesh.apply_transform(flip@np.linalg.inv(transform))
    original=solid(original_mesh)
    raw_file=args.raw or Path(receipt['raw_file'])
    if not args.raw:assert sha(raw_file)==receipt['raw_sha256']
    raw=trimesh.load(raw_file,force='mesh');assert raw.is_watertight and raw.is_winding_consistent and raw.volume>0
    world=raw.copy();world.apply_transform(flip);candidate=solid(world)
    assert len(candidate.decompose())==1 and np.allclose(world.bounds,original_mesh.bounds,atol=.001)
    lo,hi=np.array(spec['cut_box_robot_mm'][:3]),np.array(spec['cut_box_robot_mm'][3:])
    tool=trimesh.creation.box(extents=hi-lo);tool.apply_translation((hi+lo)/2)
    expected=original-solid(tool)
    removed=max(0.,(original-candidate).volume());added=max(0.,(candidate-original).volume())
    assert abs(removed-receipt['removed_mm3'])<.02 and added<.001,(removed,added)
    sym=max(0.,(candidate-expected).volume())+max(0.,(expected-candidate).volume());assert sym<.02,sym
    reference=mesh(expected)
    error=max(trimesh.proximity.closest_point(reference,np.vstack([world.vertices,world.triangles_center]))[1].max(),
              trimesh.proximity.closest_point(world,np.vstack([reference.vertices,reference.triangles_center]))[1].max())
    assert error<.03,error
    # Check all 32 other current print-part meshes in assembly coordinates.
    current={}
    for folder in ['v118_2026-12-15','v120_Deck_Door_clearance_2026-12-21','v121_HeadHolder_12x11_2026-12-22']:
        pkg=BASE/folder
        for p in json.loads((pkg/'print_manifest.json').read_text(encoding='utf-8'))['parts']:
            if p['part']=='Brush_Motor_Holder_N20':continue
            path=pkg/p['file'];assert sha(path)==p['sha256']
            current[p['part']]=(path,p)
    assert len(current)==32
    screens=[]
    for name,(path,p) in current.items():
        other=trimesh.load(path,force='mesh');other.apply_transform(flip@np.linalg.inv(np.array(p['transform_from_fusion'])))
        if np.any(other.bounds[0]>world.bounds[1]) or np.any(world.bounds[0]>other.bounds[1]):
            continue
        other=solid(other)
        before=max(0.,(original^other).volume());after=max(0.,(candidate^other).volume())
        assert after<=before+.001,(name,before,after)
        assert after<.001,(name,after)
        screens.append({'part':name,'intersection_mm3':after})
    printed=raw.copy();printed.apply_transform(transform)
    assert np.allclose(printed.extents,[28,34,16.2],atol=.03)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    payload=printed.export(file_type='stl')
    if args.output.exists():assert args.output.read_bytes()==payload,'Do not overwrite a different export'
    else:args.output.write_bytes(payload)
    check=trimesh.load(args.output,force='mesh');assert check.is_watertight and check.is_winding_consistent and len(check.split(only_watertight=False))==1
    report={'status':'passed','raw_file':str(raw_file.resolve()),'raw_sha256':sha(raw_file),
            'print_file':str(args.output.resolve()),'print_sha256':sha(args.output),
            'size_mm':printed.extents.tolist(),'solid_volume_mm3':float(world.volume),
            'removed_mesh_mm3':removed,'added_mesh_mm3':added,'independent_cut_symmetric_difference_mm3':sym,
            'sampled_surface_difference_mm':float(error),'other_print_parts_checked':32,'nearby_mesh_intersections':screens,
            'watertight':True,'solids':1,'old_v119_stl_unchanged':True,'spec':spec,
            'limitations':'Trial widening0.4 total; printed dimensions not measured; no physical fit pass, Slice/G-code or M1 closure.'}
    args.report.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in report.items() if k not in ['spec','nearby_mesh_intersections']},ensure_ascii=False))

if __name__=='__main__':main()
