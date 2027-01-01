# Changelog

Portuguese version: [CHANGELOG.pt-BR.md](./CHANGELOG.pt-BR.md)

All notable changes to BloodBank are documented here following Keep a Changelog and Conventional Commits.

## [0.2.1-alpha] - 2027-01-01

### Added

- Multi-architecture release workflow (`.github/workflows/release.yml`) targeting `linux-x86_64`, `linux-arm64`, `macos-arm64`, and experimental `windows-x86_64` with official SHA-256-pinned Blood `0.0.24` toolchains.
- CI/CD hardening: SHA-pinned GitHub Actions (`persist-credentials: false`), least-privilege job permissions, concurrency guard, preflight tag/version consistency check, dry-run `workflow_dispatch` mode, per-OS portability verification (`readelf`/`ldd`, `lipo`/`otool`/`codesign`), combined `SHA256SUMS`, and Sigstore provenance attestations (`actions/attest-build-provenance`).
- `shasum -a 256` fallback in `bloodbank install` when `sha256sum` is absent (for stock macOS) and `shasum` added to `is_protected_cmd`.
- Portable `file_sha256` / `file_mode` helpers in `tests/e2e_helpers.sh` so CLI E2E checks run on both Linux and macOS.

### Fixed

- Handled closed stdout pipes (`IoKind.BrokenPipe`) via `std.sys.Stdio.write_out_no_sigpipe`, eliminating `SIGPIPE` exit `141` when piping CLI output to tools like `head`.

## [0.2.0-alpha] - 2026-12-28

### Added

- Verified `bloodbank install` delegating HTTPS fetches and SHA-256 verification to system `curl --proto '=https' --proto-redir '=https' --tlsv1.2` and `sha256sum`, enforcing `security.json` blocklists, sanitized child `PATH`, `0700` atomic staging, and durable `0600` receipts under `BLOODBANK_HOME` (default `~/.blood`).
- Receipt-tracked `bloodbank uninstall` refusing symlinks and foreign files while cleaning owned shims, bin symlink, binary, empty app directory, and receipt.
- Reversible `bloodbank replace` (`--cmd`, `--include-destructive`, `--force`, `--status`) and `bloodbank restore` (`<id>`, `--cmd`, `--all`) using `# bloodbank-shim:` markers under `~/.blood/shims`, with opt-in required for destructive commands and protected-command guards (`bloodbank`, `sh`, `sudo`, `curl`, `sha256sum`).
- Pure core modules (`pkg/core`: `digest`, `security_json`, `validate`, `receipt`, `shims`, `safety_tests`) raising unit test coverage to `10/10` (`blood lint`: `0` findings).
- Pre-alpha future-proofing: `toolchain: "0.0.24"` pin in `workspace.blood`, least-privilege `caps: [.Clock, .Env, .Fs, .Process, .Stdio]` in `apps/bloodbank/package.blood`, `tools/check_blood_boundaries.sh` enforced in CI and `devenv.nix`, modular `tests/run_cli_e2e.sh`, and bilingual `docs/BLOOD_UPGRADE*.md`.
- Catalog/metrics updates bringing BloodBank to 50 apps, 42 incumbents, live GitHub stars & `Blood %` sync, verified `Anomaly` org seal, and `site/card.png` (`1200x630`).

### Changed

- Aligned `--verified` and `org` metadata across `bloodbank list`, `search`, `info`, and `compare` (retaining `--official`).
- Refactored CLI and pure core helpers into focused `<100`-line modules for human readability and review.

### Fixed

- Built the `bloodbank-linux-x86_64` release asset on `ubuntu-24.04` with the SHA-256-pinned official Blood `0.0.24` tarball instead of `nix build`, eliminating the hardcoded `/nix/store/.../ld-linux-x86-64.so.2` interpreter and adding portability (`readelf`/`ldd`) plus CLI E2E smoke tests before creating the draft release.

## [0.1.0-alpha] - 2026-12-27

### Added

- Declarative TOML registry (`registry/`) with 48 verified Blood apps, 34 incumbents, 15 features, and `security.toml` governance ledger.
- Zero-dependency Python stdlib validator and JSON/badge generator (`tools/build_registry.py`).
- Pure Blood core package (`pkg/core`) with manifest types, deterministic search, `transfuse` matcher, and `std.json` schema-1 decoders (`blood test`: 5/5 passing).
- Native Blood CLI (`apps/bloodbank`) implementing `list`, `search`, `info`, `compare`, and `transfuse` (fail-closed `install`).
- Strict-CSP static catalog (`site/`) in Blood dark/light monochrome+crimson+parchment palette with original monospace fonts, custom accessible `role="listbox"` dropdowns, centered Compare modal, styled Inspect drawer, `llms.txt`, and `robots.txt`.
- Reusable `BloodSheetFX` halftone/scribble/spring/idle-zero clock engine (`site/blood-sheet-fx.js`), 9 halftone category icons, MIT upstream app icons (`bloodcast`, `shinku`, `clot`), and `#effects` hardware diagram.
- Pre-launch pack: Cloudflare Pages `site/_headers`, GitHub Pages mirror workflow, release workflow, `flake.nix`, `SPONSORING*.md`, `#support` badge kit, `CONTRIBUTING*.md`, `SECURITY*.md`, `CODE_OF_CONDUCT*.md`, `docs/DEPLOY*.md`, and `docs/marketing/`.

### Changed

- Optimized `bloodbank transfuse` to skip slow WSL2 `/mnt/*` paths by default (`BLOODBANK_SCAN_MNT=1` opt-in), dropping local scan time from `1.55s` to `0.01s`.
