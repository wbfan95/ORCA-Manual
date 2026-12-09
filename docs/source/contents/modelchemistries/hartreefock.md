(sec:essentials.hartreefock)=
```{index} Hartree-Fock Theory (HF)
```
# Hartree-Fock Theory

The Hartree-Fock (HF) method {cite}`hartree1928hf, slater1929spectra, fock1930hf` is a basic *ab initio* quantum mechanical method that is used to approximate many-body electronic wavefunctions within mean-field theory. Many post-Hartree-Fock methods like Coupled-Cluster typically make use of HF reference wavefunctions.

(sec:essentials.hartreefock.basicusage)=
## Basic Usage

A basic Hartree-Fock calculation can be invoked via the simple input keyword `!HF`:

```orca
!HF
```

or via the `%method` block:

```orca
%method
  Method HF    # equivalent to Method HFGTO
end
```

By default, ORCA will make use of the `def2-SVP` [basis set](sec:essentials.basisset) if not specified otherwise. Hartree-Fock calculations can be accelerated drastically by using different [RI approximations](sec:essentials.ri).

:::{seealso}
ORCA provides several choices of wavefunction types like restricted (RHF), unrestricted (UHF), or restricted open-shell HF (ROHF). These options are documented in {numref}`sec:modelchemistries.hftype`. HF is also an integral part of [hybrid](sec:modelchemistries.dft.hybriddft) and [double-hybrid](sec:modelchemistries.dft.doublehybriddft) DFT.
:::

:::{tip}
Grimme and co-workers developed a low-cost method based on HF called [HF-3c](sec:modelchemistries.3cmethods.hf3c) that can be employed for very large systems. Some HF-based [semiempirical methods](sec:modelchemistries.semiempirical) like AM1 or PM3 are also available.
:::

(sec:essentials.hartreefock.keywords)=
## Keywords

:::{tabularcolumns} \Y{0.28}\Y{0.72}
:::
(tab:essentials.hartreefock.keywords.simple)=
:::{flat-table} Simple input keywords for Hartree-Fock calculations.
:header-rows: 1
:class: footnotesize

* - Keyword
  - Description

* - `HF`
  - Activates Hartree-Fock theory
:::

:::{tabularcolumns} \Y{0.26}\Y{0.22}\Y{0.52}
:::
(tab:essentials.hartreefock.keywords.block)=
:::{flat-table} `%method` block input keywords relevant for Hartree-Fock calculations.
:header-rows: 1
:class: footnotesize

* - Keyword
  - Option
  - Description

* - `Method`
  - `HF`
  - Activates Hartree-Fock theory

* -
  - `HFGTO`
  - Equivalent to `Method HF`

:::