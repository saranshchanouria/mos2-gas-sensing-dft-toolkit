# MoS2 Gas-Sensing DFT Toolkit

A small, dependency-free Python toolkit for analysing density functional
theory (DFT) gas-sensing calculations on MoS2 and related
two-dimensional materials.

It grew out of my MSc thesis work on DFT modelling of MoS2
nanostructures for gas sensing (SIESTA, PBE-GGA), where the same
post-processing steps — adsorption energies, band-gap changes,
recovery-time estimates and convergence checks — had to be repeated by
hand for every gas and adsorption site. This project automates that
analysis in tested, reusable code.

![Adsorption energy by gas](assets/adsorption_energy.svg)

> **About the example data:** the numbers in `examples/` are synthetic
> and clearly labelled as illustrative. They demonstrate the workflow
> and are of a plausible order of magnitude, but they are not results
> from a real calculation and must not be cited. Drop in your own
> converged DFT total energies to analyse a real system.

## What it does

- **Adsorption-energy analysis** — computes
  `E_ads = E(complex) - E(substrate) - E(gas)`, ranks gases by binding
  strength, and labels the physisorption/chemisorption regime.
- **Recovery-time estimates** — `tau = nu0^-1 exp(|E_ads| / k_B T)`,
  with temperature as an input, so sensor heating strategies can be
  compared quantitatively.
- **Sensitivity proxy** — conductivity ratio from the band-gap change,
  `sigma_after / sigma_before = exp(-dE_g / 2 k_B T)`.
- **SIESTA output parsing** — extracts final total energy, Fermi
  energy, band gap and SCF convergence status without guessing at
  missing values.
- **Convergence checker** — given energies vs. mesh cutoff (or
  k-points, basis size, ...), recommends the smallest parameter value
  converged within a tolerance in meV/atom, guarding against
  accidental crossings in non-monotonic series.
- **Reports and charts** — Markdown tables ready for a thesis or paper
  supplement, plus an SVG chart generated with the standard library
  only, so it runs on a bare HPC login node.

The physics, assumptions and limitations are documented in
[docs/methodology.md](docs/methodology.md).

## Quick start

No dependencies beyond Python 3.10+.

```bash
git clone https://github.com/saranshchanouria/mos2-gas-sensing-dft-toolkit.git
cd mos2-gas-sensing-dft-toolkit

# Analyse the example dataset at 300 K and write a chart
PYTHONPATH=src python3 -m mos2_toolkit analyze examples/sample_results.csv \
    --temperature 300 --chart assets/adsorption_energy.svg

# Parse a SIESTA output file
PYTHONPATH=src python3 -m mos2_toolkit parse-siesta examples/sample_siesta.out

# Judge a mesh-cutoff convergence series (27-atom 3x3 MoS2 supercell)
PYTHONPATH=src python3 -m mos2_toolkit convergence examples/convergence.csv \
    --atoms 27 --parameter-name "mesh cutoff (Ry)"

# Run the tests
python3 -m unittest discover -s tests -v
```

Or install it as a package:

```bash
pip install .
mos2-toolkit analyze examples/sample_results.csv
```

## Example output

Sensor screening summary at T = 300 K (illustrative data):

| Gas | E_ads (eV) | Regime | E_g before (eV) | E_g after (eV) | dE_g (eV) | Charge transfer (e) | Recovery time | sigma ratio |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| NO2 | -0.680 | strong physisorption / weak chemisorption | 1.680 | 1.580 | -0.100 | -0.118 | 265.15 ms | 6.918 |
| SO2 | -0.450 | physisorption | 1.680 | 1.620 | -0.060 | -0.067 | 36.28 us | 3.191 |
| NH3 | -0.320 | physisorption | 1.680 | 1.640 | -0.040 | +0.045 | 237.55 ns | 2.168 |
| H2O | -0.240 | physisorption | 1.680 | 1.665 | -0.015 | +0.021 | 10.76 ns | 1.337 |
| CO | -0.210 | physisorption | 1.680 | 1.660 | -0.020 | +0.018 | 3.37 ns | 1.472 |
| H2 | -0.080 | physisorption | 1.680 | 1.675 | -0.005 | +0.004 | 22.08 ps | 1.102 |

The pattern this kind of screening is designed to reveal: NO2 binds
most strongly and perturbs the band gap most (largest response, but
slowest recovery), while weakly bound species such as H2 recover
almost instantly but give little signal. Selectivity against humidity
(H2O) is part of the same comparison.

## Input format

`analyze` reads a CSV with one row per gas:

```csv
gas,e_complex_ev,e_substrate_ev,e_gas_ev,band_gap_before_ev,band_gap_after_ev,charge_transfer_e
NH3,-820.520,-523.400,-296.800,1.680,1.640,0.045
```

All total energies must come from the same computational setup
(functional, basis, mesh cutoff, k-points, supercell, vacuum).
`charge_transfer_e` is optional; positive means net electron transfer
from the gas to the substrate. Lines starting with `#` are comments.

## Project structure

```text
src/mos2_toolkit/
  core.py          adsorption energy, recovery time, sensitivity proxy
  siesta.py        SIESTA output parser
  convergence.py   convergence-series analysis
  plotting.py      dependency-free SVG chart
  cli.py           command-line interface
examples/          illustrative datasets (synthetic, labelled as such)
tests/             16 unit tests (standard-library unittest)
docs/              methodology, assumptions and limitations
```

## Roadmap

- [ ] Parse band-structure and density-of-states files; extract the
      gap and adsorbate-induced states automatically.
- [ ] Batch mode: walk a directory tree of SIESTA runs (one per gas /
      site / orientation) and build the screening table directly.
- [ ] Export an ML-ready dataset (features: gas properties, site,
      distance, charge transfer; target: E_ads) for surrogate-model
      screening of candidate 2D sensor materials.
- [ ] Compare pristine, defected and doped MoS2 within one report.

## Author

Saransh Chanouria — MSc Physics (2024), thesis on DFT modelling of
MoS2 nanostructures for gas sensing with SIESTA/PBE-GGA.
GitHub: [@saranshchanouria](https://github.com/saranshchanouria)

## License

MIT — see [LICENSE](LICENSE).
