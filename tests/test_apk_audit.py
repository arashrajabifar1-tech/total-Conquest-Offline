import importlib.util
import tempfile
import unittest
import zipfile
from pathlib import Path

MODULE = Path(__file__).resolve().parents[1] / "tools" / "apk_audit.py"
spec = importlib.util.spec_from_file_location("apk_audit", MODULE)
apk_audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(apk_audit)

class AuditTests(unittest.TestCase):
    def test_reports_archive_contents_and_url_host(self):
        with tempfile.TemporaryDirectory() as td:
            archive = Path(td) / "sample.obb"
            with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED) as z:
                z.writestr("assets/config.txt", "service=https://example.org/api")
                z.writestr("lib/arm64-v8a/libgame.so", b"native")
                z.writestr("classes.dex", b"dex")
            result = apk_audit.inspect(archive)
            self.assertEqual(result["entries"], 3)
            self.assertIn("lib/arm64-v8a/libgame.so", result["native_libraries"])
            self.assertEqual(result["dex_files"], ["classes.dex"])
            self.assertIn("example.org", result["url_hosts_found_in_scanned_content"])
            self.assertEqual(len(result["sha256"]), 64)

    def test_non_zip_is_reported_not_crashed(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "not-an-apk.apk"
            path.write_bytes(b"not a zip")
            result = apk_audit.inspect(path)
            self.assertIn("error", result)

if __name__ == "__main__":
    unittest.main()
