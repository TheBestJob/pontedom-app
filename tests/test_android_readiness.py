"""PonteDom Android source contract smoke tests (not emulator/UI tests)."""
import re
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JAVA = ROOT / "app/src/main/java/pl/pontedom/demo/MainActivity.java"
MANIFEST = ROOT / "app/src/main/AndroidManifest.xml"
GRADLE = ROOT / "app/build.gradle"
ANDROID_NS = "{http://schemas.android.com/apk/res/android}"


class AndroidReadinessTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.java = JAVA.read_text(encoding="utf-8")
        cls.gradle = GRADLE.read_text(encoding="utf-8")
        cls.manifest = ET.parse(MANIFEST).getroot()

    def test_android_application_has_launcher(self):
        app = self.manifest.find("application")
        self.assertIsNotNone(app)
        activity = app.find("activity")
        self.assertIsNotNone(activity)
        self.assertEqual(activity.attrib.get(ANDROID_NS + "exported"), "true")
        found = any(
            x.attrib.get(ANDROID_NS + "name") == "android.intent.action.MAIN"
            for x in activity.iter("action")
        )
        self.assertTrue(found, "Android launcher MAIN activity missing")

    def test_internet_and_no_cleartext(self):
        permissions = [x.attrib.get(ANDROID_NS + "name")
                       for x in self.manifest.findall("uses-permission")]
        self.assertIn("android.permission.INTERNET", permissions)
        app = self.manifest.find("application")
        self.assertEqual(app.attrib.get(ANDROID_NS + "usesCleartextTraffic"), "false")

    def test_webview_opens_correct_primary_domain(self):
        self.assertIn('web.loadUrl("https://pontedom.pl/")', self.java)
        self.assertIn('"pontedom.pl".equalsIgnoreCase(u.getHost())', self.java)
        self.assertIn('"www.pontedom.pl".equalsIgnoreCase(u.getHost())', self.java)
        self.assertIn("shouldOverrideUrlLoading", self.java)

    def test_state_restoration_and_back_stack(self):
        self.assertIn("web.restoreState(state)", self.java)
        self.assertIn("web.saveState(out)", self.java)
        self.assertIn("web.canGoBack()", self.java)

    def test_javascript_storage_and_file_restriction(self):
        self.assertIn("s.setJavaScriptEnabled(true)", self.java)
        self.assertIn("s.setDomStorageEnabled(true)", self.java)
        self.assertIn("s.setAllowFileAccess(false)", self.java)
        self.assertIn("s.setJavaScriptCanOpenWindowsAutomatically(false)", self.java)

    def test_sdk_and_package(self):
        self.assertRegex(self.gradle, r"applicationId\s+'pl\.pontedom\.demo'")
        for field in ("compileSdk", "targetSdk", "minSdk"):
            self.assertRegex(self.gradle, rf"{field}\s+\d+")


if __name__ == "__main__":
    unittest.main()
