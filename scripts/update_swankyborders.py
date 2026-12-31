"""Prepare the SwankyBorders formula from both signed macOS packages."""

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

REPO = "gormanity/SwankyBorders"
PROJECT = f"github.com/{REPO}"
BASE = f"https://github.com/{REPO}/releases/download"
FORMULA = Path("Formula/swankyborders.rb")
BUNDLE = "packslip.sigstore.json"
TEMPLATE = Path("scripts/swankyborders.rb.in")
SOURCE_SHA = "1221e5d517ff1300d6975524e14249abd838cd5f31504ab87386b8f124032800"
TARGETS = {
    "aarch64-apple-darwin.tar.gz": ("darwin", "aarch64"),
    "x86_64-apple-darwin.tar.gz": ("darwin", "x86_64"),
}


def candidate(formula, releases):
    current, = set(re.findall(rf'{re.escape(BASE)}/v({VERSION})/', formula)
                   or re.findall(r'^  version "(1\.9\.0\.2)"$', formula, re.M))
    versions = [r["tag_name"][1:] for r in releases
                if not r["draft"] and not r["prerelease"]
                and re.fullmatch(f"v{VERSION}", r["tag_name"])]
    if not versions:
        return None
    latest = max([current, *versions], key=lambda v: tuple(map(int, v.split("."))))
    return latest if latest != current else None


def archive(version, target):
    return f"swankyborders-{version}-{target}"


def verify(directory, version):
    tag = f"v{version}"
    identity = f"https://github.com/{REPO}/.github/workflows/ci.yml@refs/tags/{tag}"
    names = [archive(version, target) for target in TARGETS]
    args = ["packslip", "verify", BUNDLE, "--json", "--identity", identity,
            "--issuer", "https://token.actions.githubusercontent.com"]
    for name in names:
        args.extend(["--artifact", name])
    report = json.loads(subprocess.check_output(args, cwd=directory))
    if (report["project"] != PROJECT or report["version"] != version
            or report["source_repository"]["id"] != "1501570322"
            or sorted(report["checked_artifacts"]) != sorted(names)):
        raise ValueError("Unexpected signed SwankyBorders release identity or archive set")
    digests = {}
    for target, platform in TARGETS.items():
        name = archive(version, target)
        asset, = [a for a in report["artifacts"] if a["name"] == name]
        if asset["bin"] != [name.removesuffix(".tar.gz") + "/borders"]:
            raise ValueError("Unexpected borders executable path")
        digest = hashlib.sha256((directory / name).read_bytes()).hexdigest()
        if (asset["url"], asset["os"], asset["arch"], asset["sha256"]) != (
                f"{BASE}/{tag}/{name}", *platform, digest):
            raise ValueError(f"Unexpected signed metadata for {name}")
        digests[target] = digest
    return digests


def render(formula, version, digests):
    if set(digests) != set(TARGETS) or not re.fullmatch(VERSION, version):
        raise ValueError("Expected a stable version and both architectures")
    # Only replace the exact original source pin during the first migration.
    if hashlib.sha256(formula.encode()).hexdigest() == SOURCE_SHA:
        arm, intel = (digests[target] for target in TARGETS)
        return (TEMPLATE.read_text().replace("@VERSION@", version)
                .replace("@ARM64@", arm).replace("@X64@", intel))
    current, = set(re.findall(rf'{re.escape(BASE)}/v({VERSION})/', formula))
    updated = re.sub(r"^  revision [0-9]+\n", "", formula, flags=re.M)
    for target in TARGETS:
        url = f"{BASE}/v{current}/{archive(current, target)}"
        new_url = f"{BASE}/v{version}/{archive(version, target)}"
        pattern = rf'^      url "{re.escape(url)}"\n      sha256 "[0-9a-f]{{64}}"$'
        replacement = f'      url "{new_url}"\n      sha256 "{digests[target]}"'
        updated, count = re.subn(pattern, replacement, updated, flags=re.M)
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
        print("No newer stable SwankyBorders release")
        return
    print(f"Found v{version}")
    if args.check:
        if "GITHUB_OUTPUT" in os.environ:
            with open(os.environ["GITHUB_OUTPUT"], "a") as outputs:
                print("available=true", file=outputs)
        return
    with tempfile.TemporaryDirectory() as tmp:
        download = ["gh", "release", "download", f"v{version}", "--repo", REPO,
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
