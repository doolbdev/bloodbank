"""Printed-sheet halftone, scribble-wire, and ink-stamp SVG embed renderers.

Adapts the BloodSheetFX rendering math (deterministic LCG seed, staggered square halftone
screening, directional steel lighting, and endpoint-pinned cubic scribble paths) into pure
static SVGs safe for GitHub READMEs, blogs, and strict-CSP hosts (zero scripts or foreignObject).
"""

from __future__ import annotations

import math
from xml.sax.saxutils import escape as xml_escape


def _lcg(seed_val: int):
    state = seed_val & 0xFFFFFFFF
    if state == 0:
        state = 314159

    def next_f() -> float:
        nonlocal state
        state = (state * 16807) & 0xFFFFFFFF
        return state / 4294967296.0

    return next_f


def _hash_id(text: str) -> int:
    h = 2166136261
    for ch in text:
        h = ((h ^ ord(ch)) * 16777619) & 0xFFFFFFFF
    return h


def _unit(x: float) -> float:
    return 0.0 if x < 0.0 else (1.0 if x > 1.0 else x)


def _light_dir(nx: float, ny: float) -> float:
    return -0.77 * nx - 0.64 * ny


def _scribble_path(
    pts: list[tuple[float, float]], seed_val: int, wobble: float = 1.6, steps: int = 12
) -> str:
    rnd = _lcg(seed_val)
    if len(pts) < 2:
        return ""
    if len(pts) == 2:
        x0, y0 = pts[0]
        x1, y1 = pts[1]
        samples = [
            (x0 + (x1 - x0) * i / steps, y0 + (y1 - y0) * i / steps)
            for i in range(steps + 1)
        ]
    else:
        p0, p1, p2, p3 = pts[0], pts[1], pts[2], pts[3]
        samples = []
        for i in range(steps + 1):
            t = i / steps
            u = 1.0 - t
            x = (
                u**3 * p0[0]
                + 3 * u**2 * t * p1[0]
                + 3 * u * t**2 * p2[0]
                + t**3 * p3[0]
            )
            y = (
                u**3 * p0[1]
                + 3 * u**2 * t * p1[1]
                + 3 * u * t**2 * p2[1]
                + t**3 * p3[1]
            )
            samples.append((x, y))
    out: list[str] = []
    n = len(samples) - 1
    for i, (x, y) in enumerate(samples):
        env = math.sqrt(max(0.0, math.sin(math.pi * i / n))) if n > 0 else 0.0
        jx = (rnd() - 0.5) * 2.0 * wobble * env
        jy = (rnd() - 0.5) * 2.0 * wobble * env
        cmd = "M" if i == 0 else "L"
        out.append(f"{cmd}{x + jx:.1f} {y + jy:.1f}")
    return " ".join(out)


def _crop_marks(w: float, h: float, color: str, m: float = 9.0, ln: float = 6.0) -> str:
    segs = [
        f"M{m:.0f} {m + ln:.0f}V{m:.0f}H{m + ln:.0f}",
        f"M{w - m - ln:.0f} {m:.0f}H{w - m:.0f}V{m + ln:.0f}",
        f"M{m:.0f} {h - m - ln:.0f}V{h - m:.0f}H{m + ln:.0f}",
        f"M{w - m - ln:.0f} {h - m:.0f}H{w - m:.0f}V{h - m - ln:.0f}",
    ]
    return f'  <path d="{" ".join(segs)}" fill="none" stroke="{color}" stroke-width="1" stroke-opacity="0.65"/>\n'


