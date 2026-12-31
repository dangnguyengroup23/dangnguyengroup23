#!/usr/bin/env python3
"""
Fetch live GitHub yearly contributions for a user (zero external dependencies)
and generate a matching 3D Monochrome Neural Grove SVG pair synchronized with VISUAL.MAP:
  - contrib-dark.svg
  - contrib-light.svg

Every active day grows a miniature broad-canopy 3D Neural Tree matching VISUAL.MAP's Ancient Tree:
  L0 -> Bare isometric earth tile
  L1 -> Seed & Sprout (glowing seed node + delicate stem + twin buds)
  L2 -> Young Neural Sapling (branching stem + rounded 3D monochrome dome + micro-nodes)
  L3 -> Mature Neural Tree (sculpted trunk + broad 3D billowing dome + internal neural branches)
  L4 -> Ancient Neural Tree (flared trunk + wide multi-lobe 3D ancient dome + glowing Seed->Canopy neural network)

Plus Tít — the chubby British Shorthair guardian cat — patrolling peacefully along the front of the grove!
Ultra-lightweight SMIL (zero heavy blur filters = 60 FPS smooth).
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


def render_neural_broad_tree(cx, cy, level, count, max_count, pal):
    """
    Render a broad-canopy 3D Monochrome Neural Ancient Tree matching VISUAL.MAP's exact style:
      L1: Glowing Seed + Delicate Sprout
      L2: Young Neural Sapling (branching stem + rounded 3D monochrome dome + 3 micro-nodes)
      L3: Mature Neural Tree (sculpted trunk + broad 3-lobe 3D dome + internal neural skeleton)
      L4: Ancient Neural Tree (flared trunk + wide 5-lobe 3D ancient dome + Seed->Branch->Canopy neural constellation)
    Returns (svg_markup, apex_y).
    """
    ratio = math.sqrt(max(1, count) / max(1, max_count))
    trunk = pal["trunk"]
    trunk_shd = pal["trunk_shd"]
    lit, mid, shd, stroke = pal["canopy"][level]
    net = pal["net"]
    node_bg = pal["node_bg"]

    if level <= 1:
        h = 9.0 + ratio * 9.0
        top_y = cy - h
        parts = [
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="1.7" fill="{net}"/>',
            f'<line x1="{cx:.1f}" y1="{cy:.1f}" x2="{cx:.1f}" y2="{top_y:.1f}" stroke="{trunk}" stroke-width="1.15" stroke-linecap="round"/>',
            f'<circle cx="{cx-2.4:.1f}" cy="{top_y+2.2:.1f}" r="2.0" fill="{lit}" stroke="{stroke}" stroke-width="0.4"/>',
            f'<circle cx="{cx+2.4:.1f}" cy="{top_y+2.8:.1f}" r="1.8" fill="{shd}" stroke="{stroke}" stroke-width="0.4"/>',
            f'<circle cx="{cx:.1f}" cy="{top_y:.1f}" r="1.3" fill="{net}"/>',
        ]
        return "".join(parts), top_y

    if level == 2:
        trunk_h = 12.0 + ratio * 12.0
        cy_c = cy - trunk_h
        r = 6.2
        apex_y = cy_c - r - 1.5
        parts = [
            f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="4.4" ry="1.5" fill="{pal["ground_shd"]}"/>',
            # Sculpted trunk
            f'<line x1="{cx:.1f}" y1="{cy:.1f}" x2="{cx:.1f}" y2="{cy_c+2:.1f}" stroke="{trunk}" stroke-width="2.0" stroke-linecap="round"/>',
            # Broad 3D shaded rounded canopy dome (shadow underside + mid + sunlit upper-left lobe)
            f'<ellipse cx="{cx+1.6:.1f}" cy="{cy_c+0.8:.1f}" rx="{r*1.02:.1f}" ry="{r*0.76:.1f}" fill="{shd}" stroke="{stroke}" stroke-width="0.4"/>',
            f'<ellipse cx="{cx-0.6:.1f}" cy="{cy_c-0.6:.1f}" rx="{r*0.92:.1f}" ry="{r*0.72:.1f}" fill="{mid}"/>',
            f'<ellipse cx="{cx-1.8:.1f}" cy="{cy_c-2.2:.1f}" rx="{r*0.58:.1f}" ry="{r*0.46:.1f}" fill="{lit}"/>',
            # Mini internal neural Y-network inside canopy
            f'<line x1="{cx:.1f}" y1="{cy:.1f}" x2="{cx:.1f}" y2="{cy_c+1:.1f}" stroke="{net}" stroke-opacity="0.55" stroke-width="0.7"/>',
            f'<line x1="{cx:.1f}" y1="{cy_c+1:.1f}" x2="{cx-2.6:.1f}" y2="{cy_c-1.8:.1f}" stroke="{net}" stroke-opacity="0.65" stroke-width="0.7"/>',
            f'<line x1="{cx:.1f}" y1="{cy_c+1:.1f}" x2="{cx+2.6:.1f}" y2="{cy_c-1.6:.1f}" stroke="{net}" stroke-opacity="0.65" stroke-width="0.7"/>',
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="1.4" fill="{net}"/>',
            f'<circle cx="{cx-2.6:.1f}" cy="{cy_c-1.8:.1f}" r="1.2" fill="{net}"/>',
            f'<circle cx="{cx+2.6:.1f}" cy="{cy_c-1.6:.1f}" r="1.2" fill="{net}"/>',
        ]
        return "".join(parts), apex_y

    if level == 3:
        trunk_h = 18.0 + ratio * 20.0
        cy_c = cy - trunk_h
        r = 8.4
        apex_y = cy_c - r - 2.0
        parts = [
            f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="6.0" ry="2.0" fill="{pal["ground_shd"]}"/>',
            # Flared 3D trunk
            f'<polygon points="{cx-2.0:.1f},{cy:.1f} {cx:.1f},{cy+0.7:.1f} {cx:.1f},{cy_c+3:.1f} {cx-1.1:.1f},{cy_c+3:.1f}" fill="{trunk}"/>',
            f'<polygon points="{cx:.1f},{cy+0.7:.1f} {cx+2.0:.1f},{cy:.1f} {cx+1.1:.1f},{cy_c+3:.1f} {cx:.1f},{cy_c+3:.1f}" fill="{trunk_shd}"/>',
            # Broad 3-lobe 3D rounded Ancient Canopy matching VISUAL.MAP
            f'<ellipse cx="{cx+4.2:.1f}" cy="{cy_c+1.0:.1f}" rx="{r*0.78:.1f}" ry="{r*0.58:.1f}" fill="{shd}" stroke="{stroke}" stroke-width="0.4"/>',
            f'<ellipse cx="{cx-4.2:.1f}" cy="{cy_c+0.6:.1f}" rx="{r*0.78:.1f}" ry="{r*0.60:.1f}" fill="{mid}" stroke="{stroke}" stroke-width="0.4"/>',
            f'<ellipse cx="{cx:.1f}" cy="{cy_c-1.8:.1f}" rx="{r*0.92:.1f}" ry="{r*0.68:.1f}" fill="{mid}"/>',
            f'<ellipse cx="{cx-2.0:.1f}" cy="{cy_c-3.4:.1f}" rx="{r*0.62:.1f}" ry="{r*0.46:.1f}" fill="{lit}"/>',
            # Crisp Seed -> Trunk -> Branch -> Canopy Neural Skeleton!
            f'<g stroke="{net}" stroke-opacity="0.72" stroke-width="0.8" fill="none">'
            f'<line x1="{cx:.1f}" y1="{cy:.1f}" x2="{cx:.1f}" y2="{cy_c+1.5:.1f}"/>'
            f'<line x1="{cx:.1f}" y1="{cy_c+1.5:.1f}" x2="{cx-4.6:.1f}" y2="{cy_c-0.8:.1f}"/>'
            f'<line x1="{cx:.1f}" y1="{cy_c+1.5:.1f}" x2="{cx+4.6:.1f}" y2="{cy_c-0.8:.1f}"/>'
            f'<line x1="{cx:.1f}" y1="{cy_c+1.5:.1f}" x2="{cx:.1f}" y2="{cy_c-4.6:.1f}"/>'
            f'<line x1="{cx-4.6:.1f}" y1="{cy_c-0.8:.1f}" x2="{cx:.1f}" y2="{cy_c-4.6:.1f}" stroke-opacity="0.42"/>'
            f'<line x1="{cx+4.6:.1f}" y1="{cy_c-0.8:.1f}" x2="{cx:.1f}" y2="{cy_c-4.6:.1f}" stroke-opacity="0.42"/>'
            f'</g>',
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="1.6" fill="{net}"/>',
            f'<circle cx="{cx-4.6:.1f}" cy="{cy_c-0.8:.1f}" r="1.4" fill="{node_bg}" stroke="{net}" stroke-width="0.9"/>',
            f'<circle cx="{cx+4.6:.1f}" cy="{cy_c-0.8:.1f}" r="1.4" fill="{node_bg}" stroke="{net}" stroke-width="0.9"/>',
            f'<circle cx="{cx:.1f}" cy="{cy_c-4.6:.1f}" r="1.6" fill="{net}"/>',
        ]
        return "".join(parts), apex_y

    # Level 4: Towering Broad-Canopy 3D Ancient Neural Tree (exact mini twin of VISUAL.MAP!)
    trunk_h = 26.0 + ratio * 32.0
    cy_c = cy - trunk_h
    r = 10.8
    apex_y = cy_c - r - 3.0
    parts = [
        f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="8.0" ry="2.6" fill="{pal["ground_shd"]}"/>',
        # Gnarled flared roots + sculpted ancient trunk
        f'<line x1="{cx:.1f}" y1="{cy-1:.1f}" x2="{cx-5.5:.1f}" y2="{cy+1.0:.1f}" stroke="{trunk}" stroke-width="1.4" stroke-linecap="round"/>',
        f'<line x1="{cx:.1f}" y1="{cy-1:.1f}" x2="{cx+5.5:.1f}" y2="{cy+1.0:.1f}" stroke="{trunk_shd}" stroke-width="1.4" stroke-linecap="round"/>',
        f'<polygon points="{cx-2.7:.1f},{cy:.1f} {cx:.1f},{cy+0.9:.1f} {cx:.1f},{cy_c+4:.1f} {cx-1.4:.1f},{cy_c+4:.1f}" fill="{trunk}"/>',
        f'<polygon points="{cx:.1f},{cy+0.9:.1f} {cx+2.7:.1f},{cy:.1f} {cx+1.4:.1f},{cy_c+4:.1f} {cx:.1f},{cy_c+4:.1f}" fill="{trunk_shd}"/>',
        # Lush 5-lobe 3D volumetric monochrome ancient umbrella canopy
        f'<ellipse cx="{cx+6.4:.1f}" cy="{cy_c+1.6:.1f}" rx="{r*0.74:.1f}" ry="{r*0.52:.1f}" fill="{shd}" stroke="{stroke}" stroke-width="0.45"/>',
        f'<ellipse cx="{cx-6.4:.1f}" cy="{cy_c+1.2:.1f}" rx="{r*0.74:.1f}" ry="{r*0.54:.1f}" fill="{mid}" stroke="{stroke}" stroke-width="0.45"/>',
        f'<ellipse cx="{cx+3.0:.1f}" cy="{cy_c-1.8:.1f}" rx="{r*0.80:.1f}" ry="{r*0.62:.1f}" fill="{shd}"/>',
        f'<ellipse cx="{cx-1.2:.1f}" cy="{cy_c-2.6:.1f}" rx="{r*0.92:.1f}" ry="{r*0.68:.1f}" fill="{mid}"/>',
        f'<ellipse cx="{cx-2.6:.1f}" cy="{cy_c-4.6:.1f}" rx="{r*0.64:.1f}" ry="{r*0.48:.1f}" fill="{lit}"/>',
        # Full internal Neural Network matching VISUAL.MAP (Seed -> Trunk -> Boughs -> Canopy Constellation!)
        f'<g stroke="{net}" stroke-opacity="0.80" stroke-width="0.9" fill="none">'
        f'<line x1="{cx:.1f}" y1="{cy:.1f}" x2="{cx:.1f}" y2="{cy_c+2.2:.1f}"/>'
        f'<line x1="{cx:.1f}" y1="{cy_c+2.2:.1f}" x2="{cx-6.8:.1f}" y2="{cy_c+0.2:.1f}"/>'
        f'<line x1="{cx:.1f}" y1="{cy_c+2.2:.1f}" x2="{cx+6.8:.1f}" y2="{cy_c+0.2:.1f}"/>'
        f'<line x1="{cx:.1f}" y1="{cy_c+2.2:.1f}" x2="{cx-3.2:.1f}" y2="{cy_c-4.4:.1f}"/>'
        f'<line x1="{cx:.1f}" y1="{cy_c+2.2:.1f}" x2="{cx+3.2:.1f}" y2="{cy_c-4.4:.1f}"/>'
        f'<line x1="{cx-6.8:.1f}" y1="{cy_c+0.2:.1f}" x2="{cx-3.2:.1f}" y2="{cy_c-4.4:.1f}" stroke-opacity="0.5"/>'
        f'<line x1="{cx+6.8:.1f}" y1="{cy_c+0.2:.1f}" x2="{cx+3.2:.1f}" y2="{cy_c-4.4:.1f}" stroke-opacity="0.5"/>'
        f'<line x1="{cx-3.2:.1f}" y1="{cy_c-4.4:.1f}" x2="{cx:.1f}" y2="{cy_c-7.6:.1f}"/>'
        f'<line x1="{cx+3.2:.1f}" y1="{cy_c-4.4:.1f}" x2="{cx:.1f}" y2="{cy_c-7.6:.1f}"/>'
        f'</g>',
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="2.0" fill="{net}"/>',
        f'<circle cx="{cx:.1f}" cy="{cy_c+2.2:.1f}" r="1.5" fill="{node_bg}" stroke="{net}" stroke-width="0.95"/>',
        f'<circle cx="{cx-6.8:.1f}" cy="{cy_c+0.2:.1f}" r="1.5" fill="{node_bg}" stroke="{net}" stroke-width="0.95"/>',
        f'<circle cx="{cx+6.8:.1f}" cy="{cy_c+0.2:.1f}" r="1.5" fill="{node_bg}" stroke="{net}" stroke-width="0.95"/>',
        f'<circle cx="{cx-3.2:.1f}" cy="{cy_c-4.4:.1f}" r="1.5" fill="{node_bg}" stroke="{net}" stroke-width="0.95"/>',
        f'<circle cx="{cx+3.2:.1f}" cy="{cy_c-4.4:.1f}" r="1.5" fill="{node_bg}" stroke="{net}" stroke-width="0.95"/>',
        f'<circle cx="{cx:.1f}" cy="{cy_c-7.6:.1f}" r="2.0" fill="{net}"/>',
    ]
    return "".join(parts), apex_y


def render_patrolling_tit_cat(is_dark, x_start, y_start, x_end, y_end, dur=24.0):
    """
    Render Tít — the chubby British Shorthair guardian cat — patrolling calmly along the
    front walkway of the 3D Neural Grove, facing the direction he walks!
    """
    if is_dark:
        coat_hi, coat_mid, coat_shd = "#D4D4DC", "#9E9EA8", "#64646E"
        belly, ear_in, eye_col, eye_hi, outline = "#F4F4F6", "#787882", "#111216", "#FFFFFF", "#FAFAFA"
        shd_col, lbl_col, lbl_bg, lbl_bd = "rgba(0,0,0,0.55)", "#E4E4E7", "#15171F", "rgba(255,255,255,0.24)"
    else:
        coat_hi, coat_mid, coat_shd = "#A8A8B3", "#7C7C88", "#4E4E58"
        belly, ear_in, eye_col, eye_hi, outline = "#E4E4EA", "#5A5A64", "#09090B", "#FFFFFF", "#27272A"
        shd_col, lbl_col, lbl_bg, lbl_bd = "rgba(9,9,11,0.18)", "#18181B", "#FFFFFF", "rgba(9,9,11,0.20)"

    p1 = f"{x_start:.1f} {y_start:.1f}"
    p2 = f"{x_end:.1f} {y_end:.1f}"
    kt = "0;0.44;0.50;0.94;1"
    pos_vals = f"{p1};{p2};{p2};{p1};{p1}"
    flip_vals = "1 1;1 1;-1 1;-1 1;1 1"

    return f'''
    <g>
      <animateTransform attributeName="transform" type="translate" values="{pos_vals}" keyTimes="{kt}" dur="{dur:.1f}s" repeatCount="indefinite"/>
      <!-- Unflipped name badge -->
      <rect x="-15" y="-41" width="30" height="13" rx="6.5" fill="{lbl_bg}" fill-opacity="0.90" stroke="{lbl_bd}" stroke-width="0.7"/>
      <text x="0" y="-31.8" text-anchor="middle" class="cat-lbl" fill="{lbl_col}">TÍT</text>
      <ellipse cx="0" cy="2" rx="16.5" ry="4.0" fill="{shd_col}"/>

      <g>
        <animateTransform attributeName="transform" type="scale" values="{flip_vals}" keyTimes="{kt}" calcMode="discrete" dur="{dur:.1f}s" repeatCount="indefinite"/>
        <g>
          <animateTransform attributeName="transform" type="translate" values="0 0; 0 -1.5; 0 0" dur="0.78s" repeatCount="indefinite"/>
          <!-- Plush tail -->
          <path d="M -13 -9 C -21 -12, -23 -21, -17 -23 C -14 -24, -13 -20, -15 -18" fill="none" stroke="{coat_shd}" stroke-width="4.2" stroke-linecap="round">
            <animateTransform attributeName="transform" type="rotate" values="-6 -13 -9; 8 -13 -9; -6 -13 -9" dur="2.2s" repeatCount="indefinite"/>
          </path>
          <path d="M -13 -9 C -21 -12, -23 -21, -17 -23 C -14 -24, -13 -20, -15 -18" fill="none" stroke="{coat_hi}" stroke-width="2.0" stroke-linecap="round">
            <animateTransform attributeName="transform" type="rotate" values="-6 -13 -9; 8 -13 -9; -6 -13 -9" dur="2.2s" repeatCount="indefinite"/>
          </path>
          <!-- Stubby legs -->
          <ellipse cx="-8" cy="-1.5" rx="3.2" ry="3.6" fill="{coat_shd}">
            <animate attributeName="cx" values="-9;-6;-9" dur="0.78s" repeatCount="indefinite"/>
          </ellipse>
          <ellipse cx="6" cy="-1.5" rx="3.2" ry="3.6" fill="{coat_shd}">
            <animate attributeName="cx" values="7;4;7" dur="0.78s" repeatCount="indefinite"/>
          </ellipse>
          <!-- Chubby British Shorthair round body -->
          <ellipse cx="-1" cy="-10.8" rx="15.0" ry="10.8" fill="{coat_mid}" stroke="{outline}" stroke-opacity="0.28" stroke-width="0.7"/>
          <ellipse cx="-1.5" cy="-13.2" rx="12.8" ry="7.2" fill="{coat_hi}"/>
          <ellipse cx="4.8" cy="-7.4" rx="7.8" ry="5.6" fill="{belly}" fill-opacity="0.82"/>
          <!-- Front stubby paws -->
          <ellipse cx="-4.8" cy="-0.8" rx="3.4" ry="3.6" fill="{coat_hi}" stroke="{coat_shd}" stroke-width="0.5">
            <animate attributeName="cx" values="-3.8;-6.8;-3.8" dur="0.78s" repeatCount="indefinite"/>
          </ellipse>
          <ellipse cx="8.2" cy="-0.8" rx="3.4" ry="3.6" fill="{coat_hi}" stroke="{coat_shd}" stroke-width="0.5">
            <animate attributeName="cx" values="7.2;10.2;7.2" dur="0.78s" repeatCount="indefinite"/>
          </ellipse>
          <!-- Small wide-set ears -->
          <path d="M 4.4 -24 L 2.2 -31 L 9.2 -26.8 Z" fill="{coat_mid}" stroke="{outline}" stroke-opacity="0.28" stroke-width="0.6"/>
          <path d="M 4.7 -24.8 L 3.4 -29.1 L 7.8 -26.6 Z" fill="{ear_in}"/>
          <path d="M 14.2 -26.6 L 19.2 -30.6 L 18.0 -23.5 Z" fill="{coat_hi}" stroke="{outline}" stroke-opacity="0.28" stroke-width="0.6"/>
          <path d="M 15.0 -26.2 L 18.0 -28.9 L 17.3 -24.3 Z" fill="{ear_in}"/>
          <!-- Big round teddy-bear British Shorthair head -->
          <ellipse cx="11.2" cy="-18.8" rx="10.8" ry="9.2" fill="{coat_hi}" stroke="{outline}" stroke-opacity="0.30" stroke-width="0.7"/>
          <ellipse cx="11.8" cy="-16.2" rx="9.8" ry="5.2" fill="{belly}" fill-opacity="0.45"/>
          <!-- Expressive round eyes -->
          <circle cx="9.0" cy="-19.8" r="2.0" fill="{eye_col}"/>
          <circle cx="8.4" cy="-20.4" r="0.68" fill="{eye_hi}"/>
          <circle cx="16.0" cy="-19.8" r="2.0" fill="{eye_col}"/>
          <circle cx="15.4" cy="-20.4" r="0.68" fill="{eye_hi}"/>
          <!-- Tiny nose & :3 smile -->
          <polygon points="12.4,-17.5 13.8,-17.5 13.1,-16.6" fill="{eye_col}"/>
          <path d="M 11.1 -15.9 Q 12.1 -14.9 13.1 -15.9 Q 14.1 -14.9 15.1 -15.9" fill="none" stroke="{eye_col}" stroke-width="0.82" stroke-linecap="round"/>
          <!-- Whiskers -->
          <g stroke="{outline}" stroke-opacity="0.45" stroke-width="0.52">
            <line x1="6.4" y1="-16.9" x2="2.2" y2="-17.5"/>
            <line x1="6.4" y1="-15.5" x2="2.4" y2="-15.1"/>
            <line x1="19.1" y1="-16.9" x2="23.2" y2="-17.5"/>
            <line x1="19.1" y1="-15.5" x2="23.0" y2="-15.1"/>
          </g>
        </g>
      </g>
    </g>'''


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
                "trunk": "#8F8F9B",
                "trunk_shd": "#4A4A54",
                "ground_shd": "rgba(0,0,0,0.48)",
                "net": "#FFFFFF",
                "node_bg": "#0A0B0F",
                "canopy": {
                    1: ("#A1A1AA", "#71717A", "#4A4A54", "rgba(255,255,255,0.16)"),
                    2: ("#A1A1AC", "#72727E", "#484852", "rgba(255,255,255,0.20)"),
                    3: ("#B8B8C2", "#7E7E8A", "#4C4C56", "rgba(255,255,255,0.24)"),
                    4: ("#D4D4DC", "#8E8E9B", "#52525E", "rgba(255,255,255,0.32)"),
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
                "trunk": "#686874",
                "trunk_shd": "#3F3F48",
                "ground_shd": "rgba(9,9,11,0.14)",
                "net": "#09090B",
                "node_bg": "#FFFFFF",
                "canopy": {
                    1: ("#9A9AA4", "#767680", "#565660", "rgba(9,9,11,0.16)"),
                    2: ("#B4B4BE", "#8C8C96", "#666670", "rgba(9,9,11,0.18)"),
                    3: ("#C8C8D0", "#9E9EA8", "#72727C", "rgba(9,9,11,0.22)"),
                    4: ("#DCDCE3", "#B0B0BA", "#7E7E8A", "rgba(9,9,11,0.28)"),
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

    # Tít patrolling calmly along the front walkway of the 3D Neural Grove!
    cat_patrol_svg = render_patrolling_tit_cat(
        is_dark,
        x_start=p_bl[0] + 64.0,
        y_start=p_bl[1] + 22.0,
        x_end=p_br[0] - 88.0,
        y_end=p_br[1] + 10.0,
        dur=24.0,
    )

    # 2 gentle drifting monochrome leaves from the tallest ancient tree
    pk_x, pk_y = peak_top
    leaf_path_1 = f"M {pk_x:.1f} {pk_y + 6:.1f} C {pk_x - 28:.1f} {pk_y + 28:.1f}, {pk_x + 18:.1f} {pk_y + 56:.1f}, {pk_x - 16:.1f} {min(296.0, pk_y + 84):.1f}"
    leaf_path_2 = f"M {pk_x + 8:.1f} {pk_y + 12:.1f} C {pk_x + 34:.1f} {pk_y + 34:.1f}, {pk_x - 10:.1f} {pk_y + 60:.1f}, {pk_x + 22:.1f} {min(296.0, pk_y + 88):.1f}"

    # Real Data Telemetry Pills
    peak_label = f'{data["peak_day"]["count"]} ({format_short_date(data["peak_day"]["date"])})' if data["peak_day"]["count"] > 0 else "0"
    stats = [
        ("YEARLY TOTAL", f'{data["total"]:,}', 36, 198),
        ("ACTIVE DAYS", f'{data["active_days"]} / {data["total_days"]}', 246, 198),
        ("LONGEST STREAK", f'{data["longest_streak"]} days', 456, 198),
        ("PEAK DAY", peak_label, 666, 212),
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

    # Synchronized Broad-Canopy Neural Tree Legend (SEED -> GROVE)
    legend_svg = []
    lx0 = 954.0
    ly_base = 363.0
    legend_svg.append(f'<circle cx="{lx0:.1f}" cy="{ly_base-2:.1f}" r="2.0" fill="{c["text_muted"]}"/>')
    for lv, dx_off, fake_cnt in [(1, 20, 1), (2, 44, 6), (3, 72, 18), (4, 104, 42)]:
        mini_tree, _ = render_neural_broad_tree(lx0 + dx_off, ly_base, lv, fake_cnt, 260, c["botanical"])
        legend_svg.append(mini_tree)

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1180" height="392" viewBox="0 0 1180 392" role="img" aria-label="GitHub 3D Monochrome Neural Grove for {escape(username)}: {data['total']:,} contributions in the last year, guarded by Tít.">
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
    .cat-lbl {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; font-size: 7.8px; font-weight: 700; letter-spacing: 0.12em; }}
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
    <text x="218" y="38" class="hdr-sub" fill="{c['text_muted']}">·  3D.NEURAL.GROVE  ·  GUARDIAN: TÍT</text>

    <!-- Live Yearly Total Badge -->
    <rect x="854" y="22" width="292" height="24" rx="12" fill="{c['pill']}" fill-opacity="{c['pill_op']}" stroke="{c['border_hi']}" stroke-opacity="{c['border_op']}" stroke-width="0.9"/>
    <text x="1000" y="37.5" text-anchor="middle" class="hdr-sub" fill="{c['text_mid']}">{data['total']:,} CONTRIBUTIONS · LAST YEAR</text>

    <!-- 3D Isometric Earth Plinth -->
    <polygon points="{plinth_pts}" fill="{c['panel']}" fill-opacity="{c['panel_op']}" stroke="{c['border_hi']}" stroke-opacity="{c['border_op']}" stroke-width="1"/>

    <!-- Isometric Earth Tiles -->
    <g>{"".join(tiles_svg)}</g>

    <!-- Synchronized Broad-Canopy 3D Neural Grove -->
    <g>{"".join(trees_svg)}</g>

    <!-- Month Markers -->
    {"".join(month_labels_svg)}

    <!-- Tít (Chubby British Shorthair) Patrolling the Neural Grove -->
    {cat_patrol_svg}

    <!-- 2 Gentle Drifting Monochrome Leaves -->
    <ellipse rx="2.2" ry="1.0" fill="{c['leaf']}" opacity="0">
      <animateMotion path="{leaf_path_1}" dur="7.8s" repeatCount="indefinite" rotate="auto"/>
      <animate attributeName="opacity" values="0;0.75;0.55;0" keyTimes="0;0.18;0.80;1" dur="7.8s" repeatCount="indefinite"/>
    </ellipse>
    <ellipse rx="1.8" ry="0.9" fill="{c['leaf']}" opacity="0">
      <animateMotion path="{leaf_path_2}" dur="8.6s" begin="3.8s" repeatCount="indefinite" rotate="auto"/>
      <animate attributeName="opacity" values="0;0.65;0.48;0" keyTimes="0;0.18;0.80;1" dur="8.6s" begin="3.8s" repeatCount="indefinite"/>
    </ellipse>

    <!-- Bottom Telemetry Divider -->
    <line x1="36" y1="318" x2="1144" y2="318" stroke="{c['divider']}" stroke-opacity="{c['divider_op']}" stroke-width="1"/>

    <!-- Real Yearly Telemetry Pills -->
    {"".join(stats_svg)}

    <!-- Synchronized Botanical Neural Legend -->
    <text x="938" y="356" text-anchor="end" class="leg-txt" fill="{c['text_muted']}">SEED</text>
    {"".join(legend_svg)}
    <text x="1090" y="356" class="leg-txt" fill="{c['text_muted']}">GROVE</text>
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
        f"Updated 3D Monochrome Neural Grove + Guardian Tít for @{args.username}: "
        f"{data['total']:,} contributions | {data['active_days']}/{data['total_days']} active days | "
        f"streak={data['longest_streak']}d | peak={data['peak_day']['count']} ({data['peak_day']['date']})"
    )


if __name__ == "__main__":
    main()
