```{index} Pressure Models, PV, GOSTSHYP, Hydrostatic Pressure
```

(sec:essentials.pressuremodels)=
# Pressure Models

ORCA provides two models to simulate hydrostatic pressure applied on a molecular cavity:

- **{ref}`pressure–volume work <sec:essentials.pressuremodels.pv>`** (pV) of the cavity, and
- **{ref}`GOSTSHYP <sec:essentials.pressuremodels.gostshyp>`**, which compresses the electron density with Gaussian potentials on the cavity surface.

Both are components of MOIST {cite}`wittmann2026moist` (Section {ref}`sec:essentials.solvationmodels.moist`).
Their energies are added to the gas phase energy $E_0$ of the molecule, together with those of any other MOIST component, such as a continuum solvation model:

$$
E_\mathrm{tot} = E_0 + E_{pV} + E_\mathrm{GOSTSHYP} \; (+\, E_\mathrm{solv}) .
$$ (eq:essentials.pressuremodels.energy)

High pressure changes molecular properties such as energies and geometries (e.g., [14]helicene in {numref}`fig:essentials.pressuremodels.helicene`), and thus also reactivity and spectra.

(fig:essentials.pressuremodels.helicene)=
:::{subfigure} ABC
:subcaptions: below
:gap: 8px

![1 GPa](../../images/moist/pressure/helicene_1GPa_molecule.svg)
![10 GPa](../../images/moist/pressure/helicene_10GPa_molecule.svg)
![25 GPa](../../images/moist/pressure/helicene_25GPa_molecule.svg)

[14]Helicene at pressures of 1, 10 and 25 GPa, computed with NATIVE-GFN2-xTB and the pV model.
:::

High pressure simulations can also be used to study reactions under pressure, for example a pressure-induced Diels–Alder reaction in {numref}`fig:essentials.pressuremodels.reaction`.
With the Isodensity-DROP cavity (see {ref}`sec:essentials.pressuremodels.cavity`), such simulations also give pressure-dependent molecular volumes.

(fig:essentials.pressuremodels.reaction)=
::::{subfigure} ABC
:subcaptions: below
:gap: 8px

:::{image} ../../images/moist/pressure/da_1.*
:alt: (a) p = 0.4 GPa, V = 42.5 Å³
:::
:::{image} ../../images/moist/pressure/da_2.*
:alt: (b) p = 25.6 GPa, V = 34.3 Å³
:::
:::{image} ../../images/moist/pressure/da_3.*
:alt: (c) p = 51.2 GPa, V = 28.3 Å³
:::

Pressure-induced Diels–Alder reaction simulated with GOSTSHYP and the Isodensity-DROP cavity.
The figure shows the geometries surrounded by the Isodensity-DROP cavity along the reaction path for three applied pressures $p$, with the associated cavity volumes $V$.
::::

(sec:essentials.pressuremodels.quickstart)=
## Quick Start

The pressure is given with the keyword, in GPa or in bar; a unit is required:

```orca
! wr2SCAN D4 def2-TZVP GOSTSHYP(10GPa) Opt  # gas phase under 10 GPa
! Native-GFN2-xTB PV(1000bar) Opt           # pressure-volume work at 0.1 GPa
! wr2SCAN D4 def2-TZVP IEFPCM(water) PV(1GPa) GOSTSHYP(1GPa) Opt
```

Each keyword alone describes a molecule under pressure in the gas phase; no continuum model is needed.
pV and GOSTSHYP can be combined with each other and with any MOIST continuum model, so that solvation and pressure are described on the same cavity (Section {ref}`sec:essentials.pressuremodels.combining`).
Both work with all MOIST cavities, although not all are recommended for GOSTSHYP (Section {ref}`sec:essentials.pressuremodels.cavity`).
Analytic gradients for geometry optimizations under pressure are available for all cavities; the MT reference surfaces are limited to single points.

In the `%moist` block, the pressure is given in GPa, either for both models at once with `Pressure` or for each model with `PV_Pressure` and `GOSTSHYP_Pressure`.
These values override those of the keyword line:

