class Swankyborders < Formula
  desc "Highlight focused macOS windows and hide borders during Mission Control"
  homepage "https://github.com/gormanity/SwankyBorders"
  license "GPL-3.0-only"
  head "https://github.com/gormanity/SwankyBorders.git", branch: "patched"

  livecheck do
    url :homepage
    regex(/^v(\d+(?:\.\d+)+)$/i)
  end

  depends_on macos: :sonoma

  on_macos do
    on_arm do
      url "https://github.com/gormanity/SwankyBorders/releases/download/v1.9.1/swankyborders-1.9.1-aarch64-apple-darwin.tar.gz"
      sha256 "d0b3e060372ac51d619f3a1d0533645a60fa8d81118e2f14011c3d9fb8a55d92"
    end

    on_intel do
      url "https://github.com/gormanity/SwankyBorders/releases/download/v1.9.1/swankyborders-1.9.1-x86_64-apple-darwin.tar.gz"
      sha256 "50d35768033203738b5fd9357cf9732968b242fe9726f8d1f0733240c21ab9ce"
    end
  end

  conflicts_with "felixkratz/formulae/borders", because: "both install the borders command and manual"

  def install
    if build.head?
      system "make"
      system "codesign", "--force", "-s", "-", "bin/borders"
      bin.install "bin/borders"
      man1.install "docs/borders.1"
    else
      bin.install "borders"
      man1.install "borders.1"
    end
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
    expected = build.head? ? "SwankyBorders" : "SwankyBorders v#{version} "
    assert_match expected, shell_output("#{bin}/borders --version")
    assert_path_exists man1/"borders.1"
  end
end
