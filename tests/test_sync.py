"""The generated copies (recipes/index.json, GALLERY.md, quoted counts) match their sources."""
import contextlib
import importlib.util
import io
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "sync.py"


class SyncTest(unittest.TestCase):
    def test_generated_copies_are_in_sync(self):
        spec = importlib.util.spec_from_file_location("sync", SCRIPT)
        sync = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(sync)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = sync.main(["--check"])
        self.assertEqual(code, 0, out.getvalue())


if __name__ == "__main__":
    unittest.main()
