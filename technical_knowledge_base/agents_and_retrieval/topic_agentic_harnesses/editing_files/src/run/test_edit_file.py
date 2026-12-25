"""The printed tool on the files that can hurt it. usage: python3 -B test_edit_file.py   (works in a temporary folder)"""
import os, stat, sys, tempfile, unittest
from pathlib import Path
from unittest import mock
sys.path.insert(0, str(Path(__file__).resolve().parent)); import edit_file as T


class Edit(unittest.TestCase):
    def setUp(self):
        self.here = os.getcwd(); self.d = tempfile.TemporaryDirectory(); os.chdir(self.d.name); T.seen.clear()
    def tearDown(self): os.chdir(self.here); self.d.cleanup()
    def put(self, data, name="a.py"): Path(name).write_bytes(data); T.read_file(name); return name
    def only(self, *names): self.assertEqual(sorted(os.listdir(".")), sorted(names))     # no second file left behind
    def test_plain(self):
        p = self.put(b"a = 1\nb = 2\n"); self.assertEqual(T.edit_file(p, "a = 1", "a = 3"), "Changed a.py."); self.assertEqual(Path(p).read_bytes(), b"a = 3\nb = 2\n"); self.only(p)
        self.assertEqual(T.edit_file(p, "a = 3", "a = 4"), "Changed a.py.")               # twice in a row, no new reading
    def test_not_read(self): Path("a.py").write_bytes(b"a = 1\n"); self.assertIn("read a.py first", T.edit_file("a.py", "1", "2")); self.assertEqual(Path("a.py").read_bytes(), b"a = 1\n")
    def test_changed_since(self): p = self.put(b"a = 1\n"); Path(p).write_bytes(b"a = 1\n#\n"); self.assertIn("has changed", T.edit_file(p, "1", "2")); self.assertEqual(Path(p).read_bytes(), b"a = 1\n#\n")
    def test_only_endings_changed(self): p = self.put(b"a = 1\n"); Path(p).write_bytes(b"a = 1\r\n"); self.assertIn("has changed", T.edit_file(p, "1", "2"))
    def test_counts(self):
        p = self.put(b"a = 1\na = 1\n")
        for old, n in (("a = 1", 2), ("c", 0), ("", 13)): self.assertIn(f"found {n} times", T.edit_file(p, old, "x")); self.assertEqual(Path(p).read_bytes(), b"a = 1\na = 1\n")
    def test_cannot_encode(self): p = self.put(b"a = 1\n"); self.assertIn("cannot be saved", T.edit_file(p, "1", "'\ud83d'")); self.assertEqual(Path(p).read_bytes(), b"a = 1\n"); self.only(p)
    def test_other_letters(self): p = self.put("a = 'é'\n".encode()); T.edit_file(p, "é", "€ 😀"); self.assertEqual(Path(p).read_bytes(), "a = '€ 😀'\n".encode())
    def test_windows(self):
        p = self.put(b"a = 1\r\nb = 2\r\nc = 3\r\n"); self.assertEqual(T.edit_file(p, "a = 1\nb = 2", "a = 1\nx = 0\nb = 4"), "Changed a.py."); self.assertEqual(Path(p).read_bytes(), b"a = 1\r\nx = 0\r\nb = 4\r\nc = 3\r\n")
    def test_mixed_endings(self): p = self.put(b"a = 1\r\nb = 2\nc = 3\n"); T.edit_file(p, "c = 3", "c = 4"); self.assertEqual(Path(p).read_bytes(), b"a = 1\r\nb = 2\nc = 4\n")
    def test_disk_full(self):
        p = self.put(b"a = 1\n")
        with mock.patch("os.replace", side_effect=OSError("no space")), self.assertRaises(OSError): T.edit_file(p, "1", "2")
        self.assertEqual(Path(p).read_bytes(), b"a = 1\n")
    def test_mode(self): p = self.put(b"a = 1\n"); os.chmod(p, 0o755); T.edit_file(p, "1", "2"); self.assertEqual(stat.S_IMODE(os.stat(p).st_mode), 0o755)
    def test_link(self): self.put(b"a = 1\n"); os.symlink("a.py", "b.py"); T.read_file("b.py"); T.edit_file("b.py", "1", "2"); self.assertTrue(os.path.islink("b.py")); self.assertEqual(Path("a.py").read_bytes(), b"a = 2\n")
    def test_broken(self): p = self.put(b"a = 1\n"); self.assertIn("cannot read it any more", T.edit_file(p, "1", "(")); self.assertEqual(Path(p).read_bytes(), b"a = (\n")
    def test_null(self): p = self.put(b"a = 1\n"); self.assertIn("cannot read it any more", T.edit_file(p, "1", "\0"))
    def test_mark_at_the_start(self): p = self.put(b"\xef\xbb\xbfa = 1\n"); self.assertEqual(T.edit_file(p, "1", "2"), "Changed a.py."); self.assertEqual(Path(p).read_bytes(), b"\xef\xbb\xbfa = 2\n")
    def test_not_done_here(self):                                                          # what the page says that it does not do
        with self.assertRaises(FileNotFoundError): T.read_file("no.py")
        with self.assertRaises(UnicodeDecodeError): self.put(b"\xff\xfe\n")
        os.mkdir("in"); Path("out.txt").write_bytes(b"1"); os.chdir("in"); T.read_file("../out.txt"); self.assertEqual(T.edit_file("../out.txt", "1", "2"), "Changed ../out.txt."); os.chdir("..")
if __name__ == "__main__": unittest.main()
