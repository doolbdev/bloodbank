# BloodBank Progress

Portuguese version: [PROGRESS.pt-BR.md](./PROGRESS.pt-BR.md)

## Status

Live pre-alpha (2026-12-28). Primary domain `https://bank.bloodpkgs.org/` (Cloudflare Pages `bloodbank-api`, via `infinitytmbots/packages.blood#15`) and GitHub Pages mirror (`https://pedrobrantes.github.io/bloodbank/`) auto-deploy on push and scheduled metrics sync, portable `v0.2.0-alpha` pre-release is published (`PT_INTERP=/lib64/ld-linux-x86-64.so.2`, `GLIBC_2.34`), and the catalog tracks 50 verified apps and 42 incumbents.

## Milestones

- [x] Reverse engineering of `blood-lang.org` design system and strict Blood dark/light monochrome+crimson+parchment palette.
- [x] Reverse engineering of Rustyard (`v0.53.3`) architecture, registry schema, security model, and MCP/REST contracts.
- [x] Workspace initialization and bilingual docs (`workspace.blood`, `AGENTS*.md`, `README*.md`, `PROGRESS*.md`, `HANDOFF.md`).
- [x] Registry schema (`incumbents.toml`, `features.toml`, `security.toml`), 49 verified Blood app manifests (including community PR `#2`, Traylit), and stdlib validator/generator (`tools/build_registry.py`).
- [x] Pure Blood core package (`pkg/core`: `types.blood`, `search.blood`, `transfuse.blood`, `catalog_json.blood`, tests).
- [x] Blood CLI entrypoint (`apps/bloodbank/main.blood`, fail-closed notice on unverified remote installs).
- [x] Static `blood-sheet` web catalog (`site/`: strict CSP, Blood dark/light themes, original monospace font stack, custom listboxes, centered Compare modal, styled Inspect drawer, `llms.txt`).
- [x] Reusable `BloodSheetFX` halftone/scribble/spring engine (`site/blood-sheet-fx.js`), 9 halftone category icons, MIT upstream icons (`bloodcast`, `shinku`, `clot`), and `#effects` hardware stage.
- [x] Install Clang 21.1.8 and Blood `0.0.24` via `devenv` + `blood-nix` (`store #e480e909`), passing `blood check`, `blood lint` (0 findings), `blood test` (5/5), and `blood build`.
- [x] Launch readiness: Cloudflare Pages `_headers`, `robots.txt`, GitHub Issue/PR templates, `SPONSORING*.md`, `#support` badge kit, and CI JS checks (`site/blood-sheet-fx.js` included).
- [x] Optimize `bloodbank transfuse` to skip slow WSL2 `/mnt/*` directories by default (`BLOODBANK_SCAN_MNT=1` opt-in).
- [x] Public GitHub repo (`pedrobrantes/bloodbank`), dual hosting live (`https://bank.bloodpkgs.org/` via `bloodbank-api.pages.dev` + `infinitytmbots/packages.blood#15`, mirror at `https://pedrobrantes.github.io/bloodbank/`), `v0.1.0-alpha` pre-release published, Dependabot PR `#1` and community PR `#2` merged.
- [x] Live GitHub metrics sync (`tools/sync_metrics.py`, `registry/metrics.json`, daily `registry/history/`, `.github/workflows/sync-metrics.yml`), verified orgs registry (`registry/orgs.toml`, `Anomaly` verified seal), `rankings.json`, `history.json`, Blood % by source bytes, platform filters, Product Hunt-style store/app badges (`site/badge/store-*.svg`, `site/badge/apps/*.svg`), and `#rankings` UI band.
- [x] Automated Cloudflare Pages deploys wired via `CLOUDFLARE_API_TOKEN` + `CLOUDFLARE_ACCOUNT_ID` GitHub secrets (verified run `52139637832`).
- [x] Issue `#3` resolved: added `arxhr007/blood-bank` as `blood-bank-tools` (50 apps, 42 incumbents) and rendered `site/card.png` (`1200x630`).
- [x] Wired verified `install`/`uninstall` (`curl --proto '=https' --proto-redir '=https' --tlsv1.2` + `sha256sum`, `security.json` blocklist, sanitized child `PATH`, atomic staging, `0600` receipts), reversible `~/.blood/shims` `replace`/`restore` (with destructive opt-in and protected-command guards), and `--verified`/`org` alignment across modular `<100`-line files in `pkg/core` and `apps/bloodbank` (`blood check`, `blood lint` 0 findings, `blood test` 10/10, `blood build`, and E2E script passed).
- [x] Future-proofed for Blood pre-alpha and community contributors: pinned `toolchain: "0.0.24"` in `workspace.blood`, restricted `apps/bloodbank/package.blood` to least-privilege `caps: [.Clock, .Env, .Fs, .Process, .Stdio]` (`bloodbank_core` `caps: []`), added `tools/check_blood_boundaries.sh` to CI and `devenv.nix`, committed modular `tests/run_cli_e2e.sh`, added bilingual `docs/BLOOD_UPGRADE*.md`, and aligned PR template / `CONTRIBUTING*.md` / `AGENTS*.md`.
- [x] Published portable `v0.2.0-alpha` pre-release (`ubuntu-24.04` + pinned official Blood `0.0.24` tarball, `GLIBC_2.34`, no `/nix/store/`, E2E verified) and fixed `SIGPIPE`/`BrokenPipe` handling via `std.sys.Stdio.write_out_no_sigpipe`.
- [x] Published multi-architecture `v0.2.1-alpha` pre-release (`linux-x86_64`, `linux-arm64`, `macos-arm64`, experimental `windows-x86_64`) with SHA-pinned GitHub Actions, least-privilege permissions, tag/version preflight, `shasum -a 256` fallback, portable E2E helpers, combined `SHA256SUMS`, and Sigstore provenance attestations (`actions/attest-build-provenance`).
- [x] Added automated discovery fallback (`tools/discover_apps.py`, `registry/ignored.toml`, `registry/discovered.json` -> `site/api/v1/discovered.json`, `.github/workflows/discover.yml`, 12h cron): verified `9/9` sources (`anomalyco/blood/apps`, 4 `awesome-blood` lists, 4 GitHub topics), discovering `243` unlisted Blood projects (`8` official, `235` community, `0` errors) without granting unreviewed install authority.
- [x] Promoted 28 high-signal apps (all 8 official `anomalyco` + 20 community `>= 100` stars) to `78` curated apps (`31` verified `Anomaly`, `55/55` metrics synced, `170` generated files, `0` official unlisted remaining in radar); relaxed hardcoded `23 apps listed` assertions in E2E tests and release workflow.
- [x] Added `#radar` (`unreviewed`) band, Top-3 editorial podium in `#rankings`, `?app=<id>` shareable showcase deep-linking (plus README badge links targeting `?app=<id>`), one-click Copy showcase link / launch post, top-3 card accents, and release tag pills (strict CSP, Blood palette, `ALL E2E CHECKS PASSED`).
- [x] Migrated repo to `doolbdev/bloodbank` (mirror at `https://doolbdev.github.io/bloodbank/`), verified `doolbdev` via `/.well-known/bloodbank.txt`, registered `bikinmotion`/`context-dot-dev`/`ogentoai` as pending (`verified = false`), fixed `top_year` rollover, fixed `#effects` `search_apps` label overlap, shipped `bootstrap.json` preload perf optimization (`0.218s`), and added live 12h SVG embed suite (`stars/`, `pill/`, `purity/`, plus `blood-sheet-art` printed-sheet embeds: `specimen/`, `ticket/`, `pulse/`, `vial/`; PRs `#4` and `#5` merged with `wrangler-action` pinned to `v4.1.3` SHA).
- [x] Expanded discovery (`orgs/anomalyco/repos` + description phrase queries, `--max-repos 350`) and promoted 25 more high-signal apps (including `DevModee/BloodVault`, `anomalyco/bleed`, `anomalyco/switchblade`, `anomalyco/deadbolt`, `anomalyco/blood-sound`, `samueljcook/vorma`) to **103 curated apps** (`43` verified `Anomaly`, `60` community), `290` radar projects, `80/80` synced repos, and `1,563` validated outputs; added 5-way monochrome OS toggle and tightened `.bs-stamp` spacing.
- [x] Promoted `awesamarth/bloodify` (461 stars, 78.8% Blood) and `afomera/fullbleed` (129 stars, 70.3% Blood) to **105 curated apps**; upgraded `tools/discover_apps.py` with `topic:blood`, `"in Blood"`/`"with Blood"`, GitHub Code Search (`package.blood`/`workspace.blood`), and `--max-repos 500` (**382 radar projects**, **487 total tracked**, `18/18` sources OK, `82/82` repos synced); added open `site/api/v1/stats.json`, RSS 2.0 `site/feed.xml`, `#pulse` `platforms` and `releases` tabs, refreshed `llms.txt` and `docs/marketing/launch-kit*.md` (`1,597` outputs).
- [x] Enforced `>= 25.0%` Blood / `>= 2` `.blood` files floor in `tools/discover_apps.py` (even when `package.blood`/`workspace.blood` exists), added `sort=updated` recent topic scans (`recent:blood-lang`, `recent:blood`), passed `min_blood_pct` into `api/v1/discovered.json` and `#radar-note`, and refreshed radar (**332 high-signal unlisted repos**, `168` skipped, `20/20` sources OK, `0` errors); cross-checked `@rammcodes` public GitHub December Blood stars (`3` curated, `4` in radar, `0` missing).
- [ ] Add `.github/FUNDING.yml` with real funding profile and submit PR to `awesome-blood`.
- [ ] Contact maintainers of the 50 listed apps about optional `badge.svg` / `/badge/apps/<id>.svg` adoption.
- [ ] Implement local stdio MCP server via `anomalyco/blood` `pkg/mcp` with approval gate and prompt-injection sanitization.

## Open Questions

- Exact GitHub Sponsors / Open Collective handle before adding `.github/FUNDING.yml`.
- When Blood WASM output is stable, replace `site/app.js` search logic with `pkg/core` compiled to WASM.