def _halftone_drop_rects(
    cx: float, cy: float, r: float, cell: float, fill: str
) -> list[str]:
    rects: list[str] = []
    rows = int((r * 3.1) / cell) + 2
    y_start = cy - r * 1.9
    for row in range(rows):
        y = y_start + row * cell
        shift = (cell * 0.5) if (row % 2) else 0.0
        cols = int((r * 2.5) / cell) + 2
        x_start = cx - r * 1.25 + shift
        for col in range(cols):
            x = x_start + col * cell
            dx = x - cx
            dy = y - cy
            in_bulb = dx * dx + dy * dy <= r * r
            in_tip = False
            if y < cy and y >= cy - r * 1.85:
                t = (y - (cy - r * 1.85)) / (r * 1.85)
                half_w = r * 0.88 * t
                in_tip = abs(dx) <= half_w
            if not (in_bulb or in_tip):
                continue
            nx = _unit((dx / r) * 0.5 + 0.5) * 2.0 - 1.0
            ny = _unit((dy / (r * 1.3)) * 0.5 + 0.5) * 2.0 - 1.0
            shade = _unit(0.46 + 0.44 * _light_dir(nx, ny))
            side = cell * (0.28 + 0.60 * shade)
            rects.append(
                f'<rect x="{x - side / 2:.1f}" y="{y - side / 2:.1f}" width="{side:.1f}" height="{side:.1f}" fill="{fill}"/>'
            )
    return rects


def _stamp_label(app: dict) -> tuple[str, bool]:
    if (
        not app["is_monorepo_subpath"]
        and app.get("category_rank")
        and app["category_rank"] <= 3
        and app["stars"] > 0
    ):
        return f"#{app['category_rank']} {app['category'].upper()}", True
    if app["org"]["verified"]:
        return "VERIFIED ORG", True
    if (
        isinstance(app.get("blood_pct"), (int, float))
        and float(app["blood_pct"]) >= 90.0
    ):
        return "PURE BLOOD", True
    return app["category"].upper(), False


