"""Validate the five PR #5 STL files against fresh Fusion v125 exports."""

import argparse
from itertools import combinations
import json
from pathlib import Path
import subprocess
import sys

import numpy as np

import verify_retired_hole_cleanup as mesh


ROOT = mesh.ROOT
RESULTS = ROOT / 'cad/bridge/results'
PACKAGES = ROOT / 'cad/print_packages'
PACKAGE = PACKAGES / 'v125_hole_cleanup_2026-12-23'
PR_COMMIT = 'b225f5f6addf988e30837ac74f5a7abd80f53ea8'
RETIRED = {64: (165.5, 78.2), 65: (208.9, 27.39), 66: (160.5, 25.68), 67: (193.46, 78.2)}
VOLUME_LIMIT = mesh.OCCUPANCY_TOL_MM3
SPATIAL_LIMIT = mesh.SURFACE_TOL_MM
EXPECTED_NATIVE_DELTA = 9.560169267


def load_json(path):
    return json.loads(path.read_bytes())


def original_pr_blob(path):
    relative = path.relative_to(ROOT).as_posix()
    return subprocess.check_output(['git', 'cat-file', 'blob', f'{PR_COMMIT}:{relative}'], cwd=ROOT)


def verify_accepted_package(directory, report_path):
    report = load_json(report_path)
    mesh.require(report['pr_commit'] == PR_COMMIT and report['fresh_native_mesh_status'] == 'passed'
                 and not report['fresh_mesh_failures'] and report['parts'].keys() == mesh.CHANGED_PARTS,
                 'Expected a completed audit approving the fresh native exports')
    manifest = load_json(directory / 'print_manifest.json')
    files = {row['part']: row for row in manifest['print_files']}
    mesh.require(manifest['fusion_version'] == 125 and manifest['units'] == 'mm'
                 and files.keys() == mesh.CHANGED_PARTS and len(manifest['print_files']) == len(files),
                 'The accepted package manifest does not list the five v125 parts')
    for name, row in files.items():
        accepted = report['parts'][name]['fresh_verified_print']
        relative = Path('STL') / Path(accepted['file']).name
        mesh.require(Path(row['file']) == relative and row['sha256'] == accepted['sha256'],
                     f'{name}: accepted manifest path or SHA-256 differs from the audit')
        data = (directory / relative).read_bytes()
        mesh.require(len(data) == accepted['bytes'] and mesh.digest(data) == accepted['sha256'],
                     f'{name}: accepted STL bytes differ from the audit')
    return {'status': 'accepted_package_hashes_match', 'files_checked': len(files), 'directory': str(directory.resolve())}


def read_hashed(path, sha256):
    payload = path.read_bytes()
    mesh.require(mesh.digest(payload) == sha256, f'{path}: SHA-256 mismatch')
    return mesh.read_mesh(payload, path)


def volume_guard(value, label, failures):
    if value > VOLUME_LIMIT:
        failures.append(f'{label}: {value:g} mm³ exceeds {VOLUME_LIMIT:g} mm³')


def shape_comparison(mf, tested_mesh, tested, reference_mesh, reference, label, failures):
    tested_delta = tested - reference
    reference_delta = reference - tested
    symmetric = mesh.volume(tested_delta, label) + mesh.volume(reference_delta, label)
    if symmetric == 0.:
        result = {'candidate_outside_reference_envelope_mm3': 0., 'reference_outside_candidate_envelope_mm3': 0.,
                  'whole_mesh_bound_proof': 'zero Boolean difference'}
    else:
        result = mesh.outside_envelope(mf, tested, reference, label)
        result['whole_mesh_bound_proof'] = 'bidirectional Minkowski envelope'
    result['symmetric_difference_mm3'] = symmetric
    result['strict_0p05_volume_passed'] = result['symmetric_difference_mm3'] <= mesh.SYMMETRIC_VOLUME_TOL_MM3
    for name, a, b in (('tested_to_reference', tested_mesh, reference_mesh),
                       ('reference_to_tested', reference_mesh, tested_mesh)):
        distance, point = mesh.sampled_error(a, b)
        result[name] = {'max_mm': distance, 'sample_robot_mm': point}
        if distance > SPATIAL_LIMIT:
            failures.append(f'{label}: {name} surface distance {distance:g} mm exceeds {SPATIAL_LIMIT:g} mm')
    for key in ('candidate_outside_reference_envelope_mm3', 'reference_outside_candidate_envelope_mm3'):
        volume_guard(result[key], f'{label}: {key}', failures)
    return result


