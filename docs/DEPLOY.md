# Deployment Runbook

Portuguese version: [DEPLOY.pt-BR.md](./DEPLOY.pt-BR.md)

BloodBank publishes the static `site/` directory to **two hosts**, keeping `bank.bloodpkgs.org` pointed strictly at Cloudflare Pages:

| Host | URL | Security Headers | Role |
| --- | --- | --- | --- |
| Cloudflare Pages (`bloodbank-api`) | `https://bloodbank-api.pages.dev/` + **`https://bank.bloodpkgs.org/`** | Full HTTP headers via `site/_headers` | Primary production domain (`infinitytmbots/packages.blood#15`) |
| GitHub Pages | `https://pedrobrantes.github.io/bloodbank/` | `<meta>` CSP in `site/index.html` | Redundant mirror (no `site/CNAME`!) |

Important: **do not** add a `site/CNAME` file pointing to `bank.bloodpkgs.org`, because that domain belongs to Cloudflare Pages and GitHub Pages would conflict or fail TLS issuance.

## 1. Push Public Repository

```sh
gh repo create pedrobrantes/bloodbank --public --source=. --remote=origin --push
```

After pushing:

- In **Settings -> Pages**, set **Source** to **GitHub Actions** (picks up `.github/workflows/pages.yml`).
- In **Settings -> Security**, enable **Private vulnerability reporting**.
- Optionally set repository variable `ENABLE_BLOOD_CI=true` once ready to run `nix flake check` on PRs.
- Add `.github/FUNDING.yml` only after activating your real GitHub Sponsors / Open Collective profile.

## 2. Connect Cloudflare Pages

1. In Cloudflare Dashboard -> **Workers & Pages -> Create -> Pages -> Connect to Git**, select `pedrobrantes/bloodbank`.
2. Build settings:
   - Framework preset: `None`
   - Build command: *(empty)*
   - Build output directory: `site`
3. Deploy and verify `https://<project>.pages.dev/` loads cleanly with response headers from `site/_headers`.
4. Under **Custom domains**, add **`bank.bloodpkgs.org`** **before** opening the PR to `infinitytmbots/packages.blood` (required to prevent subdomain takeover).

## 3. Claim `bank.bloodpkgs.org` in `infinitytmbots/packages.blood`

Fork `infinitytmbots/packages.blood`, add **one line** in alphabetical order right after `"amqp"` in `subdomains.json`:

```json
"bank": "<project>.pages.dev",
```

Run their checks (`npm run check && npm test`) with Node 24, then open the PR. After merge, verify TLS is active on `https://bank.bloodpkgs.org/`.

## 4. Publish CLI Releases

Tag a release after merging audited changes:

```sh
git tag -a v0.2.1-alpha -m "BloodBank v0.2.1-alpha"
git push origin v0.2.1-alpha
```

`.github/workflows/release.yml` runs a preflight (registry, boundaries, tag/version consistency), builds portable binaries for `linux-x86_64` (`ubuntu-24.04`), `linux-arm64` (`ubuntu-24.04-arm`), `macos-arm64` (`macos-15`), and experimental `windows-x86_64` (`windows-latest`) using SHA-256-pinned official Blood `0.0.24` archives, runs per-OS portability and CLI E2E/smoke checks, generates combined `SHA256SUMS`, attaches GitHub build provenance attestations (`actions/attest-build-provenance`), and opens a **draft** GitHub Release (`--verify-tag`) for manual review before publishing (`flake.nix` continues serving Nix users). Use `workflow_dispatch` with `publish: false` to dry-run the matrix before tagging.

## 5. Pre-Announcement Asset Check

`site/card.png` (1200x630 PNG) is generated from `site/card.svg` and wired into `og:image` / `twitter:image` in `site/index.html`. Re-render it (e.g. via `rsvg-convert`) whenever branding or catalog headline metrics change.
