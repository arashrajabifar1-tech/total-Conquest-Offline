import importlib.util, tempfile, unittest, zipfile
from pathlib import Path

SCRIPT=Path(__file__).parents[1]/"tools"/"litelab_audit.py"
spec=importlib.util.spec_from_file_location("litelab_audit",SCRIPT)
mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)

class LiteLabTests(unittest.TestCase):
    def test_categories(self):
        self.assertEqual(mod.category("lib/arm64-v8a/libgame.so"),"native_library")
        self.assertEqual(mod.category("res/values-fa/strings.xml"),"localization")
    def test_audit_is_read_only_and_tests_crc(self):
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)/"sample.zip"
            with zipfile.ZipFile(path,"w",zipfile.ZIP_STORED) as z:
                z.writestr("assets/config.json",'{"title":"game"}'*1000)
                z.writestr("lib/arm64-v8a/libgame.so",b"\0"*4096)
            before=path.read_bytes()
            report=mod.audit(path)
            self.assertTrue(report["archive_readable"])
            self.assertEqual(report["crc_test"],"passed")
            self.assertEqual(report["native_abis"],{"arm64-v8a":1})
            self.assertEqual(path.read_bytes(),before)

if __name__=="__main__": unittest.main()
