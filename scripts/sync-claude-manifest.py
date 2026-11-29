#!/usr/bin/env python3
"""Synchronize Claude's explicitly registered nested skills."""
import json
from pathlib import Path
import sys

root = Path(__file__).resolve().parent.parent
manifest_path = root / '.claude-plugin/plugin.json'
manifest = json.loads(manifest_path.read_text())
manifest['skills'] = ['./skills/'] + [
    './' + str(path.parent.relative_to(root))
    for path in sorted((root / 'skills').glob('**/SKILL.md'))
    if path.parent.parent != root / 'skills'
]
updated = json.dumps(manifest, indent=2, ensure_ascii=False) + '\n'
if sys.argv[1:] == ['--check']:
    if manifest_path.read_text() != updated:
        sys.exit('Claude manifest is out of date; run python3 scripts/sync-claude-manifest.py')
elif sys.argv[1:]:
    sys.exit('Usage: python3 scripts/sync-claude-manifest.py [--check]')
else:
    manifest_path.write_text(updated)
