"""No production, deployment, save, or history writes."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

import task045_summary as summary


class Probe(unittest.TestCase):
    def test_import_and_default(self):
        # Run the actual entry point with only two metadata copies, no build script.
        with tempfile.TemporaryDirectory(dir=summary.root/'artifacts') as tmp:
            folder = Path(tmp)
            pkg = folder/'artifacts/task028/package'
            pkg.mkdir(parents=True)
            for n in ('sharedassets1.assets', 'sharedassets2.assets'):
                shutil.copyfile(summary.root/'artifacts/task028/package'/n, pkg/n)
            scripts = folder/'scripts'
            scripts.mkdir()
            shutil.copyfile(summary.root/'scripts/task028_probe.py', scripts/'task028_probe.py')
            code = """
import sys, os, runpy
sys.path.insert(0, 'scripts')
def guard(event, args):
    if event == 'open':
        path, mode, flags = args
        if str(path).endswith(('task028.py', 'task028.pyc')) or flags & (
                os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND):
            raise RuntimeError(str(path))
    if event in ('os.mkdir', 'os.remove', 'os.rename', 'subprocess.Popen', 'os.system'):
        raise RuntimeError(event)
sys.addaudithook(guard)
import task028_probe
assert 'UnityPy' not in sys.modules
print('imported')
runpy.run_path('scripts/task028_probe.py', run_name='__main__')
"""
            p = subprocess.run([sys.executable, '-B', '-c', code], cwd=folder,
                               capture_output=True, timeout=90)
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertTrue(p.stdout.startswith(b'imported'))
            for name in (b'S1:1796', b'S2:1422', b'S2:2130'):
                self.assertIn(name+b' atlas', p.stdout)


class Deployment(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(dir=summary.root/'artifacts')
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        self.logs = self.folder/'installation'
        self.logs.mkdir()
        self.index = self.folder/'batch.json'
        shutil.copyfile(summary.INDEX, self.index)
        self.expected = json.loads((summary.root/'reports/task045/summary.json').read_bytes())
        for name in self.expected['evidence']:
            shutil.copyfile(summary.base/name, self.folder/name)
        self.rb, = self.logs.glob('readback-*.json')

    def collect(self):
        return summary.summarize(self.folder, self.index)

    def test_original(self):
        self.assertEqual(self.collect(), self.expected)

    def test_missing_or_changed_evidence(self):
        for key in summary.pins:
            with self.subTest(key=key):
                path = self.folder/(key+'.json')
                raw = path.read_bytes()
                path.unlink()
                with self.assertRaises(FileNotFoundError):
                    self.collect()
                path.write_bytes(raw+b' ')
                with self.assertRaisesRegex(RuntimeError, 'SHA-256 mismatch'):
                    self.collect()
                changed = json.loads(raw)
                changed['candidate'] = summary.B
                path.write_text(json.dumps(changed))
                with self.assertRaisesRegex(RuntimeError, 'SHA-256 mismatch'):
                    self.collect()
                path.write_bytes(raw)

    def test_index_substitution(self):
        index = json.loads(self.index.read_bytes())
        index['audit.json'] = index['build.json']
        self.index.write_text(json.dumps(index))
        with self.assertRaisesRegex(RuntimeError, 'Wrong deployment index'):
            self.collect()

    def test_repeat_checks_and_failed_attempts(self):
        shutil.copyfile(self.rb, self.logs/'readback-repeat.json')
        later = json.loads(self.rb.read_bytes())
        later.update(utc='2026-12-23T00:00:00+00:00', savesUnchanged=False)
        (self.logs/'readback-later.json').write_text(json.dumps(later))
        for mode in ('deploy29', 'restore29'):
            event = next(self.logs.glob(mode+'-*.json'))
            shutil.copyfile(event, self.logs/(mode+'-another-attempt.json'))
            (self.logs/(mode+'-failed.json')).write_text('{"status":"ERROR"}')
        files = list(self.logs.iterdir())
        self.assertEqual(self.collect(), self.expected)
        self.assertEqual(set(files), set(self.logs.iterdir()))
        self.rb.unlink()
        with self.assertRaises(FileNotFoundError):
            self.collect()

    def test_bound_record_change(self):
        for path in (self.rb, self.logs/'recovery.json', next(self.logs.glob('deploy29-*.json')),
                     next(self.logs.glob('restore29-*.json'))):
            with self.subTest(name=path.name):
                raw = path.read_bytes()
                path.write_bytes(raw+b' ')
                with self.assertRaisesRegex(RuntimeError, 'SHA-256 mismatch'):
                    self.collect()
                path.write_bytes(raw)


if __name__ == '__main__':
    unittest.main(verbosity=2)
