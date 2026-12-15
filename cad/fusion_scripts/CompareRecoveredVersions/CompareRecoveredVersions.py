"""Read-only comparison of already-open WARDEN v112 and v113 documents.

Only JSON evidence is written. No features, visibility, parameters, documents or
Bridge state are changed; old jobs are never executed.
"""
from collections import Counter
import datetime
import hashlib
import json
from pathlib import Path
import time
import traceback

import adsk.core
import adsk.fusion


def bounds(body):
    box = body.boundingBox
    return [[round(box.minPoint.x * 10, 5), round(box.maxPoint.x * 10, 5)],
            [round(-box.maxPoint.y * 10, 5), round(-box.minPoint.y * 10, 5)],
            [round(box.minPoint.z * 10, 5), round(box.maxPoint.z * 10, 5)]]


def snapshot(doc):
    design = adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
    bodies, objects = {}, {}
    root = design.rootComponent
    groups = [('ROOT', root.bRepBodies)]
    groups += [(occ.fullPathName, occ.bRepBodies) for occ in root.allOccurrences]
    for path, collection in groups:
        for i in range(collection.count):
            body = collection.item(i)
            if not body.isSolid:
                continue
            key = path + ' | ' + body.name
            bodies[key] = {'name': body.name, 'path': path, 'bounds_mm': bounds(body),
                           'volume_mm3': round(body.volume * 1000, 5),
                           'faces': body.faces.count}
            objects[key] = body
    timeline = []
    for i in range(design.timeline.count):
        try:
            timeline.append(design.timeline.item(i).entity.name)
        except Exception:
            timeline.append('<unavailable>')
    return bodies, objects, timeline


def run(context):
    app = adsk.core.Application.get()
    root = Path(__file__).resolve().parents[3]
    output = root / 'venv' / 'recovery' / 'v112-v113-comparison.json'
    output.parent.mkdir(parents=True, exist_ok=True)
    report = {'checked_at_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
              'status': 'running', 'coordinates': 'project mm: X=Fusion X, Y=-Fusion Y, Z=Fusion Z'}
    output.write_text(json.dumps(report, indent=2), encoding='utf-8')
    state = Path.home() / '.claudebridge_done.json'
    state_hash = hashlib.sha256(state.read_bytes()).hexdigest()
    try:
        documents = {}
        for i in range(app.documents.count):
            doc = app.documents.item(i)
            data = doc.dataFile
            if data is not None and data.name == 'autoDrommate chassis v1':
                documents[data.versionNumber] = doc
        if not all(version in documents for version in (112, 113)):
            raise RuntimeError('Open the existing v112 and v113 documents first.')
        report['documents_before'] = {
            str(v): {'version': v, 'modified': documents[v].isModified,
                     'description': documents[v].dataFile.description} for v in (112, 113)}
        old, old_objects, old_timeline = snapshot(documents[112])
        new, new_objects, new_timeline = snapshot(documents[113])
        added = sorted(new.keys() - old.keys())
        removed = sorted(old.keys() - new.keys())
        changed = []
        for key in sorted(old.keys() & new.keys()):
            if (abs(old[key]['volume_mm3'] - new[key]['volume_mm3']) > 0.01
                    or old[key]['bounds_mm'] != new[key]['bounds_mm']
                    or old[key]['faces'] != new[key]['faces']):
                changed.append({'key': key, 'before': old[key], 'after': new[key]})
        report.update({'solid_count_before': len(old), 'solid_count_after': len(new),
                       'added': [dict(key=key, **new[key]) for key in added],
                       'removed': [dict(key=key, **old[key]) for key in removed],
                       'changed': changed,
                       'added_timeline_names': list((Counter(new_timeline) - Counter(old_timeline)).elements())})
        tbm = adsk.fusion.TemporaryBRepManager.get()
        difference = adsk.fusion.BooleanTypes.DifferenceBooleanType
        intersection = adsk.fusion.BooleanTypes.IntersectionBooleanType
        floor_key = next((key for key in old.keys() & new.keys()
                          if old[key]['name'] == 'Floor_A'), None)
        candidates = [(key, new_objects[key]) for key in added]
        if floor_key:
            extra = tbm.copy(new_objects[floor_key])
            cut = tbm.copy(old_objects[floor_key])
            added_ok = tbm.booleanOperation(extra, tbm.copy(old_objects[floor_key]), difference)
            removed_ok = tbm.booleanOperation(cut, tbm.copy(new_objects[floor_key]), difference)
            report['floor_material_delta_mm3'] = {
                'added': round(extra.volume * 1000, 5) if added_ok else None,
                'removed': round(cut.volume * 1000, 5) if removed_ok else None}
            if added_ok and extra.volume > 0:
                candidates.append(('NEW_FLOOR_MATERIAL', extra))
        overlaps, errors, seen = [], [], set()
        deadline = time.monotonic() + 90
        complete = True
        for candidate_name, candidate in candidates:
            for other_name, other in new_objects.items():
                if time.monotonic() > deadline:
                    complete = False
                    break
                if (candidate_name == other_name
                        or (candidate_name == 'NEW_FLOOR_MATERIAL' and other_name == floor_key)):
                    continue
                pair = tuple(sorted((candidate_name, other_name)))
                if pair in seen or not candidate.boundingBox.intersects(other.boundingBox):
                    continue
                seen.add(pair)
                try:
                    result = tbm.copy(candidate)
                    if not tbm.booleanOperation(result, tbm.copy(other), intersection):
                        errors.append(list(pair))
                        continue
                    volume = result.volume * 1000
                    if volume > 0.5:
                        overlaps.append({'bodies': list(pair), 'intersection_mm3': round(volume, 5)})
                except Exception as exc:
                    errors.append({'bodies': list(pair), 'error': str(exc)})
            if not complete:
                break
        report['overlap_check'] = {'complete': complete, 'threshold_mm3': 0.5,
                                   'intersections': overlaps, 'errors': errors,
                                   'note': 'Temporary BRep only. Reported contacts require engineering interpretation; this is not a hardware fit test.'}
        report['documents_after'] = {str(v): {'modified': documents[v].isModified} for v in (112, 113)}
        report['bridge_state_unchanged'] = hashlib.sha256(state.read_bytes()).hexdigest() == state_hash
        report['status'] = 'complete'
    except Exception:
        report['status'] = 'error'
        report['error'] = traceback.format_exc()
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    app.userInterface.messageBox('Read-only v112/v113 comparison: %s\n%s' % (report['status'], output))
