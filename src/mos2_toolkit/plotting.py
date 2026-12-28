"""Dependency-free SVG chart of adsorption energies.

Matplotlib is the usual choice for publication figures, but generating a
simple bar chart as SVG with the standard library keeps this toolkit
runnable on a bare HPC login node and makes the example output diff-able
in version control.
"""

from __future__ import annotations

import html

from .core import AdsorptionResult


def adsorption_energy_svg(results: list[AdsorptionResult], width: int = 720) -> str:
    """Return an SVG horizontal bar chart of E_ads per gas."""
    if not results:
        raise ValueError("no results to plot")
    row_height = 34
    top, left, right = 48, 90, 90
    height = top + row_height * len(results) + 36
    plot_width = width - left - right
    max_magnitude = max(abs(r.adsorption_energy_ev) for r in results) or 1.0
    scale = plot_width / max_magnitude

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" font-family="sans-serif" font-size="13">',
        f'<rect width="{width}" height="{height}" fill="white"/>',
        f'<text x="{width / 2}" y="26" text-anchor="middle" font-size="16" '
        f'font-weight="bold">Adsorption energy by gas (eV)</text>',
    ]
    # Zero line at the right edge of the plot area: bars grow leftwards
    # for exothermic (negative) adsorption.
    zero_x = left + plot_width
    parts.append(
        f'<line x1="{zero_x}" y1="{top - 8}" x2="{zero_x}" '
        f'y2="{top + row_height * len(results)}" stroke="#444" stroke-width="1"/>'
    )
    for index, result in enumerate(results):
        y = top + index * row_height
        bar_width = abs(result.adsorption_energy_ev) * scale
        bar_x = zero_x - bar_width if result.adsorption_energy_ev < 0 else zero_x
        colour = "#2563eb" if result.adsorption_energy_ev < 0 else "#dc2626"
        parts.append(
            f'<text x="{left - 10}" y="{y + 19}" text-anchor="end">'
            f"{html.escape(result.gas)}</text>"
        )
        parts.append(
            f'<rect x="{bar_x:.1f}" y="{y + 4}" width="{bar_width:.1f}" '
            f'height="20" fill="{colour}" rx="3"/>'
        )
        parts.append(
            f'<text x="{zero_x + 8}" y="{y + 19}">'
            f"{result.adsorption_energy_ev:.2f}</text>"
        )
    parts.append(
        f'<text x="{width / 2}" y="{height - 10}" text-anchor="middle" fill="#555">'
        "More negative = stronger binding. Example data are illustrative; "
        "see examples/sample_results.csv.</text>"
    )
    parts.append("</svg>")
    return "\n".join(parts) + "\n"