```orca
! wr2SCAN D4 def2-TZVP Opt
%moist
  Do_PV               true
  Do_GOSTSHYP         true
  Pressure            2.0  # GPa, for pV and GOSTSHYP
  # PV_Pressure       2.0  # GPa, pV only
  # GOSTSHYP_Pressure 2.0  # GPa, GOSTSHYP only
end
```

As for all MOIST calculations, the default SvdW-DROP cavity is used unless another one is requested (Section {ref}`sec:essentials.solvationmodels.moist.cavities`).
For pressure models, especially GOSTSHYP, the cavity is a crucial consideration, see {ref}`sec:essentials.pressuremodels.cavity`.

:::{admonition} pV or GOSTSHYP?
:class: tip

Choose pV if the main interest is the effect of pressure on the structure, e.g., geometries, conformer and reaction energies, or molecular volumes.
It is the simpler and faster model, adds almost no cost on a static cavity, and is therefore well suited for very large systems and semiempirical methods such as GFN2-xTB; on the Isodensity-DROP cavity, pV also compresses the electron density at only a small increase in computational cost.

Choose GOSTSHYP if the electronic structure itself is of interest, e.g., orbital energies, gaps or spectra under pressure, since it acts directly on the electron density.
It is more sensitive to the cavity and should be used with the SvdW-DROP or Isodensity-DROP cavity.
It can also be beneficial to combine both models (Section {ref}`sec:essentials.pressuremodels.combining`).
:::

(sec:essentials.pressuremodels.pv)=
## Pressure–Volume Work (pV)

```{raw} html
<div style="float: right; width: 280px; max-width: 100%; margin: 0 0 1rem 1.5rem;">
<video src="../../_static/drop_cavity_pv.mp4" style="width: 100%;" autoplay loop muted playsinline aria-label="pV pressure applied to an Isodensity-DROP cavity"></video>
```

(fig:essentials.pressuremodels.pv.animation)=
:::{figure} ../../images/moist/pressure/drop_cavity_pv.*
:width: 45%
:class: d-none

pV pressure applied to an Isodensity-DROP cavity.
:::

```{raw} html
</div>
```

The pV model {cite}`spooner2014compressed,zeller2025pressure` adds the work of the applied pressure $p$ on the cavity volume $V$,

$$
E_{pV} = p\,V ,
$$ (eq:essentials.pressuremodels.pv.energy)

which makes the total energy an enthalpy-like quantity.
From the surface of the cavity, the volume follows from the divergence theorem, $V = \tfrac13 \sum_i a_i\,(\mathbf{r}_i - \mathbf{c})\cdot\mathbf{n}_i$, with the areas $a_i$, positions $\mathbf{r}_i$ and normals $\mathbf{n}_i$ of the surface points, measured from the nuclear centroid $\mathbf{c}$.

On a cavity built from atomic radii (e.g., SvdW-DROP, iSwiG), the volume depends on the nuclear positions only.
pV then acts on the geometry and generally favors compact structures, but does *not* change the electronic structure at a fixed geometry.
Since it needs only the cavity surface and no integrals over the density, its cost is negligible compared to the SCF, which makes pV the method of choice for large systems and for cost-effective methods such as GFN2-xTB.
Using the Isodensity-DROP cavity, the volume depends on the electron density, and pV also compresses the density; the energy is fully variational and enters the Fock matrix.
This is a significant advantage and additionally allows for pressure-dependent molecular volumes.
Analytic gradients are available for all cavities; the MT reference surfaces are limited to single points.

```orca
! wr2SCAN D4 def2-TZVP PV(1GPa) ISODENSITY Opt
```

For a cavity from atomic radii, the cavity volume is printed with the cavity during the MOIST setup.
For the Isodensity-DROP cavity, the final volume is printed after SCF convergence:

```orca
-------------
MOIST SUMMARY
-------------

Isodensity cavity results (at converged density)::
  Grid points               ...     851
  Surface area              ...     413.8310 Bohr^2
  Volume                    ...     645.6424 Bohr^3

```

