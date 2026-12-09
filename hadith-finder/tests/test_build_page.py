"""اختبار مركّب الصفحة على بيانات اصطناعية (يستعمل خطوط وشعار المستودع، لا بيانات HadeethEnc)."""
import json, os, subprocess, sys, tempfile, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.join(HERE, "..", "tools", "build_page.py")


def manifest(check_url="https://hadeethenc.com/en/check/ar/v1.0.0"):
    f = lambda l: {"file": "hadith-%s.v1.0.0.json" % l, "version": "1.0.0", "updated": "2026-01-01", "count": 1, "source": "https://hadeethenc.com/" + l, "check_url": check_url, "sha256": "0" * 64, "bytes": 2, "source_sha256": "0" * 64}
    return {"schema": 1, "files": {"ar": f("ar"), "tr": f("tr")}}


class T(unittest.TestCase):
    def run_tool(self, man):
        d = tempfile.mkdtemp(); out = tempfile.mkdtemp()
        json.dump(man, open(os.path.join(d, "manifest.json"), "w"))
        for l in ("ar", "tr"):
            json.dump({"meta": {}, "docs": []}, open(os.path.join(d, man["files"][l]["file"]), "w"))
        r = subprocess.run([sys.executable, "-I", TOOL, "--data-dir", d, "--out-dir", out], capture_output=True, text=True)
        return r, out

    def test_builds_page_and_copies_data(self):
        r, out = self.run_tool(manifest())
        self.assertEqual(r.returncode, 0, r.stderr)
        html = open(os.path.join(out, "index.html"), encoding="utf-8").read()
        self.assertNotIn("{{", html)
        for needle in ('id="src-core"', 'id="src-engine"', "makeEngine", "data-state", "data-load-failed"):
            self.assertIn(needle, html)
        self.assertTrue(os.path.exists(os.path.join(out, "manifest.json")))
        self.assertTrue(os.path.exists(os.path.join(out, "hadith-ar.v1.0.0.json")))

    def test_rejects_unexpected_check_url(self):
        r, _ = self.run_tool(manifest("https://evil.example/x"))
        self.assertNotEqual(r.returncode, 0)

    def test_rejects_bad_version(self):
        m = manifest(); m["files"]["ar"]["version"] = "1.0.0<script>"
        r, _ = self.run_tool(m)
        self.assertNotEqual(r.returncode, 0)


if __name__ == "__main__":
    unittest.main()
