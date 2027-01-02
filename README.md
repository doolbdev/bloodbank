<p align="center">
  <a href="https://bank.bloodpkgs.org/">
    <img src="./site/bloodbank-lockup.svg" alt="BLOOD [BANK]" width="460">
  </a>
</p>

<p align="center">
  Open app catalog, auto-discovery radar, live README embeds, and native Blood CLI for software written in <a href="https://github.com/anomalyco/blood">Blood</a>.
</p>

<p align="center">
  <a href="https://github.com/doolbdev/bloodbank/actions/workflows/ci.yml"><img src="https://github.com/doolbdev/bloodbank/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <a href="https://github.com/doolbdev/bloodbank/actions/workflows/pages.yml"><img src="https://github.com/doolbdev/bloodbank/actions/workflows/pages.yml/badge.svg" alt="GitHub Pages"></a>
  <a href="https://github.com/doolbdev/bloodbank/releases"><img src="https://img.shields.io/github/v/release/doolbdev/bloodbank?include_prereleases&style=flat&labelColor=0A0A0A&color=DC1F3A" alt="Release"></a>
  <a href="https://bank.bloodpkgs.org/"><img src="https://img.shields.io/endpoint?url=https%3A%2F%2Fbank.bloodpkgs.org%2Fbadge%2Fapps.json&style=flat&labelColor=0A0A0A&color=DC1F3A" alt="Curated Blood Apps"></a>
  <a href="https://bank.bloodpkgs.org/feed.xml"><img src="https://img.shields.io/badge/RSS-feed.xml-D1BC8C?style=flat&labelColor=0A0A0A" alt="RSS Feed"></a>
  <a href="https://github.com/anomalyco/blood"><img src="https://img.shields.io/badge/Blood-v0.0.24_pre--alpha-D1BC8C?style=flat&labelColor=0A0A0A" alt="Blood v0.0.24"></a>
  <a href="./LICENSE"><img src="https://img.shields.io/badge/license-MIT-F2F2F2?style=flat&labelColor=0A0A0A" alt="MIT License"></a>
</p>

<p align="center">
  <a href="https://bank.bloodpkgs.org/">Live (bank.bloodpkgs.org)</a> ·
  <a href="https://doolbdev.github.io/bloodbank/">Mirror (GitHub Pages)</a> ·
  <a href="https://bank.bloodpkgs.org/api/v1/stats.json">stats.json</a> ·
  <a href="https://bank.bloodpkgs.org/feed.xml">feed.xml</a> ·
  <a href="https://bank.bloodpkgs.org/llms.txt">llms.txt</a> ·
  <a href="./README.pt-BR.md">Portugues (BR)</a>
</p>

<p align="center">
  <a href="https://bank.bloodpkgs.org/">
    <picture>
      <source media="(prefers-color-scheme: light)" srcset="./site/badge/store-light.svg">
      <img src="./site/badge/store-dark.svg" alt="Discover on BloodBank" width="260">
    </picture>
  </a>
</p>

> Early pre-alpha. Blood itself is pre-alpha (`v0.0.24` toolchain pin) and its authors warn that Blood's crypto (`std.crypto`, BLAKE3 in `std.hash`, `pkg/bls`, `pkg/jwt`, `pkg/kzg`, `pkg/merkle`, `pkg/secp256k1`) and TLS (`pkg/tls`, `pkg/tls/io`, `pkg/http/tls`) are unaudited and not for production. BloodBank delegates remote HTTPS downloads and SHA-256 verification to system `curl --proto '=https' --tlsv1.2` and `sha256sum`/`shasum`.

## Catalog Snapshot & Telemetry

All charts below are regenerated automatically from `registry/apps/*.toml`, `registry/metrics.json`, and `registry/discovered.json` on every sync.

<p align="center">
  <img src="./site/catalog-chart.svg" alt="BloodBank catalog breakdown across 9 categories" width="760">
</p>

<p align="center">
  <img src="./site/stars-chart.svg" alt="Top standalone Blood repositories by GitHub stars" width="760">
</p>

