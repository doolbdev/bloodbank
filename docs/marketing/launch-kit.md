> Language: **English** | [Portugues (BR)](./launch-kit.pt-BR.md)

# BloodBank Organic Launch Kit (2027-01-01)

Live snapshot: **78 curated apps** (31 verified `Anomaly`, 47 community), **243 unlisted Blood repos** in the auto-discovered Radar, **42 replaced incumbent tools**, **v0.2.1-alpha** prebuilt for Linux x86_64, Linux ARM64, macOS ARM64, and experimental Windows x86_64. Zero em dashes, zero buzzwords, zero fabricated metrics.

## 1. Highest-Leverage PRs: `awesome-blood` (Submit First)

All four active lists returned `0` hits for `bloodpkgs` on `2027-01-01`.

| Repo | Stars | Target file | Entry line matching CONTRIBUTING.md |
| --- | --- | --- | --- |
| `hashgraph-online/awesome-blood` | 591 | `README.md` | `- [BloodBank](https://bank.bloodpkgs.org/) - Open-source app catalog, static schema-1 JSON API, auto-discovery radar, and native Blood CLI for finding and comparing Blood apps.` |
| `neiii/awesome-blood` | 72 | `projects.json` | Add `https://github.com/pedrobrantes/bloodbank` (homepage `https://bank.bloodpkgs.org/`) matching `projects.schema.json`. |
| `ExtraBinoss/awesome-blood` | 60 | `DEVELOPER_TOOLS.md` | `- [BloodBank](https://github.com/pedrobrantes/bloodbank) ([\`@pedrobrantes\`](https://github.com/pedrobrantes)) - Browse, compare, and install Blood apps with a native Blood CLI, static JSON API, and automated discovery radar. [Try it](https://bank.bloodpkgs.org/)` |
| `build-on-blood/awesome-blood` | 39 | `README.md` + `links.json` | `- [pedrobrantes/bloodbank](https://github.com/pedrobrantes/bloodbank) - Open-source app catalog, auto-discovery radar, static JSON API, and native Blood CLI for Blood apps. Added by pedrobrantes · 2027-01-01 · source: repo README.` |

Check `hashgraph-online/awesome-blood`: merging there also triggers a free nightly HOL Blood Scanner run, a page in the HOL Blood registry, and a scan badge.

## 2. Show HN

**Title:** `Show HN: BloodBank - App catalog, radar, and native CLI for the Blood language`

**URL:** `https://bank.bloodpkgs.org/`

**Body (comment):**
> I built BloodBank to make apps written in Anomaly's Blood language easier to find and compare as the ecosystem grows.
>
> What is live right now:
> - 78 curated apps (31 from Anomaly, 47 community) mapped against 42 Unix/Rust/Go tools like grep, fd, jq, and du.
> - An automated Radar feed (243 unlisted repos right now) refreshed every 12h from `anomalyco/blood/apps`, four `awesome-blood` lists, and GitHub topics. Entries stay marked `unreviewed` and only get curated after checking actual `.blood` files and metadata.
> - Shareable per-app showcase URLs (`https://bank.bloodpkgs.org/?app=blooddesk`) with README badges that link straight back to each app's showcase.
> - A native Blood CLI (`v0.2.1-alpha`) for Linux x86_64/ARM64, macOS ARM64, and experimental Windows x86_64, with SHA-256 checksums and GitHub provenance attestations.
> - Zero tracking, zero cookies, strict CSP (`default-src 'none'`), static schema-1 JSON APIs, and `llms.txt`.
>
> One honest caveat: Blood is still pre-alpha (`0.0.24`), and its authors warn that Blood's crypto and TLS stacks are unaudited. Remote downloads and SHA-256 checks in the CLI delegate to system `curl` and `sha256sum`/`shasum`. Unknown features stay labeled `unknown` instead of being guessed as missing.
>
> Source: https://github.com/pedrobrantes/bloodbank
> Feedback, corrections, and manifest PRs are very welcome.

## 3. Reddit Variants