def native_evidence(receipt, latest, holes):
    current = latest['documents']
    mesh.require(len(current) == 1, 'Expected exactly one native 286 snapshot')
    current = current[0]
    mesh.require(current['version'] == current['latest'] == 125 and not current['modified']
                 and current['solids'] == 378 and current['timeline_count'] == current['timeline_marker'] == 1025,
                 'Native 286 snapshot is not the saved v125 model')

    def unrelated(snapshot):
        return {key: value for key, value in snapshot.items() if key.rsplit(' | ', 1)[1] not in mesh.CHANGED_PARTS}

    before = unrelated(receipt['source_snapshot'])
    after = unrelated(current['snapshot'])
    mesh.require(len(before) == 373 and before == after, 'The 373 unrelated native body snapshots differ')
    mesh.require(holes['version'] == 125 and holes['source_unchanged'] and len(holes['checks']) == 180,
                 'Missing native functional-void evidence')
    checks = {(row['part'], row['index']): row for row in holes['checks']}
    all_guards = {(part, i): spec for part, clause in receipt['parts'].items()
                  for i, spec in enumerate(clause['protected_voids'])}
    mesh.require(len(checks) == 180 and checks.keys() == all_guards.keys()
                 and all(checks[key]['void'] == spec for key, spec in all_guards.items()),
                 'Native void list differs from the v124 preflight list')
    retired = {key: row for key, row in checks.items() if row['increase_mm3'] > VOLUME_LIMIT}
    mesh.require(set(retired) == {('Deck_Front', i) for i in RETIRED}, 'Unexpected native gauge changes')
    for (_, i), row in retired.items():
        x, y, _ = row['void']['axis_point_fusion_mm']
        mesh.require(np.allclose([x, -y], RETIRED[i], rtol=0, atol=.0001), 'Legacy ESP32 axis changed')
    deltas = {name: current['parts'][name]['volume_mm3'] - spec['candidate_mm3']
              for name, spec in receipt['parts'].items()}
    for name in mesh.CHANGED_PARTS - {'Deck_Front'}:
        mesh.require(abs(deltas[name]) < .000001, f'{name}: unexpected native volume change after v124')
    total = sum(row['increase_mm3'] for row in retired.values())
    mesh.require(abs(total - EXPECTED_NATIVE_DELTA) < .000001 and abs(total - deltas['Deck_Front']) < .000001,
                 'Legacy ESP32 closures do not account for the native Deck_Front delta')
    return current, {
        'unrelated_native_bodies_verified': len(after), 'cylinder_cone_gauges_checked': len(checks),
        'unchanged_functional_cylinder_cone_gauges': len(checks) - len(retired),
        'native_delta_mm3': deltas, 'retired_esp32_delta_mm3': total,
        'retirement_source': 'cad/bridge/jobs/204_esp32_turn_180.py',
        'retired_esp32_gauges': list(retired.values()),
    }


def functional_probes(mf, plan, name, additions, failures):
    count_cylinders = len(plan['protected_voids'])
    rows = []
    for i, core in enumerate(mesh.protected_cores(mf, plan)):
        if name == 'Deck_Front' and i in RETIRED:
            continue
        kind = 'cylinder_or_cone' if i < count_cylinders else 'wire_pass'
        row = {'index': i, 'kind': kind}
        for revision, source_additions in additions.items():
            for baseline, added in source_additions.items():
                label = f'{revision}_over_{baseline}_mm3'
                mm3 = mesh.volume(added ^ core, f'{name}: {label} gauge {i}')
                volume_guard(mm3, f'{name}: {label} protected {kind} {i}', failures[revision])
                row[label] = mm3
        rows.append(row)
    return rows


