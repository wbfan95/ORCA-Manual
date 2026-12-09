```{index} Basis Sets
```

(sec:essentials.basisset)=
# Basis Sets

ORCA provides a large number of natively implemented [orbital](sec:essentials.basisset.builtin) and [auxiliary basis sets](sec:essentials.basisset.aux) alongside various [effective core potentials (ECPs)](sec:essentials.basisset.ecps) that can be combined with them. Among the all-electron orbital basis options are the [generally and partially generally contracted families](sec:essentials.basisset.builtin.garc), which provide systematic basis sets for non-relativistic and scalar-relativistic calculations. For use with [scalar-relativistic methods like ZORA, DKH, or X2C](sec:essentials.relativistic), specialized [relativistic basis sets](sec:essentials.basisset.builtin.rel) are available as well. Furthermore, other basis sets can be [read from external files](sec:essentials.basisset.file). Most built-in basis sets and ECPs were obtained from the Basis Set Exchange{cite}`bse2019` or its predecessor, the EMSL library, and the input format in ORCA is closely related to the "GAMESS-US" format.

(sec:essentials.basisset.basicusage)=
## Basic Usage

The easiest way to use orbital and auxiliary basis sets in ORCA is via the simple input keywords. All available orbital basis set keywords can be found in {numref}`sec:essentials.basisset.builtin` and all auxiliary basis set options in {numref}`sec:essentials.basisset.aux`. For example, the Karlsruhe def2-TZVP basis set can be invoked via the `def2-TZVP` keyword.

```orca
! def2-TZVP
```

:::{note}
Some basis sets like the [Karlsruhe def2](sec:essentials.basisset.builtin.def2) employ [ECPs](sec:essentials.basisset.ecps) by default for heavy elements, in this case the `def2-ECP`. The explicit control of the ECPs is described in {numref}`sec:essentials.basisset.ecps`.
:::

[Auxiliary basis sets](sec:essentials.basisset.aux) needed for [resolution-of-the-identity (RI)](sec:essentials.ri) can be defined in the same way. In this example, Weigend's universal `def2/J` auxiliary basis is used.

```orca
! def2-TZVP def2/J
```

:::{note}
Note that for many calculations, RI is activated by default (e.g. [RIJCOSX](sec:essentials.ri.rijcosx) for [hybrid DFT](sec:modelchemistries.dft.hybriddft)). Accordingly, the `def2/J` auxiliary basis is automatically invoked by default as well if not otherwise specified. In scalar relativistic calculations, the default is `SARC/J` instead.
:::

(par:essentials.basisset.basicusage.aux)=
Note that there are three separate slots for auxiliary basis sets for RI:
- `AuxJ` is the Coulomb-fitting basis for the [RI-J](sec:essentials.ri.rij), [RIJDX/RIJONX](sec:essentials.ri.rijonx), and [RIJCOSX](sec:essentials.ri.rijcosx) approximations.
- `AuxJK` is the Coulomb- and exchange-fitting basis used for [RI-JK](sec:essentials.ri.rijk).
- `AuxC` is used for RI-based integral generation steps in post-SCF dynamical electron correlation methods, such as [RI-MP2](sec:modelchemistries.mp2.ri), [RIJK-MP2](sec:modelchemistries.mp2), [DLPNO-MP2](sec:modelchemistries.mp2.dlpno), and [DLPNO-CC](sec:modelchemistries.mdci.localcorrelation). In RIJK-MP2, `AuxC` and `AuxJK` are checked for identity; using the same suitable fitting basis can allow RI intermediates to be reused in analytical gradients. The fitting basis must nevertheless be adequate for the correlation calculation.

Finally, [F12 methods](sec:modelchemistries.mdci.expcorrelation) require a complementary auxiliary basis set (`CABS`), in addition to the [specialized orbital basis](sec:essentials.basisset.builtin.f12) (and possibly `AuxC`), for example:

```orca
! F12-RI-MP2 cc-pVDZ-F12 cc-pVDZ-F12-CABS cc-pVTZ-F12-MP2Fit
```

Specifying an auxiliary basis with the simple input keyword, assigns it to the corresponding slot. However, each basis slot, as well as the ECP, can be assigned explicitly in the `%basis` block. For example, a "/JK" basis may be assigned to `AuxJ` in this way.

```orca
%basis
  Basis "def2-TZVP"         # The orbital expansion basis set
  ECP   "def2-ECP"          # Effective core potential
  AuxJ  "def2/J"            # RI-J auxiliary basis set
  AuxJK "def2/JK"           # RI-JK auxiliary basis set
  AuxC  "def2-TZVP/C"       # Auxiliary basis set for correlated
                            # calculations, e.g. RI-MP2
  CABS  "cc-pVDZ-F12-OptRI" # complementary auxiliary basis set
                            # for F12 calculations
end
```

(par:essentials.basisset.basicusage.decontract)=
If required, all basis sets can be decontracted via simple input (e.g. `! DECONTRACT`) or the `%basis` block with the respective keywords below. Note that if your basis set arises from general contraction, it will contain duplicate primitives in several contractions. These will be removed such that only unique primitives remain and there is no problem with redundancy.

```orca
%basis
  DecontractBas   false  # if chosen "true" the program will
                         # decontract the orbital basis set
  DecontractAuxJ  false  # if "true" - decontract the AuxJ basis set
  DecontractAuxJK false  # if "true" - decontract the AuxJK basis set
  DecontractAuxC  false  # if "true" - decontract the AuxC basis set
  DecontractCABS  true   # if "false" - do not decontract the CABS
  Decontract      false  # if "true" - decontract all basis sets
end
```

:::{tip}
- Generally, basis sets can be [assigned to specific elements](sec:essentials.basisset.element), to individual [atoms](sec:essentials.basisset.atom), or even to [structural fragments](sec:essentials.basisset.fragments).
- Any built-in basis can be exported via the [`orca_exportbasis` utility](sec:utilities.exportbasis).
- References for the built-in basis sets are usually printed at the start of the ORCA output, as well as by `orca_exportbasis`.
:::

:::{warning}
ORCA uses pure d and f functions (5D and 7F instead of Cartesian 6D and 10F) for all basis sets. This needs to be taken into account when results are compared with other programs, especially for Pople-style basis sets that were optimized with Cartesian (6D) functions.
:::

(sec:essentials.basisset.builtin)=
## Orbital Basis Sets

In the following, we will give an outline of natively implemented basis sets from various families, like the [Karlsruhe def2](sec:essentials.basisset.builtin.def2), [correlation consistent](sec:essentials.basisset.builtin.cc), and [generally and partially generally contracted all-electron](sec:essentials.basisset.builtin.garc) basis sets, and list which elements are covered by each. If an [ECP](sec:essentials.basisset.ecps) is necessary for heavy elements, it is documented in the respective table entries and invoked by default if the basis is selected in the simple input or via the `basis` keyword in the `%basis` block.


```{index} Pople Basis Sets
```
(sec:essentials.basisset.builtin.pople)=
### Pople Basis Sets

Various basis sets of the Pople basis set family are available in ORCA. A list of all available Pople-style basis sets is given in {numref}`tab:essentials.basisset.builtin.pople`.

:::{admonition} Naming Convention of Pople Basis Sets
:class: note
* \* or (d) adds one set of first polarization functions on all atoms except H
* \*\* or (d,p) adds one set of first polarization functions on all atoms
* Further combinations: (2d), (2df), (2d,p), (2d,2p), (2df,2p), (2df,2pd)
* $+$ before "G" includes diffuse functions on all atoms except H (e.g. 6-31$+$G)
* $++$ before "G" includes diffuse functions on all atoms. Works only when H polarization is already included, e.g. 6-31$++$G(d,p)
:::


:::{tabularcolumns} \Y{0.3}\Y{0.1}\Y{0.1}\Y{0.5}
:::
(tab:essentials.basisset.builtin.pople)=
:::{flat-table} Available Pople-style basis sets.
:header-rows: 1
:class: footnotesize

* - Basis Set
  - Elem.
  - ECP
  - Comment
* - `STO-3G`
  - H--Xe
  - \--
  - Minimal basis set
* - `3-21G`
  - H--Cs
  - \--
  -
* - `3-21GSP`
  - H--Ar
  - \--
  -
* - `4-22GSP`
  - H--Ar
  - \--
  -
* - `6-31G`
  - H--Zn
  - \--
  -
* - `6-31G*`
  - H--Kr
  - \--
  -
* - `m6-31G`
  - Sc--Cu
  - \--
  - Modified 6-31G for 3d transition metals (Sc--Cu)
* - `m6-31G*`
  - Sc--Cu
  - \--
  -
* - `6-31G**`
  - H--Zn
  - \--
  -
* - `6-31G(d)`
  - H--Zn
  - \--
  -
* - `6-31G(d,p)`
  - H--Zn
  - \--
  -
* - `6-31G(2d)`
  - H--Zn
  - \--
  -
* - `6-31G(2d,p)`
  - H--Zn
  - \--
  -
* - `6-31G(2d,2p)`
  - H--Zn
  - \--
  -
* - `6-31G(2df)`
  - H--Zn
  - \--
  -
* - `6-31G(2df,2p)`
  - H--Zn
  - \--
  -
* - `6-31G(2df,2pd)`
  - H--Zn
  - \--
  -
* - `6-31+G*`
  - H--Kr
  - \--
  -
* - `6-31+G**`
  - H--Zn
  - \--
  -
* - `6-31+G(d)`
  - H--Zn
  - \--
  -
* - `6-31+G(d,p)`
  - H--Zn
  - \--
  -
* - `6-31+G(2d)`
  - H--Zn
  - \--
  -
* - `6-31+G(2d,p)`
  - H--Zn
  - \--
  -
* - `6-31+G(2d,2p)`
  - H--Zn
  - \--
  -
* - `6-31+G(2df)`
  - H--Zn
  - \--
  -
* - `6-31+G(2df,2p)`
  - H--Zn
  - \--
  -
* - `6-31+G(2df,2pd)`
  - H--Zn
  - \--
  -
* - `6-31++G**`
  - H--Zn
  - \--
  -
* - `6-31++G(d,p)`
  - H--Zn
  - \--
  -
* - `6-31++G(2d,p)`
  - H--Zn
  - \--
  -
* - `6-31++G(2d,2p)`
  - H--Zn
  - \--
  -
* - `6-31++G(2df,2p)`
  - H--Zn
  - \--
  -
* - `6-31++G(2df,2pd)`
  - H--Zn
  - \--
  -
* - `6-311G`
  - H--Br
  - \--
  -
* - `6-311G*`
  - H--Br
  - \--
  -
* - `6-311G**`
  - H--Br
  - \--
  -
* - `6-311G(d)`
  - H--Br
  - \--
  -
* - `6-311G(d,p)`
  - H--Br
  - \--
  -
* - `6-311G(2d)`
  - H--Br
  - \--
  -
* - `6-311G(2d,p)`
  - H--Br
  - \--
  -
* - `6-311G(2d,2p)`
  - H--Br
  - \--
  -
* - `6-311G(2df)`
  - H--Br
  - \--
  -
* - `6-311G(2df,2p)`
  - H--Br
  - \--
  -
* - `6-311G(2df,2pd)`
  - H--Br
  - \--
  -
* - `6-311G(3df)`
  - H--Br
  - \--
  -
* - `6-311G(3df,3pd)`
  - H--Br
  - \--
  -
* - `6-311+G*`
  - H--Br
  - \--
  -
* - `6-311+G**`
  - H--Br
  - \--
  -
* - `6-311+G(d)`
  - H--Br
  - \--
  -
* - `6-311+G(d,p)`
  - H--Br
  - \--
  -
* - `6-311+G(2d)`
  - H--Br
  - \--
  -
* - `6-311+G(2d,p)`
  - H--Br
  - \--
  -
* - `6-311+G(2d,2p)`
  - H--Br
  - \--
  -
* - `6-311+G(2df)`
  - H--Br
  - \--
  -
* - `6-311+G(2df,2p)`
  - H--Br
  - \--
  -
* - `6-311+G(2df,2pd)`
  - H--Br
  - \--
  -
* - `6-311+G(3df)`
  - H--Br
  - \--
  -
* - `6-311+G(3df,2p)`
  - H--Br
  - \--
  -
* - `6-311+G(3df,3pd)`
  - H--Br
  - \--
  -
* - `6-311++G**`
  - H--Br
  - \--
  -
* - `6-311++G(d,p)`
  - H--Br
  - \--
  -
* - `6-311++G(2d,p)`
  - H--Br
  - \--
  -
* - `6-311++G(2d,2p)`
  - H--Br
  - \--
  -
* - `6-311++G(2df,2p)`
  - H--Br
  - \--
  -
* - `6-311++G(2df,2pd)`
  - H--Br
  - \--
  -
* - `6-311++G(3df,3pd)`
  - H--Br
  - \--
  -
:::


```{index} Ahlrichs Basis Sets
```
(sec:essentials.basisset.builtin.ahlrichs)=
### Ahlrichs Basis Sets

The older Ahlrichs basis sets implemented in ORCA cover all-electron basis sets and the basis sets automatically employing the def-ECP for all elements beyond Rb. A list of available Ahlrichs basis sets is given in {numref}`tab:essentials.basisset.builtin.ahlrichs`. Relativistically recontracted variants are shown in {numref}`sec:essentials.basisset.builtin.rel.ahlrichs`.

:::{note}
Past versions of ORCA (ORCA <4.0) used to load all-electron basis sets also for elements Rb-I with the below keywords for double- and triple-$\zeta$ basis sets. The Rb-I basis sets  originated from non-relativistic all-electron basis sets of the Turbomole library (such as "TZVPAlls"). **This automatic substitution is now deprecated**. However, we offer temporarily the ability to reproduce that behavior by adding the prefix "old-" to the below keywords, e.g. `old-TZVP`.
:::

:::{tabularcolumns} \Y{0.2}\Y{0.1}\Y{0.2}\Y{0.5}
:::
(tab:essentials.basisset.builtin.ahlrichs)=
:::{flat-table} Available all-electron Ahrlichs basis sets.
:header-rows: 1
:class:  footnotesize

* - Basis Set
  - Elem.
  - ECP
  - Comment

* - `SV`
  - H--Kr
  - \--
  - Valence double-zeta basis set.
* - `SV(P)`
  - H--Kr
  - \--
  - Valence double-zeta with polarization only on heavy elements.
* - `SVP`
  - H--Kr
  - \--
  - Polarized valence double-zeta basis set.
* - `TZV`
  - H--Kr
  - \--
  - Valence triple-zeta basis set.
* - `TZV(P)`
  - H--Kr
  - \--
  - Valence triple-zeta with polarization on heavy elements.
* - `TZVP`
  - H--Kr
  - \--
  - Polarized valence triple-zeta basis set.
* - `TZVPP`
  - H--Kr
  - \--
  - Doubly polarized triple-zeta basis set.
* - `QZVP`
  - H--Kr
  - \--
  - Polarized valence quadruple-zeta basis set.
* - `QZVPP`
  - H--Kr
  - \--
  - Doubly polarized quadruple-zeta basis set.
* - `def-SV(P)`
  - H--Lr
  - `def-ECP` (Rb--Lr)
  - Valence double-zeta with polarization only on heavy elements.
* - `def-SVP`
  - H--Lr
  - `def-ECP` (Rb--Lr)
  - Polarized valence double-zeta basis set.
* - `def-TZVP`
  - H--Lr
  - `def-ECP` (Rb--Lr)
  - Valence triple-zeta basis set with polarization functions.
* - `def-TZVPP`
  - H--Lr
  - `def-ECP` (Rb--Lr)
  - Doubly polarized triple-zeta basis set.
* - *Minimally augmented* (scheme by Truhlar et al.{cite}`Zheng:2010iz`)
* - `ma-def-TZVP`
  - Fr--Lr
  - `def-ECP` (Fr--Lr)
  - Minimally augmented def-TZVP basis set.
* - *Legacy definitions (not recommended!)*
* - `old-SV`
  - H--I
  - \--
  -
* - `old-SV(P)`
  - H--I
  - \--
  -
* - `old-SVP`
  - H--I
  - \--
  -
* - `old-TZV`
  - H--I
  - \--
  -
* - `old-TZV(P)`
  - H--I
  - \--
  -
* - `old-TZVP`
  - H--I
  - \--
  -
* - `old-TZVPP`
  - H--I
  - \--
  -
:::


```{index} def2 Basis Sets
```
(sec:essentials.basisset.builtin.def2)=
### Karlsruhe def2 Basis Sets

The valence polarized basis sets of the Karlsruhe def2 family are all-electron for elements **H-Kr**, and automatically load Stuttgart-Dresden [effective core potentials](sec:essentials.basisset.ecps) for elements **Rb-Rn**. A list of available Karlsruhe def2 basis sets is given in {numref}`tab:essentials.basisset.builtin.def2`. Relativistically recontracted variants are discussed in {numref}`sec:essentials.basisset.builtin.rel.def2`.

:::{tabularcolumns} \Y{0.2}\Y{0.1}\Y{0.2}\Y{0.5}
:::
(tab:essentials.basisset.builtin.def2)=
:::{flat-table} Available Karlsruhe def2 basis sets.
:header-rows: 1
:class: footnotesize

* - Basis Set
  - Elem.
  - ECP
  - Comment

* - `def2-SVP`
  - H--Rn
  - `def2-ECP` (Rb--Rn)
  - Polarized valence double-$\zeta$.
* - `def2-SV(P)`
  - H--Rn
  - `def2-ECP` (Rb--Rn)
  - `def2-SVP` with slightly reduced polarization.
* - `def2-TZVP`
  - H--Rn
  - `def2-ECP` (Rb--Rn)
  - Polarized valence triple-$\zeta$. Quite similar to the older def-TZVPP for main group elements and TZVP for H.
* - `def2-TZVP(-f)`
  - H--Rn
  - `def2-ECP` (Rb--Rn)
  - `def2-TZVP` with f polarization removed from main group elements.
* - `def2-TZVPP`
  - H--Rn
  - `def2-ECP` (Rb--Rn)
  - Doubly polarized valence triple-$\zeta$.
* - `def2-QZVP`
  - H--Rn
  - `def2-ECP` (Rb--Rn)
  - Polarized valence quadruple-$\zeta$.
* - `def2-QZVPP`
  - H--Rn
  - `def2-ECP` (Rb--Rn)
  - Doubly polarized valence quadruple-$\zeta$.
* - *Diffuse* (Rappoport et al.{cite}`Rappoport:2010kr,Rappoport:2021ln`)
* - `def2-SVPD`
  - H--Rn
  - `def2-ECP` (Rb--Rn)
  - Diffuse def2-SVP basis set for property calculations
* - `def2-TZVPD`
  - H--Rn
  - `def2-ECP` (Rb--Rn)
  - Diffuse def2-TZVP basis set for property calculations
* - `def2-TZVPPD`
  - H--Rn
  - `def2-ECP` (Rb--Rn)
  - Diffuse def2-TZVPP basis set for property calculations
* - `def2-QZVPD`
  - H--Rn
  - `def2-ECP` (Rb--Rn)
  - Diffuse def2-QZVP basis set for property calculations
* - `def2-QZVPPD`
  - H--Rn
  - `def2-ECP` (Rb--Rn)
  - Diffuse def2-QZVPP basis set for property calculations
* - *Minimally augmented* (scheme by Truhlar et al.{cite}`Zheng:2010iz`)
* - `ma-def2-SVP`
  - H--Rn
  - `def2-ECP` (Rb--Rn)
  - Minimally augmented def2-SVP basis set.
* - `ma-def2-SV(P)`
  - H--Rn
  - `def2-ECP` (Rb--Rn)
  - Minimally augmented def2-SV(P) basis set.
* - `ma-def2-mSVP`
  - H--Rn
  - `def2-ECP` (Rb--Rn)
  - Minimally augmented def2-mSVP basis set.
* - `ma-def2-TZVP`
  - H--Rn
  - `def2-ECP` (Rb--Rn)
  - Minimally augmented def2-TZVP basis set.
* - `ma-def2-TZVP(-f)`
  - H--Rn
  - `def2-ECP` (Rb--Rn)
  - Minimally augmented def2-TZVP(-f) basis set.
* - `ma-def2-TZVPP`
  - H--Rn
  - `def2-ECP` (Rb--Rn)
  - Minimally augmented def2-TZVPP basis set.
* - `ma-def2-QZVPP`
  - H--Rn
  - `def2-ECP` (Rb--Rn)
  - Minimally augmented def2-QZVPP basis set.
:::


```{index} dhf Basis Sets
```
(sec:essentials.basisset.builtin.dhf)=
### Karlsruhe dhf Basis Sets

These basis sets are derived from the def2-XVP ones with small modifications for 5s, 6s, 4d, and 5d elements and iodine.{cite}`Weigend2010-dhf-XVP` They are optimized for the revised Dirac-Fock ECPs (`dhf-ECP`) as opposed to the Wood--Boring ones (`def2-ECP`). For elements H--Kr these basis sets are equivalent to the respective [def2-XVP](sec:essentials.basisset.builtin.def2) basis set. Versions for two-component methods are also available, e.g. `dhf-TZVP-2c`, **however, such methods are currently not implemented in ORCA**. A list of available Karlsruhe dhf basis sets is given in {numref}`tab:essentials.basisset.builtin.dhf`.


:::{tabularcolumns} \Y{0.2}\Y{0.1}\Y{0.2}\Y{0.5}
:::
(tab:essentials.basisset.builtin.dhf)=
:::{flat-table} Available dhf basis sets.
:header-rows: 1
:class: footnotesize

