"""Core physics for analysing DFT gas-sensing results.

The quantities here are the ones routinely reported for two-dimensional
sensor materials such as MoS2:

* adsorption energy
      E_ads = E(complex) - E(substrate) - E(gas)
  A negative value means adsorption is exothermic.
* desorption / recovery time, from transition-state theory
      tau = (1 / nu0) * exp(|E_ads| / (k_B * T))
  where nu0 is an attempt frequency (default 1e12 s^-1).
* a conductivity-based sensitivity proxy.  For an intrinsic
  semiconductor sigma ~ exp(-E_g / (2 k_B T)), so the ratio of
  conductivities after and before adsorption is
      sigma_after / sigma_before = exp(-(E_g,after - E_g,before) / (2 k_B T))

These are screening-level estimates, not device predictions.  See
``docs/methodology.md`` for the assumptions and limitations.
"""

from __future__ import annotations

import csv
import math
from dataclasses import dataclass
from pathlib import Path

# Boltzmann constant in eV/K (CODATA 2018).
KB_EV_PER_K = 8.617333262e-5

DEFAULT_ATTEMPT_FREQUENCY = 1e12  # s^-1, typical order of magnitude


@dataclass(frozen=True)
class AdsorptionResult:
    """Derived sensor quantities for one adsorbed gas molecule."""

    gas: str
    adsorption_energy_ev: float
    band_gap_before_ev: float
    band_gap_after_ev: float
    charge_transfer_e: float | None
    temperature_k: float
    recovery_time_s: float
    conductivity_ratio: float
    regime: str

    @property
    def band_gap_change_ev(self) -> float:
        return self.band_gap_after_ev - self.band_gap_before_ev


def adsorption_energy(
    e_complex_ev: float, e_substrate_ev: float, e_gas_ev: float
) -> float:
    """Return E_ads in eV. Negative means exothermic adsorption."""
    return e_complex_ev - e_substrate_ev - e_gas_ev


def recovery_time(
    adsorption_energy_ev: float,
    temperature_k: float = 300.0,
    attempt_frequency: float = DEFAULT_ATTEMPT_FREQUENCY,
) -> float:
    """Estimate desorption recovery time in seconds.

    Uses tau = nu0^-1 * exp(|E_ads| / (k_B T)).  The result is extremely
    sensitive to E_ads, so treat it as an order-of-magnitude guide.
    """
    if temperature_k <= 0:
        raise ValueError("temperature_k must be positive")
    if attempt_frequency <= 0:
        raise ValueError("attempt_frequency must be positive")
    exponent = abs(adsorption_energy_ev) / (KB_EV_PER_K * temperature_k)
    # exp() overflows near 709; a recovery time that large is reported as
    # infinity rather than crashing the analysis of the other gases.
    if exponent > 700:
        return math.inf
    return math.exp(exponent) / attempt_frequency


def conductivity_ratio(
    band_gap_before_ev: float,
    band_gap_after_ev: float,
    temperature_k: float = 300.0,
) -> float:
    """Return sigma_after / sigma_before for an intrinsic semiconductor."""
    if temperature_k <= 0:
        raise ValueError("temperature_k must be positive")
    delta = band_gap_after_ev - band_gap_before_ev
    return math.exp(-delta / (2.0 * KB_EV_PER_K * temperature_k))


def classify_regime(adsorption_energy_ev: float) -> str:
    """Heuristic physisorption/chemisorption label from |E_ads|.

    Thresholds are a screening heuristic only.  A defensible assignment
    also needs the adsorption distance, charge transfer and projected
    density of states.
    """
    magnitude = abs(adsorption_energy_ev)
    if magnitude < 0.5:
        return "physisorption"
    if magnitude < 1.0:
        return "strong physisorption / weak chemisorption"
    return "chemisorption"


