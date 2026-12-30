"""Prepare a tap update from a signed macos-softwareupdate-cli release."""

import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile

REPO = "gormanity/macos-softwareupdate-cli"
PROJECT = f"github.com/{REPO}"
BASE = f"https://{PROJECT}/releases/download"
FORMULA = Path("Formula/softwareupdate-cli.rb")
VERSION = r"(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)"


def archive(version):
    return f"softwareupdate-cli-{version}-aarch64-apple-darwin.tar.gz"


def url(version):
    return f"{BASE}/v{version}/{archive(version)}"


def candidate(formula, tag):
    current, = re.findall(rf'^  url "{re.escape(BASE)}/v({VERSION})/', formula, re.M)
    if url(current) not in formula or not re.fullmatch(f"v{VERSION}", tag):
        raise ValueError("Unexpected formula URL or release tag")
    new = tag[1:]
    if tuple(map(int, new.split("."))) > tuple(map(int, current.split("."))):
        return new
    return None


def verify(directory, version):
    name = archive(version)
    identity = f"https://{PROJECT}/.github/workflows/release.yml@refs/tags/v{version}"
    report = json.loads(subprocess.check_output([
        "packslip", "verify", "packslip.sigstore.json", "--json",
        "--issuer", "https://token.actions.githubusercontent.com",
        "--identity", identity, "--artifact", name,
    ], cwd=directory))
    digest = hashlib.sha256((directory / name).read_bytes()).hexdigest()
    if (report["project"] != PROJECT or report["version"] != version
            or report["source_repository"]["id"] != "1513291650"
            or name not in report["checked_artifacts"]):
        raise ValueError("Unexpected signed release identity")
    asset, = [a for a in report["artifacts"] if a["name"] == name]
    if (asset["url"], asset["os"], asset["arch"], asset["sha256"]) != (
            url(version), "darwin", "aarch64", digest):
        raise ValueError("Unexpected signed archive metadata")
    return digest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Only check for a newer stable version")
    args = parser.parse_args()
    formula = FORMULA.read_text()
    tag = subprocess.check_output(
        ["gh", "api", f"repos/{REPO}/releases/latest", "--jq", ".tag_name"],
        text=True).strip()
    version = candidate(formula, tag)
    if not version:
        print(f"No update needed for {tag}")
        return

    if args.check:
        print(f"Update available: {tag}")
        if "GITHUB_OUTPUT" in os.environ:
            with open(os.environ["GITHUB_OUTPUT"], "a") as outputs:
                print("available=true", file=outputs)
        return

    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(["gh", "release", "download", tag, "--repo", REPO,
                        "--pattern", archive(version), "--pattern", "packslip.sigstore.json",
                        "--dir", tmp], check=True)
        digest = verify(Path(tmp), version)

    updated, count = re.subn(r'^  url "[^"]+"\n  sha256 "[0-9a-f]{64}"$',
                             f'  url "{url(version)}"\n  sha256 "{digest}"', formula, flags=re.M)
    if count != 1:
        raise ValueError("Expected one formula URL and checksum")
    if "GITHUB_OUTPUT" in os.environ:
        with open(os.environ["GITHUB_OUTPUT"], "a") as outputs:
            print(f"version={version}", file=outputs)
            print("formula=" + base64.b64encode(updated.encode()).decode(), file=outputs)
    else:
        FORMULA.write_text(updated)
    print(f"Verified softwareupdate-cli {version} ({digest})")


if __name__ == "__main__":
    main()
