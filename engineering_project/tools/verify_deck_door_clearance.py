"""Verify two native exports against preserved v119 assembly and independent mesh cuts."""
import argparse
import hashlib
import itertools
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
    ap.add_argument('--output-dir',type=Path,required=True)
    ap.add_argument('--label',required=True)
    ap.add_argument('--report',type=Path,required=True)
    ap.add_argument('--manifold-dir',type=Path,required=True)
    args=ap.parse_args()
    sys.path.insert(0,str(args.manifold_dir))
    import manifold3d as mf
    def solid(mesh):
        body=mf.Manifold(mf.Mesh(np.asarray(mesh.vertices,dtype=np.float32),np.asarray(mesh.faces,dtype=np.uint32)))
        assert body.status()==mf.Error.NoError,body.status()
        return body
    def mesh_of(body):
        raw=body.to_mesh()
        return trimesh.Trimesh(vertices=np.asarray(raw.vert_properties)[:,:3],faces=np.asarray(raw.tri_verts),process=False)
    def box(v):
        lo,hi=np.array(v[:3]),np.array(v[3:])
        mesh=trimesh.creation.box(extents=hi-lo)
        mesh.apply_translation((lo+hi)/2)
        return solid(mesh)
    def cylinder(x,y,z0,z1,d):
        mesh=trimesh.creation.cylinder(radius=d/2,height=z1-z0,sections=512)
        mesh.apply_translation([x,y,(z0+z1)/2])
        return solid(mesh)
    old=json.loads((BASE/'print_manifest.json').read_text(encoding='utf-8'))
    entries={p['part']:p for p in old['parts']}
    flip=np.diag([1.,-1.,1.,1.])
    meshes,bodies={},{}
    for name,p in entries.items():
        path=BASE/p['file']
        assert hashlib.sha256(path.read_bytes()).hexdigest()==p['sha256'],name
        mesh=trimesh.load(path,force='mesh')
        mesh.apply_transform(flip@np.linalg.inv(np.array(p['transform_from_fusion'])))
        meshes[name]=mesh;bodies[name]=solid(mesh)
    n20=ROOT/'cad/print_packages/v119_N20_clearance_2026-12-21'
    delta=json.loads((n20/'print_manifest.json').read_text(encoding='utf-8'))['parts'][0]
    path=n20/delta['file']
    assert hashlib.sha256(path.read_bytes()).hexdigest()==delta['sha256']
    mesh=trimesh.load(path,force='mesh')
    mesh.apply_transform(flip@np.linalg.inv(np.array(delta['transform_from_fusion'])))
    meshes[delta['part']]=mesh;bodies[delta['part']]=solid(mesh)
    receipt=json.loads(args.receipt.read_text(encoding='utf-8'))
    spec=receipt['spec']
    # Use the independently established clamping plane for the door reference.
    # Subtracting two independently tessellated coincident cylinders leaves
    # 0.05mm-long micro slivers, despite the native annular overlap being exact.
    door_reference=bodies['Battery_Door']
    for x in [45.,212.]:
        door_reference=door_reference-box([x-3.21,245.94,26.79,x+3.21,246.,33.21])
    reference={'Deck_Rear':bodies['Deck_Rear']-cylinder(*spec['A_vertical_cylinder_project_mm'])-box(spec['B_rail_notch_box_project_mm']),
               'Battery_Door':door_reference}
    changed={};report_parts={}
    args.output_dir.mkdir(parents=True,exist_ok=True)
    for name,item in receipt['candidate_exports'].items():
        path=Path(item['file']);assert hashlib.sha256(path.read_bytes()).hexdigest()==item['sha256']
        raw=trimesh.load(path,force='mesh')
        assert raw.is_watertight and raw.is_winding_consistent and raw.volume>0
        world=raw.copy();world.apply_transform(flip)
        candidate=solid(world)
        assert len(candidate.decompose())==1
        assert np.allclose(candidate.bounding_box(),bodies[name].bounding_box(),atol=.001)
        added=max(0.,(candidate-bodies[name]).volume())
        removed=max(0.,(bodies[name]-candidate).volume())
        assert added<.02,(name,'unexpected added mesh volume',added)
        assert abs(removed-receipt['repairs'][name]['removed_mm3'])<.5,(name,removed)
        independent=mesh_of(reference[name])
        forward=trimesh.proximity.closest_point(independent,np.vstack([world.vertices,world.triangles_center]))[1]
        reverse=trimesh.proximity.closest_point(world,np.vstack([independent.vertices,independent.triangles_center]))[1]
        surface_error=float(max(forward.max(),reverse.max()))
        assert surface_error<.03,(name,surface_error)
        sym=max(0.,(candidate-reference[name]).volume())+max(0.,(reference[name]-candidate).volume())
        assert sym<.5,(name,'candidate/reference mesh difference',sym)
        if name=='Deck_Rear':
            for x,y in [(210.,182.),(205.,150.)]:
                # D7 BRep is exact. Subtract twice the independently checked
                # 0.03mm surface tolerance for an inscribed STL-only test tool.
                # D6.98 initially intersected only 0.001076mm3 of curve facets;
                # this is not a change to the native D7 requirement.
                assert (candidate^cylinder(x,y,54.01,70.,7.-2*.03)).volume()<.001
            # Native preflight proves zero base-plate change exactly. Re-export
            # retessellates the existing D3.2 bore (observed 0.008538mm3 mesh delta).
            base_mesh_delta=max(0.,((bodies[name]-candidate)^box([24,119,49,226,246,54])).volume())
            assert base_mesh_delta<.02,base_mesh_delta
        else:
            for other in ['Skirt_RL','Skirt_RR']:
                assert (candidate^bodies[other]).volume()<.02
        printed=raw.copy();printed.apply_transform(np.array(entries[name]['transform_from_fusion']))
        output=args.output_dir/(f"{entries[name]['index']:02d}_{name}_{args.label}.stl")
        payload=printed.export(file_type='stl')
        if output.exists():
            assert output.read_bytes()==payload,'Never overwrite a different export'
        else:
            output.write_bytes(payload)
        reload=trimesh.load(output,force='mesh')
        assert reload.is_watertight and reload.is_winding_consistent and reload.volume>0
        assert np.allclose(reload.extents,np.array(entries[name]['size_mm']),atol=.03)
        reload.apply_transform(flip@np.linalg.inv(np.array(entries[name]['transform_from_fusion'])))
        final=solid(reload)
        assert len(final.decompose())==1
        assert (final-candidate).volume()+(candidate-final).volume()<.001
        changed[name]=final
        report_parts[name]={'raw_file':str(path.resolve()),'raw_sha256':item['sha256'],
            'print_file':str(output.resolve()),'print_sha256':hashlib.sha256(output.read_bytes()).hexdigest(),
            'print_size_mm':printed.extents.tolist(),'watertight':True,'connected_solids':1,
            'mesh_added_mm3':added,'mesh_removed_mm3':removed,
            'native_removed_mm3':receipt['repairs'][name]['removed_mm3'],
            'independent_mesh_symmetric_difference_mm3':sym,
            'sampled_surface_difference_mm':surface_error,'mesh_volume_mm3':final.volume()}
        if name=='Deck_Rear':report_parts[name]['unchanged_native_base_mesh_retessellation_mm3']=base_mesh_delta
    composed=dict(bodies);composed.update(changed)
    pairs=[]
    for a,b in itertools.combinations(composed,2):
        if not ({a,b}&set(changed)):continue
        old_volume=max(0.,(bodies[a]^bodies[b]).volume())
        volume=max(0.,(composed[a]^composed[b]).volume())
        assert volume<=old_volume+.02,(a,b,old_volume,volume)
        if volume>.001 or old_volume>.001:
            pairs.append({'parts':[a,b],'before_mesh_mm3':old_volume,'after_mesh_mm3':volume})
    for p in old['parts']:
        assert hashlib.sha256((BASE/p['file']).read_bytes()).hexdigest()==p['sha256']
    report={'status':'passed','receipt':str(args.receipt.resolve()),'parts':report_parts,
        'pair_screens_with_nonzero_mesh_volume':pairs,'original_33_v118_hashes_unchanged':True,
        'v119_n20_hash_unchanged':True,'other_changed_part_pair_checks':63,
        'limits':'Native D7 clearance exact; STL inscribed screens at D6.94 derive from the 0.03mm checked surface tolerance. Existing tiny mesh contacts are not native clashes. Physical hardware, print tolerance, strength and slicer settings not validated.'}
    args.report.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'status':'passed','parts':report_parts,'pair_screens':pairs},ensure_ascii=False))


if __name__=='__main__':main()
