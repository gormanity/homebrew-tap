import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import update_softwareupdate as update


class TapUpdateTests(unittest.TestCase):
    def test_stable_versions(self):
        formula = f'  url "{update.url("0.1.9")}"'
        self.assertEqual(update.candidate(formula, "v0.1.10"), "0.1.10")
        for tag in ("v0.1.9", "v0.1.8"):
            self.assertIsNone(update.candidate(formula, tag))
        for tag in ("v0.2.0-rc.1", "v0.2.0/other", "v0.2"):
            with self.assertRaises(ValueError):
                update.candidate(formula, tag)

    @patch("update_softwareupdate.subprocess.check_output")
    def test_checks_signed_metadata_and_download(self, check):
        name = update.archive("0.1.1")
        asset = dict(name=name, url=update.url("0.1.1"), os="darwin", arch="aarch64",
                     sha256=hashlib.sha256(b"archive").hexdigest())
        report = dict(project=update.PROJECT, version="0.1.1", checked_artifacts=[name],
                      source_repository={"id": "1513291650"}, artifacts=[asset])
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            (directory / name).write_bytes(b"archive")
            check.return_value = json.dumps(report)
            self.assertEqual(update.verify(directory, "0.1.1"), asset["sha256"])
            self.assertIn("https://github.com/gormanity/macos-softwareupdate-cli/"
                          ".github/workflows/release.yml@refs/tags/v0.1.1", check.call_args.args[0])
            for change in (dict(version="0.1.0"), dict(project="other"),
                           dict(source_repository={"id": "1"}), dict(checked_artifacts=[]),
                           dict(artifacts=[dict(asset, arch="x86_64")])):
                check.return_value = json.dumps(dict(report, **change))
                with self.assertRaises(ValueError):
                    update.verify(directory, "0.1.1")
            check.return_value = json.dumps(report)
            (directory / name).write_bytes(b"changed")
            with self.assertRaises(ValueError):
                update.verify(directory, "0.1.1")


if __name__ == "__main__":
    unittest.main()
