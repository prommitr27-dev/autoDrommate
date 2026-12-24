"""Independent STL checks of the native Ruby trial; never edits CAD or meshes."""
import hashlib
import json
import zipfile
from pathlib import Path
import numpy as np
import trimesh

ROOT=Path(__file__).resolve().parents[2]
receipt=ROOT/'cad/bridge/results/293_preflight_ruby_adjustable_trial.json'
native=json.loads(receipt.read_text(encoding='utf-8'))
archive_check=json.loads((ROOT/'cad/bridge/results/294_verify_ruby_archive_and_existing_interfaces.json').read_text(encoding='utf-8'))
assert archive_check['source_geometry_visibility_unchanged']
revision=json.loads((ROOT/'cad/bridge/results/296_compare_current_v126_to_verified_v125.json').read_text(encoding='utf-8'))
assert revision['version']==revision['latest']==126 and not revision['modified']
assert revision['geometry_differences_from_v125']==[] and revision['visibility_differences_from_v125']==[]
assert all(p['existing_intersection_mm3']<.001 for p in archive_check['existing_pair_intersections'])
assert native['source_geometry_visibility_unchanged'] and native['source_solid_count']==378
checks=[]
meshes={}
for item in native['files']:
    path=Path(item['stl'])
    assert hashlib.sha256(path.read_bytes()).hexdigest()==item['sha256']
    if item['f3d']:
        with zipfile.ZipFile(item['f3d']) as archive:
            assert archive.namelist(),'Empty local F3D archive'
        # Fusion uses a compression codec not supported by Python3.12 zipfile.
        # Verify by a real native import rather than pretending ZIP CRC passed.
        imported=next(a for a in archive_check['archives'] if a['name']==item['name'])
        assert imported['native_import_passed'] and imported['solid_count']==1
        assert imported['sha256']==hashlib.sha256(Path(item['f3d']).read_bytes()).hexdigest()
    mesh=trimesh.load_mesh(path,process=True)
    assert isinstance(mesh,trimesh.Trimesh)
    assert mesh.is_watertight and mesh.is_winding_consistent and mesh.is_volume,item['name']
    assert len(mesh.split(only_watertight=False))==1,item['name']
    error=abs(float(mesh.volume)-item['native_volume_mm3'])
    assert error<max(.02,item['native_volume_mm3']*.0005),(item['name'],error)
    meshes[item['name']]=mesh
    checks.append({'name':item['name'],'sha256':item['sha256'],'watertight':True,'single_connected_solid':True,
        'bounds_mm':mesh.bounds.tolist(),'volume_mm3':float(mesh.volume),'native_volume_error_mm3':error})

coupon=meshes['Ruby_Pocket_Fit_Stand_TEST']
assert np.allclose(coupon.bounds,[[0,0,0],[14.9,38.4,15]],atol=.0001)
occupied=[[7.45,20,.8],[1.5,1.5,10],[13.4,1.5,10],[1.5,36.9,10],[13.4,36.9,10]]
empty=[[7.45,20,2.5],[7.45,7.7,9],[7.45,37,2.5],[7.45,12.7,.8]]
# Independently test a 3mm screw at both extreme possible hole locations in an
# 8.5mm PCB. This would fail for a single centered round hole.
for center in [4.7,10.2]:
    for angle in np.linspace(0,2*np.pi,24,endpoint=False):
        empty.append([center+1.49*np.cos(angle),12.7+1.49*np.sin(angle),.8])
assert coupon.contains(np.array(occupied)).all(),'Roof or ground-reference feet missing'
assert not coupon.contains(np.array(empty)).any(),'Pocket, wire exit or extreme screw path blocked'

floor=meshes.get('Floor_A_Ruby_TEST_ONLY_NOT_FOR_FULL_PRINT')
assert (floor is None)==(native['analysis']['selected_nominal_head_y_mm'] is None)
floor_check=None
if floor is not None:
    y=native['analysis']['selected_nominal_head_y_mm']
    assert y is not None
    # Native STL uses Fusion Y=-robot Y. New pocket/roof/slot are probed away
    # from nominal surfaces, independently of the CAD Boolean construction.
    empty_floor=[]
    roof_floor=[]
    for x in [34.4,215.6]:
        empty_floor.extend([[x,-(y+12),2],[x,-(y+33),2],[x,-(y+5),4.3]])
        roof_floor.append([x,-(y+12),4.3])
    assert not floor.contains(np.array(empty_floor)).any(),'New module/slot/wire opening blocked'
    assert floor.contains(np.array(roof_floor)).all(),'Pocket roof lost'
    # Check actual clearance and surrounding material at the four nearby M3
    # holes, not merely the preservation flag in the native report.
    hole_points=[]
    wall_points=[]
    for x,yh in [(43.5,6.3),(206.5,6.3),(38,16.5),(216,17.5)]:
        hole_points.append([x,-yh,3.5])
        for angle in np.linspace(0,2*np.pi,16,endpoint=False):
            wall_points.append([x+2.1*np.cos(angle),-(yh+2.1*np.sin(angle)),3.5])
    assert not floor.contains(np.array(hole_points)).any(),'Existing M3 passage blocked'
    assert floor.contains(np.array(wall_points)).all(),'Existing M3 seat/wall removed'
    floor_check={'nearby_existing_m3_holes':4,'wall_probe_count':len(wall_points),'slot_pocket_wire_probes_passed':True}

# Negative control: solid material must fail our void checks. Never accept
# clearance just because the native report claims it was cut.
solid=trimesh.creation.box(extents=[14.9,38.4,15])
solid.apply_translation([7.45,19.2,7.5])
assert solid.contains(np.array(empty)).any()
report={'status':'trial_stl_checks_passed','release':'small fit stand only; no full Floor_A print/apply approval',
    'current_native_revision':126,'unchanged_body_fingerprints_from125':378,'existing_relevant_brep_pairs_clear':6,
    'f3d_native_import_verified':True,'f3d_generic_zip_crc_check':'unsupported codec in Python3.12; actual Fusion import used instead',
    'checks':checks,'coupon_material_probes':len(occupied),'coupon_clearance_probes':len(empty),
    'floor_checks':floor_check,'negative_control_solid_coupon_rejected':True,
    'physical_fit_passed':False,'m1_closed':False}
path=ROOT/'cad/review/ruby_adjustable_trial_validation_2026-12-24.json'
path.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({k:v for k,v in report.items() if k!='checks'},ensure_ascii=False))
