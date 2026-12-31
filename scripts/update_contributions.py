#!/usr/bin/env python3
"""
Fetch live GitHub yearly contributions for a user (zero external dependencies)
and generate matching 3D Isometric Monochrome Contribution Skyline SVGs:
  - contrib-dark.svg
  - contrib-light.svg

100% pure SMIL animations, valid XML, GitHub-compatible, dark & light redesigned separately.
"""
import argparse
import datetime
import math
import os
import re
import urllib.request
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape

MONTH_ABBR = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def fetch_contributions_html(username, local_html=None):
    if local_html and os.path.exists(local_html):
        with open(local_html, "r", encoding="utf-8") as f:
            return f.read()
    url = f"https://github.com/users/{username}/contributions"
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (compatible; GitHubProfileContribBot/1.0)",
            "Accept": "text/html,application/xhtml+xml",
        },
    )
    with urllib.request.urlopen(req, timeout=25) as resp:
        return resp.read().decode("utf-8", errors="replace")


def parse_contributions(html):
    """
    Parse every day's (date, level, count, week_idx, day_idx) from GitHub's contributions HTML.
    """
    # Map tooltip ID -> count
    tip_counts = {}
    for comp_id, tip_text in re.findall(r'for="(contribution-day-component-[^"]+)"[^>]*>([^<]+)<', html):
        m = re.match(r"(\d+)\s+contribution", tip_text.strip())
        tip_counts[comp_id] = int(m.group(1)) if m else 0

    # Extract each day cell with date, id (encodes day-week), and level
    day_entries = []
    for tag in re.findall(r"<td\b[^>]*data-date=\"\d{4}-\d{2}-\d{2}\"[^>]*>", html):
        m_date = re.search(r'data-date="(\d{4}-\d{2}-\d{2})"', tag)
        m_lvl = re.search(r'data-level="(\d)"', tag)
        m_id = re.search(r'id="(contribution-day-component-(\d+)-(\d+))"', tag)
        if not (m_date and m_lvl and m_id):
            continue
        date_str = m_date.group(1)
        level = int(m_lvl.group(1))
        comp_id = m_id.group(1)
        day_idx = int(m_id.group(2))   # 0=Sun .. 6=Sat
        week_idx = int(m_id.group(3))  # 0 .. 52
        count = tip_counts.get(comp_id, 0)
        day_entries.append({
            "date": date_str,
            "level": level,
            "count": count,
            "day": day_idx,
            "week": week_idx,
        })

    day_entries.sort(key=lambda x: x["date"])

    # Yearly total from GitHub header if present, else sum of day counts
    m_hdr = re.search(r"([\d,]+)\s+contributions?\s+in\s+the\s+last\s+year", html)
    if m_hdr:
        total = int(m_hdr.group(1).replace(",", ""))
    else:
        total = sum(d["count"] for d in day_entries)

    # Compute exact real stats
    active_days = sum(1 for d in day_entries if d["count"] > 0 or d["level"] > 0)
    longest_streak = 0
    cur_streak = 0
    peak_day = {"date": "", "count": 0, "week": 0, "day": 0}
    for d in day_entries:
        if d["count"] > 0 or d["level"] > 0:
            cur_streak += 1
            if cur_streak > longest_streak:
                longest_streak = cur_streak
        else:
            cur_streak = 0
        if d["count"] > peak_day["count"]:
            peak_day = d

    return {
        "days": day_entries,
        "total": total,
        "total_days": len(day_entries),
        "active_days": active_days,
        "longest_streak": longest_streak,
        "peak_day": peak_day,
    }


def format_short_date(iso_date):
    if not iso_date:
        return "—"
    dt = datetime.date.fromisoformat(iso_date)
    return f"{MONTH_ABBR[dt.month - 1]} {dt.day}"


