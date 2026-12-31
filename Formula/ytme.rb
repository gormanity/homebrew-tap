class Ytme < Formula
  desc "Control YouTube Music from the terminal through YTM Enhancer"
  homepage "https://github.com/gormanity/ytm-enhancer"
  version "0.1.1"
  license "MIT"
  revision 1

  livecheck do
    url :homepage
    regex(/^cli-v(\d+(?:\.\d+)+)$/i)
  end

  on_macos do
    on_arm do
      url "https://github.com/gormanity/ytm-enhancer/releases/download/cli-v#{version}/YTM-Enhancer-CLI-#{version}-macos-arm64.zip"
      sha256 "7e6eeedfabe0e843e787241be123f20fc18b4e8da9db985eae8df034ab874ed4"
    end
    on_intel do
      url "https://github.com/gormanity/ytm-enhancer/releases/download/cli-v#{version}/YTM-Enhancer-CLI-#{version}-macos-x64.zip"
      sha256 "d259946b9e4ddb553f55f776d0708168d936fc01ff58616ea47fbb9e49536512"
    end
  end

  on_linux do
    on_arm do
      url "https://github.com/gormanity/ytm-enhancer/releases/download/cli-v#{version}/YTM-Enhancer-CLI-#{version}-linux-arm64.tar.gz"
      sha256 "499ddcf1fc1ff1e5e4eb405991b808f334b346918eea5f3f79b65849f1e33d19"
    end
    on_intel do
      url "https://github.com/gormanity/ytm-enhancer/releases/download/cli-v#{version}/YTM-Enhancer-CLI-#{version}-linux-x64.tar.gz"
      sha256 "1fa2296b7acaa8009c5de2c97ec627dfbf262972a454de795cf735877050ada3"
    end
  end

  def install
    # Stage a stable link in the installer's existing rollback transaction.
    inreplace "install.sh" do |s|
      s.gsub! 'install -m 0755 "$PACKAGE_DIR/ytme-native-host"', "ln -s '#{opt_libexec}/ytme-native-host'"
      s.gsub! "Run ytme setup again after upgrading.", "Homebrew upgrades the browser host automatically."
    end
    libexec.install "ytme", "ytme-native-host", "install.sh", "uninstall.sh", "VERSION", "RUNTIME", "LICENSE"
    bin.install_symlink libexec/"ytme"
  end

  def caveats
    <<~EOS
      Run ytme setup once to register the browser host.
      Enable Connected Apps and YTM Enhancer CLI in the YTM Enhancer extension.
    EOS
  end

  test do
    assert_equal "ytme #{version}", shell_output("#{bin}/ytme --version").strip
    ENV["YTME_INSTALL_ROOT"] = testpath/"host"
    ENV["XDG_CONFIG_HOME"] = testpath/"config"
    system bin/"ytme", "setup"
    host = testpath/"host/bin/ytme-native-host"
    assert_equal opt_libexec/"ytme-native-host", host.readlink
    assert_predicate host, :executable?
    system bin/"ytme", "setup"
    assert_equal opt_libexec/"ytme-native-host", host.readlink
    system "bash", testpath/"host/uninstall.sh"
    refute_path_exists testpath/"host"
  end
end