* - Basis Set
  - Elem.
  - ECP
  - Comment

* - `dhf-SV(P)`
  - H--Rn
  - `dhf-ECP` (Rb--Rn)
  - based on def2-SV(P)
* - `dhf-SVP`
  - H--Rn
  - `dhf-ECP` (Rb--Rn)
  - based on def2-SVP
* - `dhf-TZVP`
  - H--Rn
  - `dhf-ECP` (Rb--Rn)
  - based on def2-TZVP
* - `dhf-TZVPP`
  - H--Rn
  - `dhf-ECP` (Rb--Rn)
  - based on def2-TZVPP
* - `dhf-QZVP`
  - H--Rn
  - `dhf-ECP` (Rb--Rn)
  - based on def2-QZVP
* - `dhf-QZVPP`
  - H--Rn
  - `dhf-ECP` (Rb--Rn)
  - based on def2-QZVPP
* - *Two-component variants:*
* - `dhf-SVP-2c`
  - H--Rn
  - `dhf-ECP-2c` (Rb--Rn)
  - based on def2-SVP
* - `dhf-TZVP-2c`
  - H--Rn
  - `dhf-ECP-2c` (Rb--Rn)
  - based on def2-TZVP
* - `dhf-TZVPP-2c`
  - H--Rn
  - `dhf-ECP-2c` (Rb--Rn)
  - based on def2-TZVPP
* - `dhf-QZVP-2c`
  - H--Rn
  - `dhf-ECP-2c` (Rb--Rn)
  - based on def2-QZVP
* - `dhf-QZVPP-2c`
  - H--Rn
  - `dhf-ECP-2c` (Rb--Rn)
  - based on def2-QZVPP
:::

```{index} Jensen Basis Sets
```
(sec:essentials.basisset.builtin.jensen)=
### Jensen Basis Sets

Jensen's polarization-consistent generally contracted basis sets include various general purpose and sepcialized variants. A list of available Jensen basis sets is given in {numref}`tab:essentials.basisset.builtin.jensen`.{cite}`jensen2001a, jensen2002a, jensen2004a, jensen2007a, jensen2012a, jensen2014a, jensen2015a`

:::{tabularcolumns} \Y{0.2}\Y{0.2}\Y{0.1}\Y{0.5}
:::
(tab:essentials.basisset.builtin.jensen)=
:::{flat-table} Available Jensen basis sets.
:header-rows: 1
:class: footnotesize

* - Basis Set
  - Elem.
  - ECP
  - Comment

* - `pc-0`
  - H--Ca, Ga--Kr
  - \--
  -
* - `pc-1`
  - H--Kr
  - \--
  -
* - `pc-2`
  - H--Kr
  - \--
  -
* - `pc-3`
  - H--Kr
  - \--
  -
* - `pc-4`
  - H--Kr
  - \--
  -
* - `aug-pc-0`
  - H--Ca, Ga--Kr
  - \--
  - `pc-0` augmented by diffuse functions
* - `aug-pc-1`
  - H--Kr
  - \--
  - `pc-1` augmented by diffuse functions
* - `aug-pc-2`
  - H--Kr
  - \--
  - `pc-2` augmented by diffuse functions
* - `aug-pc-3`
  - H--Kr
  - \--
  - `pc-3` augmented by diffuse functions
* - `aug-pc-4`
  - H--Kr
  - \--
  - `pc-4` augmented by diffuse functions
* - *Segmented contraction variants:*
* - `pcseg-0`
  - H--Kr
  - \--
  -
* - `pcseg-1`
  - H--Kr
  - \--
  -
* - `pcseg-2`
  - H--Kr
  - \--
  -
* - `pcseg-3`
  - H--Kr
  - \--
  -
* - `pcseg-4`
  - H--Kr
  - \--
  -
* - `aug-pcseg-0`
  - H--Kr
  - \--
  - `pcseg-0` augmented by diffuse functions
* - `aug-pcseg-1`
  - H--Kr
  - \--
  - `pcseg-1` augmented by diffuse functions
* - `aug-pcseg-2`
  - H--Kr
  - \--
  - `pcseg-2` augmented by diffuse functions
* - `aug-pcseg-3`
  - H--Kr
  - \--
  - `pcseg-3` augmented by diffuse functions
* - `aug-pcseg-4`
  - H--Kr
  - \--
  - `pcseg-4` augmented by diffuse functions
* - *Optimized for nuclear magnetic shieldings:*
* - `pcSseg-0`
  - H--Kr
  - \--
  -
* - `pcSseg-1`
  - H--Kr
  - \--
  -
* - `pcSseg-2`
  - H--Kr
  - \--
  -
* - `pcSseg-3`
  - H--Kr
  - \--
  -
* - `pcSseg-4`
  - H--Kr
  - \--
  -
* - `aug-pcSseg-0`
  - H--Kr
  - \--
  - `pcSseg-0` augmented by diffuse functions
* - `aug-pcSseg-1`
  - H--Kr
  - \--
  - `pcSseg-1` augmented by diffuse functions
* - `aug-pcSseg-2`
  - H--Kr
  - \--
  - `pcSseg-2` augmented by diffuse functions
* - `aug-pcSseg-3`
  - H--Kr
  - \--
  - `pcSseg-3` augmented by diffuse functions
* - `aug-pcSseg-4`
  - H--Kr
  - \--
  - `pcSseg-4` augmented by diffuse functions
* - *Optimized for spin-spin coupling constants:*
* - `pcJ-0`
  - H--He, B--Ne, Al--Ar
  - \--
  -
* - `pcJ-1`
  - H--He, B--Ne, Al--Ar
  - \--
  -
* - `pcJ-2`
  - H--He, B--Ne, Al--Ar
  - \--
  -
* - `pcJ-3`
  - H--He, B--Ne, Al--Ar
  - \--
  -
* - `pcJ-4`
  - H--He, B--Ne, Al--Ar
  - \--
  -
* - `aug-pcJ-0`
  - H--He, B--Ne, Al--Ar
  - \--
  - `pcJ-0` augmented by diffuse functions
* - `aug-pcJ-1`
  - H--He, B--Ne, Al--Ar
  - \--
  - `pcJ-1` augmented by diffuse functions
* - `aug-pcJ-2`
  - H--He, B--Ne, Al--Ar
  - \--
  - `pcJ-2` augmented by diffuse functions
* - `aug-pcJ-3`
  - H--He, B--Ne, Al--Ar
  - \--
  - `pcJ-3` augmented by diffuse functions
* - `aug-pcJ-4`
  - H--He, B--Ne, Al--Ar
  - \--
  - `pcJ-4` augmented by diffuse functions
* - *Optimized for hyperfine coupling constants:*
* - `pcH-1`
  - H, He, B--Ne, Al--Ar
  - \--
  -
* - `pcH-2`
  - H, He, B--Ne, Al--Ar
  - \--
  -
* - `pcH-3`
  - H, He, B--Ne, Al--Ar
  - \--
  -
* - `pcH-4`
  - H, He, B--Ne, Al--Ar
  - \--
  -
* - `aug-pcH-1`
  - H, He, B--Ne, Al--Ar
  - \--
  - `pcH-1` augmented by diffuse functions
* - `aug-pcH-2`
  - H, He, B--Ne, Al--Ar
  - \--
  - `pcH-2` augmented by diffuse functions
* - `aug-pcH-3`
  - H, He, B--Ne, Al--Ar
  - \--
  - `pcH-3` augmented by diffuse functions
* - `aug-pcH-4`
  - H, He, B--Ne, Al--Ar
  - \--
  - `pcH-4` augmented by diffuse functions
* - *Optimized for core-spectroscopy:*
* - `pcX-1`
  - Li--Ar
  - \--
  -
* - `pcX-2`
  - Li--Ar
  - \--
  -
* - `pcX-3`
  - Li--Ar
  - \--
  -
* - `pcX-4`
  - Li--Ar
  - \--
  -
* - `aug-pcX-1`
  - Li--Ar
  - \--
  - `pcX-1` augmented by diffuse functions
* - `aug-pcX-2`
  - Li--Ar
  - \--
  - `pcX-2` augmented by diffuse functions
* - `aug-pcX-3`
  - Li--Ar
  - \--
  - `pcX-3` augmented by diffuse functions
* - `aug-pcX-4`
  - Li--Ar
  - \--
  - `pcX-4` augmented by diffuse functions
:::

```{index} Rusakova Basis Sets, Property-Energy Consistent Basis Sets
```
(sec:essentials.basisset.builtin.pec)=
### Property-Energy Consistent Basis Sets

Property-energy consistent basis sets by Rusakova et al. optimized for NMR properties. A list of available PEC basis sets is given in {numref}`tab:essentials.basisset.builtin.pec`. In ORCA, the pecS-n variants from reference {cite}`rusakova2025augpecs` are implemented.{cite}`rusakova2021pecj, rusakova2022pecs,rusakova2025augpecs, rusakova2023pecs_p, rusakova2023pecj_se, rusakova2022pecj_si_p, rusakova2025augpecs_p`

:::{tabularcolumns} \Y{0.2}\Y{0.1}\Y{0.2}\Y{0.5}
:::
(tab:essentials.basisset.builtin.pec)=
:::{flat-table} Available Property-Energy Consistent Basis Sets.
:header-rows: 1
:class:  footnotesize

* - Basis Set
  - Elem.
  - ECP
  - Comment

* - *Optimized for nuclear magnetic shieldings:*
* - `pecS-1`
  - H, C, N, O, P
  - \--
  - Modified versions for C, N, O{cite}`rusakova2025augpecs`
* - `pecS-2`
  - H, C, N, O, P
  - \--
  - Modified versions for C, N, O{cite}`rusakova2025augpecs`
* - *Augmented variants:*
* - `aug-pecS-1`
  - H, C, N, O, P
  - \--
  -
* - `aug-pecS-2`
  - H, C, N, O, P
  - \--
  -
* - *Optimized for spin-spin coupling constants:*
* - `pecJ-1`
  - H, C, N, F, Si, P, Se
  - \--
  -
* - `pecJ-2`
  - H, C, N, F, Si, P, Se
  - \--
  -
:::

```{index} Hydrogenic Basis Sets
```
(sec:essentials.basisset.builtin.hgbs)=
### Hydrogenic Gaussian Basis Sets

Lehtolas hydrogenic Gaussian basis sets (HGBS) were constructed as widely transferable and accurate basis sets based on one-electron model systems imitating real atoms and molecules.{cite}`lehtola2020hgbs` A list of available HGBS basis sets is given in {numref}`tab:essentials.basisset.builtin.hgbs`.

:::{admonition} Naming convention of HGBS basis sets
:class: note
* $m$: represents the energy optimization threshold $10^{-m}$
* P$n$: represents the number of polarization shells
* $A$: indicates explicit augmentation by diffuse functions
:::

:::{tabularcolumns} \Y{0.2}\Y{0.1}\Y{0.2}\Y{0.5}
:::
(tab:essentials.basisset.builtin.hgbs)=
:::{flat-table} Karlsruhe HGBS, HGBSP, AHGBS, and AHGBSP basis sets.
:header-rows: 1
:class:  footnotesize

* - Basis Set
  - Elem.
  - ECP
  - Comment

* - `HGBS-5`
  - H--Og
  - \--
  -
* - `HGBS-7`
  - H--Og
  - \--
  -
* - `HGBS-9`
  - H--Og
  - \--
  -
* - `HGBSP1-5`
  - H--Og
  - \--
  - {rspan}`8` Polarized variant
* - `HGBSP1-7`
  - H--Og
  - \--
* - `HGBSP1-9`
  - H--Og
  - \--
* - `HGBSP2-5`
  - H--Og
  - \--
* - `HGBSP2-7`
  - H--Og
  - \--
* - `HGBSP2-9`
  - H--Og
  - \--
* - `HGBSP3-5`
  - H--Og
  - \--
* - `HGBSP3-7`
  - H--Og
  - \--
* - `HGBSP3-9`
  - H--Og
  - \--
* - `AHGBS-5`
  - H--Og
  - \--
  - {rspan}`2` Augmented by diffuse functions
* - `AHGBS-7`
  - H--Og
  - \--
* - `AHGBS-9`
  - H--Og
  - \--
* - `AHGBSP1-5`
  - H--Og
  - \--
  - {rspan}`8` Polarized variant augmented by diffuse functions
* - `AHGBSP1-7`
  - H--Og
  - \--
* - `AHGBSP1-9`
  - H--Og
  - \--
* - `AHGBSP2-5`
  - H--Og
  - \--
* - `AHGBSP2-7`
  - H--Og
  - \--
* - `AHGBSP2-9`
  - H--Og
  - \--
* - `AHGBSP3-5`
  - H--Og
  - \--
* - `AHGBSP3-7`
  - H--Og
  - \--
* - `AHGBSP3-9`
  - H--Og
  - \--
:::

```{index} Sapporo Basis Sets
```
(sec:essentials.basisset.builtin.sapporo)=
### Sapporo Basis Sets

The Sapporo basis set family, named after the city of Sapporo, Japan, comprises segmented contracted all-electron Gaussian basis sets up to quadruple-$\zeta$ quality.{cite}`yamamoto1992sapporo,  noro2003sapporo, noro2012sapporo` They were developed as compact yet accurate basis sets focusing on calculations with correlated wavefunction methods. Variants optimized for the scalar-relativistic DKH3 Hamiltonian are also available. A list of available Sapporo basis sets is given in {numref}`tab:essentials.basisset.builtin.sapporo`. Relativistic variants are discussed in {numref}`sec:essentials.basisset.builtin.rel.sapporo`.

:::{tabularcolumns} \Y{0.2}\Y{0.1}\Y{0.2}\Y{0.5}
:::
(tab:essentials.basisset.builtin.sapporo)=
:::{flat-table} List of available Sapporo basis sets.
:header-rows: 1
:class:  footnotesize

* - Basis Set
  - Elem.
  - ECP
  - Comment
* - `Sapporo-DZP-2012`
  - H--Xe
  - \--
  -
* - `Sapporo-TZP-2012`
  - H--Xe
  - \--
  -
* - `Sapporo-QZP-2012`
  - H--Xe
  - \--
  -
:::

```{index} Partridge Basis Sets
```
(sec:essentials.basisset.builtin.partridge)=
### Partridge Basis Sets

The basis sets of the Partridge family are uncontracted RHF groundstate energy-optimized.{cite}`partridge1987chem, partridge1989chem` A list of available Partridge basis sets is given in {numref}`tab:essentials.basisset.builtin.partridge`.


:::{tabularcolumns} \Y{0.2}\Y{0.1}\Y{0.2}\Y{0.5}
:::
(tab:essentials.basisset.builtin.partridge)=
:::{flat-table} List of available Partridge basis sets.
:header-rows: 1
:class: footnotesize
* - Basis Set
  - Elem.
  - ECP
  - Comment

* - `Partridge-1`
  - H, Li--Sr
  - \--
  -
* - `Partridge-2`
  - H, Li--Kr
  - \--
  -
* - `Partridge-3`
  - H, Li--Zn
  - \--
  -
* - `Partridge-4`
  - Sc--Zn
  - \--
  -
:::

```{index} CRENB Basis Sets
```
(sec:essentials.basisset.builtin.crenb)=
### CRENB Basis Sets

The Christiansen-Ross-Ermler-Nash-Bursten (CRENB) basis sets and [effective core potentials](sec:essentials.basisset.ecps) are available for most elements.{cite}`pacios1985crenbla, hurley1986crenblb, lajohn1987crenblc, ross1990crenbld, ross1994crenble, ermler1991crenblf, nash1997crenblg` Note that while the ECPs were originally designed for spin-orbit coupling (SOC) interactions, **SOC calculations with ECPs are currently not implemented in ORCA**. A list of availble CRENB basis sets is given in {numref}`tab:essentials.basisset.builtin.crenb`.

:::{tabularcolumns} \Y{0.2}\Y{0.1}\Y{0.2}\Y{0.5}
:::
(tab:essentials.basisset.builtin.crenb)=
:::{flat-table} List of available CRENB basis sets.
:header-rows: 1
:class:  footnotesize

* - Basis Set
  - Elem.
  - ECP
  - Comment

* - `CRENBL`
  - H, Li--Og
  - `CRENBL-ECP` (Li--Og)
  - *Large* basis version for use with *small*-core ECP
:::

```{index} LANL Basis Sets
```
(sec:essentials.basisset.builtin.lanl)=
### LANL Basis Sets

The Los Alamos National Laboratory (LANL) basis sets and [effective core potentials](sec:essentials.basisset.ecps) were originally introduced in 1985 by Hay and Wadt.{cite}`hay1985chem, wadt1985ecp, hay1985ecpb` Later polarized variants were proposed{cite}`ehlers1993lanlf, check2001lanldp` and the basis sets were extended by Roy et al.{cite}`roy2008chem`. A list of available LANL basis sets is given in {numref}`tab:essentials.basisset.builtin.lanl`.

:::{tabularcolumns} \Y{0.2}\Y{0.1}\Y{0.2}\Y{0.5}
:::
(tab:essentials.basisset.builtin.lanl)=
:::{flat-table} List of available LANL basis sets.
:header-rows: 1
:class:  footnotesize

* - Basis Set
  - Elem.
  - ECP
  - Comment
* - `LANL08`
  - Na--La, Hf--Bi
  - `HayWadt` (Na--La, Hf--Bi)
  - uncontracted
* - `LANL08(f)`
  - Sc--Cu, Y--Ag, La, Hf--Au
  - `HayWadt` (Sc--Cu, Y--Ag, La, Hf--Au)
  - uncontracted + polarization
* - `LANL2DZ`
  - H, Li--La, Hf--Bi, U--Pu
  - `HayWadt` (Na--La, Hf--Bi, U--Pu)
  - double-$\zeta$, D95V for H--Ne
* - `LANL2TZ`
  - Sc--Zn, Y--Cd, La, Hf--Hg
  - `HayWadt` (Sc--Zn, Y--Cd, La, Hf--Hg)
  - triple-$\zeta$
* - `LANL2TZ(f)`
  - Sc--Cu, Y--Ag, La, Hf--Au
  - `HayWadt` (Sc--Cu, Y--Ag, La, Hf--Au)
  - triple-$\zeta$ + polarization
:::

```{index} Dunning Basis Sets
```
(sec:essentials.basisset.builtin.cc)=
### Correlation-consistent Basis Sets

The correlation-consistent basis sets were pioneered by Dunning and co-workers and manifold variants have been developed since. They are among the most widely used for application with correlated wave-function methods and are particularly suited for [basis set extrapolation](sec:modelchemistries.mdci.basissetextrapolation).
A list of available correlation-consisten basis sets is given in {numref}`tab:essentials.basisset.builtin.cc`. Relativistic variants are discussed in {numref}`sec:essentials.basisset.builtin.rel.cc`.

:::{tabularcolumns} \Y{0.2}\Y{0.2}\Y{0.15}\Y{0.45}
:::
(tab:essentials.basisset.builtin.cc)=
:::{flat-table} List of available correlation-consistent basis sets.
:header-rows: 1
:class: footnotesize

* - Basis Set
  - Elem.
  - ECP
  - Comment
* - `cc-pVDZ`
  - H--Kr
  - \--
  - Dunning correlation-consistent polarized double-$\zeta$
* - `cc-pVTZ`
  - H--Kr, Y, Ag, Au
  - \--
  - Dunning correlation-consistent polarized triple-$\zeta$
* - `cc-pVQZ`
  - H--Kr
  - \--
  - Dunning correlation-consistent polarized quadruple-$\zeta$
* - `cc-pV5Z`
  - H--Ar, Ca--Kr
  - \--
  - Dunning correlation-consistent polarized quintuple-$\zeta$
* - `cc-pV6Z`
  - H--He, Be--Ne, Al--Ar
  - \--
  - Dunning correlation-consistent polarized sextuple-$\zeta$
* - `aug-cc-pVDZ`
  - H--Ar, Sc--Kr
  - \--
  - `cc-pVDZ` augmented by diffuse functions
* - `aug-cc-pVTZ`
  - H--Ar, Sc--Kr, Ag, Au
  - \--
  - `cc-pVTZ` augmented by diffuse functions
* - `aug-cc-pVQZ`
  - H--Ar, Sc--Kr
  - \--
  - `cc-pVQZ` augmented by diffuse functions
* - `aug-cc-pV5Z`
  - H--Ar, Sc--Kr
  - \--
  - `cc-pV5Z` augmented by diffuse functions
* - `aug-cc-pV6Z`
  - H--He, B--Ne, Al--Ar
  - \--
  - `cc-pV6Z` augmented by diffuse functions

* - *With tight d functions:*
* - `cc-pVD(+d)Z`
  - Na--Ar
  - \--
  -
* - `cc-pVT(+d)Z`
  - Na--Ar
  - \--
  -
* - `cc-pVQ(+d)Z`
  - Na--Ar
  - \--
  -
* - `cc-pV5(+d)Z`
  - Na--Ar
  - \--
  -
* - `aug-cc-pVD(+d)Z`
  - Al--Ar
  - \--
  - `cc-pVD(+d)Z` augmented by diffuse functions
* - `aug-cc-pVT(+d)Z`
  - Al--Ar
  - \--
  - `cc-pVT(+d)Z` augmented by diffuse functions
* - `aug-cc-pVQ(+d)Z`
  - Al--Ar
  - \--
  - `cc-pVQ(+d)Z` augmented by diffuse functions
