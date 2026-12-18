class Swankyborders < Formula
  desc "Highlight focused macOS windows and hide borders during Mission Control"
  homepage "https://github.com/gormanity/SwankyBorders"
  url "https://github.com/gormanity/SwankyBorders/archive/edf6b1b4a4043a8cdb700580c8ac453e3459d16c.tar.gz"
  version "1.9.0.1"
  sha256 "fa6366110e52140e1e4a5af3801c0d5bc7cbe06aa4afc753d87b9992c8a7dff4"
  license "GPL-3.0-only"
  head "https://github.com/gormanity/SwankyBorders.git", branch: "patched"

  livecheck do
    skip "Pinned to a tested commit on the patched branch"
  end

  depends_on macos: :sonoma

  conflicts_with "felixkratz/formulae/borders", because: "both install the borders command and manual"

  def install
    system "make"
    system "codesign", "--force", "-s", "-", "bin/borders"
    bin.install "bin/borders"
    man1.install "docs/borders.1"
  end

  service do
    run [opt_bin/"borders"]
    environment_variables PATH: std_service_path_env, LANG: "en_US.UTF-8"
    keep_alive true
    process_type :interactive
    log_path var/"log/swankyborders.log"
    error_log_path var/"log/swankyborders.err.log"
  end

  test do
    assert_match "SwankyBorders", shell_output("#{bin}/borders --version")
  end
end
