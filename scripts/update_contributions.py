#!/usr/bin/env python3
"""
Fetch live GitHub yearly contributions for a user (zero external dependencies)
and generate a matching 3D Monochrome Neural Grove SVG pair synchronized with VISUAL.MAP:
  - contrib-dark.svg
  - contrib-light.svg

Guardian Cat — Tít (Plush Chubby British Shorthair / Mèo Anh lông ngắn béo):
  Automatically follows a real-world Vietnam Time (UTC+7) daily schedule via GitHub Actions:
    * 10:00 – 18:00 (GMT+7): SLEEPING MODE — curled into a chubby plush croissant loaf
      under the grove with gentle breathing tummy, closed happy eyes, and floating z·z·Z!
    * 18:00 – 10:00 (GMT+7): AWAKE & ACTIVE MODE — roams around the 3D Neural Grove,
      pauses to sit and groom/lick his paw (washing his chubby cheek!), plays & hops
      at a falling leaf, and wanders calmly around the garden perimeter!

Ultra-lightweight 60 FPS SMIL (zero heavy blur filters).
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


def fetch_contributions_html(username, year=None, local_html=None):
    if local_html and os.path.exists(local_html):
        with open(local_html, "r", encoding="utf-8") as f:
            return f.read()
    url = f"https://github.com/users/{username}/contributions"
    if year is not None:
        url += f"?from={year}-01-01&to={year}-12-31"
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

    m_hdr = re.search(r"([\d,]+)\s+contributions?\s+in\s+(?:the\s+last\s+year|\d{4})", html)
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


def resolve_tit_mode(mode_arg, tz_offset_hours=7):
    if mode_arg in ("sleep", "awake"):
        return mode_arg
    now_local = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=tz_offset_hours)))
    # 10:00 AM to 6:00 PM (10 <= hour < 18) -> Sleeping! Otherwise Awake (roaming, grooming, playing)
    return "sleep" if (10 <= now_local.hour < 18) else "awake"


def render_neural_broad_tree(cx, cy, level, count, max_count, pal):
    """
    Pure sculpted 3D Monochrome Broad-Canopy Ancient Tree (clean botanical dome,
    zero neural lines/dots inside) matching VISUAL.MAP's rounded ancient tree silhouette.
    """
    ratio = math.sqrt(max(1, count) / max(1, max_count))
    trunk = pal["trunk"]
    trunk_shd = pal["trunk_shd"]
    lit, mid, shd, stroke = pal["canopy"][level]

    if level <= 1:
        h = 9.0 + ratio * 9.0
        top_y = cy - h
        parts = [
            f'<line x1="{cx:.1f}" y1="{cy:.1f}" x2="{cx:.1f}" y2="{top_y:.1f}" stroke="{trunk}" stroke-width="1.2" stroke-linecap="round"/>',
            f'<ellipse cx="{cx-2.6:.1f}" cy="{top_y+2.2:.1f}" rx="2.9" ry="1.4" transform="rotate(-26 {cx-2.6:.1f} {top_y+2.2:.1f})" fill="{lit}"/>',
            f'<ellipse cx="{cx+2.6:.1f}" cy="{top_y+2.8:.1f}" rx="2.5" ry="1.2" transform="rotate(24 {cx+2.6:.1f} {top_y+2.8:.1f})" fill="{shd}"/>',
        ]
        return "".join(parts), top_y

    if level == 2:
        trunk_h = 12.0 + ratio * 12.0
        cy_c = cy - trunk_h
        r = 6.4
        apex_y = cy_c - r - 1.5
        parts = [
            f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="4.4" ry="1.5" fill="{pal["ground_shd"]}"/>',
            f'<line x1="{cx:.1f}" y1="{cy:.1f}" x2="{cx:.1f}" y2="{cy_c+2:.1f}" stroke="{trunk}" stroke-width="2.1" stroke-linecap="round"/>',
            f'<ellipse cx="{cx+1.6:.1f}" cy="{cy_c+0.8:.1f}" rx="{r*1.02:.1f}" ry="{r*0.78:.1f}" fill="{shd}" stroke="{stroke}" stroke-width="0.4"/>',
            f'<ellipse cx="{cx-0.6:.1f}" cy="{cy_c-0.6:.1f}" rx="{r*0.92:.1f}" ry="{r*0.72:.1f}" fill="{mid}"/>',
            f'<ellipse cx="{cx-2.0:.1f}" cy="{cy_c-2.2:.1f}" rx="{r*0.60:.1f}" ry="{r*0.48:.1f}" fill="{lit}"/>',
        ]
        return "".join(parts), apex_y

    if level == 3:
        trunk_h = 18.0 + ratio * 20.0
        cy_c = cy - trunk_h
        r = 8.6
        apex_y = cy_c - r - 2.0
        parts = [
            f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="6.0" ry="2.0" fill="{pal["ground_shd"]}"/>',
            f'<polygon points="{cx-2.0:.1f},{cy:.1f} {cx:.1f},{cy+0.7:.1f} {cx:.1f},{cy_c+3:.1f} {cx-1.1:.1f},{cy_c+3:.1f}" fill="{trunk}"/>',
            f'<polygon points="{cx:.1f},{cy+0.7:.1f} {cx+2.0:.1f},{cy:.1f} {cx+1.1:.1f},{cy_c+3:.1f} {cx:.1f},{cy_c+3:.1f}" fill="{trunk_shd}"/>',
            f'<ellipse cx="{cx+4.2:.1f}" cy="{cy_c+1.0:.1f}" rx="{r*0.78:.1f}" ry="{r*0.58:.1f}" fill="{shd}" stroke="{stroke}" stroke-width="0.4"/>',
            f'<ellipse cx="{cx-4.2:.1f}" cy="{cy_c+0.6:.1f}" rx="{r*0.78:.1f}" ry="{r*0.60:.1f}" fill="{mid}" stroke="{stroke}" stroke-width="0.4"/>',
            f'<ellipse cx="{cx:.1f}" cy="{cy_c-1.8:.1f}" rx="{r*0.92:.1f}" ry="{r*0.68:.1f}" fill="{mid}"/>',
            f'<ellipse cx="{cx-2.2:.1f}" cy="{cy_c-3.4:.1f}" rx="{r*0.64:.1f}" ry="{r*0.48:.1f}" fill="{lit}"/>',
        ]
        return "".join(parts), apex_y

    trunk_h = 26.0 + ratio * 32.0
    cy_c = cy - trunk_h
    r = 11.0
    apex_y = cy_c - r - 3.0
    parts = [
        f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="8.0" ry="2.6" fill="{pal["ground_shd"]}"/>',
        f'<line x1="{cx:.1f}" y1="{cy-1:.1f}" x2="{cx-5.5:.1f}" y2="{cy+1.0:.1f}" stroke="{trunk}" stroke-width="1.4" stroke-linecap="round"/>',
        f'<line x1="{cx:.1f}" y1="{cy-1:.1f}" x2="{cx+5.5:.1f}" y2="{cy+1.0:.1f}" stroke="{trunk_shd}" stroke-width="1.4" stroke-linecap="round"/>',
        f'<polygon points="{cx-2.7:.1f},{cy:.1f} {cx:.1f},{cy+0.9:.1f} {cx:.1f},{cy_c+4:.1f} {cx-1.4:.1f},{cy_c+4:.1f}" fill="{trunk}"/>',
        f'<polygon points="{cx:.1f},{cy+0.9:.1f} {cx+2.7:.1f},{cy:.1f} {cx+1.4:.1f},{cy_c+4:.1f} {cx:.1f},{cy_c+4:.1f}" fill="{trunk_shd}"/>',
        f'<ellipse cx="{cx+6.4:.1f}" cy="{cy_c+1.6:.1f}" rx="{r*0.74:.1f}" ry="{r*0.52:.1f}" fill="{shd}" stroke="{stroke}" stroke-width="0.45"/>',
        f'<ellipse cx="{cx-6.4:.1f}" cy="{cy_c+1.2:.1f}" rx="{r*0.74:.1f}" ry="{r*0.54:.1f}" fill="{mid}" stroke="{stroke}" stroke-width="0.45"/>',
        f'<ellipse cx="{cx+3.0:.1f}" cy="{cy_c-1.8:.1f}" rx="{r*0.80:.1f}" ry="{r*0.62:.1f}" fill="{shd}"/>',
        f'<ellipse cx="{cx-1.2:.1f}" cy="{cy_c-2.6:.1f}" rx="{r*0.92:.1f}" ry="{r*0.68:.1f}" fill="{mid}"/>',
        f'<ellipse cx="{cx-2.6:.1f}" cy="{cy_c-4.6:.1f}" rx="{r*0.66:.1f}" ry="{r*0.50:.1f}" fill="{lit}"/>',
    ]
    return "".join(parts), apex_y


def get_cat_palette(is_dark):
    if is_dark:
        return {
            "coat_top": "#E0E0E8",
            "coat_mid": "#B4B4C0",
            "coat_shd": "#787886",
            "belly": "#FAFAFC",
            "ear_in": "#90909E",
            "blush": "#FFFFFF",
            "blush_op": "0.18",
            "eye": "#101116",
            "eye_hi": "#FFFFFF",
            "outline": "#FAFAFA",
            "out_op": "0.34",
            "shd": "rgba(0,0,0,0.52)",
            "lbl_col": "#F4F4F6",
            "lbl_bg": "#15171F",
            "lbl_bd": "rgba(255,255,255,0.24)",
            "zzz": "#D4D4DC",
        }
    return {
        "coat_top": "#C4C4CE",
        "coat_mid": "#9696A4",
        "coat_shd": "#646472",
        "belly": "#F4F4F8",
        "ear_in": "#7A7A88",
        "blush": "#09090B",
        "blush_op": "0.09",
        "eye": "#09090B",
        "eye_hi": "#FFFFFF",
        "outline": "#18181B",
        "out_op": "0.32",
        "shd": "rgba(9,9,11,0.16)",
        "lbl_col": "#18181B",
        "lbl_bg": "#FFFFFF",
        "lbl_bd": "rgba(9,9,11,0.22)",
        "zzz": "#52525B",
    }


def render_sleeping_tit(is_dark, cx, cy):
    """
    10:00 AM – 6:00 PM (GMT+7): Tít curled up into an irresistibly cute, chubby
    British Shorthair plush loaf napping peacefully beside the Neural Grove!
    """
    p = get_cat_palette(is_dark)
    return f'''
    <g transform="translate({cx:.1f}, {cy:.1f})">
      <!-- Cozy monochrome sleeping cushion / soft shadow -->
      <ellipse cx="0" cy="4" rx="26" ry="7.2" fill="{p['shd']}"/>
      <ellipse cx="0" cy="2.5" rx="23" ry="5.5" fill="none" stroke="{p['outline']}" stroke-opacity="0.16" stroke-width="0.8" stroke-dasharray="2 3"/>

      <!-- Floating TÍT · Zzz badge -->
      <rect x="-25" y="-42" width="50" height="14" rx="7" fill="{p['lbl_bg']}" fill-opacity="0.90" stroke="{p['lbl_bd']}" stroke-width="0.75"/>
      <text x="0" y="-32.3" text-anchor="middle" class="cat-lbl" fill="{p['lbl_col']}">TÍT · Zzz</text>

      <!-- Gentle eased breathing loaf animation (cubic spline 60 FPS) -->
      <g>
        <animateTransform attributeName="transform" type="scale"
          values="1 1; 1.032 0.968; 1 1" keyTimes="0;0.5;1"
          calcMode="spline" keySplines="0.45 0 0.55 1;0.45 0 0.55 1"
          dur="4.4s" repeatCount="indefinite"/>

        <!-- Plush tail curled cozily around chubby body -->
        <path d="M -18 -4 C -24 -12, -14 -20, -2 -18" fill="none" stroke="{p['coat_shd']}" stroke-width="5.2" stroke-linecap="round"/>
        <path d="M -18 -4 C -24 -12, -14 -20, -2 -18" fill="none" stroke="{p['coat_top']}" stroke-width="2.6" stroke-linecap="round"/>
        <!-- Curled tail tip resting neatly in front -->
        <path d="M -18 -2 C -14 4, -2 5, 6 2" fill="none" stroke="{p['coat_mid']}" stroke-width="4.4" stroke-linecap="round"/>
        <path d="M -18 -2 C -14 4, -2 5, 6 2" fill="none" stroke="{p['coat_top']}" stroke-width="2.0" stroke-linecap="round"/>

        <!-- Big squishy round British Shorthair sleeping loaf body -->
        <ellipse cx="-3" cy="-8.5" rx="18.5" ry="12.2" fill="url(#titCoatGrad)" stroke="{p['outline']}" stroke-opacity="{p['out_op']}" stroke-width="0.75"/>
        <!-- Soft top highlight on chubby plush back -->
        <ellipse cx="-4.5" cy="-12.5" rx="13.5" ry="6.2" fill="{p['coat_top']}" fill-opacity="0.65"/>

        <!-- Tucked round marshmallow paws under chin -->
        <ellipse cx="10.5" cy="0.5" rx="4.6" ry="2.8" fill="{p['belly']}" stroke="{p['coat_shd']}" stroke-width="0.55"/>
        <ellipse cx="17.0" cy="-0.2" rx="4.2" ry="2.6" fill="{p['belly']}" stroke="{p['coat_shd']}" stroke-width="0.55"/>

        <!-- Small rounded wide-set British Shorthair ears -->
        <path d="M 4.5 -18.5 L 2.5 -26.2 L 10.5 -21.5 Z" fill="{p['coat_mid']}" stroke="{p['outline']}" stroke-opacity="{p['out_op']}" stroke-width="0.65"/>
        <path d="M 5.0 -19.5 L 3.8 -24.2 L 8.8 -21.2 Z" fill="{p['ear_in']}"/>
        <path d="M 16.0 -20.8 L 21.8 -25.2 L 20.4 -17.4 Z" fill="{p['coat_top']}" stroke="{p['outline']}" stroke-opacity="{p['out_op']}" stroke-width="0.65"/>
        <path d="M 16.8 -20.2 L 20.4 -23.4 L 19.5 -18.2 Z" fill="{p['ear_in']}"/>

        <!-- Big chubby round teddy-bear head resting sweetly on paws -->
        <ellipse cx="12.5" cy="-11.8" rx="12.4" ry="10.2" fill="url(#titCoatGrad)" stroke="{p['outline']}" stroke-opacity="{p['out_op']}" stroke-width="0.75"/>
        <!-- Plush lower cheeks / jowls -->
        <ellipse cx="13.0" cy="-8.6" rx="11.2" ry="5.8" fill="{p['belly']}" fill-opacity="0.52"/>
        <!-- Soft cheek blush ovals -->
        <ellipse cx="6.2" cy="-9.2" rx="2.6" ry="1.3" fill="{p['blush']}" fill-opacity="{p['blush_op']}"/>
        <ellipse cx="19.6" cy="-9.2" rx="2.6" ry="1.3" fill="{p['blush']}" fill-opacity="{p['blush_op']}"/>

        <!-- Happy peaceful closed sleeping eyes (curved smiles!) -->
        <path d="M 6.8 -12.6 Q 9.2 -10.2 11.6 -12.6" fill="none" stroke="{p['eye']}" stroke-width="1.35" stroke-linecap="round"/>
        <path d="M 14.4 -12.6 Q 16.8 -10.2 19.2 -12.6" fill="none" stroke="{p['eye']}" stroke-width="1.35" stroke-linecap="round"/>

        <!-- Tiny cute button nose & serene sleeping mouth -->
        <ellipse cx="13.0" cy="-9.6" rx="1.2" ry="0.85" fill="{p['eye']}"/>
        <path d="M 11.4 -8.2 Q 12.2 -7.4 13.0 -8.2 Q 13.8 -7.4 14.6 -8.2" fill="none" stroke="{p['eye']}" stroke-width="0.85" stroke-linecap="round"/>

        <!-- Delicate whiskers -->
        <g stroke="{p['outline']}" stroke-opacity="0.42" stroke-width="0.55">
          <line x1="4.8" y1="-10.2" x2="0.4" y2="-10.8"/>
          <line x1="4.8" y1="-8.6" x2="0.6" y2="-8.2"/>
          <line x1="21.0" y1="-10.2" x2="25.4" y2="-10.8"/>
          <line x1="21.0" y1="-8.6" x2="25.2" y2="-8.2"/>
        </g>
      </g>

      <!-- Floating peaceful Z · z · Z rising gently (eased cubic spline 60 FPS) -->
      <text x="24" y="-18" class="zzz-s" fill="{p['zzz']}" opacity="0">z
        <animate attributeName="y" values="-18;-40" keyTimes="0;1" calcMode="spline" keySplines="0.25 0.1 0.25 1" dur="4.2s" repeatCount="indefinite"/>
        <animate attributeName="x" values="24;31" keyTimes="0;1" calcMode="spline" keySplines="0.4 0 0.6 1" dur="4.2s" repeatCount="indefinite"/>
        <animate attributeName="opacity" values="0;0.82;0.75;0" keyTimes="0;0.22;0.72;1" calcMode="spline" keySplines="0.4 0 0.6 1;0.4 0 0.6 1;0.4 0 0.6 1" dur="4.2s" repeatCount="indefinite"/>
      </text>
      <text x="28" y="-22" class="zzz-m" fill="{p['zzz']}" opacity="0">z
        <animate attributeName="y" values="-22;-50" keyTimes="0;1" calcMode="spline" keySplines="0.25 0.1 0.25 1" dur="4.2s" begin="1.4s" repeatCount="indefinite"/>
        <animate attributeName="x" values="28;38" keyTimes="0;1" calcMode="spline" keySplines="0.4 0 0.6 1" dur="4.2s" begin="1.4s" repeatCount="indefinite"/>
        <animate attributeName="opacity" values="0;0.78;0.70;0" keyTimes="0;0.22;0.72;1" calcMode="spline" keySplines="0.4 0 0.6 1;0.4 0 0.6 1;0.4 0 0.6 1" dur="4.2s" begin="1.4s" repeatCount="indefinite"/>
      </text>
      <text x="33" y="-26" class="zzz-l" fill="{p['zzz']}" opacity="0">Z
        <animate attributeName="y" values="-26;-60" keyTimes="0;1" calcMode="spline" keySplines="0.25 0.1 0.25 1" dur="4.2s" begin="2.8s" repeatCount="indefinite"/>
        <animate attributeName="x" values="33;45" keyTimes="0;1" calcMode="spline" keySplines="0.4 0 0.6 1" dur="4.2s" begin="2.8s" repeatCount="indefinite"/>
        <animate attributeName="opacity" values="0;0.72;0.64;0" keyTimes="0;0.22;0.72;1" calcMode="spline" keySplines="0.4 0 0.6 1;0.4 0 0.6 1;0.4 0 0.6 1" dur="4.2s" begin="2.8s" repeatCount="indefinite"/>
      </text>
    </g>'''


def render_awake_roaming_tit(is_dark, pts):
    """
    6:00 PM – 10:00 AM (GMT+7): Tít is AWAKE!
    Loops around the 3D Neural Grove with 3 adorable living behaviors:
      1) Waddling / strolling around the grove perimeter (facing the exact direction he walks)
      2) Stopping to SIT UP & GROOM (lifting his chubby marshmallow paw to lick & wash his round cheek!)
      3) Playfully HOPPING after a floating leaf before strolling onward!
    All 100% pure lightweight 60 FPS SMIL.
    """
    p = get_cat_palette(is_dark)
    dur = 30.0
    # 5 waypoints looping around the front & sides of the Neural Grove
    # t=0.00..0.24: Walk from left (A) -> mid-left (B)
    # t=0.24..0.42: STOP at (B) -> SIT & GROOM (lick paw & wash face!)
    # t=0.42..0.64: Walk from (B) -> right near the tall trees (C)
    # t=0.64..0.76: STOP at (C) -> PLAYFUL HOP chasing a falling leaf!
    # t=0.76..0.96: Turn left & stroll leisurely back from (C) -> (A)
    # t=0.96..1.00: Brief turn pause at (A)
    a, b, c_pt, d_pt = pts["A"], pts["B"], pts["C"], pts["D"]
    kt = "0;0.20;0.36;0.54;0.66;0.82;0.96;1"
    pos_vals = (
        f"{a[0]:.1f} {a[1]:.1f};"
        f"{b[0]:.1f} {b[1]:.1f};"
        f"{b[0]:.1f} {b[1]:.1f};"
        f"{c_pt[0]:.1f} {c_pt[1]:.1f};"
        f"{c_pt[0]:.1f} {c_pt[1]:.1f};"
        f"{d_pt[0]:.1f} {d_pt[1]:.1f};"
        f"{a[0]:.1f} {a[1]:.1f};"
        f"{a[0]:.1f} {a[1]:.1f}"
    )
    flip_vals = "1 1;1 1;1 1;1 1;-1 1;-1 1;-1 1;1 1"

    # Exclusive visibility windows for the 3 poses (Walking / Grooming / Playing)
    walk_kt = "0;0.198;0.20;0.358;0.36;0.538;0.54;0.658;0.66;1"
    walk_op = "1;1;0;0;1;1;0;0;1;1"

    groom_kt = "0;0.198;0.20;0.358;0.36;1"
    groom_op = "0;0;1;1;0;0"

    play_kt = "0;0.538;0.54;0.658;0.66;1"
    play_op = "0;0;1;1;0;0"

    return f'''
    <g>
      <animateTransform attributeName="transform" type="translate" values="{pos_vals}" keyTimes="{kt}"
        calcMode="spline" keySplines="0.42 0 0.58 1;0 0 1 1;0.42 0 0.58 1;0 0 1 1;0.42 0 0.58 1;0.42 0 0.58 1;0 0 1 1"
        dur="{dur:.1f}s" repeatCount="indefinite"/>

      <!-- Unflipped floating TÍT badge with subtle live activity label -->
      <rect x="-16" y="-46" width="32" height="13.5" rx="6.75" fill="{p['lbl_bg']}" fill-opacity="0.90" stroke="{p['lbl_bd']}" stroke-width="0.75"/>
      <text x="0" y="-36.5" text-anchor="middle" class="cat-lbl" fill="{p['lbl_col']}">TÍT</text>

      <!-- Soft ground shadow -->
      <ellipse cx="0" cy="2.5" rx="18" ry="4.6" fill="{p['shd']}"/>

      <g>
        <animateTransform attributeName="transform" type="scale" values="{flip_vals}" keyTimes="{kt}" calcMode="discrete" dur="{dur:.1f}s" repeatCount="indefinite"/>

        <!-- ============================================================== -->
        <!-- POSE 1: WADDLING / STROLLING AROUND THE GROVE                  -->
        <!-- ============================================================== -->
        <g opacity="1">
          <animate attributeName="opacity" values="{walk_op}" keyTimes="{walk_kt}" calcMode="discrete" dur="{dur:.1f}s" repeatCount="indefinite"/>
          <g>
            <animateTransform attributeName="transform" type="translate" values="0 0; 0 -1.8; 0 0" keyTimes="0;0.5;1" calcMode="spline" keySplines="0.45 0 0.55 1;0.45 0 0.55 1" dur="0.78s" repeatCount="indefinite"/>
            <!-- Plush swaying British Shorthair tail -->
            <path d="M -14 -10 C -23 -13, -25 -23, -18 -25 C -15 -26, -14 -22, -16 -20" fill="none" stroke="{p['coat_shd']}" stroke-width="4.8" stroke-linecap="round">
              <animateTransform attributeName="transform" type="rotate" values="-7 -14 -10; 9 -14 -10; -7 -14 -10" keyTimes="0;0.5;1" calcMode="spline" keySplines="0.45 0 0.55 1;0.45 0 0.55 1" dur="2.2s" repeatCount="indefinite"/>
            </path>
            <path d="M -14 -10 C -23 -13, -25 -23, -18 -25 C -15 -26, -14 -22, -16 -20" fill="none" stroke="{p['coat_top']}" stroke-width="2.3" stroke-linecap="round">
              <animateTransform attributeName="transform" type="rotate" values="-7 -14 -10; 9 -14 -10; -7 -14 -10" keyTimes="0;0.5;1" calcMode="spline" keySplines="0.45 0 0.55 1;0.45 0 0.55 1" dur="2.2s" repeatCount="indefinite"/>
            </path>
            <!-- Back-side stubby legs -->
            <ellipse cx="-8.5" cy="-1.2" rx="3.5" ry="3.8" fill="{p['coat_shd']}">
              <animate attributeName="cx" values="-9.5;-6.5;-9.5" keyTimes="0;0.5;1" calcMode="spline" keySplines="0.45 0 0.55 1;0.45 0 0.55 1" dur="0.78s" repeatCount="indefinite"/>
            </ellipse>
            <ellipse cx="6.2" cy="-1.2" rx="3.5" ry="3.8" fill="{p['coat_shd']}">
              <animate attributeName="cx" values="7.2;4.2;7.2" keyTimes="0;0.5;1" calcMode="spline" keySplines="0.45 0 0.55 1;0.45 0 0.55 1" dur="0.78s" repeatCount="indefinite"/>
            </ellipse>
            <!-- Extra-chubby round British Shorthair body -->
            <ellipse cx="-1" cy="-11.5" rx="16.5" ry="12.0" fill="url(#titCoatGrad)" stroke="{p['outline']}" stroke-opacity="{p['out_op']}" stroke-width="0.75"/>
            <ellipse cx="-2" cy="-14.5" rx="13.5" ry="7.2" fill="{p['coat_top']}" fill-opacity="0.65"/>
            <ellipse cx="5.5" cy="-7.6" rx="8.8" ry="6.2" fill="{p['belly']}" fill-opacity="0.82"/>
            <!-- Front marshmallow paws -->
            <ellipse cx="-4.8" cy="-0.6" rx="3.8" ry="3.8" fill="{p['belly']}" stroke="{p['coat_shd']}" stroke-width="0.55">
              <animate attributeName="cx" values="-3.8;-6.8;-3.8" keyTimes="0;0.5;1" calcMode="spline" keySplines="0.45 0 0.55 1;0.45 0 0.55 1" dur="0.78s" repeatCount="indefinite"/>
            </ellipse>
            <ellipse cx="8.6" cy="-0.6" rx="3.8" ry="3.8" fill="{p['belly']}" stroke="{p['coat_shd']}" stroke-width="0.55">
              <animate attributeName="cx" values="7.6;10.6;7.6" keyTimes="0;0.5;1" calcMode="spline" keySplines="0.45 0 0.55 1;0.45 0 0.55 1" dur="0.78s" repeatCount="indefinite"/>
            </ellipse>
            <!-- Wide-set small rounded ears -->
            <path d="M 4.5 -25.8 L 2.2 -33.2 L 10.0 -28.6 Z" fill="{p['coat_mid']}" stroke="{p['outline']}" stroke-opacity="{p['out_op']}" stroke-width="0.65"/>
            <path d="M 4.9 -26.8 L 3.5 -31.2 L 8.5 -28.4 Z" fill="{p['ear_in']}"/>
            <path d="M 15.2 -28.4 L 20.8 -32.6 L 19.6 -25.0 Z" fill="{p['coat_top']}" stroke="{p['outline']}" stroke-opacity="{p['out_op']}" stroke-width="0.65"/>
            <path d="M 16.0 -27.8 L 19.4 -30.8 L 18.7 -25.8 Z" fill="{p['ear_in']}"/>
            <!-- Super round plush teddy-bear head -->
            <ellipse cx="12.0" cy="-20.0" rx="12.2" ry="10.2" fill="url(#titCoatGrad)" stroke="{p['outline']}" stroke-opacity="{p['out_op']}" stroke-width="0.75"/>
            <ellipse cx="12.6" cy="-16.8" rx="11.0" ry="5.8" fill="{p['belly']}" fill-opacity="0.50"/>
            <!-- Soft cute cheek blushes -->
            <ellipse cx="6.0" cy="-17.5" rx="2.4" ry="1.2" fill="{p['blush']}" fill-opacity="{p['blush_op']}"/>
            <ellipse cx="19.2" cy="-17.5" rx="2.4" ry="1.2" fill="{p['blush']}" fill-opacity="{p['blush_op']}"/>
            <!-- Big glossy round British Shorthair eyes -->
            <circle cx="9.2" cy="-21.0" r="2.4" fill="{p['eye']}"/>
            <circle cx="8.4" cy="-21.8" r="0.85" fill="{p['eye_hi']}"/>
            <circle cx="10.0" cy="-20.2" r="0.38" fill="{p['eye_hi']}"/>
            <circle cx="16.8" cy="-21.0" r="2.4" fill="{p['eye']}"/>
            <circle cx="16.0" cy="-21.8" r="0.85" fill="{p['eye_hi']}"/>
            <circle cx="17.6" cy="-20.2" r="0.38" fill="{p['eye_hi']}"/>
            <!-- Cute tiny nose & :3 smile -->
            <ellipse cx="13.0" cy="-18.3" rx="1.15" ry="0.82" fill="{p['eye']}"/>
            <path d="M 11.4 -16.9 Q 12.2 -16.0 13.0 -16.9 Q 13.8 -16.0 14.6 -16.9" fill="none" stroke="{p['eye']}" stroke-width="0.85" stroke-linecap="round"/>
            <g stroke="{p['outline']}" stroke-opacity="0.44" stroke-width="0.55">
              <line x1="5.4" y1="-18.2" x2="1.2" y2="-18.8"/>
              <line x1="5.4" y1="-16.6" x2="1.4" y2="-16.2"/>
              <line x1="20.2" y1="-18.2" x2="24.4" y2="-18.8"/>
              <line x1="20.2" y1="-16.6" x2="24.2" y2="-16.2"/>
            </g>
          </g>
        </g>

        <!-- ============================================================== -->
        <!-- POSE 2: SITTING CHONK & GROOMING / LICKING PAW (VỆ SINH!)      -->
        <!-- ============================================================== -->
        <g opacity="0">
          <animate attributeName="opacity" values="{groom_op}" keyTimes="{groom_kt}" calcMode="discrete" dur="{dur:.1f}s" repeatCount="indefinite"/>
          <!-- Curled resting tail -->
          <path d="M -12 -3 C -22 -2, -23 -13, -15 -14" fill="none" stroke="{p['coat_shd']}" stroke-width="4.8" stroke-linecap="round"/>
          <path d="M -12 -3 C -22 -2, -23 -13, -15 -14" fill="none" stroke="{p['coat_top']}" stroke-width="2.2" stroke-linecap="round"/>
          <!-- Sitting pear-shaped chubby British Shorthair body -->
          <ellipse cx="-1" cy="-11.5" rx="15.2" ry="13.5" fill="url(#titCoatGrad)" stroke="{p['outline']}" stroke-opacity="{p['out_op']}" stroke-width="0.75"/>
          <ellipse cx="3" cy="-8.5" rx="9.5" ry="9.2" fill="{p['belly']}" fill-opacity="0.75"/>
          <!-- Planted chubby sitting paws -->
          <ellipse cx="-5.5" cy="0.5" rx="4.2" ry="2.8" fill="{p['belly']}" stroke="{p['coat_shd']}" stroke-width="0.55"/>
          <ellipse cx="4.5" cy="0.8" rx="4.0" ry="2.6" fill="{p['belly']}" stroke="{p['coat_shd']}" stroke-width="0.55"/>

          <!-- Gently nodding head while grooming -->
          <g>
            <animateTransform attributeName="transform" type="rotate" values="0 2 -23; 8 2 -23; 0 2 -23" keyTimes="0;0.5;1" calcMode="spline" keySplines="0.45 0 0.55 1;0.45 0 0.55 1" dur="1.25s" repeatCount="indefinite"/>
            <path d="M -5.2 -29.8 L -7.4 -37.2 L 0.4 -32.6 Z" fill="{p['coat_mid']}" stroke="{p['outline']}" stroke-opacity="{p['out_op']}" stroke-width="0.65"/>
            <path d="M -4.8 -30.8 L -6.0 -35.0 L -1.0 -32.4 Z" fill="{p['ear_in']}"/>
            <path d="M 5.4 -32.4 L 11.2 -36.6 L 9.8 -29.0 Z" fill="{p['coat_top']}" stroke="{p['outline']}" stroke-opacity="{p['out_op']}" stroke-width="0.65"/>
            <path d="M 6.2 -31.8 L 9.6 -34.8 L 8.9 -29.8 Z" fill="{p['ear_in']}"/>
            <ellipse cx="2.2" cy="-24.0" rx="12.2" ry="10.2" fill="url(#titCoatGrad)" stroke="{p['outline']}" stroke-opacity="{p['out_op']}" stroke-width="0.75"/>
            <ellipse cx="2.6" cy="-20.8" rx="10.8" ry="5.6" fill="{p['belly']}" fill-opacity="0.52"/>
            <!-- Happy closed eyes while washing face (^ ^) -->
            <path d="M -3.2 -24.6 Q -1.0 -26.8 1.2 -24.6" fill="none" stroke="{p['eye']}" stroke-width="1.3" stroke-linecap="round"/>
            <path d="M 4.4 -24.6 Q 6.6 -26.8 8.8 -24.6" fill="none" stroke="{p['eye']}" stroke-width="1.3" stroke-linecap="round"/>
            <ellipse cx="2.8" cy="-22.2" rx="1.15" ry="0.8" fill="{p['eye']}"/>
            <!-- Cute little tongue licking paw! -->
            <ellipse cx="4.8" cy="-20.2" rx="1.8" ry="1.3" fill="{p['coat_top']}" stroke="{p['eye']}" stroke-width="0.6"/>
          </g>

          <!-- Animated grooming front paw sweeping across cheek! -->
          <g>
            <animateTransform attributeName="transform" type="rotate" values="-18 9 -14; 24 9 -14; -18 9 -14" keyTimes="0;0.5;1" calcMode="spline" keySplines="0.45 0 0.55 1;0.45 0 0.55 1" dur="1.25s" repeatCount="indefinite"/>
            <ellipse cx="10.5" cy="-19.5" rx="4.2" ry="3.2" fill="{p['belly']}" stroke="{p['coat_shd']}" stroke-width="0.6"/>
          </g>
        </g>

        <!-- ============================================================== -->
        <!-- POSE 3: PLAYFUL LITTLE BOUNCE / CHASING A FLOATING LEAF!       -->
        <!-- ============================================================== -->
        <g opacity="0">
          <animate attributeName="opacity" values="{play_op}" keyTimes="{play_kt}" calcMode="discrete" dur="{dur:.1f}s" repeatCount="indefinite"/>
          <g>
            <animateTransform attributeName="transform" type="translate" values="0 0; 0 -7.5; 0 0" keyTimes="0;0.46;1" calcMode="spline" keySplines="0.2 0.8 0.4 1;0.6 0 0.8 0.2" dur="1.05s" repeatCount="indefinite"/>
            <!-- Excited upright tail -->
            <path d="M -13 -12 C -21 -22, -16 -30, -10 -28" fill="none" stroke="{p['coat_shd']}" stroke-width="4.6" stroke-linecap="round"/>
            <path d="M -13 -12 C -21 -22, -16 -30, -10 -28" fill="none" stroke="{p['coat_top']}" stroke-width="2.2" stroke-linecap="round"/>
            <!-- Bouncing chonky body -->
            <ellipse cx="-1" cy="-12.5" rx="15.8" ry="11.6" transform="rotate(-10 -1 -12.5)" fill="url(#titCoatGrad)" stroke="{p['outline']}" stroke-opacity="{p['out_op']}" stroke-width="0.75"/>
            <ellipse cx="4.5" cy="-9.0" rx="8.5" ry="6.2" fill="{p['belly']}" fill-opacity="0.80"/>
            <!-- Back paws kicking & front paw batting up! -->
            <ellipse cx="-8.5" cy="-1.2" rx="3.8" ry="3.4" fill="{p['belly']}" stroke="{p['coat_shd']}" stroke-width="0.55"/>
            <ellipse cx="14.5" cy="-14.5" rx="3.8" ry="3.0" transform="rotate(-32 14.5 -14.5)" fill="{p['belly']}" stroke="{p['coat_shd']}" stroke-width="0.55"/>
            <!-- Excited round head looking up at tiny floating leaf -->
            <path d="M 4.5 -27.2 L 2.4 -34.6 L 10.2 -30.0 Z" fill="{p['coat_mid']}" stroke="{p['outline']}" stroke-opacity="{p['out_op']}" stroke-width="0.65"/>
            <path d="M 15.2 -29.8 L 20.8 -34.0 L 19.6 -26.4 Z" fill="{p['coat_top']}" stroke="{p['outline']}" stroke-opacity="{p['out_op']}" stroke-width="0.65"/>
            <ellipse cx="12.0" cy="-21.4" rx="12.0" ry="10.0" fill="url(#titCoatGrad)" stroke="{p['outline']}" stroke-opacity="{p['out_op']}" stroke-width="0.75"/>
            <ellipse cx="12.6" cy="-18.4" rx="10.8" ry="5.5" fill="{p['belly']}" fill-opacity="0.50"/>
            <!-- Wide sparkling playful eyes -->
            <circle cx="9.2" cy="-22.6" r="2.6" fill="{p['eye']}"/>
            <circle cx="8.4" cy="-23.5" r="0.95" fill="{p['eye_hi']}"/>
            <circle cx="16.8" cy="-22.6" r="2.6" fill="{p['eye']}"/>
            <circle cx="16.0" cy="-23.5" r="0.95" fill="{p['eye_hi']}"/>
            <ellipse cx="13.0" cy="-19.8" rx="1.15" ry="0.82" fill="{p['eye']}"/>
            <path d="M 11.4 -18.4 Q 12.2 -17.4 13.0 -18.4 Q 13.8 -17.4 14.6 -18.4" fill="none" stroke="{p['eye']}" stroke-width="0.85" stroke-linecap="round"/>
          </g>
          <!-- Tiny floating leaf Tít is batting at! -->
          <ellipse cx="26" cy="-28" rx="3.2" ry="1.5" transform="rotate(-24 26 -28)" fill="{p['outline']}" fill-opacity="0.85">
            <animate attributeName="cy" values="-28;-34;-28" dur="0.95s" repeatCount="indefinite"/>
          </ellipse>
        </g>
      </g>
    </g>'''


def render_ocean_and_dolphins(is_dark, p_tl, p_tr, p_br, p_bl):
    """
    Render calm surrounding ocean water, subtle concentric isometric shoreline ripples,
    and 3 graceful dolphins swimming smoothly around the 3D Ancient Grove Island!
    Zero blur filters = 60 FPS smooth.
    """
    if is_dark:
        sea_wave = "#5EA6C8"
        sea_op = "0.18"
        shore_col = "#7CC4E0"
        shore_op = "0.22"
        d_top = "#94B8CC"
        d_belly = "#E2F1F8"
        d_fin = "#6089A0"
        d_eye = "#091118"
        foam = "#B8DFEE"
    else:
        sea_wave = "#3B7FA0"
        sea_op = "0.18"
        shore_col = "#2E6D8C"
        shore_op = "0.20"
        d_top = "#4A7894"
        d_belly = "#D8ECF5"
        d_fin = "#2E546C"
        d_eye = "#091118"
        foam = "#FFFFFF"

    # Expand island plinth slightly outward for 2 soft concentric isometric shoreline ripples
    def offset_poly(pad_x, pad_y):
        pts = [
            (p_tl[0] - pad_x, p_tl[1] - pad_y),
            (p_tr[0] + pad_x, p_tr[1] - pad_y),
            (p_br[0] + pad_x, p_br[1] + pad_y),
            (p_bl[0] - pad_x, p_bl[1] + pad_y),
        ]
        return " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)

    shore1 = offset_poly(14, 7)
    shore2 = offset_poly(30, 15)

    # Gentle ambient ocean wave shimmer arcs in the water surrounding the oasis (with slow tide drift!)
    wave_arcs = [
        (72, 102, 44, 0.0), (196, 84, 54, 1.4), (412, 78, 60, 2.8), (668, 82, 62, 0.8), (918, 92, 54, 2.1), (1074, 114, 42, 3.4),
        (54, 276, 42, 1.1), (224, 294, 50, 2.5), (534, 302, 58, 0.5), (846, 304, 54, 1.9), (1078, 280, 44, 3.0),
    ]
    waves_svg = []
    for wx, wy, wl, beg in wave_arcs:
        waves_svg.append(
            f'<path d="M {wx} {wy} Q {wx + wl*0.25:.1f} {wy-2.8:.1f} {wx + wl*0.5:.1f} {wy} T {wx + wl:.1f} {wy}" '
            f'fill="none" stroke="{sea_wave}" stroke-opacity="{sea_op}" stroke-width="1.1" stroke-linecap="round">'
            f'<animateTransform attributeName="transform" type="translate" values="-6 0; 6 0; -6 0" keyTimes="0;0.5;1" '
            f'calcMode="spline" keySplines="0.45 0 0.55 1;0.45 0 0.55 1" dur="7.6s" begin="{beg:.1f}s" repeatCount="indefinite"/>'
            f'</path>'
        )

    # Reusable sleek sculpted Dolphin facing right (+x), centered at (0, 0)
    def dolphin_body(scale=1.0):
        return (
            f'<g transform="scale({scale:.2f})">'
            f'<path d="M -26 2 Q -19 -1 -14 2" fill="none" stroke="{foam}" stroke-opacity="0.42" stroke-width="1.05" stroke-linecap="round"/>'
            f'<path d="M -18 2 C -12 -6, 2 -8, 13 -3 C 17 -1, 21 0, 23 1.5 C 19 3.5, 13 3.2, 6 4.0 C -4 4.8, -12 4.2, -18 2 Z" fill="{d_top}"/>'
            f'<path d="M -10 2.8 C -2 4.2, 9 3.6, 18 2.0 C 12 1.8, 3 1.4, -10 2.8 Z" fill="{d_belly}" fill-opacity="0.88"/>'
            f'<path d="M -2 -5.5 C -4 -12.5, 2 -11.5, 5 -5.0 Z" fill="{d_fin}"/>'
            f'<path d="M 5 2.5 C 2 8.2, -1 7.2, 1 2.8 Z" fill="{d_fin}"/>'
            f'<path d="M -17 2 C -23 -3.5, -24 -1.5, -20 2.2 C -24 5.5, -22 7.5, -17 2.8 Z" fill="{d_fin}"/>'
            f'<circle cx="14.5" cy="-0.4" r="0.95" fill="{d_eye}"/>'
            f'</g>'
        )

    # 3 Graceful Dolphins gliding seamlessly in smooth open ocean channels around the centered Oasis Island!
    # Path 1: Northern ocean arc gliding smoothly left -> right behind the grove
    path_1 = "M 92 108 C 320 68, 760 70, 1052 114 C 1114 126, 1126 168, 1094 202"
    # Path 2: Southern-west graceful arc gliding smoothly across the foreground sea
    path_2 = "M 64 268 C 210 306, 440 310, 628 302"
    # Path 3: Eastern bay dolphin gliding smoothly from south-east around the eastern tip
    path_3 = "M 1112 248 C 1072 296, 932 308, 764 304"

    dolphins_svg = [
        f'<g opacity="0">{dolphin_body(0.90)}'
        f'<animateMotion path="{path_1}" dur="26s" repeatCount="indefinite" rotate="auto"/>'
        f'<animate attributeName="opacity" values="0;0.90;0.90;0" keyTimes="0;0.10;0.88;1" calcMode="spline" keySplines="0.4 0 0.6 1;0 0 1 1;0.4 0 0.6 1" dur="26s" repeatCount="indefinite"/>'
        f'</g>',
        f'<g opacity="0">{dolphin_body(0.84)}'
        f'<animateMotion path="{path_2}" dur="18s" begin="2.5s" repeatCount="indefinite" rotate="auto"/>'
        f'<animate attributeName="opacity" values="0;0.88;0.88;0" keyTimes="0;0.12;0.86;1" calcMode="spline" keySplines="0.4 0 0.6 1;0 0 1 1;0.4 0 0.6 1" dur="18s" begin="2.5s" repeatCount="indefinite"/>'
        f'</g>',
        f'<g opacity="0">{dolphin_body(0.82)}'
        f'<animateMotion path="{path_3}" dur="16s" begin="7.0s" repeatCount="indefinite" rotate="auto"/>'
        f'<animate attributeName="opacity" values="0;0.86;0.86;0" keyTimes="0;0.12;0.86;1" calcMode="spline" keySplines="0.4 0 0.6 1;0 0 1 1;0.4 0 0.6 1" dur="16s" begin="7.0s" repeatCount="indefinite"/>'
        f'</g>',
    ]

    return (
        f'<g>'
        f'<polygon points="{shore2}" fill="none" stroke="{shore_col}" stroke-opacity="{float(shore_op)*0.55:.2f}" stroke-width="0.9" stroke-dasharray="4 6"/>'
        f'<polygon points="{shore1}" fill="none" stroke="{shore_col}" stroke-opacity="{shore_op}" stroke-width="1.05"/>'
        f'{"".join(waves_svg)}'
        f'{"".join(dolphins_svg)}'
        f'</g>'
    )


def render_oasis_island_base(is_dark, p_tl, p_tr, p_br, p_bl):
    """
    Sculpt a true 3D Oasis Island rising out of the ocean for Tít:
    - Shallow turquoise lagoon aura around the island shore
    - Gently pulsing frothy shoreline foam
    - 3D layered stone/earth cliff underside dipping into the water
    - Warm sandy beach terrace wrapping the isometric grove (wider cozy beach cove for Tít!)
    - Mini swaying oasis palm accents perched at the sunny sandy corners (zero overlap with tiles!)
    """
    if is_dark:
        lagoon = "#1B4B5E"
        foam = "#8CD4E8"
        sand_top = "#4A4132"
        sand_lit = "#635641"
        sand_edge = "#332C21"
        cliff_f = "#231F1A"
        cliff_r = "#181512"
        palm_trunk = "#8F6A47"
        palm_leaf = "#5AA469"
        palm_hi = "#7EC688"
        pebble = "#5B5347"
    else:
        lagoon = "#9ED5E6"
        foam = "#FFFFFF"
        sand_top = "#E8D7B4"
        sand_lit = "#F4E8CE"
        sand_edge = "#CBB58A"
        cliff_f = "#A8916A"
        cliff_r = "#8A7452"
        palm_trunk = "#85603E"
        palm_leaf = "#3E7C50"
        palm_hi = "#5CA26C"
        pebble = "#B9A582"

    # Expanded sandy beach polygon (slightly wider in front-left for Tít's cozy beach cove!)
    s_tl = (p_tl[0] - 20, p_tl[1] - 9)
    s_tr = (p_tr[0] + 22, p_tr[1] - 9)
    s_br = (p_br[0] + 20, p_br[1] + 15)
    s_bl = (p_bl[0] - 26, p_bl[1] + 16)

    # Shallow turquoise lagoon outer rim
    l_tl = (s_tl[0] - 18, s_tl[1] - 8)
    l_tr = (s_tr[0] + 18, s_tr[1] - 8)
    l_br = (s_br[0] + 18, s_br[1] + 12)
    l_bl = (s_bl[0] - 18, s_bl[1] + 12)

    # 3D island cliff underside (13px deep into the water)
    cliff_d = 13.0
    c_bl = (s_bl[0] + 5, s_bl[1] + cliff_d)
    c_br = (s_br[0] - 4, s_br[1] + cliff_d)
    c_tr = (s_tr[0] - 3, s_tr[1] + cliff_d)

    def pts_str(arr):
        return " ".join(f"{x:.1f},{y:.1f}" for x, y in arr)

    # Reusable miniature curved oasis palm (facing right if flip=1, left if flip=-1) with smooth spline breeze
    def mini_palm(px, py, scale=1.0, flip=1.0, dur=6.4):
        return (
            f'<g transform="translate({px:.1f},{py:.1f}) scale({scale*flip:.2f},{scale:.2f})">'
            f'<ellipse cx="0" cy="1.5" rx="7" ry="2.2" fill="{sand_edge}" fill-opacity="0.65"/>'
            f'<path d="M 0 1 Q -5 -13, 3 -26" fill="none" stroke="{palm_trunk}" stroke-width="3.0" stroke-linecap="round"/>'
            f'<g>'
            f'<animateTransform attributeName="transform" type="rotate" values="-2.2 3 -26; 2.8 3 -26; -2.2 3 -26" '
            f'keyTimes="0;0.5;1" calcMode="spline" keySplines="0.45 0 0.55 1;0.45 0 0.55 1" dur="{dur:.1f}s" repeatCount="indefinite"/>'
            f'<path d="M 3 -26 Q -8 -31, -14 -22 Q -6 -25, 3 -26 Z" fill="{palm_leaf}"/>'
            f'<path d="M 3 -26 Q -4 -36, 4 -37 Q 4 -31, 3 -26 Z" fill="{palm_hi}"/>'
            f'<path d="M 3 -26 Q 13 -34, 19 -24 Q 11 -26, 3 -26 Z" fill="{palm_hi}"/>'
            f'<path d="M 3 -26 Q 15 -26, 16 -17 Q 9 -22, 3 -26 Z" fill="{palm_leaf}"/>'
            f'<path d="M 3 -26 Q -5 -24, -10 -16 Q -3 -20, 3 -26 Z" fill="{palm_leaf}"/>'
            f'</g>'
            f'</g>'
        )

    # Cozy oasis beach cove accents on left & eastern tips (strictly outside the contribution grid!)
    palm_left = mini_palm(s_bl[0] + 22, s_bl[1] - 4, scale=0.92, flip=1.0, dur=6.4)
    palm_right = mini_palm(s_tr[0] - 8, s_tr[1] + 10, scale=0.78, flip=-1.0, dur=7.4)

    return f'''
    <g>
      <!-- Shallow turquoise oasis lagoon halo -->
      <polygon points="{pts_str([l_tl, l_tr, l_br, l_bl])}" fill="{lagoon}" fill-opacity="{0.42 if is_dark else 0.36}"/>
      <!-- Gently pulsing frothy shoreline foam (eased spline) -->
      <polygon points="{pts_str([l_tl, l_tr, l_br, l_bl])}" fill="none" stroke="{foam}" stroke-opacity="0.26" stroke-width="1.2" stroke-dasharray="8 6">
        <animate attributeName="stroke-opacity" values="0.16;0.34;0.16" keyTimes="0;0.5;1" calcMode="spline" keySplines="0.45 0 0.55 1;0.45 0 0.55 1" dur="5.2s" repeatCount="indefinite"/>
      </polygon>

      <!-- 3D Sculpted Island Cliff Underside dipping into the ocean -->
      <polygon points="{pts_str([s_bl, s_br, c_br, c_bl])}" fill="{cliff_f}"/>
      <polygon points="{pts_str([s_br, s_tr, c_tr, c_br])}" fill="{cliff_r}"/>

      <!-- Warm Sandy Oasis Beach Terrace -->
      <polygon points="{pts_str([s_tl, s_tr, s_br, s_bl])}" fill="{sand_top}" stroke="{sand_edge}" stroke-width="1.2"/>
      <!-- Sunlit inner beach sand highlight along front cove -->
      <polygon points="{pts_str([(s_bl[0]+6, s_bl[1]-2), (s_br[0]-6, s_br[1]-2), (p_br[0], p_br[1]+2), (p_bl[0], p_bl[1]+2)])}" fill="{sand_lit}" fill-opacity="0.45"/>

      <!-- Tiny smooth oasis beach pebbles near Tít's sunny sandbar -->
      <ellipse cx="{s_bl[0]+44:.1f}" cy="{s_bl[1]-3:.1f}" rx="4.2" ry="1.8" fill="{pebble}" fill-opacity="0.72"/>
      <ellipse cx="{s_bl[0]+52:.1f}" cy="{s_bl[1]-1:.1f}" rx="2.6" ry="1.2" fill="{pebble}" fill-opacity="0.62"/>
      <ellipse cx="{s_br[0]-36:.1f}" cy="{s_br[1]-4:.1f}" rx="3.8" ry="1.6" fill="{pebble}" fill-opacity="0.68"/>

      <!-- Miniature swaying Oasis Palms framing Tít's island -->
      {palm_left}
      {palm_right}
    </g>'''


def build_contrib_svg(data, username, theme="dark", tit_mode="sleep", year_label="LAST YEAR"):
    is_dark = theme == "dark"
    p_cat = get_cat_palette(is_dark)

    if is_dark:
        c = {
            # Pure Monochrome Black & White UI Chrome + Natural Green/Brown Trees ONLY!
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
            "sea_top": "#071119",
            "sea_bot": "#0B1B27",
            "leaf": "#6EB87A",
            "botanical": {
                "trunk": "#A67C56",
                "trunk_shd": "#5E4129",
                "ground_shd": "rgba(0,0,0,0.48)",
                "net": "#6EB87A",
                "node_bg": "#0A0B0F",
                "canopy": {
                    1: ("#6EB87A", "#448458", "#234F36", "rgba(167,243,208,0.16)"),
                    2: ("#7EC688", "#4D8F61", "#27573B", "rgba(167,243,208,0.20)"),
                    3: ("#94D49C", "#589D6C", "#2C6342", "rgba(209,250,229,0.24)"),
                    4: ("#B4E4BA", "#68AE7A", "#32704B", "rgba(236,253,245,0.30)"),
                },
            },
        }
    else:
        c = {
            # Pure Monochrome White & Ink UI Chrome + Natural Green/Brown Trees ONLY!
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
            "sea_top": "#EEF6FA",
            "sea_bot": "#DCEBF3",
            "leaf": "#2E6A44",
            "botanical": {
                "trunk": "#8D6542",
                "trunk_shd": "#543A23",
                "ground_shd": "rgba(9,9,11,0.14)",
                "net": "#2E6A44",
                "node_bg": "#FFFFFF",
                "canopy": {
                    1: ("#74B480", "#4A8A5B", "#2A583B", "rgba(6,78,59,0.16)"),
                    2: ("#62A470", "#3E7C50", "#224D33", "rgba(6,78,59,0.18)"),
                    3: ("#509460", "#316E44", "#1B422A", "rgba(6,78,59,0.22)"),
                    4: ("#3E8250", "#255E38", "#133621", "rgba(6,78,59,0.26)"),
                },
            },
        }

    days = data["days"]
    max_week = max((d["week"] for d in days), default=52)
    max_count = max(1, max((d["count"] for d in days), default=1))

    # Balanced, perfectly centered 3D isometric projection (zero clipping at bottom divider y=318!)
    wx, wy = 16.4, 0.85
    dx, dy = -10.8, 8.8

    # Compute exact horizontal center of the full island plinth so it aligns to x = 590.0!
    min_rel_x = 7 * dx - 12.0
    max_rel_x = (max_week + 1) * wx + 6.0
    base_x0 = 590.0 - (min_rel_x + max_rel_x) * 0.5
    base_y0 = 154.0

    ux, uy = wx * 0.82, wy * 0.82
    vx, vy = dx * 0.82, dy * 0.82

    p_tl = (base_x0 - 8, base_y0 - 4)
    p_tr = (base_x0 + (max_week + 1) * wx + 6, base_y0 + (max_week + 1) * wy - 2)
    p_br = (p_tr[0] + 7 * dx, p_tr[1] + 7 * dy + 6)
    p_bl = (p_tl[0] + 7 * dx - 4, p_tl[1] + 7 * dy + 4)
    plinth_pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in [p_tl, p_tr, p_br, p_bl])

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

        if cnt > 0 or lvl > 0:
            eff_lvl = max(1, lvl)
            cx_tile = (t0[0] + t2[0]) * 0.5
            cy_tile = (t0[1] + t2[1]) * 0.5
            tree_markup, apex_y = render_neural_broad_tree(cx_tile, cy_tile, eff_lvl, cnt, max_count, c["botanical"])
            trees_svg.append(tree_markup)
            if cnt == data["peak_day"]["count"] and (cy_tile - apex_y) > best_h:
                best_h = cy_tile - apex_y
                peak_top = (cx_tile, apex_y)

    # Month labels along front isometric edge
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

    ocean_svg = render_ocean_and_dolphins(is_dark, p_tl, p_tr, p_br, p_bl)
    oasis_base_svg = render_oasis_island_base(is_dark, p_tl, p_tr, p_br, p_bl)

    # Tít — Time-of-Day Routine (10:00–18:00 GMT+7: Sleeping | 18:00–10:00 GMT+7: Roaming, Grooming & Playing!)
    if tit_mode == "sleep":
        # Cozy nap spot right on the open isometric garden tiles (zero overlap with month labels!)
        tit_svg = render_sleeping_tit(is_dark, cx=p_bl[0] + 245.0, cy=p_bl[1] - 10.0)
        tit_status = "TÍT: NAPPING (10:00–18:00)"
    else:
        # Full 4-point roaming loop around the 3D Neural Grove (front-left -> mid-garden groom -> grove edge play -> upper garden -> back)
        tit_svg = render_awake_roaming_tit(
            is_dark,
            pts={
                "A": (p_bl[0] + 108.0, p_bl[1] - 14.0),
                "B": (p_bl[0] + 345.0, p_bl[1] + 6.0),
                "C": (p_br[0] - 255.0, p_br[1] - 12.0),
                "D": (p_tl[0] + 350.0, p_tl[1] + 42.0),
            },
        )
        tit_status = "TÍT: ROAMING & GROOMING"

    pk_x, pk_y = peak_top
    leaf_path_1 = f"M {pk_x:.1f} {pk_y + 6:.1f} C {pk_x - 28:.1f} {pk_y + 28:.1f}, {pk_x + 18:.1f} {pk_y + 56:.1f}, {pk_x - 16:.1f} {min(296.0, pk_y + 84):.1f}"
    leaf_path_2 = f"M {pk_x + 8:.1f} {pk_y + 12:.1f} C {pk_x + 34:.1f} {pk_y + 34:.1f}, {pk_x - 10:.1f} {pk_y + 60:.1f}, {pk_x + 22:.1f} {min(296.0, pk_y + 88):.1f}"

    peak_label = f'{data["peak_day"]["count"]} ({format_short_date(data["peak_day"]["date"])})' if data["peak_day"]["count"] > 0 else "0"
    # Strictly aligned bottom telemetry bar spanning x=36..1144 (exact 24px symmetric side margins!)
    stats = [
        ("YEARLY TOTAL", f'{data["total"]:,}', 36, 204),
        ("ACTIVE DAYS", f'{data["active_days"]} / {data["total_days"]}', 252, 204),
        ("LONGEST STREAK", f'{data["longest_streak"]} days', 468, 204),
        ("PEAK DAY", peak_label, 684, 212),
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

    # Matching Glass Legend Card aligned strictly to x=908..1144 (w=236, h=42)!
    legend_svg = [
        f'<rect x="908" y="328" width="236" height="42" rx="10" fill="{c["pill"]}" fill-opacity="{c["pill_op"]}" '
        f'stroke="{c["border_hi"]}" stroke-opacity="{c["border_op"]}" stroke-width="0.9"/>'
    ]
    lx0 = 964.0
    ly_base = 360.0
    legend_svg.append(f'<circle cx="{lx0:.1f}" cy="{ly_base-2:.1f}" r="2.0" fill="{c["text_muted"]}"/>')
    for lv, dx_off, fake_cnt in [(1, 18, 1), (2, 42, 6), (3, 70, 18), (4, 102, 42)]:
        mini_tree, _ = render_neural_broad_tree(lx0 + dx_off, ly_base, lv, fake_cnt, 260, c["botanical"])
        legend_svg.append(mini_tree)

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1180" height="392" viewBox="0 0 1180 392" role="img" aria-label="GitHub 3D Oasis Island Grove for {escape(username)}: {data['total']:,} contributions ({escape(year_label)}), guarded by Tít ({tit_mode}).">
  <defs>
    <linearGradient id="cBgGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{c['bg0']}"/>
      <stop offset="52%" stop-color="{c['bg1']}"/>
      <stop offset="100%" stop-color="{c['bg2']}"/>
    </linearGradient>

    <linearGradient id="cSeaGrad" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{c['sea_top']}"/>
      <stop offset="100%" stop-color="{c['sea_bot']}"/>
    </linearGradient>

    <radialGradient id="cStudioLight" cx="56%" cy="44%" r="48%">
      <stop offset="0%" stop-color="{c['glow']}" stop-opacity="{c['glow_op']}"/>
      <stop offset="100%" stop-color="{c['bg0']}" stop-opacity="0"/>
    </radialGradient>

    <!-- Soft Plush British Shorthair Silver-Grey Studio Coat Gradient -->
    <linearGradient id="titCoatGrad" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{p_cat['coat_top']}"/>
      <stop offset="62%" stop-color="{p_cat['coat_mid']}"/>
      <stop offset="100%" stop-color="{p_cat['coat_shd']}"/>
    </linearGradient>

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
    .cat-lbl {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; font-size: 7.5px; font-weight: 700; letter-spacing: 0.10em; }}
    .zzz-s {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; font-size: 8px; font-weight: 600; }}
    .zzz-m {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; font-size: 10px; font-weight: 600; }}
    .zzz-l {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; font-size: 12px; font-weight: 700; }}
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
    <text x="218" y="38" class="hdr-sub" fill="{c['text_muted']}">·  TÍT'S OASIS ISLAND  ·  {escape(tit_status)}</text>

    <!-- Live Yearly Total Badge (strictly right-aligned to x=1144) -->
    <rect x="852" y="22" width="292" height="24" rx="12" fill="{c['pill']}" fill-opacity="{c['pill_op']}" stroke="{c['border_hi']}" stroke-opacity="{c['border_op']}" stroke-width="0.9"/>
    <text x="998" y="37.5" text-anchor="middle" class="hdr-sub" fill="{c['text_mid']}">{data['total']:,} CONTRIBUTIONS · {escape(year_label)}</text>

    <!-- Serene Ocean Basin Surrounding Tít's 3D Oasis Island (y=56..318) -->
    <rect x="12" y="56" width="1156" height="262" fill="url(#cSeaGrad)"/>
    <rect x="12" y="56" width="1156" height="262" fill="url(#cMicroGrid)"/>
    {ocean_svg}

    <!-- 3D Oasis Sandy Beach, Cliff Underside & Swaying Palms -->
    {oasis_base_svg}

    <!-- 3D Isometric Grove Plinth -->
    <polygon points="{plinth_pts}" fill="{c['panel']}" fill-opacity="0.92" stroke="{c['border_hi']}" stroke-opacity="{c['border_op']}" stroke-width="1"/>

    <!-- Isometric Earth Tiles -->
    <g>{"".join(tiles_svg)}</g>

    <!-- Synchronized Broad-Canopy 3D Neural Grove -->
    <g>{"".join(trees_svg)}</g>

    <!-- Month Markers -->
    {"".join(month_labels_svg)}

    <!-- Tít (Chubby Plush British Shorthair) — Napping (10:00-18:00) or Roaming/Grooming/Playing (18:00-10:00) -->
    {tit_svg}

    <!-- 2 Gentle Drifting Leaves (eased cubic spline 60 FPS) -->
    <ellipse rx="2.2" ry="1.0" fill="{c['leaf']}" opacity="0">
      <animateMotion path="{leaf_path_1}" dur="8.4s" repeatCount="indefinite" rotate="auto"/>
      <animate attributeName="opacity" values="0;0.75;0.55;0" keyTimes="0;0.18;0.80;1" calcMode="spline" keySplines="0.4 0 0.6 1;0.4 0 0.6 1;0.4 0 0.6 1" dur="8.4s" repeatCount="indefinite"/>
    </ellipse>
    <ellipse rx="1.8" ry="0.9" fill="{c['leaf']}" opacity="0">
      <animateMotion path="{leaf_path_2}" dur="9.2s" begin="4.0s" repeatCount="indefinite" rotate="auto"/>
      <animate attributeName="opacity" values="0;0.65;0.48;0" keyTimes="0;0.18;0.80;1" calcMode="spline" keySplines="0.4 0 0.6 1;0.4 0 0.6 1;0.4 0 0.6 1" dur="9.2s" begin="4.0s" repeatCount="indefinite"/>
    </ellipse>

    <!-- Bottom Telemetry Divider -->
    <line x1="36" y1="318" x2="1144" y2="318" stroke="{c['divider']}" stroke-opacity="{c['divider_op']}" stroke-width="1"/>

    <!-- Real Yearly Telemetry Pills -->
    {"".join(stats_svg)}

    <!-- Synchronized Botanical Legend Card (x=908..1144) -->
    {"".join(legend_svg)}
    <text x="950" y="354" text-anchor="end" class="leg-txt" fill="{c['text_muted']}">SEED</text>
    <text x="1086" y="354" class="leg-txt" fill="{c['text_muted']}">GROVE</text>
  </g>

  <rect x="12.5" y="12.5" width="1155" height="367" rx="22" fill="none" stroke="url(#cBorder)" stroke-width="1.2"/>
</svg>
'''
    return svg


def generate_pair(username, out_dir, tit_mode, year=None, local_html=None):
    html = fetch_contributions_html(username, year=year, local_html=local_html)
    data = parse_contributions(html)
    year_label = str(year) if year is not None else "LAST YEAR"
    suffix = f"-{year}" if year is not None else ""

    dark_path = os.path.join(out_dir, f"contrib{suffix}-dark.svg")
    dark_svg = build_contrib_svg(data, username, theme="dark", tit_mode=tit_mode, year_label=year_label)

    with open(dark_path, "w", encoding="utf-8") as f:
        f.write(dark_svg)

    ET.parse(dark_path)

    print(
        f"Updated 3D Oasis Island [{year_label}] for @{username} [Tít={tit_mode}]: "
        f"{data['total']:,} contributions | {data['active_days']}/{data['total_days']} active days | "
        f"streak={data['longest_streak']}d | peak={data['peak_day']['count']} ({data['peak_day']['date']})"
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--username", default="dangnguyengroup23")
    parser.add_argument("--out-dir", default=".")
    parser.add_argument("--local-html", default=None)
    parser.add_argument("--local-year-dir", default=None, help="Optional dir containing contrib_{year}.html files")
    parser.add_argument("--years", default="", help="Comma-separated calendar years to also generate, e.g. 2025,2024")
    parser.add_argument("--mode", choices=["auto", "sleep", "awake"], default="auto")
    args = parser.parse_args()

    tit_mode = resolve_tit_mode(args.mode, tz_offset_hours=7)

    # 1. Default rolling last year (contrib-dark.svg / contrib-light.svg)
    generate_pair(args.username, args.out_dir, tit_mode, year=None, local_html=args.local_html)

    # 2. Optional archive calendar years (contrib-{year}-dark.svg / contrib-{year}-light.svg)
    years_list = [y.strip() for y in args.years.split(",") if y.strip().isdigit()]
    for y_str in years_list:
        yr = int(y_str)
        local_yr = os.path.join(args.local_year_dir, f"contrib_{yr}.html") if args.local_year_dir else None
        generate_pair(args.username, args.out_dir, tit_mode, year=yr, local_html=local_yr)


if __name__ == "__main__":
    main()