* - `aug-cc-pV5(+d)Z`
  - Al--Ar
  - \--
  - `cc-pV5(+d)Z` augmented by diffuse functions
* - `aug-cc-pV6(+d)Z`
  - Al--Ar
  - \--
  - `cc-pV6(+d)Z` augmented by diffuse functions

* - *Partially augmented according to Truhlar et al.{cite}`papajak2011`:*
* - `apr-cc-pV(Q+d)Z`
  - H--Ar
  - \--
  - Augmented with sp diffuse functions on Li--Ca
* - `may-cc-pV(T+d)Z`
  - H--Ar
  - \--
  - Augmented with sp diffuse functions on Li--Ca
* - `may-cc-pV(Q+d)Z`
  - H--Ar
  - \--
  - Augmented with spd diffuse functions on Li--Ca
* - `jun-cc-pV(D+d)Z`
  - H--Ar
  - \--
  - Augmented with sp diffuse functions on Li--Ca
* - `jun-cc-pV(T+d)Z`
  - H--Ar
  - \--
  - Augmented with spd diffuse functions on Li--Ca
* - `jun-cc-pV(Q+d)Z`
  - H--Ar
  - \--
  - Augmented with spdf diffuse functions on Li--Ca
* - `jul-cc-pV(D+d)Z`
  - H--Ar
  - \--
  - Augmented with spd diffuse functions on Li--Ca
* - `jul-cc-pV(T+d)Z`
  - H--Ar
  - \--
  - Augmented with spdf diffuse functions on Li--Ca
* - `jul-cc-pV(Q+d)Z`
  - H--Ar
  - \--
  - Augmented with spdfg diffuse functions on Li--Ca
* - `maug-cc-pV(D+d)Z`
  - H--Ar
  - \--
  - Equals `jun-cc-pV(D+d)Z`
* - `maug-cc-pV(T+d)Z`
  - H--Ar
  - \--
  - Equals `may-cc-pV(T+d)Z`
* - `maug-cc-pV(Q+d)Z`
  - H--Ar
  - \--
  - Equals `apr-cc-pV(Q+d)Z`

* - *Core-polarized for core-valence electron correlation:*
* - `cc-pCVDZ`
  - H--Ar, Ca, Ga--Kr
  - \--
  - Equals `cc-pVDZ` for H and He
* - `cc-pCVTZ`
  - H--Ar, Ca, Ga--Kr
  - \--
  - Equals `cc-pVTZ` for H and He
* - `cc-pCVQZ`
  - H--Ar, Ca, Ga--Kr
  - \--
  - Equals `cc-pVQZ` for H and He
* - `cc-pCV5Z`
  - H--Ar, Ca, Ga--Kr
  - \--
  - Equals `cc-pV5Z` for H and He
* - `cc-pCV6Z`
  - H--He, B--Ne, Al--Ar
  - \--
  - Equals `cc-pV6Z` for H and He
* - `aug-cc-pCVDZ`
  - H--Ar, Ga--Kr
  - \--
  - `cc-pCVDZ` augmented by diffuse functions, equals `aug-cc-pVDZ` for H and He
* - `aug-cc-pCVTZ`
  - H--Ar, Ga--Kr
  - \--
  - `cc-pCVTZ` augmented by diffuse functions, equals `aug-cc-pVTZ` for H and He
* - `aug-cc-pCVQZ`
  - H--Ar, Ga--Kr
  - \--
  - `cc-pCVQZ` augmented by diffuse functions, equals `aug-cc-pVQZ` for H and He
* - `aug-cc-pCV5Z`
  - H--Ar, Ga--Kr
  - \--
  - `cc-pCV5Z` augmented by diffuse functions, equals `aug-cc-pV5Z` for H and He
* - `aug-cc-pCV6Z`
  - H--He, B--Ne, Al--Ar
  - \--
  - `cc-pCV6Z` augmented by diffuse functions, equals `aug-cc-pV6Z` for H and He

* - *Core-polarized with weighted core functions*:
* - `cc-pwCVDZ`
  - H--Ar, Ca, Ga--Kr
  - \--
  - Equals `cc-pVDZ` for H and He
* - `cc-pwCVTZ`
  - H--Ar, Ca--Kr, Ag, Au
  - \--
  - Equals `cc-pVTZ` for H and He
* - `cc-pwCVQZ`
  - H--Ar, Ca--Kr
  - \--
  - Equals `cc-pVQZ` for H and He
* - `cc-pwCV5Z`
  - H--Ar, Ca--Kr
  - \--
  - Equals `cc-pV5Z` for H and He
* - `aug-cc-pwCVDZ`
  - H--Ar, Ga--Kr
  - \--
  - `cc-pwCVDZ` augmented by diffuse functions, equals `aug-cc-pVDZ` for H and He
* - `aug-cc-pwCVTZ`
  - H--Ar, Sc--Kr, Ag, Au
  - \--
  - `cc-pwCVTZ` augmented by diffuse functions, equals `aug-cc-pVTZ` for H and He
* - `aug-cc-pwCVQZ`
  - H--Ar, Sc--Kr
  - \--
  - `cc-pwCVQZ` augmented by diffuse functions, equals `aug-cc-pVQZ` for H and He
* - `aug-cc-pwCV5Z`
  - H--Ar, Sc--Kr
  - \--
  - `cc-pwCV5Z` augmented by diffuse functions, equals `aug-cc-pV5Z` for H and He

* - *Pseudo-potential (ECP) variants:*
* - `cc-pVDZ-PP`
  - Ca, Cu--Kr, Sr--Xe, Ba, Hf--Rn, Ra, U
  - `SK-MCDHF-RSC` (Ca, Cu--Kr, Sr--Xe, Ba, Hf--Ra, U)
  -
* - `cc-pVTZ-PP`
  - Ca, Cu--Kr, Sr--Xe, Ba, Hf--Rn, Ra, U
  - `SK-MCDHF-RSC` (Ca, Cu--Kr, Sr--Xe, Ba, Hf--Ra, U)
  -
* - `cc-pVQZ-PP`
  - Ca, Cu--Kr, Sr--Xe, Ba, Hf--Rn, Ra, U
  - `SK-MCDHF-RSC` (Ca, Cu--Kr, Sr--Xe, Ba, Hf--Ra, U)
  -
* - `cc-pV5Z-PP`
  - Ca, Cu--Kr, Sr--Xe, Ba, Hf--Rn, Ra
  - `SK-MCDHF-RSC` (Ca, Cu--Kr, Sr--Xe, Ba, Hf--Ra, U)
  -
* - `aug-cc-pVDZ-PP`
  - Ca, Cu--Kr, Sr--Xe, Ba, Hf--Rn, Ra
  - `SK-MCDHF-RSC` (Ca, Cu--Kr, Sr--Xe, Ba, Hf--Ra, U)
  - `cc-pVDZ-PP` augmented by diffuse functions
* - `aug-cc-pVTZ-PP`
  - Ca, Cu--Kr, Sr--Xe, Ba, Hf--Rn, Ra
  - `SK-MCDHF-RSC` (Ca, Cu--Kr, Sr--Xe, Ba, Hf--Ra, U)
  - `cc-pVTZ-PP` augmented by diffuse functions
* - `aug-cc-pVQZ-PP`
  - Ca, Cu--Kr, Sr--Xe, Ba, Hf--Rn, Ra
  - `SK-MCDHF-RSC` (Ca, Cu--Kr, Sr--Xe, Ba, Hf--Ra, U)
  - `cc-pVQZ-PP` augmented by diffuse functions
* - `aug-cc-pV5Z-PP`
  - Ca, Cu--Kr, Sr--Xe, Ba, Hf--Rn, Ra
  - `SK-MCDHF-RSC` (Ca, Cu--Kr, Sr--Xe, Ba, Hf--Ra, U)
  - `cc-pV5Z-PP` augmented by diffuse functions
* - `cc-pCVDZ-PP`
  - Ca, Sr, Ba, Ra
  - `SK-MCDHF-RSC` (Ca, Sr, Ba, Ra)
  -
* - `cc-pCVTZ-PP`
  - Ca, Sr, Ba, Ra
  - `SK-MCDHF-RSC` (Ca, Sr, Ba, Ra)
  -
* - `cc-pCVQZ-PP`
  - Ca, Sr, Ba, Ra
  - `SK-MCDHF-RSC` (Ca, Sr, Ba, Ra)
  -
* - `cc-pCV5Z-PP`
  - Ca, Sr, Ba, Ra
  - `SK-MCDHF-RSC` (Ca, Sr, Ba, Ra)
  -
* - `aug-cc-pCVDZ-PP`
  - Ca, Sr, Ba, Ra
  - `SK-MCDHF-RSC` (Ca, Sr, Ba, Ra)
  - `cc-pCVDZ-PP` augmented by diffuse functions
* - `aug-cc-pCVTZ-PP`
  - Ca, Sr, Ba, Ra
  - `SK-MCDHF-RSC` (Ca, Sr, Ba, Ra)
  - `cc-pCVTZ-PP` augmented by diffuse functions
* - `aug-cc-pCVQZ-PP`
  - Ca, Sr, Ba, Ra
  - `SK-MCDHF-RSC` (Ca, Sr, Ba, Ra)
  - `cc-pCVQZ-PP` augmented by diffuse functions
* - `aug-cc-pCV5Z-PP`
  - Ca, Sr, Ba, Ra
  - `SK-MCDHF-RSC` (Ca, Sr, Ba, Ra)
  - `cc-pCV5Z-PP` augmented by diffuse functions
* - `cc-pwCVDZ-PP`
  - Ca, Cu--Kr, Sr--Xe, Ba, Hf--Rn, Ra, U
  - `SK-MCDHF-RSC` (Ca, Cu--Kr, Sr--Xe, Ba, Hf--Ra, U)
  -
* - `cc-pwCVTZ-PP`
  - Ca, Cu--Kr, Sr--Xe, Ba, Hf--Rn, Ra, U
  - `SK-MCDHF-RSC` (Ca, Cu--Kr, Sr--Xe, Ba, Hf--Ra, U)
  -
* - `cc-pwCVQZ-PP`
  - Ca, Cu--Kr, Sr--Xe, Ba, Hf--Rn, Ra, U
  - `SK-MCDHF-RSC` (Ca, Cu--Kr, Sr--Xe, Ba, Hf--Ra, U)
  -
* - `cc-pwCV5Z-PP`
  - Ca, Cu--Kr, Sr--Xe, Ba, Hf--Rn, Ra
  - `SK-MCDHF-RSC` (Ca, Cu--Kr, Sr--Xe, Ba, Hf--Ra, U)
  -
* - `aug-cc-pwCVDZ-PP`
  - Ca, Cu--Kr, Sr--Xe, Ba, Hf--Rn, Ra
  - `SK-MCDHF-RSC` (Ca, Cu--Kr, Sr--Xe, Ba, Hf--Ra, U)
  - `cc-pwCVDZ-PP` augmented by diffuse functions
* - `aug-cc-pwCVTZ-PP`
  - Ca, Cu--Kr, Sr--Xe, Ba, Hf--Rn, Ra
  - `SK-MCDHF-RSC` (Ca, Cu--Kr, Sr--Xe, Ba, Hf--Ra, U)
  - `cc-pwCVTZ-PP` augmented by diffuse functions
* - `aug-cc-pwCVQZ-PP`
  - Ca, Cu--Kr, Sr--Xe, Ba, Hf--Rn, Ra
  - `SK-MCDHF-RSC` (Ca, Cu--Kr, Sr--Xe, Ba, Hf--Ra, U)
  - `cc-pwCVQZ-PP` augmented by diffuse functions
* - `aug-cc-pwCV5Z-PP`
  - Ca, Cu--Kr, Sr--Xe, Ba, Hf--Rn, Ra
  - `SK-MCDHF-RSC` (Ca, Cu--Kr, Sr--Xe, Ba, Hf--Ra, U)
  - `cc-pwCV5Z-PP` augmented by diffuse functions

* - *Optimized for hyperfine coupling constants:*
* - `aug-cc-pVTZ-J`
  - H, B--F, Al--Cl, Sc--Zn, Se
  - \--
  - Sauer's basis set for accurate hyperfine coupling

* - *W4 theory:*
* - `haV(T+d)Z`
  - H--Ar
  - \--
  - `cc-pVTZ` (H--Be, Na, Mg), `aug-cc-pVTZ` (B--Ne), `aug-cc-pVT(+d)Z` (Al--Ar)
* - `haV(Q+d)Z`
  - H--Ar
  - \--
  - `cc-pVQZ` (H--Be, Na, Mg), `aug-cc-pVQZ` (B--Ne), `aug-cc-pVQ(+d)Z` (Al--Ar)
* - `haV(5+d)Z`
  - H--Ar
  - \--
  - `cc-pV5Z` (H--Be, Na, Mg), `aug-cc-pV5Z` (B--Ne), `aug-cc-pV5(+d)Z` (Al--Ar)
:::

```{index} SIGMA Basis Sets
```
(sec:essentials.basisset.builtin.sigma)=
### SIGMA Basis Sets

Serially Improved Gaussian-Type Orbital (SIGMA) basis sets by de la Vega *et al.* The original basis sets are labeled SIGMA2 ((a)$\sigma$XZ2),
{cite}`delavega2023sigma, delavega2025sigma3rdrow` while the reduced variants are labeled SIGMA0 ((a)$\sigma$XZ0).{cite}`delavega2025reducedsigma` A list of all available SIGMA basis sets is given in {numref}`tab:essentials.basisset.builtin.sigma`. For RI calculations, the SIGMA basis sets may be combined with the corresponding Dunning auxiliary basis sets. Alternatively, `AutoAux` can be used.

:::{tabularcolumns} \Y{0.2}\Y{0.1}\Y{0.2}\Y{0.5}
:::
(tab:essentials.basisset.builtin.sigma)=
:::{flat-table} List of available SIGMA basis sets.
:header-rows: 1
:class: footnotesize
* - Basis Set
  - Elem.
  - ECP
  - Comment

* - `SIGMADZ2`
  - H--Ar
  - \--
  -
* - `SIGMATZ2`
  - H--Ar
  - \--
  -
* - `SIGMAQZ2`
  - H--Ar
  - \--
  -
* - `AUG-SIGMADZ2`
  - H--Ar
  - \--
  - Augmented by diffuse functions
* - `AUG-SIGMATZ2`
  - H--Ar
  - \--
  - Augmented by diffuse functions
* - `AUG-SIGMAQZ2`
  - H--Ar
  - \--
  - Augmented by diffuse functions
* - {cspan}`3` *Reduced Variants:*
* - `SIGMADZ0`
  - H--Ar
  - \--
  -
* - `SIGMATZ0`
  - H--Ar
  - \--
  -
* - `SIGMAQZ0`
  - H--Ar
  - \--
  -
* - `AUG-SIGMADZ0`
  - H--Ar
  - \--
  - Augmented by diffuse functions
* - `AUG-SIGMATZ0`
  - H--Ar
  - \--
  - Augmented by diffuse functions
* - `AUG-SIGMAQZ0`
  - H--Ar
  - \--
  - Augmented by diffuse functions
:::

```{index} F12 Basis Sets
```
(sec:essentials.basisset.builtin.f12)=
### F12 Basis Sets

Special orbital basis sets for [F12 calculations](sec:modelchemistries.mdci.expcorrelation) (larger than the regular D, T, Q-zeta basis sets!). A list of available F12 basis sets is given in {numref}`tab:essentials.basisset.builtin.f12`. See {numref}`tab:essentials.basisset.aux.cabs` for the required complementary auxiliary basis sets (CABS).

:::{tabularcolumns} \Y{0.2}\Y{0.1}\Y{0.2}\Y{0.5}
:::
(tab:essentials.basisset.builtin.f12)=
:::{flat-table} F12 basis sets.
:header-rows: 1
:class:  footnotesize

* - Basis Set
  - Elem.
  - ECP
  - Comment
* - `cc-pVDZ-F12`
  - H--Ar
  - \--
  -
* - `cc-pVTZ-F12`
  - H--Ar
  - \--
  -
* - `cc-pVQZ-F12`
  - H--Ar
  - \--
  -

* - *Core-polarized:*
* - `cc-pCVDZ-F12`
  - Li--Ar
  - \--
  -
* - `cc-pCVTZ-F12`
  - Li--Ar
  - \--
  -
* - `cc-pCVQZ-F12`
  - Li--Ar
  - \--
  -

* - *Pseudo-potential (ECP) variants:*
* - `cc-pVDZ-PP-F12`
  - Ga--Kr, In--Xe, Tl--Rn
  - `SK-MCDHF-RSC` (Ga--Kr, In--Xe, Tl--Rn)
  -
* - `cc-pVTZ-PP-F12`
  - Ga--Kr, In--Xe, Tl--Rn
  - `SK-MCDHF-RSC` (Ga--Kr, In--Xe, Tl--Rn)
  -
* - `cc-pVQZ-PP-F12`
  - Ga--Kr, In--Xe, Tl--Rn
  - `SK-MCDHF-RSC` (Ga--Kr, In--Xe, Tl--Rn)
  -
:::


```{index} ANO Basis Sets
```
(sec:essentials.basisset.builtin.ano)=
### Atomic Natural Orbital Basis Sets

Atomic natural orbitals are a special class of basis sets. They are represented by the orthonormal set of orbitals that diagonalizes a spherically symmetric, correlated atomic density. The idea is to put as much information as possible into each basis functions such that one obtains the best possible result with the given number of basis functions. This is particularly important for correlated calculations where the number of primitives is less an issue than the number of basis functions. The classical ANO-pVnZ sets are based on the cc-pV6Z (or pc-4 where missing) primitives.{cite}`neese2011jctc` These are very accurate and can approach the basis-set limit more rapidly than the cc-pV$n$Z counterparts with a similar number of contracted basis functions, at the price of much larger primitive sets. A list of the classical ANO basis sets is given in {numref}`tab:essentials.basisset.builtin.ano`. More economical, systematically constructed ANO and partially generally contracted families are described in {ref}`sec:essentials.basisset.builtin.garc`.

:::{note}
* **aug-ANO-pVnZ:** full augmentation with *spd*, *spdf*, *spdfg* set of polarization functions. Almost as expensive as the next higher basis set. In fact, aug-ANO-pVnZ $=$ ANO-pV($n+1$)Z with the highest angular momentum polarization function deleted.
* **saug-ANO-pVnZ:** augmentation with a single set of *sp* functions. Greatly enhances the accuracy of the SCF energies but not for correlation energies.
:::

:::{tabularcolumns} \Y{0.2}\Y{0.1}\Y{0.1}\Y{0.6}
:::
(tab:essentials.basisset.builtin.ano)=
:::{flat-table} Available atomic natural orbital (ANO) basis sets.
:header-rows: 1
:class:  footnotesize

* - Basis Set
  - Elem.
  - ECP
  - Comment

* - `ANO-SZ`
  - H--Ar, Sc--Zn
  - \--
  -
* - `ANO-pVDZ`
  - H--Ar, Sc--Zn
  - \--
  -
* - `ANO-pVTZ`
  - H--Ar, Sc--Zn
  - \--
  -
* - `ANO-pVQZ`
  - H--Ar, Sc--Zn
  - \--
  -
* - `ANO-pV5Z`
  - H--Ar, Sc--Zn
  - \--
  -
* - `ANO-pV6Z`
  - H--Ar, Sc--Zn
  - \--
  -
* - `aug-ANO-pVDZ`
  - H--Ar, Sc--Zn
  - \--
  - `ANO-pVDZ` augmented by diffuse functions
* - `aug-ANO-pVTZ`
  - H--Ar, Sc--Zn
  - \--
  - `ANO-pVTZ` augmented by diffuse functions
* - `aug-ANO-pVQZ`
  - H--Ar, Sc--Zn
  - \--
  - `ANO-pVQZ` augmented by diffuse functions
* - `aug-ANO-pV5Z`
  - H--Ar, Sc--Zn
  - \--
  - `ANO-pV5Z` augmented by diffuse functions
* - `saug-ANO-pVDZ`
  - H--Ar, Sc--Zn
  - \--
  - `ANO-pVDZ` augmented by by a single set of diffuse sp functions
* - `saug-ANO-pVTZ`
  - H--Ar, Sc--Zn
  - \--
  - `ANO-pVTZ` augmented by by a single set of diffuse sp functions
* - `saug-ANO-pVQZ`
  - H--Ar, Sc--Zn
  - \--
  - `ANO-pVQZ` augmented by by a single set of diffuse sp functions
* - `saug-ANO-pV5Z`
  - H--Ar, Sc--Zn
  - \--
  - `ANO-pV5Z` augmented by by a single set of diffuse sp functions
:::

(sec:essentials.basisset.builtin.ano.efficient)=
#### Efficient Calculations with ANO Basis Sets

ANO basis sets are generally contracted: within a given angular momentum, a large primitive set contributes to several contracted functions. Without suitable integral algorithms, the resulting primitive integrals can make direct calculations expensive. The SHARK integral machinery provides algorithms for general contractions, including partially generalized contraction strategies that recover screening benefits. In particular, the **conventional (in-core) RI-JK implementation (`RIJK/CONV`)** is an attractive way to perform ANO calculations efficiently: Coulomb and exchange are evaluated using three-index RI integrals instead of explicit four-index exchange, and the optimized matrix contractions can handle general contractions effectively. Consequently, ANO-based SCF calculations and geometry optimizations need not rely on storing four-index integrals. As with other exchange algorithms, the best performance depends on the basis set, system size, and hardware; `RIJK/CONV` is especially worth considering for small and medium-sized calculations.

