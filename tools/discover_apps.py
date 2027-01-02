#!/usr/bin/env python3
"""Automated fallback discovery for Blood projects into registry/discovered.json.

Keeps BloodBank fresh without waiting for manual PRs while preserving supply-chain boundaries:
discovered entries remain clearly labeled as `unreviewed` in discovered.json and never gain
`install` authority or `verified` seals until promoted into registry/apps/*.toml.
"""

from __future__ import annotations

import argparse
import base64
import datetime as dt
import json
import os
import re
import sys
import tomllib
import urllib.parse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sync_metrics as sm  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
REGISTRY_DIR = ROOT / "registry"
APPS_DIR = REGISTRY_DIR / "apps"
ORGS_PATH = REGISTRY_DIR / "orgs.toml"
IGNORED_PATH = REGISTRY_DIR / "ignored.toml"
DISCOVERED_PATH = REGISTRY_DIR / "discovered.json"

AWESOME_REPOS = (
    "hashgraph-online/awesome-blood",
    "neiii/awesome-blood",
    "ExtraBinoss/awesome-blood",
    "build-on-blood/awesome-blood",
)
DEFAULT_MIN_BLOOD_PCT = 25.0
MIN_BLOOD_FILES = 2
SEARCH_TOPICS = (
    "blood-lang",
    "blood-language",
    "anomalyco-blood",
    "bloodlang",
    "blood",
)
RECENT_SEARCH_TOPICS = ("blood-lang", "blood")
SEARCH_PHRASES = (
    ("phrase:written-in-blood", '"written in Blood" in:description'),
    ("phrase:built-in-blood", '"built in Blood" in:description'),
    ("phrase:pure-blood", '"in pure Blood" in:description'),
    ("phrase:in-blood", '"in Blood" in:description'),
    ("phrase:with-blood", '"with Blood" in:description'),
)
SEARCH_CODE = (
    (
        "code:workspace-blood",
        "filename:workspace.blood -repo:anomalyco/blood -repo:anomalyco/opencode",
    ),
    (
        "code:package-blood",
        "filename:package.blood -repo:anomalyco/blood -repo:anomalyco/opencode",
    ),
)
SKIP_REPOS = {
    "anomalyco/blood",
    "doolbdev/bloodbank",
    "pedrobrantes/bloodbank",
    "grisetio/blood-nix",
    "infinitytmbots/packages.blood",
    *(r.lower() for r in AWESOME_REPOS),
}
GH_LINK_RE = re.compile(
    r"https://github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)(?:/[^\s\)\]>\"']*)?"
)
NON_REPO_OWNERS = {
    "apps",
    "features",
    "login",
    "orgs",
    "settings",
    "sponsors",
    "topics",
}
SAFE_ID_RE = re.compile(r"[^a-z0-9._-]+")
ALLOWED_CATEGORIES = (
    "terminal",
    "development",
    "data",
    "system",
    "server",
    "ai",
    "desktop",
    "games",
    "learning",
    "library",
)
ALLOWED_KINDS = ("application", "library", "framework", "tool")


def clean_slug(owner: str, repo: str) -> str | None:
    if owner.lower() in NON_REPO_OWNERS:
        return None
    repo_clean = repo.removesuffix(".git").rstrip(".,;:)")
    if not owner or not repo_clean or repo_clean.startswith("."):
        return None
    return f"{owner}/{repo_clean}"


def load_known_and_ignored() -> tuple[set[str], set[str]]:
    known: set[str] = set()
    for path in sorted(APPS_DIR.glob("*.toml")):
        data = tomllib.loads(path.read_text(encoding="utf-8"))
        match = sm.REPO_RE.match(str(data.get("repository", "")))
        if not match:
            continue
        slug = match.group(1).lower()
        sub = str(data.get("subpath") or "").strip().strip("/").lower()
        known.add(f"{slug}#{sub}" if sub else slug)
    if IGNORED_PATH.exists():
        raw = tomllib.loads(IGNORED_PATH.read_text(encoding="utf-8"))
        for entry in raw.get("ignore", []):
            if not isinstance(entry, dict):
                continue
            slug = str(entry.get("repo") or "").strip().strip("/").lower()
            if not slug:
                continue
            sub = str(entry.get("subpath") or "").strip().strip("/").lower()
            known.add(f"{slug}#{sub}" if sub else slug)
    return known, {k for k in known if "#" not in k}


