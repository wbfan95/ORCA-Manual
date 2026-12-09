(sec:modelchemistries.ac0nevs)=
```{index} AC0
```
# Linearized Adiabatic Connection (AC0) and NEVPT within Singles (NEVPTS)

The Linearized Adiabatic Connection (AC0) method developed by Pernal,{cite}`pernal2018acprl,pernal2018ac0cas` and the N-Electron Valence Perturbation Theory within Singles (NEVPTS) developed by Guo,{cite}`guo2025nevpts` are two multireference perturbation theories (MRPT) available in ORCA for computing dynamic correlation on top of a CASSCF or CASCI reference.

In conventional second-order MRPT, e.g. NEVPT2 and CASPT2, the wave functions incorporate double excitations. However, in both AC0 and NEVPTS, the wave function can be considered as constructed using single excitations from CAS-RPA or CAS-CIS. It is demonstrated that the equations governing the $S_{ijab}$, $S_{iab}$, and $S_{ija}$ subspaces in AC0 and NEVPTS are identical to those in FIC-NEVPT2.{cite}`guo2024ac0nev`

In conventional NEVPT2 and CASPT2 calculations, the construction of fourth-order reduced density matrices (RDMs) is required. In contrast, AC0 or NEVPTS necessitate only second-order or third-order RDMs, respectively. Consequently, the computational costs of these methods follow the order: FIC-NEVPT2 > NEVPTS > AC0. Correspondingly, the accuracy of these methods is generally expected to follow the same trend: FIC-NEVPT2 > NEVPTS > AC0.{cite}`guo2025nevpts`

The methods are requested in the `%casscf` block as follows:

```orca
%casscf
  ...

  # mandatory
  PTMethod  AC0     # AC0
            NEVPTS  # NEVPTS

  # optional
  TrafoStep RI      # optional RI approximation for CASSCF and AC0/NEVPTS
end
```

(sec:modelchemistries.ac0nevs.keywords)=
## Keywords

:::{tabularcolumns} \Y{0.24}\Y{0.24}\Y{0.52}
:::
(tab:modelchemistries.ac0nevs.keywords.casscf)=
:::{flat-table} `%casscf` keywords relevant to AC0 and NEVPTS calculations.
:header-rows: 1
:class: footnotesize

* - Keyword
  - Option
  - Description

* - `PTMethod`
  - `AC0`
  - Use the Linearized Adiabatic Connection method

* -
  - `NEVPTS`
  - Use N-Electron Valence Perturbation Theory within Singles

* - `TrafoStep`
  - `RI`
  - Use the RI approximation for CASSCF and AC0/NEVPTS

:::