"""Validate one holder STL against measured 12x11 head and preserved assembly."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import numpy as np
import trimesh
ROOT=Path(__file__).resolve().parents[2]
BASE=ROOT/'cad/print_packages/v118_2026-12-15'


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--receipt',type=Path,required=True)
    ap.add_argument('--output',type=Path,required=True)
    ap.add_argument('--report',type=Path,required=True)
    ap.add_argument('--manifold-dir',type=Path,required=True)
    args=ap.parse_args();sys.path.insert(0,str(args.manifold_dir))
    import manifold3d as mf
    def solid(mesh):
        s=mf.Manifold(mf.Mesh(np.asarray(mesh.vertices,dtype=np.float32),np.asarray(mesh.faces,dtype=np.uint32)))
        assert s.status()==mf.Error.NoError,s.status()
        return s
    def box(v):
        lo,hi=np.array(v[:3]),np.array(v[3:]);m=trimesh.creation.box(extents=hi-lo);m.apply_translation((lo+hi)/2)
        return solid(m)
    def mesh_of(s):
        m=s.to_mesh();return trimesh.Trimesh(vertices=np.asarray(m.vert_properties)[:,:3],faces=np.asarray(m.tri_verts),process=False)
    old=json.loads((BASE/'print_manifest.json').read_text(encoding='utf-8'))
    entries={p['part']:p for p in old['parts']};flip=np.diag([1.,-1.,1.,1.])
    bodies={}
    for name,p in entries.items():
        path=BASE/p['file'];assert hashlib.sha256(path.read_bytes()).hexdigest()==p['sha256']
        mesh=trimesh.load(path,force='mesh');mesh.apply_transform(flip@np.linalg.inv(np.array(p['transform_from_fusion'])))
        bodies[name]=solid(mesh)
    for folder in ['v119_N20_clearance_2026-12-21','v120_Deck_Door_clearance_2026-12-21']:
        pkg=ROOT/'cad/print_packages'/folder
        patch=json.loads((pkg/'print_manifest.json').read_text(encoding='utf-8'))
        for p in patch['parts']:
            path=pkg/p['file'];assert hashlib.sha256(path.read_bytes()).hexdigest()==p['sha256']
            mesh=trimesh.load(path,force='mesh');mesh.apply_transform(flip@np.linalg.inv(np.array(p['transform_from_fusion'])))
            bodies[p['part']]=solid(mesh)
    receipt=json.loads(args.receipt.read_text(encoding='utf-8'));spec=receipt['spec']
    item=receipt['candidate_exports']['Brush_Head_Holder'];path=Path(item['file'])
    assert hashlib.sha256(path.read_bytes()).hexdigest()==item['sha256']
    raw=trimesh.load(path,force='mesh');assert raw.is_watertight and raw.is_winding_consistent and raw.volume>0
    world=raw.copy();world.apply_transform(flip);candidate=solid(world)
    original=bodies['Brush_Head_Holder']
    assert len(candidate.decompose())==1
    assert np.allclose(candidate.bounding_box(),original.bounding_box(),atol=.001)
    reference=original+(box(spec['outer_fill_box_project_mm'])-box(spec['inner_socket_tool_project_mm']))
    added=max(0.,(candidate-original).volume());removed=max(0.,(original-candidate).volume())
    assert abs(added-receipt['holder']['added_mm3'])<.02 and removed<.02,(added,removed)
    sym=max(0.,(candidate-reference).volume())+max(0.,(reference-candidate).volume())
    assert sym<.02,sym
    refmesh=mesh_of(reference)
    dist1=trimesh.proximity.closest_point(refmesh,np.vstack([world.vertices,world.triangles_center]))[1]
    dist2=trimesh.proximity.closest_point(world,np.vstack([refmesh.vertices,refmesh.triangles_center]))[1]
    error=float(max(dist1.max(),dist2.max()));assert error<.03,error
    head=box(spec['new_head_box_project_mm']);assert (candidate^head).volume()<.001
    pairs=[]
    for name,other in bodies.items():
        if name=='Brush_Head_Holder':continue
        before=max(0.,(original^other).volume());after=max(0.,(candidate^other).volume())
        assert after<=before+.001,(name,before,after)
        if before>.001 or after>.001:pairs.append({'part':name,'before_mesh_mm3':before,'after_mesh_mm3':after})
    entry=entries['Brush_Head_Holder'];printed=raw.copy();printed.apply_transform(np.array(entry['transform_from_fusion']))
    args.output.parent.mkdir(parents=True,exist_ok=True)
    payload=printed.export(file_type='stl')
    if args.output.exists():assert args.output.read_bytes()==payload,'Never overwrite a different export'
    else:args.output.write_bytes(payload)
    reload=trimesh.load(args.output,force='mesh');assert reload.is_watertight and reload.is_winding_consistent and reload.volume>0
    assert np.allclose(reload.extents,entry['size_mm'],atol=.03)
    reload.apply_transform(flip@np.linalg.inv(np.array(entry['transform_from_fusion'])))
    final=solid(reload);assert len(final.decompose())==1 and (final^head).volume()<.001
    assert (final-candidate).volume()+(candidate-final).volume()<.001
    report={'status':'passed','raw_file':str(path.resolve()),'raw_sha256':item['sha256'],
        'print_file':str(args.output.resolve()),'print_sha256':hashlib.sha256(args.output.read_bytes()).hexdigest(),
        'print_size_mm':printed.extents.tolist(),'watertight':True,'connected_solids':1,
        'measured_head_width_height_mm':spec['measured_head_width_height_mm'],
        'new_socket_width_height_mm':spec['new_socket_width_height_mm'],
        'design_clearance_per_side_mm':spec['design_clearance_per_side_mm'],
        'measured_head_intersection_mm3':max(0.,(final^head).volume()),'added_mesh_mm3':added,'removed_mesh_mm3':removed,
        'independent_reference_symmetric_difference_mm3':sym,'sampled_surface_difference_mm':error,
        'other_32_print_parts_checked':32,'nonzero_pair_screens':pairs,'old_print_stl_hashes_verified':True,
        'print_scope':'Holder1; Adapter0 new prints (Joo reuses old Adapter)',
        'limitations':'0.1mm/side is a trial design allowance; printed old socket measurements not received. No physical fit pass, G-code, printing or M1 closure.'}
    args.report.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report,ensure_ascii=False))


if __name__=='__main__':main()
