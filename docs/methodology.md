# Methodology and limitations

This toolkit turns converged DFT total energies into the screening
quantities commonly reported for two-dimensional gas-sensor materials.
It does not run DFT itself; energies come from a code such as SIESTA
(with, for example, the PBE functional within the GGA, as used in the
author's MSc thesis on MoS2 nanostructures for gas sensing).

## Adsorption energy

    E_ads = E(complex) - E(substrate) - E(gas)

All three energies must come from the same computational setup:
functional, basis set, mesh cutoff, k-point sampling, supercell and
vacuum spacing. Mixing settings between terms is the most common source
of meaningless adsorption energies. A negative E_ads means adsorption
is exothermic.

## Recovery time

    tau = (1 / nu0) * exp(|E_ads| / (k_B T))

with attempt frequency nu0 = 1e12 s^-1 by default. Because E_ads sits
in an exponent, an error of 0.1 eV changes tau by roughly a factor of
50 at 300 K. Report tau as an order of magnitude, and note the
temperature: heating a sensor is the standard way to recover from
strongly bound species such as NO2.

## Conductivity-ratio sensitivity proxy

For an intrinsic semiconductor, sigma ~ exp(-E_g / (2 k_B T)), giving

    sigma_after / sigma_before = exp(-(E_g,after - E_g,before) / (2 k_B T))

This ignores contact resistance, doping, mobility changes, defect
states and the well-known band-gap underestimation of semi-local
functionals such as PBE. It is useful for ranking gases within one
study, not for predicting a device's measured response.

## Physisorption vs. chemisorption labels

The labels in the report use |E_ads| thresholds (0.5 eV and 1.0 eV) as
a screening heuristic. A defensible assignment also examines the
adsorption distance relative to covalent radii, charge transfer
(e.g. Bader or Mulliken analysis, with the sign convention stated),
and whether adsorbate states hybridise with the substrate in the
projected density of states.

## Convergence

Energies should be converged with respect to mesh cutoff, k-point
sampling, basis set and vacuum spacing before any of the above numbers
are trusted. The `convergence` command recommends the smallest tested
parameter value that is within a chosen tolerance (default
1 meV/atom) of the largest value tested, with every larger value also
within tolerance. It cannot detect convergence failures beyond the
largest value tested; extend the series if the recommendation lands on
the final point.

## What a complete study adds

- Geometry optimisation of several adsorption sites and orientations,
  reporting the most stable configuration.
- Dispersion corrections (e.g. van der Waals functionals), which
  matter greatly for weakly bound gases on MoS2.
- Charge-transfer and density-of-states analysis.
- Selectivity discussion: relative E_ads and response across gases,
  including humidity (H2O) as an interferent.
- Where feasible, comparison with experiment or higher-level theory.
