"""Command-line interface.

Examples
--------
Analyse a CSV of DFT total energies::

    python -m mos2_toolkit analyze examples/sample_results.csv \
        --temperature 300 --chart assets/adsorption_energy.svg

Parse a SIESTA output file::

    python -m mos2_toolkit parse-siesta examples/sample_siesta.out

Judge a convergence series::

    python -m mos2_toolkit convergence examples/convergence.csv \
        --atoms 27 --parameter-name "mesh cutoff (Ry)"
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import convergence as convergence_module
from .core import load_results, markdown_report
from .plotting import adsorption_energy_svg
from .siesta import parse_siesta_file


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="mos2-toolkit",
        description="Analyse DFT gas-sensing results for MoS2 and related 2D materials.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    analyze = subparsers.add_parser("analyze", help="analyse a CSV of DFT total energies")
    analyze.add_argument("csv", help="CSV with gas,total-energy and band-gap columns")
    analyze.add_argument("--temperature", type=float, default=300.0, help="kelvin (default 300)")
    analyze.add_argument("--output", help="write the Markdown report to this file")
    analyze.add_argument("--chart", help="write an SVG adsorption-energy chart to this file")

    parse = subparsers.add_parser("parse-siesta", help="parse a SIESTA output file")
    parse.add_argument("output_file", help="path to the SIESTA .out file")

    conv = subparsers.add_parser("convergence", help="judge a convergence series")
    conv.add_argument("csv", help="CSV with parameter,total_energy_ev columns")
    conv.add_argument("--atoms", type=int, required=True, help="atoms in the unit cell")
    conv.add_argument("--tolerance", type=float, default=1.0, help="meV/atom (default 1)")
    conv.add_argument("--parameter-name", default="parameter", help="label for the parameter")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if args.command == "analyze":
        results = load_results(args.csv, temperature_k=args.temperature)
        report = markdown_report(results)
        if args.output:
            Path(args.output).write_text(report, encoding="utf-8")
            print(f"Wrote report to {args.output}")
        else:
            print(report)
        if args.chart:
            Path(args.chart).write_text(adsorption_energy_svg(results), encoding="utf-8")
            print(f"Wrote chart to {args.chart}")
        return 0

    if args.command == "parse-siesta":
        result = parse_siesta_file(args.output_file)
        print(f"Total energy (eV):  {result.total_energy_ev}")
        print(f"Fermi energy (eV):  {result.fermi_energy_ev}")
        print(f"Band gap (eV):      {result.band_gap_ev}")
        print(f"SCF converged:      {result.scf_converged}")
        return 0

    if args.command == "convergence":
        report = convergence_module.load_convergence_csv(
            args.csv, n_atoms=args.atoms, tolerance_mev_per_atom=args.tolerance
        )
        print(convergence_module.markdown_report(report, args.parameter_name))
        return 0

    return 2


if __name__ == "__main__":
    sys.exit(main())
