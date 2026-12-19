import hashlib
import tempfile
import unittest
from pathlib import Path

import panel


class PanelTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / panel.NAME
        self.data = (b"prefix GlassCardBorder" + panel.VISIBLE +
                     b"BatteryPerformanceMode PerformanceModeOptions DevicePanel suffix")
        self.path.write_bytes(self.data)

    def test_round_trip(self):
        self.assertEqual(panel.run(self.path, "check"), "visible")
        self.assertEqual(list(self.path.parent.iterdir()), [self.path])
        self.assertEqual(panel.run(self.path, "hide"), "hidden")
        expected = self.data.replace(panel.VISIBLE, panel.HIDDEN)
        self.assertEqual(len(expected), len(self.data))
        self.assertEqual(self.path.read_bytes(), expected)
        panel.run(self.path, "hide")
        panel.run(self.path, "restore")
        self.assertEqual(self.path.read_bytes(), self.data)

    def test_unknown_or_ambiguous(self):
        for data in (b"", panel.VISIBLE, self.data * 2, self.data.replace(b"IsEditing", b"IsEdited!")):
            self.path.write_bytes(data)
            with self.assertRaises(ValueError):
                panel.run(self.path, "hide")
            self.assertEqual(self.path.read_bytes(), data)

    def test_conflicting_backup(self):
        panel.backup(self.path).write_bytes(b"other")
        with self.assertRaises(ValueError):
            panel.run(self.path, "hide")
        self.assertEqual(self.path.read_bytes(), self.data)

    def test_changed_after_patch(self):
        panel.run(self.path, "hide")
        changed = self.path.read_bytes() + b"update"
        self.path.write_bytes(changed)
        with self.assertRaises(ValueError):
            panel.run(self.path, "restore")
        self.assertEqual(self.path.read_bytes(), changed)

    def test_supported_release_identity(self):
        data = b"supported fixture"
        digest = hashlib.sha256(data).hexdigest().upper()
        panel.SUPPORTED_SHA256.add(digest)
        self.assertTrue(panel.is_supported_identity(data, panel.VERSION_DIR, digest))
        self.assertFalse(panel.is_supported_identity(data, "6.0.0.39", digest))
        self.assertFalse(panel.is_supported_identity(data, panel.VERSION_DIR, "0" * 64))
