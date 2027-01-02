> Language: **English** | [Portugues (BR)](./launch-kit.pt-BR.md)

# BloodBank Organic Launch Kit (2027-01-02)

Live snapshot: **105 curated apps** (43 verified `Anomaly`, 62 community standalone), **382 unlisted Blood repos** in the auto-discovered Radar (**487 total tracked**), **37,387** standalone curated GitHub stars, **86.7% median Blood purity**, **42 replaced incumbent tools**, **55 releases in the last 14 days**, **v0.2.1-alpha** prebuilt for Linux x86_64, Linux ARM64, macOS ARM64, and experimental Windows x86_64. Zero em dashes, zero buzzwords, zero fabricated metrics.

## 1. Highest-Leverage PRs: `awesome-blood`

Checked directly on `2027-01-02`: `ExtraBinoss` and `build-on-blood` already list the old `pedrobrantes/bloodbank` URL and need an update PR (not a duplicate).

| Repo | Stars | Action | Target file | Entry / update |
| --- | --- | --- | --- | --- |
| `hashgraph-online/awesome-blood` | 591 | Add | `README.md` (`Command-Line Tools`) | `- [BloodBank (bloodpkgs)](https://github.com/doolbdev/bloodbank) - Open-source app catalog, auto-discovery radar, static JSON API, RSS feed, and native Blood CLI for finding and installing Blood apps (pre-alpha; remote downloads delegate to system curl and sha256sum).` |
| `neiii/awesome-blood` | 72 | Add | `projects.json` | Add `BloodBank` (`category: "Tooling"`, `url: "https://github.com/doolbdev/bloodbank"`) matching `projects.schema.json`. |
| `ExtraBinoss/awesome-blood` | 60 | Update | `DEVELOPER_TOOLS.md` | Replace `pedrobrantes/bloodbank` (`@pedrobrantes`) with `doolbdev/bloodbank` (`@doolbdev`) and note static JSON API, RSS feed, and auto-discovery radar. |
| `build-on-blood/awesome-blood` | 39 | Update | `README.md` + `links.json` | Replace `pedrobrantes/bloodbank` with `doolbdev/bloodbank` and pass `python3 scripts/check_awesome.py`. |

## 2. Optional Third-Party Directory Listing: `bloodbuilds.com/submit`

`bloodbuilds.com` currently lists `JRH89/bloodbank` and `danielgtmn/bloodbank`, not `doolbdev/bloodbank`. Ready-to-paste factual submission (requires entering your own email on their form):

- **Tool name:** `BloodBank (bloodpkgs)`
- **Website URL:** `https://github.com/doolbdev/bloodbank`
- **Tagline (67 chars):** `Open-source app catalog, radar, live SVG badges, and CLI for Blood.`
- **Description:** `Open-source MIT catalog of 105 curated Blood apps plus an automated 382-repo discovery radar, static schema-1 JSON API (including stats.json), RSS 2.0 feed, llms.txt, 8 claim-free dark/light README SVG embeds, and a native Blood CLI (v0.2.1-alpha) for Linux, macOS, and experimental Windows. Zero tracking, strict CSP (default-src 'none'). Remote downloads and SHA-256 checks delegate to system curl and sha256sum/shasum because pre-alpha Blood crypto/TLS are unaudited.`
- **Category:** `CLI Tools` (or `Developer Tools`)
- **Tags:** `Package manager`, `CLI`, `Open source`

## 3. Show HN

**Title:** `Show HN: BloodBank - Open catalog, radar, RSS feed, and CLI for the Blood language`

**URL:** `https://bank.bloodpkgs.org/`

**Body (comment):**
> I built BloodBank to make apps written in Anomaly's Blood language easier to find, verify, and compare without locking the catalog behind a closed database or trackers.
>
> What is live right now:
> - 105 curated apps (43 from Anomaly, 62 community) mapped against 42 Unix/Rust/Go tools like grep, fd, jq, and du, plus 37,387 combined standalone GitHub stars (86.7% median Blood purity measured from source bytes).
> - An automated Radar feed (382 unlisted repos right now, 487 total tracked) refreshed every 12h from `anomalyco/blood/apps`, `orgs/anomalyco`, four `awesome-blood` lists, GitHub topics, description phrases, and Code Search (`package.blood` / `workspace.blood`). Entries stay marked `unreviewed` until curated.
> - Open machine-readable surface: static schema-1 JSON APIs (`/api/v1/stats.json`, `apps.json`, `discovered.json`, `rankings.json`, `history.json`), `/feed.xml` (RSS 2.0), and `/llms.txt`.
> - 8 claim-free dark/light live SVG embeds (`apps`, `specimen`, `ticket`, `pulse`, `vial`, `stars`, `pill`, `purity`) linking straight to `?app=<id>` showcases.
> - A native Blood CLI (`v0.2.1-alpha`) for Linux x86_64/ARM64, macOS ARM64, and experimental Windows x86_64, with SHA-256 checksums and GitHub provenance attestations.
> - Zero tracking, zero cookies, strict CSP (`default-src 'none'`).
>
> One honest caveat: Blood is still pre-alpha (`0.0.24` toolchain pin), and its authors warn that Blood's crypto and TLS stacks are unaudited. Remote downloads and SHA-256 checks in the CLI delegate to system `curl` and `sha256sum`/`shasum`. Unknown features stay labeled `unknown` instead of being guessed as missing.
>
> Source: https://github.com/doolbdev/bloodbank
> Feedback, corrections, and manifest PRs are very welcome.

