import json
import sys
import types
import unittest
from pathlib import Path
from unittest.mock import Mock


ROOT = Path(__file__).resolve().parents[1]
sys.modules.setdefault(
    "decky",
    types.SimpleNamespace(DECKY_USER_HOME="/home/deck", logger=Mock()),
)
sys.path.insert(0, str(ROOT / "py_modules"))

from lsfg_vk.constants import ARCHIVE_AARCH64_FILENAME, ARCHIVE_FILENAME


class RemoteBinaryTests(unittest.TestCase):
    def setUp(self):
        package = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))
        self.binaries = {entry["name"]: entry for entry in package["remote_binary"]}

    def test_installer_archives_are_bundled(self):
        self.assertIn(ARCHIVE_FILENAME, self.binaries)
        self.assertIn(ARCHIVE_AARCH64_FILENAME, self.binaries)

    def test_aarch64_archive_matches_x86_version(self):
        version = ARCHIVE_FILENAME.removeprefix("lsfg-vk-").removesuffix(".tar.xz")
        self.assertEqual(ARCHIVE_AARCH64_FILENAME, f"lsfg-vk-{version}-aarch64.tar.xz")
        self.assertTrue(
            self.binaries[ARCHIVE_AARCH64_FILENAME]["url"].endswith(
                f"/releases/download/lsfg-vk-{version}-aarch64/{ARCHIVE_AARCH64_FILENAME}"
            )
        )

    def test_every_binary_is_pinned(self):
        for name, entry in self.binaries.items():
            self.assertRegex(entry["sha256hash"], r"^[0-9a-f]{64}$", name)


if __name__ == "__main__":
    unittest.main()