def build_contrib_svg(data, username, theme="dark"):
    is_dark = theme == "dark"

    if is_dark:
        c = {
            "bg0": "#050507",
            "bg1": "#0A0B0F",
            "bg2": "#121318",
            "chrome": "#0C0D12",
            "panel": "#13151B",
            "panel_op": "0.52",
            "pill": "#15171F",
            "pill_op": "0.78",
            "border_hi": "#FFFFFF",
            "border_op": "0.18",
            "border_soft": "0.09",
            "divider": "#FFFFFF",
            "divider_op": "0.10",
            "text_hi": "#FAFAFA",
            "text_mid": "#D4D4D8",
            "text_dim": "#A1A1AA",
            "text_muted": "#71717A",
            "grid": "#FFFFFF",
            "grid_op": "0.04",
            "glow": "#FFFFFF",
            "glow_op": "0.08",
            "shadow": "#000000",
            "shadow_op": "0.55",
            "dot_r": "#A35C5C",
            "dot_y": "#AB9059",
            "dot_g": "#5E9475",
            # 5 Monochrome 3D Prism Shading Levels: (top, front_face, right_face, edge_stroke)
            "levels": [
                ("#1C1E26", "#14161D", "#0E1016", "rgba(255,255,255,0.08)"),  # L0
                ("#52525B", "#3A3A42", "#27272E", "rgba(255,255,255,0.14)"),  # L1
                ("#8F8F99", "#6B6B75", "#4D4D56", "rgba(255,255,255,0.20)"),  # L2
                ("#CECED6", "#9E9EA8", "#74747E", "rgba(255,255,255,0.26)"),  # L3
                ("#FFFFFF", "#D4D4DC", "#9A9AA6", "rgba(255,255,255,0.40)"),  # L4
            ],
            "wisp": "#FFFFFF",
        }
    else:
        c = {
            "bg0": "#FFFFFF",
            "bg1": "#F6F6F8",
            "bg2": "#EAEAEF",
            "chrome": "#F3F3F6",
            "panel": "#FFFFFF",
            "panel_op": "0.78",
            "pill": "#F4F4F6",
            "pill_op": "0.94",
            "border_hi": "#09090B",
            "border_op": "0.14",
            "border_soft": "0.08",
            "divider": "#09090B",
            "divider_op": "0.09",
            "text_hi": "#09090B",
            "text_mid": "#27272A",
            "text_dim": "#52525B",
            "text_muted": "#71717A",
            "grid": "#09090B",
            "grid_op": "0.042",
            "glow": "#09090B",
            "glow_op": "0.04",
            "shadow": "#09090B",
            "shadow_op": "0.10",
            "dot_r": "#C96A6A",
            "dot_y": "#C4A055",
            "dot_g": "#5D9E78",
            # Light theme: Alabaster base tiles -> Obsidian architectural pillars!
            "levels": [
                ("#ECECF0", "#DFDFE5", "#D2D2DA", "rgba(9,9,11,0.08)"),       # L0
                ("#B8B8C2", "#9D9DA8", "#858591", "rgba(9,9,11,0.13)"),       # L1
                ("#7C7C87", "#61616C", "#4B4B55", "rgba(9,9,11,0.18)"),       # L2
                ("#42424B", "#2D2D35", "#1F1F26", "rgba(9,9,11,0.22)"),       # L3
                ("#18181D", "#0E0E12", "#060609", "rgba(9,9,11,0.32)"),       # L4
            ],
            "wisp": "#09090B",
        }

    days = data["days"]
    max_week = max((d["week"] for d in days), default=52)
    max_count = max((d["count"] for d in days), default=1)
    max_count = max(1, max_count)

    # Isometric Projection Basis (Panoramic 3D Skyline centered cleanly in 1180x392)
    # +w (weeks 0..52) goes right & slightly down; +d (days 0..6) goes left-down & forward
    wx, wy = 17.6, 1.55
    dx, dy = -11.5, 9.6

    # Center the 53x7 base parallelogram horizontally at x=590
    min_rel_x = 6 * dx
    max_rel_x = max_week * wx + wx * 0.84
    base_x0 = 590.0 - (min_rel_x + max_rel_x) * 0.5
    base_y0 = 136.0

    # Tile parallelogram edge vectors (0.82 gap factor for crisp architectural grooves)
    ux, uy = wx * 0.82, wy * 0.82
    vx, vy = dx * 0.82, dy * 0.82

    # Base architectural plinth shadow under entire 3D grid
    p_tl = (base_x0 - 8, base_y0 - 4)
    p_tr = (base_x0 + (max_week + 1) * wx + 6, base_y0 + (max_week + 1) * wy - 2)
    p_br = (p_tr[0] + 7 * dx, p_tr[1] + 7 * dy + 6)
    p_bl = (p_tl[0] + 7 * dx - 4, p_tl[1] + 7 * dy + 4)
    plinth_pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in [p_tl, p_tr, p_br, p_bl])

    # Sort strictly in occlusion-exact painter's order: d ascending, then w ascending
    days_sorted = sorted(days, key=lambda item: (item["day"], item["week"]))

    prisms_svg = []
    peak_coords = (590.0, 140.0)
    peak_h = 0.0

    for item in days_sorted:
        w = item["week"]
        d = item["day"]
        cnt = item["count"]
        lvl = max(0, min(4, item["level"]))

        bx = base_x0 + w * wx + d * dx
        by = base_y0 + w * wy + d * dy

        if cnt <= 0 and lvl == 0:
            h = 2.6
        else:
            # Smooth square-root elevation so both moderate & peak days read dramatically in 3D
            ratio = math.sqrt(max(1, cnt) / max_count)
            h = 8.0 + ratio * 84.0

        # Base corners
        p0 = (bx, by)
        p1 = (bx + ux, by + uy)
        p2 = (bx + ux + vx, by + uy + vy)
        p3 = (bx + vx, by + vy)

        # Elevated top corners
        t0 = (p0[0], p0[1] - h)
        t1 = (p1[0], p1[1] - h)
        t2 = (p2[0], p2[1] - h)
        t3 = (p3[0], p3[1] - h)

        if cnt == data["peak_day"]["count"] and cnt > 0 and h >= peak_h:
            peak_h = h
            peak_coords = ((t0[0] + t2[0]) * 0.5, (t0[1] + t2[1]) * 0.5)

        top_col, front_col, right_col, stroke_col = c["levels"][lvl]

        top_pts = f"{t0[0]:.1f},{t0[1]:.1f} {t1[0]:.1f},{t1[1]:.1f} {t2[0]:.1f},{t2[1]:.1f} {t3[0]:.1f},{t3[1]:.1f}"
        front_pts = f"{p3[0]:.1f},{p3[1]:.1f} {p2[0]:.1f},{p2[1]:.1f} {t2[0]:.1f},{t2[1]:.1f} {t3[0]:.1f},{t3[1]:.1f}"
        right_pts = f"{p2[0]:.1f},{p2[1]:.1f} {p1[0]:.1f},{p1[1]:.1f} {t1[0]:.1f},{t1[1]:.1f} {t2[0]:.1f},{t2[1]:.1f}"

        # Draw front face, right face, then top specular face
        prisms_svg.append(
            f'<g>'
            f'<polygon points="{front_pts}" fill="{front_col}" stroke="{stroke_col}" stroke-width="0.45"/>'
            f'<polygon points="{right_pts}" fill="{right_col}" stroke="{stroke_col}" stroke-width="0.45"/>'
            f'<polygon points="{top_pts}" fill="{top_col}" stroke="{stroke_col}" stroke-width="0.5"/>'
            f'</g>'
        )

    # Month labels neatly placed along the front isometric edge (day = 7.4)
    seen_months = set()
    month_labels_svg = []
    last_label_x = -999.0
    for item in sorted(days, key=lambda x: x["date"]):
        if item["day"] != 0:
            continue
        dt = datetime.date.fromisoformat(item["date"])
        ym = (dt.year, dt.month)
        if ym in seen_months:
            continue
        seen_months.add(ym)
        mx = base_x0 + item["week"] * wx + 7.2 * dx + 6.0
        my = base_y0 + item["week"] * wy + 7.2 * dy + 14.0
        if mx - last_label_x < 46.0:
            continue
        last_label_x = mx
        month_labels_svg.append(
            f'<text x="{mx:.1f}" y="{my:.1f}" class="axis-lbl" fill="{c["text_muted"]}">{MONTH_ABBR[dt.month - 1].upper()}</text>'
        )

    # Delicate Poetic Scent Wisp rising gently from the tallest peak pillar!
    pk_x, pk_y = peak_coords
    wisp_path = (
        f"M {pk_x:.1f} {pk_y - 4:.1f} "
        f"C {pk_x - 28:.1f} {pk_y - 26:.1f}, {pk_x + 34:.1f} {pk_y - 44:.1f}, {pk_x - 10:.1f} {max(66.0, pk_y - 68):.1f}"
    )

    # Real Data Telemetry Pills (Bottom Row y=330..366)
    peak_label = f'{data["peak_day"]["count"]} ({format_short_date(data["peak_day"]["date"])})' if data["peak_day"]["count"] > 0 else "0"
    stats = [
        ("YEARLY TOTAL", f'{data["total"]:,}', 36, 206),
        ("ACTIVE DAYS", f'{data["active_days"]} / {data["total_days"]}', 254, 206),
        ("LONGEST STREAK", f'{data["longest_streak"]} days', 472, 206),
        ("PEAK DAY", peak_label, 690, 224),
    ]
    stats_svg = []
    for idx, (lbl, val, sx, sw) in enumerate(stats):
        beg = 0.25 + idx * 0.08
        stats_svg.append(
            f'<g opacity="0">'
            f'<animate attributeName="opacity" from="0" to="1" dur="0.35s" begin="{beg:.2f}s" fill="freeze"/>'
            f'<rect x="{sx}" y="328" width="{sw}" height="42" rx="10" fill="{c["pill"]}" fill-opacity="{c["pill_op"]}" '
            f'stroke="{c["border_hi"]}" stroke-opacity="{c["border_op"]}" stroke-width="0.9"/>'
            f'<text x="{sx + 14}" y="344" class="stat-lbl" fill="{c["text_muted"]}">{escape(lbl)}</text>'
            f'<text x="{sx + 14}" y="361" class="stat-val" fill="{c["text_hi"]}">{escape(val)}</text>'
            f'</g>'
        )

    # 3D Isometric 5-Level Legend on bottom-right (x=930..1144)
    legend_svg = []
    lx0 = 986.0
    for lv in range(5):
        top_col, front_col, right_col, stroke_col = c["levels"][lv]
        cx_l = lx0 + lv * 22.0
        cy_l = 354.0
        lh = 3.0 + lv * 3.2
        lu_x, lu_y = 8.0, 1.0
        lv_x, lv_y = -5.5, 4.8
        p0 = (cx_l, cy_l)
        p1 = (cx_l + lu_x, cy_l + lu_y)
        p2 = (cx_l + lu_x + lv_x, cy_l + lu_y + lv_y)
        p3 = (cx_l + lv_x, cy_l + lv_y)
        t0, t1, t2, t3 = (p0[0], p0[1]-lh), (p1[0], p1[1]-lh), (p2[0], p2[1]-lh), (p3[0], p3[1]-lh)
        legend_svg.append(
            f'<polygon points="{p3[0]:.1f},{p3[1]:.1f} {p2[0]:.1f},{p2[1]:.1f} {t2[0]:.1f},{t2[1]:.1f} {t3[0]:.1f},{t3[1]:.1f}" fill="{front_col}"/>'
            f'<polygon points="{p2[0]:.1f},{p2[1]:.1f} {p1[0]:.1f},{p1[1]:.1f} {t1[0]:.1f},{t1[1]:.1f} {t2[0]:.1f},{t2[1]:.1f}" fill="{right_col}"/>'
            f'<polygon points="{t0[0]:.1f},{t0[1]:.1f} {t1[0]:.1f},{t1[1]:.1f} {t2[0]:.1f},{t2[1]:.1f} {t3[0]:.1f},{t3[1]:.1f}" fill="{top_col}" stroke="{stroke_col}" stroke-width="0.4"/>'
        )

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1180" height="392" viewBox="0 0 1180 392" role="img" aria-label="GitHub 3D Isometric Monochrome Yearly Contribution Skyline for {escape(username)}: {data['total']:,} contributions in the last year across {data['active_days']} active days.">
  <defs>
    <linearGradient id="cBgGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{c['bg0']}"/>
      <stop offset="52%" stop-color="{c['bg1']}"/>
      <stop offset="100%" stop-color="{c['bg2']}"/>
    </linearGradient>

    <radialGradient id="cStudioLight" cx="56%" cy="44%" r="48%">
      <stop offset="0%" stop-color="{c['glow']}" stop-opacity="{c['glow_op']}"/>
      <stop offset="100%" stop-color="{c['bg0']}" stop-opacity="0"/>
      <animate attributeName="cx" values="52%;60%;52%" dur="18s" repeatCount="indefinite"/>
    </radialGradient>

    <linearGradient id="cShimmer" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{c['border_hi']}" stop-opacity="0.06"/>
      <stop offset="50%" stop-color="{c['border_hi']}" stop-opacity="{float(c['border_op'])*2.2:.2f}">
        <animate attributeName="offset" values="0.1;0.9;0.1" dur="10s" repeatCount="indefinite"/>
      </stop>
      <stop offset="100%" stop-color="{c['border_hi']}" stop-opacity="0.06"/>
    </linearGradient>

    <pattern id="cMicroGrid" width="28" height="28" patternUnits="userSpaceOnUse">
      <path d="M 28 0 L 0 0 0 28" fill="none" stroke="{c['grid']}" stroke-opacity="{c['grid_op']}" stroke-width="0.7"/>
    </pattern>

    <filter id="cGlow" x="-60%" y="-60%" width="220%" height="220%">
      <feGaussianBlur stdDeviation="2.2" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>

    <filter id="cPlinthShadow" x="-5%" y="-10%" width="110%" height="130%">
      <feDropShadow dx="0" dy="10" stdDeviation="10" flood-color="{c['shadow']}" flood-opacity="{float(c['shadow_op'])*0.65:.2f}"/>
    </filter>

    <clipPath id="cOuterClip">
      <rect x="12" y="12" width="1156" height="368" rx="22"/>
    </clipPath>
  </defs>

  <style>
    .hdr-txt {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; font-size: 11px; font-weight: 600; letter-spacing: 0.13em; }}
    .hdr-sub {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; font-size: 10.5px; letter-spacing: 0.05em; }}
    .axis-lbl {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; font-size: 9.5px; letter-spacing: 0.10em; }}
    .stat-lbl {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; font-size: 9px; font-weight: 600; letter-spacing: 0.12em; }}
    .stat-val {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; font-size: 13.5px; font-weight: 700; }}
    .leg-txt {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; font-size: 9px; letter-spacing: 0.10em; }}
  </style>

  <g clip-path="url(#cOuterClip)">
    <!-- Studio Monochrome Surface -->
    <rect x="12" y="12" width="1156" height="368" fill="url(#cBgGrad)"/>
    <rect x="12" y="12" width="1156" height="368" fill="url(#cMicroGrid)"/>
    <rect x="12" y="12" width="1156" height="368" fill="url(#cStudioLight)"/>

    <!-- Top Chrome Header -->
    <rect x="12" y="12" width="1156" height="44" fill="{c['chrome']}" fill-opacity="0.88"/>
    <line x1="12" y1="56" x2="1168" y2="56" stroke="{c['divider']}" stroke-opacity="{c['divider_op']}" stroke-width="1"/>

    <circle cx="38" cy="34" r="4.6" fill="{c['dot_r']}" fill-opacity="0.85"/>
    <circle cx="55" cy="34" r="4.6" fill="{c['dot_y']}" fill-opacity="0.85"/>
    <circle cx="72" cy="34" r="4.6" fill="{c['dot_g']}" fill-opacity="0.85"/>

    <text x="98" y="38" class="hdr-txt" fill="{c['text_hi']}">ACTIVITY.MAP</text>
    <text x="218" y="38" class="hdr-sub" fill="{c['text_muted']}">·  3D.CONTRIBUTION.SKYLINE</text>

    <!-- Live Yearly Total Badge -->
    <rect x="854" y="22" width="292" height="24" rx="12" fill="{c['pill']}" fill-opacity="{c['pill_op']}" stroke="{c['border_hi']}" stroke-opacity="{c['border_op']}" stroke-width="0.9"/>
    <text x="1000" y="37.5" text-anchor="middle" class="hdr-sub" fill="{c['text_mid']}">{data['total']:,} CONTRIBUTIONS · LAST YEAR</text>

    <!-- 3D Architectural Base Plinth -->
    <polygon points="{plinth_pts}" fill="{c['panel']}" fill-opacity="{c['panel_op']}" stroke="{c['border_hi']}" stroke-opacity="{c['border_op']}" stroke-width="1" filter="url(#cPlinthShadow)"/>

    <!-- 3D Isometric Monochrome Contribution Skyline (Painter's Order) -->
    <g opacity="0">
      <animate attributeName="opacity" from="0" to="1" dur="0.55s" begin="0.12s" fill="freeze"/>
      {"".join(prisms_svg)}
    </g>

    <!-- Month Markers Along Front Isometric Edge -->
    {"".join(month_labels_svg)}

    <!-- Poetic Rising Scent Wisp Above Tallest Peak Pillar -->
    <path d="{wisp_path}" fill="none" stroke="{c['wisp']}" stroke-opacity="0.22" stroke-width="0.9" stroke-dasharray="3 4"/>
    <circle r="2.0" fill="{c['wisp']}" filter="url(#cGlow)">
      <animateMotion path="{wisp_path}" dur="4.6s" repeatCount="indefinite"/>
      <animate attributeName="opacity" values="0;0.9;0" keyTimes="0;0.35;1" dur="4.6s" repeatCount="indefinite"/>
    </circle>
    <circle r="1.5" fill="{c['wisp']}" filter="url(#cGlow)">
      <animateMotion path="{wisp_path}" dur="4.6s" begin="2.3s" repeatCount="indefinite"/>
      <animate attributeName="opacity" values="0;0.75;0" keyTimes="0;0.35;1" dur="4.6s" begin="2.3s" repeatCount="indefinite"/>
    </circle>

    <!-- Bottom Telemetry Divider -->
    <line x1="36" y1="318" x2="1144" y2="318" stroke="{c['divider']}" stroke-opacity="{c['divider_op']}" stroke-width="1"/>

    <!-- Real Yearly Telemetry Pills -->
    {"".join(stats_svg)}

    <!-- 3D Monochrome Scale Legend -->
    <text x="968" y="354" text-anchor="end" class="leg-txt" fill="{c['text_muted']}">LESS</text>
    {"".join(legend_svg)}
    <text x="1104" y="354" class="leg-txt" fill="{c['text_muted']}">MORE</text>
  </g>

  <rect x="12.5" y="12.5" width="1155" height="367" rx="22" fill="none" stroke="url(#cShimmer)" stroke-width="1.2"/>
</svg>
'''
    return svg


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--username", default="dangnguyengroup23")
    parser.add_argument("--out-dir", default=".")
    parser.add_argument("--local-html", default=None)
    args = parser.parse_args()

    html = fetch_contributions_html(args.username, local_html=args.local_html)
    data = parse_contributions(html)

    dark_path = os.path.join(args.out_dir, "contrib-dark.svg")
    light_path = os.path.join(args.out_dir, "contrib-light.svg")

    dark_svg = build_contrib_svg(data, args.username, theme="dark")
    light_svg = build_contrib_svg(data, args.username, theme="light")

    with open(dark_path, "w", encoding="utf-8") as f:
        f.write(dark_svg)
    with open(light_path, "w", encoding="utf-8") as f:
        f.write(light_svg)

    ET.parse(dark_path)
    ET.parse(light_path)

    print(
        f"Updated 3D Monochrome Contribution Skyline for @{args.username}: "
        f"{data['total']:,} contributions | {data['active_days']}/{data['total_days']} active days | "
        f"streak={data['longest_streak']}d | peak={data['peak_day']['count']} ({data['peak_day']['date']})"
    )


if __name__ == "__main__":
    main()