def render_specimen_svg(app: dict, palette: dict[str, str]) -> str:
    p = palette
    w, h = 520, 168
    hseed = _hash_id(app["id"])
    stamp_txt, accent_stamp = _stamp_label(app)
    title = xml_escape(app["name"][:20])
    desc = str(app.get("description") or "").strip()
    if len(desc) > 46:
        desc = desc[:43].rstrip() + "..."
    desc_xml = xml_escape(desc)
    stars_txt = (
        f"★ {app['stars']:,}"
        if (not app["is_monorepo_subpath"] and app["stars"] > 0)
        else ("MONOREPO" if app["is_monorepo_subpath"] else "0 STARS")
    )
    pct = app.get("blood_pct")
    blood_txt = (
        f"{float(pct):.1f}% BLOOD" if isinstance(pct, (int, float)) else "BLOOD ?"
    )
    lic_txt = xml_escape((app.get("license") or "NO LIC").upper()[:10])
    aria = xml_escape(f"{app['name']} printed specimen card on BloodBank")

    drop_dots = _halftone_drop_rects(76, 94, 34, 7.2, p["accent"])
    wire_d = _scribble_path([(118, 86), (144, 62), (140, 114), (168, 92)], hseed, 2.2)
    ruler = " ".join(
        f"M{x} {h - 14}V{h - (22 if i % 4 == 0 else 18)}"
        for i, x in enumerate(range(24, w - 20, 12))
    )
    stamp_col = p["accent"] if accent_stamp else p["warm"]
    filter_id = f"sp-{hseed & 0xFFFF:x}"

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{aria}">\n'
        f"  <title>{aria}</title>\n"
        f"  <defs>\n"
        f'    <filter id="{filter_id}" x="-10%" y="-25%" width="120%" height="150%">\n'
        f'      <feTurbulence type="fractalNoise" baseFrequency="0.06 0.09" numOctaves="2" seed="{(hseed % 97) + 1}" result="n"/>\n'
        f'      <feDisplacementMap in="SourceGraphic" in2="n" scale="2.1" xChannelSelector="R" yChannelSelector="G"/>\n'
        f"    </filter>\n"
        f"  </defs>\n"
        f'  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="8" fill="{p["bg"]}" stroke="{p["border"]}" stroke-width="1.5"/>\n'
        + _crop_marks(w, h, p["muted"])
        + f'  <rect x="20" y="20" width="110" height="122" rx="5" fill="{p["pill"]}" stroke="{p["border"]}" stroke-width="1" stroke-dasharray="3 2"/>\n'
        + f'  <g opacity="0.96">{"".join(drop_dots)}</g>\n'
        + f'  <path d="{wire_d}" fill="none" stroke="{p["accent"]}" stroke-width="1.9" stroke-linecap="round"/>\n'
        + f'  <circle cx="118" cy="86" r="3" fill="{p["accent"]}"/>\n'
        + f'  <circle cx="168" cy="92" r="4" fill="{p["bg"]}" stroke="{p["accent"]}" stroke-width="1.6"/>\n'
        + f'  <text x="180" y="42" fill="{p["muted"]}" font-family="ui-monospace,Menlo,Consolas,monospace" font-size="9.5" font-weight="700" letter-spacing="0.08em">SPECIMEN · {xml_escape(app["id"].upper()[:18])}</text>\n'
        + f'  <text x="180" y="68" fill="{p["fg"]}" font-family="ui-monospace,Menlo,Consolas,monospace" font-size="22" font-weight="800">{title}</text>\n'
        + f'  <text x="180" y="88" fill="{p["muted"]}" font-family="ui-monospace,Menlo,Consolas,monospace" font-size="11">{desc_xml}</text>\n'
        + f'  <rect x="180" y="102" width="104" height="26" rx="4" fill="{p["pill"]}" stroke="{p["border"]}" stroke-width="1"/>\n'
        + f'  <text x="232" y="119" text-anchor="middle" fill="{p["warm"]}" font-family="ui-monospace,Menlo,Consolas,monospace" font-size="11.5" font-weight="800">{xml_escape(stars_txt)}</text>\n'
        + f'  <rect x="292" y="102" width="104" height="26" rx="4" fill="{p["pill"]}" stroke="{p["accent"]}" stroke-width="1"/>\n'
        + f'  <text x="344" y="119" text-anchor="middle" fill="{p["fg"]}" font-family="ui-monospace,Menlo,Consolas,monospace" font-size="10.5" font-weight="700">{xml_escape(blood_txt)}</text>\n'
        + f'  <rect x="404" y="102" width="92" height="26" rx="4" fill="{p["pill"]}" stroke="{p["border"]}" stroke-width="1"/>\n'
        + f'  <text x="450" y="119" text-anchor="middle" fill="{p["muted"]}" font-family="ui-monospace,Menlo,Consolas,monospace" font-size="10.5" font-weight="700">{lic_txt}</text>\n'
        + f'  <g transform="translate(432 42) rotate(-5)" filter="url(#{filter_id})">\n'
        + f'    <rect x="-58" y="-13" width="116" height="26" rx="3" fill="none" stroke="{stamp_col}" stroke-width="2"/>\n'
        + f'    <text x="0" y="4" text-anchor="middle" fill="{stamp_col}" font-family="ui-monospace,Menlo,Consolas,monospace" font-size="10" font-weight="800" letter-spacing="0.06em">{xml_escape(stamp_txt[:14])}</text>\n'
        + "  </g>\n"
        + f'  <path d="{ruler}" fill="none" stroke="{p["border"]}" stroke-width="1"/>\n'
        + f'  <text x="{w - 20}" y="{h - 24}" text-anchor="end" fill="{p["muted"]}" font-family="ui-monospace,Menlo,Consolas,monospace" font-size="8.5">bank.bloodpkgs.org/?app={xml_escape(app["id"])}</text>\n'
        + "</svg>\n"
    )