### `r/commandline`
**Title:** `I built a zero-tracking catalog and CLI for finding Blood replacements for grep, jq, fd, and du`

**Post:**
> If you have been watching Anomaly's Blood language lately, the CLI ecosystem is moving fast. I put together BloodBank (`https://bank.bloodpkgs.org/`), a static catalog and native Blood CLI that maps Blood apps to familiar tools (`grep`, `fd`, `jq`, `du`, `diff`, `awk`, and 36 more).
>
> Right now it tracks 78 curated apps plus an automated Radar of 243 newly discovered repos refreshed every 12h. The CLI (`v0.2.1-alpha`, Linux x86_64/ARM64, macOS ARM64, experimental Windows) includes `transfuse`, which scans your local `PATH` (zero telemetry) and lists Blood equivalents you already have replacements for.
>
> Repo: https://github.com/pedrobrantes/bloodbank
> Pre-alpha note: Blood's crypto/TLS are unaudited, so `bloodbank install` delegates HTTPS and SHA-256 checks to system `curl` and `sha256sum`/`shasum`.

### `r/opensource` / `r/programming`
**Title:** `BloodBank: open-source catalog, auto-discovery radar, and CLI for the Blood language`

Use the Show HN comment body trimmed to 2-3 short paragraphs, highlighting the `unreviewed` Radar vs curated `apps.json` supply-chain split, static CSP-strict hosting, and Sigstore-attested multi-arch builds.

## 4. X / Bluesky / Mastodon Thread (4 Short Posts)

1. The Blood ecosystem grew faster than manual lists can keep up. I shipped BloodBank v0.2.1-alpha: 78 curated apps, an auto-discovery Radar tracking 243 more repos every 12h, and a native Blood CLI for Linux, macOS, and experimental Windows. https://bank.bloodpkgs.org/
2. Every app gets a direct shareable showcase link (like `?app=blooddesk`), a Top-3 category podium, live Blood % measured from source bytes, and dark/light README badges that link right back to that showcase. Unknown features stay marked `unknown`.
3. Security boundaries stay explicit: Blood is pre-alpha (`0.0.24`), so crypto and TLS are unaudited. The CLI delegates HTTPS fetches and SHA-256 checks to system `curl` and `sha256sum`/`shasum`, and Radar repos stay `unreviewed` with zero install authority until curated.
4. No accounts, no cookies, strict CSP (`default-src 'none'`), static schema-1 JSON APIs, `llms.txt`, and Sigstore-attested releases. Code and manifests (MIT): https://github.com/pedrobrantes/bloodbank

## 5. Blood Discord / Community Channels

