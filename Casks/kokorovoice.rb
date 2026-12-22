cask "kokorovoice" do
  version "1.3.0"
  sha256 "c94c639134fb725c494e9e54f0aea609749e39f7b83b76cd2be7909ebd62bb4f"

  url "https://github.com/vicnaum/kokoro-tts-macos/releases/download/v#{version}/KokoroVoice-#{version}.dmg"
  name "KokoroVoice"
  desc "Local Kokoro text-to-speech voices"
  homepage "https://github.com/vicnaum/kokoro-tts-macos"

  livecheck do
    url :url
    strategy :github_latest
  end

  depends_on arch: :arm64
  depends_on macos: :sequoia

  app "KokoroVoice.app"

  uninstall quit: "com.vicnaum.kokorovoice"

  caveats <<~EOS
    Open KokoroVoice once, then look for the Vicnaum submenu under
    English (United States) in the Accessibility system voice picker.
  EOS
end
