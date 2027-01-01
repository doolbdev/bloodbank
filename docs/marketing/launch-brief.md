> Language: **English** | [Portugues (BR)](./launch-brief.pt-BR.md)

# BloodBank Launch & Marketing Brief

Structured from `~/projects/marketing/templates/campaign-brief.md` (`Track 2: saas_plg`).

## 1. Product & Positioning

- **Project name / repo**: BloodBank (`pedrobrantes/bloodbank`)
- **Primary URL**: `https://bank.bloodpkgs.org/` (Cloudflare Pages via `infinitytmbots/packages.blood`)
- **Mirror URL**: `https://pedrobrantes.github.io/bloodbank/` (GitHub Pages)
- **One-sentence value proposition**: Discover, compare, and inspect apps written in Blood with zero tracking, honest `unknown` feature claims, static JSON APIs, and a fast native Blood CLI.
- **Primary region & language**: `GLOBAL (EN / USD)` with paired `PT-BR` documentation
- **Primary track**: `saas_plg` (open-source developer catalog + CLI PLG)

## 2. Target Audience (ICP)

- **Who adopts**: Blood early adopters, systems/CLI power users migrating from Unix/Rust/Go tools, and AI agent builders consuming `llms.txt` / schema-1 JSON catalogs.
- **Primary pain solved**: Blood has no official hosted app registry yet; projects are scattered across GitHub and `awesome-blood` without structured comparison, incumbent mapping, or honest capability claims.
- **Anti-ICP (exclude)**: Enterprise buyers expecting production-audited Blood crypto/TLS today (pre-alpha `v0.0.24` snapshot; upstream `v0.0.25` released), or pay-to-rank sponsors trying to alter organic search results.

## 3. Funnel & Stack Selected (OSS-First, Privacy-Strict)

- **Catalog runtime**: Strictly zero tracking, zero cookies, zero third-party scripts (`default-src 'none'`).
- **External attribution**: Track campaign links externally via `~/projects/marketing/workers/lead-webhook/` (`/r/:slug`) or UTMs in README/social/digest links only. Never embed trackers inside `bank.bloodpkgs.org`.
- **Analytics**: Cloudflare Pages built-in aggregate metrics (cookie-free) + GitHub repo traffic (stars, clones, PRs, Issues).
- **Email / Digest**: Optional `This Week in Blood` via `listmonk` + `resend` free tier once 25+ opt-in subscribers exist.
- **Activation ("Aha") event**:
  - Web: user searches an incumbent tool (`grep`, `jq`, `fd`), opens `Inspect` or `Compare`, or copies `badge.svg` / per-app badge Markdown.
  - CLI: user runs `./build/bloodbank transfuse` and discovers local Blood replacements in ~10ms.
- **Revenue path (post-traction)**: GitHub Sponsors / Open Collective -> clearly labeled `Sponsored` slots -> managed signed builds / private team registries / optional Merchant-of-Record checkout for commercial desktop apps only.

## 4. Launch Loop Sequence

1. *(done)* Push public repo `pedrobrantes/bloodbank` and verify both hosts (`bloodbank-api.pages.dev` + `github.io/bloodbank`).
2. *(done)* Claim `bank.bloodpkgs.org` via PR to `infinitytmbots/packages.blood` (`#15` merged).
3. Submit PR to `awesome-blood` listing BloodBank.
4. Send respectful, non-spammy verification notes to the 50 listed app authors (see [author-outreach.md](./author-outreach.md)) inviting manifest fixes and optional `badge.svg` or per-app Product Hunt-style badge (`/badge/apps/<id>.svg`) adoption.
5. Publish a short technical write-up: *How BloodBank adapts Blood's pre-alpha toolchain, strict CSP, and halftone `BloodSheetFX` engine*.

## 5. Compliance & Trust Checklist

- [x] Zero cookies, zero trackers, zero PII collection on `bank.bloodpkgs.org`.
- [x] Pre-alpha crypto/TLS warning prominently surfaced on hero, README, `SECURITY.md`, and `llms.txt`.
- [x] Honest sponsorship separation documented in `SPONSORING.md`.
- [x] `site/card.png` (1200x630) generated from `site/card.svg` and wired into `og:image` / `twitter:image` for X/Discord link previews.
- [ ] Verify opt-in & unsubscribe headers if launching a `listmonk` weekly digest.

## 6. Success Metrics (First 30 Days)

- **Registry PRs / author manifest updates**: 5-10 genuine community updates or new apps.
- **Badge adoption**: 5+ upstream READMEs linking back to `bank.bloodpkgs.org` via `badge.svg` or `/badge/apps/<id>.svg`.
- **CLI / repo signals**: organic stars, forks, and issue feedback on `install`/`mcp` roadmap.
- **Hard budget cap**: BRL 0 / USD 0 (Cloudflare Pages free tier + GitHub Pages free tier + GitHub Actions free tier).