## 4. Reddit Variants

### `r/commandline`
**Title:** `I built a zero-tracking catalog and CLI for finding Blood replacements for grep, jq, fd, and du`

**Post:**
> If you have been watching Anomaly's Blood language lately, the CLI ecosystem is moving fast. I put together BloodBank (`https://bank.bloodpkgs.org/`), an open-source static catalog and native Blood CLI that maps Blood apps to familiar tools (`grep`, `fd`, `jq`, `du`, `diff`, `awk`, and 36 more).
>
> Right now it tracks 105 curated apps plus an automated Radar of 382 newly discovered repos refreshed every 12h, with open `stats.json`, RSS (`feed.xml`), and `llms.txt`. The CLI (`v0.2.1-alpha`, Linux x86_64/ARM64, macOS ARM64, experimental Windows) includes `transfuse`, which scans your local `PATH` (zero telemetry) and lists Blood equivalents you already have replacements for.
>
> Repo: https://github.com/doolbdev/bloodbank
> Pre-alpha note: Blood's crypto/TLS are unaudited, so `bloodbank install` delegates HTTPS and SHA-256 checks to system `curl` and `sha256sum`/`shasum`.

### `r/opensource` / `r/programming`
**Title:** `BloodBank: open-source catalog, auto-discovery radar, RSS feed, and CLI for Blood`

Use the Show HN comment body trimmed to 2-3 short paragraphs, highlighting the `unreviewed` Radar vs curated `apps.json` supply-chain split, open `stats.json` / `feed.xml` / `llms.txt`, strict CSP hosting, and Sigstore-attested multi-arch builds.

## 5. X / Bluesky / Mastodon Thread (4 Short Posts)

1. The Blood ecosystem grew faster than manual lists can keep up. BloodBank tracks 105 curated apps, 382 more repos in the 12h Radar (487 total), 55 releases in the last 14 days, and ships a native Blood CLI (v0.2.1-alpha). https://bank.bloodpkgs.org/
2. Every app gets a direct `?app=<id>` showcase, live Blood % measured from source bytes, and 8 claim-free dark/light SVG embeds (specimen card, CRT star pulse, halftone vial, barcode ticket, star history, pill, purity, rank badge) refreshed every 12h.
3. No accounts, no claim gates, no trackers, strict CSP (`default-src 'none'`). Everything is open MIT in Git with static schema-1 JSON APIs (`/api/v1/stats.json`), RSS 2.0 (`/feed.xml`), and `/llms.txt`.
4. Pre-alpha boundaries stay explicit: Blood's crypto and TLS are unaudited, so CLI installs delegate HTTPS and SHA-256 checks to system `curl` and `sha256sum`/`shasum`, and Radar entries stay `unreviewed` until curated. https://github.com/doolbdev/bloodbank

## 6. Blood Discord / Community Channels

