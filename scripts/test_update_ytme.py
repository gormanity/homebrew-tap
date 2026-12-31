import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import update_ytme as update


class YtmeTests(unittest.TestCase):
    def test_only_newer_stable_cli_releases(self):
        formula = '  version "0.1.9"'
        releases = [dict(tag_name=tag, draft=False, prerelease=False) for tag in (
            "v3.0.0", "menu-bar-v4.0.0", "cli-v0.1.8", "cli-v0.1.9",
            "cli-v1.0.0-rc.1", "cli-v0.1.10/extra")]
        releases.extend([dict(tag_name="cli-v1.0.0", draft=True, prerelease=False),
                         dict(tag_name="cli-v2.0.0", draft=False, prerelease=True)])
        self.assertIsNone(update.candidate(formula, releases))
        for version in ("0.1.11", "0.1.10"):
            releases.append(dict(tag_name=f"cli-v{version}", draft=False, prerelease=False))
        self.assertEqual(update.candidate(formula, releases), "0.1.11")

    def test_update_checksums_by_target_and_reset_revision(self):
        formula = update.FORMULA.read_text()
        digests = {key: hashlib.sha256(key.encode()).hexdigest() for key in update.TARGETS}
        updated = update.render(formula, "2.0.0", digests)
        self.assertIn('  version "2.0.0"', updated)
        self.assertNotIn("  revision ", updated)
        for target, digest in digests.items():
            self.assertIn(f'{target}"\n      sha256 "{digest}"', updated)
        with self.assertRaises(ValueError):
            update.render(formula.replace("macos-arm64", "other"), "2.0.0", digests)
        with self.assertRaises(ValueError):
            update.render(formula, "2.0.0", {})

    @patch("update_ytme.subprocess.check_output")
    def test_verify_every_signed_archive(self, check):
        version = "1.0.0"
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            assets = []
            for target, (system, arch) in update.TARGETS.items():
                name = update.archive(version, target)
                (directory / name).write_bytes(name.encode())
                assets.append(dict(name=name, os=system, arch=arch,
                                   url=f"{update.BASE}/cli-v{version}/{name}",
                                   sha256=hashlib.sha256(name.encode()).hexdigest()))
            report = dict(project=update.PROJECT, version=version, artifacts=assets,
                          checked_artifacts=[a["name"] for a in assets],
                          source_repository={"id": "1167344963"})
            check.return_value = json.dumps(report)
            self.assertEqual(set(update.verify(directory, version)), set(update.TARGETS))
            args = check.call_args.args[0]
            self.assertEqual(args.count("--artifact"), 4)
            self.assertIn("https://github.com/gormanity/ytm-enhancer/.github/workflows/"
                          "cli-release.yml@refs/tags/cli-v1.0.0", args)
            for change in (dict(project="other"), dict(version="0.9.0"),
                           dict(source_repository={"id": "1"}),
                           dict(checked_artifacts=report["checked_artifacts"][:-1]),
                           dict(artifacts=[dict(assets[0], arch="other"), *assets[1:]])):
                check.return_value = json.dumps(dict(report, **change))
                with self.assertRaises(ValueError):
                    update.verify(directory, version)
            check.return_value = json.dumps(report)
            (directory / assets[-1]["name"]).write_bytes(b"changed")
            with self.assertRaises(ValueError):
                update.verify(directory, version)


if __name__ == "__main__":
    unittest.main()