def legacy_containment(mf, v124, revisions, spec, failures):
    # Gauge 66 has a partially open remainder in native v125. The union is an
    # upper bound on allowed material, not a prediction that the gauge is full.
    tools = {i: mesh.protected_hole(mf, spec['protected_voids'][i]) for i in RETIRED}
    upper = mesh.checked(mf.Manifold.batch_boolean([v124, *tools.values()], mf.OpType.Add), 'legacy closure upper bound')
    edge = 2 * np.nextafter(SPATIAL_LIMIT / np.sqrt(3.), 0.)
    cube = mf.Manifold.cube((edge, edge, edge), center=True)
    maximum = mesh.checked(upper.minkowski_sum(cube), 'legacy closure upper envelope')
    base_volumes = {i: mesh.volume(v124 ^ tool, f'legacy gauge {i}, v124') for i, tool in tools.items()}
    results = {}
    for label, model in revisions.items():
        model_envelope = mesh.checked(model.minkowski_sum(cube), f'Deck_Front {label} envelope')
        outside = mesh.volume(model - maximum, 'permitted Deck_Front additions')
        removed = mesh.volume(v124 - model_envelope, 'Deck_Front source retention')
        volume_guard(outside, f'Deck_Front {label} material outside baseline plus four legacy gauges', failures[label])
        volume_guard(removed, f'Deck_Front {label} material missing from v124 baseline', failures[label])
        changes = []
        for i, tool in tools.items():
            added = mesh.volume(model ^ tool, f'legacy gauge {i}, {label}') - base_volumes[i]
            if added <= VOLUME_LIMIT:
                failures[label].append(f'Deck_Front {label}: legacy gauge {i} does not show the expected addition')
            changes.append({'index': i, 'xy_robot_mm': RETIRED[i], 'v124_material_mm3': base_volumes[i],
                            'added_net_mm3': added})
        results[label] = {'outside_permitted_addition_envelope_mm3': outside,
                          'baseline_missing_outside_envelope_mm3': removed, 'legacy_gauge_changes': changes}
    return results


def audit_pairs(sources, v124, pr, fresh, failures):
    pairs = []
    for left, right in combinations(sources, 2):
        if left not in pr and right not in pr:
            continue
        label = f'{left} / {right}'
        amounts = {}
        for revision, solids in (('v123', sources), ('v124_candidate', v124), ('pr_v125', pr), ('fresh_v125', fresh)):
            a = solids.get(left, sources[left])
            b = solids.get(right, sources[right])
            amounts[revision] = (mesh.volume(a ^ b, label)
                                 if mesh.overlap(mesh.solid_bounds(a), mesh.solid_bounds(b)) else 0.)
        baseline = min(amounts['v123'], amounts['v124_candidate'])
        for kind in ('pr', 'fresh'):
            revision = f'{kind}_v125'
            volume_guard(amounts[revision] - baseline, f'{label} intersection increase in {revision}', failures[kind])
        pairs.append({'parts': [left, right], 'intersection_mm3': amounts})
    mesh.require(len(pairs) == 145, 'Expected all 145 affected assembly pairs')
    return pairs


def blocked_bolt_control(mf, native, spec, failures):
    index = 3
    axis = (161.5, 68.3)
    gauge = spec['protected_voids'][index]
    x, y, _ = gauge['axis_point_fusion_mm']
    mesh.require(np.allclose([x, -y], axis, rtol=0, atol=.0001), 'Active ESP32 test bolt axis mismatch')
    plug = mesh.cylinder(mf, axis, gauge['extent_fusion_mm'], 3.3)
    plugged = mesh.checked(native + plug, 'blocked functional bolt control')
    core = list(mesh.protected_cores(mf, spec))[index]
    obstruction = mesh.volume((plugged - native) ^ core, 'blocked functional bolt core')
    rejected = obstruction > VOLUME_LIMIT
    if not rejected:
        failures.append('The deliberately blocked active ESP32 bolt bore passed the core test')
    return {'index': index, 'xy_robot_mm': axis, 'rejected': rejected, 'added_core_obstruction_mm3': obstruction}


