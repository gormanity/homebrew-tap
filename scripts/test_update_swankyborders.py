import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import update_swankyborders as update


class SwankyBordersTests(unittest.TestCase):
    def test_first_stable_release(self):
        formula = '  version "1.9.0.2"'
        releases = [dict(tag_name=tag, draft=False, prerelease=False)
                    for tag in ("v1.9.0", "v1.9.1-rc.1", "v1.9.2/invalid")]
        releases.extend([dict(tag_name="v2.0.0", draft=True, prerelease=False),
                         dict(tag_name="v3.0.0", draft=False, prerelease=True)])
        self.assertIsNone(update.candidate(formula, releases))
        for version in ("1.9.10", "1.9.1"):
            releases.append(dict(tag_name=f"v{version}", draft=False, prerelease=False))
        self.assertEqual(update.candidate(formula, releases), "1.9.10")

    def test_transition_and_next_upgrade(self):
        formula = update.FORMULA.read_text()
        digests = {key: hashlib.sha256(key.encode()).hexdigest() for key in update.TARGETS}
        first = update.render(formula, "1.9.1", digests)
        self.assertEqual(first.count("/v1.9.1/swankyborders-1.9.1-"), 2)
        self.assertIn("service do", first)
        self.assertIn("if build.head?", first)
        self.assertNotIn("/archive/", first)
        next_release = update.render(first, "1.9.2", digests)
        self.assertEqual(next_release, first.replace("1.9.1", "1.9.2"))
        with self.assertRaises(ValueError):
            update.render(first.replace("aarch64", "other"), "1.9.2", digests)
        with self.assertRaises(ValueError):
            update.render('  version "1.9.0.2"', "1.9.1", digests)

    @patch("update_swankyborders.subprocess.check_output")
    def test_verify_every_signed_archive(self, check):
        version = "1.0.0"
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            assets = []
            for target, (system, arch) in update.TARGETS.items():
                name = update.archive(version, target)
                (directory / name).write_bytes(name.encode())
                assets.append(dict(name=name, os=system, arch=arch,
                                   bin=[name.removesuffix(".tar.gz") + "/borders"],
                                   url=f"{update.BASE}/v{version}/{name}",
                                   sha256=hashlib.sha256(name.encode()).hexdigest()))
            report = dict(project=update.PROJECT, version=version, artifacts=assets,
                          checked_artifacts=[a["name"] for a in assets],
                          source_repository={"id": "1501570322"})
            check.return_value = json.dumps(report)
            self.assertEqual(set(update.verify(directory, version)), set(update.TARGETS))
            args = check.call_args.args[0]
            self.assertEqual(args.count("--artifact"), 2)
            self.assertIn("https://github.com/gormanity/SwankyBorders/.github/workflows/"
                          "ci.yml@refs/tags/v1.0.0", args)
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