def load_verified_orgs() -> set[str]:
    if not ORGS_PATH.exists():
        return set()
    data = tomllib.loads(ORGS_PATH.read_text(encoding="utf-8"))
    out: set[str] = set()
    for entry in data.get("org", []):
        if isinstance(entry, dict) and entry.get("verified"):
            out.add(str(entry.get("github") or "").strip().lower())
    return out


def add_source(
    cands: dict[str, dict], slug: str, source: str, subpath: str = ""
) -> None:
    key = f"{slug.lower()}#{subpath.lower()}" if subpath else slug.lower()
    entry = cands.setdefault(key, {"repo": slug, "subpath": subpath, "sources": set()})
    entry["sources"].add(source)


def collect_candidates(
    token: str | None, client: str
) -> tuple[dict[str, dict], dict[str, dict], int]:
    cands: dict[str, dict] = {}
    hints: dict[str, dict] = {}
    ok_sources = 0

    code, apps_list = sm.fetch_json(
        "https://api.github.com/repos/anomalyco/blood/contents/apps", token, client
    )
    if code == 200 and isinstance(apps_list, list):
        ok_sources += 1
        for item in apps_list:
            if isinstance(item, dict) and item.get("type") == "dir":
                name = str(item.get("name") or "").strip()
                if name:
                    add_source(
                        cands,
                        "anomalyco/blood",
                        "monorepo:anomalyco/blood",
                        f"apps/{name}",
                    )

    for awesome in AWESOME_REPOS:
        acode, adata = sm.fetch_json(
            f"https://api.github.com/repos/{awesome}/contents/README.md", token, client
        )
        if acode != 200 or not isinstance(adata, dict) or not adata.get("content"):
            continue
        ok_sources += 1
        try:
            text = base64.b64decode(adata["content"]).decode("utf-8", errors="ignore")
        except ValueError:
            continue
        owner_tag = awesome.split("/")[0].lower()
        for match in GH_LINK_RE.finditer(text):
            slug = clean_slug(match.group(1), match.group(2))
            if not slug or slug.lower() in SKIP_REPOS:
                continue
            if "awesome-blood" in slug.lower() or "bloodhound" in slug.lower():
                continue
            add_source(cands, slug, f"awesome:{owner_tag}")

    for topic in SEARCH_TOPICS:
        q = urllib.parse.quote(f"topic:{topic} archived:false fork:false")
        url = f"https://api.github.com/search/repositories?q={q}&sort=stars&order=desc&per_page=100"
        scode, sdata = sm.fetch_json(url, token, client)
        if scode != 200 or not isinstance(sdata, dict):
            continue
        ok_sources += 1
        for item in sdata.get("items") or []:
            if not isinstance(item, dict):
                continue
            slug = str(item.get("full_name") or "").strip()
            if not slug or slug.lower() in SKIP_REPOS:
                continue
            if "awesome-blood" in slug.lower() or "bloodhound" in slug.lower():
                continue
            add_source(cands, slug, f"topic:{topic}")
            hints[slug.lower()] = item

    # Also poll recently updated repos so brand-new low-star Blood apps are not crowded out by sort=stars.
    for topic in RECENT_SEARCH_TOPICS:
        q = urllib.parse.quote(f"topic:{topic} archived:false fork:false")
        url = f"https://api.github.com/search/repositories?q={q}&sort=updated&order=desc&per_page=100"
        scode, sdata = sm.fetch_json(url, token, client)
        if scode != 200 or not isinstance(sdata, dict):
            continue
        ok_sources += 1
        for item in sdata.get("items") or []:
            if not isinstance(item, dict):
                continue
            slug = str(item.get("full_name") or "").strip()
            if not slug or slug.lower() in SKIP_REPOS:
                continue
            if "awesome-blood" in slug.lower() or "bloodhound" in slug.lower():
                continue
            add_source(cands, slug, f"recent:{topic}")
            hints[slug.lower()] = item

    # Scan official Anomaly org repos directly so new topicless official apps are never missed.
    ocode, odata = sm.fetch_json(
        "https://api.github.com/orgs/anomalyco/repos?per_page=100&sort=pushed",
        token,
        client,
    )
    if ocode == 200 and isinstance(odata, list):
        ok_sources += 1
        for item in odata:
            if not isinstance(item, dict) or item.get("archived") or item.get("fork"):
                continue
            slug = str(item.get("full_name") or "").strip()
            if not slug or slug.lower() in SKIP_REPOS:
                continue
            add_source(cands, slug, "org:anomalyco")
            hints[slug.lower()] = item

    # Scan description phrases to catch high-signal apps that omit GitHub topics.
    for tag, phrase in SEARCH_PHRASES:
        q = urllib.parse.quote(f"{phrase} archived:false fork:false")
        url = f"https://api.github.com/search/repositories?q={q}&sort=stars&order=desc&per_page=100"
        scode, sdata = sm.fetch_json(url, token, client)
        if scode != 200 or not isinstance(sdata, dict):
            continue
        ok_sources += 1
        for item in sdata.get("items") or []:
            if not isinstance(item, dict):
                continue
            slug = str(item.get("full_name") or "").strip()
            if not slug or slug.lower() in SKIP_REPOS:
                continue
            if "awesome-blood" in slug.lower() or "bloodhound" in slug.lower():
                continue
            add_source(cands, slug, tag)
            hints[slug.lower()] = item

    # Code search catches repos with blank descriptions and no topics (requires auth token).
    if token:
        for tag, cq in SEARCH_CODE:
            q = urllib.parse.quote(cq)
            url = f"https://api.github.com/search/code?q={q}&per_page=100"
            ccode, cdata = sm.fetch_json(url, token, client)
            if ccode != 200 or not isinstance(cdata, dict):
                continue
            ok_sources += 1
            for item in cdata.get("items") or []:
                repo_obj = item.get("repository") if isinstance(item, dict) else None
                if not isinstance(repo_obj, dict) or repo_obj.get("fork"):
                    continue
                slug = str(repo_obj.get("full_name") or "").strip()
                if not slug or slug.lower() in SKIP_REPOS:
                    continue
                if "awesome-blood" in slug.lower() or "bloodhound" in slug.lower():
                    continue
                add_source(cands, slug, tag)

    return cands, hints, ok_sources


