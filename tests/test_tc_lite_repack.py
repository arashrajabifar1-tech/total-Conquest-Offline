import io
import sys
import unittest
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from tc_lite_repack import filter_tc_data, inner_zip_spans


def one_file_zip(name: str, payload: bytes) -> bytes:
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr(name, payload)
    return out.getvalue()


class TcDataTests(unittest.TestCase):
    def test_concatenated_fragments_are_detected(self):
        data = one_file_zip("keep.bin", b"abc") + one_file_zip("intro.wmv", b"video")
        spans = inner_zip_spans(data)
        self.assertEqual(len(spans), 2)
        self.assertEqual([item[2] for item in spans], ["keep.bin", "intro.wmv"])

    def test_drop_wmv_preserves_other_entries(self):
        a = one_file_zip("keep.bin", b"abc")
        b = one_file_zip("TC_GL_logo_sound_v8_B.wmv", b"wmv")
        c = one_file_zip("TC_GL_logo_sound_v8_B.mp4", b"mp4")
        result, removed, count = filter_tc_data(a + b + c, drop_wmv=True)
        self.assertEqual(count, 3)
        self.assertEqual(removed, ["TC_GL_logo_sound_v8_B.wmv"])
        spans = inner_zip_spans(result)
        self.assertEqual([item[2] for item in spans], ["keep.bin", "TC_GL_logo_sound_v8_B.mp4"])

    def test_container_header_is_preserved(self):
        header = b"AMZ-INDEX-HEADER"
        data = header + one_file_zip("keep.bin", b"abc") + one_file_zip("intro.wmv", b"video")
        result, removed, count = filter_tc_data(data, drop_wmv=True)
        self.assertTrue(result.startswith(header))
        self.assertEqual(count, 2)
        self.assertEqual(removed, ["intro.wmv"])

    def test_default_keeps_everything(self):
        data = one_file_zip("intro.wmv", b"video") + one_file_zip("intro.mp4", b"video")
        result, removed, count = filter_tc_data(data, drop_wmv=False)
        self.assertEqual(result, data)
        self.assertEqual(removed, [])
        self.assertEqual(count, 2)

    def test_split_parts_are_treated_as_one_logical_file(self):
        data = (one_file_zip("keep.bin", b"ok") + one_file_zip("intro.wmv.split_0001", b"part1")
                + one_file_zip("intro.wmv.split_0002", b"part2"))
        result, removed, count = filter_tc_data(data, drop_wmv=True)
        self.assertEqual(count, 3)
        self.assertEqual(removed, ["intro.wmv.split_0001", "intro.wmv.split_0002"])
        self.assertEqual([item[2] for item in inner_zip_spans(result)], ["keep.bin"])


if __name__ == "__main__":
    unittest.main()
