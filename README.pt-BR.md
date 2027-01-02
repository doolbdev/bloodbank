<p align="center">
  <a href="https://bank.bloodpkgs.org/">
    <img src="./site/bloodbank-lockup.svg" alt="BLOOD [BANK]" width="460">
  </a>
</p>

<p align="center">
  Catalogo aberto de apps, radar automatico, embeds dinamicos para README e CLI nativo em Blood para software escrito em <a href="https://github.com/anomalyco/blood">Blood</a>.
</p>

<p align="center">
  <a href="https://github.com/doolbdev/bloodbank/actions/workflows/ci.yml"><img src="https://github.com/doolbdev/bloodbank/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <a href="https://github.com/doolbdev/bloodbank/actions/workflows/pages.yml"><img src="https://github.com/doolbdev/bloodbank/actions/workflows/pages.yml/badge.svg" alt="GitHub Pages"></a>
  <a href="https://github.com/doolbdev/bloodbank/releases"><img src="https://img.shields.io/github/v/release/doolbdev/bloodbank?include_prereleases&style=flat&labelColor=0A0A0A&color=DC1F3A" alt="Release"></a>
  <a href="https://bank.bloodpkgs.org/"><img src="https://img.shields.io/endpoint?url=https%3A%2F%2Fbank.bloodpkgs.org%2Fbadge%2Fapps.json&style=flat&labelColor=0A0A0A&color=DC1F3A" alt="Apps Blood Curados"></a>
  <a href="https://bank.bloodpkgs.org/feed.xml"><img src="https://img.shields.io/badge/RSS-feed.xml-D1BC8C?style=flat&labelColor=0A0A0A" alt="Feed RSS"></a>
  <a href="https://github.com/anomalyco/blood"><img src="https://img.shields.io/badge/Blood-v0.0.24_pre--alpha-D1BC8C?style=flat&labelColor=0A0A0A" alt="Blood v0.0.24"></a>
  <a href="./LICENSE"><img src="https://img.shields.io/badge/license-MIT-F2F2F2?style=flat&labelColor=0A0A0A" alt="Licenca MIT"></a>
</p>

<p align="center">
  <a href="https://bank.bloodpkgs.org/">Live (bank.bloodpkgs.org)</a> ·
  <a href="https://doolbdev.github.io/bloodbank/">Espelho (GitHub Pages)</a> ·
  <a href="https://bank.bloodpkgs.org/api/v1/stats.json">stats.json</a> ·
  <a href="https://bank.bloodpkgs.org/feed.xml">feed.xml</a> ·
  <a href="https://bank.bloodpkgs.org/llms.txt">llms.txt</a> ·
  <a href="./README.md">English</a>
</p>

<p align="center">
  <a href="https://bank.bloodpkgs.org/">
    <picture>
      <source media="(prefers-color-scheme: light)" srcset="./site/badge/store-light.svg">
      <img src="./site/badge/store-dark.svg" alt="Discover on BloodBank" width="260">
    </picture>
  </a>
</p>

> Pre-alpha inicial. O proprio Blood esta em pre-alpha (pin na toolchain `v0.0.24`) e seus autores avisam que a criptografia (`std.crypto`, BLAKE3 em `std.hash`, `pkg/bls`, `pkg/jwt`, `pkg/kzg`, `pkg/merkle`, `pkg/secp256k1`) e o TLS (`pkg/tls`, `pkg/tls/io`, `pkg/http/tls`) nao sao auditados e nao devem ser usados em producao. O BloodBank delega downloads HTTPS e verificacao SHA-256 para `curl --proto '=https' --tlsv1.2` e `sha256sum`/`shasum` do sistema.

## Snapshot e Telemetria do Catalogo

Todos os graficos abaixo sao regenerados automaticamente a partir de `registry/apps/*.toml`, `registry/metrics.json` e `registry/discovered.json` a cada sincronizacao.

<p align="center">
  <img src="./site/catalog-chart.svg" alt="Distribuicao do catalogo BloodBank em 9 categorias" width="760">
</p>

<p align="center">
  <img src="./site/stars-chart.svg" alt="Top repositorios standalone em Blood por estrelas no GitHub" width="760">
</p>

<p align="center">
  <img src="./site/purity-chart.svg" alt="Distribuicao de pureza de codigo Blood nos apps curados" width="760">
