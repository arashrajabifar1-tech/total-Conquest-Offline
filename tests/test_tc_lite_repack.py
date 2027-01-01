import io
import sys
import unittest
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from tc_lite_repack import filter_tc_data, inner_zip_spans, logical_name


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

    def test_drop_selected_resource(self):
        data = one_file_zip("keep.bin", b"abc") + one_file_zip("sounds_0.zip", b"audio-pack")
        result, removed, count = filter_tc_data(data, {"sounds_0.zip"})
        self.assertEqual(count, 2)
        self.assertEqual(removed, ["sounds_0.zip"])
        self.assertEqual([item[2] for item in inner_zip_spans(result)], ["keep.bin"])

    def test_split_parts_match_logical_resource_name(self):
        data = (
            one_file_zip("keep.bin", b"ok")
            + one_file_zip("wqyzenhei.zip.split_0001", b"part1")
            + one_file_zip("wqyzenhei.zip.split_0002", b"part2")
        )
        result, removed, count = filter_tc_data(data, {"wqyzenhei.zip"})
        self.assertEqual(count, 3)
        self.assertEqual(
            removed,
            ["wqyzenhei.zip.split_0001", "wqyzenhei.zip.split_0002"],
        )
        self.assertEqual([item[2] for item in inner_zip_spans(result)], ["keep.bin"])
        self.assertEqual(logical_name("keep.bin"), "keep.bin")

    def test_container_header_and_gap_are_preserved(self):
        header = b"AMZ-INDEX-HEADER"
        gap = b"AMZ-GAP"
        first = one_file_zip("keep.bin", b"abc")
        second = one_file_zip("drop.bin", b"video")
        data = header + first + gap + second
        result, removed, count = filter_tc_data(data, {"drop.bin"})
        self.assertTrue(result.startswith(header))
        self.assertIn(gap, result)
        self.assertEqual(count, 2)
        self.assertEqual(removed, ["drop.bin"])

    def test_default_keeps_everything(self):
        data = one_file_zip("intro.wmv", b"video") + one_file_zip("intro.mp4", b"video")
        result, removed, count = filter_tc_data(data)
        self.assertEqual(result, data)
        self.assertEqual(removed, [])
        self.assertEqual(count, 2)

    def test_split_parts_are_treated_as_one_logical_file(self):
        data = (
            one_file_zip("keep.bin", b"ok")
            + one_file_zip("intro.wmv.split_0001", b"part1")
            + one_file_zip("intro.wmv.split_0002", b"part2")
        )
        result, removed, count = filter_tc_data(data, {"intro.wmv"})
        self.assertEqual(count, 3)
        self.assertEqual(
            removed,
            ["intro.wmv.split_0001", "intro.wmv.split_0002"],
        )
        self.assertEqual([item[2] for item in inner_zip_spans(result)], ["keep.bin"])


if __name__ == "__main__":
    unittest.main()
