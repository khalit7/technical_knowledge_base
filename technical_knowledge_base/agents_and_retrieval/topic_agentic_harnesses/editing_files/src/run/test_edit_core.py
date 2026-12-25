"""The short core of section 9: its four checks, what it does not do (the page says so), and the six calls of try_it.py with both versions.
usage: python3 -B test_edit_core.py <folder with a copy of kiosk/ that has the five-cent fault: "{rest}" for "{rest:02d}" in money.py>   (without a folder: the first tests only)"""
import os, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path
from unittest import mock
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); import edit_core as T
PROJECT = Path(sys.argv.pop(1)).resolve() if len(sys.argv) > 1 else None


class Core(unittest.TestCase):
    def setUp(self): self.here = os.getcwd(); self.d = tempfile.TemporaryDirectory(); os.chdir(self.d.name); T.seen.clear()
    def tearDown(self): os.chdir(self.here); self.d.cleanup()
    def put(self, data): Path("a.py").write_bytes(data); T.read_file("a.py")
    def same(self, data): self.assertEqual(Path("a.py").read_bytes(), data)
    def test_check_1(self): Path("a.py").write_bytes(b"a = 1\n"); self.assertIn("read a.py first", T.edit_file("a.py", "1", "2")); self.same(b"a = 1\n")
    def test_check_2(self): self.put(b"a = 1\n"); Path("a.py").write_bytes(b"a = 1\n#\n"); self.assertIn("has changed", T.edit_file("a.py", "1", "2")); self.same(b"a = 1\n#\n")
    def test_check_3(self):
        self.put(b"a = 1\na = 1\n")
        for old, n in (("a = 1", 2), ("c", 0)): self.assertIn(f"found {n} times", T.edit_file("a.py", old, "x")); self.same(b"a = 1\na = 1\n")
    def test_check_4(self): self.put(b"a = 1\n"); self.assertIn("cannot read it any more", T.edit_file("a.py", "1", "(")); self.same(b"a = (\n")
    def test_twice_in_a_row(self): self.put(b"a = 1\n"); T.edit_file("a.py", "1", "2"); self.assertEqual(T.edit_file("a.py", "2", "3"), "Changed a.py."); self.same(b"a = 3\n")
    def test_fault_windows(self): self.put(b"a = 1\r\nb = 2\r\n"); T.edit_file("a.py", "1", "3"); self.same(b"a = 3\nb = 2\n")            # every line changed: the page says so
    def test_fault_empty(self):                                                                                                      # the old text is gone: the page says so
        self.put(b"a = 1\n")
        with self.assertRaises(UnicodeEncodeError): T.edit_file("a.py", "1", "'\ud83d'")
        self.assertNotEqual(Path("a.py").read_bytes(), b"a = 1\n")
    @unittest.skipUnless(PROJECT, "no copy of kiosk given")
    def test_six_calls_both_versions(self):
        want = (HERE.parent / "runs/try_it_out.txt").read_text()
        for name in ("edit_core", "edit_file"):
            shutil.copytree(PROJECT / "kiosk", "kiosk", dirs_exist_ok=True); Path("t.py").write_text((HERE / "try_it.py").read_text().replace("from edit_core", "from " + name))
            self.assertEqual(subprocess.run([sys.executable, "-B", "t.py"], env={**os.environ, "PYTHONPATH": str(HERE)}, capture_output=True, text=True).stdout, want, name); shutil.rmtree("kiosk")
if __name__ == "__main__": unittest.main()
