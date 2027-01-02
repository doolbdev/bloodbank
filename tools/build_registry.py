#!/usr/bin/env python3
"""Validate BloodBank declarative TOML manifests and generate static JSON APIs and badges."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
import tomllib
from pathlib import Path
from xml.sax.saxutils import escape as xml_escape

sys.path.insert(0, str(Path(__file__).resolve().parent))
import render_embeds as embeds  # noqa: E402
import render_sheet_embeds as sheet_embeds  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
REGISTRY_DIR = ROOT / "registry"
APPS_DIR = REGISTRY_DIR / "apps"
ORGS_PATH = REGISTRY_DIR / "orgs.toml"
METRICS_PATH = REGISTRY_DIR / "metrics.json"
HISTORY_DIR = REGISTRY_DIR / "history"
DISCOVERED_PATH = REGISTRY_DIR / "discovered.json"
SITE_DIR = ROOT / "site"
API_DIR = SITE_DIR / "api" / "v1"
BADGE_DIR = SITE_DIR / "badge"
BADGE_APPS_DIR = BADGE_DIR / "apps"
BADGE_PILL_DIR = BADGE_DIR / "pill"
BADGE_PURITY_DIR = BADGE_DIR / "purity"
BADGE_STARS_DIR = BADGE_DIR / "stars"
BADGE_SPECIMEN_DIR = BADGE_DIR / "specimen"
BADGE_PULSE_DIR = BADGE_DIR / "pulse"
BADGE_VIAL_DIR = BADGE_DIR / "vial"
BADGE_TICKET_DIR = BADGE_DIR / "ticket"

ID_RE = re.compile(r"^[a-z0-9][a-z0-9._-]{0,63}$")
HTTPS_GH_RE = re.compile(r"^https://github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)$")
HTTPS_RE = re.compile(r"^https://[^\s]+$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

ALLOWED_CATEGORIES = {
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
}
ALLOWED_KINDS = {"application", "library", "framework", "tool"}
ALLOWED_RELATIONS = {"direct", "partial", "similar"}
ALLOWED_PLATFORMS = {"linux", "macos", "windows", "ios", "android", "web"}
REQUIRED_APP_FIELDS = {"id", "name", "repository", "category", "kind", "description"}
ALLOWED_APP_FIELDS = REQUIRED_APP_FIELDS | {
    "subpath",
    "homepage",
    "license",
    "stars",
    "official",
    "gui",
    "binaries",
    "platforms",
    "features",
    "keywords",
    "alternatives_to",
    "sha256",
    "verified_source",
    "verified_at",
    "added_at",
}

REQUIRED_ORG_FIELDS = {"id", "name", "github", "url", "verified", "kind"}
ALLOWED_ORG_FIELDS = REQUIRED_ORG_FIELDS | {
    "verified_source",
    "verified_at",
    "verification_method",
}

BADGE_PALETTES = {
    "dark": {
        "bg": "#0A0A0A",
        "pill": "#141312",
        "border": "#343230",
        "accent": "#DC1F3A",
        "fg": "#F2F2F2",
        "muted": "#A8A195",
        "warm": "#D1BC8C",
        "emblem_fg": "#F5F7FA",
    },
    "light": {
        "bg": "#FAF8F6",
        "pill": "#EFECE7",
        "border": "#D2CCC4",
        "accent": "#A9162B",
        "fg": "#141211",
        "muted": "#5A544E",
        "warm": "#7A5C38",
        "emblem_fg": "#FAF8F6",
    },
}


def load_toml(path: Path) -> dict:
    with path.open("rb") as fh:
        return tomllib.load(fh)


def parse_date(raw: str) -> dt.date | None:
    if not raw or not DATE_RE.match(raw):
        return None
    try:
        return dt.date.fromisoformat(raw)
    except ValueError:
        return None


def validate_orgs() -> tuple[list[dict], dict[str, dict], list[str]]:
    if not ORGS_PATH.exists():
        return [], {}, []
    data = load_toml(ORGS_PATH)
    items = data.get("org", [])
    if not isinstance(items, list):
        return [], {}, ["orgs.toml: expected [[org]] list"]

    errors: list[str] = []
    out: list[dict] = []
    by_id: dict[str, dict] = {}
    for idx, entry in enumerate(items):
        if not isinstance(entry, dict):
            errors.append(f"orgs.toml[{idx}]: entry must be a table")
            continue
        unknown = set(entry.keys()) - ALLOWED_ORG_FIELDS
        if unknown:
            errors.append(f"orgs.toml[{idx}]: unknown fields {sorted(unknown)}")
        missing = REQUIRED_ORG_FIELDS - set(entry.keys())
        if missing:
            errors.append(f"orgs.toml[{idx}]: missing fields {sorted(missing)}")
            continue
        org_id = str(entry["id"]).strip().lower()
        if not ID_RE.match(org_id):
            errors.append(f"orgs.toml[{idx}]: invalid id {org_id!r}")
            continue
        if org_id in by_id:
            errors.append(f"orgs.toml: duplicate org id {org_id!r}")
            continue
        url = str(entry["url"]).strip()
        if not HTTPS_RE.match(url):
            errors.append(f"orgs.toml[{org_id}]: url must be https://")
            continue
        verified_at = str(entry.get("verified_at", "")).strip()
        if verified_at and not DATE_RE.match(verified_at):
            errors.append(f"orgs.toml[{org_id}]: verified_at must be YYYY-MM-DD")
        record = {
            "id": org_id,
            "name": str(entry["name"]).strip(),
            "github": str(entry["github"]).strip(),
            "url": url,
            "verified": bool(entry["verified"]),
            "kind": str(entry["kind"]).strip(),
            "verified_source": str(entry.get("verified_source", "")).strip(),
            "verified_at": verified_at,
            "verification_method": str(entry.get("verification_method", "")).strip(),
        }
        out.append(record)
        by_id[org_id] = record

    out.sort(key=lambda o: (not o["verified"], o["id"]))
    return out, by_id, errors


def load_metrics() -> tuple[str, dict[str, dict]]:
    if not METRICS_PATH.exists():
        return "", {}
    data = json.loads(METRICS_PATH.read_text(encoding="utf-8"))
    snap = str(data.get("snapshot") or "")
    repos = data.get("repos")
    if not isinstance(repos, dict):
        return snap, {}
    return snap, {str(k).lower(): v for k, v in repos.items() if isinstance(v, dict)}


def load_history() -> list[tuple[dt.date, dict[str, int]]]:
    if not HISTORY_DIR.exists():
        return []
    snapshots: list[tuple[dt.date, dict[str, int]]] = []
    for path in sorted(HISTORY_DIR.glob("*.json")):
        d = parse_date(path.stem)
        if d is None:
            continue
        try:
            doc = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            continue
        repos = doc.get("repos")
        if isinstance(repos, dict):
            snapshots.append(
                (
                    d,
                    {
                        str(k).lower(): int(v)
                        for k, v in repos.items()
                        if isinstance(v, (int, float))
                    },
                )
            )
    snapshots.sort(key=lambda pair: pair[0])
    return snapshots


def delta_for_repo(
    repo_key: str,
    current_stars: int,
    ref_date: dt.date,
    days: int,
    history: list[tuple[dt.date, dict[str, int]]],
) -> tuple[int | None, bool]:
    cutoff = ref_date - dt.timedelta(days=days)
    candidates = [
        (d, repos[repo_key])
        for d, repos in history
        if d <= cutoff and repo_key in repos
    ]
    if not candidates:
        return None, False
    # Use the snapshot closest to the cutoff (latest snapshot <= cutoff).
    _, base_stars = candidates[-1]
    return current_stars - base_stars, True


def validate_incumbents(data: dict) -> tuple[list[dict], list[str]]:
    errors: list[str] = []
    seen: set[str] = set()
    items = data.get("incumbent", [])
    if not isinstance(items, list) or not items:
        return [], ["incumbents.toml: expected non-empty [[incumbent]] list"]
    out: list[dict] = []
    for idx, entry in enumerate(items):
        if not isinstance(entry, dict):
            errors.append(f"incumbents.toml[{idx}]: entry must be a table")
            continue
        inc_id = entry.get("id", "")
        if not isinstance(inc_id, str) or not ID_RE.match(inc_id):
            errors.append(f"incumbents.toml[{idx}]: invalid id {inc_id!r}")
            continue
        if inc_id in seen:
            errors.append(f"incumbents.toml: duplicate id {inc_id!r}")
            continue
        seen.add(inc_id)
        name = entry.get("name", "")
        if not isinstance(name, str) or not name.strip():
            errors.append(f"incumbents.toml[{inc_id}]: missing name")
            continue
        out.append(
            {
                "id": inc_id,
                "name": name.strip(),
                "aliases": list(entry.get("aliases", [])),
                "commands": list(entry.get("commands", [])),
            }
        )
    out.sort(key=lambda x: x["id"])
    return out, errors


def validate_features(
    data: dict, incumbent_tokens: set[str]
) -> tuple[list[dict], list[str]]:
    errors: list[str] = []
    seen: set[str] = set()
    items = data.get("feature", [])
    if not isinstance(items, list) or not items:
        return [], ["features.toml: expected non-empty [[feature]] list"]
    out: list[dict] = []
    for idx, entry in enumerate(items):
        if not isinstance(entry, dict):
            errors.append(f"features.toml[{idx}]: entry must be a table")
            continue
        feat_id = entry.get("id", "")
        if not isinstance(feat_id, str) or not ID_RE.match(feat_id):
            errors.append(f"features.toml[{idx}]: invalid id {feat_id!r}")
            continue
        if feat_id in seen:
            errors.append(f"features.toml: duplicate id {feat_id!r}")
            continue
        seen.add(feat_id)
        desc = entry.get("description", "")
        if (
            not isinstance(desc, str)
            or not desc.strip()
            or "\n" in desc
            or len(desc) > 240
        ):
            errors.append(
                f"features.toml[{feat_id}]: description must be 1..240 single-line chars"
            )
            continue
        aliases = list(entry.get("aliases", []))
        for alias in aliases:
            if alias.lower() in incumbent_tokens:
                errors.append(
                    f"features.toml[{feat_id}]: alias {alias!r} collides with an incumbent token"
                )
        out.append(
            {
                "id": feat_id,
                "name": str(entry.get("name", "")).strip(),
                "aliases": aliases,
                "description": desc.strip(),
            }
        )
    out.sort(key=lambda x: x["id"])
    return out, errors


def validate_apps(
    incumbent_ids: set[str],
    feature_ids: set[str],
    blocked_ids: set[str],
    orgs_by_id: dict[str, dict],
    metrics_repos: dict[str, dict],
) -> tuple[list[dict], list[str]]:
    errors: list[str] = []
    apps: list[dict] = []
    seen_ids: set[str] = set()
    if not APPS_DIR.exists():
        return [], [f"missing apps directory: {APPS_DIR}"]

    for path in sorted(APPS_DIR.glob("*.toml")):
        data = load_toml(path)
        unknown = set(data.keys()) - ALLOWED_APP_FIELDS
        if unknown:
            errors.append(f"{path.name}: unknown fields {sorted(unknown)}")
        missing = REQUIRED_APP_FIELDS - set(data.keys())
        if missing:
            errors.append(f"{path.name}: missing required fields {sorted(missing)}")
            continue

        app_id = data["id"]
        if not isinstance(app_id, str) or not ID_RE.match(app_id):
            errors.append(f"{path.name}: invalid id {app_id!r}")
            continue
        if app_id != path.stem:
            errors.append(
                f"{path.name}: id {app_id!r} does not match filename stem {path.stem!r}"
            )
        if app_id in seen_ids:
            errors.append(f"{path.name}: duplicate app id {app_id!r}")
            continue
        seen_ids.add(app_id)

        repo = data["repository"]
        gh_match = HTTPS_GH_RE.match(repo) if isinstance(repo, str) else None
        if not gh_match:
            errors.append(
                f"{path.name}: repository must match https://github.com/owner/repo"
            )
            continue
        owner_raw, repo_raw = gh_match.group(1), gh_match.group(2)
        owner_key = owner_raw.lower()
        repo_key = f"{owner_raw}/{repo_raw}".lower()

        cat = data["category"]
        if cat not in ALLOWED_CATEGORIES:
            errors.append(f"{path.name}: invalid category {cat!r}")
        kind = data["kind"]
        if kind not in ALLOWED_KINDS:
            errors.append(f"{path.name}: invalid kind {kind!r}")
        desc = data["description"]
        if (
            not isinstance(desc, str)
            or not desc.strip()
            or "\n" in desc
            or len(desc) > 240
        ):
            errors.append(f"{path.name}: description must be 1..240 single-line chars")

        homepage = data.get("homepage", "")
        if homepage and (not isinstance(homepage, str) or not HTTPS_RE.match(homepage)):
            errors.append(f"{path.name}: homepage must be https:// URL")

        platforms = list(data.get("platforms", []))
        bad_plat = set(platforms) - ALLOWED_PLATFORMS
        if bad_plat:
            errors.append(f"{path.name}: invalid platforms {sorted(bad_plat)}")

        features = list(data.get("features", []))
        bad_feat = set(features) - feature_ids
        if bad_feat:
            errors.append(f"{path.name}: unknown feature ids {sorted(bad_feat)}")

        keywords = list(data.get("keywords", []))
        if len(keywords) > 12:
            errors.append(f"{path.name}: max 12 keywords allowed")

        replaces: list[dict] = []
        for alt in data.get("alternatives_to", []):
            if not isinstance(alt, dict):
                errors.append(f"{path.name}: alternatives_to entries must be tables")
                continue
            alt_id = alt.get("id", "")
            rel = alt.get("relation", "")
            if alt_id not in incumbent_ids:
                errors.append(f"{path.name}: unknown incumbent id {alt_id!r}")
            if rel not in ALLOWED_RELATIONS:
                errors.append(f"{path.name}: invalid relation {rel!r} for {alt_id!r}")
            replaces.append(
                {
                    "id": alt_id,
                    "relation": rel,
                    "note": str(alt.get("note", "")).strip(),
                }
            )

        verified_at = str(data.get("verified_at", "")).strip()
        if verified_at and not DATE_RE.match(verified_at):
            errors.append(f"{path.name}: verified_at must be YYYY-MM-DD")
        added_at = str(data.get("added_at", "")).strip() or verified_at
        if added_at and not DATE_RE.match(added_at):
            errors.append(f"{path.name}: added_at must be YYYY-MM-DD")

        manifest_stars = data.get("stars", 0)
        if not isinstance(manifest_stars, int) or manifest_stars < 0:
            errors.append(f"{path.name}: stars must be a non-negative integer")
            manifest_stars = 0

        if app_id in blocked_ids:
            continue

        subpath = str(data.get("subpath", "")).strip()
        is_monorepo_subpath = bool(subpath)
        repo_metrics = metrics_repos.get(repo_key, {})
        if is_monorepo_subpath:
            # Never attribute monorepo stars as individual sub-app stars.
            stars = 0
            monorepo_stars = int(repo_metrics.get("stars", 0)) if repo_metrics else 0
        else:
            stars = (
                int(repo_metrics.get("stars", manifest_stars))
                if repo_metrics
                else manifest_stars
            )
            monorepo_stars = 0

        org_record = orgs_by_id.get(owner_key)
        if org_record:
            org_summary = {
                "id": org_record["id"],
                "name": org_record["name"],
                "url": org_record["url"],
                "verified": org_record["verified"],
                "kind": org_record["kind"],
            }
        else:
            org_summary = {
                "id": owner_key,
                "name": owner_raw,
                "url": f"https://github.com/{owner_raw}",
                "verified": False,
                "kind": "community",
            }

        raw_bstats = None
        if is_monorepo_subpath:
            sub_map = repo_metrics.get("subpaths") or {}
            if isinstance(sub_map, dict):
                raw_bstats = sub_map.get(subpath.strip("/"))
        elif isinstance(repo_metrics.get("blood_stats"), dict):
            raw_bstats = repo_metrics.get("blood_stats")
        blood_pct = (
            float(raw_bstats["blood_pct"])
            if isinstance(raw_bstats, dict) and raw_bstats.get("blood_pct") is not None
            else None
        )
        blood_files = (
            int(raw_bstats.get("blood_files", 0))
            if isinstance(raw_bstats, dict)
            else None
        )
        code_files = (
            int(raw_bstats.get("code_files", 0))
            if isinstance(raw_bstats, dict)
            else None
        )
        blood_method = "github-tree-source-bytes" if blood_pct is not None else ""

        page_url = f"{repo}/tree/dev/{subpath}" if subpath else repo
        apps.append(
            {
                "id": app_id,
                "name": str(data["name"]).strip(),
                "repository": repo,
                "repo_key": repo_key,
                "subpath": subpath,
                "is_monorepo_subpath": is_monorepo_subpath,
                "url": page_url,
                "homepage": homepage,
                "category": cat,
                "kind": kind,
                "description": desc.strip(),
                "license": str(data.get("license", "")).strip()
                or str(repo_metrics.get("license", "")),
                "stars": stars,
                "monorepo_stars": monorepo_stars,
                "stars_delta_7d": None,
                "stars_delta_30d": None,
                "blood_pct": blood_pct,
                "blood_files": blood_files,
                "code_files": code_files,
                "blood_method": blood_method,
                "official": bool(data.get("official", False)),
                "org": org_summary,
                "gui": bool(data.get("gui", False)),
                "binaries": list(data.get("binaries", [])),
                "platforms": platforms,
                "features": sorted(set(features)),
                "keywords": keywords,
                "replaces": replaces,
                "checksum_verified": bool(data.get("sha256")),
                "verified_source": str(data.get("verified_source", "")).strip(),
                "verified_at": verified_at,
                "added_at": added_at,
                "repo_created_at": str(repo_metrics.get("created_at", "")),
                "pushed_at": str(repo_metrics.get("pushed_at", "")),
                "latest_release_tag": str(repo_metrics.get("latest_release_tag", "")),
                "latest_release_at": str(repo_metrics.get("latest_release_at", "")),
                "archived": bool(repo_metrics.get("archived", False)),
                "overall_rank": None,
                "category_rank": None,
                "badge_tag": "LISTED ON BLOODBANK",
            }
        )

    apps.sort(key=lambda a: (-a["stars"], not a["org"]["verified"], a["id"]))
    return apps, errors


def short_num(value: int) -> str:
    if value >= 1000:
        formatted = f"{value / 1000:.1f}"
        if formatted.endswith(".0"):
            formatted = formatted[:-2]
        return f"{formatted}k"
    return str(value)


def truncate_text(text: str, limit: int) -> str:
    if len(text) <= limit:
        return text
    return text[: max(1, limit - 1)].rstrip() + "…"


def render_store_badge(n_apps: int, theme: str) -> str:
    p = BADGE_PALETTES[theme]
    label = xml_escape(f"{n_apps} APPS")
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="260" height="56" viewBox="0 0 260 56" '
        f'role="img" aria-label="Discover on BloodBank — {n_apps} verified Blood apps">\n'
        f"  <title>Discover on BloodBank ({n_apps} apps)</title>\n"
        f'  <rect x="0.75" y="0.75" width="258.5" height="54.5" rx="8" fill="{p["bg"]}" stroke="{p["accent"]}" stroke-width="1.5"/>\n'
        f'  <rect x="10" y="10" width="36" height="36" rx="6" fill="{p["accent"]}"/>\n'
        f'  <path d="M28 17.5C28 17.5 36 27.2 36 32.2A8 8 0 0 1 20 32.2C20 27.2 28 17.5 28 17.5Z" fill="{p["emblem_fg"]}"/>\n'
        f'  <text x="56" y="23" fill="{p["muted"]}" font-family="ui-monospace,Menlo,Consolas,monospace" font-size="9.5" font-weight="700" letter-spacing="0.09em">DISCOVER ON</text>\n'
        f'  <text x="56" y="40" fill="{p["fg"]}" font-family="ui-monospace,Menlo,Consolas,monospace" font-size="16" font-weight="800" letter-spacing="0.04em">BLOODBANK</text>\n'
        f'  <rect x="180" y="13" width="68" height="30" rx="5" fill="{p["pill"]}" stroke="{p["border"]}" stroke-width="1"/>\n'
        f'  <text x="214" y="32" text-anchor="middle" fill="{p["warm"]}" font-family="ui-monospace,Menlo,Consolas,monospace" font-size="11" font-weight="700">{label}</text>\n'
        f"</svg>\n"
    )


def render_app_badge(app: dict, theme: str) -> str:
    p = BADGE_PALETTES[theme]
    eyebrow = xml_escape(truncate_text(app["badge_tag"], 32))
    title = xml_escape(truncate_text(app["name"], 18))
    verified = bool(app["org"]["verified"])
    is_top = app["category_rank"] == 1 and app["stars"] > 0
    stroke = p["accent"] if (is_top or verified) else p["border"]

    if not app["is_monorepo_subpath"] and app["stars"] > 0:
        right_top = "STARS"
        right_bot = f"★ {short_num(app['stars'])}"
        right_color = p["warm"]
        right_aria = f"{app['stars']} stars"
    elif verified:
        right_top = "VERIFIED"
        right_bot = "ORG ✓"
        right_color = p["accent"]
        right_aria = f"verified {app['org']['name']}"
    elif app["category_rank"] is not None:
        right_top = "RANK"
        right_bot = f"#{app['category_rank']}"
        right_color = p["fg"]
        right_aria = f"rank {app['category_rank']}"
    else:
        right_top = "CATALOG"
        right_bot = "BLOOD"
        right_color = p["muted"]
        right_aria = "listed on BloodBank"

    aria = xml_escape(f"{app['name']} — {app['badge_tag']} ({right_aria})")
    check_svg = ""
    if verified:
        check_svg = (
            f'  <circle cx="232" cy="34" r="6" fill="{p["accent"]}"/>\n'
            f'  <path d="M229.2 34L231.2 36L235 32.1" fill="none" stroke="{p["emblem_fg"]}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>\n'
        )

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="328" height="56" viewBox="0 0 328 56" '
        f'role="img" aria-label="{aria}">\n'
        f"  <title>{aria}</title>\n"
        f'  <rect x="0.75" y="0.75" width="326.5" height="54.5" rx="8" fill="{p["bg"]}" stroke="{stroke}" stroke-width="1.5"/>\n'
        f'  <rect x="10" y="10" width="36" height="36" rx="6" fill="{p["accent"]}"/>\n'
        f'  <path d="M28 17.5C28 17.5 36 27.2 36 32.2A8 8 0 0 1 20 32.2C20 27.2 28 17.5 28 17.5Z" fill="{p["emblem_fg"]}"/>\n'
        f'  <text x="56" y="23" fill="{p["muted"]}" font-family="ui-monospace,Menlo,Consolas,monospace" font-size="9" font-weight="700" letter-spacing="0.06em">{eyebrow}</text>\n'
        f'  <text x="56" y="40" fill="{p["fg"]}" font-family="ui-monospace,Menlo,Consolas,monospace" font-size="14.5" font-weight="800">{title}</text>\n'
        f"{check_svg}"
        f'  <rect x="246" y="9" width="72" height="38" rx="5" fill="{p["pill"]}" stroke="{p["border"]}" stroke-width="1"/>\n'
        f'  <text x="282" y="24" text-anchor="middle" fill="{p["muted"]}" font-family="ui-monospace,Menlo,Consolas,monospace" font-size="8" font-weight="700" letter-spacing="0.07em">{xml_escape(right_top)}</text>\n'
        f'  <text x="282" y="39" text-anchor="middle" fill="{right_color}" font-family="ui-monospace,Menlo,Consolas,monospace" font-size="12" font-weight="800">{xml_escape(right_bot)}</text>\n'
        f"</svg>\n"
    )


def enrich_rankings(
    apps: list[dict],
    snapshot: str,
    history: list[tuple[dt.date, dict[str, int]]],
) -> dict:
    ref_date = parse_date(snapshot) or dt.date.today()
    year_prefix = str(ref_date.year)

    standalone = [a for a in apps if not a["is_monorepo_subpath"]]
    standalone.sort(key=lambda a: (-a["stars"], a["id"]))
    for idx, app in enumerate(standalone, start=1):
        app["overall_rank"] = idx

    by_cat: dict[str, list[dict]] = {}
    for app in standalone:
        by_cat.setdefault(app["category"], []).append(app)
    top_by_category: dict[str, list[dict]] = {}
    for cat, items in sorted(by_cat.items()):
        items.sort(key=lambda a: (-a["stars"], a["id"]))
        for idx, app in enumerate(items, start=1):
            app["category_rank"] = idx
        top_by_category[cat] = [
            {
                "id": a["id"],
                "name": a["name"],
                "stars": a["stars"],
                "rank": a["category_rank"],
            }
            for a in items[:5]
        ]

    has_7d_global = False
    has_30d_global = False
    for app in apps:
        if not app["is_monorepo_subpath"]:
            d7, ok7 = delta_for_repo(
                app["repo_key"], app["stars"], ref_date, 7, history
            )
            d30, ok30 = delta_for_repo(
                app["repo_key"], app["stars"], ref_date, 30, history
            )
            app["stars_delta_7d"] = d7
            app["stars_delta_30d"] = d30
            has_7d_global = has_7d_global or ok7
            has_30d_global = has_30d_global or ok30

        added = parse_date(app["added_at"])
        is_new_week = bool(added and (ref_date - added).days <= 7)
        if app["org"]["verified"] and app["is_monorepo_subpath"]:
            app["badge_tag"] = f"BLOODBANK · {app['org']['name'].upper()}"
        elif (
            app["category_rank"] is not None
            and app["category_rank"] <= 3
            and app["stars"] > 0
        ):
            app["badge_tag"] = (
                f"BLOODBANK · #{app['category_rank']} IN {app['category'].upper()}"
            )
        elif is_new_week:
            app["badge_tag"] = "BLOODBANK · NEW"
        elif isinstance(app["stars_delta_7d"], int) and app["stars_delta_7d"] >= 5:
            app["badge_tag"] = f"BLOODBANK · +{app['stars_delta_7d']} 7D"
        elif app["org"]["verified"]:
            app["badge_tag"] = f"BLOODBANK · {app['org']['name'].upper()}"
        else:
            app["badge_tag"] = "LISTED ON BLOODBANK"

    def compact(a: dict, extra: dict | None = None) -> dict:
        row = {
            "id": a["id"],
            "name": a["name"],
            "category": a["category"],
            "stars": a["stars"],
            "blood_pct": a["blood_pct"],
            "platforms": a["platforms"],
            "is_monorepo_subpath": a["is_monorepo_subpath"],
            "org": a["org"],
            "added_at": a["added_at"],
            "repo_created_at": a["repo_created_at"],
            "category_rank": a["category_rank"],
            "badge_tag": a["badge_tag"],
        }
        if extra:
            row.update(extra)
        return row

    new_week = sorted(
        [
            a
            for a in apps
            if (d := parse_date(a["added_at"])) and 0 <= (ref_date - d).days <= 7
        ],
        key=lambda a: (a["added_at"], a["repo_created_at"], a["stars"], a["id"]),
        reverse=True,
    )
    new_month = sorted(
        [
            a
            for a in apps
            if (d := parse_date(a["added_at"])) and 0 <= (ref_date - d).days <= 30
        ],
        key=lambda a: (a["added_at"], a["repo_created_at"], a["stars"], a["id"]),
        reverse=True,
    )
    rising_week = sorted(
        [
            a
            for a in standalone
            if isinstance(a["stars_delta_7d"], int) and a["stars_delta_7d"] > 0
        ],
        key=lambda a: (-a["stars_delta_7d"], -a["stars"], a["id"]),
    )
    rising_month = sorted(
        [
            a
            for a in standalone
            if isinstance(a["stars_delta_30d"], int) and a["stars_delta_30d"] > 0
        ],
        key=lambda a: (-a["stars_delta_30d"], -a["stars"], a["id"]),
    )
    current_year_prefix = f"{ref_date.year}-"
    current_year_apps = [
        a for a in standalone if a["repo_created_at"].startswith(current_year_prefix)
    ]
    if len(current_year_apps) >= 3:
        window_year = ref_date.year
    else:
        years = sorted(
            {
                int(a["repo_created_at"][:4])
                for a in standalone
                if len(a["repo_created_at"]) >= 4 and a["repo_created_at"][:4].isdigit()
            },
            reverse=True,
        )
        window_year = years[0] if years else ref_date.year
    year_prefix = f"{window_year}-"
    top_year = sorted(
        [a for a in standalone if a["repo_created_at"].startswith(year_prefix)],
        key=lambda a: (-a["stars"], a["id"]),
    )
    verified_org_apps = sorted(
        [a for a in apps if a["org"]["verified"]],
        key=lambda a: (a["is_monorepo_subpath"], -a["stars"], a["id"]),
    )

    return {
        "history_days": len(history),
        "window_year": window_year,
        "new_this_week": [compact(a) for a in new_week[:12]],
        "new_this_month": [compact(a) for a in new_month[:20]],
        "rising_week": {
            "ready": has_7d_global,
            "required_days": 7,
            "collected_days": len(history),
            "items": [
                compact(a, {"delta": a["stars_delta_7d"]}) for a in rising_week[:10]
            ],
        },
        "rising_month": {
            "ready": has_30d_global,
            "required_days": 30,
            "collected_days": len(history),
            "items": [
                compact(a, {"delta": a["stars_delta_30d"]}) for a in rising_month[:10]
            ],
        },
        "top_year": [compact(a) for a in top_year[:15]],
        "top_all_time": [compact(a) for a in standalone[:15]],
        "top_by_category": top_by_category,
        "verified_org_apps": [compact(a) for a in verified_org_apps],
    }


def load_discovered() -> tuple[str, list[dict], dict, list[str]]:
    if not DISCOVERED_PATH.exists():
        return "", [], {}, []
    data = json.loads(DISCOVERED_PATH.read_text(encoding="utf-8"))
    if data.get("schema") != 1 or not isinstance(data.get("items"), list):
        return "", [], {}, ["discovered.json: expected schema=1 and items list"]
    snapshot = str(data.get("snapshot") or "").strip()
    items = [item for item in data["items"] if isinstance(item, dict)]
    meta = {
        "min_blood_pct": data.get("min_blood_pct"),
        "min_blood_files": data.get("min_blood_files"),
        "skipped_below_threshold": (data.get("counts") or {}).get(
            "skipped_below_threshold"
        ),
    }
    return snapshot, items, meta, []


def build_stats_payload(
    apps: list[dict],
    discovered: list[dict],
    incumbents: list[dict],
    orgs: list[dict],
    history: list[tuple[dt.date, dict[str, int]]],
    snapshot: str,
    discovered_snapshot: str,
) -> dict:
    ref_date = parse_date(snapshot) or dt.date(2027, 1, 1)
    standalone = [a for a in apps if not a["is_monorepo_subpath"]]
    plat_counts: dict[str, int] = {}
    cat_counts: dict[str, int] = {}
    lic_counts: dict[str, int] = {}
    blood_pcts: list[float] = []
    recent_releases: list[dict] = []

    for app in apps:
        cat_counts[app["category"]] = cat_counts.get(app["category"], 0) + 1
        lic = app["license"] or "unspecified"
        lic_counts[lic] = lic_counts.get(lic, 0) + 1
        for plat in app["platforms"]:
            plat_counts[plat] = plat_counts.get(plat, 0) + 1
        if isinstance(app.get("blood_pct"), (int, float)):
            blood_pcts.append(float(app["blood_pct"]))
        rel_tag = app.get("latest_release_tag") or ""
        rel_at = app.get("latest_release_at") or ""
        if rel_tag and rel_at and not app["is_monorepo_subpath"]:
            recent_releases.append(
                {
                    "id": app["id"],
                    "name": app["name"],
                    "tag": rel_tag,
                    "released_at": rel_at,
                    "url": f"{app['repository']}/releases/tag/{rel_tag}",
                }
            )

    recent_releases.sort(key=lambda r: (r["released_at"], r["id"]), reverse=True)
    releases_14d = sum(
        1
        for r in recent_releases
        if (rd := parse_date(r["released_at"])) and 0 <= (ref_date - rd).days <= 14
    )
    blood_pcts.sort()
    median_pct = None
    avg_pct = None
    if blood_pcts:
        mid = len(blood_pcts) // 2
        if len(blood_pcts) % 2 == 1:
            median_pct = round(blood_pcts[mid], 1)
        else:
            median_pct = round((blood_pcts[mid - 1] + blood_pcts[mid]) / 2, 1)
        avg_pct = round(sum(blood_pcts) / len(blood_pcts), 1)

    return {
        "schema": 1,
        "snapshot": snapshot,
        "discovered_snapshot": discovered_snapshot or snapshot,
        "note": "Computed strictly from BloodBank curated manifests and unreviewed Radar snapshots. Monorepo sub-apps are excluded from star totals.",
        "counts": {
            "curated_apps": len(apps),
            "standalone_apps": len(standalone),
            "monorepo_subpath_apps": len(apps) - len(standalone),
            "verified_org_apps": sum(1 for a in apps if a["org"]["verified"]),
            "verified_orgs": sum(1 for o in orgs if o["verified"]),
            "curated_standalone_stars": sum(a["stars"] for a in standalone),
            "discovered_unlisted": len(discovered),
            "discovered_official_unlisted": sum(
                1 for d in discovered if d.get("official")
            ),
            "discovered_community_unlisted": sum(
                1 for d in discovered if not d.get("official")
            ),
            "discovered_with_package_blood": sum(
                1
                for d in discovered
                if d.get("has_package_blood") or d.get("has_workspace_blood")
            ),
            "total_tracked": len(apps) + len(discovered),
            "replaced_incumbents": sum(
                1 for inc in incumbents if inc.get("alternatives")
            ),
            "recent_releases_14d": releases_14d,
            "history_days": len(history),
        },
        "blood_purity": {
            "measured_apps": len(blood_pcts),
            "median_pct": median_pct,
            "avg_pct": avg_pct,
            "pure_90_plus": sum(1 for p in blood_pcts if p >= 90.0),
        },
        "platforms": [
            {"id": k, "apps": v}
            for k, v in sorted(plat_counts.items(), key=lambda kv: (-kv[1], kv[0]))
        ],
        "categories": [
            {"id": k, "apps": v}
            for k, v in sorted(cat_counts.items(), key=lambda kv: (-kv[1], kv[0]))
        ],
        "licenses": [
            {"id": k, "apps": v}
            for k, v in sorted(lic_counts.items(), key=lambda kv: (-kv[1], kv[0]))[:10]
        ],
        "recent_releases": recent_releases[:12],
    }


def rfc822_date(iso: str) -> str:
    d = parse_date(iso) or dt.date(2027, 1, 1)
    return dt.datetime(
        d.year, d.month, d.day, 0, 0, 0, tzinfo=dt.timezone.utc
    ).strftime("%a, %d %b %Y 00:00:00 +0000")


def build_rss_feed(apps: list[dict], snapshot: str) -> str:
    site_url = "https://bank.bloodpkgs.org"
    events: list[tuple[str, str, str, str, str, str]] = []
    for app in apps:
        added = app.get("added_at") or ""
        if added:
            events.append(
                (
                    added,
                    f"app:{app['id']}",
                    f"New app: {app['name']} ({app['category']})",
                    f"{site_url}/?app={app['id']}",
                    f"bloodbank:app:{app['id']}:{added}",
                    app["description"],
                )
            )
        rel_tag = app.get("latest_release_tag") or ""
        rel_at = app.get("latest_release_at") or ""
        if rel_tag and rel_at and not app["is_monorepo_subpath"]:
            events.append(
                (
                    rel_at,
                    f"rel:{app['id']}",
                    f"Release: {app['name']} {rel_tag}",
                    f"{app['repository']}/releases/tag/{rel_tag}",
                    f"bloodbank:rel:{app['id']}:{rel_tag}",
                    f"{app['name']} published {rel_tag}. {app['description']}",
                )
            )

    events.sort(key=lambda e: (e[0], e[1]), reverse=True)
    items_xml: list[str] = []
    for date_iso, _, title, link, guid, desc in events[:40]:
        items_xml.append(
            "    <item>\n"
            f"      <title>{xml_escape(title)}</title>\n"
            f"      <link>{xml_escape(link)}</link>\n"
            f'      <guid isPermaLink="false">{xml_escape(guid)}</guid>\n'
            f"      <pubDate>{rfc822_date(date_iso)}</pubDate>\n"
            f"      <description>{xml_escape(desc)}</description>\n"
            "    </item>"
        )

    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">\n'
        "  <channel>\n"
        "    <title>BloodBank: New Blood Apps and Releases</title>\n"
        f"    <link>{site_url}/</link>\n"
        "    <description>Open-source catalog of apps written in Blood: new listings and GitHub releases.</description>\n"
        "    <language>en</language>\n"
        f"    <lastBuildDate>{rfc822_date(snapshot)}</lastBuildDate>\n"
        f'    <atom:link href="{site_url}/feed.xml" rel="self" type="application/rss+xml"/>\n'
        + "\n".join(items_xml)
        + "\n  </channel>\n</rss>\n"
    )


def _chart_defs() -> str:
    return (
        "  <defs>\n"
        '    <pattern id="hatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
        '<line x1="0" y1="0" x2="0" y2="6" stroke="#0A0A0A" stroke-opacity="0.34" stroke-width="1.5"/></pattern>\n'
        '    <pattern id="void" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(-45)">'
        '<rect width="8" height="8" fill="#131211"/>'
        '<line x1="0" y1="0" x2="0" y2="8" stroke="#FFFFFF" stroke-opacity="0.08" stroke-width="1.2"/></pattern>\n'
        '    <linearGradient id="bar" x1="0" y1="0" x2="1" y2="0">'
        '<stop offset="0%" stop-color="#A9162B"/><stop offset="72%" stop-color="#DC1F3A"/>'
        '<stop offset="100%" stop-color="#F2435B"/></linearGradient>\n'
        "  </defs>\n"
    )


def render_bar_chart_svg(
    title: str,
    subtitle: str,
    rows: list[tuple[str, int, str]],
    footer_label: str = "",
    footer_segments: list[tuple[int, str]] | None = None,
) -> str:
    max_val = max((v for _, v, _ in rows), default=1) or 1
    top_y = 95
    row_h = 28
    bar_x = 176
    bar_w = 488
    body_h = top_y + len(rows) * row_h + (56 if footer_label else 26)
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 780 {body_h}" width="780" height="{body_h}" role="img" aria-label="{xml_escape(title)}">',
        _chart_defs().rstrip("\n"),
        f'  <rect width="780" height="{body_h}" rx="6" fill="#0A0A0A" stroke="#343230" stroke-width="1.5"/>',
        f'  <text x="32" y="38" fill="#F2F2F2" font-family="ui-monospace, Menlo, Consolas, monospace" font-size="16" font-weight="700">{xml_escape(title)}</text>',
        f'  <text x="32" y="62" fill="#A8A195" font-family="ui-monospace, Menlo, Consolas, monospace" font-size="12.5">{xml_escape(subtitle)}</text>',
        '  <line x1="32" y1="76" x2="748" y2="76" stroke="#343230" stroke-width="1"/>',
    ]
    for i, (label, val, right_text) in enumerate(rows):
        y = top_y + i * row_h
        w = max(4, round((val / max_val) * bar_w)) if val > 0 else 0
        lines.append(
            f'  <text x="32" y="{y + 12}" fill="#F2F2F2" font-family="ui-monospace, Menlo, Consolas, monospace" font-size="13">{xml_escape(truncate_text(label, 17))}</text>'
        )
        lines.append(
            f'  <rect x="{bar_x}" y="{y}" width="{bar_w}" height="15" rx="2" fill="url(#void)"/>'
        )
        if w > 0:
            lines.append(
                f'  <rect x="{bar_x}" y="{y}" width="{w}" height="15" rx="2" fill="url(#bar)"/>'
            )
            lines.append(
                f'  <rect x="{bar_x}" y="{y}" width="{w}" height="15" rx="2" fill="url(#hatch)"/>'
            )
        lines.append(
            f'  <text x="{bar_x + bar_w + 14}" y="{y + 12}" fill="#D1BC8C" font-family="ui-monospace, Menlo, Consolas, monospace" font-size="12.5" text-anchor="start">{xml_escape(right_text)}</text>'
        )
    if footer_label:
        fy = top_y + len(rows) * row_h + 24
        lines.append(
            f'  <text x="32" y="{fy}" fill="#A8A195" font-family="ui-monospace, Menlo, Consolas, monospace" font-size="11.5">{xml_escape(footer_label)}</text>'
        )
        if footer_segments:
            seg_total = sum(v for v, _ in footer_segments) or 1
            sx = 32
            sw_full = 716
            for v, col in footer_segments:
                sw = round((v / seg_total) * sw_full)
                if sw > 0:
                    lines.append(
                        f'  <rect x="{sx}" y="{fy + 8}" width="{sw}" height="10" rx="1" fill="{col}"/>'
                    )
                    sx += sw
    lines.append("</svg>")
    return "\n".join(lines) + "\n"


def build_overview_charts(
    apps: list[dict],
    stats_payload: dict,
    snapshot: str,
) -> dict[Path, str]:
    c = stats_payload["counts"]
    total = c["curated_apps"] or 1
    cats = stats_payload["categories"]
    cat_rows = [
        (row["id"], row["apps"], f"{row['apps']} ({round(row['apps'] * 100 / total)}%)")
        for row in cats
    ]
    rel_counts = {"direct": 0, "partial": 0, "similar": 0}
    for app in apps:
        for rep in app.get("replaces") or []:
            k = rep.get("relation")
            if k in rel_counts:
                rel_counts[k] += 1
    rel_total = sum(rel_counts.values())
    cat_svg = render_bar_chart_svg(
        f"CATALOG SNAPSHOT ({snapshot})",
        f"{c['curated_apps']} curated · {c['verified_org_apps']} verified org · {c['discovered_unlisted']} radar · {c['replaced_incumbents']} replaced tools",
        cat_rows,
        f"REPLACEMENT RELATIONS ({rel_total}): direct {rel_counts['direct']} · partial {rel_counts['partial']} · similar {rel_counts['similar']}",
        [
            (rel_counts["direct"], "#F2F2F2"),
            (rel_counts["partial"], "#D1BC8C"),
            (rel_counts["similar"], "#6F6C68"),
        ],
    )

    top_stars = sorted(
        [a for a in apps if not a["is_monorepo_subpath"] and a["stars"] > 0],
        key=lambda a: (-a["stars"], a["id"]),
    )[:8]
    star_rows = [(a["name"], a["stars"], f"{a['stars']:,}") for a in top_stars]
    stars_svg = render_bar_chart_svg(
        f"TOP STANDALONE REPOS BY STARS ({snapshot})",
        f"{c['curated_standalone_stars']:,} combined standalone stars · monorepo sub-apps excluded",
        star_rows,
        f"RELEASES: {c['recent_releases_14d']} curated releases in the last 14 days · {c['history_days']} daily snapshots",
    )

    buckets = [
        ("90-100% Blood", 0),
        ("70-89% Blood", 0),
        ("50-69% Blood", 0),
        ("25-49% Blood", 0),
        ("<25% Blood", 0),
    ]
    b_map = [0, 0, 0, 0, 0]
    for app in apps:
        pct = app.get("blood_pct")
        if not isinstance(pct, (int, float)):
            continue
        if pct >= 90:
            b_map[0] += 1
        elif pct >= 70:
            b_map[1] += 1
        elif pct >= 50:
            b_map[2] += 1
        elif pct >= 25:
            b_map[3] += 1
        else:
            b_map[4] += 1
    bp = stats_payload["blood_purity"]
    measured = bp["measured_apps"] or 1
    purity_rows = [
        (buckets[i][0], b_map[i], f"{b_map[i]} ({round(b_map[i] * 100 / measured)}%)")
        for i in range(5)
    ]
    med_txt = f"{bp['median_pct']:.1f}%" if bp["median_pct"] is not None else "unknown"
    avg_txt = f"{bp['avg_pct']:.1f}%" if bp["avg_pct"] is not None else "unknown"
    purity_svg = render_bar_chart_svg(
        f"BLOOD SOURCE PURITY ({snapshot})",
        f"{bp['measured_apps']} measured apps · median {med_txt} · average {avg_txt} · radar floor >= 25%",
        purity_rows,
        "Measured from GitHub tree source bytes (excludes vendor, lockfiles, and binary assets).",
        [
            (b_map[0], "#DC1F3A"),
            (b_map[1], "#F2435B"),
            (b_map[2], "#D1BC8C"),
            (b_map[3], "#A8A195"),
            (b_map[4], "#343230"),
        ],
    )
    return {
        SITE_DIR / "catalog-chart.svg": cat_svg,
        SITE_DIR / "stars-chart.svg": stars_svg,
        SITE_DIR / "purity-chart.svg": purity_svg,
    }


def build_outputs(
    apps: list[dict],
    incumbents: list[dict],
    features: list[dict],
    orgs: list[dict],
    security: dict,
    metrics_snapshot: str,
    history: list[tuple[dt.date, dict[str, int]]],
    discovered_snapshot: str = "",
    discovered: list[dict] | None = None,
    discovered_meta: dict | None = None,
) -> dict[Path, str]:
    discovered = discovered or []
    discovered_meta = discovered_meta or {}
    dates = [a["verified_at"] for a in apps if a["verified_at"]]
    if metrics_snapshot:
        dates.append(metrics_snapshot)
    snapshot = max(dates, default="2026-12-27")

    rankings = enrich_rankings(apps, snapshot, history)

    by_incumbent: dict[str, list[dict]] = {inc["id"]: [] for inc in incumbents}
    cat_counts: dict[str, int] = {}
    feat_counts: dict[str, int] = {f["id"]: 0 for f in features}

    for app in apps:
        cat_counts[app["category"]] = cat_counts.get(app["category"], 0) + 1
        for fid in app["features"]:
            feat_counts[fid] = feat_counts.get(fid, 0) + 1
        for rep in app["replaces"]:
            if rep["id"] in by_incumbent:
                by_incumbent[rep["id"]].append(
                    {
                        "id": app["id"],
                        "name": app["name"],
                        "relation": rep["relation"],
                        "note": rep["note"],
                    }
                )

    inc_out = [
        {**inc, "alternatives": by_incumbent.get(inc["id"], [])} for inc in incumbents
    ]
    feat_out = [{**f, "apps": feat_counts.get(f["id"], 0)} for f in features]
    cats_out = [{"id": k, "apps": v} for k, v in sorted(cat_counts.items())]
    policy = security.get("policy", {})

    def dump(obj: dict) -> str:
        return json.dumps(obj, indent=2, ensure_ascii=False) + "\n"

    badge_svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="132" height="20" role="img" '
        'aria-label="Listed on BloodBank"><title>Listed on BloodBank</title>'
        '<clipPath id="r"><rect width="132" height="20" rx="3"/></clipPath>'
        '<g clip-path="url(#r)"><rect width="58" height="20" fill="#0A0A0A"/>'
        '<rect x="58" width="74" height="20" fill="#DC1F3A"/></g>'
        '<g fill="#F5F7FA" text-anchor="middle" font-family="ui-monospace,monospace" font-size="11">'
        '<text x="29" y="14">listed</text>'
        '<text x="95" y="14" font-weight="700">BloodBank</text></g></svg>\n'
    )

    history_dates = [d.isoformat() for d, _ in history]
    standalone_keys = sorted(
        {a["repo_key"] for a in apps if not a["is_monorepo_subpath"]}
    )
    monorepo_keys = sorted({a["repo_key"] for a in apps if a["is_monorepo_subpath"]})
    standalone_series = {
        k: [repos.get(k) for _, repos in history] for k in standalone_keys
    }
    monorepo_series = {k: [repos.get(k) for _, repos in history] for k in monorepo_keys}
    total_standalone_stars = [
        sum(int(repos.get(k, 0)) for k in standalone_keys) for _, repos in history
    ]
    history_payload = {
        "schema": 1,
        "snapshot": snapshot,
        "days": len(history_dates),
        "dates": history_dates,
        "total_standalone_stars": total_standalone_stars,
        "standalone_repos": standalone_series,
        "monorepo_repos": monorepo_series,
    }

    stats_payload = build_stats_payload(
        apps,
        discovered,
        inc_out,
        orgs,
        history,
        snapshot,
        discovered_snapshot,
    )

    bootstrap_payload = {
        "schema": 1,
        "snapshot": snapshot,
        "metrics_snapshot": metrics_snapshot,
        "apps": apps,
        "incumbents": inc_out,
        "features": feat_out,
        "categories": cats_out,
        "orgs": orgs,
        "stats": stats_payload,
        "rankings": {
            "schema": 1,
            "snapshot": snapshot,
            "metrics_snapshot": metrics_snapshot,
            **rankings,
        },
        "history": history_payload,
    }
    outputs: dict[Path, str] = {
        API_DIR / "bootstrap.json": json.dumps(
            bootstrap_payload, ensure_ascii=False, separators=(",", ":")
        ),
        API_DIR / "apps.json": dump({"schema": 1, "snapshot": snapshot, "items": apps}),
        API_DIR / "incumbents.json": dump(
            {"schema": 1, "snapshot": snapshot, "items": inc_out}
        ),
        API_DIR / "features.json": dump(
            {"schema": 1, "snapshot": snapshot, "items": feat_out}
        ),
        API_DIR / "categories.json": dump(
            {"schema": 1, "snapshot": snapshot, "items": cats_out}
        ),
        API_DIR / "orgs.json": dump({"schema": 1, "snapshot": snapshot, "items": orgs}),
        API_DIR / "stats.json": dump(stats_payload),
        SITE_DIR / "feed.xml": build_rss_feed(apps, snapshot),
        API_DIR / "rankings.json": dump(
            {
                "schema": 1,
                "snapshot": snapshot,
                "metrics_snapshot": metrics_snapshot,
                **rankings,
            }
        ),
        API_DIR / "history.json": dump(history_payload),
        API_DIR / "security.json": dump(
            {"schema": 1, "snapshot": snapshot, "policy": policy}
        ),
        API_DIR / "discovered.json": dump(
            {
                "schema": 1,
                "snapshot": discovered_snapshot or snapshot,
                "review_status": "unreviewed",
                "min_blood_pct": discovered_meta.get("min_blood_pct"),
                "min_blood_files": discovered_meta.get("min_blood_files"),
                "note": "Auto-discovered Blood repositories awaiting manual promotion into registry/apps/*.toml. No install authority or verified seal.",
                "counts": {
                    "discovered": len(discovered),
                    "official_unlisted": sum(
                        1 for d in discovered if d.get("official")
                    ),
                    "community_unlisted": sum(
                        1 for d in discovered if not d.get("official")
                    ),
                    "skipped_below_threshold": discovered_meta.get(
                        "skipped_below_threshold"
                    ),
                },
                "items": discovered,
            }
        ),
        API_DIR / "index.json": dump(
            {
                "schema": 1,
                "snapshot": snapshot,
                "metrics_snapshot": metrics_snapshot,
                "discovered_snapshot": discovered_snapshot,
                "history_days": len(history),
                "counts": {
                    "apps": len(apps),
                    "discovered": len(discovered),
                    "incumbents": len(incumbents),
                    "features": len(features),
                    "categories": len(cats_out),
                    "verified_orgs": sum(1 for o in orgs if o["verified"]),
                },
                "endpoints": {
                    "bootstrap": "./api/v1/bootstrap.json",
                    "apps": "./api/v1/apps.json",
                    "discovered": "./api/v1/discovered.json",
                    "stats": "./api/v1/stats.json",
                    "incumbents": "./api/v1/incumbents.json",
                    "features": "./api/v1/features.json",
                    "categories": "./api/v1/categories.json",
                    "orgs": "./api/v1/orgs.json",
                    "rankings": "./api/v1/rankings.json",
                    "history": "./api/v1/history.json",
                    "security": "./api/v1/security.json",
                    "feed": "./feed.xml",
                },
            }
        ),
        BADGE_DIR / "apps.json": dump(
            {
                "schemaVersion": 1,
                "label": "bloodbank",
                "message": f"{len(apps)} apps",
                "color": "DC1F3A",
            }
        ),
        BADGE_DIR / "store-dark.svg": render_store_badge(len(apps), "dark"),
        BADGE_DIR / "store-light.svg": render_store_badge(len(apps), "light"),
        SITE_DIR / "badge.svg": badge_svg,
    }
    outputs.update(build_overview_charts(apps, stats_payload, snapshot))

    for app in apps:
        outputs[BADGE_APPS_DIR / f"{app['id']}.svg"] = render_app_badge(app, "dark")
        outputs[BADGE_APPS_DIR / f"{app['id']}-light.svg"] = render_app_badge(
            app, "light"
        )
        outputs[BADGE_PILL_DIR / f"{app['id']}.svg"] = embeds.render_compact_pill(
            app, BADGE_PALETTES["dark"]
        )
        outputs[BADGE_PILL_DIR / f"{app['id']}-light.svg"] = embeds.render_compact_pill(
            app, BADGE_PALETTES["light"]
        )
        if isinstance(app.get("blood_pct"), (int, float)):
            outputs[BADGE_PURITY_DIR / f"{app['id']}.svg"] = embeds.render_purity_pill(
                app, BADGE_PALETTES["dark"]
            )
            outputs[BADGE_PURITY_DIR / f"{app['id']}-light.svg"] = (
                embeds.render_purity_pill(app, BADGE_PALETTES["light"])
            )
        outputs[BADGE_SPECIMEN_DIR / f"{app['id']}.svg"] = (
            sheet_embeds.render_specimen_svg(app, BADGE_PALETTES["dark"])
        )
        outputs[BADGE_SPECIMEN_DIR / f"{app['id']}-light.svg"] = (
            sheet_embeds.render_specimen_svg(app, BADGE_PALETTES["light"])
        )
        outputs[BADGE_TICKET_DIR / f"{app['id']}.svg"] = sheet_embeds.render_ticket_svg(
            app, BADGE_PALETTES["dark"]
        )
        outputs[BADGE_TICKET_DIR / f"{app['id']}-light.svg"] = (
            sheet_embeds.render_ticket_svg(app, BADGE_PALETTES["light"])
        )
        if isinstance(app.get("blood_pct"), (int, float)):
            outputs[BADGE_VIAL_DIR / f"{app['id']}.svg"] = sheet_embeds.render_vial_svg(
                app, BADGE_PALETTES["dark"]
            )
            outputs[BADGE_VIAL_DIR / f"{app['id']}-light.svg"] = (
                sheet_embeds.render_vial_svg(app, BADGE_PALETTES["light"])
            )
        if not app["is_monorepo_subpath"] and app["repo_key"] in standalone_series:
            series = standalone_series[app["repo_key"]]
            outputs[BADGE_STARS_DIR / f"{app['id']}.svg"] = (
                embeds.render_star_history_svg(
                    app, history_dates, series, BADGE_PALETTES["dark"]
                )
            )
            outputs[BADGE_STARS_DIR / f"{app['id']}-light.svg"] = (
                embeds.render_star_history_svg(
                    app, history_dates, series, BADGE_PALETTES["light"]
                )
            )
            outputs[BADGE_PULSE_DIR / f"{app['id']}.svg"] = (
                sheet_embeds.render_pulse_scope_svg(
                    app, history_dates, series, BADGE_PALETTES["dark"]
                )
            )
            outputs[BADGE_PULSE_DIR / f"{app['id']}-light.svg"] = (
                sheet_embeds.render_pulse_scope_svg(
                    app, history_dates, series, BADGE_PALETTES["light"]
                )
            )

    return outputs


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate and build BloodBank registry JSON files and badges."
    )
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument(
        "--write", action="store_true", help="Write generated JSON and badge files."
    )
    mode.add_argument(
        "--check",
        action="store_true",
        help="Validate manifests and verify outputs match disk.",
    )
    args = parser.parse_args()

    orgs, orgs_by_id, org_err = validate_orgs()
    metrics_snapshot, metrics_repos = load_metrics()
    history = load_history()
    discovered_snapshot, discovered, discovered_meta, disc_err = load_discovered()

    incumbents, inc_err = validate_incumbents(
        load_toml(REGISTRY_DIR / "incumbents.toml")
    )
    inc_ids = {x["id"] for x in incumbents}
    inc_tokens = {x["id"].lower() for x in incumbents}
    for x in incumbents:
        for alias in x["aliases"]:
            inc_tokens.add(alias.lower())

    features, feat_err = validate_features(
        load_toml(REGISTRY_DIR / "features.toml"), inc_tokens
    )
    feat_ids = {x["id"] for x in features}

    security = load_toml(REGISTRY_DIR / "security.toml")
    blocked_ids = {
        str(b.get("app", ""))
        for b in security.get("policy", {}).get("block", [])
        if isinstance(b, dict)
        and b.get("app")
        and not b.get("versions")
        and not b.get("sha256")
    }

    apps, app_err = validate_apps(
        inc_ids, feat_ids, blocked_ids, orgs_by_id, metrics_repos
    )
    errors = org_err + inc_err + feat_err + app_err + disc_err
    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1

    outputs = build_outputs(
        apps,
        incumbents,
        features,
        orgs,
        security,
        metrics_snapshot,
        history,
        discovered_snapshot,
        discovered,
        discovered_meta,
    )
    if args.write:
        for path, content in outputs.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
        print(
            f"OK: validated {len(apps)} apps, {len(orgs)} orgs, {len(incumbents)} incumbents, "
            f"{len(features)} features; wrote {len(outputs)} files."
        )
        return 0

    stale: list[str] = []
    for path, expected in outputs.items():
        if not path.exists() or path.read_text(encoding="utf-8") != expected:
            stale.append(str(path.relative_to(ROOT)))
    if stale:
        for rel in stale[:20]:
            print(
                f"STALE: {rel} (run: python3 tools/build_registry.py --write)",
                file=sys.stderr,
            )
        if len(stale) > 20:
            print(f"STALE: ... and {len(stale) - 20} more files", file=sys.stderr)
        return 1

    print(
        f"OK: validated {len(apps)} apps, {len(orgs)} orgs, {len(incumbents)} incumbents, "
        f"{len(features)} features; all {len(outputs)} outputs up to date."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