The classical ANO-pVnZ bases in the preceding table use particularly extensive primitive sets. For calculations where the cost of primitive integrals matters, the more compact [GARC, PARC, adef2, and EP-VnZ families](sec:essentials.basisset.builtin.garc) are often preferable. For geometry optimizations, a suitable RI-JK treatment should be considered; the best choice can depend on the calculation.

The following example illustrates a calculation using a classical ANO basis and stored four-index integrals:

```orcainput
! ano-pVTZ Conv TightSCF CCSD(T)

%maxcore 2000

* int 0 1
C  0 0 0    0   0   0
O  1 0 0  1.2   0   0
H  1 2 0  1.1 120   0
H  1 2 3  1.1 120 180
*
```

This yields:

```orca
ano-pVTZ:
E(SCF) = -113.920388785
E(corr)=   -0.427730189
```

Compare to the cc-pVTZ value of:

```orca
cc-pVTZ:
E(SCF) = -113.911870901
E(corr)=   -0.421354947
```

Thus, the ANO-based SCF energy is ca. 8.5 mEh lower and the correlation energy about 6.4 mEh lower than with the cc-basis set of the same size. Usually, the ANO results are much closer to the basis set limit than the cc-results. Also, ANO values extrapolate very well (see section {ref}`sec:modelchemistries.mdci.basissetextrapolation`)

In this conventional CCSD(T) example the four-index integrals are stored for reuse. This can be advantageous for the correlation step, but the cost and storage requirements of the primitive integrals grow quickly. The example is not intended to imply a general size limit for ANO calculations or a requirement to use conventional integral storage for SCF, RI-MP2, or other RI-based methods.

Yet, the burden of generating and storing all four-index integrals quickly becomes rather heavy. Hence, the combination of ANO basis sets with the RI-JK technique is particularly powerful and efficient. For example:

```orca
! ano-pVTZ cc-pVTZ/JK RI-JK Conv TightSCF RI-CCSD(T)
```

This provides an efficient SCF reference and is also attractive for canonical RI-MP2 calculations. For correlation methods that subsequently require four-index integrals, a different option is to use RI for integral generation and reconstruct the four-index representation for the selected correlation algorithm. This is available through the `RI-AO` keyword:

```orca
! ano-pVTZ cc-pVTZ/JK RI-AO Conv TightSCF AO-CCSD(T)
```

In this particular example either AO-CCSD(T) or MO-CCSD(T) can be used. Reconstructing and storing four-index integrals retains the associated storage cost; an RI correlation algorithm avoids this storage when it is available. The RI approximation introduces an error of less than 0.1 mEh in the example.

:::{note}
For RI-based four-index integral transformations, the fitting basis and transformation settings must be used consistently. This should not be confused with the separate `AuxJK` and `AuxC` slots supported by RI-JK and RIJK-MP2, where distinct fitting bases are permitted and, when identical, may offer additional opportunities for reuse.
:::

```{index} GARC Basis Sets, PARC Basis Sets, adef2 Basis Sets, EP-VnZ Basis Sets, CCANO Basis Sets, acc-pVnZ Basis Sets
```
(sec:essentials.basisset.builtin.garc)=
### ORCA-Specific Generally and Partially Generally Contracted All-Electron Basis Sets for Relativistic and Nonrelativistic Applications

ORCA provides a set of related all-electron basis-set families that combine a systematic progression in basis-set quality with contractions suitable for efficient integral evaluation. The central distinction is between the **essential space** of core and valence functions and the **polarization space** needed to describe changes in the electronic distribution and dynamical correlation. The families differ in how these two spaces are constructed and contracted. In particular, some use atomic natural orbitals (ANOs) throughout, whereas others retain general contractions only for the essential part and employ uncontracted polarization functions.

The main families are available at double-, triple-, and quadruple-zeta (DZ, TZ, QZ) quality, with selected single-zeta (SZ) variants. Contractions are provided for nonrelativistic (`NR`) and scalar-relativistic (`DKH`, `X2C`, and `ZORA`) Hamiltonians. They are **all-electron** sets and therefore do not replace core electrons by an ECP. The main GARC, PARC, adef2 and EP-VnZ families cover elements from H through Rn **excluding the f-block elements**, subject to the availability of the individual basis-set variant. The ccano and acc families cover the lighter elements through Kr.

The naming patterns in {numref}`tab:essentials.basisset.builtin.garc` summarize the families. Here `n` denotes the cardinal number (D, T, Q, or S where available) and `<ham>` the Hamiltonian suffix. Optional core-polarization and diffuse modifications are indicated schematically by `<c>` or `<cp>` and `<D>`. These are **placeholders describing naming patterns**, not literal input strings. Use the actual basis-set name, such as `EP-VTZ-X2C`.

:::{note}
Diffuse and core-polarization extensions are **not universally available**. In several families these additional functions are available only for parts of the periodic table, often ending at Kr, even when the unaugmented basis extends to Rn. Availability also depends on the cardinal number. The existence of a parent basis set does not imply that the corresponding diffuse or core-polarized variant exists. For core correlation, a standard valence basis without the required core-polarization functions should not be assumed to provide a balanced description.
:::

:::{tabularcolumns} \Y{0.29}\Y{0.20}\Y{0.51}
:::
(tab:essentials.basisset.builtin.garc)=
:::{flat-table} Generally and partially generally contracted all-electron basis-set families.
:header-rows: 1
:class: footnotesize

* - Family / naming pattern
  - Elements
  - Construction and principal use
* - `GARC-ANO(n)-<ham>`
  - H--Rn (excluding the f-block)
  - Extensive primitive spaces and full general contraction; high-accuracy ANO references.
* - `GARC-nZ-<ham>`
  - H--Rn (excluding the f-block)
  - Compact, fully generally contracted ANOs with cardinality-adapted primitive sets.
* - `PARC-<cp>nZVP<D>-<ham>`
  - H--Rn (excluding the f-block)
  - GARC-like generally contracted essential functions with extended, uncontracted polarization functions.
* - `adef2-<cp>nZVP<D>-<ham>`
  - H--Rn (excluding the f-block)
  - Recontracted def2-type essential space with the parent def2 polarization pattern.
* - `<c>EP-VnZ<D>-<ham>`
  - H--Rn (excluding the f-block)
  - adef2 essential space combined with extended PARC-type polarization; balanced SCF and correlation quality.
* - `ccano-nZ-<ham>`
  - H--Kr
  - Fully generally contracted ANOs based on correlation-consistent primitive sets.
* - `<aug>-acc-<pwC>VnZ-<ham>`
  - H--Kr
  - Generally contracted ANO essential space with polarization and optional extensions from the parent correlation-consistent basis sets.
:::

#### GARC-ANO and GARC-nZ

The **GARC-ANO** family uses extensive primitive sets to provide a nearly saturated starting space for the ANO contractions: cc-pV5Z primitives are used for H--Kr, with ANO-RCC-type primitives for the heavier elements. This makes the sets useful for high-accuracy reference calculations and for assessing the quality of more economical contractions. The large primitive space can also be computationally demanding, particularly when explicit four-index integrals are generated.

The **GARC-nZ** family follows the same ANO philosophy but reduces the primitive set substantially. For a given cardinal number, it seeks the flexibility of a higher-quality underlying primitive basis without retaining the very large primitive expansions of GARC-ANO. The primitive sets are based on cleaned-up def2 and all-electron x2c families, with higher-cardinality primitives where applicable. GARC-nZ is therefore an attractive choice for correlated wavefunction calculations where the number of contracted basis functions is the main cost factor.

#### PARC: extended polarization with a GARC essential space

In **PARC**, the core and valence (essential) part follows the GARC construction, but the polarization functions are represented by individually uncontracted Gaussians. Their radial exponents and angular-momentum composition are designed to span both the polarization space needed for an accurate SCF description and that needed for electron correlation. The resulting polarization spaces can be larger and more radially flexible than in conventional basis sets of the same cardinality, but this additional flexibility improves the balance between SCF and correlation energies.

The optional diffuse and core-polarization extensions are intended for applications that require them; their availability is element- and cardinality-dependent, as noted above.

#### adef2: economical all-electron recontractions

The **adef2** family retains the primitive sets and polarization functions of the corresponding def2 basis sets while using generally contracted functions for the essential core and valence space. It is intended to reproduce the favorable accuracy and computational cost of the def2 family while providing consistent **all-electron** contractions for nonrelativistic and scalar-relativistic Hamiltonians. Compared with the more heavily polarized PARC and EP-VnZ families, adef2 is generally the more economical option at a given cardinal number.

#### EP-VnZ: balancing SCF and correlation accuracy

The **EP-VnZ** (*extended polarization*) family combines the adef2 essential space with the more flexible, uncontracted polarization space developed for PARC. This is motivated by the observation that the ANO essential space is not necessarily superior to a suitably recontracted def2 essential space for molecular calculations, whereas the improved polarization space benefits both the SCF energy and the treatment of electron correlation. EP-VnZ therefore aims for a useful compromise between computational cost and systematic accuracy.

The `EP-VDZ`, `EP-VTZ`, and `EP-VQZ` series provides successively larger polarization spaces and increasing basis-set quality. The corresponding adef2 sets are useful lower-cost alternatives. When available, diffuse (`D`) variants may be appropriate for anions, diffuse densities, and response properties. Core-polarization extensions should be considered when core electrons are correlated; the unaugmented EP-VnZ basis sets are not automatically core-valence correlation bases.

#### ccano and acc families

The **ccano-nZ** family explores fully generally contracted ANOs built from correlation-consistent primitives, typically drawn from the next higher cardinal number. It retains a close connection to the correlation-consistent hierarchy and offers a useful comparison with GARC basis sets built from def2-derived primitives.

The **acc-pVnZ** family instead recontracts the *essential* part of the corresponding correlation-consistent basis in ANO form, retaining the parent basis-set polarization functions as separate functions. Where implemented, diffuse functions and core-polarization functions can be supplied from the respective augmented or core-valence correlation-consistent families. In contrast to fully generally contracted ccano, this is a **partially generally contracted** construction.

#### Choosing a basis set and auxiliary basis

For efficient all-electron calculations with consistent Hamiltonian coverage, **adef2** is a useful economical starting point. **EP-VnZ** is particularly attractive when a more balanced description of SCF and correlation energies is desired. **GARC-nZ** and **GARC-ANO** emphasize the ANO construction, whereas **PARC** and **acc** offer partially generally contracted alternatives. The relative performance of these families depends on the calculation, the desired accuracy, and the integral algorithm; practical advice on the use of general contractions, including `RIJK/CONV`, is given in {ref}`sec:essentials.basisset.builtin.ano.efficient`.

For scalar-relativistic calculations, the orbital basis and Hamiltonian should be chosen consistently. For example:

```orcainput
! RHF X2C EP-VTZ-X2C RIJK AutoAux TightSCF
* xyz 0 1
O  0.000000  0.000000  0.000000
H  0.000000  0.757160  0.586260
H  0.000000 -0.757160  0.586260
*
```

The `AutoAux` keyword generates auxiliary fitting bases for the selected orbital basis. Dedicated optimized `AuxJ`, `AuxJK`, or `AuxC` fitting sets do not exist for every member of these families. When using RI-JK or a correlated method, the fitting basis should be sufficiently large for the intended accuracy, and the actual basis selection can be checked with `!PrintBasis`. For [RIJK-MP2](sec:modelchemistries.mp2), using a sufficiently accurate identical `AuxC` and `AuxJK` basis can permit the reuse of RI intermediates in analytical gradients.

```{index} Miscellaneous Basis Sets
```
(sec:essentials.basisset.builtin.misc)=
### Miscellaneous and Specialized Basis Sets

A list of further available specialized and miscellaneous basis sets is given in {numref}`tab:essentials.basisset.builtin.misc`.

:::{tabularcolumns} \Y{0.2}\Y{0.15}\Y{0.25}\Y{0.4}
:::

(tab:essentials.basisset.builtin.misc)=
:::{flat-table} Collection of available miscellaneous and specialized basis sets.
:header-rows: 1
:class:  footnotesize

* - Basis Set
  - Elem.
  - ECP
  - Comment

* - `D95`
  - H, Li, B--Ne, Al--Cl
  - \--
  - Dunning's double-$\zeta$ basis set
* - `D95p`
  - H, Li, B--Ne, Al--Cl
  - \--
  - Polarized version of `D95`
* - `EPR-II`
  - H, B--F
  - \--
  - Barone's double-$\zeta$ basis set for EPR calculations
* - `EPR-III`
  - H, B--F
  - \--
  - Barone's triple-$\zeta$ basis set for EPR calculations
* - `IGLO-II`
  - H, B--F, Al--Cl
  - \--
  - Kutzelnigg's basis set for NMR and EPR calculations.
* - `IGLO-III`
  - H, B--F, Al--Cl
  - \--
  - Kutzelnigg's larger basis set for NMR and EPR calculations.
* - `UGBS`
  - H--Th, Pu--Am, Cf--Lr
  - \--
  - Universal Gaussian basis set.
* - `CP`
  - Sc--Zn
  - \--
  -
* - `CP(PPP)`
  - Sc--Zn
  - \--
  -
* - `Wachters+f`
  - Sc--Cu
  - \--
  -
* - `W1-mtsmall`
  - H--Ar
  - \--
  - W1 theory basis set
* - `W1-DZ`
  - H--Ar
  - \--
  - W1 theory basis set
* - `W1-TZ`
  - H--Ar
  - \--
  - W1 theory basis set
* - `W1-QZ`
  - H--Ar
  - \--
  - W1 theory basis set
* - `W1-Opt`
  - H--Ar
  - \--
  - W1 theory basis set
* - `MINI`
  - H--Ca
  - \--
  - Huzinaga’s minimal basis set.
* - `MINIS`
  - H--Ca
  - \--
  - Scaled version of the MINI
* - `MIDI`
  - H--Na, Al--K
  - \--
  - Huzinaga's valence double-$\zeta$ basis set
* - `MINIX`
  - H--Lr
  - `def-ECP` (Rb--Lr)
  - Combination of small basis sets by Grimme (see {numref}`tab:modelchemistries.3cmethods.minix`). Used in [HF-3c](sec:modelchemistries.3cmethods.hf3c).
* - `qavg-vSZPs`
  - H--La, Hf--Rn
  - `q-vSZP-ECP` (Li--La, Hf--Rn)
  - Polarized, minimal Gaussian basis set by Grimme et al. Non-adaptive variant.{cite}`grimme2026qvszp`
* - `def2-mSVP`
  - H--Lr
  - `def2-ECP` (Rb--Rn), `def-ECP` (Fr--Lr)
  - Used in [PBEh-3c](sec:modelchemistries.3cmethods.pbeh3c) and [B3LYP-3c](sec:modelchemistries.3cmethods.b3lyp3c)
* - `def2-mTZVP`
  - H--Lr
  - `def2-ECP` (Rb--Rn), `def-ECP` (Fr--Lr)
  - Used in [B97-3c](sec:modelchemistries.3cmethods.b973c)
* - `def2-mTZVPP`
  - H--Lr
  - `def2-ECP` (Rb--Rn), `def-ECP` (Fr--Lr)
  - Used in [r²SCAN-3c](sec:modelchemistries.3cmethods.r2scan3c)
* - `vDZP`
  - H--Rn
  - `vDZP-ECP` (B--Rn)
  - Molecule-optimized polarized valence double-$\zeta$ basis set by Grimme et al. Used in [$\omega$B97X-3c](sec:modelchemistries.3cmethods.wb97x3c).{cite}`grimme2022wb97x3c`
* - `MP-SVP`
  - H--Rn
  - `def2-ECP` (Rb--Rn)
  - def2-SVP basis set modified for MP calculations by Adamo and co-workers.{cite}`adamo2025mpsvp`
* - `DH-SVPD`
  - H--Rn
  - `def2-ECP` (Rb--Rn)
  - def2-SVPD basis set modified for [double-hybrid](sec:modelchemistries.dft.doublehybriddft) calculations of weak non-covalent systems by Adamo and co-workers.{cite}`adamo2019dhsvpd`
* - `lcecp-0-SV(P)`
  - La--Yb
  - `lcecp-0` (La--Yb)
  - Large-core ECP basis sets for the lanthanides by Weigend and co-workers.{cite}`weigend2026lcecp`
* - `lcecp-0-SVP`
  - La--Yb
  - `lcecp-0` (La--Yb)
  -
* - `lcecp-0-TZVP`
  - La--Yb
  - `lcecp-0` (La--Yb)
  -
* - `lcecp-0-TZVPP`
  - La--Yb
  - `lcecp-0` (La--Yb)
  -
* - `lcecp-0-QZVP`
  - La--Yb
  - `lcecp-0` (La--Yb)
  -
* - `lcecp-0-QZVPP`
  - La--Yb
  - `lcecp-0` (La--Yb)
  -
* - `lcecp-1-SV(P)`
  - La--Lu
  - `lcecp-1` (La--Lu)
  - Large-core ECP basis sets for the lanthanides by Weigend and co-workers.{cite}`weigend2026lcecp`
* - `lcecp-1-SVP`
  - La--Lu
  - `lcecp-1` (La--Lu)
  -
* - `lcecp-1-TZVP`
  - La--Lu
  - `lcecp-1` (La--Lu)
  -
* - `lcecp-1-TZVPP`
  - La--Lu
  - `lcecp-1` (La--Lu)
  -
* - `lcecp-1-QZVP`
  - La--Lu
  - `lcecp-1` (La--Lu)
  -
* - `lcecp-1-QZVPP`
  - La--Lu
  - `lcecp-1` (La--Lu)
  -
* - `lcecp-2-SV(P)`
  - Ce--Nd, Tb--Dy
  - `lcecp-2` (Ce--Nd, Tb--Dy)
  - Large-core ECP basis sets for the lanthanides by Weigend and co-workers.{cite}`weigend2026lcecp`
* - `lcecp-2-SVP`
  - Ce--Nd, Tb--Dy
  - `lcecp-2` (Ce--Nd, Tb--Dy)
  -
* - `lcecp-2-TZVP`
  - Ce--Nd, Tb--Dy
  - `lcecp-2` (Ce--Nd, Tb--Dy)
  -
* - `lcecp-2-TZVPP`
  - Ce--Nd, Tb--Dy
  - `lcecp-2` (Ce--Nd, Tb--Dy)
  -
* - `lcecp-2-QZVP`
  - Ce--Nd, Tb--Dy
  - `lcecp-2` (Ce--Nd, Tb--Dy)
  -
* - `lcecp-2-QZVPP`
  - Ce--Nd, Tb--Dy
  - `lcecp-2` (Ce--Nd, Tb--Dy)
  -
:::

```{index} Relativistic Basis Sets
```
(sec:essentials.basisset.builtin.rel)=
## Relativistic Basis Sets

Scalar-relativistic calculations with the [DKH](sec:essentials.relativistic.dkh),
[ZORA](sec:essentials.relativistic.zora) or [X2C](sec:essentials.relativistic.x2c)
approaches typically require specifically optimized or recontracted basis sets --
see {ref}`sec:essentials.relativistic.basissets` for details.
ORCA provides various suitable basis sets for such calculations like the recontracted
[Karlsruhe](sec:essentials.basisset.builtin.rel.def2),
the [SARC](sec:essentials.basisset.builtin.rel.sarc),
and [SARC2](sec:essentials.basisset.builtin.rel.sarc2),
and various optimized all-electron [correlation-consistent](sec:essentials.basisset.builtin.rel.cc) basis sets.
Suitable auxiliary basis options like `SARC/J` or `AutoAux`
can be found in {numref}`sec:essentials.basisset.aux`.

```{index} DKH Basis Sets, ZORA Basis Sets
```
(sec:essentials.basisset.builtin.rel.ahlrichs)=
### Recontracted Ahlrichs Basis Sets

A list of available relativistically recontracted variants of the original Ahlrichs basis sets is given in {numref}`tab:essentials.basisset.builtin.rel.ahlrichs`. Refer to the section {ref}`sec:essentials.basisset.builtin.ahlrichs` for the origin of the legacy definitions with the prefix "`old-`".

:::{tabularcolumns} \Y{0.2}\Y{0.1}\Y{0.2}\Y{0.5}
:::
(tab:essentials.basisset.builtin.rel.ahlrichs)=
:::{flat-table} Relativistically recontracted Ahlrichs basis sets. RH = relativistic Hamiltonian.
:header-rows: 1
:class:  footnotesize

* - Basis Set
  - Elem.
  - RH
  - Comment

* - `DKH-SV(P)`
  - H–Kr
  - DKH2
  -
* - `DKH-SVP`
  - H–Kr
  - DKH2
  -
* - `DKH-TZV(P)`
  - H–Kr
  - DKH2
  -
* - `DKH-TZVP`
  - H–Kr
  - DKH2
  -
* - `DKH-TZVPP`
  - H–Kr
  - DKH2
  -
* - `DKH-QZVP`
  - H–Kr
  - DKH2
  -
* - `DKH-QZVPP`
  - H–Kr
  - DKH2
  -
* - `ZORA-SV(P)`
  - H–Kr
  - ZORA
  -
* - `ZORA-SVP`
  - H–Kr
  - ZORA
  -
* - `ZORA-TZV(P)`
  - H–Kr
  - ZORA
  -
* - `ZORA-TZVP`
  - H–Kr
  - ZORA
  -
* - `ZORA-TZVPP`
  - H–Kr
  - ZORA
  -
* - `ZORA-QZVP`
  - H–Kr
  - ZORA
  -
* - `ZORA-QZVPP`
  - H–Kr
  - ZORA
  -
