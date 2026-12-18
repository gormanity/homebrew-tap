class Swankyborders < Formula
  desc "Highlight focused macOS windows and hide borders during Mission Control"
  homepage "https://github.com/gormanity/SwankyBorders"
  url "https://github.com/gormanity/SwankyBorders/archive/75cea9a140604df3f1f4f8e299d7ff89f915277b.tar.gz"
  version "1.9.0.2"
  sha256 "31284dbe92518bac46a4a26ef2446a2037c6f143bb233e805901f1e4094163b3"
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
