"""Update ytme from a stable, signed CLI release in the extension repository."""

import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile

VERSION = r"(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)"

REPO = "gormanity/ytm-enhancer"
PROJECT = f"github.com/{REPO}/cli"
BASE = f"https://github.com/{REPO}/releases/download"
FORMULA = Path("Formula/ytme.rb")
BUNDLE = "packslip.cli.sigstore.json"
TARGETS = {
    "macos-arm64.zip": ("darwin", "aarch64"),
    "macos-x64.zip": ("darwin", "x86_64"),
    "linux-arm64.tar.gz": ("linux", "aarch64"),
    "linux-x64.tar.gz": ("linux", "x86_64"),
}


def candidate(formula, releases):
    current, = re.findall(rf'^  version "({VERSION})"$', formula, re.M)
    versions = [r["tag_name"][5:] for r in releases
                if not r["draft"] and not r["prerelease"]
                and re.fullmatch(f"cli-v{VERSION}", r["tag_name"])]
    if not versions:
        raise ValueError("No stable CLI release found")
    latest = max([current, *versions], key=lambda v: tuple(map(int, v.split("."))))
    return latest if latest != current else None


def archive(version, target):
    return f"YTM-Enhancer-CLI-{version}-{target}"


def verify(directory, version):
    tag = f"cli-v{version}"
    identity = f"https://github.com/{REPO}/.github/workflows/cli-release.yml@refs/tags/{tag}"
    names = [archive(version, target) for target in TARGETS]
    args = ["packslip", "verify", BUNDLE, "--json", "--identity", identity,
            "--issuer", "https://token.actions.githubusercontent.com"]
    for name in names:
        args.extend(["--artifact", name])
    report = json.loads(subprocess.check_output(args, cwd=directory))
    if (report["project"] != PROJECT or report["version"] != version
            or report["source_repository"]["id"] != "1167344963"
            or sorted(report["checked_artifacts"]) != sorted(names)):
        raise ValueError("Unexpected signed CLI release identity or archive set")
    digests = {}
    for target, platform in TARGETS.items():
        name = archive(version, target)
        asset, = [a for a in report["artifacts"] if a["name"] == name]
        digest = hashlib.sha256((directory / name).read_bytes()).hexdigest()
        if (asset["url"], asset["os"], asset["arch"], asset["sha256"]) != (
                f"{BASE}/{tag}/{name}", *platform, digest):
            raise ValueError(f"Unexpected signed metadata for {name}")
        digests[target] = digest
    return digests


def render(formula, version, digests):
    updated, count = re.subn(rf'^  version "{VERSION}"$', f'  version "{version}"',
                             formula, flags=re.M)
    if count != 1 or set(digests) != set(TARGETS):
        raise ValueError("Expected a version and all four checksums")
    # Homebrew revisions apply only to the previous upstream version.
    updated = re.sub(r"^  revision [0-9]+\n", "", updated, flags=re.M)
    for target in TARGETS:
        url = BASE + "/cli-v#{version}/" + archive("#{version}", target)
        pattern = rf'^(      url "{re.escape(url)}"\n      sha256 )"[0-9a-f]{{64}}"$'
        updated, count = re.subn(pattern, rf'\g<1>"{digests[target]}"', updated, flags=re.M)
        if count != 1:
            raise ValueError(f"Missing or duplicate formula URL for {target}")
    return updated


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    formula = FORMULA.read_text()
    pages = json.loads(subprocess.check_output([
        "gh", "api", "--paginate", "--slurp", f"repos/{REPO}/releases?per_page=100",
    ]))
    version = candidate(formula, (r for page in pages for r in page))
    if not version:
        print("ytme is up to date")
        return
    print(f"Found cli-v{version}")
    if args.check:
        if "GITHUB_OUTPUT" in os.environ:
            with open(os.environ["GITHUB_OUTPUT"], "a") as outputs:
                print("available=true", file=outputs)
        return
    with tempfile.TemporaryDirectory() as tmp:
        download = ["gh", "release", "download", f"cli-v{version}", "--repo", REPO,
                    "--dir", tmp, "--pattern", BUNDLE]
        for target in TARGETS:
            download.extend(["--pattern", archive(version, target)])
        subprocess.run(download, check=True)
        updated = render(formula, version, verify(Path(tmp), version))
    if "GITHUB_OUTPUT" in os.environ:
        with open(os.environ["GITHUB_OUTPUT"], "a") as outputs:
            print(f"version={version}", file=outputs)
            print("formula=" + base64.b64encode(updated.encode()).decode(), file=outputs)
    else:
        FORMULA.write_text(updated)


if __name__ == "__main__":
    main()