def render_vial_svg(app: dict, palette: dict[str, str]) -> str:
    p = palette
    w, h = 292, 86
    pct = max(0.0, min(100.0, float(app["blood_pct"])))
    hseed = _hash_id(app["id"] + ":vial")
    clip_id = f"vl-{hseed & 0xFFFF:x}"
    tube_x, tube_y, tube_w, tube_h = 24, 34, 152, 24
    fill_w = max(4.0, (tube_w - 6) * pct / 100.0)
    dots: list[str] = []
    cell = 5.4
    for row in range(4):
        y = tube_y + 3.8 + row * cell
        shift = (cell * 0.5) if (row % 2) else 0.0
        x = tube_x + 2.5 + shift
        while x < tube_x + 3 + fill_w:
            frac = (x - tube_x) / max(1.0, fill_w)
            side = cell * (0.62 + 0.28 * (1.0 - 0.35 * frac))
            dots.append(
                f'<rect x="{x - side / 2:.1f}" y="{y - side / 2:.1f}" width="{side:.1f}" height="{side:.1f}" fill="{p["accent"]}"/>'
            )
            x += cell
    ticks = " ".join(
        f"M{tube_x + tube_w * frac:.1f} {tube_y + tube_h + 2}V{tube_y + tube_h + (8 if idx in (0, 2, 4) else 5)}"
        for idx, frac in enumerate((0.0, 0.25, 0.5, 0.75, 1.0))
    )
    aria = xml_escape(f"{app['name']}: {pct:.1f}% Blood purity vial")

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{aria}">\n'
        f"  <title>{aria}</title>\n"
        f'  <defs><clipPath id="{clip_id}"><rect x="{tube_x + 1}" y="{tube_y + 1}" width="{tube_w - 2}" height="{tube_h - 2}" rx="11"/></clipPath></defs>\n'
        f'  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="8" fill="{p["bg"]}" stroke="{p["border"]}" stroke-width="1.5"/>\n'
        + _crop_marks(w, h, p["muted"], 6.0, 4.0)
        + f'  <text x="18" y="24" fill="{p["fg"]}" font-family="ui-monospace,Menlo,Consolas,monospace" font-size="12" font-weight="800">{xml_escape(app["name"][:18])}</text>\n'
        + f'  <text x="{w - 18}" y="24" text-anchor="end" fill="{p["muted"]}" font-family="ui-monospace,Menlo,Consolas,monospace" font-size="8.5">BLOOD PURITY</text>\n'
        + f'  <rect x="15" y="34" width="11" height="24" rx="3" fill="{p["border"]}"/>\n'
        + f'  <rect x="{tube_x}" y="{tube_y}" width="{tube_w}" height="{tube_h}" rx="12" fill="{p["pill"]}" stroke="{p["fg"]}" stroke-width="1.4"/>\n'
        + f'  <g clip-path="url(#{clip_id})">{"".join(dots)}</g>\n'
        + f'  <path d="M{tube_x + 12} {tube_y + 5}H{tube_x + tube_w - 16}" fill="none" stroke="{p["emblem_fg"]}" stroke-width="1.4" stroke-opacity="0.22" stroke-linecap="round"/>\n'
        + f'  <path d="{ticks}" fill="none" stroke="{p["muted"]}" stroke-width="1"/>\n'
        + f'  <text x="{tube_x}" y="75" fill="{p["muted"]}" font-family="ui-monospace,Menlo,Consolas,monospace" font-size="7.5">0</text>\n'
        + f'  <text x="{tube_x + tube_w / 2:.1f}" y="75" text-anchor="middle" fill="{p["muted"]}" font-family="ui-monospace,Menlo,Consolas,monospace" font-size="7.5">50</text>\n'
        + f'  <text x="{tube_x + tube_w}" y="75" text-anchor="end" fill="{p["muted"]}" font-family="ui-monospace,Menlo,Consolas,monospace" font-size="7.5">100</text>\n'
        + f'  <text x="188" y="53" fill="{p["accent"]}" font-family="ui-monospace,Menlo,Consolas,monospace" font-size="22" font-weight="800">{pct:.1f}%</text>\n'
        + f'  <text x="{w - 18}" y="75" text-anchor="end" fill="{p["muted"]}" font-family="ui-monospace,Menlo,Consolas,monospace" font-size="8">bank.bloodpkgs.org</text>\n'
        + "</svg>\n"
    )


