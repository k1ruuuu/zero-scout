"""Record GitHub star totals and render the README chart from observations."""

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

ASSETS = Path(__file__).resolve().parents[1] / "assets"
DATA = ASSETS / "star-history.json"
CHART = ASSETS / "star-history.svg"


def render_chart(observations):
    times = [datetime.fromisoformat(row["observed_at"]) for row in observations]
    counts = [row["stars"] for row in observations]
    left, right, top, bottom = 76, 838, 91, 227
    peak = max(counts)
    interval = max(1, (peak + 3) // 4)
    ceiling = max(1, ((peak + interval - 1) // interval) * interval)
    span = (times[-1] - times[0]).total_seconds()
    points = [
        (
            left + (right - left) * (time - times[0]).total_seconds() / span
            if span else (left + right) / 2,
            bottom - (bottom - top) * count / ceiling,
        )
        for time, count in zip(times, counts, strict=True)
    ]

    grid = []
    for tick in range(0, ceiling + 1, interval):
        y = bottom - (bottom - top) * tick / ceiling
        grid.append(f'<path class="grid" d="M{left} {y:.1f}H{right}"/>')
        grid.append(f'<text class="hint" x="64" y="{y + 4:.1f}" text-anchor="end">{tick:,}</text>')

    end_x, end_y = points[-1]
    first = times[0].strftime("%Y-%m-%d")
    last = times[-1].strftime("%Y-%m-%d")
    if first == last:
        date_labels = f'<text class="hint" x="457" y="251" text-anchor="middle">{first} UTC</text>'
    else:
        date_labels = (
            f'<text class="hint" x="{left}" y="251">{first} UTC</text>'
            f'<text class="hint" x="{right}" y="251" text-anchor="end">{last} UTC</text>'
        )
    series = ""
    if len(points) > 1:
        start_x, start_y = points[0]
        steps = " ".join(f"H{x:.1f} V{y:.1f}" for x, y in points[1:])
        series = f'<path class="series" d="M{start_x:.1f} {start_y:.1f} {steps}"/>'

    star_label = "star" if counts[-1] == 1 else "stars"
    observed = times[-1].strftime("%Y-%m-%d %H:%M UTC")
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="900" height="276" viewBox="0 0 900 276" role="img" aria-labelledby="title desc">
  <title id="title">Zero-Scout star history</title>
  <desc id="desc">GitHub reported {counts[-1]:,} {star_label} at the last recorded change or initial observation on {observed}.</desc>
  <style>
    .frame {{ fill: #071824; stroke: #1b4151; }}
    .label, .hint, .title {{ font-family: system-ui, sans-serif; }}
    .title {{ fill: #ecfafa; font-size: 23px; font-weight: 700; }}
    .label {{ fill: #59e4d5; font-size: 17px; font-weight: 700; }}
    .hint {{ fill: #adc6cc; font-size: 13px; }}
    .grid {{ fill: none; stroke: #24424e; stroke-width: 1; }}
    .series {{ fill: none; stroke: #59e4d5; stroke-width: 3; }}
  </style>
  <rect class="frame" x="0.5" y="0.5" width="899" height="275" rx="15"/>
  <text class="title" x="38" y="42">Star History</text>
  <text class="hint" x="38" y="65">Observed GitHub star totals</text>
  <text class="label" x="858" y="42" text-anchor="end">{counts[-1]:,} {star_label}</text>
  <text class="hint" x="858" y="65" text-anchor="end">Last recorded {observed}</text>
  {"".join(grid)}
  {series}
  <circle cx="{end_x:.1f}" cy="{end_y:.1f}" r="5" fill="#59e4d5"/>
  {date_labels}
</svg>
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--count", type=int, help="Current stargazers_count returned by GitHub")
    args = parser.parse_args()
    if args.count is not None and args.count < 0:
        parser.error("The star count must be nonnegative.")

    observations = json.loads(DATA.read_text(encoding="utf-8")) if DATA.exists() else []
    changed = args.count is not None and (not observations or args.count != observations[-1]["stars"])
    if changed:
        now = datetime.now(timezone.utc).isoformat()
        observations.append({"observed_at": now, "stars": args.count})
    if not observations:
        parser.error("Provide --count from GitHub to create the initial observation.")

    chart = render_chart(observations)
    if changed:
        DATA.write_text(json.dumps(observations, indent=2) + "\n", encoding="utf-8")
    if not CHART.exists() or CHART.read_text(encoding="utf-8") != chart:
        CHART.write_text(chart, encoding="utf-8")


if __name__ == "__main__":
    main()