def analyse_row(row: dict, temperature_k: float = 300.0) -> AdsorptionResult:
    """Compute derived quantities from one input record.

    Required keys: ``gas``, ``e_complex_ev``, ``e_substrate_ev``,
    ``e_gas_ev``, ``band_gap_before_ev``, ``band_gap_after_ev``.
    ``charge_transfer_e`` is optional.
    """
    e_ads = adsorption_energy(
        float(row["e_complex_ev"]),
        float(row["e_substrate_ev"]),
        float(row["e_gas_ev"]),
    )
    gap_before = float(row["band_gap_before_ev"])
    gap_after = float(row["band_gap_after_ev"])
    raw_charge = row.get("charge_transfer_e")
    charge = None if raw_charge in (None, "") else float(raw_charge)
    return AdsorptionResult(
        gas=str(row["gas"]).strip(),
        adsorption_energy_ev=e_ads,
        band_gap_before_ev=gap_before,
        band_gap_after_ev=gap_after,
        charge_transfer_e=charge,
        temperature_k=temperature_k,
        recovery_time_s=recovery_time(e_ads, temperature_k),
        conductivity_ratio=conductivity_ratio(gap_before, gap_after, temperature_k),
        regime=classify_regime(e_ads),
    )


def load_results(csv_path: str | Path, temperature_k: float = 300.0) -> list[AdsorptionResult]:
    """Load a CSV of DFT total energies and analyse every row.

    Results are sorted by adsorption strength (most negative E_ads first),
    which is the order a sensor screening study usually discusses them in.
    """
    with open(csv_path, newline="", encoding="utf-8") as handle:
        # Lines starting with '#' are comments, used in the example file to
        # label the data as illustrative.
        rows = [line for line in handle if not line.lstrip().startswith("#")]
    reader = csv.DictReader(rows)
    results = [analyse_row(row, temperature_k) for row in reader if row.get("gas")]
    return sorted(results, key=lambda r: r.adsorption_energy_ev)


def format_duration(seconds: float) -> str:
    """Format a duration in seconds in a human-readable unit."""
    if math.isinf(seconds):
        return "effectively irreversible"
    if seconds < 1e-9:
        return f"{seconds * 1e12:.2f} ps"
    if seconds < 1e-6:
        return f"{seconds * 1e9:.2f} ns"
    if seconds < 1e-3:
        return f"{seconds * 1e6:.2f} us"
    if seconds < 1:
        return f"{seconds * 1e3:.2f} ms"
    if seconds < 60:
        return f"{seconds:.2f} s"
    if seconds < 3600:
        return f"{seconds / 60:.2f} min"
    if seconds < 86400:
        return f"{seconds / 3600:.2f} h"
    return f"{seconds / 86400:.2f} days"


def markdown_report(results: list[AdsorptionResult]) -> str:
    """Render results as a Markdown table for a report or README."""
    if not results:
        return "_No results._\n"
    temperature = results[0].temperature_k
    lines = [
        f"Sensor screening summary at T = {temperature:.0f} K",
        "",
        "| Gas | E_ads (eV) | Regime | E_g before (eV) | E_g after (eV) | "
        "dE_g (eV) | Charge transfer (e) | Recovery time | sigma ratio |",
        "|---|---:|---|---:|---:|---:|---:|---:|---:|",
    ]
    for r in results:
        charge = "n/a" if r.charge_transfer_e is None else f"{r.charge_transfer_e:+.3f}"
        lines.append(
            f"| {r.gas} | {r.adsorption_energy_ev:.3f} | {r.regime} | "
            f"{r.band_gap_before_ev:.3f} | {r.band_gap_after_ev:.3f} | "
            f"{r.band_gap_change_ev:+.3f} | {charge} | "
            f"{format_duration(r.recovery_time_s)} | {r.conductivity_ratio:.3f} |"
        )
    lines += [
        "",
        "Notes: E_ads < 0 is exothermic. Recovery time uses "
        "tau = nu0^-1 exp(|E_ads| / k_B T) with nu0 = 1e12 s^-1 and is an "
        "order-of-magnitude estimate. The sigma ratio assumes intrinsic "
        "semiconductor behaviour, sigma ~ exp(-E_g / 2 k_B T).",
        "",
    ]
    return "\n".join(lines)
