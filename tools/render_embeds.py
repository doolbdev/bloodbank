"""Pure stdlib SVG embed renderers for BloodBank README badges and live star charts."""

from __future__ import annotations

from xml.sax.saxutils import escape as xml_escape


def _text_width(text: str, char_px: float = 6.7) -> int:
    return max(24, int(round(len(text) * char_px)) + 14)


def _short_num(n: int) -> str:
    if n >= 1000:
        return f"{n / 1000:.1f}".rstrip("0").rstrip(".") + "k"
    return str(n)


def render_compact_pill(app: dict, palette: dict[str, str]) -> str:
    p = palette
    left = "bloodbank"
    if (
        not app["is_monorepo_subpath"]
        and app.get("category_rank")
        and app["category_rank"] <= 3
        and app["stars"] > 0
    ):
        right = f"#{app['category_rank']} {app['category']}"
        right_fg = p["warm"]
    elif app["org"]["verified"]:
        right = f"verified {app['org']['name']}"
        right_fg = p["emblem_fg"]
    elif not app["is_monorepo_subpath"] and app["stars"] > 0:
        right = f"★ {_short_num(app['stars'])}"
        right_fg = p["warm"]
    else:
        right = "listed"
        right_fg = p["fg"]

    left_w = _text_width(left, 6.4) + 14
    right_w = _text_width(right, 6.5)
    total_w = left_w + right_w
    right_bg = p["accent"] if (right_fg == p["emblem_fg"]) else p["pill"]
    aria = xml_escape(f"{app['name']}: {left} {right}")

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{total_w}" height="20" '
        f'viewBox="0 0 {total_w} 20" role="img" aria-label="{aria}">\n'
        f"  <title>{aria}</title>\n"
        f'  <rect x="0.5" y="0.5" width="{total_w - 1}" height="19" rx="3" fill="{p["bg"]}" stroke="{p["border"]}" stroke-width="1"/>\n'
        f'  <rect x="1" y="1" width="{left_w - 1}" height="18" rx="2" fill="{p["bg"]}"/>\n'
        f'  <rect x="{left_w}" y="1" width="{right_w - 1}" height="18" rx="2" fill="{right_bg}"/>\n'
        f'  <path d="M11 4.8C11 4.8 14.5 9.2 14.5 11.4A3.5 3.5 0 0 1 7.5 11.4C7.5 9.2 11 4.8 11 4.8Z" fill="{p["accent"]}"/>\n'
        f'  <text x="{18 + (left_w - 18) / 2:.1f}" y="13.5" text-anchor="middle" fill="{p["fg"]}" font-family="ui-monospace,Menlo,Consolas,monospace" font-size="10.5" font-weight="700">{xml_escape(left)}</text>\n'
        f'  <text x="{left_w + right_w / 2:.1f}" y="13.5" text-anchor="middle" fill="{right_fg}" font-family="ui-monospace,Menlo,Consolas,monospace" font-size="10.5" font-weight="700">{xml_escape(right)}</text>\n'
        f"</svg>\n"
    )


def render_purity_pill(app: dict, palette: dict[str, str]) -> str:
    p = palette
    pct = float(app["blood_pct"])
    left = "blood"
    right = f"{pct:.1f}%"
    left_w = _text_width(left, 6.4) + 12
    right_w = _text_width(right, 6.5)
    total_w = left_w + right_w
    aria = xml_escape(f"{app['name']}: {right} Blood source bytes")

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{total_w}" height="20" '
        f'viewBox="0 0 {total_w} 20" role="img" aria-label="{aria}">\n'
        f"  <title>{aria}</title>\n"
        f'  <rect x="0.5" y="0.5" width="{total_w - 1}" height="19" rx="3" fill="{p["bg"]}" stroke="{p["accent"]}" stroke-width="1"/>\n'
        f'  <rect x="{left_w}" y="1" width="{right_w - 1}" height="18" rx="2" fill="{p["accent"]}"/>\n'
        f'  <path d="M10.5 4.8C10.5 4.8 14 9.2 14 11.4A3.5 3.5 0 0 1 7 11.4C7 9.2 10.5 4.8 10.5 4.8Z" fill="{p["accent"]}"/>\n'
        f'  <text x="{17 + (left_w - 17) / 2:.1f}" y="13.5" text-anchor="middle" fill="{p["fg"]}" font-family="ui-monospace,Menlo,Consolas,monospace" font-size="10.5" font-weight="700">{xml_escape(left)}</text>\n'
        f'  <text x="{left_w + right_w / 2:.1f}" y="13.5" text-anchor="middle" fill="{p["emblem_fg"]}" font-family="ui-monospace,Menlo,Consolas,monospace" font-size="10.5" font-weight="700">{xml_escape(right)}</text>\n'
        f"</svg>\n"
    )