def tree_flags(tree_items: list[dict], prefix: str = "") -> tuple[bool, bool]:
    norm = f"{prefix.strip('/')}/" if prefix.strip("/") else ""
    has_pkg = False
    has_ws = False
    for item in tree_items:
        if item.get("type") != "blob":
            continue
        rel = str(item.get("path") or "")
        if norm and not rel.startswith(norm):
            continue
        local = rel[len(norm) :] if norm else rel
        name = local.rsplit("/", 1)[-1].lower()
        if name == "package.blood":
            has_pkg = True
        elif name == "workspace.blood":
            has_ws = True
    return has_pkg, has_ws


def is_valid_blood_project(
    stats: dict,
    has_pkg: bool,
    has_ws: bool,
    is_official_subpath: bool,
    min_blood_pct: float = DEFAULT_MIN_BLOOD_PCT,
) -> bool:
    if is_official_subpath:
        return int(stats.get("blood_files") or 0) >= 1
    files = int(stats.get("blood_files") or 0)
    pct = float(stats.get("blood_pct") or 0.0)
    # Require a minimum Blood byte share even when package.blood/workspace.blood exists
    # so large polyglot repos with a small Blood experiment stay out of the radar.
    if has_pkg or has_ws:
        return files >= MIN_BLOOD_FILES and pct >= min_blood_pct
    return files >= MIN_BLOOD_FILES and pct >= min_blood_pct