(sec:essentials.pressuremodels.gostshyp)=
## GOSTSHYP

```{raw} html
<div style="float: right; width: 280px; max-width: 100%; margin: 0 0 1rem 1.5rem;">
<video src="../../_static/drop_cavity_gostshyp.mp4" style="width: 100%;" autoplay loop muted playsinline aria-label="GOSTSHYP pressure applied to an Isodensity-DROP cavity"></video>
```

(fig:essentials.pressuremodels.gostshyp.animation)=
:::{figure} ../../images/moist/pressure/drop_cavity_gostshyp.*
:width: 45%
:class: d-none

GOSTSHYP pressure applied to an Isodensity-DROP cavity.
:::

```{raw} html
</div>
```

Gaussians On Surface Tesserae Simulate HYdrostatic Pressure (GOSTSHYP) {cite}`scheurer2021gostshyp,pausch2025gostshyp` is a more sophisticated pressure model and applies the pressure directly to the electron density.
Each surface point $i$ of the cavity, with position $\mathbf{c}_i$, area $a_i$ and outward normal $\mathbf{n}_i$, carries a normalized Gaussian potential

$$
G_i(\mathbf{r}) = \left(\frac{\omega_i}{\pi}\right)^{3/2} e^{-\omega_i |\mathbf{r} - \mathbf{c}_i|^2},
\quad
\omega_i = \frac{\pi \ln 2}{a_i} .
$$ (eq:essentials.pressuremodels.gostshyp.gaussian)

Its amplitude $p_i$ is chosen so that the force on the density along the normal equals the applied pressure $p$ on the area $a_i$.
With the normal-gradient trace $f_i = \int \rho\,\mathbf{n}_i\cdot\nabla G_i\,\mathrm d\mathbf{r}$, the amplitude is defined as

$$
p_i = \frac{p\,a_i}{f_i} .
$$ (eq:essentials.pressuremodels.gostshyp.amplitude)

The energy is then given by the amplitudes and the overlap $g_i = \int \rho\,G_i\,\mathrm d\mathbf{r}$ as

$$
E_\mathrm{GOSTSHYP} = \sum_i p_i\,g_i .
$$ (eq:essentials.pressuremodels.gostshyp.energy)

Since the amplitudes depend on the density, GOSTSHYP enters the Fock matrix and the analytic gradients through both moments ($g$ and $f$).
GOSTSHYP compresses the electron density and, through it, the geometry, and thus also captures the electronic effects of pressure, such as shifts of orbital energies, gaps and spectra.

```orca
! wr2SCAN D4 def2-TZVP GOSTSHYP(50GPa) Opt
```

On the Isodensity-DROP cavity, GOSTSHYP compresses the electron density and thus the cavity.
This directly yields pressure-dependent molecular volumes ({numref}`fig:essentials.pressuremodels.gostshyp.h2plus`).
For H$_2^+$, these volumes agree well with those of the spherical-box model at the same pressures {cite}`gorecki1988h2plus,wittmann2026isodensitydrop`, although they depend on the chosen isodensity value $\rho_\mathrm{iso}$.

```orca
! HF cc-pV5Z GOSTSHYP(100GPa) ISODENSITY Opt
```

```{raw} html
<div style="display: flex; gap: 16px; align-items: flex-start;">
  <div style="flex: 1 1 0; min-width: 0; text-align: center;">
    <video src="../../_static/h2plus_gostshyp.mp4" style="width: 100%;" autoplay loop muted playsinline aria-label="SCF at 100 GPa"></video>
    <p style="margin: 0.25rem 0 0;">(a) SCF at 100 GPa: the pressure compresses the electron density and thus the cavity; surface points colored by their contribution to the GOSTSHYP energy</p>
  </div>
  <div style="flex: 1 1 0; min-width: 0; text-align: center;">
    <img src="../../_static/upstream_images/h2plus_pressure.png" style="width: 100%;" alt="Energy and volume">
    <p style="margin: 0.25rem 0 0;">(b) Total energy and cavity volume against the applied pressure, with the geometry optimized at every pressure, for three isodensity values <span class="math notranslate nohighlight">\(\rho_\mathrm{iso}\)</span> (Isodensity-DROP, <span class="math notranslate nohighlight">\(\rho\)</span>-DROP) and three reference models</p>
  </div>
</div>
```

