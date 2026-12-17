"""Verify all transfer payloads and optionally restore new personal settings.

Default: dry-run. Existing different files stop the operation before any writes.
Run from an extracted transfer archive, with Codex and Flash Studio closed.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil


def inside(root, relative):
    relative = Path(relative)
    if relative.is_absolute() or '..' in relative.parts:
        raise ValueError(f'Unsafe relative path: {relative}')
    path = (root / relative).resolve()
    if not path.is_relative_to(root.resolve()):
        raise ValueError(f'Path leaves target directory: {path}')
    return path


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--payload-root', type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument('--codex-home', type=Path, default=Path(os.environ.get('CODEX_HOME', str(Path.home() / '.codex'))))
    parser.add_argument('--slicer-user-dir', type=Path)
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()
    base = args.payload_root.resolve()
    try:
        manifest = json.loads((base / 'MANIFEST.json').read_text(encoding='utf-8'))
        planned, conflicts, identical = [], [], 0
        seen = set()
        for entry in manifest['files']:
            rel = entry['path']
            if rel in seen:
                raise ValueError(f'Duplicate manifest entry: {rel}')
            seen.add(rel)
            src = inside(base, rel)
            if not src.is_file() or src.stat().st_size != entry['bytes'] or digest(src) != entry['sha256']:
                raise ValueError(f'Payload hash/size mismatch: {rel}')
            if rel.startswith('codex/'):
                dst = inside(args.codex_home, rel.removeprefix('codex/'))
            elif rel.startswith('slicer_profiles/') and args.slicer_user_dir:
                dst = inside(args.slicer_user_dir, rel.removeprefix('slicer_profiles/'))
            else:
                continue
            if src == dst:
                raise ValueError(f'Source equals destination: {rel}')
            if dst.exists():
                if not dst.is_file() or digest(dst) != entry['sha256']:
                    conflicts.append(str(dst))
                else:
                    identical += 1
            else:
                planned.append((src, dst))
        if conflicts:
            print(json.dumps({'status': 'blocked_before_writes', 'conflicts': conflicts}, ensure_ascii=False))
            return 2
        if args.apply:
            for src, dst in planned:
                dst.parent.mkdir(parents=True, exist_ok=True)
                # Exclusive creation protects against files appearing after preflight.
                with src.open('rb') as source, dst.open('xb') as target:
                    shutil.copyfileobj(source, target)
                assert digest(dst) == digest(src)
        print(json.dumps({'status': 'applied' if args.apply else 'dry_run', 'payloads_verified': len(seen), 'new_files': len(planned), 'identical_skipped': identical, 'destinations': [str(dst) for _, dst in planned]}, ensure_ascii=False))
        return 0
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.exit(2, f'Restore blocked: {exc}\n')


if __name__ == '__main__':
    raise SystemExit(main())
