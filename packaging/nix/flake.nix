# Copyright 2026 Murat Ahmet Genc. Apache-2.0 WITH LLVM-exception.
{
  description = "Excession @VERSION@ by Murat Ahmet Genc";
  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";
  outputs = { self, nixpkgs }:
    let
      systems = [ "x86_64-linux" "aarch64-linux" "x86_64-darwin" "aarch64-darwin" ];
      forAll = nixpkgs.lib.genAttrs systems;
    in {
      packages = forAll (system:
        let pkgs = import nixpkgs { inherit system; }; in {
          default = pkgs.python3Packages.buildPythonApplication {
            pname = "excession";
            version = "@VERSION@";
            src = ./.;
            pyproject = true;
            build-system = [ pkgs.python3Packages.setuptools ];
            doCheck = true;
            checkPhase = "python -m unittest discover -s tests -t .";
            postInstall = ''
              $out/bin/exc --version
              $out/bin/exc hw --no-save
            '';
            meta = with pkgs.lib; {
              description = "Statically checked language with exact money and friendly errors";
              homepage = "https://github.com/muratagenc/excession";
              license = licenses.asl20;
              maintainers = [];
              platforms = platforms.unix;
            };
          };
        });
      apps = forAll (system: {
        default = { type = "app"; program = "${self.packages.${system}.default}/bin/exc"; };
      });
    };
}
