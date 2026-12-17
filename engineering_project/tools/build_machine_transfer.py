"""Build a credential-free, allowlisted JOOO handoff package; no CAD execution."""
import hashlib
import json
from pathlib import Path
import subprocess
import tomllib
import zipfile

ROOT = Path(__file__).resolve().parents[2]
HOME = Path.home()
OUT = ROOT / 'engineering_project/environment/migration/JOOO_2026-12-17'
ARCHIVE = OUT / 'WARDEN_JOOO_TRANSFER_2026-12-17.zip'
OLD = ROOT.parent.parent / 'robot_archive_2026-12-15'
PROFILE = HOME / 'AppData/Roaming/Orca-Flashforge/user/default'
payload, fingerprints = {}, {}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def add(src, target):
    src = Path(src)
    if target in payload or target.startswith('/') or '..' in Path(target).parts:
        raise ValueError(f'Duplicate/unsafe target: {target}')
    if not src.is_file() or src.is_symlink():
        raise ValueError(f'Missing/linked source: {src}')
    data = src.read_bytes()
    payload[target] = data
    fingerprints[src] = sha(data)


def main():
    if ARCHIVE.exists():
        raise SystemExit('Existing transfer archive preserved; use a new version directory for a new snapshot.')
    for name in ['RESTORE.md', 'restore_personal_setup.py']:
        add(OUT / name, name)
    for suffix in ['3mf', 'gcode', 'verification.json']:
        name = 'PETG_Test_0.20mm_2026-12-17' + ('_' if suffix == 'verification.json' else '.') + suffix
        add(ROOT.parent / name, 'print_jobs/' + name)
    for kind in ['process', 'filament']:
        for ext in ['json', 'info']:
            src = PROFILE / kind / f'PETG_Test_0.20mm.{ext}'
            add(src, f'slicer_profiles/{kind}/{src.name}')
    codex = HOME / '.codex'
    skill = codex / 'skills/adaptive-model-router'
    for src in sorted(skill.rglob('*')):
        if src.is_file() and '__pycache__' not in src.parts and src.suffix != '.pyc':
            add(src, 'codex/' + src.relative_to(codex).as_posix())
    for level in range(5):
        add(codex / f'agents/amr_l{level}.toml', f'codex/agents/amr_l{level}.toml')
        add(codex / f'amr-l{level}.config.toml', f'codex/amr-l{level}.config.toml')
    add(codex / 'AGENTS.md', 'codex/AGENTS.md')
    config = tomllib.loads((codex / 'config.toml').read_text(encoding='utf-8'))
    payload['settings_reference/model_defaults.toml'] = ''.join(f'{k} = {json.dumps(config[k])}\n' for k in ['model', 'model_reasoning_effort'] if k in config).encode()
    for folder in ['drawings', 'pdf']:
        files = sorted(p for p in (OLD / folder).iterdir() if p.is_file())
        if not files:
            raise ValueError(f'Missing historical reference folder: {folder}')
        for src in files:
            if src.suffix.lower() in {'.slddrw', '.slddrt', '.png', '.pdf'}:
                add(src, f'legacy_drawing_reference/{folder}/{src.name}')
    old_print = ROOT / 'cad/print_packages/v118_2026-12-15/autoDrommate_v118_PRINT_PREP_2026-12-17.zip'
    add(old_print, 'cad_print_package/' + old_print.name)
    for name in ['AGENTS.md', 'engineering_project/FACTS.md', 'engineering_project/PROJECT_STATE.md', 'engineering_project/NEXT_STEPS.md', 'engineering_project/WORKLOG.md', 'course_deliverables/02_Engineering_Drawing/README.md', 'course_deliverables/02_Engineering_Drawing/TEMPLATE.md', 'course_deliverables/02_Engineering_Drawing/PART_REUSE_AUDIT.json']:
        add(ROOT / name, 'repo_context/' + name)
    forbidden = ['auth.json', '.env', 'config.toml', 'Orca-Flashforge.conf']
    assert not any(Path(name).name in forbidden for name in payload)
    for name, data in payload.items():
        if name.endswith('.info'):
            assert all(not line.partition('=')[2].strip() for line in data.decode().splitlines() if line.startswith(('user_id', 'setting_id')))
    head = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    manifest = {'schema_version': 1, 'snapshot_date': '2026-12-17', 'source_machine': 'JOOO', 'repository': 'https://github.com/prommitr27-dev/autoDrommate.git', 'repository_base_commit': head, 'cad_revision': 118, 'reviewed_commits': ['20a2021', '7350bbe', 'ed9a186', 'f18ff6c'], 'physical_insert_fit': 'not yet confirmed', 'manifest_excludes_itself': True, 'files': [{'path': name, 'bytes': len(data), 'sha256': sha(data)} for name, data in sorted(payload.items())]}
    data = (json.dumps(manifest, ensure_ascii=False, indent=2) + '\n').encode()
    with zipfile.ZipFile(ARCHIVE, 'x', compression=zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for name, content in sorted(payload.items()):
            z.writestr(name, content)
        z.writestr('MANIFEST.json', data)
    with zipfile.ZipFile(ARCHIVE) as z:
        assert z.testzip() is None
        assert set(z.namelist()) == set(payload) | {'MANIFEST.json'}
        for name, content in payload.items():
            assert z.read(name) == content
    for src, before in fingerprints.items():
        assert sha(src.read_bytes()) == before, f'Source changed during snapshot: {src}'
    (OUT / 'MANIFEST.json').write_bytes(data)
    report = {'archive': ARCHIVE.name, 'archive_sha256': sha(ARCHIVE.read_bytes()), 'archive_bytes': ARCHIVE.stat().st_size, 'payload_files': len(payload), 'source_files_unchanged': True, 'crc_and_payload_sha256': 'passed', 'base_commit': head}
    (OUT / 'VERIFICATION.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(report))


if __name__ == '__main__':
    main()
