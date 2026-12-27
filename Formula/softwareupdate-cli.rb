class SoftwareupdateCli < Formula
  desc "Manage macOS updates with terminal progress and offline replay"
  homepage "https://github.com/gormanity/macos-softwareupdate-cli"
  url "https://github.com/gormanity/macos-softwareupdate-cli/releases/download/v0.1.0/softwareupdate-cli-0.1.0-aarch64-apple-darwin.tar.gz"
  version "0.1.0"
  sha256 "7d6f731e633d8cd23f409b7825bd1fcb7d2d4a050607e040303376eb2243cc6b"

  depends_on arch: :arm64
  depends_on :macos

  def install
    bin.install "softwareupdate-cli"
  end

  test do
    assert_equal "softwareupdate-cli #{version}", shell_output("#{bin}/softwareupdate-cli --version").strip
    (testpath/"sample").write "Downloading: 50%\n"
    assert_equal "Downloading: 50%", shell_output("#{bin}/softwareupdate-cli --replay sample").strip
  end
end