def build_record(
    slug: str,
    subpath: str,
    sources: list[str],
    meta: dict,
    stats: dict,
    has_pkg: bool,
    has_ws: bool,
    tree_truncated: bool,
    verified_orgs: set[str],
    snapshot: str,
) -> dict:
    owner = slug.split("/")[0].lower()
    license_obj = meta.get("license")
    spdx = ""
    if isinstance(license_obj, dict):
        raw_spdx = str(license_obj.get("spdx_id") or "")
        if raw_spdx and raw_spdx != "NOASSERTION":
            spdx = raw_spdx
    homepage = str(meta.get("homepage") or "").strip()
    if homepage and not homepage.startswith("https://"):
        homepage = ""
    desc = (
        str(meta.get("description") or "").strip().replace("\r", " ").replace("\n", " ")
    )
    if len(desc) > 280:
        desc = desc[:277].rstrip() + "..."
    topics = [
        str(t).strip().lower() for t in (meta.get("topics") or []) if str(t).strip()
    ][:12]
    item_id = subpath.rsplit("/", 1)[-1] if subpath else slug.split("/")[1]
    item_id = SAFE_ID_RE.sub("-", item_id.lower()).strip("._-")[:64]
    return {
        "id_hint": item_id,
        "repo": slug,
        "subpath": subpath,
        "repository": f"https://github.com/{slug}",
        "homepage": homepage,
        "description": desc,
        "license": spdx,
        "stars": int(meta.get("stargazers_count") or 0),
        "forks": int(meta.get("forks_count") or 0),
        "open_issues": int(meta.get("open_issues_count") or 0),
        "created_at": sm.iso_date(meta.get("created_at")),
        "pushed_at": sm.iso_date(meta.get("pushed_at")),
        "topics": topics,
        "official": owner in verified_orgs,
        "has_package_blood": has_pkg,
        "has_workspace_blood": has_ws,
        "blood_stats": stats,
        "tree_truncated": tree_truncated,
        "sources": sorted(sources),
        "discovered_at": snapshot,
        "review_status": "unreviewed",
    }


def toml_escape(value: str) -> str:
    return value.replace("\\", "\\\\").replace('"', '\\"')


