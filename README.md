# Gormanity Homebrew Tap

Homebrew packages for Gormanity apps and selected third-party tools.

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

The stable formula pins a tested commit from the `patched` branch. Run
`brew upgrade gormanity/tap/swankyborders` when a new formula version is
published. To update the pin, change the commit URL and SHA-256 together
and increment the final version component for each new build of the same
upstream version.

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
