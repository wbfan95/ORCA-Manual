(sec:modelchemistries.rpa)=
```{index} Random Phase Approximation, RPA
```
# Resolution of the Identity-Random Phase Approximation (RI-RPA)

The random phase approximation (RPA) is a method for describing electron correlation within the Adiabatic-Connection Fluctuation-Dissipation (ACFD) framework {cite}`langreth1975excmetal,gunnarsson1976exc,langreth1977wavevector`. It expresses the correlation energy in terms of the frequency-dependent density response of the electronic system. The post-self-consistent-field (post-SCF) version of RPA, typically based on a Kohn-Sham DFT reference, is computationally more demanding than standard DFT but offers an attractive, non-empirical description of electron correlation. Its strengths include the description of long-range dispersion interactions and collective electronic response. The seminal work that established RPA in a quantum chemical context is due to Furche {cite}`Furche2001rpaexc,Furche2008rpaks` and is based on the foundational work of Langreth and Perdew {cite}`langreth1975excmetal`.

The resolution of the identity ([RI](sec:essentials.ri), or density fitting, DF) approximation reduces the scaling of RPA to $\mathcal{O}\left(N^{4}\right)$ by approximating the electron-repulsion integrals. In ORCA, the RI-RPA energy implementation closely follows the work of Görling and co-workers {cite}`TrushinJCP2021sigma`, whose contributions and assistance with the implementation are gratefully acknowledged. In addition, $\sigma$-functional corrections {cite}`TrushinJCP2021sigma` to the RPA correlation energy can substantially improve the accuracy while retaining the computational scaling of the underlying RI-RPA method. These corrections have demonstrated promising performance in chemical accuracy across different benchmarking datasets e.g. 1kcal/mol chemical accuracy in reaction and transition state energies {cite}`TrushinJCP2021sigma`.

ORCA provides relaxed densities and analytical nuclear gradients for regular RI-RPA and for RI-RPA with $\sigma$-functional corrections. The implementation of analytical gradients for regular RI-RPA follows the work of Burow and co-workers {cite}`burow2014analytical`, while the gradients for the $\sigma$-functional-corrected method follow the approach of Neiss and co-workers {cite}`NeissJCP2023sigmagrad`. In addition, RI-RPA and $\sigma$-functional-corrected RI-RPA energies and first-order molecular properties are available with solvent effects described using the conductor-like polarizable continuum model [(CPCM)](sec:essentials.solvationmodels.cpcm.detailed) and the solvation model based on density [(SMD)](sec:essentials.solvationmodels.smd.detailed).


(sec:modelchemistries.rpa.theory)=
## Theory
The regular RI-RPA correlation energy $\left(E_{RI-RPA}^{C}\right)$ is calculated using a set of reference orbitals and orbitals energies. In practice, PBE orbitals and energies are recommended but not limited to this reference. The calculation proceeds by a numerical integration over frequencies:

$$
E_{RI-RPA}^{C} \approx \frac{1}{2\pi}\sum_{g}^{}{w_{g}\sum_{K}^{}h_{K}}\left( \omega_{g} \right)
$$ (eqn:modelchemistries.rpa.rpac)

$$
h_{K}(\omega) = \log\left( 1 + \sigma_{K}(\omega) \right) - \sigma_{K}(\omega)
$$ (eqn:modelchemistries.rpa.hk)

where $\sigma_{K}$ are the eigenvalues of the RPA response matrix $Q(\omega)$ expressed in an auxiliary fitting basis (an auxiliary basis of the `/C` type).

$$
Q_{KL}(\omega) = 2\sum_{\eta}^{\{\alpha, \beta\}}\sum_{i}^{}\sum_{a}^{}X_{aK}^{i, \eta}\cdot\lambda_{ia} (\omega) \cdot X_{aL}^{i, \eta}
$$ (eqn:modelchemistries.rpa.xkl)

with

$$
X_{aK}^{i, \eta}\mathbf{=}\left( ia\eta|K \right)
$$ (eqn:modelchemistries.rpa.xaik)

and,

$$
\lambda_{ia\eta} = \frac{\left(\epsilon_{a\eta} - \epsilon_{i\eta}\right)}{\left( \epsilon_{a\eta} - \epsilon_{i\eta} \right)^{2} + \omega^{2}}
$$ (eqn:modelchemistries.rpa.lambda)

Here $\epsilon_{i},\epsilon_{a}$ are occupied and virtual orbital energies from the SCF calculation, $(ia \eta| K)$ is an orthonormalized three-index electron repulsion integral in the MO basis for $\eta$ spin.

The $\sigma$-functional corrections to energies are added using the reported {cite}`TrushinJCP2021sigma, fauser2021chemical, erhard2022scaled` optimized functional $H^{\sigma_f}$:

$$
E_{RI-RPA+\sigma}^{C} \approx \frac{1}{2\pi}\sum_{g}^{}{w_{g}\sum_{K}^{}h_{K}}\left( \omega_{g} \right) -  H^{\sigma_f}\left[\sigma_K\left( \omega_{g} \right)\right]
$$ (eqn:modelchemistries.rpa.rpacsigma)


The numerical integration is carried out using two schemes:

**A**. Gauss-Legendre quadrature using the weights and frequencies given by {cite}`TrushinJCP2021sigma`:

$$
w_{g} = w_{g0}\frac{5}{\left( 1 - \omega_{g0} \right)^{2}}
$$ (eqn:modelchemistries.rpa.weights)

$$
\omega_{g} = \frac{5}{2}\left( \frac{1 + \omega_{g0}}{1 - \omega_{g0}} \right)
$$ (eqn:modelchemistries.rpa.frequencies)

where $w_{g0}$ and $\omega_{g0}$ are the Gauss-Legendre weights and roots mapped on the interval -1 to 1, and,