<p align="center">
  <img src="./site/purity-chart.svg" alt="Blood source byte purity distribution across curated apps" width="760">
</p>

## Live README Embeds (Dark & Light, Claim-Free)

Every curated app gets 8 auto-updating dark/light SVG embeds refreshed every 12h with zero login or claim gate (`apps/`, `specimen/`, `ticket/`, `pulse/`, `vial/`, `stars/`, `pill/`, `purity/`). Click any app on [bank.bloodpkgs.org](https://bank.bloodpkgs.org/) to copy its Markdown or HTML snippet.

<p align="center">
  <a href="https://bank.bloodpkgs.org/?app=blooddesk">
    <picture>
      <source media="(prefers-color-scheme: light)" srcset="./site/badge/specimen/blooddesk-light.svg">
      <img src="./site/badge/specimen/blooddesk.svg" alt="blooddesk specimen embed" width="410">
    </picture>
  </a>
  <a href="https://bank.bloodpkgs.org/?app=bloodify">
    <picture>
      <source media="(prefers-color-scheme: light)" srcset="./site/badge/specimen/bloodify-light.svg">
      <img src="./site/badge/specimen/bloodify.svg" alt="Bloodify specimen embed" width="410">
    </picture>
  </a>
</p>

<p align="center">
  <a href="https://bank.bloodpkgs.org/?app=fullbleed">
    <picture>
      <source media="(prefers-color-scheme: light)" srcset="./site/badge/pulse/fullbleed-light.svg">
      <img src="./site/badge/pulse/fullbleed.svg" alt="FullBleed CRT star pulse embed" width="410">
    </picture>
  </a>
  <a href="https://bank.bloodpkgs.org/?app=blood-phone">
    <picture>
      <source media="(prefers-color-scheme: light)" srcset="./site/badge/pulse/blood-phone-light.svg">
      <img src="./site/badge/pulse/blood-phone.svg" alt="blood-phone CRT star pulse embed" width="410">
    </picture>
  </a>
</p>

<p align="center">
  <a href="https://bank.bloodpkgs.org/?app=blooddesk">
    <picture>
      <source media="(prefers-color-scheme: light)" srcset="./site/badge/ticket/blooddesk-light.svg">
      <img src="./site/badge/ticket/blooddesk.svg" alt="blooddesk ticket embed" width="320">
    </picture>
  </a>
  <a href="https://bank.bloodpkgs.org/?app=bloodify">
    <picture>
      <source media="(prefers-color-scheme: light)" srcset="./site/badge/vial/bloodify-light.svg">
      <img src="./site/badge/vial/bloodify.svg" alt="Bloodify purity vial embed" width="260">
    </picture>
  </a>
</p>

<p align="center">
  <a href="https://bank.bloodpkgs.org/?app=fullbleed">
    <picture>
      <source media="(prefers-color-scheme: light)" srcset="./site/badge/apps/fullbleed-light.svg">
      <img src="./site/badge/apps/fullbleed.svg" alt="FullBleed rank badge" width="300">
    </picture>
  </a>
  <a href="https://bank.bloodpkgs.org/?app=blood-phone">
    <picture>
      <source media="(prefers-color-scheme: light)" srcset="./site/badge/purity/blood-phone-light.svg">
      <img src="./site/badge/purity/blood-phone.svg" alt="blood-phone Blood purity pill" height="22">
    </picture>
  </a>
  <a href="https://bank.bloodpkgs.org/?app=blooddesk">
    <picture>
      <source media="(prefers-color-scheme: light)" srcset="./site/badge/pill/blooddesk-light.svg">
      <img src="./site/badge/pill/blooddesk.svg" alt="blooddesk compact pill" height="22">
    </picture>
  </a>
</p>

## Highlights

- Discover Blood-native replacements for familiar Unix, Rust, and Go tools (`bgrep` for `grep`/`ripgrep`, `bfd` for `fd`/`find`, `bjq` for `jq`, `hemodiff` for `difftastic`, `leech` for disk exploration, and more).
- Tracks **111 curated apps** (`43` verified `Anomaly`, `68` community standalone) mapped against **42 incumbents** and **15 features**, plus an automated **329-repo Radar** refreshed every 12h with a strict `>= 25%` Blood source-byte floor (`unreviewed` until promoted).
- Tactile Blood dark/light editorial web UI with halftone/scribble hardware diagrams (`BloodSheetFX`), opt-in procedural Web Audio (`sfx: off` by default), spring rocker switch, rotary preset dial, analog replacement gauge, and drawer specimen vial.
- Open machine-readable surface: zero accounts, zero cookies, zero tracking, strict CSP (`default-src 'none'`), static schema-1 JSON APIs (`/api/v1/bootstrap.json`, `stats.json`, `apps.json`, `discovered.json`, `rankings.json`, `history.json`), RSS 2.0 (`/feed.xml`), and `/llms.txt`.
- Free for open-source listings. See [SPONSORING.md](./SPONSORING.md) for the transparent sustainability model.

## Live Hosting

- Primary (Cloudflare Pages `bloodbank-api`, full HTTP security headers via `site/_headers`): `https://bank.bloodpkgs.org/` (`https://bloodbank-api.pages.dev/`)
- Mirror (GitHub Pages, relative paths + `<meta>` CSP): `https://doolbdev.github.io/bloodbank/`
- Deployment runbook: [docs/DEPLOY.md](./docs/DEPLOY.md)

## Repository Layout

```text
bloodbank/
  workspace.blood          Blood workspace (pkg/core, apps/bloodbank)
  flake.nix                Hermetic Nix package and devShell via blood-nix
  wrangler.jsonc           Cloudflare Pages config (bloodbank-api -> site/)
  devenv.nix               Local devenv shell (blood 0.0.24, clang 21.1.8, prek hooks)
  pkg/core/                Pure Blood library (caps: []): types, search, transfuse, JSON parser
  apps/bloodbank/          Blood CLI (list, search, info, compare, transfuse, install, replace)
  registry/                Declarative TOML manifests, metrics history, and unreviewed radar
  tools/                   Zero-dep Python validators, metrics sync, discovery, and SVG embed renderers
  site/                    Strict-CSP static catalog, tactile BloodSheetFX modules, SVGs, API, RSS
  docs/                    Deployment runbook, upgrade guide, lessons learned, and launch kit
  .github/                 SHA-pinned CI, GitHub Pages, Release, Metrics, Discover, Dependabot
```

## Quick Validation (Without Blood Installed)

```sh
python3 tools/build_registry.py --write
python3 tools/build_registry.py --check
node --check site/theme.js && node --check site/blood-sheet-fx.js && node --check site/blood-sfx.js && node --check site/blood-rocker.js && node --check site/blood-transfuse-rig.js && node --check site/blood-vial.js && node --check site/app.js
python3 -m http.server -d site 8080 --bind 127.0.0.1
```

## Blood Toolchain Commands (`devenv` / Nix)

```sh
blood check --all-errors
blood lint
blood test
blood build bloodbank.main -o build/bloodbank
./build/bloodbank transfuse
```

## Community & Governance

- Contributing: [CONTRIBUTING.md](./CONTRIBUTING.md)
- Security & pre-alpha boundaries: [SECURITY.md](./SECURITY.md)
- Code of conduct: [CODE_OF_CONDUCT.md](./CODE_OF_CONDUCT.md)
- Changelog: [CHANGELOG.md](./CHANGELOG.md)
- Sponsoring: [SPONSORING.md](./SPONSORING.md)
- Launch kit: [docs/marketing/launch-kit.md](./docs/marketing/launch-kit.md)
- Lessons learned & checklist: [docs/LESSONS_LEARNED.md](./docs/LESSONS_LEARNED.md)

## License

MIT. See [LICENSE](./LICENSE). Third-party icons under `site/icons/` are documented in [site/icons/ATTRIBUTION.md](./site/icons/ATTRIBUTION.md). BloodBank is maintained by [doolb](https://github.com/doolbdev) as an independent community project and is not affiliated with Anomaly.
