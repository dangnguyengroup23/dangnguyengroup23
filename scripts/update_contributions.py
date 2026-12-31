#!/usr/bin/env python3
"""
Fetch live GitHub yearly contributions for a user (zero external dependencies)
and generate a matching 3D Monochrome Botanical Growth Grove SVG pair:
  - contrib-dark.svg
  - contrib-light.svg

Every active day grows a 3D monochrome botanical form on its isometric earth tile:
  L0 -> Bare isometric earth tile
  L1 -> Sprout (seed + delicate stem + tiny leaf bud)
  L2 -> Young Sapling (slender trunk + 3D faceted monochrome crown)
  L3 -> Mature Tree (sculpted trunk + 2-tier 3D shaded monochrome canopy)
  L4 -> Ancient Neural Tree (tall trunk + 3-tier monumental 3D canopy + crown node)

Ultra-lightweight SMIL (zero heavy blur filters on animated nodes = 60 FPS smooth).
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
    tip_counts = {}
    for comp_id, tip_text in re.findall(r'for="(contribution-day-component-[^"]+)"[^>]*>([^<]+)<', html):
        m = re.match(r"(\d+)\s+contribution", tip_text.strip())
        tip_counts[comp_id] = int(m.group(1)) if m else 0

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
        day_idx = int(m_id.group(2))
        week_idx = int(m_id.group(3))
        count = tip_counts.get(comp_id, 0)
        day_entries.append({
            "date": date_str,
            "level": level,
            "count": count,
            "day": day_idx,
            "week": week_idx,
        })

    day_entries.sort(key=lambda x: x["date"])

    m_hdr = re.search(r"([\d,]+)\s+contributions?\s+in\s+the\s+last\s+year", html)
    total = int(m_hdr.group(1).replace(",", "")) if m_hdr else sum(d["count"] for d in day_entries)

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


def render_3d_tree_canopy_tier(cx, cy, rw, rh, col_lit, col_mid, col_shd, stroke_col):
    """
    Render one sculpted 3D faceted monochrome canopy tier (left-lit facet + right-shadow facet
    + crisp top highlight diamond) so every tree reads unmistakably as 3D botanical architecture!
    """
    apex_x, apex_y = cx, cy - rh
    left_x, left_y = cx - rw, cy + rh * 0.12
    mid_x, mid_y = cx, cy + rh * 0.42
    right_x, right_y = cx + rw, cy + rh * 0.12
    # Left sunlit slope
    left_face = f"{apex_x:.1f},{apex_y:.1f} {left_x:.1f},{left_y:.1f} {mid_x:.1f},{mid_y:.1f}"
    # Right shadowed slope
    right_face = f"{apex_x:.1f},{apex_y:.1f} {mid_x:.1f},{mid_y:.1f} {right_x:.1f},{right_y:.1f}"
    return (
        f'<polygon points="{left_face}" fill="{col_lit}" stroke="{stroke_col}" stroke-width="0.45"/>'
        f'<polygon points="{right_face}" fill="{col_shd}" stroke="{stroke_col}" stroke-width="0.45"/>'
    )


def render_botanical_tree(cx, cy, level, count, max_count, pal):
    """
    Render a stylized 3D Monochrome Tree growing out of (cx, cy) based on contribution intensity:
      L1: Delicate Sprout (seed + curved stem + 2 tiny monochrome leaves)
      L2: Young Sapling (slender trunk + single sculpted 3D faceted crown)
      L3: Mature Tree (trunk + 2-tier overlapping 3D monochrome canopy)
      L4: Ancient Neural Tree (tall sculpted trunk + 3-tier monumental canopy + radiant apex node)
    Returns (svg_markup, apex_y).
    """
    ratio = math.sqrt(max(1, count) / max(1, max_count))
    trunk_col = pal["trunk"]
    trunk_shd = pal["trunk_shd"]
    lit, mid, shd, stroke = pal["canopy"][level]

    if level <= 1:
        # Delicate Sprout growing from a monochrome Seed
        h = 9.0 + ratio * 10.0
        apex_y = cy - h
        parts = [
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="1.5" fill="{lit}"/>',
            f'<line x1="{cx:.1f}" y1="{cy:.1f}" x2="{cx:.1f}" y2="{apex_y:.1f}" stroke="{trunk_col}" stroke-width="1.15" stroke-linecap="round"/>',
            f'<ellipse cx="{cx-2.8:.1f}" cy="{apex_y+2.2:.1f}" rx="3.1" ry="1.4" transform="rotate(-28 {cx-2.8:.1f} {apex_y+2.2:.1f})" fill="{lit}"/>',
            f'<ellipse cx="{cx+2.6:.1f}" cy="{apex_y+3.0:.1f}" rx="2.7" ry="1.2" transform="rotate(26 {cx+2.6:.1f} {apex_y+3.0:.1f})" fill="{shd}"/>',
        ]
        return "".join(parts), apex_y

    if level == 2:
        # Young 3D Sapling (trunk + 1 crisp sculpted 3D crown)
        trunk_h = 11.0 + ratio * 12.0
        rw, rh = 6.2, 11.5
        crown_y = cy - trunk_h
        apex_y = crown_y - rh
        parts = [
            f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="4.2" ry="1.5" fill="{pal["ground_shd"]}"/>',
            f'<polygon points="{cx-1.2:.1f},{cy:.1f} {cx:.1f},{cy+0.5:.1f} {cx:.1f},{crown_y+2:.1f} {cx-0.8:.1f},{crown_y+2:.1f}" fill="{trunk_col}"/>',
            f'<polygon points="{cx:.1f},{cy+0.5:.1f} {cx+1.2:.1f},{cy:.1f} {cx+0.8:.1f},{crown_y+2:.1f} {cx:.1f},{crown_y+2:.1f}" fill="{trunk_shd}"/>',
            render_3d_tree_canopy_tier(cx, crown_y, rw, rh, lit, mid, shd, stroke),
        ]
        return "".join(parts), apex_y

    if level == 3:
        # Mature 3D Tree (sculpted trunk + 2-tier layered monochrome canopy)
        trunk_h = 16.0 + ratio * 22.0
        y1 = cy - trunk_h
        rw1, rh1 = 8.4, 13.5
        y2 = y1 - 8.2
        rw2, rh2 = 6.4, 12.0
        apex_y = y2 - rh2
        parts = [
            f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="5.8" ry="2.0" fill="{pal["ground_shd"]}"/>',
            f'<polygon points="{cx-1.8:.1f},{cy:.1f} {cx:.1f},{cy+0.7:.1f} {cx:.1f},{y1+3:.1f} {cx-1.0:.1f},{y1+3:.1f}" fill="{trunk_col}"/>',
            f'<polygon points="{cx:.1f},{cy+0.7:.1f} {cx+1.8:.1f},{cy:.1f} {cx+1.0:.1f},{y1+3:.1f} {cx:.1f},{y1+3:.1f}" fill="{trunk_shd}"/>',
            render_3d_tree_canopy_tier(cx, y1, rw1, rh1, mid, mid, shd, stroke),
            render_3d_tree_canopy_tier(cx, y2, rw2, rh2, lit, mid, shd, stroke),
        ]
        return "".join(parts), apex_y

    # Level 4: Towering 3D Ancient Neural Tree (flared trunk + 3-tier grand canopy + glowing apex node!)
    trunk_h = 22.0 + ratio * 34.0
    y1 = cy - trunk_h
    y2 = y1 - 9.2
    y3 = y2 - 8.6
    rw1, rh1 = 10.6, 15.0
    rw2, rh2 = 8.6, 13.5
    rw3, rh3 = 6.2, 11.8
    apex_y = y3 - rh3
    parts = [
        f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="7.6" ry="2.5" fill="{pal["ground_shd"]}"/>',
        f'<polygon points="{cx-2.4:.1f},{cy:.1f} {cx:.1f},{cy+0.9:.1f} {cx:.1f},{y1+4:.1f} {cx-1.2:.1f},{y1+4:.1f}" fill="{trunk_col}"/>',
        f'<polygon points="{cx:.1f},{cy+0.9:.1f} {cx+2.4:.1f},{cy:.1f} {cx+1.2:.1f},{y1+4:.1f} {cx:.1f},{y1+4:.1f}" fill="{trunk_shd}"/>',
        render_3d_tree_canopy_tier(cx, y1, rw1, rh1, mid, mid, shd, stroke),
        render_3d_tree_canopy_tier(cx, y2, rw2, rh2, lit, mid, shd, stroke),
        render_3d_tree_canopy_tier(cx, y3, rw3, rh3, lit, lit, mid, stroke),
        # Subtle luminous neural seed/crown star at apex
        f'<circle cx="{cx:.1f}" cy="{apex_y-1.2:.1f}" r="1.8" fill="{pal["apex"]}"/>',
    ]
    return "".join(parts), apex_y


def build_contrib_svg(data, username, theme="dark"):
    is_dark = theme == "dark"

    if is_dark:
        c = {
            "bg0": "#050507",
            "bg1": "#0A0B0F",
            "bg2": "#121318",
            "chrome": "#0C0D12",
            "panel": "#13151B",
            "panel_op": "0.54",
            "pill": "#15171F",
            "pill_op": "0.78",
            "border_hi": "#FFFFFF",
            "border_op": "0.18",
            "divider": "#FFFFFF",
            "divider_op": "0.10",
            "text_hi": "#FAFAFA",
            "text_mid": "#D4D4D8",
            "text_dim": "#A1A1AA",
            "text_muted": "#71717A",
            "grid": "#FFFFFF",
            "grid_op": "0.04",
            "glow": "#FFFFFF",
            "glow_op": "0.075",
            "dot_r": "#A35C5C",
            "dot_y": "#AB9059",
            "dot_g": "#5E9475",
            "tile_top": "#1A1C24",
            "tile_front": "#12141B",
            "tile_right": "#0C0E14",
            "tile_stroke": "rgba(255,255,255,0.07)",
            "tile_active_top": "#262934",
            "leaf": "#FAFAFA",
            "botanical": {
                "trunk": "#A1A1AA",
                "trunk_shd": "#52525B",
                "ground_shd": "rgba(0,0,0,0.45)",
                "apex": "#FFFFFF",
                "canopy": {
                    1: ("#A1A1AA", "#71717A", "#52525B", "rgba(255,255,255,0.14)"),
                    2: ("#D4D4D8", "#9E9EA8", "#6B6B75", "rgba(255,255,255,0.18)"),
                    3: ("#ECECF0", "#B4B4BE", "#7A7A86", "rgba(255,255,255,0.22)"),
                    4: ("#FFFFFF", "#D4D4DC", "#8F8F9C", "rgba(255,255,255,0.32)"),
                },
            },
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
            "divider": "#09090B",
            "divider_op": "0.09",
            "text_hi": "#09090B",
            "text_mid": "#27272A",
            "text_dim": "#52525B",
            "text_muted": "#71717A",
            "grid": "#09090B",
            "grid_op": "0.042",
            "glow": "#09090B",
            "glow_op": "0.038",
            "dot_r": "#C96A6A",
            "dot_y": "#C4A055",
            "dot_g": "#5D9E78",
            "tile_top": "#EFEFF3",
            "tile_front": "#E2E2E8",
            "tile_right": "#D5D5DD",
            "tile_stroke": "rgba(9,9,11,0.08)",
            "tile_active_top": "#E3E3EA",
            "leaf": "#09090B",
            "botanical": {
                "trunk": "#52525B",
                "trunk_shd": "#27272A",
                "ground_shd": "rgba(9,9,11,0.14)",
                "apex": "#09090B",
                "canopy": {
                    1: ("#71717A", "#52525B", "#3F3F46", "rgba(9,9,11,0.14)"),
                    2: ("#52525B", "#3F3F46", "#27272A", "rgba(9,9,11,0.18)"),
                    3: ("#3F3F46", "#27272A", "#18181B", "rgba(9,9,11,0.22)"),
                    4: ("#27272A", "#18181B", "#09090B", "rgba(9,9,11,0.30)"),
                },
            },
        }

    days = data["days"]
    max_week = max((d["week"] for d in days), default=52)
    max_count = max(1, max((d["count"] for d in days), default=1))

    # Panoramic 3D Isometric Earth Grid centered cleanly in 1180x392
    wx, wy = 17.6, 1.55
    dx, dy = -11.5, 9.6

    min_rel_x = 6 * dx
    max_rel_x = max_week * wx + wx * 0.84
    base_x0 = 590.0 - (min_rel_x + max_rel_x) * 0.5
    base_y0 = 148.0

    ux, uy = wx * 0.82, wy * 0.82
    vx, vy = dx * 0.82, dy * 0.82

    # Base Ground Plinth
    p_tl = (base_x0 - 8, base_y0 - 4)
    p_tr = (base_x0 + (max_week + 1) * wx + 6, base_y0 + (max_week + 1) * wy - 2)
    p_br = (p_tr[0] + 7 * dx, p_tr[1] + 7 * dy + 6)
    p_bl = (p_tl[0] + 7 * dx - 4, p_tl[1] + 7 * dy + 4)
    plinth_pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in [p_tl, p_tr, p_br, p_bl])

    # Painter's Algorithm Order: d ascending, then w ascending
    days_sorted = sorted(days, key=lambda item: (item["day"], item["week"]))

    tiles_svg = []
    trees_svg = []
    peak_top = (860.0, 120.0)
    best_h = -1.0

    for item in days_sorted:
        w = item["week"]
        d = item["day"]
        cnt = item["count"]
        lvl = max(0, min(4, item["level"]))

        bx = base_x0 + w * wx + d * dx
        by = base_y0 + w * wy + d * dy

        # Crisp thin 3D isometric earth tile
        th = 2.4
        p0 = (bx, by)
        p1 = (bx + ux, by + uy)
        p2 = (bx + ux + vx, by + uy + vy)
        p3 = (bx + vx, by + vy)
        t0, t1, t2, t3 = (p0[0], p0[1]-th), (p1[0], p1[1]-th), (p2[0], p2[1]-th), (p3[0], p3[1]-th)

        top_fill = c["tile_active_top"] if (cnt > 0 or lvl > 0) else c["tile_top"]
        tiles_svg.append(
            f'<polygon points="{p3[0]:.1f},{p3[1]:.1f} {p2[0]:.1f},{p2[1]:.1f} {t2[0]:.1f},{t2[1]:.1f} {t3[0]:.1f},{t3[1]:.1f}" fill="{c["tile_front"]}"/>'
            f'<polygon points="{p2[0]:.1f},{p2[1]:.1f} {p1[0]:.1f},{p1[1]:.1f} {t1[0]:.1f},{t1[1]:.1f} {t2[0]:.1f},{t2[1]:.1f}" fill="{c["tile_right"]}"/>'
            f'<polygon points="{t0[0]:.1f},{t0[1]:.1f} {t1[0]:.1f},{t1[1]:.1f} {t2[0]:.1f},{t2[1]:.1f} {t3[0]:.1f},{t3[1]:.1f}" fill="{top_fill}" stroke="{c["tile_stroke"]}" stroke-width="0.45"/>'
        )

        # Grow a 3D Monochrome Botanical Tree on every active day!
        if cnt > 0 or lvl > 0:
            eff_lvl = max(1, lvl)
            cx_tile = (t0[0] + t2[0]) * 0.5
            cy_tile = (t0[1] + t2[1]) * 0.5
            tree_markup, apex_y = render_botanical_tree(cx_tile, cy_tile, eff_lvl, cnt, max_count, c["botanical"])
            trees_svg.append(tree_markup)
            if cnt == data["peak_day"]["count"] and (cy_tile - apex_y) > best_h:
                best_h = cy_tile - apex_y
                peak_top = (cx_tile, apex_y)

    # Month labels neatly along front isometric edge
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

    # 2 Ultra-lightweight drifting monochrome leaves from the tallest tree (ZERO blur filter = 60 FPS!)
    pk_x, pk_y = peak_top
    leaf_path_1 = f"M {pk_x:.1f} {pk_y + 6:.1f} C {pk_x - 28:.1f} {pk_y + 28:.1f}, {pk_x + 18:.1f} {pk_y + 56:.1f}, {pk_x - 16:.1f} {min(296.0, pk_y + 84):.1f}"
    leaf_path_2 = f"M {pk_x + 8:.1f} {pk_y + 12:.1f} C {pk_x + 34:.1f} {pk_y + 34:.1f}, {pk_x - 10:.1f} {pk_y + 60:.1f}, {pk_x + 22:.1f} {min(296.0, pk_y + 88):.1f}"

    # Real Data Telemetry Pills
    peak_label = f'{data["peak_day"]["count"]} ({format_short_date(data["peak_day"]["date"])})' if data["peak_day"]["count"] > 0 else "0"
    stats = [
        ("YEARLY TOTAL", f'{data["total"]:,}', 36, 200),
        ("ACTIVE DAYS", f'{data["active_days"]} / {data["total_days"]}', 248, 200),
        ("LONGEST STREAK", f'{data["longest_streak"]} days', 460, 200),
        ("PEAK DAY", peak_label, 672, 214),
    ]
    stats_svg = []
    for lbl, val, sx, sw in stats:
        stats_svg.append(
            f'<g>'
            f'<rect x="{sx}" y="328" width="{sw}" height="42" rx="10" fill="{c["pill"]}" fill-opacity="{c["pill_op"]}" '
            f'stroke="{c["border_hi"]}" stroke-opacity="{c["border_op"]}" stroke-width="0.9"/>'
            f'<text x="{sx + 14}" y="344" class="stat-lbl" fill="{c["text_muted"]}">{escape(lbl)}</text>'
            f'<text x="{sx + 14}" y="361" class="stat-val" fill="{c["text_hi"]}">{escape(val)}</text>'
            f'</g>'
        )

    # Mini Botanical Growth Legend: SEED -> ANCIENT (5 mini tree silhouettes!)
    legend_svg = []
    lx0 = 960.0
    ly_base = 362.0
    # L0 seed dot
    legend_svg.append(f'<circle cx="{lx0:.1f}" cy="{ly_base-2:.1f}" r="2.0" fill="{c["text_muted"]}"/>')
    # L1 sprout, L2 sapling, L3 mature, L4 ancient (scaled cleanly for legend)
    for lv, dx_off, fake_cnt in [(1, 22, 1), (2, 46, 8), (3, 72, 22), (4, 100, 48)]:
        mini_tree, _ = render_botanical_tree(lx0 + dx_off, ly_base, lv, fake_cnt, 180, c["botanical"])
        legend_svg.append(mini_tree)

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1180" height="392" viewBox="0 0 1180 392" role="img" aria-label="GitHub 3D Monochrome Growth Grove for {escape(username)}: {data['total']:,} contributions in the last year across {data['active_days']} active days.">
  <defs>
    <linearGradient id="cBgGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{c['bg0']}"/>
      <stop offset="52%" stop-color="{c['bg1']}"/>
      <stop offset="100%" stop-color="{c['bg2']}"/>
    </linearGradient>

    <radialGradient id="cStudioLight" cx="56%" cy="44%" r="48%">
      <stop offset="0%" stop-color="{c['glow']}" stop-opacity="{c['glow_op']}"/>
      <stop offset="100%" stop-color="{c['bg0']}" stop-opacity="0"/>
    </radialGradient>

    <linearGradient id="cBorder" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{c['border_hi']}" stop-opacity="0.08"/>
      <stop offset="50%" stop-color="{c['border_hi']}" stop-opacity="{float(c['border_op'])*1.6:.2f}"/>
      <stop offset="100%" stop-color="{c['border_hi']}" stop-opacity="0.08"/>
    </linearGradient>

    <pattern id="cMicroGrid" width="28" height="28" patternUnits="userSpaceOnUse">
      <path d="M 28 0 L 0 0 0 28" fill="none" stroke="{c['grid']}" stroke-opacity="{c['grid_op']}" stroke-width="0.7"/>
    </pattern>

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
    .leg-txt {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; font-size: 8.8px; letter-spacing: 0.10em; }}
  </style>

  <g clip-path="url(#cOuterClip)">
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
    <text x="218" y="38" class="hdr-sub" fill="{c['text_muted']}">·  3D.GROWTH.GROVE</text>

    <!-- Live Yearly Total Badge -->
    <rect x="854" y="22" width="292" height="24" rx="12" fill="{c['pill']}" fill-opacity="{c['pill_op']}" stroke="{c['border_hi']}" stroke-opacity="{c['border_op']}" stroke-width="0.9"/>
    <text x="1000" y="37.5" text-anchor="middle" class="hdr-sub" fill="{c['text_mid']}">{data['total']:,} CONTRIBUTIONS · LAST YEAR</text>

    <!-- 3D Isometric Earth Plinth -->
    <polygon points="{plinth_pts}" fill="{c['panel']}" fill-opacity="{c['panel_op']}" stroke="{c['border_hi']}" stroke-opacity="{c['border_op']}" stroke-width="1"/>

    <!-- Isometric Earth Tiles -->
    <g>{"".join(tiles_svg)}</g>

    <!-- 3D Monochrome Botanical Grove (Painter's Order: Sprouts -> Saplings -> Mature -> Ancient Trees!) -->
    <g>{"".join(trees_svg)}</g>

    <!-- Month Markers -->
    {"".join(month_labels_svg)}

    <!-- 2 Gentle Drifting Monochrome Leaves (Lightweight 60 FPS SMIL, zero blur) -->
    <ellipse rx="2.2" ry="1.0" fill="{c['leaf']}" opacity="0">
      <animateMotion path="{leaf_path_1}" dur="7.5s" repeatCount="indefinite" rotate="auto"/>
      <animate attributeName="opacity" values="0;0.78;0.60;0" keyTimes="0;0.18;0.80;1" dur="7.5s" repeatCount="indefinite"/>
    </ellipse>
    <ellipse rx="1.8" ry="0.9" fill="{c['leaf']}" opacity="0">
      <animateMotion path="{leaf_path_2}" dur="8.4s" begin="3.6s" repeatCount="indefinite" rotate="auto"/>
      <animate attributeName="opacity" values="0;0.68;0.50;0" keyTimes="0;0.18;0.80;1" dur="8.4s" begin="3.6s" repeatCount="indefinite"/>
    </ellipse>

    <!-- Bottom Telemetry Divider -->
    <line x1="36" y1="318" x2="1144" y2="318" stroke="{c['divider']}" stroke-opacity="{c['divider_op']}" stroke-width="1"/>

    <!-- Real Yearly Telemetry Pills -->
    {"".join(stats_svg)}

    <!-- Botanical Growth Legend (SEED -> GROVE) -->
    <text x="944" y="356" text-anchor="end" class="leg-txt" fill="{c['text_muted']}">SEED</text>
    {"".join(legend_svg)}
    <text x="1084" y="356" class="leg-txt" fill="{c['text_muted']}">GROVE</text>
  </g>

  <rect x="12.5" y="12.5" width="1155" height="367" rx="22" fill="none" stroke="url(#cBorder)" stroke-width="1.2"/>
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
        f"Updated 3D Monochrome Growth Grove for @{args.username}: "
        f"{data['total']:,} contributions | {data['active_days']}/{data['total_days']} active days | "
        f"streak={data['longest_streak']}d | peak={data['peak_day']['count']} ({data['peak_day']['date']})"
    )


if __name__ == "__main__":
    main()