def render_ticket_svg(app: dict, palette: dict[str, str]) -> str:
    p = palette
    w, h = 360, 108
    hseed = _hash_id(app["id"] + ":ticket")
    rnd = _lcg(hseed)
    stamp_txt, is_accent = _stamp_label(app)
    stamp_col = p["accent"] if is_accent else p["warm"]
    stars_txt = (
        f"★ {app['stars']:,}"
        if (not app["is_monorepo_subpath"] and app["stars"] > 0)
        else "MONOREPO"
    )
    bars: list[str] = []
    bx = 282.0
    while bx < 340.0:
        bw = 1.6 if rnd() > 0.45 else 3.2
        if bx + bw <= 342.0:
            bars.append(
                f'<rect x="{bx:.1f}" y="20" width="{bw:.1f}" height="44" fill="{p["fg"]}" fill-opacity="0.82"/>'
            )
        bx += bw + (1.8 if rnd() > 0.5 else 3.0)
    aria = xml_escape(f"{app['name']} blood bank label card")
    serial = f"BB-{hseed & 0xFFFF:04X}"
    blood_bit = (
        f"{float(app['blood_pct']):.0f}% BLOOD"
        if isinstance(app.get("blood_pct"), (int, float))
        else "UNMEASURED"
    )

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{aria}">\n'
        f"  <title>{aria}</title>\n"
        f'  <path d="M10 1H{w - 10}Q{w - 1} 1 {w - 1} 10V44A10 10 0 0 0 {w - 1} 64V{h - 10}Q{w - 1} {h - 1} {w - 10} {h - 1}H10Q1 {h - 1} 1 {h - 10}V64A10 10 0 0 0 1 44V10Q1 1 10 1Z" fill="{p["bg"]}" stroke="{p["border"]}" stroke-width="1.5"/>\n'
        f'  <line x1="270" y1="10" x2="270" y2="{h - 10}" stroke="{p["border"]}" stroke-width="1.2" stroke-dasharray="4 3"/>\n'
        f'  <text x="22" y="25" fill="{p["muted"]}" font-family="ui-monospace,Menlo,Consolas,monospace" font-size="9" font-weight="700" letter-spacing="0.09em">BLOODBANK · {serial}</text>\n'
        f'  <text x="22" y="53" fill="{p["fg"]}" font-family="ui-monospace,Menlo,Consolas,monospace" font-size="21" font-weight="800">{xml_escape(app["name"][:16])}</text>\n'
        f'  <text x="22" y="75" fill="{p["warm"]}" font-family="ui-monospace,Menlo,Consolas,monospace" font-size="11.5" font-weight="700">{xml_escape(stars_txt)} · {xml_escape(blood_bit)}</text>\n'
        f'  <rect x="22" y="84" width="{len(stamp_txt) * 6.5 + 16:.0f}" height="15" rx="2" fill="{stamp_col}"/>\n'
        f'  <text x="{22 + (len(stamp_txt) * 6.5 + 16) / 2:.1f}" y="94.5" text-anchor="middle" fill="{p["emblem_fg"] if is_accent else p["bg"]}" font-family="ui-monospace,Menlo,Consolas,monospace" font-size="8.5" font-weight="800">{xml_escape(stamp_txt[:16])}</text>\n'
        + "".join(bars)
        + f'\n  <text x="311" y="79" text-anchor="middle" fill="{p["muted"]}" font-family="ui-monospace,Menlo,Consolas,monospace" font-size="8">{xml_escape((app.get("license") or "OSS")[:8])}</text>\n'
        + f'  <text x="311" y="94" text-anchor="middle" fill="{p["muted"]}" font-family="ui-monospace,Menlo,Consolas,monospace" font-size="7.2">12H LIVE</text>\n'
        + "</svg>\n"
    )


