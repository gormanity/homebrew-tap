# Gormanity Homebrew Tap

Homebrew packages for Gormanity apps and selected third-party tools.

## ytme

Control YouTube Music from a macOS or Linux terminal with the
[YTM Enhancer extension](https://gormanity.github.io/ytm-enhancer/#install).

```sh
brew install gormanity/tap/ytme
ytme setup
```

Enable Connected Apps and YTM Enhancer CLI in the extension. Run
`ytme doctor` to check the connection. The browser host follows Homebrew's
stable path after setup. If you used an earlier formula, run `ytme setup`
once after upgrading. A running browser picks up the new host on reconnect.

The **Update ytme** workflow checks for stable `cli-vX.Y.Z` releases hourly at
minute 37 UTC or on manual dispatch. It verifies all four archives against the
Packslip signature from the CLI release workflow, then tests the formula on
Apple silicon before committing the version and checksums to main.

## softwareupdate-cli

[softwareupdate-cli](https://github.com/gormanity/macos-softwareupdate-cli)
wraps Apple Software Update with terminal progress, timed recording and
offline replay on Apple silicon Macs.

```sh
brew install gormanity/tap/softwareupdate-cli
softwareupdate-cli --status
```

The status command reports the running macOS build and cached updates.
Use `softwareupdate-cli --help` for download, install and replay options.

### Release updates

The **Update softwareupdate-cli** workflow checks the latest stable GitHub
release hourly at minute 17 UTC. To check immediately, run it from the
Actions tab on `main`. An unchanged or older version skips testing and publication.

For a newer version, the workflow verifies the signed Packslip manifest against
the upstream repository and tagged release workflow. It updates only the URL
and SHA-256 in the tap's formula and runs Homebrew style, install and replay
tests on Apple silicon. A separate job commits that tested formula to `main`
with the tap's temporary GitHub token. No cross-repository secret is required.

If verification fails or the formula changes during testing, the next run
rechecks the release. Review any signing identity change before updating
`scripts/update_softwareupdate.py`. GitHub can disable scheduled workflows
after 60 days of repository inactivity. Re-enable the workflow in Actions
if needed.

## SwankyBorders

[SwankyBorders](https://github.com/gormanity/SwankyBorders) highlights the
focused window on macOS Sonoma and later. It uses the same `borders` command
and `~/.config/borders/bordersrc` as JankyBorders.

For a fresh install, run:

```sh
brew install gormanity/tap/swankyborders
brew services start swankyborders
```

If switching from JankyBorders, first stop it using your existing launcher
and run `brew unlink borders`. Use only one launcher. If your login configuration
already runs `borders`, keep that launcher and omit `brew services start`.
Both apps share the same control channel.

To return to an existing JankyBorders installation, stop SwankyBorders,
run `brew unlink swankyborders` and `brew link borders`, then restart your
original launcher.

The **Update swankyborders** workflow checks hourly at minute 47 UTC.
The current source pin stays in place until the first signed release. The
workflow verifies both macOS archives against the Packslip manifest signed
by the SwankyBorders release job, tests the candidate on Apple silicon, and
commits only the tested formula. Use `brew upgrade gormanity/tap/swankyborders`
to upgrade. The `--HEAD` option still builds from the `patched` branch.

## KokoroVoice

[KokoroVoice](https://github.com/vicnaum/kokoro-tts-macos) adds local
text-to-speech voices on Apple silicon Macs running macOS Sequoia or later.

```sh
brew install --cask gormanity/tap/kokorovoice
open -a KokoroVoice
```

Open the app once to register the voices. In System Settings → Accessibility
→ Read & Speak → System Voice, look under English (United States) → Vicnaum
for Kokoro Heart and Kokoro Michael. If you use a Kokoro voice as the system default, select
another voice before uninstalling.

```sh
brew upgrade --cask gormanity/tap/kokorovoice
brew uninstall --cask gormanity/tap/kokorovoice
```

### Optional KokoroVoice icon

The upstream app ships with a generic icon. To use this tap’s heart and
waveform artwork, quit KokoroVoice and run:

```sh
brew kokorovoice-icon apply
open -a KokoroVoice
```

The command adds Finder metadata to the installed app. It leaves the original
DMG and the app's Contents directory alone. On macOS 27.3 with KokoroVoice
1.3.0, Gatekeeper accepted the customized copy, but strict code-signature
verification failed until the icon was removed. Skip this step if you require
strict verification.

Run `brew kokorovoice-icon remove` to restore the original icon. Reopen the app
to refresh the Dock. An upgrade can replace the app, so reapply the icon if
needed. Both commands accept the path to KokoroVoice.app as a final argument
for custom install locations. They leave unrelated custom icons alone.

## YTM Menu Bar

Menu bar playback controls for YouTube Music through
[YTM Enhancer](https://github.com/gormanity/ytm-enhancer). Requires macOS Ventura
or later on an Intel or Apple silicon Mac, plus the YTM Enhancer browser
extension.

```sh
brew install --cask gormanity/tap/ytm-menu-bar
brew upgrade --cask gormanity/tap/ytm-menu-bar
brew uninstall --cask gormanity/tap/ytm-menu-bar
```

Homebrew manages updates for this package. The installer includes the browser
native messaging hosts, and uninstall removes their package receipts and files.
Use `brew uninstall --cask --zap gormanity/tap/ytm-menu-bar` to also remove the
app's preferences, caches, and logs.

## Maintenance

The YTM Enhancer release workflow generates `Casks/ytm-menu-bar.rb` from
`apps/menu-bar/release/homebrew/ytm-menu-bar.rb.template` and
`apps/menu-bar/scripts/generate-homebrew-cask.mjs` in the upstream repository.
Make lasting cask changes there too, so the next release preserves them.

With this checkout registered as `gormanity/tap`, run:

```sh
brew style Casks
brew audit --cask --strict --online --tap=gormanity/tap
brew livecheck --cask --tap=gormanity/tap
```

CI runs these checks on pushes, pull requests, and a weekly schedule. The online
audit downloads and inspects the published package without installing it.
