> Idioma: **Portugues (BR)** | [English](./launch-brief.md)

# Brief de Lancamento e Marketing do BloodBank

Estruturado a partir de `~/projects/marketing/templates/campaign-brief.md` (`Track 2: saas_plg`).

## 1. Produto e Posicionamento

- **Projeto / repo**: BloodBank (`pedrobrantes/bloodbank`)
- **URL principal**: `https://bank.bloodpkgs.org/` (Cloudflare Pages via `infinitytmbots/packages.blood`)
- **URL espelho**: `https://pedrobrantes.github.io/bloodbank/` (GitHub Pages)
- **Proposta de valor em uma frase**: Descubra, compare e inspecione apps escritos em Blood sem rastreamento, com claims honestos (`unknown`), APIs JSON estaticas e CLI nativo rapido em Blood.
- **Regiao e idioma**: `GLOBAL (EN / USD)` com documentacao pareada em `PT-BR`
- **Trilha principal**: `saas_plg` (catalogo dev open source + CLI PLG)

## 2. Publico-Alvo (ICP)

- **Quem adota**: early adopters de Blood, usuarios de CLIs Unix/Rust/Go buscando alternativas em Blood e desenvolvedores de agentes IA consumindo `llms.txt` / JSON schema 1.
- **Dor resolvida**: Blood ainda nao tem registry oficial hospedado; apps ficam espalhados no GitHub e `awesome-blood` sem comparacao estruturada, mapeamento de substitutos ou transparencia sobre recursos nao verificados.
- **Anti-ICP (excluir)**: empresas exigindo crypto/TLS Blood auditado em producao hoje (snapshot pre-alpha `v0.0.24`; upstream `v0.0.25` publicado) ou patrocinadores tentando comprar posicao organica.

## 3. Funil e Stack (OSS-First, Privacidade Estrita)

- **Runtime do catalogo**: zero tracking, zero cookies e zero scripts de terceiros (`default-src 'none'`).
- **Atribuicao externa**: medir links de divulgacao fora do site via `~/projects/marketing/workers/lead-webhook/` (`/r/:slug`) ou UTMs apenas em posts/README. Nunca embutir rastreadores em `bank.bloodpkgs.org`.
- **Analytics**: metricas agregadas sem cookies da Cloudflare Pages + trafego do GitHub (stars, clones, PRs, Issues).
- **Email / Digest**: `This Week in Blood` opcional via `listmonk` + `resend` free quando houver 25+ inscritos opt-in.
- **Evento de ativacao ("Aha")**:
  - Web: buscar ferramenta conhecida (`grep`, `jq`, `fd`), abrir `Inspect`/`Compare` ou copiar o Markdown do `badge.svg` ou do badge por app.
  - CLI: rodar `./build/bloodbank transfuse` e descobrir substitutos em ~10ms.
- **Caminho de receita (pos-tracao)**: GitHub Sponsors / Open Collective -> espacos `Sponsored` claramente rotulados -> builds assinados/registry privado/checkout MoR opcional apenas para apps comerciais pagos.

## 4. Sequencia de Lancamento

1. *(feito)* Subir repo publico `pedrobrantes/bloodbank` e validar os dois hosts (`bloodbank-api.pages.dev` + `github.io/bloodbank`).
2. *(feito)* Reivindicar `bank.bloodpkgs.org` via PR em `infinitytmbots/packages.blood` (`#15` mesclado).
3. Abrir PR no `awesome-blood` listando o BloodBank.
4. Enviar aviso respeitoso e sem spam aos mantenedores dos 50 apps (veja [author-outreach.pt-BR.md](./author-outreach.pt-BR.md)) convidando a revisar o manifest e opcionalmente usar `badge.svg` ou o badge estilo Product Hunt por app (`/badge/apps/<id>.svg`).
5. Publicar post tecnico curto: *Como o BloodBank combina Blood pre-alpha, CSP estrita e o motor halftone `BloodSheetFX`*.

## 5. Checklist de Compliance e Confianca

- [x] Zero cookies, zero rastreadores e zero coleta de PII em `bank.bloodpkgs.org`.
- [x] Aviso pre-alpha de crypto/TLS destacado no hero, README, `SECURITY.md` e `llms.txt`.
- [x] Separacao honesta de patrocinio documentada em `SPONSORING.md`.
- [x] `site/card.png` (1200x630) gerado a partir de `site/card.svg` e ligado em `og:image` / `twitter:image` para preview em X/Discord.
- [ ] Verificar headers de opt-in e descadastro se lancar digest semanal via `listmonk`.

## 6. Metas (Primeiros 30 Dias)

- **PRs no registry / revisoes de autores**: 5-10 atualizacoes reais ou novos apps.
- **Adocao do badge**: 5+ READMEs upstream apontando para `bank.bloodpkgs.org` via `badge.svg` ou `/badge/apps/<id>.svg`.
- **Sinais no repo/CLI**: stars organicas, forks e feedback em issues para `install`/`mcp`.
- **Teto de orcamento**: BRL 0 / USD 0 (Cloudflare Pages, GitHub Pages e GitHub Actions gratuitos).