def promote_entry(args: argparse.Namespace) -> int:
    target = args.promote.strip().strip("/")
    subpath = args.subpath.strip().strip("/")
    record: dict | None = None
    if DISCOVERED_PATH.exists():
        doc = json.loads(DISCOVERED_PATH.read_text(encoding="utf-8"))
        for item in doc.get("items") or []:
            if (
                item.get("repo", "").lower() == target.lower()
                and item.get("subpath", "").lower() == subpath.lower()
            ):
                record = item
                break
    if record is None:
        print(
            f"ERROR: {target} (subpath={subpath!r}) not found in {DISCOVERED_PATH}",
            file=sys.stderr,
        )
        return 1
    app_id = (args.id or record["id_hint"]).strip().lower()
    if not re.match(r"^[a-z0-9][a-z0-9._-]{0,63}$", app_id):
        print(f"ERROR: invalid app id {app_id!r}", file=sys.stderr)
        return 1
    out_path = APPS_DIR / f"{app_id}.toml"
    if out_path.exists():
        print(f"ERROR: {out_path} already exists", file=sys.stderr)
        return 1
    name = subpath.rsplit("/", 1)[-1] if subpath else record["repo"].split("/")[1]
    lines = [
        f'id = "{toml_escape(app_id)}"',
        f'name = "{toml_escape(name)}"',
        f'repository = "{toml_escape(record["repository"])}"',
    ]
    if subpath:
        lines.append(f'subpath = "{toml_escape(subpath)}"')
    if record.get("homepage"):
        lines.append(f'homepage = "{toml_escape(record["homepage"])}"')
    desc = (
        str(record.get("description") or name)
        .strip()
        .replace("\r", " ")
        .replace("\n", " ")
    )
    if len(desc) > 240:
        desc = desc[:237].rstrip() + "..."
    lines.extend(
        [
            f'category = "{args.category}"',
            f'kind = "{args.kind}"',
            f'description = "{toml_escape(desc)}"',
            f'license = "{toml_escape(record.get("license") or "")}"',
            f"stars = {int(record.get('stars') or 0)}",
            f"official = {'true' if record.get('official') else 'false'}",
            "gui = false",
            f'verified_source = "auto-discovered-{args.date}"',
            f'verified_at = "{args.date}"',
        ]
    )
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(
        f"OK: scaffolded {out_path.relative_to(ROOT)} (review category/kind/gui before committing)"
    )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Discover new Blood repos into registry/discovered.json."
    )
    parser.add_argument("--http-client", choices=("urllib", "curl"), default="urllib")
    parser.add_argument(
        "--date", default=dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")
    )
    parser.add_argument("--max-repos", type=int, default=500)
    parser.add_argument(
        "--min-blood-pct",
        type=float,
        default=DEFAULT_MIN_BLOOD_PCT,
        help="Minimum Blood source-byte percentage required for automatic radar listing.",
    )
    parser.add_argument(
        "--promote",
        default="",
        help="Scaffold registry/apps/<id>.toml from discovered.json.",
    )
    parser.add_argument(
        "--subpath", default="", help="Optional subpath when promoting a monorepo app."
    )
    parser.add_argument(
        "--id", default="", help="Override app id when using --promote."
    )
    parser.add_argument("--category", choices=ALLOWED_CATEGORIES, default="development")
    parser.add_argument("--kind", choices=ALLOWED_KINDS, default="tool")
    args = parser.parse_args()

    if not re.match(r"^\d{4}-\d{2}-\d{2}$", args.date):
        print(f"ERROR: invalid --date {args.date!r}", file=sys.stderr)
        return 1
    if not (0.0 <= args.min_blood_pct <= 100.0):
        print(f"ERROR: invalid --min-blood-pct {args.min_blood_pct!r}", file=sys.stderr)
        return 1
    if args.promote:
        return promote_entry(args)

    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or None
    known_exact, known_full = load_known_and_ignored()
    verified_orgs = load_verified_orgs()
    existing: dict[str, dict] = {}
    if DISCOVERED_PATH.exists():
        old = json.loads(DISCOVERED_PATH.read_text(encoding="utf-8"))
        for item in old.get("items") or []:
            key = (
                f"{item['repo'].lower()}#{item.get('subpath', '').lower()}"
                if item.get("subpath")
                else item["repo"].lower()
            )
            existing[key] = item

    cands, hints, ok_sources = collect_candidates(token, args.http_client)
    if ok_sources == 0:
        print("ERROR: all discovery sources failed", file=sys.stderr)
        return 1

    # Filter already-known / ignored entries before hitting per-repo API endpoints.
    pending: list[tuple[str, dict]] = []
    for key, cand in cands.items():
        if key in known_exact:
            continue
        if not cand["subpath"] and cand["repo"].lower() in known_full:
            continue
        pending.append((key, cand))

    pending.sort(
        key=lambda kv: (
            not kv[1]["subpath"],
            -int((hints.get(kv[1]["repo"].lower()) or {}).get("stargazers_count") or 0),
            -len(kv[1]["sources"]),
            kv[0],
        )
    )
    if len(pending) > args.max_repos:
        pending = pending[: args.max_repos]

    unique_repos = sorted({cand["repo"] for _, cand in pending})
    meta_cache: dict[str, dict | None] = {}
    tree_cache: dict[str, tuple[list[dict], bool] | None] = {}

    def fetch_repo_bundle(
        slug: str,
    ) -> tuple[str, dict | None, tuple[list[dict], bool] | None]:
        lslug = slug.lower()
        meta = hints.get(lslug)
        if meta is None or "license" not in meta:
            mcode, mdata = sm.fetch_json(
                f"https://api.github.com/repos/{slug}", token, args.http_client
            )
            meta = mdata if (mcode == 200 and isinstance(mdata, dict)) else None
        if (
            meta is None
            or meta.get("archived")
            or meta.get("fork")
            or meta.get("disabled")
        ):
            return lslug, meta, None
        branch = str(meta.get("default_branch") or "main")
        tcode, tdata = sm.fetch_json(
            f"https://api.github.com/repos/{slug}/git/trees/{branch}?recursive=1",
            token,
            args.http_client,
        )
        if (
            tcode == 200
            and isinstance(tdata, dict)
            and isinstance(tdata.get("tree"), list)
        ):
            return lslug, meta, (tdata["tree"], bool(tdata.get("truncated", False)))
        return lslug, meta, None

    with ThreadPoolExecutor(max_workers=6) as pool:
        for lslug, meta, tree_pair in pool.map(fetch_repo_bundle, unique_repos):
            meta_cache[lslug] = meta
            tree_cache[lslug] = tree_pair

    items: list[dict] = []
    skipped_noise = 0
    errors = 0

    for key, cand in pending:
        slug = cand["repo"]
        lslug = slug.lower()
        sub = cand["subpath"]
        meta = meta_cache.get(lslug)
        if meta is None:
            errors += 1
            prev = existing.get(key)
            if prev and is_valid_blood_project(
                prev.get("blood_stats") or {},
                bool(prev.get("has_package_blood")),
                bool(prev.get("has_workspace_blood")),
                bool(sub and lslug == "anomalyco/blood"),
                args.min_blood_pct,
            ):
                items.append(prev)
            continue
        if meta.get("archived") or meta.get("fork") or meta.get("disabled"):
            continue
        tree_pair = tree_cache.get(lslug)
        if tree_pair is None:
            errors += 1
            prev = existing.get(key)
            if prev and is_valid_blood_project(
                prev.get("blood_stats") or {},
                bool(prev.get("has_package_blood")),
                bool(prev.get("has_workspace_blood")),
                bool(sub and lslug == "anomalyco/blood"),
                args.min_blood_pct,
            ):
                items.append(prev)
            continue
        tree_items, truncated = tree_pair
        stats = sm.compute_blood_stats(tree_items, sub)
        has_pkg, has_ws = tree_flags(tree_items, sub)
        if not is_valid_blood_project(
            stats,
            has_pkg,
            has_ws,
            bool(sub and lslug == "anomalyco/blood"),
            args.min_blood_pct,
        ):
            skipped_noise += 1
            continue
        items.append(
            build_record(
                slug,
                sub,
                list(cand["sources"]),
                meta,
                stats,
                has_pkg,
                has_ws,
                truncated,
                verified_orgs,
                args.date,
            )
        )

    items.sort(
        key=lambda r: (
            not r["official"],
            -r["stars"],
            -len(r["sources"]),
            r["repo"].lower(),
            r["subpath"].lower(),
        )
    )
    doc = {
        "schema": 1,
        "snapshot": args.date,
        "review_status": "unreviewed",
        "min_blood_pct": args.min_blood_pct,
        "min_blood_files": MIN_BLOOD_FILES,
        "sources": [
            "anomalyco/blood/apps",
            "org:anomalyco",
            *AWESOME_REPOS,
            *[f"topic:{t}" for t in SEARCH_TOPICS],
            *[f"recent:{t}" for t in RECENT_SEARCH_TOPICS],
            *[tag for tag, _ in SEARCH_PHRASES],
            *[tag for tag, _ in SEARCH_CODE],
        ],
        "counts": {
            "discovered": len(items),
            "official_unlisted": sum(1 for r in items if r["official"]),
            "community_unlisted": sum(1 for r in items if not r["official"]),
            "skipped_below_threshold": skipped_noise,
        },
        "items": items,
    }
    DISCOVERED_PATH.write_text(
        json.dumps(doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(
        f"OK: discovered {len(items)} unlisted Blood projects "
        f"({doc['counts']['official_unlisted']} official, {doc['counts']['community_unlisted']} community; "
        f"sources_ok={ok_sources}, skipped_noise={skipped_noise}, errors={errors})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
