import os
import plistlib
import tempfile
import unittest
from unittest.mock import patch

import downloader


class FakeResponse:
    def __init__(self, text):
        self.text = text

    def raise_for_status(self):
        pass


class DownloaderTests(unittest.TestCase):
    def test_decode_description_decodes_url_safe_base64(self):
        self.assertEqual(downloader.decode_description("SGVsbG8"), "Hello")

    def test_decode_description_returns_original_on_invalid_data(self):
        self.assertEqual(downloader.decode_description("not base64!"), "not base64!")

    def test_download_level_writes_gmd_file(self):
        response = FakeResponse(
            "1:1:2:Test Level:3:SGVsbG8=:4:H4sIAAAAA"
        )

        with tempfile.TemporaryDirectory() as directory:
            with patch("downloader.requests.post", return_value=response):
                old_cwd = os.getcwd()
                os.chdir(directory)
                try:
                    result = downloader.download_level("128")
                finally:
                    os.chdir(old_cwd)

            self.assertTrue(result)
            path = os.path.join(directory, "Test Level_128.gmd")
            with open(path, "rb") as file:
                gmd = plistlib.load(file)

        self.assertEqual(gmd["k2"], "Test Level")
        self.assertEqual(gmd["k3"], "Hello")
        self.assertEqual(gmd["k4"], "H4sIAAAAA")

    def test_download_level_rejects_missing_level_data(self):
        response = FakeResponse("-1")
        with patch("downloader.requests.post", return_value=response):
            self.assertFalse(downloader.download_level("999"))

    def test_main_rejects_non_numeric_level_id(self):
        self.assertEqual(downloader.main(["abc"]), 1)

    def test_main_accepts_numeric_level_id(self):
        with patch("downloader.download_level", return_value=True):
            self.assertEqual(downloader.main(["128"]), 0)


if __name__ == "__main__":
    unittest.main()
