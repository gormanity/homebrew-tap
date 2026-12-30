class SoftwareupdateCli < Formula
  desc "Manage macOS updates with terminal progress and offline replay"
  homepage "https://github.com/gormanity/macos-softwareupdate-cli"
  url "https://github.com/gormanity/macos-softwareupdate-cli/releases/download/v0.1.1/softwareupdate-cli-0.1.1-aarch64-apple-darwin.tar.gz"
  sha256 "fcf4776bc331603587eb46816725d215e16078628adaddb367e7047702e18304"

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
