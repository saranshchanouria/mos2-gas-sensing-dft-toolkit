"""Minimal parser for SIESTA standard-output files.

SIESTA output formats vary between versions and run types, so this parser
searches for the final occurrence of a small set of well-known lines:

* total energy:   ``siesta: Total = -123.456789``
                  ``siesta: E_KS(eV) = -123.456789``
* Fermi energy:   ``siesta: Fermi = -4.123456``
* band gap:       ``Band gap = 1.234 eV`` (as printed by some utilities)

It deliberately does not guess: a quantity that is not found is returned
as ``None`` so the caller can see what the output actually contained.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

_TOTAL_PATTERNS = [
    re.compile(r"siesta:\s*Total\s*=\s*(-?\d+\.\d+)"),
    re.compile(r"siesta:\s*E_KS\(eV\)\s*=\s*(-?\d+\.\d+)"),
    re.compile(r"Total energy\s*=\s*(-?\d+\.\d+)\s*eV", re.IGNORECASE),
]
_FERMI_PATTERN = re.compile(r"siesta:\s*Fermi\s*=\s*(-?\d+\.\d+)")
_GAP_PATTERN = re.compile(r"[Bb]and gap\s*=\s*(-?\d+\.\d+)\s*eV")
_CONVERGED_PATTERN = re.compile(r"SCF cycle converged", re.IGNORECASE)


@dataclass(frozen=True)
class SiestaResult:
    total_energy_ev: float | None
    fermi_energy_ev: float | None
    band_gap_ev: float | None
    scf_converged: bool


def _last_match(patterns: list[re.Pattern], text: str) -> float | None:
    """Return the value from the last match of any pattern, by position."""
    best_position = -1
    best_value: float | None = None
    for pattern in patterns:
        for match in pattern.finditer(text):
            if match.start() > best_position:
                best_position = match.start()
                best_value = float(match.group(1))
    return best_value


def parse_siesta_output(text: str) -> SiestaResult:
    """Parse SIESTA output text. The last SCF values win."""
    return SiestaResult(
        total_energy_ev=_last_match(_TOTAL_PATTERNS, text),
        fermi_energy_ev=_last_match([_FERMI_PATTERN], text),
        band_gap_ev=_last_match([_GAP_PATTERN], text),
        scf_converged=bool(_CONVERGED_PATTERN.search(text)),
    )


def parse_siesta_file(path: str | Path) -> SiestaResult:
    return parse_siesta_output(Path(path).read_text(encoding="utf-8", errors="replace"))