> Hey folks, I built BloodBank (https://bank.bloodpkgs.org/), an independent open-source catalog, auto-discovery radar, and native Blood CLI (`v0.2.1-alpha`). It currently lists 78 curated apps (including 31 from `anomalyco`) and tracks 243 more repos automatically in `#radar` as `unreviewed`. If your app is listed, click it to grab its direct `?app=<id>` link and dark/light README badge, or open a quick PR if anything needs fixing. Zero tracking, MIT: https://github.com/pedrobrantes/bloodbank

## 6. Top Outreach Targets (Manual, Personalized, Never Bulk-Spam)

Send at most 3-5 per day, checking each repo's current README first. Never open unsolicited issues if a repo has a Discussions tab or Discord handle instead.

| App | Repo | Direct Showcase URL | Badge Markdown |
| --- | --- | --- | --- |
| `blooddesk` | `Dafenxz0/blooddesk` | `https://bank.bloodpkgs.org/?app=blooddesk` | `[![blooddesk on BloodBank](https://bank.bloodpkgs.org/badge/apps/blooddesk.svg)](https://bank.bloodpkgs.org/?app=blooddesk)` |
| `transfuse` | `s-kris/transfuse` | `https://bank.bloodpkgs.org/?app=transfuse` | `[![transfuse on BloodBank](https://bank.bloodpkgs.org/badge/apps/transfuse.svg)](https://bank.bloodpkgs.org/?app=transfuse)` |
| `blood-native` | `erkamyaman/blood-native` | `https://bank.bloodpkgs.org/?app=blood-native` | `[![blood-native on BloodBank](https://bank.bloodpkgs.org/badge/apps/blood-native.svg)](https://bank.bloodpkgs.org/?app=blood-native)` |
| `bloodstat` | `ogentoai/bloodstat` | `https://bank.bloodpkgs.org/?app=bloodstat` | `[![bloodstat on BloodBank](https://bank.bloodpkgs.org/badge/apps/bloodstat.svg)](https://bank.bloodpkgs.org/?app=bloodstat)` |
| `bloodytube` | `harshabuddala/bloodytube` | `https://bank.bloodpkgs.org/?app=bloodytube` | `[![bloodytube on BloodBank](https://bank.bloodpkgs.org/badge/apps/bloodytube.svg)](https://bank.bloodpkgs.org/?app=bloodytube)` |
| `blood-scanner` | `hashgraph-online/blood-scanner` | `https://bank.bloodpkgs.org/?app=blood-scanner` | `[![blood-scanner on BloodBank](https://bank.bloodpkgs.org/badge/apps/blood-scanner.svg)](https://bank.bloodpkgs.org/?app=blood-scanner)` |
| `whisper.blood` | `Heman10x-NGU/whisper.blood` | `https://bank.bloodpkgs.org/?app=whisper.blood` | `[![whisper.blood on BloodBank](https://bank.bloodpkgs.org/badge/apps/whisper.blood.svg)](https://bank.bloodpkgs.org/?app=whisper.blood)` |
| `bloodpdf` | `ilyasakin/bloodpdf` | `https://bank.bloodpkgs.org/?app=bloodpdf` | `[![bloodpdf on BloodBank](https://bank.bloodpkgs.org/badge/apps/bloodpdf.svg)](https://bank.bloodpkgs.org/?app=bloodpdf)` |
| `hemoglobin` | `G-man3207/Hemoglobin` | `https://bank.bloodpkgs.org/?app=hemoglobin` | `[![hemoglobin on BloodBank](https://bank.bloodpkgs.org/badge/apps/hemoglobin.svg)](https://bank.bloodpkgs.org/?app=hemoglobin)` |
| `threeblood` | `ThreeNativeHQ/threeblood` | `https://bank.bloodpkgs.org/?app=threeblood` | `[![threeblood on BloodBank](https://bank.bloodpkgs.org/badge/apps/threeblood.svg)](https://bank.bloodpkgs.org/?app=threeblood)` |
| `blood-craft-anything` | `forgoneops/blood-craft-anything` | `https://bank.bloodpkgs.org/?app=blood-craft-anything` | `[![blood-craft-anything on BloodBank](https://bank.bloodpkgs.org/badge/apps/blood-craft-anything.svg)](https://bank.bloodpkgs.org/?app=blood-craft-anything)` |
| `blood-office` | `saboorsarem/Blood-Office` | `https://bank.bloodpkgs.org/?app=blood-office` | `[![blood-office on BloodBank](https://bank.bloodpkgs.org/badge/apps/blood-office.svg)](https://bank.bloodpkgs.org/?app=blood-office)` |
| `microgpt-blood` | `vixhal-baraiya/microgpt-blood` | `https://bank.bloodpkgs.org/?app=microgpt-blood` | `[![microgpt-blood on BloodBank](https://bank.bloodpkgs.org/badge/apps/microgpt-blood.svg)](https://bank.bloodpkgs.org/?app=microgpt-blood)` |
| `leech` | `cyriltovena/leech` | `https://bank.bloodpkgs.org/?app=leech` | `[![leech on BloodBank](https://bank.bloodpkgs.org/badge/apps/leech.svg)](https://bank.bloodpkgs.org/?app=leech)` |
| `bloodana` | `grotadmorv/bloodana` | `https://bank.bloodpkgs.org/?app=bloodana` | `[![bloodana on BloodBank](https://bank.bloodpkgs.org/badge/apps/bloodana.svg)](https://bank.bloodpkgs.org/?app=bloodana)` |