* - *Legacy definitions (not recommended!)*
* - `old-DKH-SV(P)`
  - H--I
  - DKH2
  -
* - `old-DKH-SVP`
  - H--I
  - DKH2
  -
* - `old-DKH-TZV(P)`
  - H--I
  - DKH2
  -
* - `old-DKH-TZVP`
  - H--I
  - DKH2
  -
* - `old-DKH-TZVPP`
  - H--I
  - DKH2
  -
* - `old-ZORA-SV(P)`
  - H--I
  - ZORA
  -
* - `old-ZORA-SVP`
  - H--I
  - ZORA
  -
* - `old-ZORA-TZV(P)`
  - H--I
  - ZORA
  -
* - `old-ZORA-TZVP`
  - H--I
  - ZORA
  -
* - `old-ZORA-TZVPP`
  - H--I
  - ZORA
  -
:::

```{index} Recontracted def2 Basis Sets
```
(sec:essentials.basisset.builtin.rel.def2)=
### Recontracted Karlsruhe def2 Basis Sets

A list of available adapted [DKH](sec:essentials.relativistic.dkh) and [ZORA](sec:essentials.relativistic.zora) versions of the def2 basis sets (i.e., for the all-electron def2 basis sets) is given in {numref}`tab:essentials.basisset.builtin.rel.def2`. These basis sets retain the original def2 exponents but have only one contracted function per angular momentum (and hence are somewhat larger), with contraction coefficients suitable for the respective scalar relativistic Hamiltonian. These basis sets can be combined with the [SARC](sec:essentials.basisset.builtin.rel.sarc) and [SARC2](sec:essentials.basisset.builtin.rel.sarc2) basis sets for the heavier elements.

:::{tabularcolumns} \Y{0.4}\Y{0.2}\Y{0.2}\Y{0.2}
:::
(tab:essentials.basisset.builtin.rel.def2)=
:::{flat-table} Relativistically recontracted Karlsruhe basis sets. RH = relativistic Hamiltonian.
:header-rows: 1
:class:  footnotesize

* - Basis Set
  - Elem.
  - RH
  - Comment

* - `DKH-def2-SVP`
  - H--Kr
  - DKH2
  -
* - `DKH-def2-SV(P)`
  - H--Kr
  - DKH2
  -
* - `DKH-def2-TZVP`
  - H--Kr
  - DKH2
  -
* - `DKH-def2-TZVP(-f)`
  - H--Kr
  - DKH2
  -
* - `DKH-def2-TZVPP`
  - H--Kr
  - DKH2
  -
* - `DKH-def2-QZVPP`
  - H--Kr
  - DKH2
  -
* - `ZORA-def2-SVP`
  - H--Kr
  - ZORA
  -
* - `ZORA-def2-SV(P)`
  - H--Kr
  - ZORA
  -
* - `ZORA-def2-TZVP`
  - H--Kr
  - ZORA
  -
* - `ZORA-def2-TZVP(-f)`
  - H--Kr
  - ZORA
  -
* - `ZORA-def2-TZVPP`
  - H--Kr
  - ZORA
  -
* - `ZORA-def2-QZVPP`
  - H--Kr
  - ZORA
  -
* - *Minimally augmented* (scheme by Truhlar et al.{cite}`Zheng:2010iz`)
* - `ma-DKH-def2-SVP`
  - H--Kr
  - DKH2
  -
* - `ma-DKH-def2-SV(P)`
  - H--Kr
  - DKH2
  -
* - `ma-DKH-def2-TZVP`
  - H--Kr
  - DKH2
  -
* - `ma-DKH-def2-TZVP(-f)`
  - H--Kr
  - DKH2
  -
* - `ma-DKH-def2-TZVPP`
  - H--Kr
  - DKH2
  -
* - `ma-DKH-def2-QZVPP`
  - H--Kr
  - DKH2
  -
* - `ma-ZORA-def2-SVP`
  - H--Kr
  - ZORA
  -
* - `ma-ZORA-def2-SV(P)`
  - H--Kr
  - ZORA
  -
* - `ma-ZORA-def2-TZVP`
  - H--Kr
  - ZORA
  -
* - `ma-ZORA-def2-TZVP(-f)`
  - H--Kr
  - ZORA
  -
* - `ma-ZORA-def2-TZVPP`
  - H--Kr
  - ZORA
  -
* - `ma-ZORA-def2-QZVPP`
  - H--Kr
  - ZORA
  -
:::

```{index} SARC Basis Sets
```
(sec:essentials.basisset.builtin.rel.sarc)=
### SARC Basis Sets

Segmented all-electron relativistically contracted (SARC) basis sets for use with the DKH2 and ZORA Hamiltonians.{cite}`Pantazis2008,Buehl2008,Pantazis2009,Pantazis2011,Pantazis2012,Rolfes2020` A list of available SARC basis sets is given in {numref}`tab:essentials.basisset.builtin.rel.sarc`.

:::{tip}
Specifically for wavefunction-based calculations of lanthanide systems we recommend the more heavily polarized [SARC2 basis sets](sec:essentials.basisset.builtin.rel.sarc)
{cite}`aravenaSARC2`.
:::

:::{tabularcolumns} \Y{0.2}\Y{0.1}\Y{0.2}\Y{0.5}
:::
(tab:essentials.basisset.builtin.rel.sarc)=
:::{flat-table} Relativistic SARC basis sets. RH = relativistic Hamiltonian.
:header-rows: 1
:class:  footnotesize

* - Basis Set
  - Elem.
  - RH
  - Comment
* - `SARC-DKH-SVP`
  - Hf--Hg
  - DKH2
  -
* - `SARC-DKH-TZVP`
  - Rb--Rn, Ac--Lr
  - DKH2
  -
* - `SARC-DKH-TZVPP`
  - Rb--Rn, Ac--Lr
  - DKH2
  -
* - `SARC-ZORA-SVP`
  - Hf--Hg
  - ZORA
  -
* - `SARC-ZORA-TZVP`
  - Rb--Rn, Ac--Lr
  - ZORA
  -
* - `SARC-ZORA-TZVPP`
  - Rb--Rn, Ac--Lr
  - ZORA
  -
:::

:::{note}
*SARC/J is the general-purpose Coulomb-fitting auxiliary for all SARC orbital basis sets.*
:::

```{index} SARC2 Basis Sets
```
(sec:essentials.basisset.builtin.rel.sarc2)=
### SARC2 Basis Sets

SARC basis sets of valence quadruple-zeta quality for lanthanides, with NEVPT2-optimized (3g2h) polarization functions (SARC2).{cite}`aravenaSARC2` Suitable for accurate calculations using correlated wavefunction methods. A list of available SARC2 basis sets is given in {numref}`tab:essentials.basisset.builtin.rel.sarc2`.

:::{tabularcolumns} \Y{0.2}\Y{0.1}\Y{0.2}\Y{0.5}
:::
(tab:essentials.basisset.builtin.rel.sarc2)=
:::{flat-table} Relativistic SARC2 basis sets. RH = relativistic Hamiltonian.
:header-rows: 1
:class:  footnotesize

* - Basis Set
  - Elem.
  - ECP
  - Comment

* - `SARC2-DKH-QZV`
  - La--Lu
  - DKH2
  -
* - `SARC2-DKH-QZVP`
  - La--Lu
  - DKH2
  -
* - `SARC2-ZORA-QZV`
  - La--Lu
  - ZORA
  -
* - `SARC2-ZORA-QZVP`
  - La--Lu
  - ZORA
  -
:::

:::{note}
Each basis set has a large dedicated /JK auxiliary basis set for simultaneous Coulomb and exchange fitting (cf. {numref}`tab:essentials.basisset.aux.auxjk`).
:::

```{index} x2c Basis Sets
```
(sec:essentials.basisset.builtin.rel.karlsruhex2c)=
### Karlsruhe x2c Basis Sets

For calculations with the X2C Hamiltonian, all-electron basis sets up to Rn are available.{cite}`Weigend2017-x2c-XVP` The "-s" variants, e.g. `x2c-TZVPall-s`, are augmented with additional tight functions for NMR shielding calculations.{cite}`Weigend2019-x2c-XVP-s` The "-2c" variants, e.g. `x2c-TZVPall-2c`, are intended for two-component calculations including spin-orbit coupling (**Note that two-component calculations are not implemented in *ORCA***). A list of available basis sets of this family is given in {numref}`tab:essentials.basisset.builtin.rel.karlsruhex2c`.

:::{tip}
The `x2c/J` and `AutoAux` auxiliary basis set options can be used for these basis sets.
:::

:::{tabularcolumns} \Y{0.2}\Y{0.1}\Y{0.2}\Y{0.5}
:::
(tab:essentials.basisset.builtin.rel.karlsruhex2c)=
:::{flat-table} Karlsruhe basis sets optimized for the x2c Hamiltonian.{cite}`Weigend2017-x2c-XVP` RH = relativistic Hamiltonian.
:header-rows: 1
:class:  footnotesize

* - Basis Set
  - Elem.
  - RH
  - Comment
* - `x2c-SV(P)all`
  - H--Rn
  - X2C
  -
* - `x2c-SVPall`
  - H--Rn
  - X2C
  -
* - `x2c-TZVPall`
  - H--Rn
  - X2C
  -
* - `x2c-TZVPPall`
  - H--Rn
  - X2C
  -
* - `x2c-QZVPall`
  - H--Rn
  - X2C
  -
* - `x2c-QZVPPall`
  - H--Rn
  - X2C
  -
* - *NMR shielding optimized*{cite}`Weigend2019-x2c-XVP-s`
* - `x2c-SV(P)all-s`
  - H--Rn
  - X2C
  -
* - `x2c-SVPall-s`
  - H--Rn
  - X2C
  -
* - `x2c-TZVPall-s`
  - H--Rn
  - X2C
  -
* - `x2c-TZVPPall-s`
  - H--Rn
  - X2C
  -
* - `x2c-QZVPall-s`
  - H--Rn
  - X2C
  -
* - `x2c-QZVPPall-s`
  - H--Rn
  - X2C
  -
* - *Two-component variants* (no matching Hamiltonian yet!)
* - `x2c-SV(P)all-2c`
  - H--Rn
  - SO-X2C
  -
* - `x2c-SVPall-2c`
  - H--Rn
  - SO-X2C
  -
* - `x2c-TZVPall-2c`
  - H--Rn
  - SO-X2C
  -
* - `x2c-TZVPPall-2c`
  - H--Rn
  - SO-X2C
  -
* - `x2c-QZVPall-2c`
  - H--Rn
  - SO-X2C
  -
* - `x2c-QZVPPall-2c`
  - H--Rn
  - SO-X2C
  -
* - `x2c-QZVPall-2c-s`
  - H--Rn
  - SO-X2C
  -
* - `x2c-QZVPPall-2c-s`
  - H--Rn
  - SO-X2C
  -
:::

```{index} Relativistic Sapporo Basis Sets
```
(sec:essentials.basisset.builtin.rel.sapporo)=
### Relativistic Sapporo Basis Sets

A list of relativistic variants of the [Sapporo basis sets](sec:essentials.basisset.builtin.sapporo) that were optimized for the DKH3 Hamiltonian and finite nucleus are given in
{numref}`tab:essentials.basisset.builtin.rel.sapporo`.

:::{tabularcolumns} \Y{0.3}\Y{0.1}\Y{0.1}\Y{0.5}
:::
(tab:essentials.basisset.builtin.rel.sapporo)=
:::{flat-table} Relativistic Sapporo basis sets. RH = relativistic Hamiltonian.
:header-rows: 1
:class:  footnotesize

* - Basis Set
  - Elem.
  - RH
  - Comment

* - `Sapporo-DKH3-DZP-2012`
  - K--Rn
  - DKH3
  - Optimized for DKH3 and finite nucleus
* - `Sapporo-DKH3-TZP-2012`
  - K--Rn
  - DKH3
  -
* - `Sapporo-DKH3-QZP-2012`
  - K--Rn
  - DKH3
  -
:::

```{index} Relativistic CC Basis Sets
```
(sec:essentials.basisset.builtin.rel.cc)=
### Relativistic Correlation-Consistent Basis Sets

A list of relativistic variants of the [correlation-consistent basis sets](sec:essentials.basisset.builtin.cc) is given in {numref}`tab:essentials.basisset.builtin.rel.cc`.

:::{tabularcolumns} \Y{0.2}\Y{0.2}\Y{0.1}\Y{0.5}
:::
(tab:essentials.basisset.builtin.rel.cc)=
:::{flat-table} Relativistic correlation-consistent basis sets. RH = relativistic Hamiltonian.
:header-rows: 1
:class:  footnotesize

* - Basis Set
  - Elem.
  - RH
  - Comment

* - {cspan}`3` *DKH*

* - `cc-pVDZ-DK`
  - H--Ar, Sc--Kr
  - DKH2
  -
* - `cc-pVTZ-DK`
  - H--Ar, Sc--Kr, Y--Xe, Hf--Rn
  - DKH2
  -
* - `cc-pVQZ-DK`
  - H--Ar, Sc--Kr, In--Xe, Tl--Rn
  - DKH2
  -
* - `cc-pV5Z-DK`
  - H--Ar, Sc--Kr
  - DKH2
  -
* - `cc-pVDZ-DK3`
  - Cs--Lu, Fr--Lr
  - DKH3
  - For use with 3rd-order DKH
* - `cc-pVTZ-DK3`
  - In--Xe, Cs--Lu, Tl--Rn, Fr--Lr
  - DKH3
  -
* - `cc-pVQZ-DK3`
  - In--Xe, Cs--Lu, Tl--Rn, Fr--Lr
  - DKH3
  -
* - `aug-cc-pVDZ-DK`
  - H--Ar, Sc--Kr
  - DKH2
  - `cc-pVDZ-DK` augmented by diffuse functions
* - `aug-cc-pVTZ-DK`
  - H--Ar, Sc--Kr, Y--Xe, Hf--Rn
  - DKH2
  - `cc-pVTZ-DK` augmented by diffuse functions
* - `aug-cc-pVQZ-DK`
  - H--Ar, Sc--Kr, In--Xe, Tl--Rn
  - DKH2
  - `cc-pVQZ-DK` augmented by diffuse functions
* - `aug-cc-pV5Z-DK`
  - H--Ar, Sc--Kr
  - DKH2
  - `cc-pV5Z-DK` augmented by diffuse functions
* - `cc-pwCVDZ-DK`
  - H--Be, Na--Mg, Ca--Zn
  - DKH2
  - Equals `cc-pVDZ-DK` for H and He
* - `cc-pwCVTZ-DK`
  - H--Be, Na--Mg, Ca--Zn, Y--Xe, Hf--Rn
  - DKH2
  - Equals `cc-pVTZ-DK` for H and He
* - `cc-pwCVQZ-DK`
  - H--Be, Na--Mg, Ca--Zn, In--Xe, Tl--Rn
  - DKH2
  - Equals `cc-pVQZ-DK` for H and He
* - `cc-pwCV5Z-DK`
  - H--Be, Na--Mg, Ca--Zn
  - DKH2
  - Equals `cc-pV5Z-DK` for H and He
* - `cc-pwCVDZ-DK3`
  - U
  - DKH3
  -
* - `cc-pwCVTZ-DK3`
  - U
  - DKH3
  -
* - `cc-pwCVQZ-DK3`
  - U
  - DKH3
  -
* - `aug-cc-pwCVDZ-DK`
  - H--Be, Na--Mg, Sc--Zn
  - DKH2
  - `cc-pwCVDZ-DK` augmented by diffuse functions, equals `aug-cc-pVDZ-DK` for H and He
* - `aug-cc-pwCVTZ-DK`
  - H--Be, Na--Mg, Sc--Zn, Y--Xe, Hf--Rn
  - DKH2
  - `cc-pwCVTZ-DK` augmented by diffuse functions, equals `aug-cc-pVTZ-DK` for H and He
* - `aug-cc-pwCVQZ-DK`
  - H--Be, Na--Mg, Sc--Zn, In--Xe, Tl--Rn
  - DKH2
  - `cc-pwCVQZ-DK` augmented by diffuse functions, equals `aug-cc-pVQZ-DK` for H and He
* - `aug-cc-pwCV5Z-DK`
  - H--Be, Na--Mg, Sc--Zn
  - DKH2
  - `cc-pwCV5Z-DK` augmented by diffuse functions, equals `aug-cc-pV5Z-DK` for H and He

* - {cspan}`3` *X2C*

* - `cc-pVDZ-X2C`
  - K, Ca, Rb, Sr, Cs, Ba, Fr, Ra, La-Lu, Ac-Lr
  - X2C
  - For use with X2C
* - `cc-pVTZ-X2C`
  - K, Ca, Rb, Sr, Cs, Ba, Fr, Ra, La-Lu, Ac-Lr
  - X2C
  - For use with X2C
* - `cc-pVQZ-X2C`
  - K, Ca, Rb, Sr, Cs, Ba, Fr, Ra, La-Lu, Ac-Lr
  - X2C
  - For use with X2C
:::

```{index} Relativistic ANO Basis Sets
```
(sec:essentials.basisset.builtin.rel.ano)=
### Relativistically Contracted ANO Basis Sets

The relativistic contracted ANO basis sets of Roos and coworkers were developed for the DKH2 Hamiltonian. The full list is given in {numref}`tab:essentials.basisset.builtin.rel.ano`.

:::{tabularcolumns} \Y{0.2}\Y{0.1}\Y{0.2}\Y{0.5}
:::
(tab:essentials.basisset.builtin.rel.ano)=
:::{flat-table} Relativistic contracted ANO basis sets. RH = relativistic Hamiltonian.
:header-rows: 1
:class:  footnotesize

* - Basis Set
  - Elem.
  - RH
  - Comment

* - `ANO-RCC-Full`
  - H--Cm
  - DKH2
  - Complete ANO-RCC basis sets.
* - `ANO-RCC-DZP`
  - H--Cm
  - DKH2
  - Double-$\zeta$ contraction of `ANO-RCC-Full`.
* - `ANO-RCC-TZP`
  - H--Cm
  - DKH2
  - Triple-$\zeta$ contraction of `ANO-RCC-Full`.
* - `ANO-RCC-QZP`
  - H--Cm
  - DKH2
  - Quadruple-$\zeta$ contraction of `ANO-RCC-Full`.
:::


(sec:essentials.basisset.aux)=
## Auxiliary Basis Sets
```{index} Auxiliary Basis Sets
```

[Resolution-of-the-idendity (RI)](sec:essentials.ri) techniques can be used to speed up various types of calculations. Any RI method requires the definition of a reasonable auxiliary basis set in addition to the chosen [orbital basis set](sec:essentials.basisset.builtin). ORCA provides various built-in auxiliary basis set options for [`AuxJ`](tab:essentials.basisset.aux.auxj), [`AuxJK`](tab:essentials.basisset.aux.auxjk), [`AuxC`](tab:essentials.basisset.aux.auxc), and [`CABS`](tab:essentials.basisset.aux.cabs) and an automatic auxiliary basis set generation called [AutoAux](sec:essentials.basisset.aux.autoaux). Auxiliary basis sets can further be read from external files as described in {numref}`sec:essentials.basisset.file`.

:::{note}
The distinction beweeen `AuxJ`, `AuxJK`, `AuxC`, and `CABS`, as well as how to correctly assign them, is [explained above](par:essentials.basisset.basicusage.aux).
:::

```{index} AuxJ
```
(sec:essentials.basisset.aux.auxj)=
### Coulomb-fitting auxiliary basis sets (`AuxJ`)

The auxiliary basis sets listed in {numref}`tab:essentials.basisset.aux.auxj` are suited for the [RI-J](sec:essentials.ri.rij), [RIJDX/RIJONX](sec:essentials.ri.rijonx), and [RIJCOSX](sec:essentials.ri.rijcosx) approximations.

:::{tabularcolumns} \Y{0.25}\Y{0.25}\Y{0.5}
:::
(tab:essentials.basisset.aux.auxj)=
:::{flat-table} Available Coulomb-fitting auxiliary basis sets.
:header-rows: 1
:class:  footnotesize

* - Keyword
  - Elements
  - Comment
* - `def2/J`
  - H--Lr
  - Weigend's "universal" Coulomb-fitting basis suitable for all [def2](sec:essentials.basisset.builtin.def2) and [def](sec:essentials.basisset.builtin.ahlrichs) type basis sets. Assumes the use of ECPs beyond Kr (do not use with DKH/ZORA/X2C).
* - `def2-mTZVP/J`
  - H--Lr
  -
* - `def2-mTZVPP/J`
  - H--Lr
  -
* - `x2c/J`
  - H--Rn
  - Weigend's Coulomb-fitting basis for the all-electron
    [x2c-XVPall](sec:essentials.basisset.builtin.rel.karlsruhex2c) basis sets
* - `SARC/J`
  - H--Rn, Ac--Lr
  - General-purpose Coulomb-fitting basis set for all-electron calculations. Consists of the decontracted def2/J up to Kr and of our own auxiliary basis sets for the rest of the periodic table. Appropriate for use in DKH or ZORA calculations with the [recontracted versions of the all-electron def2](sec:essentials.basisset.builtin.rel.def2) basis sets (up to Kr) and the [SARC](sec:essentials.basisset.builtin.rel.sarc) basis sets for the heavier elements.
:::

```{index} AuxJK
```
(sec:essentials.basisset.aux.auxjk)=
### Coulomb- and exchange-fitting auxiliary basis sets (`AuxJK`)

