import sys
import tempfile
import unittest
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "py_modules"))

from lsfg_vk.launchers import armada


class LauncherTests(unittest.TestCase):
    def test_armada_reads_the_plugin_features_file(self):
        with tempfile.TemporaryDirectory() as tempdir:
            features = Path(tempdir) / "plugin-features"
            self.assertFalse(armada(features))
            features.write_text("control.other\n", encoding="utf-8")
            self.assertFalse(armada(features))
            features.write_text("control.other\nlaunch.wrapper\n", encoding="utf-8")
            self.assertTrue(armada(features))
            features.write_bytes(b"\xff")
            self.assertFalse(armada(features))


if __name__ == "__main__":
    unittest.main()