</p>

## Embeds Vivos para README (Dark & Light, Sem Cadastro)

Cada app curado ganha 8 embeds SVG dark/light atualizados automaticamente a cada 12h, sem login nem claim (`apps/`, `specimen/`, `ticket/`, `pulse/`, `vial/`, `stars/`, `pill/`, `purity/`). Clique em qualquer app em [bank.bloodpkgs.org](https://bank.bloodpkgs.org/) para copiar o Markdown ou HTML.

<p align="center">
  <a href="https://bank.bloodpkgs.org/?app=blooddesk">
    <picture>
      <source media="(prefers-color-scheme: light)" srcset="./site/badge/specimen/blooddesk-light.svg">
      <img src="./site/badge/specimen/blooddesk.svg" alt="Embed specimen blooddesk" width="410">
    </picture>
  </a>
  <a href="https://bank.bloodpkgs.org/?app=bloodify">
    <picture>
      <source media="(prefers-color-scheme: light)" srcset="./site/badge/specimen/bloodify-light.svg">
      <img src="./site/badge/specimen/bloodify.svg" alt="Embed specimen Bloodify" width="410">
    </picture>
  </a>
</p>

<p align="center">
  <a href="https://bank.bloodpkgs.org/?app=fullbleed">
    <picture>
      <source media="(prefers-color-scheme: light)" srcset="./site/badge/pulse/fullbleed-light.svg">
      <img src="./site/badge/pulse/fullbleed.svg" alt="Embed CRT pulse FullBleed" width="410">
    </picture>
  </a>
  <a href="https://bank.bloodpkgs.org/?app=blood-phone">
    <picture>
      <source media="(prefers-color-scheme: light)" srcset="./site/badge/pulse/blood-phone-light.svg">
      <img src="./site/badge/pulse/blood-phone.svg" alt="Embed CRT pulse blood-phone" width="410">
    </picture>
  </a>
</p>

<p align="center">
  <a href="https://bank.bloodpkgs.org/?app=blooddesk">
    <picture>
      <source media="(prefers-color-scheme: light)" srcset="./site/badge/ticket/blooddesk-light.svg">
      <img src="./site/badge/ticket/blooddesk.svg" alt="Embed ticket blooddesk" width="320">
    </picture>
  </a>
  <a href="https://bank.bloodpkgs.org/?app=bloodify">
    <picture>
      <source media="(prefers-color-scheme: light)" srcset="./site/badge/vial/bloodify-light.svg">
      <img src="./site/badge/vial/bloodify.svg" alt="Embed vial pureza Bloodify" width="260">
    </picture>
  </a>
</p>

<p align="center">
  <a href="https://bank.bloodpkgs.org/?app=fullbleed">
    <picture>
      <source media="(prefers-color-scheme: light)" srcset="./site/badge/apps/fullbleed-light.svg">
      <img src="./site/badge/apps/fullbleed.svg" alt="Badge de ranking FullBleed" width="300">
    </picture>
  </a>
  <a href="https://bank.bloodpkgs.org/?app=blood-phone">
    <picture>
      <source media="(prefers-color-scheme: light)" srcset="./site/badge/purity/blood-phone-light.svg">
      <img src="./site/badge/purity/blood-phone.svg" alt="Pill de pureza blood-phone" height="22">
    </picture>
  </a>
  <a href="https://bank.bloodpkgs.org/?app=blooddesk">
    <picture>
      <source media="(prefers-color-scheme: light)" srcset="./site/badge/pill/blooddesk-light.svg">
      <img src="./site/badge/pill/blooddesk.svg" alt="Pill compacto blooddesk" height="22">
    </picture>
  </a>
</p>

## Destaques

- Descubra substitutos escritos em Blood para ferramentas conhecidas de Unix, Rust e Go (`bgrep` para `grep`/`ripgrep`, `bfd` para `fd`/`find`, `bjq` para `jq`, `hemodiff` para `difftastic`, `leech` para analise de disco e mais).
- Acompanha **111 apps curados** (`43` da org verificada `Anomaly`, `68` comunitarios standalone) mapeados contra **42 ferramentas comparadas** e **15 features**, mais um **Radar automatico com 329 repos** atualizado a cada 12h com corte minimo de `>= 25%` de codigo Blood (`unreviewed` ate curadoria).
- Interface web tatil Blood dark/light com diagramas halftone/scribble (`BloodSheetFX`), audio procedural opt-in (`sfx: off` por padrao), rocker switch com mola, dial rotativo de presets, manometro analogico e frasco de pureza no drawer.
- Superficie aberta para maquinas: zero contas, zero cookies, zero rastreamento, CSP estrita (`default-src 'none'`), APIs JSON estaticas schema 1 (`/api/v1/bootstrap.json`, `stats.json`, `apps.json`, `discovered.json`, `rankings.json`, `history.json`), RSS 2.0 (`/feed.xml`) e `/llms.txt`.
- Listagens open source sempre gratuitas. Veja [SPONSORING.pt-BR.md](./SPONSORING.pt-BR.md) para o modelo transparente de sustentabilidade.

## Publicacao Ativa

- Principal (Cloudflare Pages `bloodbank-api`, headers HTTP completos via `site/_headers`): `https://bank.bloodpkgs.org/` (`https://bloodbank-api.pages.dev/`)
- Espelho (GitHub Pages, caminhos relativos + CSP em `<meta>`): `https://doolbdev.github.io/bloodbank/`
- Guia de deploy: [docs/DEPLOY.pt-BR.md](./docs/DEPLOY.pt-BR.md)

## Estrutura do Repositorio

```text
bloodbank/
  workspace.blood          Workspace Blood (pkg/core, apps/bloodbank)
  flake.nix                Pacote Nix hermetico e devShell via blood-nix
  wrangler.jsonc           Config Cloudflare Pages (bloodbank-api -> site/)
  devenv.nix               Shell devenv local (blood 0.0.24, clang 21.1.8, hooks prek)
  pkg/core/                Biblioteca Blood pura (caps: []): tipos, busca, transfuse, JSON
  apps/bloodbank/          CLI Blood (list, search, info, compare, transfuse, install, replace)
  registry/                Manifests TOML declarativos, historico de metricas e radar
  tools/                   Validadores stdlib Python, sync, descoberta e geradores de embeds SVG
  site/                    Catalogo estatico CSP estrita, modulos tateis BloodSheetFX, SVGs, API, RSS
  docs/                    Runbook de deploy, guia de upgrade, licoes aprendidas e launch kit
  .github/                 CI com SHAs fixados, GitHub Pages, Release, Metrics, Discover, Dependabot
```

## Validacao Rapida (Sem Blood Instalado)

```sh
python3 tools/build_registry.py --write
python3 tools/build_registry.py --check
node --check site/theme.js && node --check site/blood-sheet-fx.js && node --check site/blood-sfx.js && node --check site/blood-rocker.js && node --check site/blood-transfuse-rig.js && node --check site/blood-vial.js && node --check site/app.js
python3 -m http.server -d site 8080 --bind 127.0.0.1
```

## Comandos da Toolchain Blood (`devenv` / Nix)

```sh
blood check --all-errors
blood lint
blood test
blood build bloodbank.main -o build/bloodbank
./build/bloodbank transfuse
```

## Comunidade e Governanca

- Contribuicao: [CONTRIBUTING.pt-BR.md](./CONTRIBUTING.pt-BR.md)
- Seguranca e limites pre-alpha: [SECURITY.pt-BR.md](./SECURITY.pt-BR.md)
- Codigo de conduta: [CODE_OF_CONDUCT.pt-BR.md](./CODE_OF_CONDUCT.pt-BR.md)
- Changelog: [CHANGELOG.pt-BR.md](./CHANGELOG.pt-BR.md)
- Patrocinio: [SPONSORING.pt-BR.md](./SPONSORING.pt-BR.md)
- Launch kit: [docs/marketing/launch-kit.pt-BR.md](./docs/marketing/launch-kit.pt-BR.md)
- Licoes aprendidas e checklist: [docs/LESSONS_LEARNED.pt-BR.md](./docs/LESSONS_LEARNED.pt-BR.md)

## Licenca

MIT. Veja [LICENSE](./LICENSE). Icones de terceiros em `site/icons/` estao documentados em [site/icons/ATTRIBUTION.md](./site/icons/ATTRIBUTION.md). O BloodBank e mantido por [doolb](https://github.com/doolbdev) como projeto comunitario independente e nao e afiliado a Anomaly.
