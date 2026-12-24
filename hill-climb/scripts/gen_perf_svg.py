#!/usr/bin/env python3
"""
Standardized SVG performance comparison chart generator for Apple Silicon bare-metal inference repos.

Usage:
    python3 gen_perf_svg.py <spec.json> <output.svg>
"""
import html
import json
import sys
from pathlib import Path


def fmt_num(val: float, unit: str) -> str:
    if val >= 1000:
        return f"{val:,.0f} {unit}".strip()
    elif val >= 100:
        return f"{val:,.1f} {unit}".strip()
    elif val >= 10:
        return f"{val:.1f} {unit}".strip()
    else:
        return f"{val:.2f} {unit}".strip()


def generate_svg(spec: dict) -> str:
    title = html.escape(spec["title"])
    subtitle = html.escape(spec["subtitle"])
    baseline_label = html.escape(spec.get("baseline_label", "Starting Baseline"))
    current_label = html.escape(spec.get("current_label", "This Engine"))
    metrics = spec["metrics"]
    footer_stats = spec.get("footer_stats", [])

    width = 860
    header_h = 104
    row_h = 74
    metrics_h = len(metrics) * row_h
    footer_h = 86 if footer_stats else 22
    height = header_h + metrics_h + footer_h + 14

    label_x = 28
    bar_x = 256
    track_w = 328
    val_x = bar_x + track_w + 14  # 598
    badge_x = 724
    badge_w = 110  # ends at 834 (26px right padding)

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" preserveAspectRatio="xMidYMid meet" role="img" aria-label="{title} Performance Comparison">',
        "  <defs>",
        '    <linearGradient id="bgGrad" x1="0" y1="0" x2="1" y2="1">',
        '      <stop offset="0%" stop-color="#0d1117"/>',
        '      <stop offset="100%" stop-color="#131a24"/>',
        "    </linearGradient>",
        '    <linearGradient id="accentGrad" x1="0" y1="0" x2="1" y2="0">',
        '      <stop offset="0%" stop-color="#22c55e"/>',
        '      <stop offset="100%" stop-color="#06b6d4"/>',
        "    </linearGradient>",
        '    <linearGradient id="baseGrad" x1="0" y1="0" x2="1" y2="0">',
        '      <stop offset="0%" stop-color="#475569"/>',
        '      <stop offset="100%" stop-color="#64748b"/>',
        "    </linearGradient>",
        '    <linearGradient id="badgeGrad" x1="0" y1="0" x2="1" y2="0">',
        '      <stop offset="0%" stop-color="#14532d"/>',
        '      <stop offset="100%" stop-color="#164e63"/>',
        "    </linearGradient>",
        "    <style>",
        '      .font { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; }',
        "      .title { font-size: 19px; font-weight: 700; fill: #f8fafc; }",
        "      .subtitle { font-size: 12.5px; font-weight: 400; fill: #94a3b8; }",
        "      .legend { font-size: 11.5px; font-weight: 600; fill: #cbd5e1; }",
        "      .row-label { font-size: 13px; font-weight: 600; fill: #f1f5f9; }",
        "      .row-sub { font-size: 11px; font-weight: 400; fill: #94a3b8; }",
        "      .val-base { font-size: 11.5px; font-weight: 500; fill: #94a3b8; }",
        "      .val-curr { font-size: 12px; font-weight: 700; fill: #f8fafc; }",
        "      .badge-txt { font-size: 11.5px; font-weight: 700; fill: #6ee7b7; text-anchor: middle; }",
        "      .stat-lbl { font-size: 10px; font-weight: 600; fill: #94a3b8; letter-spacing: 0.4px; }",
        "      .stat-val { font-size: 13.5px; font-weight: 700; fill: #f8fafc; }",
        "    </style>",
        "  </defs>",
        "",
        f'  <rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="14" fill="url(#bgGrad)" stroke="#30363d" stroke-width="1"/>',
        "",
        "  <!-- Header -->",
        f'  <text x="{label_x}" y="36" class="font title">{title}</text>',
        f'  <text x="{label_x}" y="56" class="font subtitle">{subtitle}</text>',
        "",
        "  <!-- Legend -->",
        f'  <rect x="{label_x}" y="72" width="12" height="12" rx="3" fill="url(#baseGrad)"/>',
        f'  <text x="{label_x + 18}" y="82" class="font legend">{baseline_label}</text>',
        f'  <rect x="{label_x + 210}" y="72" width="12" height="12" rx="3" fill="url(#accentGrad)"/>',
        f'  <text x="{label_x + 228}" y="82" class="font legend">{current_label}</text>',
        f'  <line x1="{label_x}" y1="{header_h - 4}" x2="{width - label_x}" y2="{header_h - 4}" stroke="#1e293b" stroke-width="1"/>',
    ]

    for idx, m in enumerate(metrics):
        y = header_h + idx * row_h
        lbl = html.escape(m["label"])
        sub = html.escape(m.get("sublabel", ""))
        b_val = float(m["baseline"])
        c_val = float(m["current"])
        unit = m.get("unit", "tokens/s")
        b_text = html.escape(m.get("baseline_text") or fmt_num(b_val, unit))
        c_text = html.escape(m.get("current_text") or fmt_num(c_val, unit))
        badge = html.escape(m["badge"])

        row_max = max(b_val, c_val, 1e-6)
        bw = max(6.0, (b_val / row_max) * track_w)
        cw = max(6.0, (c_val / row_max) * track_w)

        if idx % 2 == 1:
            parts.append(f'  <rect x="16" y="{y + 2}" width="{width - 32}" height="{row_h - 4}" rx="8" fill="#161f2e" fill-opacity="0.55"/>')

        parts.append(f'  <text x="{label_x}" y="{y + 30}" class="font row-label">{lbl}</text>')
        if sub:
            parts.append(f'  <text x="{label_x}" y="{y + 48}" class="font row-sub">{sub}</text>')

        parts.append(f'  <rect x="{bar_x}" y="{y + 15}" width="{track_w}" height="15" rx="4" fill="#1e293b"/>')
        parts.append(f'  <rect x="{bar_x}" y="{y + 38}" width="{track_w}" height="18" rx="4" fill="#1e293b"/>')

        parts.append(f'  <rect x="{bar_x}" y="{y + 15}" width="{bw:.1f}" height="15" rx="4" fill="url(#baseGrad)"/>')
        parts.append(f'  <text x="{val_x}" y="{y + 27}" class="font val-base">{b_text}</text>')

        parts.append(f'  <rect x="{bar_x}" y="{y + 38}" width="{cw:.1f}" height="18" rx="4" fill="url(#accentGrad)"/>')
        parts.append(f'  <text x="{val_x}" y="{y + 51}" class="font val-curr">{c_text}</text>')

        parts.append(f'  <rect x="{badge_x}" y="{y + 22}" width="{badge_w}" height="28" rx="14" fill="url(#badgeGrad)" stroke="#10b981" stroke-opacity="0.45" stroke-width="1"/>')
        parts.append(f'  <text x="{badge_x + badge_w / 2:.1f}" y="{y + 40}" class="font badge-txt">{badge}</text>')

    if footer_stats:
        fy = header_h + metrics_h + 12
        parts.append(f'  <line x1="{label_x}" y1="{fy}" x2="{width - label_x}" y2="{fy}" stroke="#1e293b" stroke-width="1"/>')
        n = len(footer_stats)
        gap = 12
        total_w = width - 2 * label_x
        card_w = (total_w - gap * (n - 1)) / n
        for i, st in enumerate(footer_stats):
            cx = label_x + i * (card_w + gap)
            cy = fy + 14
            parts.append(f'  <rect x="{cx:.1f}" y="{cy}" width="{card_w:.1f}" height="52" rx="8" fill="#161f2e" stroke="#263244" stroke-width="1"/>')
            parts.append(f'  <text x="{cx + 12:.1f}" y="{cy + 20}" class="font stat-lbl">{html.escape(st["label"].upper())}</text>')
            parts.append(f'  <text x="{cx + 12:.1f}" y="{cy + 40}" class="font stat-val">{html.escape(st["value"])}</text>')

    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def main():
    if len(sys.argv) != 3:
        print("Usage: gen_perf_svg.py <spec.json> <output.svg>", file=sys.stderr)
        sys.exit(1)
    spec = json.loads(Path(sys.argv[1]).read_text())
    out = Path(sys.argv[2])
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(generate_svg(spec))
    print(f"Wrote {out} ({out.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