def render_pulse_scope_svg(
    app: dict,
    dates: list[str],
    values: list[int | None],
    palette: dict[str, str],
) -> str:
    p = palette
    w, h = 560, 212
    hseed = _hash_id(app["id"] + ":pulse")
    pad_l, pad_r, pad_t, pad_b = 50, 128, 66, 36
    plot_w = w - pad_l - pad_r
    plot_h = h - pad_t - pad_b
    pts = [(d, v) for d, v in zip(dates, values) if isinstance(v, int)]

    # Build subtle halftone CRT backdrop matrix inside the oscilloscope frame.
    scope_dots: list[str] = []
    for row in range(6):
        y = pad_t + 10 + row * 18
        shift = 9 if (row % 2) else 0
        for col in range(21):
            x = pad_l + 8 + shift + col * 18
            if x < pad_l + plot_w - 4:
                scope_dots.append(
                    f'<rect x="{x:.0f}" y="{y:.0f}" width="2" height="2" fill="{p["muted"]}" fill-opacity="0.22"/>'
                )

    trace: list[str] = []
    if len(pts) >= 2:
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
        trace.extend(
            [
                f'  <path d="{area_d}" fill="{p["accent"]}" fill-opacity="0.18"/>',
                f'  <path d="{line_d}" fill="none" stroke="{p["accent"]}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>',
                f'  <circle cx="{lx:.1f}" cy="{ly:.1f}" r="5" fill="{p["accent"]}" stroke="{p["bg"]}" stroke-width="2"/>',
                f'  <text x="{pad_l - 8}" y="{pad_t + 6}" text-anchor="end" fill="{p["muted"]}" font-family="ui-monospace,Menlo,Consolas,monospace" font-size="9.5">{max_v:,}</text>',
                f'  <text x="{pad_l - 8}" y="{pad_t + plot_h + 2}" text-anchor="end" fill="{p["muted"]}" font-family="ui-monospace,Menlo,Consolas,monospace" font-size="9.5">{min_v:,}</text>',
                f'  <text x="{pad_l}" y="{h - 18}" text-anchor="start" fill="{p["muted"]}" font-family="ui-monospace,Menlo,Consolas,monospace" font-size="9">{xml_escape(pts[0][0])}</text>',
                f'  <text x="{pad_l + plot_w}" y="{h - 18}" text-anchor="end" fill="{p["muted"]}" font-family="ui-monospace,Menlo,Consolas,monospace" font-size="9">{xml_escape(pts[-1][0])}</text>',
            ]
        )
    elif len(pts) == 1:
        cx, cy = pad_l + plot_w / 2, pad_t + plot_h / 2
        trace.extend(
            [
                f'  <circle cx="{cx:.1f}" cy="{cy:.1f}" r="5" fill="{p["accent"]}"/>',
                f'  <text x="{cx:.1f}" y="{cy - 12:.1f}" text-anchor="middle" fill="{p["fg"]}" font-family="ui-monospace,Menlo,Consolas,monospace" font-size="11">{pts[0][1]:,} stars (1st snapshot)</text>',
            ]
        )

    # Hardware rotary dial on the right: needle sweeps from -130deg (0%) to +130deg (100%).
    pct = (
        max(0.0, min(100.0, float(app["blood_pct"])))
        if isinstance(app.get("blood_pct"), (int, float))
        else 0.0
    )
    dial_cx, dial_cy, dial_r = 496.0, 122.0, 34.0
    angle_deg = -130.0 + 260.0 * (pct / 100.0)
    ang = math.radians(angle_deg - 90.0)
    nx = dial_cx + math.cos(ang) * (dial_r - 7)
    ny = dial_cy + math.sin(ang) * (dial_r - 7)
    dial_ticks = []
    for k in range(9):
        ta = math.radians(-130.0 + 260.0 * k / 8.0 - 90.0)
        x1 = dial_cx + math.cos(ta) * (dial_r + 3)
        y1 = dial_cy + math.sin(ta) * (dial_r + 3)
        x2 = dial_cx + math.cos(ta) * (dial_r + 8)
        y2 = dial_cy + math.sin(ta) * (dial_r + 8)
        dial_ticks.append(f"M{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}")
    wire_d = _scribble_path(
        [(pad_l + plot_w, 122), (446, 108), (446, 136), (461, 122)], hseed, 1.8
    )
    aria = xml_escape(f"{app['name']} oscilloscope star pulse and Blood purity gauge")
    stamp_txt, _ = _stamp_label(app)

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{aria}">\n'
        f"  <title>{aria}</title>\n"
        f'  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="8" fill="{p["bg"]}" stroke="{p["border"]}" stroke-width="1.5"/>\n'
        + _crop_marks(w, h, p["muted"])
        + f'  <text x="24" y="32" fill="{p["fg"]}" font-family="ui-monospace,Menlo,Consolas,monospace" font-size="16" font-weight="800">{xml_escape(app["name"][:22])}</text>\n'
        + f'  <text x="24" y="48" fill="{p["muted"]}" font-family="ui-monospace,Menlo,Consolas,monospace" font-size="10">{xml_escape(stamp_txt)} · ★ {app["stars"]:,} · LIVE PULSE</text>\n'
        + f'  <rect x="{pad_l}" y="{pad_t - 4}" width="{plot_w}" height="{plot_h + 8}" rx="4" fill="{p["pill"]}" stroke="{p["border"]}" stroke-width="1"/>\n'
        + f"  <g>{''.join(scope_dots)}</g>\n"
        + "\n".join(trace)
        + f'\n  <path d="{wire_d}" fill="none" stroke="{p["accent"]}" stroke-width="1.7" stroke-linecap="round"/>\n'
        + f'  <circle cx="{pad_l + plot_w}" cy="122" r="3" fill="{p["accent"]}"/>\n'
        + f'  <circle cx="461" cy="122" r="3.5" fill="{p["bg"]}" stroke="{p["accent"]}" stroke-width="1.4"/>\n'
        + f'  <path d="{" ".join(dial_ticks)}" fill="none" stroke="{p["muted"]}" stroke-width="1.2"/>\n'
        + f'  <circle cx="{dial_cx:.0f}" cy="{dial_cy:.0f}" r="{dial_r:.0f}" fill="{p["pill"]}" stroke="{p["fg"]}" stroke-width="1.5"/>\n'
        + f'  <line x1="{dial_cx:.0f}" y1="{dial_cy:.0f}" x2="{nx:.1f}" y2="{ny:.1f}" stroke="{p["accent"]}" stroke-width="2.6" stroke-linecap="round"/>\n'
        + f'  <circle cx="{dial_cx:.0f}" cy="{dial_cy:.0f}" r="4" fill="{p["fg"]}"/>\n'
        + f'  <text x="{dial_cx:.0f}" y="176" text-anchor="middle" fill="{p["accent"]}" font-family="ui-monospace,Menlo,Consolas,monospace" font-size="12" font-weight="800">{pct:.1f}%</text>\n'
        + f'  <text x="{dial_cx:.0f}" y="189" text-anchor="middle" fill="{p["muted"]}" font-family="ui-monospace,Menlo,Consolas,monospace" font-size="8.5">BLOOD DIAL</text>\n'
        + f'  <text x="{w - 22}" y="{h - 7}" text-anchor="end" fill="{p["muted"]}" font-family="ui-monospace,Menlo,Consolas,monospace" font-size="8">bank.bloodpkgs.org/?app={xml_escape(app["id"])}</text>\n'
        + "</svg>\n"
    )