def render_star_history_svg(
    app: dict,
    dates: list[str],
    values: list[int | None],
    palette: dict[str, str],
) -> str:
    p = palette
    w, h = 560, 200
    pad_l, pad_r, pad_t, pad_b = 52, 22, 66, 38
    plot_w = w - pad_l - pad_r
    plot_h = h - pad_t - pad_b

    pts: list[tuple[str, int]] = []
    for d, v in zip(dates, values):
        if isinstance(v, int):
            pts.append((d, v))

    title = xml_escape(app["name"][:28])
    stars_txt = f"★ {app['stars']:,}"
    delta_7d = app.get("stars_delta_7d")
    meta_bits: list[str] = []
    if app.get("category_rank") and app["category_rank"] <= 3 and app["stars"] > 0:
        meta_bits.append(f"#{app['category_rank']} {app['category']}")
    else:
        meta_bits.append(app["category"])
    if isinstance(app.get("blood_pct"), (int, float)):
        meta_bits.append(f"{float(app['blood_pct']):.1f}% Blood")
    if isinstance(delta_7d, int) and delta_7d > 0:
        meta_bits.append(f"+{delta_7d} 7d")
    meta_line = xml_escape(" · ".join(meta_bits))
    aria = xml_escape(
        f"{app['name']} GitHub star history on BloodBank: {app['stars']} stars"
    )

    grid_lines = [
        f'  <line x1="{pad_l}" y1="{pad_t + plot_h * g / 2:.1f}" x2="{w - pad_r}" y2="{pad_t + plot_h * g / 2:.1f}" stroke="{p["border"]}" stroke-width="1" stroke-dasharray="3 3"/>'
        for g in range(3)
    ]

    chart_body: list[str] = []
    if not pts:
        chart_body.append(
            f'  <text x="{w / 2:.1f}" y="{pad_t + plot_h / 2:.1f}" text-anchor="middle" fill="{p["muted"]}" font-family="ui-monospace,Menlo,Consolas,monospace" font-size="11">Collecting daily snapshots...</text>'
        )
    elif len(pts) == 1:
        cx = pad_l + plot_w / 2
        cy = pad_t + plot_h / 2
        chart_body.extend(
            [
                f'  <circle cx="{cx:.1f}" cy="{cy:.1f}" r="5" fill="{p["accent"]}"/>',
                f'  <text x="{cx:.1f}" y="{cy - 12:.1f}" text-anchor="middle" fill="{p["fg"]}" font-family="ui-monospace,Menlo,Consolas,monospace" font-size="12" font-weight="700">{pts[0][1]:,} stars</text>',
                f'  <text x="{cx:.1f}" y="{h - 20}" text-anchor="middle" fill="{p["muted"]}" font-family="ui-monospace,Menlo,Consolas,monospace" font-size="10">{xml_escape(pts[0][0])} (1st snapshot)</text>',
            ]
        )
    else:
        min_v = min(v for _, v in pts)
        max_v = max(v for _, v in pts)
        span = max(1, max_v - min_v)
        coords = [
            (
                pad_l + plot_w * i / (len(pts) - 1),
                pad_t + plot_h - ((v - min_v) / span) * plot_h,
            )
            for i, (_, v) in enumerate(pts)
        ]
        line_d = " ".join(
            f"{'M' if i == 0 else 'L'}{x:.1f} {y:.1f}"
            for i, (x, y) in enumerate(coords)
        )
        area_d = f"{line_d} L{coords[-1][0]:.1f} {pad_t + plot_h:.1f} L{coords[0][0]:.1f} {pad_t + plot_h:.1f} Z"
        lx, ly = coords[-1]
        chart_body.extend(
            [
                f'  <path d="{area_d}" fill="{p["accent"]}" fill-opacity="0.16"/>',
                f'  <path d="{line_d}" fill="none" stroke="{p["accent"]}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>',
                f'  <circle cx="{lx:.1f}" cy="{ly:.1f}" r="4.5" fill="{p["accent"]}" stroke="{p["bg"]}" stroke-width="2"/>',
                f'  <text x="{pad_l - 8}" y="{pad_t + 4}" text-anchor="end" fill="{p["muted"]}" font-family="ui-monospace,Menlo,Consolas,monospace" font-size="10">{max_v:,}</text>',
                f'  <text x="{pad_l - 8}" y="{pad_t + plot_h + 3}" text-anchor="end" fill="{p["muted"]}" font-family="ui-monospace,Menlo,Consolas,monospace" font-size="10">{min_v:,}</text>',
                f'  <text x="{pad_l}" y="{h - 20}" text-anchor="start" fill="{p["muted"]}" font-family="ui-monospace,Menlo,Consolas,monospace" font-size="10">{xml_escape(pts[0][0])}</text>',
                f'  <text x="{w - pad_r}" y="{h - 20}" text-anchor="end" fill="{p["muted"]}" font-family="ui-monospace,Menlo,Consolas,monospace" font-size="10">{xml_escape(pts[-1][0])}</text>',
            ]
        )

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'role="img" aria-label="{aria}">\n'
        f"  <title>{aria}</title>\n"
        f'  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="8" fill="{p["bg"]}" stroke="{p["border"]}" stroke-width="1.5"/>\n'
        f'  <path d="M26 18.5C26 18.5 32 25.8 32 29.8A6 6 0 0 1 20 29.8C20 25.8 26 18.5 26 18.5Z" fill="{p["accent"]}"/>\n'
        f'  <text x="42" y="31" fill="{p["fg"]}" font-family="ui-monospace,Menlo,Consolas,monospace" font-size="16" font-weight="800">{title}</text>\n'
        f'  <text x="42" y="48" fill="{p["muted"]}" font-family="ui-monospace,Menlo,Consolas,monospace" font-size="11">{meta_line}</text>\n'
        f'  <rect x="{w - 118}" y="16" width="96" height="32" rx="5" fill="{p["pill"]}" stroke="{p["border"]}" stroke-width="1"/>\n'
        f'  <text x="{w - 70}" y="37" text-anchor="middle" fill="{p["warm"]}" font-family="ui-monospace,Menlo,Consolas,monospace" font-size="13" font-weight="800">{xml_escape(stars_txt)}</text>\n'
        + "\n".join(grid_lines)
        + "\n"
        + "\n".join(chart_body)
        + f'\n  <text x="{w - pad_r}" y="{h - 7}" text-anchor="end" fill="{p["muted"]}" font-family="ui-monospace,Menlo,Consolas,monospace" font-size="9">live · updated every 12h · bank.bloodpkgs.org</text>\n'
        + "</svg>\n"
    )
