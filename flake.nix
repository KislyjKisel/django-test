{
  inputs = {
    nixpkgs.url = "https://channels.nixos.org/nixpkgs-unstable/nixexprs.tar.zst";
  };

  outputs = { nixpkgs, ... }:
  let
    system = "x86_64-linux";
    pkgs = nixpkgs.legacyPackages.${system};
  in
  {
    devShells.${system}.default = pkgs.mkShell {
      packages = [
        pkgs.python313
        pkgs.uv
      ];

      shellHook = ''
        if [ ! -d "app/.venv" ]; then
          uv venv app/.venv
        fi
        source app/.venv/bin/activate
      '';
    };
  };
}
