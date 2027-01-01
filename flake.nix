{
  description = "BloodBank — open app catalog and CLI for the Blood programming language";

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";
    blood-nix = {
      url = "github:grisetio/blood-nix/57c3a3ced87622d27cf8a864cbf43902edcd36b0";
      inputs.nixpkgs.follows = "nixpkgs";
    };
  };

  outputs = {
    self,
    nixpkgs,
    blood-nix,
  }: let
    forAllSystems = nixpkgs.lib.genAttrs (builtins.attrNames blood-nix.packages);
  in {
    packages = forAllSystems (system: {
      default = blood-nix.lib.${system}.buildBloodPackage {
        pname = "bloodbank";
        version = "0.2.1-alpha";
        src = ./.;
        entry = "bloodbank.main";
        binName = "bloodbank";
        doCheck = true;
        doLint = true;
        meta = {
          description = "Open-source app store and CLI for software written in Blood";
          homepage = "https://bank.bloodpkgs.org/";
          license = nixpkgs.lib.licenses.mit;
          mainProgram = "bloodbank";
        };
      };
    });

    apps = forAllSystems (system: {
      default = {
        type = "app";
        program = "${self.packages.${system}.default}/bin/bloodbank";
      };
    });

    checks = forAllSystems (system: {
      inherit (self.packages.${system}) default;
    });

    devShells = forAllSystems (system: {
      default = blood-nix.lib.${system}.mkDevShell {src = ./.;};
    });
  };
}