def fresh_print(mf, name, native, transform):
    printed = native.copy().apply_transform(transform @ mesh.FLIP_Y)
    payload = printed.export(file_type='stl')
    reloaded = mesh.read_mesh(payload, f'{name}: print-oriented fresh export')
    mesh.mesh_solid(mf, reloaded, f'{name}: print-oriented fresh export')
    mesh.require(abs(reloaded.bounds[0, 2]) <= mesh.BOUNDS_TOL_MM, f'{name}: fresh STL is off the print bed')
    roundtrip = reloaded.copy().apply_transform(mesh.FLIP_Y @ np.linalg.inv(transform))
    error = float(np.max(np.linalg.norm(roundtrip.triangles - native.triangles, axis=2)))
    mesh.require(error <= mesh.BOUNDS_TOL_MM, f'{name}: print export vertices differ from fresh native STL')
    return payload, {'sha256': mesh.digest(payload), 'triangles': len(reloaded.faces), 'bytes': len(payload),
                     'size_mm': reloaded.extents.tolist(), 'mesh_volume_mm3': reloaded.volume,
                     'bed_min_z_mm': float(reloaded.bounds[0, 2]), 'roundtrip_vertex_max_mm': error}


def run(mf, args, report):
    prior_plan = load_json(RESULTS / '282_preflight_cleanup_catalog_aliases.json')
    prior_mesh = load_json(RESULTS / '282_cleanup_mesh_envelope_validation.json')
    current, report['native_evidence'] = native_evidence(prior_plan,
        load_json(RESULTS / '286_read_current_after_github_update.json'),
        load_json(RESULTS / '287_check_v125_protected_voids.json'))
    pr_manifest_blob = original_pr_blob(PACKAGE / 'print_manifest.json')
    manifest = json.loads(pr_manifest_blob)
    printed = {row['part']: row for row in manifest['print_files']}
    mesh.require(manifest['fusion_version'] == 125 and manifest['units'] == 'mm'
                 and manifest['retired_parts'] == ['Top_Handle'] and printed.keys() == mesh.CHANGED_PARTS,
                 'PR manifest does not describe v125 and its five intended print files')
    manifest_path = args.native_manifest.resolve()
    native_manifest = load_json(manifest_path)
    raw = native_manifest['parts']
    mesh.require(native_manifest['status'] == 'saved_v125_verified_audit_exported'
                 and native_manifest['version'] == 125 and native_manifest['source_unchanged']
                 and not native_manifest['document_modified'] and native_manifest['solid_count'] == 378
                 and native_manifest['source_snapshot'] == current['snapshot']
                 and native_manifest['preserved_functional_surfaces'] == 176
                 and native_manifest['wire_passes_checked'] == 3 and raw.keys() == mesh.CHANGED_PARTS,
                 'Fresh native manifest does not match the saved and independently audited v125 model')
    report['source_manifests'] = {'pr_sha256': mesh.digest(pr_manifest_blob),
                                  'pr_readme_sha256': mesh.digest(original_pr_blob(PACKAGE / 'README.md')),
                                  'fresh_native_path': str(manifest_path),
                                  'fresh_native_sha256': mesh.digest(manifest_path.read_bytes())}
    catalog = load_json(mesh.CATALOG)
    original = {e['part']: e for e in catalog['parts']}
    mesh.require(catalog['source_native_version'] == 123 and len(original) == 32, 'Invalid v123 source catalog')
    original_angles = {e['part']: np.asarray(e['transform_from_fusion']) for e in
                       load_json(PACKAGES / 'v118_2026-12-15/print_manifest.json')['parts']}
    solids = {}
    for name, entry in original.items():
        filename = (mesh.CATALOG.parent / entry['file']).resolve()
        old = read_hashed(filename, entry['sha256'])
        old.apply_transform(mesh.FLIP_Y @ np.linalg.inv(entry['transform_from_fusion']))
        solids[name] = mesh.mesh_solid(mf, old, name)
        report['old_source_hashes'][name] = entry['sha256']

    print_solids = {}
    fresh_solids = {}
    prior_solids = {}
    publish = {}
    failures = {'pr': report['failures'], 'fresh': report['fresh_mesh_failures']}
    for name, entry in printed.items():
        pr_file = PACKAGE / entry['file']
        pr_payload = original_pr_blob(pr_file)
        mesh.require(mesh.digest(pr_payload) == entry['sha256'], f'{name}: PR hash differs from original print manifest')
        pr = mesh.read_mesh(pr_payload, pr_file)
        mesh.require(len(pr.faces) == entry['triangles'] and entry['closed'] and entry['connected_solids'] == 1
                     and abs(pr.volume - entry['mesh_volume_mm3']) < .001
                     and np.allclose(pr.extents, entry['size_mm'], rtol=0, atol=mesh.BOUNDS_TOL_MM)
                     and abs(pr.bounds[0, 2]) <= mesh.BOUNDS_TOL_MM, f'{name}: PR size/topology/bed metadata differs')
        raw_entry = raw[name]
        mesh.require(raw_entry['bounds_robot_mm'] == current['parts'][name]['bounds_robot_mm']
                     and raw_entry['lumps'] == 1 and abs(raw_entry['volume_mm3'] - entry['native_volume_mm3']) < .000001,
                     f'{name}: fresh native body metadata differs from saved v125 or PR')
        spec = prior_plan['parts'][name]
        expected_voids = set(range(len(spec['protected_voids'])))
        if name == 'Deck_Front':
            expected_voids.difference_update(RETIRED)
        native_voids = raw_entry['functional_void_checks']
        native_wires = raw_entry['wire_checks']
        mesh.require(len(native_voids) == len(expected_voids) and {r['index'] for r in native_voids} == expected_voids
                     and [r['index'] for r in native_wires] == list(range(len(spec['wire_passes'])))
                     and all(row['material_mm3'] <= row['baseline_mm3'] + VOLUME_LIMIT
                             for row in native_voids + native_wires), f'{name}: incomplete native functional-hole checks')
        raw_file = manifest_path.parent / raw_entry['raw_file']
        native = read_hashed(raw_file, raw_entry['raw_sha256'])
        transform = original_angles[name].copy()
        mesh.require(np.array_equal(transform, original[name]['transform_from_fusion']), f'{name}: historical orientation mismatch')
        if name == 'Floor_B':
            transform[2, 3] -= native.copy().apply_transform(transform).bounds[0, 2]
        transform_to_robot = mesh.FLIP_Y @ np.linalg.inv(transform)
        pr.apply_transform(transform_to_robot)
        native.apply_transform(mesh.FLIP_Y)
        bounds = np.asarray(current['parts'][name]['bounds_robot_mm']).T
        mesh.require(np.allclose(pr.bounds, bounds, atol=mesh.BOUNDS_TOL_MM, rtol=0)
                     and np.allclose(native.bounds, bounds, atol=mesh.BOUNDS_TOL_MM, rtol=0)
                     and abs(current['parts'][name]['volume_mm3'] - entry['native_volume_mm3']) < .000001,
                     f'{name}: mapped PR/fresh mesh or BRep differs from native v125 metadata')
        baseline = prior_mesh['parts'][name]
        prior = read_hashed(Path(baseline['raw_file']), baseline['raw_sha256']).apply_transform(mesh.FLIP_Y)
        a = print_solids[name] = mesh.mesh_solid(mf, pr, f'{name}: PR mesh')
        b = fresh_solids[name] = mesh.mesh_solid(mf, native, f'{name}: fresh native mesh')
        c = prior_solids[name] = mesh.mesh_solid(mf, prior, f'{name}: v124 candidate mesh')
        results = report['parts'][name] = {'pr_file': str(pr_file.relative_to(ROOT)), 'pr_sha256': entry['sha256'],
            'fresh_raw_file': str(raw_file), 'fresh_raw_sha256': raw_entry['raw_sha256'],
            'v124_candidate_sha256': baseline['raw_sha256'], 'size_mm': entry['size_mm'],
            'triangles': len(pr.faces), 'closed_solids': 1, 'transform_from_fusion': transform.tolist(),
            'pr_to_fresh_native': shape_comparison(mf, pr, a, native, b, f'{name} PR vs fresh', failures['pr'])}
        additions = {'pr': {'v123': a - solids[name], 'v124': a - c},
                     'fresh': {'v123': b - solids[name], 'v124': b - c}}
        results['protected_cores'] = functional_probes(mf, spec, name, additions, failures)
        if name == 'Deck_Front':
            results['legacy_change_containment'] = legacy_containment(mf, c, {'pr': a, 'fresh': b}, spec, failures)
            control_failures = []
            results['wrong_v124_negative_control'] = shape_comparison(mf, prior, c, native, b,
                                                                       'unmodified v124 Deck_Front', control_failures)
            results['wrong_v124_negative_control']['rejection_reasons'] = control_failures
            if not control_failures:
                for issues in failures.values():
                    issues.append('The obsolete v124 Deck_Front passed the v125 geometry comparison')
            results['blocked_bolt_negative_control'] = blocked_bolt_control(mf, b, spec, failures['fresh'])
        else:
            results['fresh_to_v124_candidate'] = shape_comparison(mf, native, b, prior, c,
                                                                    f'{name} fresh native vs v124', failures['fresh'])
        if args.verified_print_dir is not None:
            payload, metrics = fresh_print(mf, name, native, transform)
            metrics['same_sha_as_v124_candidate'] = metrics['sha256'] == baseline['print_sha256']
            path = args.verified_print_dir / pr_file.name
            publish[name] = path, payload, metrics
        print(f'Checked {name}', flush=True)
    report['assembly_pairs'] = audit_pairs(solids, prior_solids, print_solids, fresh_solids, failures)
    core_count = sum(len(p['protected_cores']) for p in report['parts'].values())
    mesh.require(core_count == 179, 'Expected 176 functional cylindrical/conical cores and three wire passes')
    report['functional_core_count'] = core_count
    strict_failures = [f'{name}: {check}' for name, part in report['parts'].items()
                       for check in ('pr_to_fresh_native', 'fresh_to_v124_candidate')
                       if check in part and not part[check]['strict_0p05_volume_passed']]
    report['strict_0p05_volume_failures'] = strict_failures
    report['fresh_native_mesh_status'] = 'failed' if failures['fresh'] else 'passed'
    if not failures['fresh']:
        for path, payload, _ in publish.values():
            mesh.require(not path.exists() or path.read_bytes() == payload, f'Candidate output already exists: {path}')
        for name, (path, payload, metrics) in publish.items():
            mesh.write_once(path, payload)
            report['parts'][name]['fresh_verified_print'] = {'file': str(path.resolve()), **metrics}
    if failures['pr'] and not failures['fresh']:
        report['status'] = 'pr_rejected_fresh_native_meshes_passed'
    elif not failures['pr'] and not failures['fresh']:
        report['status'] = 'passed_with_tessellation_diagnostics' if strict_failures else 'passed'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--native-manifest', type=Path)
    parser.add_argument('--manifold-dir', type=Path)
    parser.add_argument('--report', type=Path, required=True, help='Write a new audit report, or read it for a package hash check')
    parser.add_argument('--verified-print-dir', type=Path, help='Write audited fresh meshes in the original print orientation')
    parser.add_argument('--accepted-package-dir', type=Path, help='Check copied package STL hashes against an existing audit report')
    args = parser.parse_args()
    if args.accepted_package_dir is not None:
        try:
            verified = verify_accepted_package(args.accepted_package_dir, args.report)
        except (OSError, ValueError, KeyError) as error:
            print(json.dumps({'status': 'accepted_package_hash_check_failed', 'reason': str(error)}, ensure_ascii=False))
            return 1
        print(json.dumps(verified, ensure_ascii=False))
        return 0
    if args.native_manifest is None or args.manifold_dir is None:
        parser.error('--native-manifest and --manifold-dir are required for a geometry audit')
    sys.path.insert(0, str(args.manifold_dir))
    import manifold3d as mf
    report = {'status': 'failed', 'pr_commit': PR_COMMIT, 'parts': {}, 'old_source_hashes': {}, 'failures': [],
              'fresh_mesh_failures': [],
              'limits': {'sampled_surface_mm': SPATIAL_LIMIT, 'outside_minkowski_envelope_mm3': VOLUME_LIMIT,
                         'old_core_and_intersection_increase_mm3': VOLUME_LIMIT},
              'envelope': 'Whole-mesh bidirectional Minkowski dilation with a cube contained within 0.03 mm. '
                          'Floating-point Boolean results use the listed volume tolerance.',
              'scope': 'Digital meshes and native audit evidence. Physical fit is pending.'}
    try:
        run(mf, args, report)
    except (OSError, ValueError, KeyError, RuntimeError, subprocess.CalledProcessError) as error:
        report['failures'].append(str(error))
    mesh.write_once(args.report, (json.dumps(report, indent=2, ensure_ascii=False) + '\n').encode('utf-8'))
    print(json.dumps({'status': report['status'], 'parts_checked': len(report['parts']), 'failures': report['failures'],
                      'fresh_mesh_failures': report['fresh_mesh_failures']},
                     ensure_ascii=False))
    return int(report['status'] not in mesh.PASS_STATUSES)


if __name__ == '__main__':
    sys.exit(main())
