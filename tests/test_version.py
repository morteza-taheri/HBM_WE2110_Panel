"""Guard against version drift between the app, the EXE resource and the docs."""
import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent


def _app_version():
    source = (ROOT / "we2110_panel_qt.py").read_text(encoding="utf-8")
    match = re.search(r'^APP_VER\s*=\s*"([^"]+)"', source, re.MULTILINE)
    if not match:
        raise AssertionError("APP_VER not found in we2110_panel_qt.py")
    return match.group(1)


class VersionConsistencyTests(unittest.TestCase):
    def test_app_version_is_semver(self):
        self.assertRegex(_app_version(), r"^\d+\.\d+\.\d+$")

    def test_readme_shows_the_app_version(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn(_app_version(), readme)

    def test_release_notes_target_the_app_version(self):
        notes = (ROOT / "docs" / "RELEASE_NOTES.md").read_text(encoding="utf-8")
        self.assertIn("v" + _app_version(), notes)

    def test_pyinstaller_version_resource_matches_the_app_version(self):
        info = (ROOT / "version_info.txt").read_text(encoding="utf-8")
        major, minor, patch = _app_version().split(".")
        expected = "(%s, %s, %s, 0)" % (major, minor, patch)
        self.assertEqual(info.count("filevers=" + expected), 1)
        self.assertEqual(info.count("prodvers=" + expected), 1)
        self.assertIn("StringStruct(u'FileVersion', u'%s.0')" % _app_version(), info)
        self.assertIn("StringStruct(u'ProductVersion', u'%s.0')" % _app_version(), info)

    def test_spec_embeds_the_version_resource(self):
        spec = (ROOT / "WE2110-Panel.spec").read_text(encoding="utf-8")
        self.assertIn("version='version_info.txt'", spec)


if __name__ == "__main__":
    unittest.main()
