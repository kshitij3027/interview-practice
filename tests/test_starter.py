import pathlib
import subprocess
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]

class StarterTests(unittest.TestCase):
    def run_data(self, data, *args):
        with tempfile.TemporaryDirectory() as directory:
            path = pathlib.Path(directory) / 'input.txt'
            path.write_text(data)
            return subprocess.run([str(ROOT / 'marketlens'), str(path), *args],
                                  capture_output=True, text=True)

    def test_fixture_counts(self):
        p = subprocess.run([str(ROOT / 'marketlens'), str(ROOT / 'fixtures/batch.txt'), '--validate'],
                           capture_output=True, text=True)
        self.assertEqual((p.returncode, p.stdout), (0, 'lots=11 queries=8\n'))

    def test_empty_input(self):
        p = self.run_data('\n', '--validate')
        self.assertEqual((p.returncode, p.stdout), (0, 'lots=0 queries=0\n'))

    def test_conflict(self):
        p = self.run_data('P a 1 X Y 1 1 0 settled\nP a 1 X Y 1 2 0 settled\n', '--validate')
        self.assertNotEqual(p.returncode, 0)
        self.assertEqual(p.stdout, '')
        self.assertIn('conflicting revision', p.stderr)

    def test_bad_window(self):
        p = self.run_data('Q a X Y 2 2\n', '--validate')
        self.assertNotEqual(p.returncode, 0)
        self.assertEqual(p.stdout, '')

    def test_bad_number(self):
        p = self.run_data('P a 1 X Y 1 1.0 2 settled\n', '--validate')
        self.assertNotEqual(p.returncode, 0)
        self.assertEqual(p.stdout, '')

if __name__ == '__main__':
    unittest.main()