**B**. Minimax grid {cite}`kaltak2014low,azizi2023minimax` which is a specialized grid optimized for the RI-RPA correlation energy type of integrand (Eq. {eq}`eqn:modelchemistries.rpa.lambda`) requiring only 10-20 grid points to get energy convergence.

The Gauss-Legendre grid needs a higher number of points to reach convergence. By default, the more efficient Minimax grid with 15 grid points is employed for regular RI-RPA calculation. For the RI-RPA+$\sigma$ calculations, a default of 50 Gauss-Legendre grid points are set since Minimax grids are not optimized for it.

(sec:modelchemistries.rpa.basicusage)=
## Basic Usage
(sec:modelchemistries.rpa.basicusage.regularrirpa)=
### Regular RI-RPA

The inclusion of RI-RPA correlation in ORCA calculation can be either invoked via the `!RPAC` simple input keyword (with a preceding reference DFT or HF calculation)

```orca
! PBE RPAC def2-SVP def2/J def2-SVP/C
# we need a /C basis for RI-RPA and the /J basis for PBE

%method
  RPACNPoints 50  # Number of numerical integration points
                  # (default=15 Minimax grid points for regular RI-RPA and 50 Gauss-Legendre points for RI-RPA-Sigma)
end
```

or, via the `%method` block

```orca
! PBE def2-SVP def2/J def2-SVP/C

%method
  DFTRPAC true # Regular RI-RPA
end
```
Since, the $\mathcal{O}(N^4)$ scaling RI-RPA is achieved by employing Resolution of the identity/density fitting approach, an auxillary basis `/C` is imperative in the ORCA input for an RI-RPA calculation.

(sec:modelchemistries.rpa.basicusage.rirpasigma)=
### RI-RPA with $\sigma$-functional Correction

To add $\sigma$-functional correction, `RPA_Sigma` has to be invoked in the `%method` block:

```orca
! PBE def2-SVP def2/J def2-SVP/C

%method
  DFTRPAC RPA_Sigma # Sigma functional correction to RI-RPA
end
```
The default optimized $\sigma$-functional parameter datasets {cite}`fauser2021chemical, erhard2022scaled` for the choice of Kohn-Sham DFT reference are `"PBE_S1"`, `"PBE0_S1"`, `"TPSS_W1"`, `"B3LYP_W1"` for PBE, PBE0, TPSS and B3LYP respectively. Use of non-default datasets can be specified in the method section with `Sigma_DataSet` keyword:

```orca
! PBE def2-SVP def2/J def2-SVP/C

%method
  DFTRPAC RPA_Sigma       # Sigma functional correction to RI-RPA
  Sigma_DataSet "PBE_S2"  # Choosing PBE_S2 optimized parameters instead of the default
end
```

(sec:modelchemistries.rpa.basicusage.rirpagradsolvent)=
### Analytical Gradient and Solvent Models

The analytical nuclear gradient can be calculated by the `!EnGrad` keyword as used in a typical ORCA calculation. Solvent effects through `CPCM` can be added using the keyword:

```orca
! PBE RPAC def2-SVP def2/J def2-SVP/C
! engrad
! CPCM(water) # Water as solvent, also same for SMD
```


:::{note}
-   The method requires an integral transformation with scaling $\mathcal{O}\left(N^4\right)$ and on the order of 50 diagonalizations (for `RPA_Sigma`) of the response matrix which is of the dimension of RI basis (`NAuxC`). This can become expensive for large molecules.
-   For regular RI-RPA, Minimax grid is employed with 15 (default) integration points upto a maximum `RPACNPoints` of 30, beyond that the Gauss-Legendre quadrature takes over.
:::

(sec:modelchemistries.rpa.keywords)=
## Keywords

:::{tabularcolumns} \Y{0.30}\Y{0.70}
:::
(tab:modelchemistries.rpa.keywords.simple)=
:::{flat-table} Simple input keywords for the RI-RPA method.
:header-rows: 1
:class: footnotesize

* - Keyword
  - Description

* - `RPAC`
  - Activate the random phase approximation correlation energy
:::

:::{tabularcolumns} \Y{0.30}\Y{0.22}\Y{0.48}
:::
(tab:modelchemistries.rpa.keywords.block)=
:::{flat-table} `%method` block input keywords for the RI-RPA method.
:header-rows: 1
:class: footnotesize

* - Keyword
  - Option
  - Description

* - `DFTRPAC`
  - `true`/`RPA_Default`
  - Activate regular RI-RPA correlation

* -
  - `RPA_Sigma`
  - Activate RI-RPA correlation with $\sigma$-functional correction

* - `RPACNPoints`
  - `15`
  - Number of numerical integration points for the RI-RPA frequency quadrature (default = `15` (Minimax) for regular RI-RPA, `50` (Gauss-Legendre) for RI-RPA+$\sigma$.)

* - `Density`
  - `0`/`1`/`2`
  - Density to be produced (default = `0` for energy calculations (SCF density), `1` for SCF + Unrelaxed and `2` for total RI-RPA densities)

* - `Sigma_DataSet`
  - `"PBE_S1"`
    `"PBE_S2"`
    `"PBE_W1"`
    `"PBE_P1"`
  - Choice of $\sigma$-functional parameter datasets (S1, S2, W1 and P1) for PBE (default = `"PBE_S1"`).

* -
  - `"PBE0_S1"`
    `"PBE0_S2"`
    `"PBE0_W1"`
    `"PBE0_W2"`
    `"PBE0_W3"`
  -  (S1, S2, W1, W2 and W3) for PBE0 (default = `"PBE0_S1"`).

* -
  - `"TPSS_W1"`
  -  (W1) for TPSS.

* -
  - `"B3LYP_W1"`
  -  (W1) for B3LYP.


:::