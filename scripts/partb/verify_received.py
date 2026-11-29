"""Verify imported Part B source/evidence identities; never runs model code."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument('--stage', nargs='+', type=int, choices=(1, 2, 3))
    args = parser.parse_args()
    root = args.root.resolve()
    receipts = ([root / f'part-b/stage-{s}/receipt.json' for s in args.stage]
                if args.stage else sorted((root / 'part-b').glob('stage-*/receipt.json')))
    if not receipts:
        parser.error('No received-stage receipts found')
    checked = {}
    failures = []
    aliases = 0
    for receipt in receipts:
        try:
            record = json.loads(receipt.read_text(encoding='utf-8'))
            entries = record['entries'] + record.get('derived_matlab_sources', []) + record.get('derived_csv_views', [])
            for entry in entries:
                name = entry.get('repository_path', entry.get('file'))
                path = (root / name).resolve()
                if path == root or root not in path.parents:
                    raise ValueError(f'Path outside repository: {name}')
                expected = entry['sha256']
                if name in checked:
                    if checked[name] != expected:
                        raise ValueError(f'Conflicting identities for {name}')
                    aliases += 1
                    continue
                raw = path.read_bytes()
                actual = hashlib.sha256(raw).hexdigest()
                if actual != expected:
                    failures.append(f'{name}: SHA256 mismatch')
                if 'bytes' in entry and len(raw) != entry['bytes']:
                    failures.append(f'{name}: byte count mismatch')
                checked[name] = actual
        except (OSError, ValueError, KeyError, TypeError) as exc:
            failures.append(f'{receipt}: {exc}')
    print(json.dumps({'status': 'fail' if failures else 'pass',
                      'receipts': len(receipts), 'unique_files_checked': len(checked),
                      'duplicate_archive_aliases': aliases, 'failures': failures,
                      'scope': 'File integrity only; no MATLAB/ANSYS execution or numerical acceptance.'}, indent=2))
    return 1 if failures else 0


if __name__ == '__main__':
    raise SystemExit(main())
