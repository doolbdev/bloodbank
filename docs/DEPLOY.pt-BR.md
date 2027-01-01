# Runbook de Deploy

Versao em ingles: [DEPLOY.md](./DEPLOY.md)

O BloodBank publica a pasta estatica `site/` em **dois hosts**, mantendo `bank.bloodpkgs.org` apontando apenas para a Cloudflare Pages:

| Host | URL | Cabecalhos de Seguranca | Papel |
| --- | --- | --- | --- |
| Cloudflare Pages (`bloodbank-api`) | `https://bloodbank-api.pages.dev/` + **`https://bank.bloodpkgs.org/`** | Headers HTTP completos via `site/_headers` | Dominio principal (`infinitytmbots/packages.blood#15`) |
| GitHub Pages | `https://pedrobrantes.github.io/bloodbank/` | `<meta>` CSP em `site/index.html` | Espelho redundante (sem `site/CNAME`) |

Importante: **nao** adicione um arquivo `site/CNAME` apontando para `bank.bloodpkgs.org`, pois esse dominio pertence a Cloudflare Pages e geraria conflito/falha de TLS no GitHub Pages.

## 1. Subir Repositorio Publico

```sh
gh repo create pedrobrantes/bloodbank --public --source=. --remote=origin --push
```

Depois do push:

- Em **Settings -> Pages**, defina **Source** como **GitHub Actions** (usa `.github/workflows/pages.yml`).
- Em **Settings -> Security**, ative **Private vulnerability reporting**.
- Opcionalmente crie a variavel `ENABLE_BLOOD_CI=true` para rodar `nix flake check` em PRs.
- Adicione `.github/FUNDING.yml` somente depois de ativar seu perfil real de GitHub Sponsors / Open Collective.

## 2. Conectar Cloudflare Pages

1. No painel da Cloudflare -> **Workers & Pages -> Create -> Pages -> Connect to Git**, selecione `pedrobrantes/bloodbank`.
2. Configuracao de build:
   - Framework preset: `None`
   - Build command: *(vazio)*
   - Build output directory: `site`
3. Faca o deploy e valide se `https://<projeto>.pages.dev/` carrega com os cabecalhos de `site/_headers`.
4. Em **Custom domains**, adicione **`bank.bloodpkgs.org`** **antes** de abrir o PR em `infinitytmbots/packages.blood` (regra deles contra subdomain takeover).

## 3. Reivindicar `bank.bloodpkgs.org` em `infinitytmbots/packages.blood`

Faca fork de `infinitytmbots/packages.blood` e adicione **uma linha** em ordem alfabetica logo apos `"amqp"` em `subdomains.json`:

```json
"bank": "<projeto>.pages.dev",
```

Rode `npm run check && npm test` com Node 24 e abra o PR. Apos o merge, confira o TLS ativo em `https://bank.bloodpkgs.org/`.

## 4. Publicar Releases do CLI

Crie a tag apos revisar as mudancas:

```sh
git tag -a v0.2.1-alpha -m "BloodBank v0.2.1-alpha"
git push origin v0.2.1-alpha
```

`.github/workflows/release.yml` roda preflight (registry, fronteiras de seguranca e consistencia tag/versao), compila binarios portateis para `linux-x86_64` (`ubuntu-24.04`), `linux-arm64` (`ubuntu-24.04-arm`), `macos-arm64` (`macos-15`) e `windows-x86_64` experimental (`windows-latest`) com arquivos oficiais Blood `0.0.24` verificados por SHA-256, executa checks de portabilidade e testes E2E/smoke por SO, gera `SHA256SUMS` unificado, anexa atestacoes de proveniencia (`actions/attest-build-provenance`) e abre um **rascunho** de Release no GitHub (`--verify-tag`) para revisao antes de publicar (`flake.nix` continua atendendo usuarios Nix). Use `workflow_dispatch` com `publish: false` para testar a matriz antes de criar a tag.

## 5. Checklist de Pre-Divulgacao

`site/card.png` (1200x630 PNG) ja foi gerado a partir de `site/card.svg` e esta ligado em `og:image` / `twitter:image` em `site/index.html`. Gere novamente (ex.: via `rsvg-convert`) sempre que a marca ou os numeros de destaque mudarem.