(fig:essentials.pressuremodels.gostshyp.h2plus)=
::::{subfigure} AB
:subcaptions: below
:gap: 16px
:class-grid: d-none

:::{image} ../../images/moist/pressure/h2plus_gostshyp.*
:alt: (a) SCF at 100 GPa: the pressure compresses the electron density and thus the cavity; surface points colored by their contribution to the GOSTSHYP energy
:width: 100%
:::
:::{image} ../../images/moist/pressure/h2plus_pressure.*
:alt: (b) Total energy and cavity volume against the applied pressure, with the geometry optimized at every pressure, for three isodensity values ρ_iso (Isodensity-DROP, ρ-DROP) and three reference models
:width: 100%
:::

H$_2^+$ under pressure with GOSTSHYP on the Isodensity-DROP cavity (HF/cc-pV5Z).
The reference models in (b) are GOSTSHYP on a van der Waals cavity {cite}`zeller2022gostshyp`, HCFF {cite}`stauch2019hcff` and the spherical-box model {cite}`gorecki1988h2plus`.
::::

The choice of cavity is crucial for GOSTSHYP (see {ref}`sec:essentials.pressuremodels.cavity`).
If a significant part of the electron density lies outside the cavity, or the cavity has crevices that cut into the molecule, negative pressure amplitudes ($p_i<0$) can occur.
Such points are kept, and ORCA prints a warning in every SCF iteration with their number:

```orca
------------------------------------------D-I-I-S------------------------------------------
Iteration    Energy (Eh)           Delta-E    RMSDP     MaxDP     DIISErr   Damp  Time(sec)
-------------------------------------------------------------------------------------------
[Warning] GOSTSHYP: 9 negative pressure amplitudes; 0 suppressed
    1    -20.9077781746763272     0.00e+00  1.16e-02  1.48e-01  5.25e-01  0.700   0.3
[Warning] GOSTSHYP: 8 negative pressure amplitudes; 0 suppressed
    2    -20.8715180740982582     3.63e-02  3.97e-03  5.19e-02  8.90e-02  0.700   0.3
```

Negative amplitudes destabilize the SCF and can lead to crashes or non-convergence.
A smooth cavity (SvdW-DROP, the default) reduces them, and the Isodensity-DROP cavity eliminates them by construction.
If they persist on static cavities, removing the surface points of small weight can help in some cases: these points carry narrow Gaussians and often sit in crevices, so raising the pruning level, e.g. `WLeb_Prune 4` in `%drop` (Section {ref}`sec:essentials.solvationmodels.moist.cavities.drop`), removes them smoothly.
On the iSwiG cavity, the switching cutoffs `Cut_A` and `Cut_F` in `%iswig` remove such points, at the price of a discontinuous potential energy surface (Section {ref}`sec:essentials.solvationmodels.moist.cavities.iswig`).

```orca
! wr2SCAN D4 def2-TZVP GOSTSHYP(50GPa) Opt

%moist
  %drop
    WLeb_Prune 4      # remove small-weight surface points (default: 2)
  end
end
```

:::{tip}
**If the SCF oscillates or does not converge with GOSTSHYP**, the following SCF settings can help:
`SlowConv` or `VerySlowConv` for stronger damping (Section {ref}`sec:essentials.scf.convergence`), and a lower `DirectResetFreq`, which performs a full Fock matrix build every $n$ iterations instead of incremental updates, with `1` in every iteration (Section {ref}`sec:essentials.integralhandling`).
Switching off SOSCF with `NoSOSCF` (Section {ref}`sec:essentials.scf.leanscf.diis.soscf`) can also help in many cases.
With these settings, the SCF can take more iterations, so the maximum number of SCF cycles may be raised as well:

```orca
! wr2SCAN D4 def2-TZVP GOSTSHYP(50GPa) VerySlowConv NoSOSCF

%scf
  DirectResetFreq 1
  MaxIter 250
end
```
:::

In the ORCA implementation, small traces are smoothly regularized and very narrow Gaussians are also removed smoothly.
The number of points with a negative amplitude and the number of points switched off because of a too narrow Gaussian are also given in the header of the `basename.gostshyp` file, which lists for every surface point its Gaussian, the density moments $g_i$ and $f_i$, the amplitude and its contributions to the energy and the volume (Section {ref}`sec:essentials.solvationmodels.moist.start.output`).

**Example: `basename.gostshyp` output of GOSTSHYP on the Isodensity-DROP cavity**; the file is shortened to the first surface point.

```orca
13         # Number of atoms
1223         # Number of surface points
13         # MOIST cavity (Isodensity-DROP)
26         # MOIST radii (GAUSS)
3         # Print level

    10.000000000     # GOSTSHYP pressure (GPa)
  3.398930921743e-04     # GOSTSHYP pressure (Eh/bohr**3)
0         # Points with a negative pressure amplitude
237         # Points switched off (Gaussian too narrow)

   641.291607848     # Volume
   413.634525477     # Area

    -0.062138257     # MOIST energy
     0.053529936     # GOSTSHYP energy
    -0.249832296     # One-electron operator energy

#------------------------------------------------------------
# CARTESIAN COORDINATES (A.U.) + RADII (A.U.) + ATOMIC NUMBER
#------------------------------------------------------------
    -3.484787272       3.888546158       0.305001798      3.855041294  6
    -0.914514065       2.709810584      -0.338884588      3.855041294  6
    -3.745437197       3.994503102       2.386270573      2.494438484  1
    -5.033871373       2.731296770      -0.511265406      2.494438484  1
    -3.625496280       5.824476095      -0.495127144      2.494438484  1
     1.202432739       4.323428833       0.708250458      3.855041294  6
     1.420790594       6.516493806       0.025870351      3.446860451  8
     2.876654505       3.367643149       2.373628305      3.446860451  8
    -0.781704113       0.115141013       0.637631392      3.514890592  7
    -1.005069742       0.093446957       2.602644215      2.494438484  1
     0.959168294      -0.695173553       0.166900612      2.494438484  1
    -0.713636177       2.649414937      -2.432039740      2.494438484  1
    -2.206746590      -0.981750521      -0.183379024      2.494438484  1

#------------------------------------------------------------
# SURFACE POINTS (A.U.)    GOSTSHYP: n outward unit normal; a unit Gaussian
#   G_i = (omega/pi)^1.5 exp(-omega |r - r_i|^2) per point, omega = pi ln2/area
#   (0: switched off); gt = <G_i> (density), ftilde = -2 omega n.<(r - r_i) G_i>
#   (normal density gradient), amplitude = dE/dgt, dE = amplitude*gt, dV = dE/p;
#   dE adds up to the GOSTSHYP share
#------------------------------------------------------------
               X                 Y                 Z              area            nx            ny            nz                 omega                    gt                ftilde             amplitude                    dE                    dV   atom
    -7.240898409       3.854924240       0.281592760       0.835924530  -0.923911664   0.313996079   0.218617700    2.605003217093e+00    1.606477365736e-03    3.965694022829e-03    7.164571238818e-02    1.150972153037e-04    3.386276978076e-01      0
```

(sec:essentials.pressuremodels.cavity)=
## Choice of Cavity for Pressure Models

Pressure models, especially GOSTSHYP, are generally more sensitive to the choice of cavity than regular continuum models.
This is due to the construction of GOSTSHYP and the occurrence of negative pressure amplitudes, but also because of the effect shown in {numref}`fig:essentials.pressuremodels.cavity.choice`.
On a union-of-spheres cavity such as iSwiG, the crevices cut into the molecule, so that the pressure pushes the electrons and atoms apart.
Such a cavity is therefore a worse physical foundation for pressure model calculations.

