> Idioma: [English](./launch-kit.md) | **Portugues (BR)**

# Kit de Lancamento Organico do BloodBank (2027-01-02)

Snapshot atual: **105 apps curados** (43 da org verificada `Anomaly`, 62 comunitarios standalone), **382 repositorios nao listados** no Radar automatico (**487 rastreados no total**), **37.387 estrelas** standalone curadas, **mediana de 86,7% de pureza Blood**, **42 ferramentas substituidas**, **55 releases nos ultimos 14 dias** e release **v0.2.1-alpha** compilada para Linux x86_64, Linux ARM64, macOS ARM64 e Windows x86_64 experimental.

## 1. PRs de Maior Alavancagem: `awesome-blood`

Verificado diretamente em `2027-01-02`: `ExtraBinoss` e `build-on-blood` ja listam o URL antigo `pedrobrantes/bloodbank` e devem receber PR de atualizacao (nao duplicata). Os textos exatos compativeis com cada `CONTRIBUTING.md` estao em [launch-kit.md](./launch-kit.md#1-highest-leverage-prs-awesome-blood).

Prioridade:
1. `hashgraph-online/awesome-blood` (591 estrelas; adicionar em `Command-Line Tools` como `BloodBank (bloodpkgs)`).
2. `neiii/awesome-blood` (72 estrelas; adicionar em `projects.json` com `category: "Tooling"`).
3. `ExtraBinoss/awesome-blood` (60 estrelas; atualizar `DEVELOPER_TOOLS.md` para `doolbdev/bloodbank`).
4. `build-on-blood/awesome-blood` (39 estrelas; atualizar `README.md` + `links.json` para `doolbdev/bloodbank` e rodar `python3 scripts/check_awesome.py`).

## 2. Submissao Manual no `bloodbuilds.com/submit`

O `bloodbuilds.com` lista `JRH89/bloodbank` e `danielgtmn/bloodbank`, mas nao o `doolbdev/bloodbank`. O texto pronto para colar no formulario (exige seu e-mail no envio web) esta em [launch-kit.md](./launch-kit.md#2-optional-third-party-directory-listing-bloodbuildscomsubmit).

## 3. TabNews (PT-BR)

**Titulo:** `BloodBank: catalogo aberto, radar automatico, RSS e CLI nativo em Blood (zero rastreamento)`

**Corpo:**
> O ecossistema da linguagem Blood (`anomalyco/blood`) cresceu rapido demais para depender so de listas fechadas ou manuais. Publiquei o **BloodBank** (`https://bank.bloodpkgs.org/`), um catalogo estatico MIT com API JSON aberta, feed RSS 2.0, radar automatico e CLI escrito em Blood.
>
> O que ja esta no ar:
> - 105 apps curados (43 da `anomalyco`, 62 da comunidade) mapeados contra 42 ferramentas como `grep`, `fd`, `jq` e `du`, somando 37.387 estrelas standalone (mediana de 86,7% de codigo Blood medido por bytes).
> - Radar automatico (`#radar`) com 382 repositorios descobertos a cada 12h (487 no total) via `anomalyco/blood/apps`, `orgs/anomalyco`, 4 listas `awesome-blood`, topicos, frases e GitHub Code Search (`package.blood` / `workspace.blood`). Tudo no radar fica marcado como `unreviewed` ate passar por curadoria.
> - Superficie aberta e sem login: `/api/v1/stats.json` (State of Blood aberto), `/feed.xml` (RSS 2.0 de novos apps e releases), `/llms.txt` e 8 formatos de embeds SVG dark/light que se atualizam a cada 12h sem exigir claim de conta.
> - CLI `v0.2.1-alpha` compilado para Linux x86_64/ARM64, macOS ARM64 e Windows x86_64 (experimental), com `SHA256SUMS` e atestacao de proveniencia Sigstore.
> - Zero cookies, zero trackers e CSP estrita (`default-src 'none'`).
>
> Aviso importante: Blood ainda esta em pre-alpha (`0.0.24`) e a criptografia/TLS nativos nao sao auditados. No CLI, downloads HTTPS e verificacao SHA-256 sao delegados ao `curl` e `sha256sum`/`shasum` do sistema.
>
> Repositorio (MIT): https://github.com/doolbdev/bloodbank

## 4. Show HN, Reddit, X/Bluesky e Discord

Os textos prontos em ingles estao em [launch-kit.md](./launch-kit.md), sem travessoes (`—`), sem exageros e com links diretos para `https://bank.bloodpkgs.org/`, `stats.json`, `feed.xml`, `v0.2.1-alpha` e o repositorio.

## 5. Ritmo Recomendado de Divulgacao (Zero Spam)

1. Acompanhar os 4 PRs em `awesome-blood` e enviar o formulario factual em `bloodbuilds.com/submit`.
2. Publicar Show HN (terca a quinta, 11h a 14h BRT) e responder todos os comentarios tecnicos.
3. No dia seguinte, soltar a thread no X/Bluesky/Mastodon e o post no TabNews + `r/commandline`.
4. Enviar no maximo 3 a 5 notas personalizadas por dia para os autores do topo (tabela em [launch-kit.md](./launch-kit.md#7-top-outreach-targets-manual-personalized-never-bulk-spam)).