The auxiliary basis sets listed in {numref}`tab:essentials.basisset.aux.auxjk` are optimized for the [RI-JK](sec:essentials.ri.rijk) approximation. They can safely be used for [RI-J](sec:essentials.ri.rij), [RIJDX/RIJONX](sec:essentials.ri.rijonx), or [RIJCOSX](sec:essentials.ri.rijcosx), but in that case they must be assigned to `AuxJ` via the `%basis` block.

:::{tabularcolumns} \Y{0.25}\Y{0.25}\Y{0.5}
:::
(tab:essentials.basisset.aux.auxjk)=
:::{flat-table} Available Coulomb- and exchange-fitting auxiliary basis sets.
:header-rows: 1
:class:  footnotesize

* - Keyword
  - Elements
  - Comment
* - `def2/JK`
  - H--Rn
  - Coulomb+Exchange fitting for all
    [def2](sec:essentials.basisset.builtin.def2) basis sets
* - `def2/JKsmall`
  - H--Ra, Th--Lr
  - reduced version of `def2/JK`
* - `cc-pVTZ/JK`
  - H, B--F, Al--Cl, Ga--Br
  - {rspan}`2` For use with the respective cc-pV$n$Z orbital basis
* - `cc-pVQZ/JK`
  - H, B--F, Al--Cl, Ga--Br
* - `cc-pV5Z/JK`
  - H, B--F, Al--Cl, Ga--Br
* - `aug-cc-pVTZ/JK`
  - H, B--F, Al--Cl, Ga--Br
  - {rspan}`2` For use with the respective aug-cc-pV$n$Z orbital basis
* - `aug-cc-pVQZ/JK`
  - H, B--F, Al--Cl, Ga--Br
* - `aug-cc-pV5Z/JK`
  - H, B--F, Al--Cl, Ga--Br
* - `SARC2-DKH-QZV/JK`
  - La--Lu
  -
* - `SARC2-DKH-QZVP/JK`
  - La--Lu
  -
* - `SARC2-ZORA-QZV/JK`
  - La--Lu
  -
* - `SARC2-ZORA-QZVP/JK`
  - La--Lu
  -
:::

```{index} AuxC
```
(sec:essentials.basisset.aux.auxc)=
### Auxiliary basis sets for correlated methods (`AuxC`)

The available auxiliary basis sets suitable for post-(CAS)SCF dynamical electron correlation methods are listed in {numref}`tab:essentials.basisset.aux.auxc`.

:::{tabularcolumns} \Y{0.25}\Y{0.25}\Y{0.5}
:::
(tab:essentials.basisset.aux.auxc)=
:::{flat-table} Available auxiliary basis sets for correlated methods.
:header-rows: 1
:class:  footnotesize

* - Keyword
  - Elements
  - Comment
* - `def2-SVP/C`
  - H--Rn
  - {rspan}`7` For use with the respective def2 orbital basis
* - `def2-TZVP/C`
  - H--Rn
* - `def2-TZVPP/C`
  - H--Rn
* - `def2-QZVPP/C`
  - H--Rn
* - `def2-SVPD/C`
  - H--La, Hf--Rn
* - `def2-TZVPD/C`
  - H--La, Hf--Rn
* - `def2-TZVPPD/C`
  - H--La, Hf--Rn
* - `def2-QZVPPD/C`
  - H--La, Hf--Rn
* - `cc-pVDZ/C`
  - H--Ar, Ga--Kr
  - {rspan}`4` For use with the respective cc-pV$n$Z orbital basis
* - `cc-pVTZ/C`
  - H--Ar, Sc--Kr
* - `cc-pVQZ/C`
  - H--Ar, Sc--Kr
* - `cc-pV5Z/C`
  - H--Ar, Ga--Kr
* - `cc-pV6Z/C`
  - H--He, B--Ne, Al--Ar
* - `aug-cc-pVDZ/C`
  - H--He, Be--Ne, Mg--Ar, Ga--Kr
  - {rspan}`4` For use with the respective aug-cc-pV$n$Z orbital basis
* - `aug-cc-pVTZ/C`
  - H--He, Be--Ne, Mg--Ar, Sc--Kr
* - `aug-cc-pVQZ/C`
  - H--He, Be--Ne, Mg--Ar, Sc--Kr
* - `aug-cc-pV5Z/C`
  - H--Ne, Al--Ar, Ga--Kr
* - `aug-cc-pV6Z/C`
  - H--He, B--Ne, Al--Ar
* - `cc-pwCVDZ/C`
  - H--He, B--Ne, Al--Ar, Ga--Kr
  - {rspan}`3` For use with the respective cc-pwCV$n$Z orbital basis, equals `cc-pV$n$Z/C` for H and He
* - `cc-pwCVTZ/C`
  - H--He, B--Ne, Al--Ar, Sc--Kr
* - `cc-pwCVQZ/C`
  - H--He, B--Ne, Al--Ar, Ga--Kr
* - `cc-pwCV5Z/C`
  - H--Ne, Al--Ar
* - `aug-cc-pwCVDZ/C`
  - H--He, B--Ne, Al--Ar, Ga--Kr
  - {rspan}`3` For use with the respective aug-cc-pwCV$n$Z orbital basis, equals `aug-cc-pV$n$Z/C` for H and He
* - `aug-cc-pwCVTZ/C`
  - H--He, B--Ne, Al--Ar, Sc--Kr
* - `aug-cc-pwCVQZ/C`
  - H--He, B--Ne, Al--Ar, Ga--Kr
* - `aug-cc-pwCV5Z/C`
  - H--Ne, Al--Ar
* - `cc-pVDZ-PP/C`
  - Cu--Kr, Y--Xe, Hf--Rn
  - {rspan}`2` For use with the respective cc-pV$n$Z-PP orbital basis
* - `cc-pVTZ-PP/C`
  - Cu--Kr, Y--Xe, Hf--Rn
* - `cc-pVQZ-PP/C`
  - Cu--Kr, Y--Xe, Hf--Rn
* - `aug-cc-pVDZ-PP/C`
  - Cu--Kr, Y--Xe, Hf--Rn
  - {rspan}`2` For use with the respective aug-cc-pV$n$Z-PP orbital basis
* - `aug-cc-pVTZ-PP/C`
  - Cu--Kr, Y--Xe, Hf--Rn
* - `aug-cc-pVQZ-PP/C`
  - Cu--Kr, Y--Xe, Hf--Rn
* - `cc-pwCVDZ-PP/C`
  - Cu--Kr, Y--Xe, Hf--Rn
  - {rspan}`2` For use with the respective cc-pwCV$n$Z-PP orbital basis
* - `cc-pwCVTZ-PP/C`
  - Cu--Kr, Y--Xe, Hf--Rn
* - `cc-pwCVQZ-PP/C`
  - Cu--Kr, Y--Xe, Hf--Rn
* - `aug-cc-pwCVDZ-PP/C`
  - Cu--Kr, Y--Xe, Hf--Rn
  - {rspan}`2` For use with the respective aug-cc-pwCV$n$Z-PP orbital basis
* - `aug-cc-pwCVTZ-PP/C`
  - Cu--Kr, Y--Xe, Hf--Rn
* - `aug-cc-pwCVQZ-PP/C`
  - Cu--Kr, Y--Xe, Hf--Rn
* - `cc-pVDZ-F12-MP2Fit`
  - H--Ar
  - {rspan}`2` For use with the respective cc-pV$n$Z-F12 orbital basis
* - `cc-pVTZ-F12-MP2Fit`
  - H--Ar
* - `cc-pVQZ-F12-MP2Fit`
  - H--Ar
* - `cc-pVDZ-PP-F12-MP2Fit`
  - Ga--Kr, In--Xe, Tl--Rn
  - {rspan}`2` For use with the respective cc-pV$n$Z-PP-F12 orbital basis
* - `cc-pVTZ-PP-F12-MP2Fit`
  - Ga--Kr, In--Xe, Tl--Rn
* - `cc-pVQZ-PP-F12-MP2Fit`
  - Ga--Kr, In--Xe, Tl--Rn
* - `cc-pCVDZ-F12-MP2Fit`
  - Li--Ar
  - {rspan}`2` For use with the respective cc-pCV$n$Z-F12 orbital basis
* - `cc-pCVTZ-F12-MP2Fit`
  - Li--Ar
* - `cc-pCVQZ-F12-MP2Fit`
  - Li--Ar
:::

```{index} CABS
```
(sec:essentials.basisset.aux.cabs)=
### Complementary auxiliary basis sets for F12 (`CABS`)

The available CABS options for [F12 methods](sec:modelchemistries.mdci.expcorrelation) are listed in {numref}`tab:essentials.basisset.aux.cabs`.

:::{tabularcolumns} \Y{0.25}\Y{0.25}\Y{0.5}
:::
(tab:essentials.basisset.aux.cabs)=
:::{flat-table} Available complementary auxiliary basis sets for F12 methods.
:header-rows: 1
:class:  footnotesize

* - Keyword
  - Elements
  - Comment
* - `cc-pVDZ-F12-CABS`
  - H, B--Ne, Al--Ar
  - {rspan}`2` For use with the respective cc-pV$n$Z-F12 orbital basis
* - `cc-pVTZ-F12-CABS`
  - H, B--Ne, Al--Ar
* - `cc-pVQZ-F12-CABS`
  - H, B--Ne, Al--Ar
* - `cc-pVDZ-F12-OptRI`
  - H--Ar
  - {rspan}`2` Identical to the cc-pV$n$Z-F12-CABS basis above
* - `cc-pVTZ-F12-OptRI`
  - H--Ar
* - `cc-pVQZ-F12-OptRI`
  - H--Ar
* - `cc-pVDZ-PP-F12-OptRI`
  - Ga--Kr, In--Xe, Tl--Rn
  - {rspan}`2` For use with the respective cc-pV$n$Z-PP-F12 orbital basis
* - `cc-pVTZ-PP-F12-OptRI`
  - Ga--Kr, In--Xe, Tl--Rn
* - `cc-pVQZ-PP-F12-OptRI`
  - Ga--Kr, In--Xe, Tl--Rn
* - `aug-cc-pVDZ-PP-OptRI`
  - Cu--Zn, Ag--Cd, Au--Hg
  - {rspan}`3` For use with the respective aug-cc-pV$n$Z-PP-F12 orbital basis
* - `aug-cc-pVTZ-PP-OptRI`
  - Cu--Zn, Ag--Cd, Au--Hg
* - `aug-cc-pVQZ-PP-OptRI`
  - Cu--Zn, Ag--Cd, Au--Hg
* - `aug-cc-pV5Z-PP-OptRI`
  - Cu--Zn, Ag--Cd, Au--Hg
* - `cc-pCVDZ-F12-OptRI`
  - Li--Ar
  - {rspan}`2` For use with the respective cc-pCV$n$Z-PP-F12 orbital basis
* - `cc-pCVTZ-F12-OptRI`
  - Li--Ar
* - `cc-pCVQZ-F12-OptRI`
  - Li--Ar
* - `aug-cc-pwCVDZ-PP-OptRI`
  - Cu--Zn, Ag--Cd, Au--Hg
  - {rspan}`3` For use with the respective aug-cc-pwCV$n$Z-PP-F12 orbital basis
* - `aug-cc-pwCVTZ-PP-OptRI`
  - Cu--Zn, Ag--Cd, Au--Hg
* - `aug-cc-pwCVQZ-PP-OptRI`
  - Cu--Zn, Ag--Cd, Au--Hg
* - `aug-cc-pwCV5Z-PP-OptRI`
  - Cu--Zn, Ag--Cd, Au--Hg
:::

```{index} AutoAux
```
(sec:essentials.basisset.aux.autoaux)=
### Automatic Generation of Auxiliary Basis Sets (AutoAux)

If no auxiliary basis set is available for your chosen orbital basis set, one can be generated automatically by ORCA using the keyword `AutoAux`. This is specified as any other fitting basis set: as a value to the `AuxJ/AuxJK/AuxC` variables in the `%basis` block or as a separate keyword in the simple input line (in which case all three Aux slots are populated with identical fitting basis sets). `AutoAux` can also be assigned to individual elements or atoms -- see sections {ref}`sec:essentials.basisset.element` and {ref}`sec:essentials.basisset.atom`. The generated basis sets can be used for Coulomb, exchange and correlation fitting and are as accurate as the optimized auxiliary basis sets at the cost of being up to twice
as large.{cite}`autoaux` The available settings for `AutoAux` are given in {numref}`tab:essentials.basisset.keywords.block` with their default values.

:::{note}
The generation procedure in ORCA 3.1 was significantly different and does not produce the same results! For compatibility, the old version is still accessible via the setting `OldAutoAux true` in the `%basis` block.
:::

Note that if the orbital basis set contains diffuse functions, as is the case for the aug-cc-pVXZ sets, the AutoAux fitting basis may contain (near-)linear dependencies. In this case, the Cholesky decomposition of the Coulomb metric will fail and the program will likely crash. One may print the offending auxiliary basis using `!PrintBasis` and manually
remove the most diffuse s- and/or p-functions, which will usually resolve the problem. An alternative, automatic solution is also implemented -- see section {ref}`sec:essentials.basisset.lindep-pcd`.

(sec:essentials.basisset.aux.checkauxdiffuse)=
### Automatic Augmentation of Auxiliary Basis Sets

If the orbital basis set contains diffuse functions, AutoAux may result in an auxiliary basis set with linear dependencies. At the same time, the default auxiliary basis sets may not have optimal quality for use with augmented orbital basis sets. A different approach to improve the quality of the results is to add diffuse functions to an existing auxiliary basis. ORCA features an automated procedure to do this, which can be requested with the simple input keyword `!CheckAuxDiffuse`. By default, auxiliary basis functions with a maximum angular momentum of 2 will be added. This can be changed using `!CheckAuxDiffuse(L)`, where `L` is the requested maximum angular momentum.

(sec:essentials.basisset.ecps)=
## Effective Core Potentials
```{index} Effective Core Potentials (ECPs)
```

Starting from version 2.8.0, ORCA features effective core potentials (ECPs). They are a good alternative to scalar relativistic all-electron calculations if heavy elements are involved. This pertains to geometry optimizations and energy calculations but may not be true for property calculations.

In order to reduce the computational effort, the usually highly contracted and chemically inert core basis functions can be eliminated by employing ECPs. ECP calculations comprise a "valence-only" basis and thus are subject to the frozen core approximation. Contributions due to the core orbitals are accounted for by an effective one-electron operator $U^{\text{core} }$ which replaces the interactions between core and valence electrons and accounts for the indistinguishability of the electrons. Its radial parts $U_l(r)$ are generally expressed as a linear combination of Gaussian functions, while the angular dependence is included through angular momentum projectors $|S^l_m\rangle$.

$$U^{\text{core} } = U_L(r) + \sum\limits_{l=0}^{L-1} \sum\limits_{m=-l}^{l}\left|S^l_m \rangle \left[U_l(r) - U_L(r)\right]\langle S^l_m\right|$$

$$U_l = \sum\limits_k d_{kl}r^{n_{kl} } \exp (-\alpha_{kl}r^2)$$

The maximum angular momentum $L$ is generally defined as $l_{\text{max} }^{\text{atom} } + 1$. The parameters $n_{kl}$, $\alpha_{kl}$ and $d_{kl}$ that are necessary to evaluate the ECP integrals have been published by various authors, among them the well-known Los Alamos (LANL) {cite}`hay1985chem` and Stuttgart--Dresden (SD) {cite}`fuentealba1982chem,szentpaly1982chem,fuentealba1983phys,stoll1984chem,fuentealba1985phys,dolg1987chem,igel1988mol,dolg1989chem,schwerdtfeger1989chem,dolg1989theor,andrae1990theor,kaupp1991chem,kuechle1991mol,dolg1991chem,dolg1992chem,bergner1993mol,dolg1993phys,dolg1993theor,haeussermann1993mol,kuechle1994chem,nicklass1995chem,leininger1996chem,leininger1996chemlett,leininger1997chem,schautz1998theor,wang1998theor,metz2000chem,metz2000theor,martin2001chem,cao2001chem,stoll2002comput,cao2002molec,peterson2003chem,petersonEtAl2003chem,figgen2005chem,lim2005chem,peterson2005theor,yang2005theor,lim2006chem,peterson2006phys,peterson2007chem,moritz2007theor,moritz2008theor,huelsen2009theor,figgen2009chem,weigand2009theor` parameter sets. Depending on the specific parametrization of the ECP, relativistic effects can be included in a semiempirical fashion in an otherwise nonrelativistic calculation. Introducing $U^{\text{core} }$ into the electronic Hamiltonian yields two types of ECP integrals, the local (or type-1) integrals that arise because of the maximum angular momentum potential $U_L$ and the semi-local (or type-2) integrals that result from the projected potential terms. An earlier implementation of these integrals followed the scheme published by Flores-Moreno et al.{cite}`flores2006comput`. The integral evaluation used in ORCA is described below.

(sec:essentials.basisset.ecps.integrals)=
### ECP Integral Evaluation and Derivatives

ORCA uses a dedicated analytic ECP integral implementation (`ECPINT`) for the
local and semi-local parts of the effective core potential. In addition to
the ECP contribution to the one-electron Hamiltonian, the same
implementation supplies the ECP integrals and derivatives required for
several response and property calculations:

- ECP matrix elements for SCF energies and other calculations using ECPs;
- first nuclear derivatives, both for analytic gradients and for the
  geometric CP-SCF right-hand side;
- explicit second nuclear derivatives of the ECP operator, needed in
  analytic SCF Hessian calculations;
- first magnetic-field derivatives with GIAOs, as required for magnetic
  response calculations;
- explicit second magnetic-field derivatives of the GIAO-dependent ECP
  operator, as required for the electronic magnetizability
  ({ref}`sec:spectroscopyproperties.nmr.magnetizability`).

The explicit ECP Hessian contribution is evaluated at fixed density;
the corresponding density relaxation belongs to the response equations.
Consequently, the availability of these ECP derivatives does **not** by
itself imply that analytic Hessians are available for every correlated
method. The implementation is designed to evaluate the different ECP
integrals efficiently and can provide substantial performance improvements,
particularly for derivative and magnetic-response tasks.

These routines concern the scalar (spin-independent) ECP operator and do
not imply that spin--orbit ECP contributions are available.

The choice of an ECP and its associated orbital basis set is unchanged.
The ECP integral implementation is selected automatically; no additional
input keyword is required.

A selection of ECP parameters and associated basis sets is directly accessible in ORCA through the internal ECP library (see {numref}`tab:essentials.basisset.ecps` for a listing of keywords).

:::{tabularcolumns} \Y{0.2}\Y{0.1}\Y{0.2}\Y{0.5}
:::
(tab:essentials.basisset.ecps)=
:::{flat-table} Overview of library keywords for ECPs and associated basis sets available in ORCA.
:header-rows: 1
:class: footnotesize

* - ECP keyword
  - Core size[^coresize]
  - Elements
  - Valence basis sets
* - {cspan}`3` *Recommended*
* - {rspan}`1` `def-ECP`
  - 78
  - Fr--Ra
  - {rspan}`1` Karlsruhe def basis sets:\
    def-SV(P), def-SVP, def-TZVP, def-TZVPP, ma-def-TZVP\
    MINIX
* - 60
  - Ac--Lr
* - {rspan}`3` `def2-ECP`
  - 28
  - Rb--Xe
  - {rspan}`3` Karlsruhe def2 basis sets:\
    def2-SVP, def2-TZVP, etc.\
    def2-SVPD, def2-TZVPD, etc.\
    ma-def2-SVP, ma-def2-TZVP, etc.
* - 46
  - Cs--La
* - 28
  - Ce--Lu
* - 60
  - Hf--Rn
* - {rspan}`5` `SK-MCDHF-RSC`
  - 10
  - Ca, Cu--Kr
  - {rspan}`5` Correlation-consistent basis sets:\
    cc-pV$n$Z-PP, aug-cc-pV$n$Z-PP,
    cc-pCV$n$Z-PP, aug-cc-pCV$n$Z-PP,
    cc-pwCV$n$Z-PP, aug-cc-pwCV$n$Z-PP
    ($n=$ D, T, Q, 5)
    cc-pV$n$Z-PP ($n=$ D, T, Q)
* - 28
  - Sr--Xe
* - 46
  - Ba
* - 60
  - Hf--Rn
* - 78
  - Ra
* - 60
  - U
* - {rspan}`7` `HayWadt`[^lanl]
  - 10
  - Na--Cu
  - {rspan}`7` LANL basis sets:\
    LANL2DZ, LANL2TZ, LANL2TZ(f),
    LANL08, LANL08(f)
* - 18
  - Zn
* - 28
  - Ga--Ag
* - 36
  - Cd
* - 46
  - In--La
* - 60
  - Hf--Au
* - 68
  - Hg--Tl
* - 78
  - Pb--Bi, U--Pu
* - {rspan}`2` `dhf-ECP`
  - 28
  - Rb--Xe
  - {rspan}`2` Karlsruhe dhf basis sets:
    dhf-SVP, dhf-TZVP, etc.
* - 46
  - Cs--Ba
* - 60
  - Hf--Rn, U
* - {rspan}`5` `vDZP-ECP`
  - 2
  - B--Mg
  - {rspan}`5` vDZP\
    *uniquely compiled for the use with vDZP*
* - 10
  - Al--Zn
* - 28
  - Ga--Cd
* - 46
  - In--Lu
* - 60
  - Hf--Hg
* - 78
  - Tl--Rn