(fig:essentials.pressuremodels.cavity.choice)=
:::{subfigure} AB
:subcaptions: below
:gap: 8px

![(a) iSwiG van der Waals cavity](../../images/moist/pressure/drop_cavity_vdw_static.svg)
![(b) Isodensity-DROP cavity](../../images/moist/pressure/drop_cavity_isodensity_static.svg)

Applied pressure (arrows) of the pressure models on two cavities.
:::

:::{tip}
**Use the SvdW-DROP cavity (the default) or the Isodensity-DROP cavity with GOSTSHYP.**

```orca
! wr2SCAN D4 def2-TZVP GOSTSHYP(1GPa) Opt                 # SvdW-DROP
! wr2SCAN D4 def2-TZVP GOSTSHYP(1GPa) ISODENSITY Opt      # Isodensity-DROP
```

:::

- **iSwiG and other unions of spheres** are not recommended.
    The partially buried points between overlapping spheres have small areas, which give narrow Gaussians, and the crevices place surface points close to the density of neighboring atoms, where the trace $f_i$ becomes small or negative.
- **SvdW-DROP** gives a smooth, evenly discretized surface without crevices (Section {ref}`sec:essentials.solvationmodels.moist.cavities.drop`) and needs only atomic radii; because of this, it is significantly better than a vdW-type cavity, but can still suffer from negative pressure amplitudes.
  Its volume changes with the geometry only.
- **Isodensity-DROP** follows the electron density (Section {ref}`sec:essentials.solvationmodels.moist.cavities.isodensity.applications`).
    On an isodensity surface, the density decreases along the outward normal at every point, so the traces $f_i$ are positive and no negative amplitudes can occur.
    The cavity is compressed with the density ({numref}`fig:essentials.solvationmodels.moist.isodensity.applications`b).

(sec:essentials.pressuremodels.combining)=
## Combining pV, GOSTSHYP and Continuum Models

pV and GOSTSHYP describe different effects of the same pressure, and they can be used together:

- **pV** acts on the volume of the cavity, and so mainly on the geometry.
- **GOSTSHYP** acts on the electron density at the surface, and so on the electronic structure.

Both can also be combined with any continuum model of MOIST, such as CPCM, IEF-PCM or LPB, to describe a solute in a solvent under pressure.
All terms share one cavity, and their energies add (Section {ref}`sec:essentials.solvationmodels.moist`).
The MOIST output lists the energy of each component separately.

```orca
# solute in water at 10 GPa, on the Isodensity-DROP cavity
! wr2SCAN D4 def2-TZVP ISODENSITY SSVPE(water) PV(10GPa) GOSTSHYP(10GPa) Opt
```

The effect of pressure on the permittivity of the solvent is not included: the solvent descriptors are those at ambient pressure, and can be changed in the `%solvent` subblock of `%moist` (Section {ref}`sec:essentials.solvationmodels.moist.solvents`).

(sec:essentials.pressuremodels.keywords)=
## Keyword Summary

:::{flat-table} Simple input keywords and `%moist` settings of the pressure models.
:header-rows: 1
:class: footnotesize

* - Keyword
  - Description
* - `PV(p)`
  - Pressure–volume work at the pressure `p`, e.g. `PV(1GPa)` or `PV(1000bar)`
* - `GOSTSHYP(p)`
  - GOSTSHYP at the pressure `p`, e.g. `GOSTSHYP(1GPa)` or `GOSTSHYP(1000bar)`
* - `Do_PV`, `Do_GOSTSHYP` (`%moist`)
  - Switch pV or GOSTSHYP on or off (`true`, `false`)
* - `Pressure` (`%moist`)
  - Pressure in GPa for both models
* - `PV_Pressure`, `GOSTSHYP_Pressure` (`%moist`)
  - Pressure in GPa for one model
:::
