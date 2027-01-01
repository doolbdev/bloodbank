> Idioma: [English](./launch-kit.md) | **Portugues (BR)**

# Kit de Lancamento Organico do BloodBank (2027-01-01)

Snapshot atual: **78 apps curados** (31 da org verificada `Anomaly`, 47 comunitarios), **243 repositorios nao listados** no Radar automatico, **42 ferramentas substituidas** e release **v0.2.1-alpha** compilada para Linux x86_64, Linux ARM64, macOS ARM64 e Windows x86_64 experimental.

## 1. PRs de Maior Alavancagem: `awesome-blood` (Comecar por Aqui)

Nenhuma das 4 listas ativas listava `bloodpkgs` em `2027-01-01`. Os textos exatos compativeis com cada `CONTRIBUTING.md` estao em [launch-kit.md](./launch-kit.md#1-highest-leverage-prs-awesome-blood-submit-first).

Prioridade:
1. `hashgraph-online/awesome-blood` (591 estrelas; entrar la tambem ativa scan noturno e pagina no HOL Blood registry).
2. `neiii/awesome-blood` (72 estrelas; editar `projects.json`).
3. `ExtraBinoss/awesome-blood` (60 estrelas; editar `DEVELOPER_TOOLS.md`).
4. `build-on-blood/awesome-blood` (39 estrelas; editar `README.md` + `links.json` e rodar `python3 scripts/check_awesome.py`).

## 2. TabNews (PT-BR)

**Titulo:** `BloodBank: catalogo aberto, radar automatico e CLI nativo em Blood (com zero rastreamento)`

**Corpo:**
> O ecossistema da linguagem Blood (`anomalyco/blood`) cresceu rapido demais nos ultimos dias para depender so de listas manuais. Publiquei o **BloodBank** (`https://bank.bloodpkgs.org/`), um catalogo estatico com API JSON aberta, radar automatico e CLI escrito em Blood.
>
> O que ja esta no ar:
> - 78 apps curados (31 da `anomalyco`, 47 da comunidade) mapeados contra 42 ferramentas como `grep`, `fd`, `jq` e `du`.
> - Radar automatico (`#radar`) com 243 repositorios descobertos a cada 12h a partir de `anomalyco/blood/apps`, 4 listas `awesome-blood` e topicos do GitHub. Tudo no radar fica marcado como `unreviewed` ate passar por curadoria.
> - Link direto compartilhavel por app (`https://bank.bloodpkgs.org/?app=blooddesk`), podio editorial Top 3 e badges dark/light para README que apontam para o card do proprio app.
> - CLI `v0.2.1-alpha` compilado para Linux x86_64/ARM64, macOS ARM64 e Windows x86_64 (experimental), com `SHA256SUMS` e atestacao de proveniencia Sigstore.
> - Zero cookies, zero trackers, CSP estrita (`default-src 'none'`) e `llms.txt`.
>
> Aviso importante: Blood ainda esta em pre-alpha (`0.0.24`) e a criptografia/TLS nativos nao sao auditados. No CLI, downloads HTTPS e verificacao SHA-256 sao delegados ao `curl` e `sha256sum`/`shasum` do sistema.
>
> Repositorio (MIT): https://github.com/pedrobrantes/bloodbank

## 3. Show HN, Reddit, X/Bluesky e Discord

Os textos prontos em ingles estao em [launch-kit.md](./launch-kit.md), ja sem travessoes (`—`), sem promessas exageradas e com links diretos para `https://bank.bloodpkgs.org/`, `v0.2.1-alpha` e o repositorio.

## 4. Ritmo Recomendado de Divulgacao (Zero Spam)

1. Abrir os 4 PRs em `awesome-blood` primeiro (maior retorno organico e SEO).
2. Publicar Show HN (preferencialmente terca a quinta entre 11h e 14h BRT) e acompanhar todos os comentarios tecnicos.
3. No dia seguinte, soltar a thread no X/Bluesky/Mastodon e o post no TabNews + `r/commandline`.
4. Enviar no maximo 3 a 5 notas personalizadas por dia para os autores do topo (tabela pronta em [launch-kit.md](./launch-kit.md#6-top-outreach-targets-manual-personalized-never-bulk-spam)), priorizando Discussions quando disponivel e respeitando imediatamente qualquer pedido de ajuste ou remocao.
