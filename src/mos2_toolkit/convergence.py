"""Convergence-test analysis for DFT calculations.

Given total energies computed at increasing values of a numerical
parameter (mesh cutoff, k-point density, basis size, ...), decide the
smallest parameter value whose energy is converged with respect to the
largest value tested, within a tolerance in meV/atom.

The recommended value must satisfy the tolerance for itself *and* for
every larger value tested.  That guards against recommending a point
that happens to cross the reference energy by accident in a
non-monotonic convergence series.
"""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ConvergencePoint:
    parameter: float
    total_energy_ev: float
    delta_mev_per_atom: float  # vs. the largest parameter value tested


@dataclass(frozen=True)
class ConvergenceReport:
    points: list[ConvergencePoint]
    tolerance_mev_per_atom: float
    recommended_parameter: float | None


def analyse_convergence(
    parameter_values: list[float],
    total_energies_ev: list[float],
    n_atoms: int,
    tolerance_mev_per_atom: float = 1.0,
) -> ConvergenceReport:
    if len(parameter_values) != len(total_energies_ev):
        raise ValueError("parameter_values and total_energies_ev must align")
    if len(parameter_values) < 2:
        raise ValueError("need at least two points to judge convergence")
    if n_atoms <= 0:
        raise ValueError("n_atoms must be positive")

    pairs = sorted(zip(parameter_values, total_energies_ev))
    reference_energy = pairs[-1][1]
    points = [
        ConvergencePoint(
            parameter=value,
            total_energy_ev=energy,
            delta_mev_per_atom=abs(energy - reference_energy) * 1000.0 / n_atoms,
        )
        for value, energy in pairs
    ]

    recommended = None
    for index, point in enumerate(points):
        if all(
            later.delta_mev_per_atom <= tolerance_mev_per_atom
            for later in points[index:]
        ):
            recommended = point.parameter
            break

    return ConvergenceReport(
        points=points,
        tolerance_mev_per_atom=tolerance_mev_per_atom,
        recommended_parameter=recommended,
    )


def load_convergence_csv(
    csv_path: str | Path, n_atoms: int, tolerance_mev_per_atom: float = 1.0
) -> ConvergenceReport:
    """Load a two-column CSV: ``parameter,total_energy_ev``."""
    parameters: list[float] = []
    energies: list[float] = []
    with open(csv_path, newline="", encoding="utf-8") as handle:
        rows = [line for line in handle if not line.lstrip().startswith("#")]
    for row in csv.DictReader(rows):
        parameters.append(float(row["parameter"]))
        energies.append(float(row["total_energy_ev"]))
    return analyse_convergence(parameters, energies, n_atoms, tolerance_mev_per_atom)


def markdown_report(report: ConvergenceReport, parameter_name: str = "parameter") -> str:
    lines = [
        f"Convergence vs. {parameter_name} "
        f"(tolerance {report.tolerance_mev_per_atom:g} meV/atom)",
        "",
        f"| {parameter_name} | Total energy (eV) | |dE| vs. largest (meV/atom) |",
        "|---:|---:|---:|",
    ]
    for point in report.points:
        marker = " <- recommended" if point.parameter == report.recommended_parameter else ""
        lines.append(
            f"| {point.parameter:g} | {point.total_energy_ev:.6f} | "
            f"{point.delta_mev_per_atom:.3f}{marker} |"
        )
    lines.append("")
    if report.recommended_parameter is None:
        lines.append(
            "No tested value is converged within tolerance; "
            "extend the series to larger values."
        )
    else:
        lines.append(
            f"Recommended {parameter_name}: **{report.recommended_parameter:g}** "
            "(smallest value converged within tolerance, with all larger "
            "values also converged)."
        )
    lines.append("")
    return "\n".join(lines)
