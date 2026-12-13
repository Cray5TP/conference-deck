---
title: "Measuring bandgap with Tauc plots: a tutorial"
short_title: Tauc plot tutorial
authors:
  - name: Alex Example
    aff: 1
  - name: Sam Sample
    aff: [1, 2]
affiliations:
  - Department of Physics, Example University
  - Institute for Demo Materials, Sample City
venue: Example Conference on Materials Characterization
date: 14 March 2027
theme: navy
---

# Background

## Why the bandgap matters
- Sets the colour a thin film absorbs and the wavelength an LED emits
- Decides which photons a solar cell or photodetector can use
- Readable from a plain UV-Vis spectrum, no special equipment
- But the number you get depends on **how** you extract it
> key: One spectrum can give several E~g~ values, so the method must be stated
Note: Open with the practical point. Everyone in the room has taken a UV-Vis spectrum.

## The Tauc relation
$$(\alpha h\nu)^{1/n} = A\,(h\nu - E_g)$$
- $\alpha$: absorption coefficient, $h\nu$: photon energy
- n = 1/2 for direct allowed, n = 2 for indirect allowed transitions
Note: Derived from parabolic bands near the edge. The derivation is in the backup slides.

## Which exponent, which plot?
| Transition | n | Plot on the y axis | Typical use |
|:--|:-:|:-:|:--|
| Direct allowed | 1/2 | (αhν)^2^ | GaN, ZnO, CdS |
| Indirect allowed | 2 | (αhν)^1/2^ | Si, Ge, TiO~2~ |
| Direct forbidden | 3/2 | (αhν)^2/3^ | rare, weak edges |
> key: Choose n from the band structure, not from the best-looking line
Note: If the band structure is unknown, say so and report both.

# Method

## From transmittance to absorption
![Absorption coefficient of a synthetic direct-gap film. The tail below the edge is exponential.](figures/fig1_alpha.png)
- Convert T and R to α with film thickness d
- A straight tail on a log axis is the Urbach tail
- The tail is **not** the bandgap
Note: Synthetic data throughout this deck. Real films also show interference fringes.

## Building the Tauc plot
![Tauc plot of the same synthetic film. Red points are the fitted window; the line meets the energy axis at the extracted gap.](figures/fig2_tauc.png)
Note: Plot (αhν)^2 against hν, fit the straight part, extrapolate to zero.

# Results

## The fit window changes the answer
![Extracted gap versus the lower edge of a 0.2 eV fit window, same data.](figures/fig3_window.png)
- Same spectrum, windows from 3.32 to 3.84 eV
- Results span 3.19 to 3.37 eV
- Windows that touch the tail or the noisy top drift most
> key: Report the window and the fit range with every E~g~
Note: This is simulated data with a known gap of 3.30 eV, so we can see the error.

## Pitfalls checklist
- Wrong n for the material
- Fitting the Urbach tail or the saturation region
- Ignoring scattering and thickness errors
- Reporting E~g~ without its fit window
- Comparing films measured in different geometries
> key: A bandgap value without its method is a guess with decimals
Note: End on the checklist; hand out the slide.

## References
1. J. Tauc, R. Grigorovici, A. Vancu, "Optical properties and electronic structure of amorphous germanium," Phys. Status Solidi 15, 627 (1966).
2. P. Makula, M. Pacia, W. Macyk, "How to correctly determine the band gap energy of modified semiconductor photocatalysts based on UV-Vis spectra," J. Phys. Chem. Lett. 9, 6814 (2018).
3. F. Urbach, "The long-wavelength edge of photographic sensitivity and of the electronic absorption of solids," Phys. Rev. 92, 1324 (1953).

---backup---

## Indirect gap, same recipe
![Indirect-gap example on synthetic data: (αhν)^1/2^ against photon energy.](figures/fig4_indirect.png)
- Plot (αhν)^1/2^ and fit the straight part
- Synthetic gap is 1.12 eV; this fit gives 1.09 eV
Note: Phonon-assisted absorption broadens the edge, so the fit is less forgiving.
