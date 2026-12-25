# Copyright 2026 Murat Ahmet Genc. Apache-2.0 WITH LLVM-exception.
class Excession < Formula
  desc "Statically checked language with exact money and friendly errors"
  homepage "https://github.com/muratagenc/excession"
  url "https://github.com/muratagenc/excession/archive/refs/tags/v@VERSION@.tar.gz"
  sha256 "@SOURCE_SHA256@"
  license "Apache-2.0 WITH LLVM-exception"

  depends_on "python@3.12"

  def install
    libexec.install "excession", "examples", "LICENSE", "NOTICE", "AUTHORS.md"
    (bin/"exc").write <<~SH
      #!/bin/sh
      PYTHONPATH="#{libexec}${PYTHONPATH:+:$PYTHONPATH}"
      export PYTHONPATH
      exec "#{Formula["python@3.12"].opt_bin}/python3.12" -m excession "$@"
    SH
    (bin/"exc").chmod 0755
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/exc --version")
    system bin/"exc", "hw", "--no-save"
    assert_match "Hello from Excession", shell_output("#{bin}/exc #{libexec}/examples/hello.exc")
  end
end
