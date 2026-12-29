"""
gpx_to_js_data.py — Generate a new accomplishment from a GPX file.

Usage:
    Edit the settings below, then run: python gpx_to_js_data.py

Output (stdout):
    1. A route entry to paste into ACTIVITIES_DATA in scripts/activities-data.js
    2. An .accomplishment block to paste into index.html
    A point-count summary goes to stderr.
"""

import re
import sys
import os

gpx_path = r"S:\Downloads\portfolio_update\18th_Street_Bridge_Everesting_Take_T_w_o_Three_.gpx"
use_all_points = False  # True keeps every point; False samples down to ~800
name = "Everest 2026"
slug = "everest-2026"  # links the HTML card to its route; must be unique
activity_id = 20136170041  # Strava activity id

if not os.path.exists(gpx_path):
    print(f"Error: file not found: {gpx_path}", file=sys.stderr)
    sys.exit(1)

# ── Parse GPX ─────────────────────────────────────────────────────────────

with open(gpx_path, "r", encoding="utf-8") as f:
    content = f.read()

# Try standard format (lat/lon attributes in order lat then lon)
points = re.findall(r'trkpt lat="([^"]+)" lon="([^"]+)"', content)

# Fall back to Garmin format (lon before lat)
if not points:
    raw = re.findall(r'trkpt lon="([^"]+)" lat="([^"]+)"', content)
    points = [(p[1], p[0]) for p in raw]

if not points:
    print("Error: no track points found in GPX file.", file=sys.stderr)
    sys.exit(1)

full = [[float(p[0]), float(p[1])] for p in points]
total = len(full)

# ── Sample points ──────────────────────────────────────────────────────────

route = full if use_all_points else full[::max(1, total // 800)]
print(f"Using {len(route)} of {total} points.", file=sys.stderr)

PER_LINE = 5
point_lines = "\n".join(
    "      " + ", ".join(f"[{lat}, {lon}]" for lat, lon in route[i:i + PER_LINE]) + ","
    for i in range(0, len(route), PER_LINE)
)

# ── Print route entry (scripts/activities-data.js) ─────────────────────────

print(f"""  "{slug}": {{
    color: "#1D9E75", // teal=cycling, blue=#378ADD running, red=#A32D2D race
    mapBg: "#0b2e22", // dark teal=cycling, #0a1a2a=running, #0d1a0d=race
    startColor: "#5DCAA5", // teal=cycling, #60a5fa=running, #4ade80=race
    // prettier-ignore
    points: [
{point_lines}
    ],
  }},
""")

# ── Print card (index.html) ────────────────────────────────────────────────
# Outer class: accomplishment-highlight (always shown) | accomplishment-extended ("More" only)
# Dot and badge classes: cycling | running | race | spartan
# Hall of Fame entries: add "hof" to .accomplishment-card and, as the first link:
#   <a class="accomplishment-hof-link" href="..." target="_blank">★ Hall of Fame</a>
# Blog posts, before the Strava link:
#   <a class="accomplishment-blog-link" href="pages/blog/...">Read the full story →</a>

print(f"""<div class="accomplishment accomplishment-highlight">
    <div class="accomplishment-month">TODO Mon YYYY</div>
    <div class="accomplishment-dot cycling">
        <div class="accomplishment-dot-inner"></div>
    </div>
    <div class="accomplishment-card">
        <div class="accomplishment-body">
            <div class="accomplishment-header">
                <h3>{name}</h3>
                <div class="accomplishment-badges">
                    <span class="accomplishment-badge cycling">cycling</span>
                </div>
            </div>
            <p class="accomplishment-desc no-top">
                TODO description
            </p>
            <div class="accomplishment-stats">
                <div class="accomplishment-stat">
                    <div class="accomplishment-stat-val">TODO</div>
                    <div class="accomplishment-stat-label">TODO</div>
                </div>
            </div>
        </div>
        <div class="accomplishment-route">
            <div class="accomplishment-map" data-activity="{slug}"></div>
            <div class="accomplishment-route-stats">
                <div class="accomplishment-route-stat">
                    <span class="accomplishment-route-stat-label">distance</span>
                    <span class="accomplishment-route-stat-val">TODO mi</span>
                </div>
                <div class="accomplishment-route-stat">
                    <span class="accomplishment-route-stat-label">elapsed time</span>
                    <span class="accomplishment-route-stat-val">TODO</span>
                </div>
                <div class="accomplishment-route-stat">
                    <span class="accomplishment-route-stat-label">elevation gain</span>
                    <span class="accomplishment-route-stat-val">TODO ft</span>
                </div>
            </div>
            <div class="accomplishment-links">
                <a class="accomplishment-strava-link" href="https://www.strava.com/activities/{activity_id}"
                    target="_blank">View on Strava</a>
            </div>
        </div>
    </div>
</div>""")