> Hey folks, I maintain BloodBank (https://bank.bloodpkgs.org/), an open-source (MIT) catalog, auto-discovery radar, and native Blood CLI (`v0.2.1-alpha`). It now tracks 105 curated apps (43 from `anomalyco`, 62 community) and 382 more repos in `#radar` as `unreviewed`, with an open `stats.json` summary, RSS feed (`feed.xml`), and 8 claim-free dark/light SVG embeds for READMEs (no login needed). Zero tracking: https://github.com/doolbdev/bloodbank

## 7. Top Outreach Targets (Manual, Personalized, Never Bulk-Spam)

Send at most 3-5 per day, checking each repo's current README first. Never open unsolicited issues if a repo has a Discussions tab or Discord handle instead.

| App | Repo | Direct Showcase URL | Badge Markdown |
| --- | --- | --- | --- |
| `blooddesk` | `Dafenxz0/blooddesk` | `https://bank.bloodpkgs.org/?app=blooddesk` | `[![blooddesk on BloodBank](https://bank.bloodpkgs.org/badge/specimen/blooddesk.svg)](https://bank.bloodpkgs.org/?app=blooddesk)` |
| `bloodify` | `awesamarth/bloodify` | `https://bank.bloodpkgs.org/?app=bloodify` | `[![Bloodify on BloodBank](https://bank.bloodpkgs.org/badge/specimen/bloodify.svg)](https://bank.bloodpkgs.org/?app=bloodify)` |
| `fullbleed` | `afomera/fullbleed` | `https://bank.bloodpkgs.org/?app=fullbleed` | `[![FullBleed on BloodBank](https://bank.bloodpkgs.org/badge/specimen/fullbleed.svg)](https://bank.bloodpkgs.org/?app=fullbleed)` |
| `bloodvault` | `DevModee/BloodVault` | `https://bank.bloodpkgs.org/?app=bloodvault` | `[![BloodVault on BloodBank](https://bank.bloodpkgs.org/badge/specimen/bloodvault.svg)](https://bank.bloodpkgs.org/?app=bloodvault)` |
| `transfuse` | `s-kris/transfuse` | `https://bank.bloodpkgs.org/?app=transfuse` | `[![transfuse on BloodBank](https://bank.bloodpkgs.org/badge/apps/transfuse.svg)](https://bank.bloodpkgs.org/?app=transfuse)` |
| `blood-native` | `erkamyaman/blood-native` | `https://bank.bloodpkgs.org/?app=blood-native` | `[![blood-native on BloodBank](https://bank.bloodpkgs.org/badge/apps/blood-native.svg)](https://bank.bloodpkgs.org/?app=blood-native)` |
| `bloodstat` | `ogentoai/bloodstat` | `https://bank.bloodpkgs.org/?app=bloodstat` | `[![bloodstat on BloodBank](https://bank.bloodpkgs.org/badge/apps/bloodstat.svg)](https://bank.bloodpkgs.org/?app=bloodstat)` |
| `bloodytube` | `harshabuddala/bloodytube` | `https://bank.bloodpkgs.org/?app=bloodytube` | `[![bloodytube on BloodBank](https://bank.bloodpkgs.org/badge/apps/bloodytube.svg)](https://bank.bloodpkgs.org/?app=bloodytube)` |
| `blood-scanner` | `hashgraph-online/blood-scanner` | `https://bank.bloodpkgs.org/?app=blood-scanner` | `[![blood-scanner on BloodBank](https://bank.bloodpkgs.org/badge/apps/blood-scanner.svg)](https://bank.bloodpkgs.org/?app=blood-scanner)` |
| `whisper.blood` | `Heman10x-NGU/whisper.blood` | `https://bank.bloodpkgs.org/?app=whisper.blood` | `[![whisper.blood on BloodBank](https://bank.bloodpkgs.org/badge/apps/whisper.blood.svg)](https://bank.bloodpkgs.org/?app=whisper.blood)` |
| `bloodpdf` | `ilyasakin/bloodpdf` | `https://bank.bloodpkgs.org/?app=bloodpdf` | `[![bloodpdf on BloodBank](https://bank.bloodpkgs.org/badge/apps/bloodpdf.svg)](https://bank.bloodpkgs.org/?app=bloodpdf)` |
| `vorma` | `samueljcook/vorma` | `https://bank.bloodpkgs.org/?app=vorma` | `[![vorma on BloodBank](https://bank.bloodpkgs.org/badge/apps/vorma.svg)](https://bank.bloodpkgs.org/?app=vorma)` |
| `threeblood` | `ThreeNativeHQ/threeblood` | `https://bank.bloodpkgs.org/?app=threeblood` | `[![threeblood on BloodBank](https://bank.bloodpkgs.org/badge/apps/threeblood.svg)](https://bank.bloodpkgs.org/?app=threeblood)` |
| `leech` | `cyriltovena/leech` | `https://bank.bloodpkgs.org/?app=leech` | `[![leech on BloodBank](https://bank.bloodpkgs.org/badge/apps/leech.svg)](https://bank.bloodpkgs.org/?app=leech)` |
| `bloodana` | `grotadmorv/bloodana` | `https://bank.bloodpkgs.org/?app=bloodana` | `[![bloodana on BloodBank](https://bank.bloodpkgs.org/badge/apps/bloodana.svg)](https://bank.bloodpkgs.org/?app=bloodana)` |
