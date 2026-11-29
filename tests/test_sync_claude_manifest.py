import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


class SyncManifestTest(unittest.TestCase):
    def test_nested_skills_are_synced_and_checked(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'scripts').mkdir()
            (root / '.claude-plugin').mkdir()
            script = Path(__file__).resolve().parents[1] / 'scripts/sync-claude-manifest.py'
            shutil.copy(script, root / 'scripts')
            manifest = root / '.claude-plugin/plugin.json'
            manifest.write_text(json.dumps({'name': 'example', 'skills': ['./skills/', './stale']}))
            for skill in ('top', 'parent/z', 'parent/a', 'parent/a/deeper'):
                path = root / 'skills' / skill
                path.mkdir(parents=True, exist_ok=True)
                (path / 'SKILL.md').touch()
            command = ['python3', str(root / 'scripts/sync-claude-manifest.py')]
            self.assertNotEqual(subprocess.run(command + ['--check'], capture_output=True).returncode, 0)
            subprocess.run(command, check=True)
            self.assertEqual(json.loads(manifest.read_text()), {'name': 'example', 'skills': [
                './skills/', './skills/parent/a', './skills/parent/a/deeper', './skills/parent/z',
            ]})
            subprocess.run(command + ['--check'], check=True)
            (root / 'skills/parent/z/SKILL.md').unlink()
            self.assertNotEqual(subprocess.run(command + ['--check'], capture_output=True).returncode, 0)


if __name__ == '__main__':
    unittest.main()