* - {rspan}`8` `q-vSZP-ECP`
  - 2
  - Li--Ne
  - {rspan}`8` q$^{avg}$-vSZPs
* - 10
  - Na--Ar
* - 18
  - K--Cu
* - 28
  - Zn--Kr
* - 36
  - Rb--Ag
* - 46
  - Cd--Xe
* - 54
  - Cs--La
* - 68
  - Hf--Au
* - 78
  - Hg--Rn

* - {rspan}`9` `CRENBL-ECP`
  - 2
  - Li--Mg
  - {rspan}`9` CRENBL
* - 10
  - Al--Zn
* - 28
  - Rb--Cd
* - 36
  - In--Xe
* - 46
  - Cs--La
* - 54
  - Ce--Lu
* - 60
  - Hf-Hg
* - 68
  - Tl-Rn
* - 78
  - Fr-Ts
* - 92
  - Og

* - {rspan}`13` `lcecp-0`
  - 47
  - La
  - {rspan}`13` Weigend lcecp-0-XVP basis sets
* - 48
  - Ce
* - 49
  - Pr
* - 50
  - Nd
* - 51
  - Pm
* - 52
  - Sm
* - 53
  - Eu
* - 54
  - Gd
* - 55
  - Tb
* - 56
  - Dy
* - 57
  - Ho
* - 58
  - Er
* - 59
  - Tm
* - 60
  - Yb

* - {rspan}`14` `lcecp-1`
  - 46
  - La
  - {rspan}`14` Weigend lcecp-1-XVP basis sets
* - 47
  - Ce
* - 48
  - Pr
* - 49
  - Nd
* - 50
  - Pm
* - 51
  - Sm
* - 52
  - Eu
* - 53
  - Gd
* - 54
  - Tb
* - 55
  - Dy
* - 56
  - Ho
* - 57
  - Er
* - 58
  - Tm
* - 59
  - Yb
* - 60
  - Lu

* - {rspan}`4` `lcecp-2`
  - 46
  - Ce
  - {rspan}`4` Weigend lcecp-2-XVP basis sets
* - 47
  - Pr
* - 48
  - Nd
* - 53
  - Tb
* - 54
  - Dy

* - {cspan}`3` *Legacy definitions*
* - {rspan}`4` `def2-SD`
  - 28,MWB
  - Rb--Cd
  - {rspan}`4`
* - 28,MDF[^legacy1]
  - In--Xe
* - 46,MWB
  - Cs--La
* - 60,MWB
  - Hf--Pt
* - 60,MDF[^legacy2]
  - Au--Rn
* - {rspan}`7` `def-SD`
  - 28,MWB
  - Rb--Cd
  - {rspan}`7`
* - 46,MWB
  - In--La
* - 28,MWB
  - Ce--Lu
* - 60,MWB
  - Hf--Pt
* - 60,MDF[^legacy2]
  - Au, Hg, Rn
* - 78,MWB
  - Tl--At
* - 78,MDF
  - Fr, Ra
* - 60,MWB
  - Ac--Lr
* - {rspan}`13` `SDD`
  - 2,SDF
  - Li, Be
  - {rspan}`13`
* - 2,MWB
  - B--Ne
* - 10,SDF
  - Na, Mg
* - 10,MWB
  - Al--Ca
* - 10,MDF
  - Sc--Ni
* - 10,MWB
  - Cu-Zn
* - 28,MWB
  - Ga--Sr
* - 28,MHF
  - Y--Cd
* - 28,MDF
  - Ge--Br, Rb--Xe
* - 46,MWB
  - In--Ba
* - 28,MWB
  - La--Lu
* - 60,MWB
  - Hf--Hg
* - 78,MWB
  - Tl--Rn
* - 60,MWB
  - Ac--Lr
* - {rspan}`7` `LANL1`
  - 10
  - Na--Ar
  - {rspan}`7`
* - 18
  - K--Zn
* - 28
  - Ga--Kr
* - 36
  - Rb--Cd
* - 46
  - In--Xe
* - 54
  - Cs--La
* - 68
  - Hf--Tl
* - 78
  - Pb, Bi
* - {rspan}`3` `LANL2`
  - 10
  - K--Cu
  - {rspan}`3`
* - 28
  - Rb--Ag
* - 46
  - Cs--La
* - 60
  - Hf--Au
:::

[^coresize]: Where applicable, reference method and data are given (S: single-valence-electron ion; M: neutral atom; HF: Hartree–Fock; WB: quasi-relativistic; DF: relativistic).
[^lanl]: Corresponds to LANL2 and to LANL1 where LANL2 is unavailable.
[^legacy1]: I: OLD-SD(28,MDF) for compatibility with TURBOMOLE.
[^legacy2]: Au, Hg: OLD-SD(60,MDF) for compatibility with TURBOMOLE.

:::{note}
Requesting some basis sets automatically assigns the matching ECP (except when using the `NewGTO` keyword): for example, "def2" basis sets use the `def2-ECP`. For others, see the respective [basis set table entries](sec:essentials.basisset.builtin).
:::

The simplest way to assign ECPs is by using the ECP keyword within the simple input line. The ECP keyword itself assigns *only* the effective core potential, not a valence basis set! As an example for an explicitly named ECP you could use

```orca
! def2-TZVP def2-SD
```

This would assign the def2-SD ECP according to the definition given in the table above. Without the def2-SD keyword ORCA would default to def2-ECP.

Assignment of ECPs can be done within the `%basis` block using the `ECP` and `NewECP` keywords, as in the following example:

```orca
%basis
  ECP       "def2-ECP"     # All elements (for which the ECP is defined)
  NewECP Pt "def2-SD" end  # Different ECP for Pt
end
```

A variant of the `NewECP` keyword can be used for individual atoms inside the geometry definition:

```orca
* xyz ...
  ...
  S   0.0  0.0  0.0  NewECP "SDD" end
  ...
*
```

Note that these keywords also only affect the ECP and not the valence basis set!

In case the basis set for an element/atom has been changed using the `NewGTO` keyword (see sections {ref}`sec:essentials.basisset.element` and {ref}`sec:essentials.basisset.atom` above) it may be necessary to remove the ECP from that element/atom. This can be done with the `DelECP` keyword in the `%basis` block or coordinates input, respectively:

```orca
! LANL2DZ                   # Uses HayWadt ECPs by default, starting from Na
%basis
  NewGTO S "def2-TZVP" end  # All-electron up to Kr
  DelECP S                  # Remove HayWadt ECP
end
* xyz ...
...
Cu   0.0  0.0  0.0
  DelECP                    # Remove HayWadt ECP
  NewGTO "def2-QZVPP" end   # All-electron up to Kr
...
*
```

To remove all ECPs loaded by default (e.g. in case no global basis set is chosen) you can use the `!NoECP` simple keyword.

(sec:essentials.basisset.ecps.manual)=
### Manual Input of ECP Parameters

To manually specify ECP parameters, the `NewECP` keyword is followed by the element for which an ECP is to be entered, the number of core electrons to be replaced (N_core) and the maximum angular momentum (lmax). The ECP specification is finished by giving the definitions of the individual shells that constitute the angular dependent potentials U$_l$.

```orca
%basis
    NewECP <element>
      N_core <number of core electrons>
      lmax <max. angular momentum>
      [shells]
    end
end
```

For each ECP shell, first the angular momentum $l$ has to be given, followed by the number of primitives. The primitives themselves are then specified by giving a running index and the respective tuple of exponent $a_{kl}$, expansion coefficient $d_{kl}$ and radial power $n_{kl}$.

```orca
# ECP shell
      l <number of primitives>
      1    a1l    d1l    n1l
      2    a2l    d2l    n3l
      ...
```

As an example, consider the SD(10,MDF) for Vanadium. The name indicates a Stuttgart--Dresden type ECP that replaces 10 core electrons and is derived from a relativistic calculation for the neutral atom. It consists of four shells with angular momentum *s*, *p*, *d*, and *f*. Note that the *f* shell has an expansion coefficient of 0.0 and thus will not contribute at all to this effective core potential. This is typical for all SD potentials (but may be different for program packages like TURBOMOLE that do not support arbitrary angular momentum with respect to the ECP and therefore use recontractions of the original parameter sets).

```orca
%basis
  # ECP SD(10,MDF) for V
  # M. Dolg, U. Wedig, H. Stoll, H. Preuss,
  # J. Chem. Phys. 86, 866 (1987).
  NewECP V
    N_core 10
    lmax f
    s 2
      1      14.4900000000    178.4479710000  2
      2       6.5240000000     19.8313750000  2
    p 2
      1      14.3000000000    109.5297630000  2
      2       6.0210000000     12.5703100000  2
    d 2
      1      17.4800000000    -19.2196570000  2
      2       5.7090000000     -0.6427750000  2
    f 1
      1       1.0000000000      0.0000000000  2
  end
end
```

```{index} Ghost Atoms - Basis Sets
```
(sec:essentials.basisset.ecps.ghostatoms)=
### ECPs and Ghost Atoms

When ghost atoms are defined in the input (see section {ref}`sec:essentials.coordinates.special`), ECPs are **not** added to these atoms by default. If that is somehow needed, please add `GhostECP true` under the `%basis` block.

```orca
%basis
 GhostECP true
 AllowGhostECP true # synonym
end
```

(sec:essentials.basisset.embeddingpotentials)=
### ECP Embedding

Computations on cluster models sometimes require the presence of embedding potentials in order to account for otherwise neglected repulsive terms at the border {cite}`giordano2001surf`. In order to simplify these kind of calculations with ORCA the ECP embedding can be accomplished quite easily:

```orca
*xyz ...
# atom>  charge x    y    z    optional ECP declaration
Zr>      4.0    0.0  0.0  0.0  NewECP "SDD" end
...
*
```

The declaration of such a coreless ECP center takes place in the coordinates section by appending a bracket "\>" to the element symbol. Note that embedding ECPs are treated as point charges in ORCA, so the charge has to be given next. The coordinates of the coreless ECP center have to be specified as usual and may be followed by an optional ECP assignment. In general, calculations that employ an ECP embedding procedure should be single point calculations. However if the need arises to perform a geometry optimization, make sure to set up explicit Cartesian constraints for the coreless ECP centers.


(sec:essentials.basisset.element)=
## Assigning or Adding Basis Functions to an Element

In order to assign a new basis set to a given element, use:

```orca
%basis
  NewGTO 8    # New basis for oxygen.
# NewGTO O    # This works as well.
   S   3      # s-shell
    1  910.10034975         0.03280967
    2  137.19711335         0.23422391
    3   30.85279077         0.81490980
   0   2      # also an s-shell
    1     1.72885887         0.27389659
    2     0.39954770         0.79112437
   P   1
    1     8.35065975         1.00000000
  end
end
```

For simplicity and consistency the input format is the same as that used in the [basis set files](sec:essentials.basisset.file). In this format, the first line carries the angular momentum of the shell to be added -- either as an integer, or as a label (*s*, *p*, *d*, *f*, *g*, *h*, *i*, *k*) -- and the number of primitives. Then for each primitive one line follows which has (a) the index of the primitive (1, 2, 3, ...) (b) the exponent of the primitive and (c) the contraction coefficient (unnormalized). There also is the possibility to include a `SCALE X` statement after the number of primitives in the first line to indicate that the basis function exponents should be scaled.

:::{warning}
- ORCA always uses spherical harmonic Gaussian functions.
- Angular momentum 7 is labeled as "k" -- there are no j-shells in accepted spectroscopic conventions.
- Combined *s*- and *p*-shells are sometimes labelled as "L-shells" in other programs. This is not supported in the `NewGTO` format and to avoid confusion, shells with angular momentum 8 can only be specified with a number, and not with the label "l".
:::

In order to add basis functions to the basis of a given element (for example because you do not like the standard polarization functions) use `AddGTO` instead of `NewGTO`. In `NewGTO` or `AddGTO` you can also use the nicknames of internally stored basis sets. An example is:

```orca
%basis
  NewGTO 8    # new basis for oxygen
   "6-31G"
    D  1
    1  0.4  1.0
  end
end
```

In this example the 6-31G basis is assigned to oxygen and in addition a polarization function with exponent 0.4 is added to the oxygen basis. Note that the `NewGTO` keyword does not change the ECP for the given element -- you must use `NewECP` or `DelECP` (see section {ref}`sec:essentials.basisset.ecps`).

A similar mechanism was established for the auxiliary basis sets in RI calculations:

```orca
%basis
  NewAuxJGTO 8    # new auxiliary basis for oxygen
    s  1
    1  350  1.0
    ... etc
  end
  AddAuxJGTO 8   # add a shell to the auxiliary basis for
                # oxygen
    D  1
    1  0.8  1.0
  end
end
```

New basis functions can be specifically assigned to any auxiliary basis sets. The keywords `NewAuxCGTO`, `AddAuxCGTO`, `NewAuxJKGTO`, `AddAuxJKGTO`, `NewCABSGTO`, `AddCABSGTO` are used in the same way. The keywords `NewAuxGTO` and `AddAuxGTO` are the same as `NewAuxJGTO` and `AddAuxJGTO`, that is, they only influence the Coulomb auxiliary basis (`AuxJ`)!

(sec:essentials.basisset.atom)=
## Assigning or Adding Basis Functions to Individual Atoms

Sometimes you may want to not treat all atoms of the same element with the same basis set but to assign a specific basis set to a specific atom in the molecules. This is also possible in ORCA and takes place in the coordinate section (`%coords`, `*xyz`, etc.). The format is the same as described above. An example may help to make things clear:

```orca
*int 0 1
  C  0 0 0 0.00   0.0   0.00
   AddGTO
     D  1
      1  1.0  1.0
   end
  O  1 0 0 1.13   0.0   0.00
   NewGTO
     "6-311G"
     D  1
      1  1.2  1.0
   end
*
```

In this example an extra d-shell with exponent 1.0 is added to the first carbon atom and the basis for the oxygen atom is changed to `6-311G` with an extra d-function of exponent 1.2 added.

Analogously, `AUX` basis functions can be assigned or added to individual atoms using the keywords `NewAuxJGTO`, `AddAuxJGTO`, `NewAuxCGTO`, `AddAuxCGTO`, `NewAuxJKGTO`, `AddAuxJKGTO`, `NewCABSGTO`, `AddCABSGTO`.

A note on the use of `AutoAux`: if you change the basis set on a given atom and want to generate a fitting basis, you have to specify it again in the coordinates section, even if `AutoAux` is already present in the simple input line or in the `%basis` block. For example:

```orcainput
! def2-SVP def2/JK
%basis
  NewAuxJKGTO H
    "AutoAux"
  end
end
*xyz 0 1
  O  0.00 0.00 0.00
  H -0.25 0.93 0.00
  H  0.96 0.00 0.00
   AddGTO
     P 1
      1 1.6 1.0
     D 1
      1 1.0 1.0
   end
   NewAuxJKGTO
     "AutoAux"
   end
*
```

Here the oxygen atom is assigned the def2-SVP basis and the def2/JK fitting basis, the first hydrogen atom is assigned the def2-SVP basis and an automatically generated fitting basis and the second hydrogen atom is assigned the def2-SVP basis with two additional polarization functions and a larger automatically generated fitting basis that accounts for these functions.

:::{Tip}
When assigning custom basis sets it is always a good idea to print the basis set information (`%output print[p_basis] 2 end` or simply `!PrintBasis`) and check that everything is correct.
:::

(sec:essentials.basisset.fragments)=
## Assigning Basis Sets and ECPs to Fragments

In multi-level or QM/QM calculations it may be convenient to assign different basis sets to different [fragments](sec:essentials.fragmentation).  This can be done with the keywords `FragBasis`, `FragAuxJ`, `FragAuxJK`, `FragAuxC`, `FragCABS`, and `FragECP` in the `%basis` block, followed by the number of the fragment (numbering starts at 1!) and a standard basis set or ECP from the ORCA library (see {numref}`sec:essentials.basisset.builtin` and {numref}`tab:essentials.basisset.ecps`). Note that unlike the `NewGTO` keyword, `FragBasis` also changes the ECP, if applicable. Fragment basis sets will overload the global or element-specific ({numref}`sec:essentials.basisset.element`) choice but can be overloaded for individual atoms ({numref}`sec:essentials.basisset.atom`). If AutoAux is requested for a fragment, it will be generated for the actual orbital basis set chosen for each atom, even if it is changed in the coordinates section. However, if AutoAux was requested for an element or in the simple input, the auxiliary basis will be generated before the fragment basis is assigned (which is not desired), therefore AutoAux must be requested again for the fragment. An example is given below:

```orca
! PrintBasis PBE NoIter
! def2-SVP def2/J
%basis
  FragBasis 1 "def2-TZVP"
  FragBasis 2 "cc-pVTZ-PP"
  FragAuxJ  2 "AutoAux"
  FragECP   3 "SK-MCDHF-RSC"
  FragAuxJ  3 "def2/JK"
end
*xyz 0 1
  H(1) 0 0 0
  I(1) 0 0 1.6
  H(2) 0 5 0   NewGTO "cc-pVTZ" end
  I(2) 0 5 1.6
  H(3) 5 0 0
  I(3) 5 0 1.6
*
# Final basis sets:
# Atom Basis      ECP          AuxJ
# 0H   def2-TZVP  def2-ECP     def2/J
# 1I   def2-TZVP  def2-ECP     def2/J
# 2H   cc-pVTZ    -            AutoAux(cc-pVTZ)
# 3I   cc-pVTZ-PP SK-MCDHF-RSC AutoAux(cc-pVTZ-PP)
# 4H   def2-SVP   -            def2/JK
# 5I   def2-SVP   SK-MCDHF-RSC def2/JK
```

It is also possible to read fragment-specific basis sets from a file. The syntax is analogous, using the keywords `ReadFragBasis`, `ReadFragAuxJ`, `ReadFragAuxJK`, `ReadFragAuxC`, `ReadFragCABS`, and `ReadFragECP`. In this case, the input string is expected to be an existing basis set file in GAMESS-US format (see section {ref}`sec:essentials.basisset.file`). All other details above (e.g., regarding ECPs and AutoAux) also apply here.

