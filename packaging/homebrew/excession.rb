# Copyright 2026 Murat A. Genc. Apache-2.0.
class excession < Formula
  desc "Statically checked language with exact money and friendly errors"
  homepage "https://github.com/muratagenc/excession"
  url "https://github.com/muratagenc/excession/archive/refs/tags/v@VERSION@.tar.gz"
  sha256 "@SOURCE_SHA256@"
  license "Apache-2.0"

  depends_on "python@3.12"

  def install
    libexec.install "excession", "examples", "LICENSE", "NOTICE", "AUTHORS.md"
    (bin/"excession").write <<~SH
      #!/bin/sh
      PYTHONPATH="#{libexec}${PYTHONPATH:+:$PYTHONPATH}"
      export PYTHONPATH
      exec "#{Formula["python@3.12"].opt_bin}/python3.12" -m excession "$@"
    SH
    (bin/"excession").chmod 0755
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/excession --version")
    system bin/"excession", "hw", "--no-save"
    assert_match "Hello from excession", shell_output("#{bin}/exc run #{libexec}/examples/hello.exc")
  end
end