:::{Note}
-  Details regarding the assignment of fragments can be found in [Fragment Specification](#sec:essentials.fragmentation) section.
:::

(sec:essentials.basisset.file)=
## Reading Basis Sets from a File

By using the variables `GTOName`, `GTOAuxJName`, `GTOAuxJKName`, `GTOAuxCName`, and `GTOCABSName` (`GTOAuxName` is a synonym for `GTOAuxJName`) a basis set can be read from an ASCII file. In this way you can construct or modify your favorite standard basis set and load it easily into the program.

```orca
%basis
  GTOName      = "MyBasis.bas"      # read orbital basis
  GTOAuxJName  = "MyAuxJBasis.bas"  # read Coulomb-fitting basis
  GTOAuxJKName = "MyAuxJKBasis.bas" # read Coulomb- and exchange-fitting basis
  GTOAuxCName  = "MyAuxCBasis.bas"  # read correlation-fitting basis
  GTOCABSName  = "MyCABSBasis.bas"  # read complementary auxiliary basis set
end
```

A word of caution: under Windows, backslashes directory assignments must be given twice to be correctly understood! The format is that used for "GAMESS-US" in the Basis Set Exchange{cite}`bse2019`. To give an example of what this format looks like here is a part of the `3-21GSP` basis of Buenker and coworkers {cite}`mitin1996chem,mitin1997comp`:

```orca
!                         lines in the beginning with '!' or '#' are comments
! BASIS="3-21GSP"
!Elements                             References
!--------                             ----------
! H - Ne: A.V. Mitin, G. Hirsch, R. J. Buenker, Chem. Phys. Lett. 259, 151 (1996)
! Na - Ar: A.V. Mitin, G. Hirsch, R. J. Buenker, J. Comp. Chem. 18, 1200 (1997).
!
$DATA        ! Optional
HYDROGEN     ! (3s) -> [2s]      Element symbols are also recognized
 S   2
  1           4.50036231         0.15631167
  2           0.68128924         0.90466909
 S   1
  1           0.15137639         1.00000000
CARBON       ! (6s,3p) -> [3s,2p]
 S   3
  1         499.24042249         0.03330322
  2          75.25419194         0.23617745
  3          16.86538669         0.81336259
 L   2       ! L shells are a s and a p shell with identical exponents
  1           0.89739483         0.24008573         0.46214684
  2           0.21746772         0.81603757         0.66529098
 L   1
  1           4.52660451         1.00000000         1.00000000
$END         ! Optional
```

The file format for the auxiliary basis sets is exactly the same. Basis sets can be also exported in GAMESS-US format by the `orca_exportbasis` utility (section {ref}`sec:utilities.exportbasis`). Note that in order to read basis sets printed by ORCA (using `!PrintBasis`), the `NewGTO` and `end` keywords must be removed.

:::{warning}
- Angular momentum 7 is labeled as "k" -- there are no j-shells in accepted spectroscopic conventions.
- To avoid confusion with combined *s*- and *p*-shells, shells with angular momentum 8 can only be specified with a number, and not with the label "l".
:::

```{index} Basis Sets Linear Dependencies
```
(sec:essentials.lindep)=
## Linear Dependence

The previous sections describe the assessment of a desired molecular basis set from appropriately parametrized functions at various locations within the molecule (normally centered on atoms). The parametrization of these functions is such that the chance for redundancy is minimal. Since however, one is limited to work with finite numerical precision, and
furthermore these parameters also depend on the molecular geometry, redundancies cannot be completely eliminated in advance. Redundancy means that the subspace spanned by the given basis functions at given values of parameters (including geometry), can be identically spanned by a smaller number of *linear independent* basis functions. Linear dependent (redundant) function sets however may cause numerical instabilities. Linear dependence is normally identified by searching for zero eigenvalues of the overlap matrix. Note that the inverse of the overlap (or related matrices) are used for orthogonalization purposes, and it follows that if near zero eigenvalues are not treated properly, the inverse becomes ill-defined, and the SCF procedure numerically unstable.

From the previous discussion, it is evident that the crucial parameter for curing linear dependence is the threshold below which an overlap eigenvalue is considered zero. This parameter may be changed using the following keyword

```orca
%scf
  sthresh 1e-6 # default 1e-7
end
```

Although there is no strict limit for the value of the above parameter, it should reasonably be somewhere between 1e-5 and 1e-8 (the default is 1e-7). One may get away with 1e-9 or perhaps even lower without convergence problem, but there is a risk that the result is contaminated with noise caused by the near zero vectors. In difficult cases, an 1e-6 threshold was often found to work smoothly, and above that one risks throwing away more and more functions, which also influence comparability of results with other calculations. To monitor the behavior of the small eigenvalues, one should look for the following block in the output

```orca
Diagonalization of the overlap matrix:
Smallest eigenvalue                        ... -1.340e-17
Time for diagonalization                   ...    0.313 sec
Threshold for overlap eigenvalues          ... 1.000e-07
Number of eigenvalues below threshold      ... 1
Smallest eigenvalue above threshold        ... 6.013e-07
Time for construction of square roots      ...    0.073 sec
Total time needed                          ...    0.387 sec
```

Here, the smallest eigenvalue is printed, along with the currently used overlap threshold, and the number of functions below this (which will be dropped). It is a recommended consistency check to look for an equal number of zero entries among orbital energies once the SCF procedure converged. Note that for functions belonging to zero eigenvalues *no
level shifts* are applied!

In case that redundant vectors were removed from the basis, `! MORead NoIter` should only be used in conjunction with the same `SThresh` as in the original calculation, otherwise the results will be inconsistent. `! MORead` may still be used together with a change in `SThresh`, but a few SCF iterations will be required.

(sec:essentials.basisset.lindep-diffsthresh)=
### Automatic Adjustments for Near Linear-Dependent Cases

Starting from ORCA6, there is now a keyword called DiffSThresh, which controls an automatic tightening of the integral cutoff parameters `Thresh` and `TCut` in case small eigenvalues of the overlap matrix are found. We found this to be important in some calculations using diffuse basis, and these parameters are set to a minimum value of `Thresh=1e-12` and `TCut=1e-13` in case the "Smallest eigenvalue" shown above gets below that number. If the cutoffs are already tighter than that, for instance when using `!VeryTightSCF`, than nothing will happen.

We found empirically that these are safe numbers to mitigate noise and increase the robustness of the SCF procedure, thus they are enforced by default. The default is 1e-6 and this can be turned off by setting `%SCF DiffSThresh -1 END` on the input in case you don't want this automatic adjustment to happen.

(sec:essentials.basisset.lindep-pcd)=
### Removal of Redundant Basis Functions

While the approach described above is usually successful in removing linear dependencies from the orbital basis set, the auxiliary basis used in RI is not orthogonalized the same way. Instead, the RI linear equation system is solved using a Cholesky decomposition (CD) of the auxiliary basis Coulomb metric. If the auxiliary basis is redundant, the CD fails and the program usually aborts. One simple solution implemented in ORCA is to perform a pivoted Cholesky decomposition (PCD) of the metric, terminating at a given threshold. Then, the shells contributing to the nullspace are removed from the basis at the beginning of the calculation. This can be requested for any of the basis sets using either the overlap or the Coulomb metric. It is most appropriate for the AuxJ/AuxJK/AuxC basis using the Coulomb metric. The truncated basis can be examined using the `!PrintBasis` keyword. Often, functions may be removed for some atoms of a given element, but kept for others. As long as the threshold is low enough, i.e. only truly redundant functions are removed, this should not affect the molecular symmetry of the results.

```orca
%basis
  PCDTrimBas   Overlap # Trim the orbital basis in the overlap metric
  PCDTrimAuxJ  Coulomb # Trim the AuxJ basis in the Coulomb metric
  PCDTrimAuxJK Coulomb # Trim the AuxJK basis in the Coulomb metric
  PCDTrimAuxC  Coulomb # Trim the AuxC basis in the Coulomb metric
  PCDThresh    -1      # Threshold for the PCD: chosen automatically if <0
end
```

(sec:essentials.basisset.methods)=
## Which Methods Need Which Basis Sets?

ORCA offers a variety of methods and a large choice of [orbital](sec:essentials.basisset.builtin) and [auxiliary](sec:essentials.basisset.aux) basis sets to go with them. Pure (GGA or meta-GGA) [DFT](sec:modelchemistries.dft) functionals only require the calculation of Coulomb integrals, while [hybrid DFT](sec:modelchemistries.dft.hybriddft),
HF (and by extension, all post-HF electron correlation methods, such as [MP2](sec:modelchemistries.mp2) and [coupled cluster](sec:modelchemistries.mdci)), as well as [CASSCF](sec:modelchemistries.casscf) (and [NEVPT2](sec:modelchemistries.nevpt2)), require the calculation of Coulomb and exchange integrals.
- An orbital basis set (`<basis>`) is always needed for these methods.
- If RI is used for Coulomb integrals ([RI-J](sec:essentials.ri.rij), [RIJDX/RIJONX](sec:essentials.ri.rijonx), [RIJCOSX](sec:essentials.ri.rijcosx)), `AuxJ` is needed (usually `<basis>/J` or `def2/J`).
- If RI is also used for exchange integrals ([RI-JK](sec:essentials.ri.rijk)), `AuxJK` is needed instead (usually `<basis>/JK` or `def2/JK`).
- If RI is used for integral generation in post-SCF correlation methods, as in [RI-MP2](sec:modelchemistries.mp2.ri) (including [double-hybrid DFT](sec:modelchemistries.dft.doublehybriddft)), [RIJK-MP2](sec:modelchemistries.mp2), [DLPNO-MP2](sec:modelchemistries.mp2.dlpno), and [DLPNO-CC](sec:modelchemistries.mdci.localcorrelation), `AuxC` is also needed (usually `<basis>/C`). In RIJK-MP2, `AuxJK` and `AuxC` may use the same fitting basis when it is accurate enough for correlation, allowing reuse of intermediates during analytical gradient calculations.
- In [F12 methods](sec:modelchemistries.mdci.expcorrelation), a specialized orbital basis is used (`<basis>-F12`) and `CABS` is needed in addition (usually `<basis>-F12-CABS` or `<basis>-F12-OptRI`).

An overview of auxiliary basis requirements for an inexhaustive list of methods and approximations is given in {numref}`tab:essentials.basisset.methods`.

:::{tabularcolumns} \Y{0.18}\Y{0.2}\Y{0.62}
:::
(tab:essentials.basisset.methods)=
:::{flat-table} Simple input keywords for basis sets and ECPs.
:header-rows: 1
:class: footnotesize

* - Method
  - Approximation
  - Basis sets

* - HF
  - NoRI (default)
  - `<basis>`

* - HF
  - RIJONX or RIJCOSX
  - `<basis>` + `<basis>/J`

* - HF
  - RI-JK
  - `<basis>` + `<basis>/JK`

* - pure DFT
  - RI (default)
  - `<basis>` + `<basis>/J`

* - hybrid DFT
  - NoRI
  - `<basis>`

* - hybrid DFT
  - RIJCOSX (default)
  - `<basis>` + `<basis>/J`

* - hybrid DFT
  - RI-JK
  - `<basis>` + `<basis>/JK`

* - CASSCF/NEVPT2
  -
  - `<basis>`

* - CASSCF/NEVPT2
  - RI-JK
  - `<basis>` + `<basis>/JK`

* - CASSCF/NEVPT2
  - RIJCOSX
  - `<basis>` + `<basis>/J` + `<basis>/C`

* - CASSCF/NEVPT2
  - TrafoStep RI
  - `<basis>` + `<basis>/JK` or `<basis>/C`

* - NEVPT2-F12
  - TrafoStep RI
  - `<basis>-F12` + `<basis>-F12-CABS` + `<basis>/JK` or `<basis>/C`

* - TDDFT
  -
  - `<basis>`

* - MP2
  -
  - `<basis>`

* - RI-MP2
  -
  - `<basis>` + `<basis>/C`

* - RI-MP2
  - RI-JK reference (conventional MP2 module)
  - `<basis>` + `<basis>/C` + `<basis>/JK`

* - RIJK-MP2
  - RI-JK reference (dedicated RIJK-MP2 module)
  - `<basis>` + `AuxJK` + `AuxC` (may be the same sufficiently accurate fitting basis)

* - F12-MP2
  -
  - `<basis>-F12` + `<basis>-F12-CABS`

* - F12-RI-MP2
  -
  - `<basis>-F12` + `<basis>-F12-CABS` + `<basis>/C`

* - DLPNO-MP2
  -
  - `<basis>` + `<basis>/C`

* - DLPNO-MP2
  - RIJCOSX
  - `<basis>` + `<basis>/C` + `<basis>/J`

* - F12-DLPNO-MP2
  -
  - `<basis>-F12` + `<basis>-F12-CABS` + `<basis>/C`

* - CCSD
  -
  - `<basis>`

* - RI-CCSD
  -
  - `<basis>` + `<basis>/C`

* - DLPNO-CCSD
  -
  - `<basis>` + `<basis>/C`

* - DLPNO-CCSD
  - RIJCOSX
  - `<basis>` + `<basis>/C` + `<basis>/J`

* - F12-CCSD
  -
  - `<basis>-F12` + `<basis>-F12-CABS`

* - F12-RI-CCSD
  -
  - `<basis>-F12` + `<basis>-F12-CABS` + `<basis>/C`

* - F12-RI-CCSD
  - RI-JK
  - `<basis>-F12` + `<basis>-F12-CABS` + `<basis>/C` + `<basis>/JK`
:::

```{index} Basis Set Keywords
```
(sec:essentials.basisset.keywords)=
## Keywords

:::{tabularcolumns} \Y{0.28}\Y{0.72}
:::
(tab:essentials.basisset.keywords.simple)=
:::{flat-table} Simple input keywords for basis sets and ECPs.
:header-rows: 1
:class: footnotesize

* - Keyword
  - Description

* - `<BasisName>`
  - Assign the respective [orbial basis set](sec:essentials.basisset.builtin) to all elements

* - `<AUXJName>`
  - Assign the respective [`AuxJ` basis set](sec:essentials.basisset.aux.auxj) to all elements

* - `<AUXJKName>`
  - Assign the respective [`AuxJK` basis set](sec:essentials.basisset.aux.auxjk) to all elements

* - `<AUXCName>`
  - Assign the respective [`AuxJC` basis set](sec:essentials.basisset.aux.auxc) to all elements

* - `<CABSName>`
  - Assign the respective [`CABS`](sec:essentials.basisset.aux.cabs) to all elements

* - `AutoAux`
  - Automatically generate AuxJ, AuxJK, and AuxC auxiliary basis sets (see {numref}`sec:essentials.basisset.aux.autoaux`)

* - `CheckAuxDiffuse`
  - Augment auxiliary basis if diffuse functions are detected in orbital basis (maximum angular momentum 2)

* - `CheckAuxDiffuse(L)`
  - Augment auxiliary basis if diffuse functions are detected in orbital basis (maximum angular momentum `L`)

* - `<ECPName>`
  - Assign the respective ECP to all elements for which it is defined

* - `NoECP`
  - Remove the default ECP

* - `Decontract`
  - Decontract all (orbital and auxiliary) basis sets

* - `DecontractBas`
  - Decontract the orbital basis sets

* - `NoDecontractBas`
  - Do not decontract the basis set

* - `DecontractAuxJ`
  - Decontract the AuxJ basis set

* - `NoDecontractAuxJ`
  - Do not decontract the AuxJ basis

* - `DecontractAuxJK`
  - Decontract the AuxJK basis set

* - `NoDecontractAuxJK`
  - Do not decontract the AuxJK basis

* - `DecontractAuxC`
  - Decontract the AuxC basis set

* - `NoDecontractAuxC`
  - Do not decontract the AuxC basis
:::

:::{tabularcolumns} \Y{0.2}\Y{0.3}\Y{0.5}
:::
(tab:essentials.basisset.keywords.block)=
:::{flat-table} `%basis` block input keywords for basis sets and ECPs.
:header-rows: 1
:class: footnotesize

* - Keyword
  - Options
  - Description
* - `Basis`
  - `"<BasisName>"`
  - Define the [orbital basis set](sec:essentials.basisset.builtin)
* - `AuxJ`
  - `"<AuxName>"`
  - Define the [J auxiliary basis set](sec:essentials.basisset.aux.auxj)
* - `AuxJK`
  - `"<AuxName>"`
  - Define the [JK auxiliary basis set](sec:essentials.basisset.aux.auxjk)
* - `AuxC`
  - `"<AuxName>"`
  - Define the [correlation auxiliary basis set](sec:essentials.basisset.aux.auxc)
* - `CABS`
  - `"<CABSName>"`
  - Define the [complementary auxiliary basis set](sec:essentials.basisset.aux.cabs) for F12 calculations
* - `ECP`
  - `"<ECPName>"`
  - Assign the respective [ECP](sec:essentials.basisset.ecps) to all elements for which it is available
* - `GhostECP`
  - `false`
  - Activate ECPs on ghost atoms
* - `AllowGhostECP`
  - `false`
  - Equivalent to `GhostECP`
* - {cspan}`2` Decontraction options
* - `Decontract`
  - `false`
  - If `true`, decontract all basis sets
* - `DecontractBas`
  - `false`
  - If `true`, decontract the orbital basis set
* - `DecontractAuxJ`
  - `false`
  - If `true`, decontract the AuxJ basis set
* - `DecontractAuxJK`
  - `false`
  - If `true`, decontract the AuxJK basis set
* - `DecontractAuxC`
  - `false`
  - If `true`, decontract the AuxC basis set
* - `DecontractCABS`
  - `true`
  - If `false`, do not decontract the CABS
* - {cspan}`2` Setting basis sets for elements (see {numref}`sec:essentials.basisset.element`)
* - `NewGTO`
  - `<Element> "<BasisName>" <shells> End`
  - Define new `Basis` for element via built-in name and/or custom shells
* - `AddGTO`
  - `<Element> <shells> End`
  - Add GTO shells to basis for element
* - `NewAuxJGTO`
  - `<Element> "<AuxName>" <shells> End`
  - Define new `AuxJ` set for element via built-in name and/or custom shells
* - `AddAuxJGTO`
  - `<Element> <shells> End`
  - Add GTO shells to `AuxJ` for element
* - `NewAuxJKGTO`
  - `<Element> "<AuxName>" <shells> End`
  - Define new `AuxJK` set for element via built-in name and/or custom shells
* - `AddAuxJKGTO`
  - `<Element> <shells> End`
  - Add GTO shells to `AuxJK` for element
* - `NewAuxCGTO`
  - `<Element> "<AuxName>" <shells> End`
  - Define new `AuxC` set for element via built-in name and/or custom shells
* - `AddAuxCGTO`
  - `<Element> <shells> End`
  - Add GTO shells to `AuxC` for element
* - `NewCABSGTO`
  - `<Element> "<CABSName>" <shells> End`
  - Define new `CABS` set for element via built-in name and/or custom shells
* - `AddCABSGTO`
  - `<Element> <shells> End`
  - Add GTO shells to `CABS` for element
* - {rspan}`1` `NewECP`
  - `<Element> "<ECPName>" End`
  - Define new built-in ECP for element
* - `<Element> <shells> End`
  - Manually define new ECP for element (see {numref}`sec:essentials.basisset.ecps.manual`)
* - `DelECP`
  - `<Element>`
  - Remove the ECP for the element
* - {cspan}`2` Setting basis sets for fragments (see {numref}`sec:essentials.basisset.fragments`)
* - `FragBasis`
  - `<FragID> "<BasisName>"`
  - Define `Basis` for fragment
* - `FragAuxJ`
  - `<FragID> "<AuxName>"`
  - Define `AuxJ` for fragment
* - `FragAuxJK`
  - `<FragID> "<AuxName>"`
  - Define `AuxJK` for fragment
* - `FragAuxC`
  - `<FragID> "<AuxName>"`
  - Define `AuxC` for fragment
* - `FragCABS`
  - `<FragID> "<CABSName>"`
  - Define `CABS` for fragment
* - `FragECP`
  - `<FragID> "<ECPName>"`
  - Define `ECP` for fragment
* - `ReadFragBasis`
  - `<FragID> "<filename.bas>"`
  - Read `Basis` for fragment from file
* - `ReadFragAuxJ`
  - `<FragID> "<filename.bas>"`
  - Read `AuxJ` for fragment from file
* - `ReadFragAuxJK`
  - `<FragID> "<filename.bas>"`
  - Read `AuxJK` for fragment from file
* - `ReadFragAuxC`
  - `<FragID> "<filename.bas>"`
  - Read `AuxC` for fragment from file
* - `ReadFragCABS`
  - `<FragID> "<filename.bas>"`
  - Read `CABS` for fragment from file
* - `ReadFragECP`
  - `<FragID> "<filename.bas>"`
  - Read `ECP` for fragment from file
* - {cspan}`2` Reading basis sets from a file (see {numref}`sec:essentials.basisset.file`)
* - `GTOName`
  - `<filename.bas>`
  - Read orbital basis from file
* - `GTOAuxJName`
  - `<filename.bas>`
  - Read `AuxJ` from file
* - `GTOAuxName`
  - `<filename.bas>`
  - Equivalent to `GTOAuxJName`
* - `GTOAuxJKName`
  - `<filename.bas>`
  - Read `AuxJK` from file
* - `GTOAuxCName`
  - `<filename.bas>`
  - Read `AuxC` from file
* - `GTOCABSName`
  - `<filename.bas>`
  - Read `CABS` from file
* - {cspan}`2` Removal of linear dependence (see {numref}`sec:essentials.basisset.lindep-pcd`)
* - `PCDTrimBas`
  - `Overlap`
  - Trim the orbital basis in the overlap metric
* - `PCDTrimAuxJ`
  - `Coulomb`
  - Trim the AuxJ basis in the Coulomb metric
* - `PCDTrimAuxJK`
  - `Coulomb`
  - Trim the AuxJK basis in the Coulomb metric
* - `PCDTrimAuxC`
  - `Coulomb`
  - Trim the AuxC basis in the Coulomb metric
* - `PCDThresh`
  - `-1`
  - Threshold for the PCD (1e-16 to 1e-10 makes sense): chosen automatically if `<0`
* - {cspan}`2` AutoAux-related keywords (see {numref}`sec:essentials.basisset.aux.autoaux`)
* - {rspan}`3` `AutoAuxSize`
  - 0
  - Use minimal effective rather than minimal primitive exponent (suitable for ANO basis sets)
* - 1
  - (default) Increases the maximal exponent for the shells with low angular momenta.
* - 2
  - Increases the maximal exponent for all shells
* - 3
  - Directly uses the primitives and produces the largest fitting basis
* - `AutoAuxLmax`
  - `false`
  - If `true`, increase the maximal angular momentum of the fitting basis set
    to the highest value permitted by ORCA and by the orbital basis set.
* - `AutoAuxLLimit`
  - -1
  - If >0, do not exceed the given angular momentum.
* - `AutoAuxF[0]`
  - 20.0
  - The factor to increase the maximal s-exponent
* - `AutoAuxF[1]`
  -  7.0
  - Same for the p-shell
* - `AutoAuxF[2]`
  -  4.0
  - Same for the d-shell
* - `AutoAuxF[3]`
  -  4.0
  - Same for the f-shell
* - `AutoAuxF[4]`
  -  3.5
  - Same for the g-shell
* - `AutoAuxF[5]`
  -  2.5
  - Same for the h-shell
* - `AutoAuxF[6]`
  -  2.0
  - Same for the i-shell
* - `AutoAuxF[7]`
  -  2.0
  - Same for the k-shell
* - `AutoAuxF[8]`
  -  2.0
  - Same for the l-shell
* - `AutoAuxF[9]`
  -  2.0
  - Same for the m-shell
* - `AutoAuxF[10]`
  -  2.0
  - Same for the n-shell
* - `AutoAuxB[0]`
  -  1.8
  - Even-tempered expansion factor for the s-shell
* - `AutoAuxB[1]`
  -  2.0
  - Same for the p-shell
* - `AutoAuxB[2]`
  -  2.2
  - Same for the d-shell
* - `AutoAuxB[3]`
  -  2.2
  - Same for the f-shell
* - `AutoAuxB[4]`
  -  2.2
  - Same for the g-shell
* - `AutoAuxB[5]`
  -  2.3
  - Same for the h-shell
* - `AutoAuxB[6]`
  -  3.0
  - Same for the i-shell
* - `AutoAuxB[7]`
  -  3.0
  - Same for the k-shell
* - `AutoAuxB[8]`
  -  3.0
  - Same for the l-shell
* - `AutoAuxB[9]`
  -  3.0
  - Same for the m-shell
* - `AutoAuxB[10]`
  -  3.0
  - Same for the n-shell
* - `AutoAuxTightB`
  - `true`
  - Only use `AutoAuxB[l]` for shells with high `l` and `AutoAuxB[0]` for the rest
* - `OldAutoAux`
  - `false`
  - If `true`, selects the ORCA 3.1 generation procedure (deprecated)
:::
